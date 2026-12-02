"""Builds the public help site (support, privacy, terms; English and Arabic)
from the backend's legal drafts, with every [bracketed] gap filled."""
import html
import re
import sys
from pathlib import Path

DRAFTS = Path(r"E:\STLR\zizo-app\backend\apps\appcontent\legal_drafts.py")
OUT = Path(r"E:\STLR\zizo-legal")
UPDATED_EN, UPDATED_AR = "2 December 2026", "2 ديسمبر 2026"
EMAIL = "stlrdev@st-lr.com"

ns = {}
exec(DRAFTS.read_text(encoding="utf-8"), ns)

FILL_EN = [
    ("[company legal name], [registered address]", "STLR for Information Technology, Cairo, Egypt, for the ZIZO and SHE by ZIZO salons"),
    ("Our SMS provider, [SMS provider], which receives", "Our SMS provider, which receives"),
    ("[DigitalOcean and Cloudflare]", "DigitalOcean and Cloudflare"),
    ("are kept for [number] years where the law requires it", "are kept for as long as Egyptian law requires"),
    ("[on delivery / by card]", "in cash on delivery"),
    ("within [14] days", "within 14 days"),
    ("[to store credit or in cash]", "to store credit or in cash"),
    ("[one year]", "one year"),
    ("[Liability wording to be added by your lawyer.]",
     "We provide the app as it is and are not liable for indirect losses from using it. Nothing in these terms limits rights you have under Egyptian consumer protection law."),
    ("[Egypt]", "the Arab Republic of Egypt"),
    ("[contact email]", EMAIL),
    ("[date]", UPDATED_EN),
    (", [address].", ", Cairo, Egypt."),
]
FILL_AR = [
    ("[الاسم القانوني للشركة]، [العنوان المسجل]", "STLR for Information Technology، القاهرة، مصر، لصالح صالونات ZIZO وSHE by ZIZO"),
    ("مزود الرسائل النصية [اسم المزود]، ويتلقى", "مزود الرسائل النصية، ويتلقى"),
    ("[DigitalOcean وCloudflare]", "DigitalOcean وCloudflare"),
    ("لمدة [عدد] سنوات حيث يلزم القانون", "طوال المدة التي يلزم بها القانون المصري"),
    ("[عند الاستلام / بالبطاقة]", "نقدًا عند الاستلام"),
    ("خلال [14] يومًا", "خلال 14 يومًا"),
    ("[رصيدًا في المتجر أو نقدًا]", "رصيدًا في المتجر أو نقدًا"),
    ("[سنة واحدة]", "سنة واحدة"),
    ("[نص المسؤولية يضيفه محاميك.]",
     "نقدّم التطبيق كما هو، ولا نتحمل مسؤولية الأضرار غير المباشرة الناتجة عن استخدامه. لا يحدّ أي شيء في هذه الشروط من حقوقك وفق قانون حماية المستهلك المصري."),
    ("[جمهورية مصر العربية]", "جمهورية مصر العربية"),
    ("[البريد الإلكتروني للتواصل]", EMAIL),
    ("[التاريخ]", UPDATED_AR),
    ("، [العنوان].", "، القاهرة، مصر."),
]


def fill(text, pairs):
    for old, new in pairs:  # each document has only some of the gaps
        text = text.replace(old, new)
    left = re.findall(r"\[[^\]]+\]", text)
    assert not left, left
    return text


def typeset(text, lang="en"):
    """Typographic apostrophes and quotes for the page (the drafts use straight ones);
    Arabic takes guillemets."""
    text = re.sub(r"(\w)'(\w)", "\\1\u2019\\2", text)
    if lang == "ar":
        return re.sub(r'"([^"\n]+)"', "\u00ab\\1\u00bb", text)
    return re.sub(r'"([^"\n]+)"', "\u201c\\1\u201d", text)


def body_html(text, lang="en"):
    """Drafts' format: blank line between paragraphs, "## " heads, "- " bullets.
    The last paragraph ("Last updated: …") is dropped; the page shows its own."""
    out = []
    text = typeset(text, lang)
    blocks = [b for b in text.replace("\r\n", "\n").split("\n\n") if b.strip()]
    for block in blocks:
        lines = [l.strip() for l in block.strip().split("\n") if l.strip()]
        if lines[0].startswith(("Last updated", "آخر تحديث")):
            continue
        if lines[0].startswith("## "):
            out.append(f"      <h2>{html.escape(lines[0][3:])}</h2>")
            lines = lines[1:]
        if lines and all(l.startswith("- ") for l in lines):
            out.append("      <ul>\n" + "\n".join(f"        <li>{html.escape(l[2:])}</li>" for l in lines) + "\n      </ul>")
        elif lines:
            out.append("      <p>" + " ".join(html.escape(l) for l in lines) + "</p>")
    return "\n".join(out)


UI = {
    "en": {
        "dir": "ltr", "other": "ar", "other_label": "العربية", "prefix": "",
        "nav": [("index.html", "Help"), ("privacy.html", "Privacy"), ("terms.html", "Terms")],
        "updated": f"Updated {UPDATED_EN}",
        "foot": "ZIZO and SHE by ZIZO. The app is run by STLR for Information Technology, Cairo, Egypt.",
        "skip": "Skip to the text",
    },
    "ar": {
        "dir": "rtl", "other": "en", "other_label": "English", "prefix": "../",
        "nav": [("index.html", "المساعدة"), ("privacy.html", "الخصوصية"), ("terms.html", "الشروط")],
        "updated": f"آخر تحديث {UPDATED_AR}",
        "foot": "ZIZO وSHE by ZIZO. يُدار التطبيق من قِبل STLR for Information Technology، القاهرة، مصر.",
        "skip": "انتقل إلى النص",
    },
}

SUPPORT = {
    "en": {
        "title": "Help with the ZIZO app",
        "h1": "Help with the ZIZO app",
        "lead": "Questions about the app, your account or an order? Write to us.",
        "action": f'<a class="action" href="mailto:{EMAIL}">Email {EMAIL}</a>',
        "body": f"""      <h2>Bookings</h2>
      <p>Open Visits in the app to change or cancel a booking, up to the change deadline shown on it. After that, call the branch: its number is on the branch page in the app. You pay for visits at the salon.</p>
      <h2>Shop orders</h2>
      <p>Your orders and their status are in the app. Collection orders wait at the branch until the time shown on the order. Delivery orders are paid in cash on delivery. To return a product, ask within 14 days of receiving it; returns go through the branch.</p>
      <h2>Signing in</h2>
      <p>You sign in with your mobile number and a 4-digit code sent by SMS. If the code doesn’t arrive, wait a minute and ask for a new one.</p>
      <h2>Deleting your account</h2>
      <p>In the app, go to Profile, then Privacy and data, then Delete account. Your name, email, birthday month and mobile number are removed at once. You can also ask us by email.</p>
      <h2>Privacy and terms</h2>
      <p>Read the <a href="privacy.html">privacy policy</a> and the <a href="terms.html">terms of use</a>.</p>""",
    },
    "ar": {
        "title": "المساعدة في تطبيق ZIZO",
        "h1": "المساعدة في تطبيق ZIZO",
        "lead": "لديك سؤال عن التطبيق أو حسابك أو طلب؟ راسلنا.",
        "action": f'<a class="action" href="mailto:{EMAIL}">راسلنا على <span dir="ltr">{EMAIL}</span></a>',
        "body": """      <h2>الحجوزات</h2>
      <p>افتح «زياراتي» في التطبيق لتعديل الحجز أو إلغائه حتى الموعد النهائي الظاهر عليه. بعد ذلك اتصل بالفرع، ورقمه في صفحة الفرع داخل التطبيق. تدفع ثمن الزيارة في الصالون.</p>
      <h2>طلبات المتجر</h2>
      <p>طلباتك وحالتها في التطبيق. تنتظرك طلبات الاستلام في الفرع حتى الموعد الظاهر على الطلب، وتُدفع طلبات التوصيل نقدًا عند الاستلام. لإرجاع منتج اطلب ذلك خلال 14 يومًا من استلامه، ويتم الإرجاع عبر الفرع.</p>
      <h2>تسجيل الدخول</h2>
      <p>تسجّل الدخول برقم هاتفك المحمول ورمز من 4 أرقام يصلك في رسالة نصية. إذا لم يصل الرمز، انتظر دقيقة واطلب رمزًا جديدًا.</p>
      <h2>حذف حسابك</h2>
      <p>في التطبيق، افتح الملف الشخصي ثم الخصوصية والبيانات ثم حذف الحساب. نحذف اسمك وبريدك الإلكتروني وشهر ميلادك ورقم هاتفك فورًا. ويمكنك أيضًا أن تطلب ذلك منا بالبريد الإلكتروني.</p>
      <h2>الخصوصية والشروط</h2>
      <p>اقرأ <a href="privacy.html">سياسة الخصوصية</a> و<a href="terms.html">شروط الاستخدام</a>.</p>""",
    },
}

DOCS = {
    "privacy": {"en": ("Privacy policy", "PRIVACY_EN"), "ar": ("سياسة الخصوصية", "PRIVACY_AR")},
    "terms": {"en": ("Terms of use", "TERMS_EN"), "ar": ("شروط الاستخدام", "TERMS_AR")},
}


def page(lang, file, title, h1, lead_html, body):
    ui = UI[lang]
    p = ui["prefix"]
    nav = "\n".join(
        f'        <a href="{href}"{" aria-current=\"page\"" if href == file else ""}>{label}</a>' for href, label in ui["nav"]
    )
    other_href = (f"ar/{file}" if lang == "en" else f"../{file}")
    return f"""<!doctype html>
<html lang="{lang}" dir="{ui['dir']}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(title)} · ZIZO</title>
  <meta name="description" content="{html.escape(h1)}">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Alexandria:wght@500;800&amp;family=Readex+Pro:wght@400;500&amp;display=swap">
  <link rel="stylesheet" href="{p}site.css">
  <link rel="alternate" hreflang="{ui['other']}" href="{other_href}">
</head>
<body>
  <a class="skip" href="#text">{ui['skip']}</a>
  <header class="bar">
    <div class="wrap bar-row">
      <a class="wordmark" href="index.html">ZIZO</a>
      <nav aria-label="{'Help pages' if lang == 'en' else 'صفحات المساعدة'}">
{nav}
        <a href="{other_href}" lang="{ui['other']}" hreflang="{ui['other']}">{ui['other_label']}</a>
      </nav>
    </div>
  </header>
  <main id="text" class="wrap">
    <article class="doc">
      <h1>{html.escape(h1)}</h1>
      {lead_html}
{body}
    </article>
  </main>
  <footer class="wrap foot">
    <p>{html.escape(ui['foot'])}</p>
    <p><a href="mailto:{EMAIL}" dir="ltr">{EMAIL}</a></p>
  </footer>
</body>
</html>
"""


def main():
    (OUT / "ar").mkdir(parents=True, exist_ok=True)
    for lang in ("en", "ar"):
        base = OUT if lang == "en" else OUT / "ar"
        s = SUPPORT[lang]
        lead = f'<p class="lead">{html.escape(s["lead"])}</p>\n      <p>{s["action"]}</p>'
        (base / "index.html").write_text(page(lang, "index.html", s["title"], s["h1"], lead, s["body"]), encoding="utf-8", newline="\n")
        for slug, langs in DOCS.items():
            title, key = langs[lang]
            text = fill(ns[key], FILL_EN if lang == "en" else FILL_AR)
            lead = f'<p class="updated">{UI[lang]["updated"]}</p>'
            (base / f"{slug}.html").write_text(page(lang, f"{slug}.html", title, title, lead, body_html(text, lang)), encoding="utf-8", newline="\n")
    # The filled text, for the backend's drafts to match.
    filled = {k: fill(ns[k], FILL_EN if k.endswith("_EN") else FILL_AR) for k in ("PRIVACY_EN", "TERMS_EN", "PRIVACY_AR", "TERMS_AR")}
    return filled


if __name__ == "__main__":
    filled = main()
    if "--print" in sys.argv:
        sys.stdout.reconfigure(encoding="utf-8")
        print(filled["TERMS_EN"][-600:])
    print("built", OUT)
