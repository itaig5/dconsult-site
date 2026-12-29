#!/usr/bin/env python3
"""The service page on price gaps between channels: rate-parity/index.html (en) and he.html (he).

build.py calls build(). The fee text is read from the homepage, like landing.py.
The contract lines repeat what the parity article and the Q&A say; change them together.
"""
import html
import json
import os

from landing import TEXT as INDEP, _take

SLUG = "rate-parity"
OUT = {"en": os.path.join("..", SLUG, "index.html"), "he": os.path.join("..", SLUG, "he.html")}

# the picture: (name, what explains the price, place on the line in % from the cheap end, state)
TEXT = {
    "en": {
        "name": "Rate parity",
        "title": "Hotel rate parity: finding price gaps between channels | D Consulting",
        "desc": "The same room at different prices on your website, Booking.com, Expedia and other sites: where the gaps come from, who can close them, and how we work on them with you.",
        "h1": "The same room, a different price on every channel",
        "lead": "A guest compares your website with Booking.com, Expedia and other sites, and finds different prices for the same night. We find where each gap comes from, and work with you to close the ones that can be closed.",
        "pic_h": "One room, one night",
        "pic_note": "Illustration, not a real hotel's prices.",
        "sr": {48: "Cheaper than your website.", 20: "Much cheaper than your website."},
        "cheap": "Cheaper", "dear": "More expensive",
        "pic": [("Your website", "The price you set", 72, "base"),
                ("Booking site A", "A discount for mobile users", 48, "gap"),
                ("Booking site B", "Same price, but no free cancellation", 72, "terms"),
                ("A site you don't work with", "A rate you gave a wholesaler", 20, "gap")],
        "why_h": "Where price gaps come from",
        "why_lead": "Not every gap is a mistake, and not every gap can be closed by you. The first question is who controls it.",
        "why": [("You control it", [
                    ("Promotions that add up", "A mobile, member or seasonal discount runs on one channel only, or on top of another discount."),
                    ("A price changed by hand", "Someone updated one channel directly, and the others kept the old price."),
                    ("Terms that differ", "The price is the same, but one channel includes breakfast or free cancellation and the other does not.")]),
                ("The channel controls it", [
                    ("A discount the channel pays for", "The booking site lowers the price the guest sees out of its own commission or budget. In some countries, check whether you opted in."),
                    ("A different display", "One site shows the price with taxes and another without, or converts it at a different exchange rate.")]),
                ("Someone else controls it", [
                    ("A wholesaler's rate sold to the public", "A price you gave for packages or agents turns up on a site you have no contract with. This is settled with the wholesaler.")])],
        "work_h": "How we work on it",
        "work": [("Compare", "The same stay on every channel", "The same room, dates, number of guests and cancellation terms, on a computer and on a phone. Otherwise the comparison is misleading."),
                 ("Trace", "The source of each gap", "We check the promotions, the rate plans and the channel manager to see where the price changed."),
                 ("Fix", "What can be fixed", "We correct the setup together with you, and contact the booking site when the gap is on its side."),
                 ("Recheck", "The same stay again", "We run the same comparison after the change, to see that the gap has closed and no new one has opened.")],
        "law_h": "Can your own website be cheaper?",
        "law_lead": "That depends on the platform, the country and the contract you signed.",
        "law": [("Booking.com in the European Economic Area and Switzerland", "No equal-price requirement. Your website may be cheaper than Booking.com, as long as the prices you give Booking.com are not inflated."),
                ("Booking.com in Israel and the UK", "Your public website and app may not be cheaper than Booking.com, or offer better terms."),
                ("Expedia", "Most of the contract versions we read still require the price and terms on Expedia to be at least as good as the public ones on your website. This applies in Europe and Israel too, unless your local law says otherwise.")],
        "law_src": 'Based on contract terms we read in October 2026. This is not legal advice: check your own contract and local law. Other countries have <a href="../qa/#wide-narrow-parity">different rules</a>. More in <a href="../blog/parity-split.html">the article on rate parity</a> and in the <a href="../qa/#parity-israel">Q&amp;A</a>.',
        "scope_h": "Part of ongoing work",
        "scope": "We work on price gaps as part of managing your prices and sales channels.",
    },
    "he": {
        "name": "פערי מחירים",
        "title": "פערי מחירים בין ערוצי המכירה של המלון | D Consulting",
        "desc": "אותו חדר במחירים שונים באתר שלכם, ב-Booking.com, ב-Expedia ובאתרים אחרים: מאיפה מגיעים הפערים, מי יכול לסגור אותם, ואיך אנחנו מטפלים בהם יחד איתכם.",
        "h1": "אותו חדר, מחיר אחר בכל ערוץ",
        "lead": "אורח משווה בין האתר שלכם, Booking.com, Expedia ואתרים אחרים, ומוצא מחירים שונים לאותו לילה. אנחנו מאתרים מאיפה מגיע כל פער, וסוגרים יחד איתכם את הפערים שאפשר לסגור.",
        "pic_h": "חדר אחד, לילה אחד",
        "pic_note": "המחשה, לא מחירים של מלון אמיתי.",
        "sr": {48: "זול יותר מהאתר שלכם.", 20: "זול בהרבה מהאתר שלכם."},
        "cheap": "זול יותר", "dear": "יקר יותר",
        "pic": [("האתר שלכם", "המחיר שקבעתם", 72, "base"),
                ("אתר הזמנות א׳", "הנחה למי שמזמין בטלפון הנייד", 48, "gap"),
                ("אתר הזמנות ב׳", "אותו מחיר, אבל בלי ביטול חינם", 72, "terms"),
                ("אתר שאתם לא עובדים איתו", "מחיר שנתתם לסיטונאי", 20, "gap")],
        "why_h": "מאיפה מגיעים פערי המחירים",
        "why_lead": "לא כל פער הוא טעות, ולא כל פער תלוי בכם. קודם כול צריך לברר מי שולט בו.",
        "why": [("בשליטתכם", [
                    ("מבצעים שמצטברים", "הנחת מובייל, הנחה לחברי מועדון או הנחה עונתית פועלת רק בערוץ אחד, או מצטברת להנחה אחרת."),
                    ("מחיר שעודכן ידנית", "מישהו עדכן ערוץ אחד ישירות, ובשאר הערוצים נשאר המחיר הישן."),
                    ("תנאים שונים", "המחיר זהה, אבל בערוץ אחד הוא כולל ארוחת בוקר או ביטול חינם, ובאחר לא.")]),
                ("בשליטת הערוץ", [
                    ("הנחה שהערוץ מממן", "אתר ההזמנות מוריד את המחיר שהאורח רואה, על חשבון העמלה או התקציב שלו. בחלק מהמדינות כדאי לבדוק אם הצטרפתם לזה בעצמכם."),
                    ("תצוגה שונה", "אתר אחד מציג מחיר כולל מיסים ואתר אחר בלי, או מחשב אחרת את ההמרה למטבע של האורח.")]),
                ("בשליטת גורם אחר", [
                    ("מחיר לסיטונאי שנמכר לציבור", "מחיר שנתתם לחבילות או לסוכנים מופיע באתר שאין לכם איתו חוזה. מטפלים בזה מול הסיטונאי.")])],
        "work_h": "איך אנחנו עובדים",
        "work": [("משווים", "אותה שהייה בכל הערוצים", "אותו חדר, אותם תאריכים, אותו מספר אורחים ואותם תנאי ביטול, במחשב ובטלפון. בלי זה ההשוואה מטעה."),
                 ("מאתרים", "את המקור של כל פער", "בודקים את המבצעים, את תוכניות המחיר ואת הצ'אנל מנג'ר, ורואים איפה המחיר השתנה."),
                 ("מתקנים", "את מה שאפשר לתקן", "מתקנים את ההגדרות יחד איתכם, ופונים לאתר ההזמנות כשהפער נמצא בצד שלו."),
                 ("בודקים שוב", "את אותה שהייה", "חוזרים על אותה השוואה אחרי השינוי, כדי לראות שהפער נסגר ושלא נפתח פער חדש.")],
        "law_h": "האם האתר שלכם יכול להיות זול יותר?",
        "law_lead": "זה תלוי בפלטפורמה, במדינה ובחוזה שחתמתם עליו.",
        "law": [("Booking.com באזור הכלכלי האירופי ובשווייץ", "אין דרישה למחיר זהה. באתר שלכם מותר למכור בזול יותר מאשר ב-Booking.com, כל עוד לא מנפחים את המחירים שמעבירים אליה."),
                ("Booking.com בישראל ובבריטניה", "באתר הציבורי ובאפליקציה שלכם אסור למכור בזול יותר מאשר ב-Booking.com, או לתת תנאים טובים יותר."),
                ("Expedia", "ברוב גרסאות החוזה שקראנו, המחיר והתנאים ב-Expedia עדיין צריכים להיות זהים לאלה שמוצגים לכולם באתר שלכם, או טובים מהם. זה חל גם באירופה ובישראל, אלא אם החוק במדינה שלכם אומר אחרת.")],
        "law_src": 'על סמך תנאי החוזים שקראנו באוקטובר 2026. זה לא ייעוץ משפטי: בדקו את החוזה שלכם ואת החוק במדינה שלכם. במדינות אחרות <a href="../qa/he.html#wide-narrow-parity">הכללים שונים</a>. הרחבה ב<a href="../blog/parity-split-he.html">מאמר על המחיר הזהה</a> וב<a href="../qa/he.html#parity-israel">שאלות ותשובות</a>.',
        "scope_h": "חלק מהעבודה השוטפת",
        "scope": "אנחנו מטפלים בפערי מחירים כחלק מניהול המחירים וערוצי המכירה שלכם.",
    },
}


def build(lang, home, site, booking, head, foot, org_id):
    """`home` is the finished homepage in the same language."""
    t, i, e = TEXT[lang], INDEP[lang], html.escape
    url = {"en": f"{site}/{SLUG}/", "he": f"{site}/{SLUG}/he.html"}
    # the comma is the natural place to break the headline
    first, rest = t["h1"].split(", ", 1)
    h1 = f'{e(first)}, <span class="lp__part">{e(rest)}</span>'
    fee = _take(home, r'data-i18n="engage\.1\.p">(.*?)</p>', "the fee text")
    btn = (f'<a class="btn btn--primary" href="{booking[lang]}" target="_blank" rel="noopener" '
           f'data-cta="booking">{e(i["cta"])}</a>')
    pic = "\n".join(
        f'          <li class="gap__row gap__row--{k}"><span class="gap__name">{e(n)}<span class="lp__sr">: {e(t["sr"].get(x, ""))} </span></span>'
        f'<span class="gap__track" aria-hidden="true"><i style="inset-inline-start:{x}%"></i></span>'
        f'<span class="gap__why">{e(w)}</span></li>' for n, w, x, k in t["pic"])
    why = "\n".join(
        f'        <div class="who"><h3 class="who__h">{e(h)}</h3><dl>'
        + "".join(f"<div><dt>{e(a)}</dt><dd>{e(b)}</dd></div>" for a, b in rows) + "</dl></div>"
        for h, rows in t["why"])
    work = "\n".join(
        f'        <li class="lp__row"><p class="lp__when">{e(w)}</p><h3 class="lp__what">{e(n)}</h3><p class="lp__how">{e(d)}</p></li>'
        for w, n, d in t["work"])
    law = "\n".join(f"        <div><dt>{e(a)}</dt><dd>{e(b)}</dd></div>" for a, b in t["law"])
    for site_name in ("ב-Booking.com", "ב-Expedia"):
        law = law.replace(site_name, f'<span class="lp__nw">{site_name}</span>')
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
        <h1 class="lp__title">{h1}</h1>
        <p class="lp__lead">{e(t['lead'])}</p>
        <div class="lp__cta">{btn}<span class="lp__note">{e(i['note'])}</span></div>
      </div>
      <figure class="lp__signs gap">
        <h2 class="lp__signs-h">{e(t['pic_h'])}</h2>
        <p class="gap__axis" aria-hidden="true"><span>{e(t['cheap'])}</span><span>{e(t['dear'])}</span></p>
        <ul>
{pic}
        </ul>
        <figcaption class="gap__note">{e(t['pic_note'])}</figcaption>
      </figure>
    </div>
  </section>
  <section class="section section--alt">
    <div class="container">
      <h2 class="h2 lp__h2">{e(t['why_h'])}</h2>
      <p class="lp__lead">{e(t['why_lead'])}</p>
      <div class="whos">
{why}
      </div>
    </div>
  </section>
  <section class="section">
    <div class="container">
      <h2 class="h2 cases__h2">{e(t['work_h'])}</h2>
      <ul class="lp__work">
{work}
      </ul>
    </div>
  </section>
  <section class="section section--alt">
    <div class="container">
      <h2 class="h2 lp__h2">{e(t['law_h'])}</h2>
      <p class="lp__lead">{e(t['law_lead'])}</p>
      <dl class="law">
{law}
      </dl>
      <p class="law__src">{t['law_src']}</p>
    </div>
  </section>
  <section class="section">
    <div class="container lp__start">
      <div>
        <h2 class="h2">{e(i['start_h'])}</h2>
        <p class="lp__lead">{e(i['start']).replace("2-3", '<span class="lp__nw">2-3</span>')}</p>
        {btn}
      </div>
      <div class="lp__fee">
        <h3 class="lp__what">{e(t['scope_h'])}</h3>
        <p class="lp__how">{e(t['scope'])}</p>
        <h3 class="lp__what lp__what--next">{e(i['fee_h'])}</h3>
        <p class="lp__how">{fee}</p>
      </div>
    </div>
  </section>
</main>
<script type="application/ld+json">
{schema}
</script>
""" + foot(lang, insights_href="../blog/")
