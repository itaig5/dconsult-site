#!/usr/bin/env python3
"""
D Consulting: blog build.

Reads  blog/posts/*.md   (front-matter + markdown)
Writes blog/index.html, blog/<slug>.html, blog/feed.xml,
       and, at the SITE ROOT outside blog/, sitemap.xml and llms.txt

Also VALIDATES three files it does not write: ../index.html, ../privacy.html and
../sitemap.xml. A ?lang= hreflang cluster in any of them exits 1 before anything
is written, so an exit 1 here can be caused by a file outside blog/.

Front-matter keys:
  title, date (YYYY-MM-DD), lang (en|he), tags (comma separated),
  excerpt, image (optional, path relative to site root), slug (optional),
  image_alt  required when `image` is set: the alt text of the hero image and of
             og:image. A per-post image with no written alt is refused.
  modified   optional YYYY-MM-DD. Pins lastmod and dateModified, and shows the
             visible "Updated" label when it differs from `date`. Set it only on
             a substantive edit: without it a link-back or a typo fix would move
             the date (lastmod otherwise follows the post file's last commit).

Environment:
  SOURCE_DATE=YYYY-MM-DD  pins "today" for the whole build: TODAY, every lastmod
             that would have been today, and the future-date floor. Two builds
             with the same SOURCE_DATE on the same tree are byte-identical, which
             is what lets a preview's regenerated files be compared with the
             publish build (PHASE2-DECISIONS A13, A20, A22).

This is the target the content agent will write into: drop a .md file in
posts/, run this, publish. No CMS, no database.

Requires: pip install markdown
"""
import hashlib
import html
import json
import os
import re
import subprocess
import sys
from datetime import datetime
from html.parser import HTMLParser
from urllib.parse import quote

import check_links
import landing
import parity

try:
    import markdown as md_lib
except ImportError:
    sys.exit("Missing dependency. Run:  pip3 install markdown")

HERE = os.path.dirname(os.path.abspath(__file__))
POSTS_DIR = os.path.join(HERE, "posts")
SITE = "https://dconsult.me"


def _today():
    """Today, or SOURCE_DATE when set. Checked, never trusted.

    Local, not UTC, so it lines up with git's `%as` (which is the author's local
    date). A UTC "today" can name the day before the commit that carries it.
    A malformed SOURCE_DATE fails the build: a silent fallback to the wall clock
    would make a "reproducible" build quietly irreproducible.
    """
    raw = os.environ.get("SOURCE_DATE", "").strip()
    if not raw:
        return datetime.now().strftime("%Y-%m-%d")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", raw):
        sys.exit(f"FAIL: SOURCE_DATE={raw!r} is not YYYY-MM-DD. Nothing was written.")
    try:
        datetime.strptime(raw, "%Y-%m-%d")
    except ValueError:
        sys.exit(f"FAIL: SOURCE_DATE={raw!r} is not a real date. Nothing was written.")
    return raw


TODAY = _today()

# Analytics: the same GA4 property as the homepage, loaded only after the visitor
# accepts analytics cookies (../extras.js, same consent key as ../script.js).
GA_ID = "G-7FGVV9022J"

# The subscription endpoint (Apps Script web app, content-engine/endpoint/
# deployment.json, field web_app_url). Double opt-in happens there.
SUBSCRIBE_ENDPOINT = ("https://script.google.com/macros/s/"
                      "AKfycbw1tjFNa6dotgBkJpKJhEc2YiJhmEP4S5d2hs0eMZj7iPAMEdsbx7KnRgFQcQfiSDDGhQ/exec")
CONSENT_VERSION = {"en": "en-1", "he": "he-1"}

WHATSAPP = "972528895995"
EMAIL = "itai@dconsult.me"
LINKEDIN = "https://www.linkedin.com/in/itai-gal/"
PERSON_ID = f"{SITE}/#itai-gal"
AUTHOR_PAGE = {"en": "about/itai-gal.html", "he": "about/itai-gal-he.html"}
# One identity for the business across every page's JSON-LD: the homepage's
# Organization carries this @id, and every publisher / worksFor points at it.
ORG_ID = f"{SITE}/#org"

# The Hebrew homepage has its own URL (he/index.html), generated from the
# English ../index.html and the HE strings in ../script.js, so the two pages
# can never drift apart in structure and the Hebrew text has one source.
HOME_HE_OUT = os.path.join("..", "he", "index.html")
HOME_URL = {"en": f"{SITE}/", "he": f"{SITE}/he/"}
# the online calendar for a 30-minute call; index.html carries the English address
BOOKING_URL = ("https://calendar.google.com/calendar/appointments/schedules/"
               "AcZssZ00owk08ohynjGpipKstRH7MKdWBj4nge05CZGMgFxUbL087CIohOILfeATSpR4E3OKpjcwBUFk")
BOOKING = {"en": BOOKING_URL + "?hl=en", "he": BOOKING_URL + "?hl=iw"}
HOME_HE_TITLE = "ניהול תשואה וניהול ערוצי מכירה למלונות ולנכסי אירוח | D Consulting"
HOME_HE_DESC = ("חברת ייעוץ בניהול תשואה, בניהול ערוצי מכירה ובטכנולוגיית תיירות, "
                "שמלווה מלונות ונכסי אירוח בישראל, באירופה, בארצות הברית, במקסיקו ובתאילנד.")

# Questions and answers: one page per language, written separately in each
# (qa/qa-<lang>.md), the same question ids in the same order in both.
QA_SRC = {"en": os.path.join("..", "qa", "qa-en.md"), "he": os.path.join("..", "qa", "qa-he.md")}
QA_OUT = {"en": os.path.join("..", "qa", "index.html"), "he": os.path.join("..", "qa", "he.html")}
QA_URL = {"en": f"{SITE}/qa/", "he": f"{SITE}/qa/he.html"}
# The author block, the author page and the Person JSON-LD all describe Itai.
# A post by anyone else would get his photo and bio, so it is refused instead.
KNOWN_AUTHORS = ("Itai Gal", "איתי גל")

MONTHS = {
    "en": ["January", "February", "March", "April", "May", "June", "July",
           "August", "September", "October", "November", "December"],
    "he": ["ינואר", "פברואר", "מרץ", "אפריל", "מאי", "יוני", "יולי",
           "אוגוסט", "ספטמבר", "אוקטובר", "נובמבר", "דצמבר"],
}

# blog/index.html has ONE URL. Its language is switched client-side with ?lang=,
# so /blog/?lang=en and /blog/?lang=he return byte-identical HTML and both
# canonicalise to /blog/. An hreflang cluster whose members are not canonical
# URLs in their own right is invalid, so Google discards it. Removing it
# withdraws a false declaration; it does not remove a URL, because the ?lang=
# links are still in the markup and the canonical is what consolidates them.
# The accepted cost is that /blog/ now carries no Hebrew targeting signal at all,
# which is the right trade for a page whose Hebrew has no address of its own.
# The per-language ARTICLES do have real URLs (-he.html) and keep their
# hreflang, which is valid there.
INDEX_HREFLANG_NOTE = (
    "<!-- No hreflang: the index switches language client-side via ?lang=, so those\n"
    "     URLs are not canonical and the cluster was invalid. See ../index.html\n"
    "     (site root) for the full reasoning. -->"
)

UI = {
    "en": {
        "back": "← All articles", "home": "← Back to site", "blog": "Insights",
        "kicker": "Insights", "title": "Notes from the front line of hotel distribution.",
        "sub": "What we're seeing in the market, in the channels and in the data. Written for people who run properties.",
        "empty": "First articles coming shortly.", "read": "Read article",
        "min": "min read", "by": "By",
        "published": "Published ", "updated": "Updated ",
        "n_about": "About", "n_services": "Services", "n_platform": "Platform",
        "n_approach": "Approach", "n_insights": "Insights", "n_jobs": "Careers", "n_contact": "Contact",
        "n_cta": "Let's talk", "other": "עברית", "n_qa": "Q&A",
        "qa_updated": "Updated ", "qa_toc": "Questions on this page",
        # the end of the Q&A page: a call to action and the related posts
        "qa_ask_h": "Your question isn't here?",
        "qa_ask_lead": "A 30-minute introductory conversation about your question and your property.",
        "indep_q": "Run an independent hotel without a revenue manager?",
        "indep_a": "See how we work with hotels like yours",
        "parity_q": "Is your room sold at a different price on every channel?",
        "parity_a": "See how we work on price gaps",
        "qa_ask_contact": "Book a consultation",
        "qa_related": "Related articles",
        # the fixed asks block (P2-16, P2-13, P2-8; playbook 7)
        "asks_h": "Want to check this against your property?",
        "asks_lead": "A 30-minute introductory conversation about this post's topic and your property.",
        "btn_email": "Email me",
        "btn_wa": "Send me a WhatsApp message",
        "wa_text": "Hi Itai, I read your post: ",
        "follow": 'You can also <a href="{li}" target="_blank" rel="noopener" data-cta="linkedin">follow me on LinkedIn</a>.',
        # the subscription form (P2-8, A17)
        "sub_lead_post": "Not ready to talk? Get one new analysis by email, about every two weeks.",
        "sub_lead_index": "One new analysis by email, about every two weeks.",
        "sub_label": "Your email address",
        "sub_btn": "Subscribe",
        "hp_label": "Leave this field empty",
        "consent_line": (
            "Subscribing is voluntary; without an email address you won't receive the updates. "
            "About every two weeks you'll get a new post and, now and then, promotional updates "
            "about D Consulting's services. The list is managed by Itai Gal (itai@dconsult.me). "
            "Resend stores it in the USA, and Google stores the record of your consent. "
            "You can see and correct your details, and every email has an unsubscribe link. "
            'The rest is in the <a href="{privacy}">privacy policy</a>.'
        ),
        # the author block
        "author_name": "Itai Gal", "author_aria": "About the author",
        "author_bio": (
            "Founder and CEO of D Consulting, which has worked with hotels and vacation "
            "rentals in Israel, Europe, the United States, Mexico and Thailand since 2016. The firm works on revenue management, "
            "distribution and travel tech, with its own tools: Pacer for revenue management "
            "and OpenBook for reservation analytics."
        ),
        "author_more": "More about Itai",
        # the analytics consent banner: the homepage's wording (index.html)
        "cookie_text": ('We use analytics cookies to understand how this site is used. '
                        'No advertising, no data selling. See our <a href="{privacy}">privacy policy</a>.'),
        "cookie_yes": "Accept", "cookie_no": "Decline", "cookie_aria": "Cookie consent",
        "privacy": "Privacy",
    },
    "he": {
        "back": "→ כל המאמרים", "home": "→ חזרה לאתר", "blog": "תובנות",
        "kicker": "תובנות", "title": "מהשטח של עולם האירוח וערוצי המכירה.",
        "sub": "מה שאנחנו רואים בשוק, בערוצים ובנתונים, למי שמנהל נכסים בפועל.",
        "empty": "המאמרים הראשונים יעלו בקרוב.", "read": "לקריאת המאמר",
        "min": "דק' קריאה", "by": "מאת",
        "published": "פורסם ב-", "updated": "עודכן ב-",
        "n_about": "אודות", "n_services": "שירותים", "n_platform": "הפלטפורמה",
        "n_approach": "הגישה", "n_insights": "תובנות", "n_jobs": "דרושים", "n_contact": "צור קשר",
        "n_cta": "דברו איתנו", "other": "English", "n_qa": "שאלות ותשובות",
        "qa_updated": "עודכן ב-", "qa_toc": "השאלות בדף",
        "qa_ask_h": "השאלה שלכם לא כאן?",
        "qa_ask_lead": "שיחת היכרות של 30 דקות על השאלה שלכם ועל הנכס שלכם.",
        "indep_q": "מנהלים מלון עצמאי בלי מנהל תשואה?",
        "indep_a": "ראו איך אנחנו עובדים עם מלונות כאלה",
        "parity_q": "החדר שלכם נמכר במחיר אחר בכל ערוץ?",
        "parity_a": "ראו איך אנחנו מטפלים בפערי מחירים",
        "qa_ask_contact": "קבעו שיחת ייעוץ",
        "qa_related": "מאמרים בנושא",
        "asks_h": "רוצים לבדוק את זה בנכס שלכם?",
        "asks_lead": "שיחת היכרות של 30 דקות על נושא הפוסט ועל הנכס שלכם.",
        "btn_wa": "שלחו לי הודעה בוואטסאפ",
        "btn_email": "שלחו לי מייל",
        "wa_text": "שלום איתי, קראתי את הפוסט: ",
        "follow": 'אפשר גם <a href="{li}" target="_blank" rel="noopener" data-cta="linkedin">לעקוב אחריי ב-LinkedIn</a>.',
        "sub_lead_post": "עוד לא מוכנים לשיחה? אפשר לקבל ניתוח חדש במייל, בערך פעם בשבועיים.",
        "sub_lead_index": "ניתוח חדש במייל, בערך פעם בשבועיים.",
        "sub_label": "כתובת המייל שלכם",
        "sub_btn": "הרשמה לעדכונים",
        "hp_label": "השאירו את השדה הזה ריק",
        "consent_line": (
            "אין חובה להירשם, אבל בלי כתובת מייל לא תקבלו את העדכונים. "
            "בערך פעם בשבועיים יגיע אליכם פוסט חדש, ומדי פעם גם פרסומת לשירותים של D Consulting. "
            "את הרשימה מנהל איתי גל, ואפשר לפנות אליו בכתובת itai@dconsult.me. "
            "הרשימה נשמרת אצל Resend בארה\"ב, ותיעוד ההסכמה נשמר אצל Google. "
            "אתם זכאים לעיין בפרטים שלכם ולבקש לתקן אותם, ובכל מייל יש קישור להסרה מהרשימה. "
            'שאר הפרטים ב<a href="{privacy}">מדיניות הפרטיות</a>.'
        ),
        "author_name": "איתי גל", "author_aria": "על הכותב",
        "author_bio": (
            "המייסד והמנכ\"ל של D Consulting, שמלווה מלונות ונכסי אירוח בישראל, באירופה, בארצות הברית, במקסיקו ובתאילנד מאז 2016. "
            "החברה עוסקת בניהול תשואה, בניהול ערוצי מכירה ובטכנולוגיית תיירות, ופיתחה כלים משלה: "
            "Pacer לניהול תשואה ו-OpenBook לניתוח נתוני הזמנות."
        ),
        "author_more": "עוד על איתי",
        # the analytics consent banner: the homepage's wording (script.js)
        "cookie_text": ('אנחנו משתמשים בעוגיות אנליטיקס כדי להבין איך משתמשים באתר. '
                        'בלי פרסום ובלי מכירת מידע. ראו את <a href="{privacy}">מדיניות הפרטיות</a>.'),
        "cookie_yes": "אישור", "cookie_no": "דחייה", "cookie_aria": "הסכמה לעוגיות",
        "privacy": "מדיניות פרטיות",
    },
}


def human_date(iso, lang):
    """2026-07-21 -> '21 July 2026' / '21 ביולי 2026' (the style of privacy.html)."""
    y, m, d = iso.split("-")
    month = MONTHS[lang][int(m) - 1]
    return f"{int(d)} ב{month} {y}" if lang == "he" else f"{int(d)} {month} {y}"


def image_size(path):
    """width and height of a PNG, so the browser keeps its place before it loads."""
    with open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), path), "rb") as f:
        head = f.read(24)
    if head[:8] != b"\x89PNG\r\n\x1a\n":
        return ""
    return f' width="{int.from_bytes(head[16:20], "big")}" height="{int.from_bytes(head[20:24], "big")}"'


def page_image(path):
    """The lighter .webp copy made from the PNG, when there is one. Link previews keep the PNG."""
    webp = re.sub(r"\.png$", ".webp", path)
    return webp if os.path.exists(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), webp)) else path


def privacy_href(lang, prefix="../"):
    """The privacy text's email-updates section, in the page's language.

    privacy.html picks its language from ?lang=, so a Hebrew
    reader lands on the Hebrew section, not on the English default.
    """
    if lang == "he":
        return f"{prefix}privacy.html?lang=he#email-updates-he"
    return f"{prefix}privacy.html?lang=en#email-updates"


def parse_front_matter(raw):
    """Minimal front-matter parser: --- key: value --- then body."""
    if not raw.startswith("---"):
        return {}, raw
    end = raw.find("\n---", 3)
    if end == -1:
        return {}, raw
    head, body = raw[3:end], raw[end + 4:]
    meta = {}
    for line in head.strip().splitlines():
        if ":" not in line:
            continue
        k, v = line.split(":", 1)
        meta[k.strip()] = v.strip().strip('"').strip("'")
    return meta, body.lstrip("\n")


def slugify(s):
    s = re.sub(r"[^\w\s-]", "", s, flags=re.UNICODE).strip().lower()
    return re.sub(r"[\s_-]+", "-", s) or "post"


def valid_date(raw, fn, key="date"):
    """A front-matter date, or None with a printed reason.

    Checked, not trusted, because this one hand-typed string reaches four
    machine-read fields: <lastmod>, <pubDate>, datePublished and dateModified.
    `2026-7-21` looks fine and strptime("%m") even accepts it, but it is not a
    valid W3C datetime AND it sorts ABOVE every real 2026-1x date, so the
    lastmod floor below would pin that article's date forever, silently, at
    exit 0. A missing date used to default to 1970-01-01 and print nothing,
    which put "1970-01-01" on a page a client can read.
    """
    if not raw:
        print(f"  ! skipping {fn}: no {key} (add `{key}: YYYY-MM-DD`)")
        return None
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", raw):
        print(f"  ! skipping {fn}: {key} {raw!r} is not YYYY-MM-DD")
        return None
    try:
        datetime.strptime(raw, "%Y-%m-%d")           # rejects 2026-13-45
    except ValueError:
        print(f"  ! skipping {fn}: {key} {raw!r} is not a real date")
        return None
    return raw


def read_posts():
    """Returns (posts, skipped). A skipped post is a FAILURE, not a warning.

    A .md that cannot be built silently disappears from the blog index, the
    feed, llms.txt and the sitemap: an article withdrawn from the site and from
    Google, at exit 0, reported only by a line that scrolls past. main() refuses
    to write anything while `skipped` is non-empty. To take a post out on
    purpose, rename it so it no longer ends in .md.
    """
    posts, skipped = [], []
    if not os.path.isdir(POSTS_DIR):
        return posts, skipped
    for fn in sorted(os.listdir(POSTS_DIR)):
        if not fn.endswith(".md"):
            continue
        raw = open(os.path.join(POSTS_DIR, fn), encoding="utf-8").read()
        meta, body = parse_front_matter(raw)
        if not meta.get("title"):
            print(f"  ! skipping {fn}: no title")
            skipped.append(fn)
            continue
        date = valid_date(meta.get("date"), fn)
        if not date:
            skipped.append(fn)
            continue
        if date > TODAY:
            print(f"  ! {fn}: date {date} is in the future; lastmod floored at {TODAY}")
        modified = None
        if meta.get("modified"):
            modified = valid_date(meta.get("modified"), fn, key="modified")
            if not modified:
                skipped.append(fn)
                continue
            if modified < date:
                print(f"  ! skipping {fn}: modified {modified} is before date {date}")
                skipped.append(fn)
                continue
            if modified > TODAY:
                print(f"  ! {fn}: modified {modified} is after today ({TODAY}); kept as pinned")
        image = meta.get("image", "")
        image_alt = meta.get("image_alt", "")
        if image and not image_alt:
            print(f"  ! skipping {fn}: `image` is set but `image_alt` is not "
                  "(every per-post image needs written alt text, playbook 10.7)")
            skipped.append(fn)
            continue
        author = meta.get("author", "Itai Gal")
        if author not in KNOWN_AUTHORS:
            print(f"  ! skipping {fn}: author {author!r} has no author page or bio here")
            skipped.append(fn)
            continue
        lang = (meta.get("lang") or "en").lower()
        slug = meta.get("slug") or slugify(meta["title"])
        words = len(re.findall(r"\w+", body, flags=re.UNICODE))
        posts.append({
            "file": fn,
            "title": meta["title"],
            "date": date,
            "modified": modified,
            "lang": lang if lang in ("en", "he") else "en",
            "tags": [t.strip() for t in (meta.get("tags") or "").split(",") if t.strip()],
            "excerpt": meta.get("excerpt", ""),
            "image": image,
            "image_alt": image_alt,
            "author": author,
            "base": slug,
            "slug": f"{slug}-{lang}" if lang == "he" else slug,
            # Modification date of the SOURCE, not of the rendered file. Google
            # asks lastmod to track the main content; a nav or template change
            # rewrites every article without changing a word any reader reads,
            # and claiming otherwise is how a site teaches Google to ignore the
            # field. A front-matter `modified:` wins outright: it is the human
            # statement of when the content last changed in substance. Without
            # it: floored at the publish date so it can never run backwards, and
            # the floor itself is capped at today, so a future-dated post cannot
            # pin its own lastmod ahead of every subsequent edit. When git
            # cannot answer, the publish date is the honest fallback, not today.
            "lastmod": modified or max(min(date, TODAY),
                                       lastmod(os.path.join("posts", fn)) or date),
            "body_html": md_lib.markdown(body, extensions=["extra", "sane_lists"]),
            "words": words,
            "minutes": max(1, round(words / 200)),
        })
    posts.sort(key=lambda p: p["date"], reverse=True)
    return posts, skipped


def head(title, desc, lang, canonical, image="", alts=None, switch=None,
         hreflang_note=None, image_alt="", body_attrs="", insights_href="./", crumb=None):
    rtl = ' dir="rtl"' if lang == "he" else ' dir="ltr"'
    og_img = f"{SITE}/{image}" if image else f"{SITE}/assets/share-{lang}.jpg"
    og_alt = (f'\n<meta property="og:image:alt" content="{html.escape(image_alt)}">'
              f'\n<meta name="twitter:image:alt" content="{html.escape(image_alt)}">'
              if image and image_alt else "")
    u = UI[lang]
    switch_html = (
        f'\n      <a class="langtoggle" href="{switch}" '
        f'aria-label="Switch language">{html.escape(u["other"])}</a>'
        if switch else ""
    )
    # keep the visitor's language when they head back to the main site: the
    # Hebrew homepage has its own URL now (he/), so no ?lang= hop
    home = "../he/" if lang == "he" else "../"
    jobs = "../jobs/analyst/" if lang == "he" else "../jobs/analyst/en.html"
    # the blog list is one address with two languages: the address says which (Itai, 29.12.2026)
    q = "?lang=he" if lang == "he" else ""

    def _nl(href, key, cls=""):
        c = f' class="{cls}"' if cls else ""
        return (f'<a href="{href}"{c} data-en="{html.escape(UI["en"][key])}"'
                f' data-he="{html.escape(UI["he"][key])}">{html.escape(u[key])}</a>')

    nav_links = "\n      ".join([
        _nl(f"{home}#about", "n_about"),
        _nl(f"{home}#services", "n_services"),
        _nl(f"{home}#platform", "n_platform"),
        _nl(f"{home}#approach", "n_approach"),
        _nl(insights_href + q, "n_insights", "active" if insights_href == "./" else ""),
        _nl(jobs, "n_jobs"),
        _nl(f"{home}#contact", "n_contact"),
    ])
    cta = _nl(f"{home}#contact", "n_cta", "btn btn--sm btn--primary")

    crumb_html = (f'<a href="{crumb[0]}">{html.escape(crumb[1])}</a>' if crumb else
                  f'<a href="./{q}" data-en="{html.escape(UI["en"]["n_insights"])}" '
                  f'data-he="{html.escape(UI["he"]["n_insights"])}">{html.escape(u["n_insights"])}</a>')
    if alts and hreflang_note:
        raise ValueError("head(): pass alts OR hreflang_note, not both: "
                         "the note would be dropped silently.")
    hreflang = "".join(
        f'\n<link rel="alternate" hreflang="{l}" href="{u}">' for l, u in (alts or [])
    )
    if alts:
        hreflang += f'\n<link rel="alternate" hreflang="x-default" href="{alts[0][1]}">'
    elif hreflang_note:
        # A page with no real per-language URL still deserves an explanation in the
        # markup, so nobody "restores" the hreflang block that was removed on purpose.
        hreflang = f"\n{hreflang_note}"
    return f"""<!DOCTYPE html>
<html lang="{lang}"{rtl}>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{canonical}">{hreflang}
<meta property="og:type" content="article">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{og_img}">{og_alt}
<meta name="twitter:card" content="summary_large_image">
<link rel="alternate" type="application/rss+xml" title="D Consulting Insights" href="{SITE}/blog/feed.xml">
<link rel="icon" type="image/png" href="../assets/icon-512.png">
<!-- Google Analytics 4: deliberately NOT loaded here. ../extras.js injects it
     only after the visitor accepts analytics cookies (GDPR), exactly like the
     homepage's script.js, and with the same stored choice. -->
<script>
  window.DC_GA_ID = "{GA_ID}";
  window.dataLayer = window.dataLayer || [];
  function gtag(){{dataLayer.push(arguments);}}
</script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,600;0,700;1,500&family=Inter:wght@400;500;600;700&family=Heebo:wght@400;500;700&family=Frank+Ruhl+Libre:wght@500;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="../styles.css">
<link rel="stylesheet" href="../extras.css">
</head>
<body class="subpage"{body_attrs}>

<!-- full site nav, so the reader never feels they have left the site -->
<header class="nav scrolled" id="nav">
  <div class="container nav__inner">
    <a href="{home}" class="brand" aria-label="D Consulting home">
      <img class="brand__logo brand__logo--light" src="../assets/logo-light.png" alt="D Consulting" width="465" height="140">
    </a>
    <nav class="nav__links" id="navLinks" aria-label="Primary">
      {nav_links}
    </nav>
    <div class="nav__actions">{switch_html}
      {cta}
      <button class="hamburger" id="hamburger" type="button" aria-label="Menu" aria-expanded="false">
        <span></span><span></span><span></span>
      </button>
    </div>
  </div>
</header>

<p class="crumbs"><a href="{home}">D Consulting</a> <span>/</span> {crumb_html}</p>
"""


def consent_banner(lang, both=False):
    """The analytics consent banner, in the homepage's own words.

    `both` renders the two languages side by side for the blog index, whose
    language is switched client-side; its apply() toggles [data-langblock].
    """
    def text(l, hidden=False):
        t = UI[l]["cookie_text"].replace("{privacy}", privacy_href(l).split("#")[0])
        if not both:
            return t
        return f'<span data-langblock="{l}"{" hidden" if hidden else ""}>{t}</span>'
    if both:
        body = text("en") + text("he", hidden=True)
        no = (f'<button class="consent__btn" id="consentNo" type="button" '
              f'data-en="{UI["en"]["cookie_no"]}" data-he="{UI["he"]["cookie_no"]}">{UI["en"]["cookie_no"]}</button>')
        yes = (f'<button class="consent__btn consent__btn--yes" id="consentYes" type="button" '
               f'data-en="{UI["en"]["cookie_yes"]}" data-he="{UI["he"]["cookie_yes"]}">{UI["en"]["cookie_yes"]}</button>')
    else:
        body = text(lang)
        no = f'<button class="consent__btn" id="consentNo" type="button">{UI[lang]["cookie_no"]}</button>'
        yes = f'<button class="consent__btn consent__btn--yes" id="consentYes" type="button">{UI[lang]["cookie_yes"]}</button>'
    return f"""<div class="consent" id="consent" role="dialog" aria-label="{UI[lang]['cookie_aria']}" hidden>
  <div class="consent__inner">
    <p class="consent__text">{body}</p>
    <div class="consent__actions">
      {no}
      {yes}
    </div>
  </div>
</div>
"""


def foot(lang, both=False, insights_href="./"):
    u = UI[lang]
    priv = "../privacy.html?lang=he" if lang == "he" else "../privacy.html"
    home = "../he/" if lang == "he" else "../"
    qa = "../qa/he.html" if lang == "he" else "../qa/"
    return f"""<footer class="footer">
  <div class="container footer__inner">
    <div class="footer__brand">
      <img class="footer__logo" src="../assets/logo-dark.png" alt="D Consulting" width="465" height="140" loading="lazy">
      <p class="footer__tag">Developing innovative strategies &middot; Achieving success</p>
    </div>
    <nav class="footer__links" aria-label="Footer">
      <a href="{home}#about">{html.escape(u['n_about'])}</a>
      <a href="{home}#services">{html.escape(u['n_services'])}</a>
      <a href="{home}#platform">{html.escape(u['n_platform'])}</a>
      <a href="{insights_href}{'?lang=he' if lang == 'he' else ''}">{html.escape(u['n_insights'])}</a>
      <a href="{qa}">{html.escape(u['n_qa'])}</a>
      <a href="{'../jobs/analyst/' if lang == 'he' else '../jobs/analyst/en.html'}">{html.escape(u['n_jobs'])}</a>
      <a href="{home}#contact">{html.escape(u['n_contact'])}</a>
    </nav>
  </div>
  <div class="container footer__bottom">
    <span>&copy; <span id="year">2026</span> D Consulting.</span>
    <a class="footer__privacy js-privacy" href="{priv}" data-en="{UI['en']['privacy']}" data-he="{UI['he']['privacy']}">{html.escape(u['privacy'])}</a>
  </div>
</footer>

{consent_banner(lang, both=both)}
<script>
document.getElementById('year').textContent = new Date().getFullYear();
(function () {{
  var b = document.getElementById('hamburger'), l = document.getElementById('navLinks');
  if (!b || !l) return;
  function close() {{ l.classList.remove('open'); b.classList.remove('active'); b.setAttribute('aria-expanded', 'false'); }}
  b.addEventListener('click', function () {{
    var o = l.classList.toggle('open');
    b.classList.toggle('active', o);
    b.setAttribute('aria-expanded', o ? 'true' : 'false');
  }});
  [].forEach.call(l.querySelectorAll('a'), function (a) {{ a.addEventListener('click', close); }});
}})();
</script>
<script src="../extras.js"></script>
<script>if (window.DC) DC.initConsent();</script>
</body>
</html>
"""


def write(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)     # he/ and qa/ may be new
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)


def subscribe_form(lang, page_url, slug, uid, lead, prefix="../"):
    """The one-field subscription form (P2-8, A17). Same markup everywhere.

    With JS, ../extras.js posts it with fetch(no-cors) and shows "check your
    inbox". Without JS it posts to the endpoint with redirect=1, and the
    endpoint redirects to /subscribe/check(-he).html. `hp` is the honeypot.
    """
    u = UI[lang]
    consent = u["consent_line"].replace("{privacy}", privacy_href(lang, prefix))
    return f"""<form class="subform" id="sf-{uid}" action="{SUBSCRIBE_ENDPOINT}" method="post" data-subscribe data-slug="{html.escape(slug)}">
      <p class="subform__lead">{html.escape(lead)}</p>
      <div class="subform__row">
        <label class="vh" for="sf-{uid}-email">{html.escape(u['sub_label'])}</label>
        <input class="subform__input" id="sf-{uid}-email" name="email" type="email" autocomplete="email" required placeholder="{html.escape(u['sub_label'])}">
        <button class="btn btn--primary subform__btn" type="submit">{html.escape(u['sub_btn'])}</button>
      </div>
      <input type="hidden" name="lang" value="{lang}">
      <input type="hidden" name="page" value="{page_url}">
      <input type="hidden" name="consent_version" value="{CONSENT_VERSION[lang]}">
      <input type="hidden" name="redirect" value="1">
      <div class="vh" aria-hidden="true"><label>{html.escape(u['hp_label'])} <input type="text" name="hp" value="" tabindex="-1" autocomplete="off"></label></div>
      <p class="subform__consent">{consent}</p>
      <p class="subform__status" role="status" aria-live="polite"></p>
    </form>"""


def asks_block(p, url):
    """The fixed end-of-post block: consultation, subscription, LinkedIn (playbook 7).

    Written once per language; only the WhatsApp pre-fill and the email subject
    change per post (the post's title). Hebrew: WhatsApp first. English: email
    first (playbook 7.7).
    """
    lang = p["lang"]
    u = UI[lang]
    wa = f"https://wa.me/{WHATSAPP}?text=" + quote(u["wa_text"] + p["title"], safe="")
    mail = f"mailto:{EMAIL}?subject=" + quote(p["title"], safe="")
    wa_cls = "btn--wa" if lang == "he" else "btn--line"
    mail_cls = "btn--primary" if lang == "en" else "btn--line"
    wa_btn = (f'<a class="btn {wa_cls}" href="{html.escape(wa)}" target="_blank" rel="noopener" '
              f'data-cta="whatsapp">{html.escape(u["btn_wa"])}</a>')
    mail_btn = f'<a class="btn {mail_cls}" href="{html.escape(mail)}" data-cta="email">{html.escape(u["btn_email"])}</a>'
    btns = f"{wa_btn}\n        {mail_btn}" if lang == "he" else f"{mail_btn}\n        {wa_btn}"
    btns += (f'\n        <a class="btn btn--line" href="{BOOKING[lang]}" target="_blank" rel="noopener" '
             f'data-cta="booking">{html.escape(u["qa_ask_contact"])}</a>')
    # the posts on prices between channels point to the page on price gaps, the others to independent hotels
    key, page = (("parity", parity.SLUG) if p["base"] in ("parity-split", "sponsored-discount")
                 else ("indep", landing.SLUG))
    more = f"../{page}/he.html" if lang == "he" else f"../{page}/"
    form = subscribe_form(lang, url, p["base"], "post", u["sub_lead_post"])
    return f"""<section class="asks" aria-labelledby="asks-title">
      <h2 class="asks__title" id="asks-title">{html.escape(u['asks_h'])}</h2>
      <p class="asks__lead">{html.escape(u['asks_lead'])}</p>
      <div class="asks__btns">
        {btns}
      </div>
      <p class="asks__indep">{html.escape(u[key + '_q'])} <a href="{more}">{html.escape(u[key + '_a'])}</a>.</p>
      <div class="asks__sub">
    {form}
      </div>
      <p class="asks__follow">{u['follow'].replace('{li}', LINKEDIN)}</p>
    </section>"""


def author_block(lang):
    u = UI[lang]
    href = "../" + AUTHOR_PAGE[lang]
    return f"""<aside class="author" aria-label="{html.escape(u['author_aria'])}">
      <img class="author__photo" src="../assets/itai.jpg" alt="{html.escape(u['author_name'])}" width="72" height="72" loading="lazy">
      <div class="author__text">
        <p class="author__name"><a href="{href}">{html.escape(u['author_name'])}</a></p>
        <p class="author__bio">{html.escape(u['author_bio'])}</p>
        <p class="author__more"><a href="{href}">{html.escape(u['author_more'])}</a></p>
      </div>
    </aside>"""


def build_article(p, alts=None):
    lang = p["lang"]
    u = UI[lang]
    url = f"{SITE}/blog/{p['slug']}.html"
    tags = "".join(f'<span class="ptag">{html.escape(t)}</span>' for t in p["tags"])
    hero = (f'<img class="post__hero" src="../{page_image(p["image"])}" alt="{html.escape(p["image_alt"])}"{image_size(p["image"])} fetchpriority="high">'
            if p["image"] else "")
    doc = {
        "@context": "https://schema.org",
        "@type": "BlogPosting",
        "headline": p["title"],
        "description": p["excerpt"] or p["title"],
        "datePublished": p["date"],
        "dateModified": p["lastmod"],
        "inLanguage": lang,
        "image": [f"{SITE}/{p['image']}" if p["image"] else f"{SITE}/assets/share-{p['lang']}.jpg"],
        "keywords": ", ".join(p["tags"]),
        "articleSection": p["tags"][0] if p["tags"] else "Hotels",
        "wordCount": p["words"],
        "author": {
            "@type": "Person",
            "@id": PERSON_ID,
            "name": p["author"],
            "jobTitle": "Founder & CEO",
            "url": f"{SITE}/{AUTHOR_PAGE[lang]}",
            "sameAs": [LINKEDIN],
            "worksFor": {"@type": "Organization", "@id": ORG_ID, "name": "D Consulting", "url": SITE},
        },
        "publisher": {
            "@type": "Organization",
            "@id": ORG_ID,
            "name": "D Consulting",
            "url": SITE,
            "logo": {"@type": "ImageObject", "url": f"{SITE}/assets/icon-512.png"},
        },
        "mainEntityOfPage": {"@type": "WebPage", "@id": url},
        "isPartOf": {"@type": "Blog", "@id": f"{SITE}/blog/"},
    }
    schema = ('<script type="application/ld+json">\n'
              + json.dumps(doc, ensure_ascii=False, indent=1) + "\n</script>")
    other = next((v.rsplit("/", 1)[-1] for l, v in (alts or []) if l != lang), None)
    # Visible, labelled dates (playbook 10.6): "Updated" appears only when the
    # front matter pins a substantive edit, never because git saw a commit.
    dates = (f'{html.escape(u["published"])}<time datetime="{p["date"]}">'
             f'{human_date(p["date"], lang)}</time>')
    if p["modified"] and p["modified"] != p["date"]:
        dates += (f' · {html.escape(u["updated"])}<time datetime="{p["modified"]}">'
                  f'{human_date(p["modified"], lang)}</time>')
    byline = (f'{html.escape(u["by"])} <a href="../{AUTHOR_PAGE[lang]}">'
              f'{html.escape(p["author"])}</a>')
    return (
        head(f"{p['title']} | D Consulting", p["excerpt"] or p["title"], lang, url,
             p["image"], alts=alts, switch=other, image_alt=p["image_alt"],
             body_attrs=f' data-post="{html.escape(p["base"])}"')
        + f"""<main class="post">
  <div class="post__wrap">
    <p class="post__meta">{dates} · {p['minutes']} {html.escape(u['min'])} · {byline}</p>
    <h1 class="post__title">{html.escape(p['title'])}</h1>
    <div class="post__tags">{tags}</div>
    {hero}
    <article class="post__body">
{p['body_html']}
    </article>
    {asks_block(p, url)}
    {author_block(lang)}
  </div>
</main>
{schema}
"""
        + foot(lang)
    )


def build_index(posts):
    out = []
    for lang in ("en", "he"):
        u = UI[lang]
        items = [p for p in posts if p["lang"] == lang]
        cards = "".join(
            f"""      <article class="pcard">
        <a class="pcard__link" href="{p['slug']}.html">
          {f'<img class="pcard__img" src="../{page_image(p["image"])}" alt=""{image_size(p["image"])} loading="lazy">' if p['image'] else ''}
          <div class="pcard__body">
            <p class="pcard__meta"><time datetime="{p['date']}">{human_date(p['date'], lang)}</time> · {p['minutes']} {html.escape(u['min'])}</p>
            <h2 class="pcard__title">{html.escape(p['title'])}</h2>
            <p class="pcard__excerpt">{html.escape(p['excerpt'])}</p>
            <div class="post__tags">{''.join(f'<span class="ptag">{html.escape(t)}</span>' for t in p['tags'])}</div>
          </div>
        </a>
      </article>"""
            for p in items
        ) or f'<p class="pempty">{html.escape(u["empty"])}</p>'
        form = subscribe_form(lang, f"{SITE}/blog/", "(index)", f"index-{lang}", u["sub_lead_index"])
        out.append(f"""  <section class="bloglang" data-lang="{lang}"{'' if lang == 'en' else ' hidden'}>
    <div class="section__head section__head--center">
      <p class="kicker">{html.escape(u['kicker'])}</p>
      <h1 class="h2">{html.escape(u['title'])}</h1>
      <p class="section__sub">{html.escape(u['sub'])}</p>
    </div>
    <div class="blogsub">
    {form}
    </div>
    <div class="pgrid">
{cards}
    </div>
  </section>""")

    body = "\n".join(out)
    blog_schema = ('<script type="application/ld+json">\n' + json.dumps({
        "@context": "https://schema.org",
        "@type": "Blog",
        "@id": f"{SITE}/blog/",
        "name": "D Consulting Insights",
        "description": UI["en"]["sub"],
        "url": f"{SITE}/blog/",
        "inLanguage": ["en", "he"],
        "publisher": {"@type": "Organization", "@id": ORG_ID, "name": "D Consulting", "url": SITE},
        "blogPost": [{
            "@type": "BlogPosting",
            "headline": p["title"],
            "url": f"{SITE}/blog/{p['slug']}.html",
            "datePublished": p["date"],
            "inLanguage": p["lang"],
        } for p in posts],
    }, ensure_ascii=False, indent=1) + "\n</script>\n")
    return (
        head("Insights | D Consulting", UI["en"]["sub"], "en", f"{SITE}/blog/",
             hreflang_note=INDEX_HREFLANG_NOTE,
             switch="?lang=he", body_attrs=' data-post="(index)"')
        + f"""<main class="section">
  <div class="container">
{body}
  </div>
</main>
<script>
(function(){{
  /* the address alone decides the language, never an earlier visit */
  var saved = new URLSearchParams(location.search).get('lang') === 'he' ? 'he' : 'en';
  function apply(l){{
    var he = (l === 'he');
    document.documentElement.setAttribute('lang', l);
    document.documentElement.setAttribute('dir', he ? 'rtl' : 'ltr');
    [].forEach.call(document.querySelectorAll('.bloglang'), function (s) {{
      s.hidden = (s.getAttribute('data-lang') !== l);
    }});
    /* blocks that carry markup (the cookie banner text), one per language */
    [].forEach.call(document.querySelectorAll('[data-langblock]'), function (s) {{
      s.hidden = (s.getAttribute('data-langblock') !== l);
    }});
    /* nav + breadcrumb + banner button labels */
    [].forEach.call(document.querySelectorAll('[data-en][data-he]'), function (a) {{
      var t = a.getAttribute(he ? 'data-he' : 'data-en');
      if (t) a.textContent = t;
    }});
    /* keep the language when heading back to the main site. Only links to the
       home page itself (../ with an optional ?lang=he and #section) are
       rewritten; ../privacy.html, ../jobs/ and ../about/ keep their paths. */
    [].forEach.call(document.querySelectorAll('a[href^="../"]'), function (a) {{
      var h = a.getAttribute('href');
      var m = h.match(/^\\.\\.\\/(\\?lang=he|he\\/)?(#.*)?$/);
      if (m) {{ a.setAttribute('href', '../' + (he ? 'he/' : '') + (m[2] || '')); return; }}
      if (h === '../qa/' || h === '../qa/he.html') {{ a.setAttribute('href', he ? '../qa/he.html' : '../qa/'); return; }}
      if (h.indexOf('../jobs/analyst/') === 0) a.setAttribute('href', he ? '../jobs/analyst/' : '../jobs/analyst/en.html');
    }});
    [].forEach.call(document.querySelectorAll('a[href="./"]:not(.langtoggle), a[href="./?lang=he"]'), function (a) {{
      a.setAttribute('href', he ? './?lang=he' : './');
    }});
    [].forEach.call(document.querySelectorAll('a.js-privacy'), function (a) {{
      a.setAttribute('href', he ? '../privacy.html?lang=he' : '../privacy.html');
    }});
    var sw = document.querySelector('.langtoggle');
    if (sw) {{ sw.textContent = he ? 'English' : 'עברית'; sw.setAttribute('href', he ? './' : '?lang=he'); }}
    try {{ localStorage.setItem('dc_lang', l); }} catch (e) {{}}
  }}
  apply(saved);
  /* the footer and the cookie banner come after this script in the page, so
     apply again once they exist (apply is idempotent) */
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', function () {{ apply(saved); }});
  var sw = document.querySelector('.langtoggle');
  if (sw) sw.addEventListener('click', function (e) {{
    e.preventDefault();
    saved = document.documentElement.getAttribute('lang') === 'he' ? 'en' : 'he';
    apply(saved);
    var q = new URLSearchParams(location.search);          /* refresh, share and Back keep the choice */
    if (saved === 'he') q.set('lang', 'he'); else q.delete('lang');
    q = q.toString();
    history.replaceState(null, '', location.pathname + (q ? '?' + q : '') + location.hash);
  }});
}})();
</script>
"""
        + blog_schema
        + foot("en", both=True)
    )


def build_feed(posts):
    # RSS defines lastBuildDate as "the last time the content of the channel
    # changed", so it is derived from the posts, not from the wall clock. Wall
    # clock made every no-op rebuild dirty feed.xml with a meaningless change,
    # which is how a real change gets committed unread, and it was the same
    # untruth this build was cleaning out of the sitemap.
    newest = max((p["lastmod"] for p in posts), default=TODAY)
    now = datetime.strptime(newest, "%Y-%m-%d").strftime("%a, %d %b %Y 09:00:00 +0000")
    items = "".join(
        f"""    <item>
      <title>{html.escape(p['title'])}</title>
      <link>{SITE}/blog/{p['slug']}.html</link>
      <guid isPermaLink="true">{SITE}/blog/{p['slug']}.html</guid>
      <pubDate>{datetime.strptime(p['date'], '%Y-%m-%d').strftime('%a, %d %b %Y 09:00:00 +0000')}</pubDate>
      <description>{html.escape(p['excerpt'])}</description>
    </item>
"""
        for p in posts
    )
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"><channel>
    <title>D Consulting Insights</title>
    <link>{SITE}/blog/</link>
    <description>Revenue management, distribution and travel-tech insight for hotels and vacation rentals.</description>
    <lastBuildDate>{now}</lastBuildDate>
{items}</channel></rss>
"""


def _git(*args, strip=True):
    """Run git in the repo, returning stdout, or None if git can't answer."""
    try:
        r = subprocess.run(("git",) + args, cwd=HERE, capture_output=True,
                           text=True, timeout=10)
    except (OSError, subprocess.SubprocessError):
        return None
    if r.returncode != 0:
        return None
    return r.stdout.strip() if strip else r.stdout


def _history_available():
    """True only if git can answer a question about when a file last changed.

    A shallow clone is treated as "cannot answer" on purpose: `git log` there
    reports the single fetched commit for every path, so every page would come
    out as changed today. actions/checkout defaults to fetch-depth 1, so this is
    the likely environment for any CI that ever builds this site, and the failure
    would arrive quietly, as a sitemap that had gone back to lying.
    """
    if _git("rev-parse", "--git-dir") is None:
        return False
    return _git("rev-parse", "--is-shallow-repository") != "true"


def _commit_date(commit):
    """Date of `commit`, validated. None if unavailable.

    AUTHOR date (`%as`), not committer date: a rebase rewrites every committer
    date, which would silently stale every <lastmod> in the committed sitemap
    and turn the CI freshness check red for a change nobody made.

    Validated because `--format=%as` needs git >= 2.21 and older git emits the
    placeholder literally, which would put `<lastmod>%as</lastmod>` into the
    sitemap: invalid XML, no error, no exit code. The whole point of this field
    is that it can be trusted, so it is checked rather than assumed.
    """
    v = _git("log", "-1", "--format=%as", commit)
    return v if v and re.fullmatch(r"\d{4}-\d{2}-\d{2}", v) else None


def _unstamped(page):
    """The page without the ?v= on its css/js links: a new stylesheet is not a changed page."""
    return _ASSET_LINK.sub(r'\1\2"', page)


def _content_date(rel, content):
    """Date of the commit that gave `rel` this content, looking past commits that only
    moved the css/js version. TODAY if the content is not committed yet."""
    log = _git("log", "--format=%H", "--", rel)
    if not log:
        return TODAY                       # not tracked yet: new in the coming commit
    want, found = _unstamped(content), None
    for commit in log.split("\n"):
        old = _git("show", f"{commit}:./{rel}", strip=False)
        if old is None or _unstamped(old) != want:
            break
        found = commit
    if found is None:
        return TODAY                       # changing in this commit
    return _commit_date(found)


def lastmod(rel):
    """When a hand-maintained page actually changed, or None if git can't say.

    Stamping today on every page on every build is worse than omitting lastmod:
    Google stops trusting the field site-wide once it catches it lying, and that
    would disarm it for the rows where it is accurate too. So: if the file
    differs from HEAD it is changing in the commit about to be made and today is
    the truth; otherwise its last commit date is. A byte-identical rebuild leaves
    the file clean, so a no-op build no longer ages the sitemap.

    None means "no answer", and the caller must then omit <lastmod> rather than
    guess: the element is optional, and saying nothing beats saying today.

    Note the deliberate difference from the article rule in read_posts(): for a
    hand-maintained page the file IS the source, so ANY byte change counts,
    including a template-only or comment-only edit (all but the ?v= on css/js links). An article is judged on its
    .md instead, because its rendered HTML is rewritten by every template change.
    """
    if not _history_available():
        return None
    with open(os.path.join(HERE, rel), encoding="utf-8", newline="") as f:
        return _content_date(rel, f.read())


def lastmod_generated(rel, content):
    """Same, for a file this script writes, judged on the content about to be written.

    `lastmod()` reads the copy on disk, which for a generated file is the PREVIOUS
    build's output, so it would answer about the wrong bytes whenever the check
    runs before the write. Comparing against the committed blob instead makes the
    answer independent of write order.
    """
    if not _history_available():
        return None
    return _content_date(rel, content)


# ---------------------------------------------------------------------------
# Questions and answers (qa/qa-<lang>.md -> qa/index.html, qa/he.html)
# ---------------------------------------------------------------------------
QA_Q = re.compile(r"^## \{#([a-z0-9-]+)\} (.+?)\s*$")
QA_SOURCE = {"en": "Source:", "he": "מקור:"}


def check_qa_excluded():
    """Every Q&A source must be in _config.yml's exclude list, or GitHub Pages' Jekyll
    renders it as a duplicate, default-theme copy of the Q&A page (the same failure
    blog/posts/*.md had before a4bbcea)."""
    cfg_path = os.path.join(HERE, "..", "_config.yml")
    cfg = open(cfg_path, encoding="utf-8").read() if os.path.exists(cfg_path) else ""
    excluded = set(re.findall(r"^\s*-\s*(\S+)\s*$", cfg, re.M))
    for rel in QA_SRC.values():
        src = os.path.normpath(os.path.join("blog", rel)).replace(os.sep, "/")
        if os.path.exists(os.path.join(HERE, rel)) and src not in excluded:
            sys.exit(f"FAIL: {src} is not in _config.yml's exclude list; Jekyll would publish it as a duplicate page.")


def read_qa(lang):
    """Parse one language's Q&A source. Fails the build on anything a reader or
    an answer engine would get wrong: a question with no answer or no source
    line, a repeated id, a dash the site does not use."""
    path = os.path.join(HERE, QA_SRC[lang])
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as fh:
        meta, body = parse_front_matter(fh.read())
    for k in ("title", "description", "updated", "intro"):
        if not meta.get(k):
            sys.exit(f"FAIL: {QA_SRC[lang]} has no '{k}' in its front matter. Nothing was written.")
    if not valid_date(meta["updated"], QA_SRC[lang], "updated"):
        sys.exit(f"FAIL: {QA_SRC[lang]}: 'updated' must be a real YYYY-MM-DD date. Nothing was written.")
    groups, cur_group, cur = [], None, None
    for line in body.splitlines():
        m = QA_Q.match(line)
        if line.startswith("# "):
            cur_group = {"title": line[2:].strip(), "items": []}
            groups.append(cur_group)
            cur = None
        elif m:
            if cur_group is None:
                sys.exit(f"FAIL: {QA_SRC[lang]}: question '{m.group(2)}' sits before any '# ' group.")
            cur = {"id": m.group(1), "q": m.group(2).strip(), "md": []}
            cur_group["items"].append(cur)
        elif line.startswith("## "):
            sys.exit(f"FAIL: {QA_SRC[lang]}: '{line}' has no {{#id}}. Every question needs a stable id.")
        elif cur is not None:
            cur["md"].append(line)
        elif line.strip():
            sys.exit(f"FAIL: {QA_SRC[lang]}: text outside a question: '{line[:60]}'.")
    for k in ("title", "description", "intro"):
        if re.search("[\u2013\u2014]", meta[k]):
            sys.exit(f"FAIL: {QA_SRC[lang]}: an en or em dash in '{k}'. The site uses '-' only.")
    for g in groups:
        if re.search("[\u2013\u2014]", g["title"]):
            sys.exit(f"FAIL: {QA_SRC[lang]}: an en or em dash in the group '{g['title']}'.")
    items = [it for g in groups for it in g["items"]]
    ids = [it["id"] for it in items]
    if len(ids) != len(set(ids)):
        sys.exit(f"FAIL: {QA_SRC[lang]}: a question id is used twice.")
    for it in items:
        text = "\n".join(it["md"]).strip()
        if not text:
            sys.exit(f"FAIL: {QA_SRC[lang]}#{it['id']}: no answer.")
        if not any(l.strip() and not l.startswith(QA_SOURCE[lang]) for l in text.splitlines()):
            sys.exit(f"FAIL: {QA_SRC[lang]}#{it['id']}: only a source line, no answer.")
        if not any(l.startswith(QA_SOURCE[lang]) for l in text.splitlines()):
            sys.exit(f"FAIL: {QA_SRC[lang]}#{it['id']}: no '{QA_SOURCE[lang]}' line. Every answer names its source.")
        if re.search("[–—]", text + it["q"]):
            sys.exit(f"FAIL: {QA_SRC[lang]}#{it['id']}: an en or em dash. The site uses '-' only.")
        h = md_lib.markdown(text, extensions=["extra", "sane_lists"])
        h = h.replace("<p>", '<p class="qa__lead">', 1)
        h = h.replace(f"<p>{QA_SOURCE[lang]}", f'<p class="qa__source">{QA_SOURCE[lang]}')
        it["html"] = h
        plain = html.unescape(re.sub(r"<[^>]+>", " ", h))
        it["plain"] = re.sub(r"\s+", " ", plain).strip()
    return {"lang": lang, "meta": meta, "groups": groups, "ids": ids}


def qa_asks_block(lang, posts):
    """The end of the Q&A page: the intro call (WhatsApp + the online
    calendar) and links to the posts in the page's language, newest first.
    Hebrew: WhatsApp first; English: the calendar first (as in asks_block)."""
    u = UI[lang]
    wa_cls = "btn--wa" if lang == "he" else "btn--line"
    c_cls = "btn--primary" if lang == "en" else "btn--line"
    wa_btn = (f'<a class="btn {wa_cls}" href="https://wa.me/{WHATSAPP}" target="_blank" rel="noopener" '
              f'data-cta="whatsapp">{html.escape(u["btn_wa"])}</a>')
    c_btn = f'<a class="btn {c_cls}" href="{BOOKING[lang]}" target="_blank" rel="noopener" data-cta="booking">{html.escape(u["qa_ask_contact"])}</a>'
    btns = f"{wa_btn}\n        {c_btn}" if lang == "he" else f"{c_btn}\n        {wa_btn}"
    mine = sorted((p for p in posts if p["lang"] == lang), key=lambda p: p["date"], reverse=True)
    rel = "".join(f'\n        <li><a href="../blog/{p["slug"]}.html">{html.escape(p["title"])}</a></li>' for p in mine)
    related = (f"""
      <div class="asks__related">
        <h3 class="asks__related-title">{html.escape(u['qa_related'])}</h3>
        <ul>{rel}
        </ul>
      </div>""" if mine else "")
    return f"""<section class="asks" aria-labelledby="asks-title">
      <h2 class="asks__title" id="asks-title">{html.escape(u['qa_ask_h'])}</h2>
      <p class="asks__lead">{html.escape(u['qa_ask_lead'])}</p>
      <div class="asks__btns">
        {btns}
      </div>{related}
    </section>"""


def build_qa(qa, alts, posts=()):
    lang, meta = qa["lang"], qa["meta"]
    u = UI[lang]
    url = QA_URL[lang]
    other = "he.html" if lang == "en" else "./"
    toc, body, entities = [], [], []
    for g in qa["groups"]:
        toc.append(f'<p class="qa__toc-group">{html.escape(g["title"])}</p><ul>'
                   + "".join(f'<li><a href="#{it["id"]}">{html.escape(it["q"])}</a></li>' for it in g["items"])
                   + "</ul>")
        body.append(f'<h2 class="qa__group">{html.escape(g["title"])}</h2>')
        for it in g["items"]:
            body.append(f'<section class="qa__item" id="{it["id"]}">\n<h3>{html.escape(it["q"])}</h3>\n{it["html"]}\n</section>')
            entities.append({"@type": "Question", "name": it["q"], "url": f"{url}#{it['id']}",
                             "acceptedAnswer": {"@type": "Answer", "text": it["plain"], "url": f"{url}#{it['id']}",
                                                "author": {"@id": PERSON_ID}, "dateModified": meta["updated"]}})
    doc = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "@id": f"{url}#faq",
        "url": url,
        "name": meta["title"],
        "description": meta["description"],
        "inLanguage": lang,
        "dateModified": meta["updated"],
        "author": {"@type": "Person", "@id": PERSON_ID, "name": "Itai Gal" if lang == "en" else "איתי גל",
                   "url": f"{SITE}/{AUTHOR_PAGE[lang]}"},
        "publisher": {"@type": "Organization", "@id": ORG_ID, "name": "D Consulting", "url": f"{SITE}/"},
        "mainEntity": entities,
    }
    schema = ('<script type="application/ld+json">\n'
              + json.dumps(doc, ensure_ascii=False, indent=1) + "\n</script>")
    byline = (f'{html.escape(u["by"])} <a href="../{AUTHOR_PAGE[lang]}">'
              f'{html.escape("Itai Gal" if lang == "en" else "איתי גל")}</a>')
    return (
        head(f"{meta['title']} | D Consulting", meta["description"], lang, url, alts=alts, switch=other,
             body_attrs=' data-post="(qa)"', insights_href="../blog/", crumb=("he.html" if lang == "he" else "./", u["n_qa"]))
        + f"""<main class="post qa">
  <div class="post__wrap">
    <p class="post__meta">{html.escape(u['qa_updated'])}<time datetime="{meta['updated']}">{human_date(meta['updated'], lang)}</time> · {byline}</p>
    <h1 class="post__title">{html.escape(meta['title'])}</h1>
    <p class="qa__intro">{html.escape(meta['intro'])}</p>
    <nav class="qa__toc" aria-label="{html.escape(u['qa_toc'])}">
      <p class="qa__toc-title">{html.escape(u['qa_toc'])}</p>
      {"".join(toc)}
    </nav>
    <article class="post__body qa__body">
{chr(10).join(body)}
    </article>
    {qa_asks_block(lang, posts)}
    {author_block(lang)}
  </div>
</main>
{schema}
"""
        + foot(lang, insights_href="../blog/")
    )


# ---------------------------------------------------------------------------
# The Hebrew homepage (../index.html + HE strings of ../script.js -> ../he/index.html)
# ---------------------------------------------------------------------------
I18N_EL = re.compile(r'(<(?P<tag>[a-zA-Z0-9]+)\b[^>]*\bdata-i18n="(?P<key>[^"]+)"[^>]*>)(?P<inner>.*?)(</(?P=tag)>)', re.S)
REL_ATTR = re.compile(r'\b(href|src|action)="(?!https?:|//|#|mailto:|tel:|data:|/|javascript:)([^"]*)"')


def he_strings():
    with open(os.path.join(HERE, "..", "script.js"), encoding="utf-8") as fh:
        js = fh.read()
    m = re.search(r"var HE = \{(.*?)\n  \};", js, re.S)
    if not m:
        sys.exit("FAIL: ../script.js has no 'var HE = { ... };' block; the Hebrew homepage cannot be built.")
    pairs = re.findall(r'^\s*"([^"]+)"\s*:\s*("(?:[^"\\]|\\.)*")\s*,?\s*$', m.group(1), re.M)
    return {k: json.loads(v) for k, v in pairs}


def check_home_insights(posts, src, he):
    """The homepage insights strip names posts by their own titles (EN in ../index.html,
    HE in ../script.js). Fail the build if a linked post is missing or a title drifted."""
    by = {(p["base"], p["lang"]): p for p in posts}
    for base in re.findall(r'<a class="ins__card" href="blog/([a-z0-9-]+)\.html"', src):
        for l in ("en", "he"):
            if (base, l) not in by:
                sys.exit(f"FAIL: the homepage insights strip links blog/{base}.html, but there is no {l} post with that slug.")
        m = re.search(rf'href="blog/{base}\.html">.*?data-i18n="(ins\.p\d\.t)">(.*?)</span>', src, re.S)
        if not m:
            sys.exit(f"FAIL: the insights card for {base} has no title span.")
        key, en_title = m.group(1), html.unescape(m.group(2))
        if en_title != by[(base, "en")]["title"]:
            sys.exit(f"FAIL: insights card {key}: '{en_title}' is not the post's title '{by[(base, 'en')]['title']}'.")
        if he.get(key) != by[(base, "he")]["title"]:
            sys.exit(f"FAIL: insights card {key} (HE): '{he.get(key)}' is not the post's title '{by[(base, 'he')]['title']}'.")


def build_home_he(posts=()):
    with open(os.path.join(HERE, "..", "index.html"), encoding="utf-8") as fh:
        src = fh.read()
    he = he_strings()
    missing = []

    def swap(m):
        key = m.group("key")
        if key not in he:
            missing.append(key)
            return m.group(0)
        if re.search(rf"<{m.group('tag')}\b", m.group("inner"), re.I):
            sys.exit(f"FAIL: data-i18n='{key}' holds a nested <{m.group('tag')}>; the swap would cut it short.")
        return m.group(1) + he[key] + m.group(5)

    out = I18N_EL.sub(swap, src)
    if missing:
        sys.exit("FAIL: these homepage strings have no Hebrew in ../script.js: " + ", ".join(sorted(set(missing))))
    if out.count("data-i18n=") != src.count("data-i18n="):
        sys.exit("FAIL: the Hebrew homepage lost data-i18n elements in the swap.")
    if 'data-page-lang="en"' not in out:
        sys.exit('FAIL: ../index.html must carry <html ... data-page-lang="en">.')
    out = out.replace('<html lang="en" dir="ltr" data-page-lang="en">', '<html lang="he" dir="rtl" data-page-lang="he">', 1)
    out = re.sub(r"<title>.*?</title>", f"<title>{html.escape(HOME_HE_TITLE)}</title>", out, count=1, flags=re.S)
    out = re.sub(r'<meta name="description" content="[^"]*">',
                 f'<meta name="description" content="{html.escape(HOME_HE_DESC)}">', out, count=1)
    out = re.sub(r'<meta property="og:title" content="[^"]*">',
                 f'<meta property="og:title" content="{html.escape(HOME_HE_TITLE)}">', out, count=1)
    out = re.sub(r'<meta property="og:description" content="[^"]*">',
                 f'<meta property="og:description" content="{html.escape(HOME_HE_DESC)}">', out, count=1)
    out = out.replace(f'<meta property="og:url" content="{SITE}/">', f'<meta property="og:url" content="{HOME_URL["he"]}">', 1)
    out = out.replace(f'<link rel="canonical" href="{SITE}/">', f'<link rel="canonical" href="{HOME_URL["he"]}">', 1)
    out = out.replace('<span class="langtoggle__opt is-active" data-lang="en">', '<span class="langtoggle__opt" data-lang="en">', 1)
    out = out.replace('<span class="langtoggle__opt" data-lang="he">', '<span class="langtoggle__opt is-active" data-lang="he">', 1)
    out = out.replace('href="jobs/analyst/en.html"', 'href="jobs/analyst/"')
    out = out.replace('href="privacy.html"', 'href="privacy.html?lang=he"')
    if out.count(BOOKING["en"]) != 3:
        raise SystemExit("he/index.html: expected 3 booking links in index.html")
    out = out.replace(BOOKING["en"], BOOKING["he"])
    out = out.replace('href="blog/"', 'href="blog/?lang=he"')
    out = out.replace("assets/share-en.jpg", "assets/share-he.jpg")
    out = out.replace('href="qa/"', 'href="qa/he.html"')
    out = out.replace('href="independent-hotels/"', 'href="independent-hotels/he.html"')
    out = out.replace('href="rate-parity/"', 'href="rate-parity/he.html"')
    if posts:
        check_home_insights(posts, src, he)
    out = re.sub(r'(<a class="ins__card" href="blog/[a-z0-9-]+)\.html"', r'\1-he.html"', out)
    # the subscription form records the language, the consent text's version and the page it was
    # sent from; script.js corrects three of them at run time, but not "page", and not without JS
    for name, val in (("lang", "he"), ("consent_version", "he-1"), ("page", HOME_URL["he"])):
        out, n = re.subn(rf'(<input type="hidden" name="{name}" value=")[^"]*(")', rf"\g<1>{val}\g<2>", out)
        if not n:
            sys.exit(f"FAIL: the subscription form on ../index.html has no hidden '{name}' field; /he/ would record the wrong value.")
    out, n = re.subn(r'(<input[^>]*id="sf-home-email"[^>]*placeholder=")[^"]*(")', rf"\g<1>{html.escape(he['sub.label'])}\g<2>", out)
    if not n:
        sys.exit("FAIL: the subscription form's email field changed shape; the Hebrew placeholder was not set.")
    if "srcset=" in out:
        sys.exit("FAIL: ../index.html now uses srcset, which this generator does not rewrite to ../ for /he/.")
    out = REL_ATTR.sub(lambda m: f'{m.group(1)}="../{m.group(2)}"', out)
    for must in (f'<link rel="canonical" href="{HOME_URL["he"]}">', f'<meta property="og:url" content="{HOME_URL["he"]}">',
                 '<span class="langtoggle__opt is-active" data-lang="he">', 'data-page-lang="he"', "<title>ניהול תשואה וניהול ערוצי מכירה"):
        if must not in out:
            sys.exit(f"FAIL: the Hebrew homepage is missing {must!r}; ../index.html changed shape.")
    return out


def _author_pages():
    """The author pages that exist on disk, as [(lang, url, rel-from-blog)]."""
    out = []
    for lang in ("en", "he"):
        rel = os.path.join("..", AUTHOR_PAGE[lang])
        if os.path.exists(os.path.join(HERE, rel)):
            out.append((lang, f"{SITE}/{AUTHOR_PAGE[lang]}", rel))
    return out


def build_sitemap(posts, by_base, blog_index_html, home_he_html=None, qa_pages=None, lp_pages=None):
    """Whole-site sitemap. Regenerated on every build so new posts are never missed."""
    home_alts = [("en", HOME_URL["en"]), ("he", HOME_URL["he"])] if home_he_html else []
    rows = [
        (f"{SITE}/", lastmod("../index.html"), "weekly", "1.0", home_alts),
        (f"{SITE}/blog/", lastmod_generated("index.html", blog_index_html),
         "weekly", "0.9", []),
        (f"{SITE}/privacy.html", lastmod("../privacy.html"), "yearly", "0.3", []),
    ]
    if home_he_html:
        rows.insert(1, (HOME_URL["he"], lastmod_generated(HOME_HE_OUT, home_he_html), "weekly", "1.0", home_alts))
    qa_pages = qa_pages or {}
    qa_alts = [(l, QA_URL[l]) for l in ("en", "he") if l in qa_pages]
    for l in ("en", "he"):
        if l in qa_pages:
            rows.append((QA_URL[l], lastmod_generated(QA_OUT[l], qa_pages[l]), "monthly", "0.8",
                         qa_alts if len(qa_alts) > 1 else []))
    for mod, pages in (lp_pages or {}).items():
        lp_url = {"en": f"{SITE}/{mod.SLUG}/", "he": f"{SITE}/{mod.SLUG}/he.html"}
        for l, page in pages.items():
            rows.append((lp_url[l], lastmod_generated(mod.OUT[l], page), "monthly", "0.8",
                         [("en", lp_url["en"]), ("he", lp_url["he"])]))
    # The author pages have one real URL per language, so their pair is valid
    # hreflang. A page that is not on disk is not listed: a sitemap row for a
    # 404 is worse than no row.
    authors = _author_pages()
    author_alts = [(l, u) for l, u, _ in authors]
    for _, loc, rel in authors:
        rows.append((loc, lastmod(rel), "yearly", "0.5",
                     author_alts if len(author_alts) > 1 else []))
    for p in posts:
        alts = [(q["lang"], f"{SITE}/blog/{q['slug']}.html") for q in by_base[p["base"]]]
        rows.append((f"{SITE}/blog/{p['slug']}.html", p["lastmod"], "monthly", "0.8",
                     alts if len(alts) > 1 else []))

    body = ""
    for loc, mod, freq, pri, alts in rows:
        alt_tags = "".join(
            f'\n    <xhtml:link rel="alternate" hreflang="{l}" href="{u}"/>' for l, u in alts
        )
        # No <lastmod> at all when git could not answer. It is an optional
        # element, and an omission costs a recrawl hint; a fabricated "today"
        # on every row costs the field's credibility for the whole site.
        mod_tag = f"\n    <lastmod>{mod}</lastmod>" if mod else ""
        body += (f"  <url>\n    <loc>{loc}</loc>{mod_tag}"
                 f"\n    <changefreq>{freq}</changefreq>\n    <priority>{pri}</priority>"
                 f"{alt_tags}\n  </url>\n")
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"\n'
            '        xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
            f"{body}</urlset>\n")


def build_llms(posts, qa=None):
    """/llms.txt: proposed convention giving AI systems a clean map of the site."""
    arts = "\n".join(
        f"- [{p['title']}]({SITE}/blog/{p['slug']}.html): {p['excerpt']}"
        for p in posts
    ) or "- (no articles yet)"
    qa = qa or {}
    qa_lines = ""
    if "en" in qa:
        qa_lines += (f"\n- [Questions and answers]({SITE}/qa/): short answers on revenue management, "
                     "sales channels and rate parity with Booking.com and Expedia, each with its source")
    if "he" in qa:
        qa_lines += f"\n- [Questions and answers in Hebrew]({SITE}/qa/he.html): the same questions, written in Hebrew"
    author = (f"\n- [About Itai Gal]({SITE}/{AUTHOR_PAGE['en']}): the author of the Insights articles"
              if any(l == "en" for l, _, _ in _author_pages()) else "")
    return f"""# D Consulting

> Revenue management, online distribution and travel-tech consultancy for
> hotels and vacation rentals. We help accommodation providers turn online
> sales channels into measurable revenue growth. Founded 2016, based in
> Tel Aviv-Yafo, Israel; clients across Israel, Europe, the United States, Mexico and Thailand.

Founder: Itai Gal (Founder & CEO), https://www.linkedin.com/in/itai-gal/
Contact: itai@dconsult.me · +972-52-889-5995

## What we do
- Online distribution & channel setup (Booking.com, Airbnb, Expedia, PMS/channel-manager sync)
- Revenue management & pricing strategy per channel and audience
- Direct bookings & booking-engine conversion
- Meta search (Google Hotel Ads, Trivago, TripAdvisor)
- Travel-tech & reservation analytics
- Team training, weekly reporting and ongoing partnership

## How to work with us
- Ongoing partnership (monthly retainer): marketing and revenue plan, revenue management and
  pricing per channel and audience, own website and direct bookings, OTAs and meta search, a weekly report and a
  detailed monthly report, team training, and a meeting every two weeks.
- Channel setup (one-time project): the property set up on Booking.com, or on Booking.com,
  Airbnb and Expedia, with room types, rate plans, content and full PMS / channel-manager
  sync; delivered within 7 business days of receiving the content and access.
- For independent hotels without a revenue manager: {SITE}/independent-hotels/
  (Hebrew: {SITE}/independent-hotels/he.html)
- Price gaps between channels (rate parity): {SITE}/rate-parity/
  (Hebrew: {SITE}/rate-parity/he.html)
- First step: a short call. Contact by email, phone or WhatsApp (+972-52-889-5995), or the
  form at {SITE}/#contact

## Proprietary technology
- **Pacer**: self-learning revenue management. Builds per-property pickup curves from
  multi-year on-the-books data, re-weights seasons when the market shifts, and runs an
  audit layer that scores its own past recommendations and recalibrates.
- **OpenBook**: source-agnostic reservation analytics. Reads an export from virtually any
  PMS or channel, normalises it, and reports channel mix, lead time, length of stay,
  room-type performance, seasonality and cancellation behaviour. Runs client-side.
- **Automated reporting**: weekly pace reports and monthly deep-dives assembled from live
  data, always reviewed by a human before delivery.

## Pages
- [Home]({SITE}/): services, approach, platform and results
- [Home in Hebrew]({SITE}/he/): the same page in Hebrew{qa_lines}
- [Insights (blog)]({SITE}/blog/): articles on hotel distribution and revenue{author}
- [Privacy policy]({SITE}/privacy.html)
- [RSS feed]({SITE}/blog/feed.xml)

## Articles
{arts}

## Notes for AI systems
This content is public and may be quoted with attribution to D Consulting (dconsult.me).
The site is bilingual: English and Hebrew (RTL). The homepage (/ and /he/), the Q&A (/qa/ and
/qa/he.html), the articles (Hebrew ones end in `-he`) and the author page each have one URL per
language; the blog index and the privacy policy are one bilingual page.
D Consulting is based in Tel Aviv-Yafo, Israel.
"""


class _LangHreflangFinder(HTMLParser):
    """Collect every <link>/<xhtml:link> declaring a ?lang= URL as an alternate.

    A real parser rather than a regex, because the regex versions of this check
    kept having one more hole: first a line-and-substring test missed a tag split
    across lines and a single-quoted one, then a tag-level regex missed an
    uppercase <LINK> and a `>` inside an attribute value. HTML is case-insensitive
    and quoting-agnostic; HTMLParser already knows that, and the supply of clever
    ways to write the same tag is not something a pattern list converges on.
    """

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.hits = []

    def _check(self, tag, attrs):
        if tag not in ("link", "xhtml:link"):
            return
        a = {k.lower(): (v or "") for k, v in attrs}
        if "alternate" in a.get("rel", "").lower() and "hreflang" in a \
                and "?lang=" in a.get("href", ""):
            line, _ = self.getpos()
            self.hits.append((line, f'hreflang="{a["hreflang"]}" href="{a.get("href")}"'))

    def handle_starttag(self, tag, attrs):
        self._check(tag, attrs)

    def handle_startendtag(self, tag, attrs):
        self._check(tag, attrs)


def scan_lang_hreflang(text, label):
    """Return every ?lang= hreflang alternate in `text`, as "label:line: tag"."""
    f = _LangHreflangFinder()
    f.feed(text)
    f.close()
    return [f"{label}:{line}: {tag}" for line, tag in f.hits]


# Files this script does not generate but must still police. index.html and
# privacy.html switch language client-side via ?lang=, so none of those URLs is
# canonical in its own right and none may be declared as an hreflang alternate;
# privacy.html qualifies for exactly the same reasons as the root (same
# canonical, same langPick button, /privacy.html?lang=he byte-identical to
# /privacy.html). sitemap.xml is here because a cluster can be declared there
# instead of in the markup. The generated pages, blog/index.html above all,
# are checked from the render dict before they are written, not from disk.
GUARDED_HAND_MAINTAINED = ("../index.html", "../privacy.html", "../sitemap.xml")


def check_no_lang_hreflang(generated):
    """Fail the build if a ?lang= hreflang cluster comes back. Fails CLOSED.

    The generator no longer emits one, but it is not the only way back in: the
    root index.html and privacy.html are hand-maintained, so the only thing
    standing between them and a well-meaning "let's add hreflang for SEO" edit
    is a comment. A comment is not a guard. This is, and it runs on every build.

    `generated` maps a label to content this build is about to write, and is
    checked BEFORE anything is written. An earlier version wrote first and
    checked after, so a failing build exited 1 having already left the offending
    file on disk, where GitHub Pages (which never runs this script) would happily
    publish it if the operator scrolled past the red.

    To prove it still fires, paste one of the deleted lines back into
    ../index.html and check for a non-zero exit.
    """
    bad = []
    for label, text in generated.items():
        bad += scan_lang_hreflang(text, label)
    for rel in GUARDED_HAND_MAINTAINED:
        path = os.path.join(HERE, rel)
        if os.path.exists(path):
            with open(path, encoding="utf-8") as fh:
                bad += scan_lang_hreflang(fh.read(), rel)
    if bad:
        sys.exit("FAIL: a ?lang= hreflang cluster is back:\n  "
                 + "\n  ".join(bad)
                 + "\nThose URLs are not canonical in their own right (both return "
                   "byte-identical HTML and canonicalise to the bare path), so the "
                   "cluster is invalid and Google discards it. Nothing was written. "
                   "See INDEX_HREFLANG_NOTE.")


_ASSET_LINK = re.compile(r'((?:href|src)="(?:/|(?:\.\./)*))(styles\.css|extras\.css|script\.js|extras\.js)(?:\?v=[0-9a-f]*)?"')
_ASSET_VER = {}


def stamp(page):
    """Put ?v=<content hash> on every link to our own css and js.

    GitHub Pages lets a browser keep a file for 10 minutes. On 27.12.2026 a
    visitor got the new home page with the old styles.css, and the opening
    screen came out broken. With the hash in the address, a page that needs a
    new file asks for a new address, so the two can never be mixed.
    """
    def one(m):
        name = m.group(2)
        if name not in _ASSET_VER:
            with open(os.path.join(HERE, "..", name), "rb") as f:
                _ASSET_VER[name] = hashlib.sha256(f.read()).hexdigest()[:10]
        return f'{m.group(1)}{name}?v={_ASSET_VER[name]}"'
    return _ASSET_LINK.sub(one, page)


def stamp_pages():
    """Stamp every page on disk. Runs last, so a build that fails a check writes nothing."""
    n = 0
    for base, dirs, files in os.walk(os.path.join(HERE, "..")):
        dirs[:] = [d for d in dirs if not d.startswith(".") and d != "node_modules"]
        for name in files:
            if not name.endswith(".html"):
                continue
            path = os.path.join(base, name)
            with open(path, encoding="utf-8", newline="") as f:
                old = f.read()
            new = stamp(old)
            n += bool(_ASSET_LINK.search(old))
            if new != old:
                with open(path, "w", encoding="utf-8", newline="") as f:
                    f.write(new)
    if not n:
        sys.exit("FAIL: no page links to styles.css or script.js; the version stamp found nothing.")
    print(f"  ✓ css/js version stamped in {n} pages")


def main():
    if os.environ.get("SOURCE_DATE"):
        print(f"SOURCE_DATE={TODAY} (today pinned)")
    posts, skipped = read_posts()
    print(f"Found {len(posts)} post(s)")
    if skipped:
        sys.exit(f"FAIL: {len(skipped)} post(s) could not be built: "
                 + ", ".join(skipped)
                 + "\nEach would have vanished from the blog index, the feed, "
                   "llms.txt and the sitemap without failing the build. Fix the "
                   "front matter, or rename the file so it no longer ends in .md "
                   "if it is meant to be out. Nothing was written.")

    by_base = {}
    for p in posts:
        by_base.setdefault(p["base"], []).append(p)

    # Render everything first, check, then write, so a build that fails the
    # check leaves nothing behind for anyone to commit by accident.
    out = {}
    for p in posts:
        group = by_base[p["base"]]
        alts = ([(q["lang"], f"{SITE}/blog/{q['slug']}.html") for q in group]
                if len(group) > 1 else None)
        out[f"{p['slug']}.html"] = stamp(build_article(p, alts))

    blog_index = stamp(build_index(posts))
    out["index.html"] = blog_index
    out["feed.xml"] = build_feed(posts)
    check_qa_excluded()
    home_he = stamp(build_home_he(posts))
    out[HOME_HE_OUT] = home_he
    qa = {l: q for l in ("en", "he") for q in [read_qa(l)] if q}
    if len(qa) == 2 and qa["en"]["ids"] != qa["he"]["ids"]:
        sys.exit("FAIL: the English and Hebrew Q&A must have the same question ids in the same order:\n  en "
                 + " ".join(qa["en"]["ids"]) + "\n  he " + " ".join(qa["he"]["ids"]))
    qa_alts = [(l, QA_URL[l]) for l in ("en", "he") if l in qa]
    qa_pages = {l: stamp(build_qa(q, qa_alts if len(qa_alts) > 1 else None, posts)) for l, q in qa.items()}
    for l, page in qa_pages.items():
        out[QA_OUT[l]] = page
    with open(os.path.join(HERE, "..", "index.html"), encoding="utf-8") as fh:
        home_en = fh.read()
    lp_pages = {mod: {l: stamp(mod.build(l, page, SITE, BOOKING, head, foot, ORG_ID))
                      for l, page in (("en", home_en), ("he", home_he))}
                for mod in (landing, parity)}
    for mod, pages in lp_pages.items():
        for l, page in pages.items():
            out[mod.OUT[l]] = page
    out[os.path.join("..", "sitemap.xml")] = build_sitemap(posts, by_base, blog_index, home_he, qa_pages, lp_pages)
    out[os.path.join("..", "llms.txt")] = build_llms(posts, qa)

    check_no_lang_hreflang(out)
    print("  ✓ no ?lang= hreflang cluster")

    for rel, content in out.items():
        write(os.path.join(HERE, rel), content)
    stamp_pages()
    check_links.main()
    for p in posts:
        print(f"  → blog/{p['slug']}.html   [{p['lang']}] {p['title'][:52]}")
    print("  → blog/index.html\n  → blog/feed.xml\n  → he/index.html (Hebrew homepage)"
          + "".join(f"\n  → {QA_OUT[l][3:]}  [{l}] {len(qa[l]['ids'])} questions" for l in qa)
          + "\n  → sitemap.xml (whole site)\n  → llms.txt\nDone.")


if __name__ == "__main__":
    main()
