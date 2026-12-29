# -*- coding: utf-8 -*-
"""Поиск по словарю: search.json + индексы /dictionary/ и /slovar/.

Данные берутся из уже собранных страниц, а не из Words.json, поэтому слаги не меняются
и скрипт можно гонять отдельно:  python3 generate_search.py
Заодно обновляет меню и подвал готовых английских страниц.

Строка search.json: [иврит, en, транскрипция en, ru, транскрипция ru, страница en, страница ru,
                     id озвучки, [прош., наст., буд.], латинское звучание (если нет транскрипции en)]
"""
import glob, html, json, os, re
from gen_common import TRANSLIT, nav_html, foot_html
import generate_dictionary, generate_guides, generate_slovar

HERE = os.path.dirname(os.path.abspath(__file__))

def _first(pattern, s):
    m = re.search(pattern, s, re.S)
    return html.unescape(re.sub(r"<[^>]+>", "", m.group(1))).strip() if m else ""

def read_word(path):
    s = open(path, encoding="utf-8").read()
    forms = re.search(r'<div class="sl-tenses">(.*?)</div>\s*(?:<|$)', s, re.S)
    cells = re.findall(r'sl-tense-label">.*?</span>\s*<span lang="he" dir="rtl">(.*?)</span>', s, re.S) if forms else []
    return {
        "he": _first(r'class="sl-he"[^>]*>(.*?)</span>', s),
        "main": _first(r'class="sl-ru">(.*?)</div>', s),
        "tr": _first(r'class="sl-tr">(.*?)</div>', s),
        "en": re.sub(r"^англ\.:\s*", "", _first(r'class="sl-en">(.*?)</div>', s)),
        "audio": _first(r"audio/w/([\w-]+)\.m4a", s),
        "forms": [html.unescape(c).strip() for c in cells] if len(cells) == 3 else [],
        "en_url": _first(r'hreflang="en" href="https://alefbet\.tech/([^"]*)"', s),
    }

def pages(folder):
    return [p for p in sorted(glob.glob(os.path.join(HERE, folder, "*.html"))) if not p.endswith("index.html")]

def sound(ru_tr):
    return "".join(TRANSLIT.get(ch, ch) for ch in ru_tr.lower() if ch != "\u0301")

def collect():
    """→ (строки search.json, пары для английского индекса, слова для русского индекса)"""
    rows, pairs, ru_entries, seen = [], [], [], {}
    for p in pages("slovar"):
        slug = os.path.basename(p)[:-5]
        w = read_word(p)
        e = read_word(os.path.join(HERE, w["en_url"]))
        rows.append([w["he"], e["main"], e["tr"], w["main"], w["tr"], w["en_url"], f"slovar/{slug}.html",
                     w["audio"], w["forms"] or e["forms"], ""])
        seen.setdefault(w["he"], []).append(rows[-1])
        pairs.append((os.path.basename(w["en_url"])[:-5], slug, {"en": e["main"], "he": e["he"]}))
        ru_entries.append((slug, {"ru": w["main"], "he": w["he"]}))
    for p in pages("glagoly"):
        w = read_word(p)
        same = [r for r in seen.get(w["he"], []) if r[1] == w["en"] or r[3] == w["main"]]
        if same:                       # тот же глагол уже есть со словарной страницей
            same[0][8] = same[0][8] or w["forms"]
            continue
        rows.append([w["he"], w["en"], "", w["main"], w["tr"], "", f"glagoly/{os.path.basename(p)}",
                     w["audio"], w["forms"], sound(w["tr"])])
    # слова из английских страниц, которых нет среди словарных (собака, цвета, родственники);
    # русского перевода у них нет, поэтому в русском поиске они не участвуют
    known = {r[0] for r in rows}
    for he, en, tr, url in generate_guides.words():
        if he not in known:
            known.add(he)
            rows.append([he, en, tr, "", "", url, "", "", [], ""])
    return rows, pairs, ru_entries

def refresh_en_chrome():
    """Меню, подвал и русские подписи на готовых английских страницах — под текущий шаблон."""
    for p in pages("dictionary") + [os.path.join(HERE, "en", "hanukkah-in-hebrew.html")]:
        s = old = open(p, encoding="utf-8").read()
        s = re.sub(r'<ul class="nav-links">.*?</ul>', lambda m: f'<ul class="nav-links">{nav_html("en")}</ul>', s, count=1, flags=re.S)
        s = re.sub(r'<ul class="footer-links">.*?</ul>',
                   lambda m: f'<ul class="footer-links">{foot_html("en")}\n        </ul>', s, count=1, flags=re.S)
        s = s.replace('aria-label="Слушать произношение"', 'aria-label="Listen"').replace("Корень · שורש", "Root · שורש")
        if s != old:
            with open(p, "w", encoding="utf-8") as f:
                f.write(s)

def generate():
    rows, pairs, ru_entries = collect()
    with open(os.path.join(HERE, "search.json"), "w", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False, separators=(",", ":"))
    with open(os.path.join(HERE, "dictionary", "index.html"), "w", encoding="utf-8") as f:
        f.write(generate_dictionary.index_page(pairs, len(rows)))
    with open(os.path.join(HERE, "slovar", "index.html"), "w", encoding="utf-8") as f:
        f.write(generate_slovar.index_page(ru_entries, sum(1 for r in rows if r[3])))
    refresh_en_chrome()
    print(f"search: {len(rows)} words + 2 indexes")

if __name__ == "__main__":
    generate()
