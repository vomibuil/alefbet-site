# -*- coding: utf-8 -*-
"""Полная сборка SEO-разделов alefbet.tech + sitemap.xml.

Запуск:  python3 build.py
"""
import datetime, html, os
from gen_common import SITE
import slugs

def write_redirects():
    """Страница-переадресация на каждый адрес из data/slugs.json → redirects (GitHub Pages без серверных 301)."""
    root = os.path.dirname(os.path.abspath(__file__))
    for old, new in slugs.load()["redirects"].items():
        url = f"{SITE}/{new}"
        body = (f'<!DOCTYPE html><html><head><meta charset="UTF-8"><title>AlefBet</title>'
                f'<link rel="canonical" href="{html.escape(url)}"><meta name="robots" content="noindex">'
                f'<meta http-equiv="refresh" content="0; url={html.escape(url)}"></head>'
                f'<body><a href="{html.escape(url)}">{html.escape(url)}</a></body></html>')
        with open(os.path.join(root, old), "w") as f:
            f.write(body)

def main():
    import generate_glagoly, generate_slovar, generate_dictionary
    import generate_sleng, generate_temy, generate_alfavit, generate_landing
    import generate_search, generate_guides
    # Адреса страниц слов закреплены в data/slugs.json (slugs.py): пересборка их не меняет,
    # страницы исчезнувших слов становятся переадресацией (write_redirects).
    generate_landing.generate()

    verb_entries = generate_glagoly.generate()
    entries, en_slugs = generate_slovar.generate()
    generate_dictionary.generate()
    sleng = generate_sleng.generate()
    temy = generate_temy.generate()
    letters = generate_alfavit.generate()
    generate_search.generate()
    guides = generate_guides.generate()

    write_redirects()
    static_pages = ["", "en/", "en/hanukkah-in-hebrew.html", "support.html", "privacy.html", "terms.html",
                    "slovar/", "dictionary/", "sleng/", "temy/", "alfavit/", "glagoly/"]
    urls = ([f"{SITE}/{p}" for p in static_pages]
            + [f"{SITE}/en/{g}.html" for g in guides]
            + [f"{SITE}/slovar/{s}.html" for s, _ in entries]
            + [f"{SITE}/dictionary/{en_slugs[s]}.html" for s, _ in entries]
            + [f"{SITE}/glagoly/{s}.html" for s, _ in verb_entries]
            + [f"{SITE}/sleng/{e['slug']}.html" for e in sleng]
            + [f"{SITE}/temy/{t['slug']}.html" for t in temy]
            + [f"{SITE}/alfavit/{s}.html" for s in letters])
    sm = ['<?xml version="1.0" encoding="UTF-8"?>',
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    today = datetime.date.today().isoformat()
    sm += [f"  <url><loc>{u}</loc><lastmod>{today}</lastmod></url>" for u in urls]
    sm.append("</urlset>")
    with open(os.path.join(os.path.dirname(__file__), "sitemap.xml"), "w") as f:
        f.write("\n".join(sm))
    print(f"sitemap: {len(urls)} urls")

if __name__ == "__main__":
    main()
