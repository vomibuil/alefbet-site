# -*- coding: utf-8 -*-
"""Общий шаблон для всех SEO-разделов alefbet.tech (slovar, dictionary, sleng, temy, alfavit, glagoly)."""
import html, json as _json, os, re

SITE = "https://alefbet.tech"
APP_URL = "https://apps.apple.com/app/alefbet-hebrew-dictionary/id6782951189"
# Provider token из ASC (Аналитика → Источники → «Создать ссылку кампании»); пусто — без pt
PROVIDER_TOKEN = "129064266"

def app_url(ct):
    """Ссылка на App Store с меткой кампании (ct), видна в ASC → Источники."""
    pt = f"pt={PROVIDER_TOKEN}&" if PROVIDER_TOKEN else ""
    return f"https://apps.apple.com/app/id6782951189?{pt}ct={ct}&mt=8"
APP_ID = "6782951189"
WORDS_JSON = os.path.join(os.path.dirname(__file__), "..", "HebrewTranslator", "Words.json")
AUDIO_DIR = os.path.join(os.path.dirname(__file__), "audio", "w")

POS_RU = {
    "noun": "существительное", "verb": "глагол", "adjective": "прилагательное",
    "adverb": "наречие", "pronoun": "местоимение", "preposition": "предлог",
    "conjunction": "союз", "interjection": "междометие", "numeral": "числительное",
    "particle": "частица", "phrase": "выражение", "other": "другое",
}

TRANSLIT = {
    "а": "a", "б": "b", "в": "v", "г": "g", "д": "d", "е": "e", "ё": "yo", "ж": "zh",
    "з": "z", "и": "i", "й": "y", "к": "k", "л": "l", "м": "m", "н": "n", "о": "o",
    "п": "p", "р": "r", "с": "s", "т": "t", "у": "u", "ф": "f", "х": "h", "ц": "ts",
    "ч": "ch", "ш": "sh", "щ": "sch", "ъ": "", "ы": "y", "ь": "", "э": "e", "ю": "yu", "я": "ya",
}

def esc(s):
    return html.escape(s or "", quote=True)

def slugify(ru):
    s = (ru or "").lower().strip()
    s = "".join(TRANSLIT.get(ch, ch) for ch in s)
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    if s == "index":
        s = "index-slovo"
    return s or "slovo"

def first_ru(ru):
    return re.split(r"[,;(]", ru or "")[0].strip()

CARD_DIR = os.path.join(os.path.dirname(__file__), "img", "w")

def card_url(word_id):
    """Картинка-карточка слова для превью (tools/make_cards.py), если она уже есть."""
    return f"{SITE}/img/w/{word_id}.jpg" if word_id and os.path.exists(os.path.join(CARD_DIR, f"{word_id}.jpg")) else None

def has_audio(word_id):
    return bool(word_id) and os.path.exists(os.path.join(AUDIO_DIR, f"{word_id}.m4a"))

def audio_button(word_id, root="..", lang="ru"):
    """Кнопка озвучки; root — путь от страницы до корня сайта."""
    if not has_audio(word_id):
        return ""
    label = "Слушать произношение" if lang == "ru" else "Listen"
    return (f'<button class="play" type="button" aria-label="{label}" '
            f'onclick="pl(this,\'{root}/audio/w/{word_id}.m4a\')">'
            f'<svg viewBox="0 0 24 24" width="20" height="20" fill="currentColor"><path d="M8 5.5v13l11-6.5z"/></svg>'
            f'</button>')

AUDIO_JS = """<script>
var _a;function pl(b,src){if(_a){_a.pause();}_a=new Audio(src);_a.play();
b.classList.add('playing');_a.onended=function(){b.classList.remove('playing');};}
</script>"""

APPLE_SVG = '<svg width="22" height="22" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M18.71 19.5c-.83 1.24-1.71 2.45-3.05 2.47-1.34.03-1.77-.79-3.29-.79-1.53 0-2 .77-3.27.82-1.31.05-2.3-1.32-3.14-2.53C4.25 17 2.94 12.45 4.7 9.39c.87-1.52 2.43-2.48 4.12-2.51 1.28-.02 2.5.87 3.29.87.78 0 2.26-1.07 3.8-.91.65.03 2.47.26 3.64 1.98-.09.06-2.17 1.28-2.15 3.81.03 3.02 2.65 4.03 2.68 4.04-.03.07-.42 1.44-1.38 2.83M13 3.5c.73-.83 1.94-1.46 2.94-1.5.13 1.17-.34 2.35-1.04 3.19-.69.85-1.83 1.51-2.95 1.42-.15-1.15.41-2.35 1.05-3.11z"/></svg>'

def badge(lang="ru"):
    top = "Загрузите в" if lang == "ru" else "Download on the"
    return (f'<a class="as-badge" href="{APP_URL}">{APPLE_SVG}'
            f'<span class="as-badge-text"><span class="as-badge-top">{top}</span>'
            f'<span class="as-badge-bottom">App Store</span></span></a>')

def cta(lang="ru"):
    if lang == "ru":
        text = ("<strong>AlefBet</strong> — словарь иврита в вашем кармане: 12 700+ слов с огласовками, "
                "корни, спряжения глаголов и флешкарты. Работает офлайн.")
    else:
        text = ("<strong>AlefBet</strong> — the Hebrew dictionary in your pocket: 12,700+ words with nikkud, "
                "roots, verb conjugations and flashcards. Works offline.")
    return (f'<aside class="cta-band"><span class="cta-band-alef" aria-hidden="true">א</span>'
            f'<div class="cta-band-inner"><p>{text}</p>{badge(lang)}</div></aside>')

NAV_RU = [("/slovar/", "Словарь"), ("/temy/", "Темы"), ("/sleng/", "Сленг"),
          ("/alfavit/", "Алфавит"), ("/glagoly/", "Глаголы")]
NAV_EN = [("/dictionary/", "Dictionary"), ("/en/hebrew-alphabet.html", "Alphabet"),
          ("/en/hebrew-greetings.html", "Greetings"), ("/en/hebrew-numbers.html", "Numbers")]
FOOT_RU = [("/slovar/", "Словарь"), ("/temy/", "Темы"), ("/sleng/", "Сленг"), ("/alfavit/", "Алфавит"),
           ("/glagoly/", "Глаголы"), ("/dictionary/", "Dictionary"), ("/privacy.html", "Privacy"),
           ("/terms.html", "Terms"), ("/support.html", "Support")]
FOOT_EN = [("/dictionary/", "Hebrew dictionary"), ("/en/hebrew-alphabet.html", "Hebrew alphabet"),
           ("/en/hebrew-numbers.html", "Numbers"), ("/en/days-of-the-week-in-hebrew.html", "Days of the week"),
           ("/en/colors-in-hebrew.html", "Colors"), ("/en/hebrew-greetings.html", "Greetings"),
           ("/en/family-in-hebrew.html", "Family"), ("/slovar/", "Русский"), ("/privacy.html", "Privacy"),
           ("/terms.html", "Terms"), ("/support.html", "Support")]

def nav_html(lang, root="..", nav=None):
    items = nav if nav is not None else (NAV_RU if lang == "ru" else NAV_EN)
    return "".join(f'<li><a href="{root}{href}">{label}</a></li>' for href, label in items)

def foot_html(lang, root=".."):
    return "".join(f'\n            <li><a href="{root}{href}">{label}</a></li>'
                   for href, label in (FOOT_RU if lang == "ru" else FOOT_EN))

def search_box(lang, root=".."):
    """Поиск по словам сайта: search.js подгружает search.json при первом обращении к полю."""
    ph, label, ex = (("Слово на русском, иврите или транскрипцией", "Поиск по словарю",
                      ("вода", "שלום", "тода", "писать")) if lang == "ru" else
                     ("Type English, Hebrew or how it sounds", "Search the Hebrew dictionary",
                      ("water", "שלום", "toda", "to write")))
    chips = "".join(f'<button type="button" class="ds-ex"><bdi>{e}</bdi></button>' for e in ex)
    return f"""<form class="ds" role="search" data-lang="{lang}" data-root="{root}" action="./" method="get">
      <input class="ds-input" type="search" name="q" dir="auto" autocomplete="off" autocapitalize="off" spellcheck="false" placeholder="{ph}" aria-label="{label}">
      <div class="ds-hints">{chips}</div>
      <div class="ds-out" aria-live="polite"></div>
    </form>
    <script src="{root}/search.js" defer></script>"""

def og_tags(lang, title, desc, url, img=None):
    """Превью ссылки в Telegram, WhatsApp, соцсетях: общая картинка, заголовок и описание страницы."""
    img = img or f"{SITE}/img/v16/og_{'ru' if lang == 'ru' else 'en'}.png"
    loc = "ru_RU" if lang == "ru" else "en_US"
    return f"""
    <meta property="og:type" content="article">
    <meta property="og:site_name" content="AlefBet">
    <meta property="og:locale" content="{loc}">
    <meta property="og:title" content="{esc(title)}">
    <meta property="og:description" content="{esc(desc)}">
    <meta property="og:url" content="{url}">
    <meta property="og:image" content="{img}">
    <meta property="og:image:width" content="1200">
    <meta property="og:image:height" content="630">
    <meta name="twitter:card" content="summary_large_image">"""

def shell(*, lang, title, desc, canonical, body, root="..", alternates="", jsonld=None, nav=None, og_image=None):
    """Каркас страницы. body — содержимое <main>, root — относительный путь к корню."""
    nav_links = nav_html(lang, root, nav)
    dl = "Скачать" if lang == "ru" else "Download"
    ld = ""
    if jsonld:
        blocks = jsonld if isinstance(jsonld, list) else [jsonld]
        ld = "".join(f'<script type="application/ld+json">{_json.dumps(b, ensure_ascii=False)}</script>'
                     for b in blocks)
    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{esc(title)}</title>
    <meta name="description" content="{esc(desc)}">
    <meta name="apple-itunes-app" content="app-id={APP_ID}">
    <link rel="canonical" href="{canonical}">{alternates}{og_tags(lang, title, desc, canonical, og_image)}
    <link rel="icon" type="image/png" href="{root}/logo.png">
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Rubik:wght@400;500;600;700&family=Noto+Sans+Hebrew:wght@300;400&display=swap">
    <link rel="stylesheet" href="{root}/styles.css">
    <link rel="stylesheet" href="{root}/site.css">{ld}
</head>
<body>

<nav>
    <div class="nav-inner">
        <a href="{root}/{'en/' if lang == 'en' else ''}index.html" class="logo">
            <img class="logo-icon" src="{root}/logo.png" alt="AlefBet logo" width="38" height="38">
            <span class="logo-text">AlefBet</span>
        </a>
        <ul class="nav-links">{nav_links}</ul>
        <a href="{APP_URL}" class="btn-nav-dl">{dl}</a>
    </div>
</nav>

<main class="sl-main">
{body}
</main>

<footer>
    <div class="footer-inner">
        <span class="footer-copy">&copy; 2026 Ilia Liubimov. All rights reserved.</span>
        <ul class="footer-links">{foot_html(lang, root)}
        </ul>
    </div>
</footer>
{AUDIO_JS}
</body>
</html>"""

def breadcrumb_ld(items):
    """items: [(name, url|None)] — последний без url."""
    return {
        "@context": "https://schema.org", "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": name,
             **({"item": url} if url else {})}
            for i, (name, url) in enumerate(items)
        ],
    }

def faq_ld(pairs):
    """pairs: [(вопрос, ответ)]"""
    return {
        "@context": "https://schema.org", "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": q,
             "acceptedAnswer": {"@type": "Answer", "text": a}}
            for q, a in pairs
        ],
    }

def word_card(*, he, main, tr, sub="", chips=(), root_chip="", word_id=None, site_root="..", lang="ru"):
    """Фирменная карточка-флешкарта с призрачной буквой и озвучкой."""
    ghost = next((ch for ch in (he or "") if "א" <= ch <= "ת"), "א")
    chips_html = "".join(f'<span class="sl-chip">{esc(c)}</span>' for c in chips if c)
    sub_html = f'<div class="sl-en">{esc(sub)}</div>' if sub else ""
    root_html = ""
    if root_chip:
        root_html = (f'<div class="sl-root"><span class="sl-root-label">{"Корень" if lang == "ru" else "Root"} · שורש</span>'
                     f'<span lang="he" dir="rtl">{esc(root_chip)}</span></div>')
    return f"""<div class="sl-card">
        <span class="sl-ghost" aria-hidden="true">{ghost}</span>
        <div class="sl-chips">{chips_html}</div>
        <div class="sl-he-row"><span class="sl-he" lang="he" dir="rtl">{esc(he)}</span>{audio_button(word_id, site_root, lang)}</div>
        <div class="sl-ru">{esc(main)}</div>
        <div class="sl-tr">{esc(tr)}</div>{sub_html}{root_html}
      </div>"""


# ---------- углубление страниц слов (29.12.2026): данные Words.json, которые раньше не выводились ----------
GENDER = {"ru": {"m": "м. р.", "f": "ж. р."}, "en": {"m": "masculine", "f": "feminine"}}
REGISTER = {"ru": {"colloquial": "разговорное", "formal": "книжное", "slang": "сленг"},
            "en": {"colloquial": "colloquial", "formal": "formal", "slang": "slang"}}

def extra_chips(w, lang):
    return [GENDER[lang].get(w.get("gender") or ""), REGISTER[lang].get(w.get("register") or "")]

def word_extras(w, lang, short):
    """(html, faq) — формы, другие переводы, расшифровка; faq совпадает с видимым текстом."""
    ru = lang == "ru"
    out, faq = "", []
    he = w["he"]
    if w.get("pos") == "noun" and w.get("plural"):
        g = {"m": "мужского рода" if ru else "masculine", "f": "женского рода" if ru else "feminine"}.get(w.get("gender") or "")
        out += (f'\n      <h2>{"Единственное и множественное число" if ru else "Singular and plural"}</h2>'
                f'<div class="gd-scroll"><table class="gd-table"><tbody>'
                f'<tr><td>{"Ед. число" if ru else "Singular"}</td><td><span lang="he" dir="rtl">{esc(he)}</span></td></tr>'
                f'<tr><td>{"Мн. число" if ru else "Plural"}</td><td><span lang="he" dir="rtl">{esc(w["plural"])}</span></td></tr>'
                f'</tbody></table></div>')
        if ru:
            a = f"Во множественном числе «{short}» на иврите — {w['plural']}." + (f" Существительное {g}." if g else "")
            faq.append((f"Как будет «{short}» во множественном числе на иврите?", a))
        else:
            a = f"The plural of {he} (“{short}”) is {w['plural']}." + (f" The noun is {g}." if g else "")
            faq.append((f"What is the plural of “{short}” in Hebrew?", a))
    forms = w.get("forms") or {}
    if w.get("pos") == "adjective" and forms.get("fs"):
        cell = lambda x: f'<td><span lang="he" dir="rtl">{esc(x)}</span></td>' if x else "<td>—</td>"
        hd = ("", "Ед. число", "Мн. число") if ru else ("", "Singular", "Plural")
        out += (f'\n      <h2>{"Формы прилагательного" if ru else "Adjective forms"}</h2>'
                f'<div class="gd-scroll"><table class="gd-table"><thead><tr>' + "".join(f"<th>{h}</th>" for h in hd) +
                f'</tr></thead><tbody><tr><td>{"Муж. род" if ru else "Masculine"}</td>{cell(he)}{cell(forms.get("mp"))}</tr>'
                f'<tr><td>{"Жен. род" if ru else "Feminine"}</td>{cell(forms["fs"])}{cell(forms.get("fp"))}</tr></tbody></table></div>')
        if ru:
            faq.append((f"Как будет «{short}» в женском роде на иврите?",
                        f"В женском роде — {forms['fs']}" + (f", во множественном числе — {forms['mp']} (м. р.) и {forms['fp']} (ж. р.)." if forms.get("mp") and forms.get("fp") else ".")))
        else:
            faq.append((f"What is the feminine form of “{short}” in Hebrew?",
                        f"The feminine is {forms['fs']}" + (f"; the plurals are {forms['mp']} (masculine) and {forms['fp']} (feminine)." if forms.get("mp") and forms.get("fp") else ".")))
    alts = w.get("ru_alt" if ru else "en_alt") or []
    if alts:
        out += f'\n      <p class="sl-note">{"Ещё переводят как" if ru else "Also translated as"}: {esc(", ".join(alts))}.</p>'
    if w.get("expansion"):
        out += f'\n      <p class="sl-note">{"Расшифровка" if ru else "Stands for"}: <bdi lang="he" dir="rtl">{esc(w["expansion"])}</bdi>.</p>'
    if w.get("shoresh"):
        if ru:
            faq.append((f"Какой корень у слова {he}?", f"Корень слова {he} — {w['shoresh']}."))
        else:
            faq.append((f"What is the root of {he}?", f"The root of {he} is {w['shoresh']}."))
    if faq:
        out += f'\n      <h2>{"Вопросы" if ru else "Questions"}</h2>' + "".join(
            f'<h3>{esc(q)}</h3><p class="sl-note">{esc(a)}</p>' for q, a in faq)
    return out, faq

def topic_index(words, page_ids):
    """{тема: [id]} только по словам, у которых есть страница; темы — topic и topics (кроме служебных)."""
    idx = {}
    for w in words:
        if w["id"] not in page_ids:
            continue
        keys = ([w["topic"]] if w.get("topic") else []) + [t for t in (w.get("topics") or []) if t not in ("abbr",)]
        for k in keys:
            idx.setdefault(k, []).append(w["id"])
    return idx

def related_by_topic(w, idx, limit=8):
    keys = ([w["topic"]] if w.get("topic") else []) + [t for t in (w.get("topics") or []) if t not in ("abbr",)]
    seen, out = {w["id"]}, []
    for k in keys:
        for i in idx.get(k, []):
            if i not in seen:
                seen.add(i)
                out.append(i)
    return out[:limit]
