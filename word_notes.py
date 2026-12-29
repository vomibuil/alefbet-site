# -*- coding: utf-8 -*-
"""Ручные дополнения к страницам слов (data/word_notes.json): формы, вопросы, примеры, связанные слова.

Генераторы /dictionary/ и /slovar/ вставляют блок перед CTA; tools/apply_extras.py вставляет его
в уже готовые страницы, не пересобирая их.
"""
import json, os, re
from gen_common import esc

NOTES_JSON = os.path.join(os.path.dirname(__file__), "data", "word_notes.json")
HE = re.compile(r"\[\[(.+?)\]\]")
SECTIONS = {
    "en": {"forms": "Forms", "phrases": "Useful phrases", "faq": "How to use it",
           "ex": "More examples", "rel": "Related words"},
    "ru": {"forms": "Формы", "phrases": "Полезные фразы", "faq": "Как употреблять",
           "ex": "Ещё примеры", "rel": "Связанные слова"},
}

def load():
    with open(NOTES_JSON) as f:
        return json.load(f)

def by_slug(lang):
    """{слаг страницы: запись} для 'en' (/dictionary/) или 'ru' (/slovar/)."""
    return {n[lang]: n for n in load()}

def rich(text):
    """Текст ответа: [[иврит]] → <bdi>, остальное экранировано."""
    out, pos = "", 0
    for m in HE.finditer(text):
        out += esc(text[pos:m.start()]) + f'<bdi lang="he" dir="rtl">{esc(m.group(1))}</bdi>'
        pos = m.end()
    return out + esc(text[pos:])

def plain(text):
    return HE.sub(lambda m: m.group(1), text)

def faq_pairs(note, lang):
    return [(q, plain(a)) for q, a in note["faq"][lang]]

def block(note, lang):
    """HTML блока для страницы на языке lang ('en' или 'ru')."""
    related_titles = [(f"{r[0] if lang == 'en' else r[1]}.html", r[2] if lang == "en" else r[3], r[4])
                      for r in note.get("related", [])]
    t = SECTIONS[lang]
    tr_i = 1 if lang == "en" else 2
    tx_i = 3 if lang == "en" else 4
    html = ""
    forms = note.get("forms")
    if forms:
        head = "".join(f"<th>{esc(h)}</th>" for h in forms["head"][lang])
        rows = ""
        for label, *cells in forms["rows"]:
            tds = "".join(f'<td><span lang="he" dir="rtl">{esc(c[0])}</span><br><i>{esc(c[tr_i])}</i></td>'
                          for c in cells)
            rows += f"<tr><td>{esc(label[lang])}</td>{tds}</tr>"
        html += (f'\n      <h2>{t["forms"]}</h2><div class="gd-scroll"><table class="gd-table">'
                 f"<thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table></div>")
    if note.get("phrases"):
        rows = "".join(f'<tr><td><span lang="he" dir="rtl">{esc(p[0])}</span></td><td><i>{esc(p[tr_i])}</i></td>'
                       f"<td>{esc(p[tx_i])}</td></tr>" for p in note["phrases"])
        html += f'\n      <h2>{t["phrases"]}</h2><div class="gd-scroll"><table class="gd-table"><tbody>{rows}</tbody></table></div>'
    faq = "".join(f'<h3>{esc(q)}</h3><p class="sl-note">{rich(a)}</p>' for q, a in note["faq"][lang])
    html += f'\n      <h2>{t["faq"]}</h2>{faq}'
    ex = "".join(f"""<div class="sl-example">
          <p lang="he" dir="rtl" class="sl-example-he">{esc(e[0])}</p>
          <p class="sl-example-ru"><i>{esc(e[tr_i])}</i> — {esc(e[tx_i])}</p></div>""" for e in note["examples"])
    html += f'\n      <h2>{t["ex"]}</h2>{ex}'
    if related_titles:
        links = "".join(f'<li><a href="{href}">{esc(title)} <span lang="he" dir="rtl">{esc(he)}</span></a></li>'
                        for href, title, he in related_titles)
        html += f'\n      <h2>{t["rel"]}</h2>\n      <ul class="sl-links">{links}</ul>'
    return html + "\n      "

def patch(page_html, lang, slug):
    """Добавить заметку к готовой странице слова, если для slug она есть. Повторный вызов ничего не меняет."""
    note = by_slug(lang).get(slug)
    if not note or 'data-notes="1"' in page_html:
        return page_html
    marker = '<aside class="cta-band">'
    assert marker in page_html, slug
    page_html = page_html.replace(marker, f'<div data-notes="1"></div>{block(note, lang)}{marker}', 1)
    desc = esc(note["desc"][lang])
    page_html = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + desc, page_html, 1)
    page_html = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda m: m.group(1) + desc, page_html, 1)
    def add_faq(m):
        data = json.loads(m.group(1))
        if data.get("@type") == "FAQPage":
            data["mainEntity"] += [{"@type": "Question", "name": q,
                                    "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq_pairs(note, lang)]
        return f'<script type="application/ld+json">{json.dumps(data, ensure_ascii=False)}</script>'
    return re.sub(r'<script type="application/ld\+json">(.*?)</script>', add_faq, page_html)
