#!/usr/bin/env python3
"""The page for independent hotels: independent-hotels/index.html (en) and he.html (he).

build.py calls build(). The result examples and the fee text are read from the
homepage and script.js, so they have one source and cannot drift apart.
"""
import html
import json
import os
import re
import sys

SLUG = "independent-hotels"
OUT = {"en": os.path.join("..", SLUG, "index.html"), "he": os.path.join("..", SLUG, "he.html")}

TEXT = {
    "en": {
        "name": "Independent hotels",
        "title": "Revenue management for independent hotels | D Consulting",
        "desc": "Ongoing revenue management for independent hotels without a revenue manager: weekly booking checks, prices and sales channels, managed together with you.",
        "h1": "Revenue management for independent hotels without a revenue manager",
        "lead": "In many small hotels, the owner or general manager sets the prices on top of many other jobs. We track your bookings every week and manage prices and sales channels together with you. Our work includes hotels in Greece and Cyprus.",
        "cta": "Book a consultation",
        "note": "30 minutes, no commitment.",
        "signs_h": "Signs it is time to get help",
        "signs": ["Prices are set once a season and then left alone.",
                  "Nobody can say how next month's bookings compare with the same point last year.",
                  "The hotel sells on several channels, and the prices differ without anyone having decided they should.",
                  "Occupancy is high in season, but revenue does not rise with it."],
        "work_h": "What we do, and when",
        "work": [("At the start", "Plan and budget", "We learn your hotel, market, guests and goals, and build a detailed marketing and revenue plan with a budget."),
                 ("Every week", "Bookings and prices", "We compare your bookings with the same point last year, adjust prices accordingly, and send you a weekly report."),
                 ("Every two weeks", "A meeting with you", "We go over the bookings together and decide on the next steps."),
                 ("Every month", "A detailed report", "Channel performance, room-type mix and commission.")],
        "start_h": "It starts with a 30-minute call",
        "start": "We'll look at your current sales channels and identify 2-3 revenue opportunities. If we're a good fit, we'll recommend a next step.",
        "fee_h": "How the fee is set",
    },
    "he": {
        "name": "מלונות עצמאיים",
        "title": "ניהול תשואה למלונות עצמאיים | D Consulting",
        "desc": "ניהול תשואה שוטף למלונות עצמאיים שאין להם מנהל תשואה: מעקב שבועי אחרי ההזמנות וניהול המחירים וערוצי המכירה, יחד איתכם.",
        "h1": "ניהול תשואה למלונות עצמאיים שאין להם מנהל תשואה",
        "lead": "בהרבה מלונות קטנים, הבעלים או מנהל המלון קובעים את המחירים לצד הרבה משימות אחרות. אנחנו עוקבים אחרי ההזמנות שלכם בכל שבוע, ומנהלים יחד איתכם את המחירים ואת ערוצי המכירה.",
        "cta": "קבעו שיחת ייעוץ",
        "note": "30 דקות, בלי התחייבות.",
        "signs_h": "סימנים לכך שכדאי לבקש עזרה",
        "signs": ["המחירים נקבעים פעם בעונה ולא זזים.",
                  "אף אחד לא יודע אם לחודש הבא יש יותר או פחות הזמנות מאשר באותה נקודה בשנה שעברה.",
                  "המלון נמכר בכמה ערוצים, והמחירים בהם שונים בלי שמישהו החליט על כך.",
                  "התפוסה גבוהה בעונה, אבל ההכנסה לא עולה איתה."],
        "work_h": "מה אנחנו עושים, ומתי",
        "work": [("בהתחלה", "תכנית ותקציב", "לומדים את המלון, השוק, האורחים והיעדים שלכם, ובונים תכנית שיווק והכנסות מפורטת עם תקציב."),
                 ("בכל שבוע", "הזמנות ומחירים", "משווים את ההזמנות למה שהיה באותה נקודה בשנה שעברה, מעדכנים את המחירים בהתאם ושולחים לכם דוח שבועי."),
                 ("פעם בשבועיים", "פגישה איתכם", "עוברים יחד על ההזמנות ומחליטים על הצעדים הבאים."),
                 ("בכל חודש", "דוח מפורט", "הביצועים של כל ערוץ מכירה, תמהיל סוגי החדרים והעמלות.")],
        "start_h": "מתחילים בשיחה של 30 דקות",
        "start": "נעבור על ערוצי המכירה הנוכחיים שלכם ונזהה 2-3 הזדמנויות להגדלת ההכנסות. אם נראה שאנחנו מתאימים, נציע את הצעד הבא.",
        "fee_h": "איך נקבע התשלום",
    },
}


def _take(page, pattern, what):
    m = re.search(pattern, page, re.S)
    if not m:
        sys.exit(f"FAIL: {SLUG}: {what} was not found on the homepage; index.html changed shape.")
    return m.group(1)


def build(lang, home, site, booking, head, foot, org_id):
    """`home` is the finished homepage in the same language."""
    t, e = TEXT[lang], html.escape
    url = {"en": f"{site}/{SLUG}/", "he": f"{site}/{SLUG}/he.html"}
    cases = _take(home, r'(<div class="cases__list">.*?</article>\s*</div>)\s*</div>\s*</section>', "the examples")
    cases_h = _take(home, r'<h2 class="h2 cases__h2"[^>]*>(.*?)</h2>', "the examples heading")
    fee = _take(home, r'data-i18n="engage\.1\.p">(.*?)</p>', "the fee text")
    if cases.count("<article") != 2:
        sys.exit(f"FAIL: {SLUG}: expected 2 result examples, found {cases.count('<article')}.")
    cases = re.sub(r' data-i18n="[^"]*"', "", cases)
    btn = (f'<a class="btn btn--primary" href="{booking[lang]}" target="_blank" rel="noopener" '
           f'data-cta="booking">{e(t["cta"])}</a>')
    signs = "\n".join(f"          <li>{e(s)}</li>" for s in t["signs"])
    work = "\n".join(
        f'        <li class="lp__row"><p class="lp__when">{e(w)}</p><h3 class="lp__what">{e(n)}</h3><p class="lp__how">{e(d)}</p></li>'
        for w, n, d in t["work"])
    schema = json.dumps({
        "@context": "https://schema.org", "@type": "Service", "@id": f"{url[lang]}#service",
        "name": t["title"].split(" | ")[0], "description": t["desc"], "url": url[lang],
        "provider": {"@type": "Organization", "@id": org_id, "name": "D Consulting", "url": f"{site}/"},
    }, ensure_ascii=False, indent=1)
    top = head(t["title"], t["desc"], lang, url[lang], alts=[("en", url["en"]), ("he", url["he"])],
               switch="he.html" if lang == "en" else "./", body_attrs=f' data-post="({SLUG})"',
               insights_href="../blog/", crumb=("./" if lang == "en" else "he.html", t["name"]))
    top = top.replace('<meta property="og:type" content="article">', '<meta property="og:type" content="website">', 1)
    return top + f"""<main class="lp">
  <section class="lp__top">
    <div class="container lp__grid">
      <div class="lp__copy">
        <h1 class="lp__title">{e(t['h1']).replace("שאין להם", "שאין&nbsp;להם")}</h1>
        <p class="lp__lead">{e(t['lead'])}</p>
        <div class="lp__cta">{btn}<span class="lp__note">{e(t['note'])}</span></div>
      </div>
      <div class="lp__signs">
        <h2 class="lp__signs-h">{e(t['signs_h'])}</h2>
        <ul>
{signs}
        </ul>
      </div>
    </div>
  </section>
  <section class="section section--alt">
    <div class="container">
      <h2 class="h2 cases__h2">{e(t['work_h'])}</h2>
      <ul class="lp__work">
{work}
      </ul>
    </div>
  </section>
  <section class="section cases">
    <div class="container">
      <h2 class="h2 cases__h2">{cases_h}</h2>
      {cases}
    </div>
  </section>
  <section class="section section--alt">
    <div class="container lp__start">
      <div>
        <h2 class="h2">{e(t['start_h'])}</h2>
        <p class="lp__lead">{e(t['start']).replace("2-3", '<span class="lp__nw">2-3</span>')}</p>
        {btn}
      </div>
      <div class="lp__fee">
        <h3 class="lp__what">{e(t['fee_h'])}</h3>
        <p class="lp__how">{fee}</p>
      </div>
    </div>
  </section>
</main>
<script type="application/ld+json">
{schema}
</script>
""" + foot(lang, insights_href="../blog/")
