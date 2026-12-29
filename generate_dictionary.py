# -*- coding: utf-8 -*-
"""English SEO dictionary pages for alefbet.tech → /dictionary/.

Mirrors /slovar/ (same words, same slug base, hreflang pair).
Run:  python3 generate_dictionary.py  (sitemap is built by build.py)
"""
import json, os, hashlib, re
import word_notes
from gen_common import extra_chips, word_extras, card_url, topic_index, related_by_topic, SITE, APP_URL, WORDS_JSON, esc, shell, search_box, word_card, cta, breadcrumb_ld, faq_ld
from generate_slovar import build_entries, build_en_slugs, first_en

OUT_DIR = os.path.join(os.path.dirname(__file__), "dictionary")

POS_EN = {
    "noun": "noun", "verb": "verb", "adjective": "adjective", "adverb": "adverb",
    "pronoun": "pronoun", "preposition": "preposition", "conjunction": "conjunction",
    "interjection": "interjection", "numeral": "numeral", "particle": "particle",
    "phrase": "phrase", "other": "other",
}

def page(word, slug, ru_slug, related, root_family=(), topical=False):
    en_short = first_en(word.get("en") or "")
    he = word["he"]
    tr = word.get("transcription_en") or word.get("transcription") or ""
    pos = POS_EN.get(word.get("pos") or "", word.get("pos") or "")
    level = word.get("level") or ""
    title = f"“{en_short.capitalize()}” in Hebrew — {he} ({tr}) | AlefBet"
    desc = (f"How to say “{en_short}” in Hebrew: {he}, pronounced “{tr}”, "
            f"{pos}, with usage examples. AlefBet — 12,700+ Hebrew words offline.")

    card = word_card(he=he, main=word.get("en") or "", tr=tr, chips=(pos, *extra_chips(word, "en"), level),
                     root_chip=word.get("shoresh") or "", word_id=word.get("id"), lang="en")

    verb_block = ""
    if word.get("pos") == "verb" and (word.get("past") or word.get("present") or word.get("future")):
        cells = ""
        for label, key in (("Past", "past"), ("Present", "present"), ("Future", "future")):
            if word.get(key):
                cells += f"""<div class="sl-tense"><span class="sl-tense-label">{label}</span>
                <span lang="he" dir="rtl">{esc(word[key])}</span></div>"""
        binyan = f'<p class="sl-binyan">Binyan: <b>{esc(word["binyan"])}</b></p>' if word.get("binyan") else ""
        verb_block = f"""
      <h2>Verb forms</h2>{binyan}
      <div class="sl-tenses">{cells}</div>"""

    ex_block = ""
    if word.get("examples"):
        items = ""
        for ex in word["examples"][:3]:
            en_line = ex.get("en") or ex.get("ru") or ""
            items += f"""<div class="sl-example">
          <p lang="he" dir="rtl" class="sl-example-he">{esc(ex.get("he"))}</p>
          <p class="sl-example-ru">{esc(en_line)}</p></div>"""
        ex_block = f"""
      <h2>Examples</h2>{items}"""

    extras_html, extras_faq = word_extras(word, "en", en_short)
    fam_block = ""
    if root_family:
        links = "".join(f'<li><a href="{h}">{esc(first_en(r.get("en") or ""))} <span lang="he" dir="rtl">{esc(r["he"])}</span></a></li>'
                        for h, r in root_family)
        fam_block = f"""
      <h2>Same root · {esc(word.get("shoresh") or "")}</h2>
      <ul class="sl-links">{links}</ul>"""
    rel_block = ""
    if related:
        links = "".join(
            f'<li><a href="{r_slug}.html">{esc(first_en(r.get("en") or ""))} <span lang="he" dir="rtl">{esc(r["he"])}</span></a></li>'
            for r_slug, r in related)
        rel_block = f"""
      <h2>{"Related words" if topical else f"More {esc(level)} words"}</h2>
      <ul class="sl-links">{links}</ul>"""

    body = f"""    <article>
      <p class="sl-breadcrumb"><a href="../en/index.html">AlefBet</a> → <a href="index.html">Hebrew dictionary</a> → {esc(en_short)}</p>
      <h1>How to say “{esc(en_short)}” in Hebrew</h1>
      {card}{verb_block}{ex_block}{extras_html}
      {cta("en")}{fam_block}{rel_block}
      <p class="sl-backlinks"><a href="index.html">← Full dictionary</a></p>
    </article>"""

    alternates = f"""
    <link rel="alternate" hreflang="en" href="{SITE}/dictionary/{slug}.html">
    <link rel="alternate" hreflang="ru" href="{SITE}/slovar/{ru_slug}.html">
    <link rel="alternate" hreflang="x-default" href="{SITE}/dictionary/{slug}.html">"""

    jsonld = [
        faq_ld([(f"How do you say “{en_short}” in Hebrew?",
                 f"“{en_short.capitalize()}” in Hebrew is {he}, pronounced “{tr}”. {pos.capitalize()}, level {level}.")] + extras_faq),
        breadcrumb_ld([("AlefBet", f"{SITE}/en/"), ("Hebrew dictionary", f"{SITE}/dictionary/"), (en_short, None)]),
    ]
    return word_notes.patch(shell(lang="en", title=title, desc=desc, canonical=f"{SITE}/dictionary/{slug}.html",
                 body=body, alternates=alternates, jsonld=jsonld, og_image=card_url(word.get("id"))), "en", slug)

def label(en):
    """Подпись слова в индексе: без эмодзи, а если до скобки пусто — всё значение."""
    clean = re.sub(r"[^\w\s,;()/'’.!?-]", "", en or "").strip()
    return first_en(clean) or clean.strip("()")

HUB_FAQ = [
    ("Is this Hebrew dictionary free?",
     "Yes. Searching and every word page on this site are free and need no account. The AlefBet iPhone app adds the full 12,700+ word dictionary offline."),
    ("Can I search without a Hebrew keyboard?",
     "Yes. Type the word the way it sounds in English letters, for example toda or shalom, and the dictionary finds the Hebrew spelling."),
    ("Do I need to type the vowel marks (nikud)?",
     "No. Type plain Hebrew letters. Results show the word with nikud so you can read it correctly."),
    ("Is this modern or biblical Hebrew?",
     "Modern Hebrew, as it is spoken in Israel today. For biblical word studies use a Strong’s-based lexicon."),
    ("Why is a Hebrew verb listed as “to …”?",
     "Verbs are listed by their infinitive, which starts with ל (le-, la- or li-): for example לִכְתּוֹב, to write. Under a verb you can also see its past, present and future base forms."),
]

GUIDES = [("hebrew-alphabet", "א־ב", "Hebrew alphabet", "22 letters with names, sounds and final forms"),
          ("hebrew-greetings", "שלום", "Greetings", "Hello, thank you, good morning, goodbye"),
          ("hebrew-numbers", "123", "Numbers", "Counting in both genders, 0 to 1000"),
          ("days-of-the-week-in-hebrew", "שבת", "Days of the week", "Sunday to Shabbat, today, tomorrow"),
          ("colors-in-hebrew", "כחול", "Colors", "All four forms of each color"),
          ("family-in-hebrew", "משפחה", "Family", "Mother, father, brother, grandparents")]

def guide_cards(prefix="../en/", skip=None):
    return '<div class="hub-grid">' + "".join(
        f'<a class="hub-card" href="{prefix}{slug}.html"><span class="hub-card-he" lang="he" dir="rtl">{he}</span>'
        f'<span class="hub-card-title">{title}</span><br><span class="hub-card-sub">{sub}</span></a>'
        for slug, he, title, sub in GUIDES if slug != skip) + "</div>"

def index_page(pairs, total):
    """pairs: [(slug, ru_slug, word)]; total — сколько слов находит поиск (search.json)."""
    by_letter = {}
    for slug, ru_slug, w in pairs:
        by_letter.setdefault(label(w.get("en"))[:1].upper(), []).append((slug, w))
    sections = ""
    for letter in sorted(by_letter):
        links = "".join(
            f'<li><a href="{slug}.html">{esc(label(w.get("en")))} — <span lang="he" dir="rtl">{esc(w["he"])}</span></a></li>'
            for slug, w in sorted(by_letter[letter], key=lambda p: label(p[1].get("en")).lower()))
        sections += f'<h3 id="{esc(letter)}">{esc(letter)}</h3><ul class="sl-index-list">{links}</ul>'
    nav_letters = "".join(f'<a href="#{esc(l)}">{esc(l)}</a>' for l in sorted(by_letter))
    faq = "".join(f"<h3>{esc(q)}</h3><p class=\"sl-note\">{esc(a)}</p>" for q, a in HUB_FAQ)
    body = f"""    <h1>Hebrew dictionary: English to Hebrew and Hebrew to English</h1>
    <p class="sl-lead">Look up a modern Hebrew word in either direction. Every result has nikud (vowel marks),
    many words also have audio, transliteration and examples.</p>
    {search_box("en")}
    <h2>How to search</h2>
    <ul class="sl-tips">
      <li><b>In English:</b> <i>water</i>, <i>to write</i>.</li>
      <li><b>In Hebrew:</b> with or without vowel marks, <bdi lang="he" dir="rtl">מים</bdi> or <bdi lang="he" dir="rtl">מַיִם</bdi>.</li>
      <li><b>By sound:</b> <i>mayim</i>, <i>toda</i>. No Hebrew keyboard needed; <i>ch</i>, <i>kh</i> and <i>h</i> are treated alike.</li>
    </ul>
    <h2>Hebrew basics</h2>
    {guide_cards()}
    <h2>All English–Hebrew word pages, A to Z</h2>
    <p class="sl-letters">{nav_letters}</p>
    {sections}
    <h2>Questions about the dictionary</h2>
    {faq}
    {cta("en")}"""
    alternates = f"""
    <link rel="alternate" hreflang="en" href="{SITE}/dictionary/">
    <link rel="alternate" hreflang="ru" href="{SITE}/slovar/">
    <link rel="alternate" hreflang="x-default" href="{SITE}/dictionary/">"""
    return shell(lang="en",
                 title="Hebrew Dictionary Online: English–Hebrew, with Audio | AlefBet",
                 desc=f"Free Hebrew dictionary. Search {total:,} words in English, Hebrew or by sound, with vowel marks, audio and verb forms. No Hebrew keyboard needed.",
                 canonical=f"{SITE}/dictionary/", body=body, alternates=alternates,
                 jsonld=[faq_ld(HUB_FAQ), breadcrumb_ld([("AlefBet", f"{SITE}/en/"), ("Hebrew dictionary", None)])])

def generate():
    words = json.load(open(WORDS_JSON))
    entries = build_entries(words, {"A1"})
    en_slugs = build_en_slugs(entries)
    pairs = [(en_slugs[ru_slug], ru_slug, w) for ru_slug, w in entries]

    if os.path.isdir(OUT_DIR):
        for f in os.listdir(OUT_DIR):
            if f.endswith(".html"):
                os.remove(os.path.join(OUT_DIR, f))
    os.makedirs(OUT_DIR, exist_ok=True)

    slug_by_id = {w["id"]: s for s, _, w in pairs}
    word_by_id = {w["id"]: w for _, _, w in pairs}
    tidx = topic_index(words, slug_by_id)
    by_root = {}
    for _, _, w in pairs:
        if w.get("shoresh"):
            by_root.setdefault(w["shoresh"], []).append(w)

    def pick_related(slug, w):
        out = [(slug_by_id[i], word_by_id[i]) for i in related_by_topic(w, tidx)]
        if len(out) >= 4:
            return out, True
        pool = [(s, x) for s, _, x in pairs if x.get("level") == w.get("level") and s != slug]
        h = int(hashlib.md5(slug.encode()).hexdigest(), 16)
        step = max(1, len(pool) // 6)
        extra = [pool[(h + i * step) % len(pool)] for i in range(min(6, len(pool)))] if pool else []
        return (out + [e for e in extra if e not in out])[:8], bool(out)

    for slug, ru_slug, w in pairs:
        rel, topical = pick_related(slug, w)
        fam = [(f"{slug_by_id[r['id']]}.html", r) for r in by_root.get(w.get("shoresh") or "", []) if r["id"] != w["id"]][:8]
        with open(os.path.join(OUT_DIR, f"{slug}.html"), "w") as f:
            f.write(page(w, slug, ru_slug, rel, fam, topical))
    # index.html собирает generate_search.py: ему нужен поиск по готовым страницам
    print(f"dictionary: {len(pairs)} word pages")
    return pairs

if __name__ == "__main__":
    generate()
