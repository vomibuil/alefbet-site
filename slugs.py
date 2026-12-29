# -*- coding: utf-8 -*-
"""Закреплённые адреса страниц слов: data/slugs.json.

Адрес страницы, однажды выданный слову (по его id из Words.json), не меняется никогда:
ни при правке перевода, ни при появлении новых слов. Новым словам адрес выдаётся
один раз и тут же записывается. Страницы слов, которых больше нет, становятся
переадресацией (data/slugs.json → "redirects").

Разделы: "slovar" (/slovar/, ru), "dictionary" (/dictionary/, en), "glagoly" (/glagoly/).
"""
import json, os

PATH = os.path.join(os.path.dirname(__file__), "data", "slugs.json")

def load():
    if os.path.exists(PATH):
        with open(PATH) as f:
            return json.load(f)
    return {"slovar": {}, "dictionary": {}, "glagoly": {}, "redirects": {}}

def save(data):
    for k in ("slovar", "dictionary", "glagoly", "redirects"):
        data[k] = dict(sorted(data.get(k, {}).items()))
    with open(PATH, "w") as f:
        json.dump(data, f, ensure_ascii=False, indent=0, sort_keys=False)
        f.write("\n")

def assign(data, section, words, base_fn):
    """{id: slug} для слов words. Закреплённые берутся как есть, новым выдаётся свободный адрес."""
    pins = data[section]
    used = set(pins.values()) | {k.split("/", 1)[1][:-5] for k in data["redirects"] if k.startswith(section + "/")}
    out = {}
    for w in words:
        wid = w["id"]
        if wid in pins:
            out[wid] = pins[wid]
            continue
        base = base_fn(w) or "word"
        slug, n = base, 1
        while slug in used:
            n += 1
            slug = f"{base}-{n}"
        pins[wid] = slug
        used.add(slug)
        out[wid] = slug
    return out
