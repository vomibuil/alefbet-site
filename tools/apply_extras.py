# -*- coding: utf-8 -*-
"""Довести готовые страницы до нынешнего шаблона без пересборки (пересборка из нового Words.json
меняет слаги /slovar/ и /dictionary/): превью для соцсетей (og:, twitter:) и заметки data/word_notes.json.

Запуск из website/:  python3 tools/apply_extras.py
"""
import glob, html as _html, os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from gen_common import og_tags
import word_notes

ROOT = os.path.join(os.path.dirname(__file__), "..")
SKIP = {"index.html", "en/index.html"}  # у лендингов свои превью

def main():
    og = notes = 0
    for path in sorted(glob.glob(os.path.join(ROOT, "**", "*.html"), recursive=True)):
        rel = os.path.relpath(path, ROOT)
        if rel in SKIP or "/." in rel:
            continue
        s = open(path).read()
        orig = s
        canon = re.search(r'<link rel="canonical" href="([^"]+)">', s)
        if canon and "og:image" not in s and 'content="noindex' not in s:
            lang = re.search(r'<html lang="(\w+)"', s).group(1)
            title = _html.unescape(re.search(r"<title>(.*?)</title>", s, re.S).group(1))
            desc = _html.unescape(re.search(r'<meta name="description" content="([^"]*)"', s).group(1))
            # вставка после canonical и hreflang-ссылок
            m = re.search(r'<link rel="canonical"[^>]*>((?:\s*<link rel="alternate"[^>]*>)*)', s)
            s = s[:m.end()] + og_tags(lang, title, desc, canon.group(1)) + s[m.end():]
            og += 1
        for lang, folder in (("en", "dictionary"), ("ru", "slovar")):
            if rel.startswith(folder + "/"):
                s = word_notes.patch(s, lang, os.path.basename(rel)[:-5])
        if s != orig:
            notes += 'data-notes="1"' in s and 'data-notes="1"' not in orig
            open(path, "w").write(s)
    print(f"превью добавлено: {og}, заметки: {notes}")

if __name__ == "__main__":
    main()
