# -*- coding: utf-8 -*-
"""Разовая сборка data/slugs.json из страниц, которые уже лежат на сайте.

Каждая страница /slovar/, /dictionary/, /glagoly/ привязывается к слову Words.json:
по id в кнопке озвучки, по ивриту с огласовками, по ивриту без огласовок, по переводу.
Если слово исправили (новое написание), старый адрес достаётся исправленному слову.
Если слова больше нет, страница уходит в переадресацию: на страницу того же слова,
если оно уже живёт по другому адресу, иначе на оглавление раздела.

Запуск из website/:  python3 tools/pin_slugs.py
"""
import collections, glob, html, json, os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from gen_common import WORDS_JSON
import slugs

ROOT = os.path.join(os.path.dirname(__file__), "..")
NIKUD = re.compile(r"[\u0591-\u05C7]")

def bare(he):
    return NIKUD.sub("", he).replace("וו", "ו").replace("יי", "י")

def same_meaning(a, b):
    """Есть ли общее слово в переводах (чтобы омоним не забрал чужой адрес)."""
    tok = lambda t: {x for x in re.split(r"[^\wё]+", t.lower()) if len(x) > 2}
    return bool(tok(a) & tok(b))

def page_info(path):
    s = open(path).read()
    he = html.unescape(re.search(r'class="sl-he"[^>]*>([^<]*)', s).group(1))
    main = html.unescape(re.search(r'class="sl-ru">([^<]*)', s).group(1))
    aid = re.search(r"audio/w/([0-9a-f-]{36})\.m4a", s)
    ru = re.search(r'hreflang="ru" href="[^"]*/slovar/([^"]+)\.html"', s)
    return he, main, aid.group(1) if aid else None, ru.group(1) if ru else None

def main():
    words = json.load(open(WORDS_JSON))
    by_id = {w["id"]: w for w in words}
    by_he, by_bare, by_ru = (collections.defaultdict(list) for _ in range(3))
    for w in words:
        by_he[w["he"]].append(w)
        by_bare[bare(w["he"])].append(w)
        by_ru[w["ru"].strip().lower()].append(w)

    def match(he, main, aid, verb):
        ok = lambda c: [w for w in c if not verb or w.get("pos") == "verb"]
        if aid in by_id and by_id[aid]["he"] == he:
            return by_id[aid], "exact"
        for cands, kind in ((ok(by_he.get(he, [])), "exact"), (ok(by_bare.get(bare(he), [])), "respelled"),
                            (ok(by_ru.get(main.strip().lower(), [])), "respelled")):
            if len(cands) > 1:
                same = [w for w in cands if w["ru"].strip().lower() == main.strip().lower()]
                cands = same or cands
            if cands:
                return sorted(cands, key=lambda w: (w.get("level") or "Z", w.get("freq") or 99999))[0], kind
        return None, None

    data = {"slovar": {}, "dictionary": {}, "glagoly": {}, "redirects": {}}
    stats = collections.Counter()
    pending = []  # (раздел, слаг, слово) для исправленных: выдаём после точных совпадений
    for section in ("slovar", "glagoly"):
        for path in sorted(glob.glob(os.path.join(ROOT, section, "*.html"))):
            slug = os.path.basename(path)[:-5]
            if slug == "index":
                continue
            he, main_, aid, _ = page_info(path)
            w, kind = match(he, main_, aid, section == "glagoly")
            if kind == "exact" and w["id"] not in data[section]:
                data[section][w["id"]] = slug
                stats[section + " точно"] += 1
            else:
                pending.append((section, slug, w if w and same_meaning(main_, w["ru"]) else None))
    for section, slug, w in pending:
        if w and w["id"] not in data[section]:
            data[section][w["id"]] = slug
            stats[section + " исправлено"] += 1
        else:
            target = f"{section}/{data[section][w['id']]}.html" if w else f"{section}/"
            data["redirects"][f"{section}/{slug}.html"] = target
            stats[section + " переадресация"] += 1

    # /dictionary/ — пара к /slovar/ по hreflang
    ru_to_id = {s: i for i, s in data["slovar"].items()}
    later = []
    for path in sorted(glob.glob(os.path.join(ROOT, "dictionary", "*.html"))):
        slug = os.path.basename(path)[:-5]
        if slug == "index":
            continue
        ru = page_info(path)[3]
        if ru in ru_to_id:
            data["dictionary"][ru_to_id[ru]] = slug
            stats["dictionary пара"] += 1
        else:
            later.append((slug, ru))
    for slug, ru in later:
        target = data["redirects"].get(f"slovar/{ru}.html", "slovar/")
        wid = next((i for i, s in data["slovar"].items() if f"slovar/{s}.html" == target), None)
        data["redirects"][f"dictionary/{slug}.html"] = (f"dictionary/{data['dictionary'][wid]}.html"
                                                       if wid in data["dictionary"] else "dictionary/")
        stats["dictionary переадресация"] += 1
    slugs.save(data)
    print(dict(stats))

if __name__ == "__main__":
    main()
