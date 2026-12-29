# -*- coding: utf-8 -*-
"""Раздел /alfavit/ — алфавит иврита: индекс + страница на каждую букву.

Запуск:  python3 generate_alfavit.py
"""
import json, os
from gen_common import SITE, APP_URL, WORDS_JSON, esc, first_ru, shell, cta, breadcrumb_ld, faq_ld

OUT_DIR = os.path.join(os.path.dirname(__file__), "alfavit")

# (буква, финальная, слаг, имя ru, имя he, звук, гематрия, описание)
LETTERS = [
    ("א", "", "alef", "Алеф", "אָלֶף", "непроизносимая (звук даёт огласовка)", 1,
     "Первая буква алфавита. Сама по себе не звучит — произносится та гласная, которую задаёт огласовка: אָ «а», אִ «и», אוֹ «о». С алефа начинаются слова אַבָּא (папа) и אִמָּא (мама)."),
    ("ב", "", "bet", "Бет", "בֵּית", "«б» или «в»", 2,
     "С точкой внутри (дагешем) читается «б» — בַּיִת «ба́ит» (дом), без точки — «в» — עֶרֶב «э́рев» (вечер). В начале слова почти всегда «б»."),
    ("ג", "", "gimel", "Гимель", "גִּימֶל", "«г»", 3,
     "Читается как русское «г». С апострофом (ג׳) передаёт звук «дж» в заимствованных словах: ג׳וּק «джук» (таракан), ג׳ִינְס (джинсы)."),
    ("ד", "", "dalet", "Далет", "דָּלֶת", "«д»", 4,
     "Читается как русское «д». Название буквы связано со словом דֶּלֶת «дэ́лет» (дверь)."),
    ("ה", "", "hey", "Хей", "הֵא", "лёгкий выдох, как английское h", 5,
     "Лёгкий выдох, как в английском hello; в транскрипции обозначается «h». В конце слова обычно не читается: תּוֹדָה «тода́». Определённый артикль иврита — это буква ה перед словом: הַבַּיִת «hа-ба́ит» (этот дом)."),
    ("ו", "", "vav", "Вав", "וָו", "«в»; как огласовка — «о» или «у»", 6,
     "Согласный «в»: וֶרֶד «вэ́рэд» (роза). Но чаще встречается как огласовка: וֹ читается «о», וּ — «у». Приставка וְ в начале слова значит «и»: אֲנִי וְאַתָּה — я и ты."),
    ("ז", "", "zayin", "Заин", "זַיִן", "«з»", 7,
     "Читается как русское «з»: זְמַן «зман» (время), זָהָב «заhа́в» (золото)."),
    ("ח", "", "het", "Хет", "חֵית", "глубокое «х»", 8,
     "Глубокое гортанное «х», как в слове חַלָּה «хала́». В современном разговорном иврите большинство произносит её как обычное «х». С хета начинаются חָבֵר (друг) и חַלָב (молоко)."),
    ("ט", "", "tet", "Тет", "טֵית", "«т»", 9,
     "Читается «т», так же как ת (тав) — на слух они не различаются, различие только в написании: טוֹב «тов» (хорошо), טֶלֶפוֹן (телефон)."),
    ("י", "", "yod", "Йод", "יוֹד", "«й»; как огласовка — «и»", 10,
     "Самая маленькая буква алфавита. Согласный «й»: יֶלֶד «е́лед» (мальчик); после согласной часто читается «и»: דִּין «дин». Две буквы йод подряд (יי) в разговорном письме передают «эй/ай»."),
    ("כ", "ך", "kaf", "Каф", "כָּף", "«к» или «х»", 20,
     "С дагешем — «к»: כֶּלֶב «кэ́лев» (собака), без — «х»: מִכְתָּב «михта́в» (письмо). В конце слова пишется финальная форма ך и читается «х»: מֶלֶךְ «мэ́лех» (царь)."),
    ("ל", "", "lamed", "Ламед", "לָמֶד", "«л»", 30,
     "Читается «л», мягче русского твёрдого «л». Единственная буква, поднимающаяся выше строки. Приставка לְ значит «к, для»: לְךָ «леха́» — тебе."),
    ("מ", "ם", "mem", "Мем", "מֵם", "«м»", 40,
     "Читается «м». В конце слова — финальная форма ם: מַיִם «ма́им» (вода), שָׁלוֹם «шало́м». Приставка מִ значит «из, от»."),
    ("נ", "ן", "nun", "Нун", "נוּן", "«н»", 50,
     "Читается «н». Финальная форма ן опускается ниже строки: בֵּן «бэн» (сын), לָבָן «лава́н» (белый)."),
    ("ס", "", "sameh", "Самех", "סָמֶךְ", "«с»", 60,
     "Читается «с»: סֵפֶר «сэ́фер» (книга), סַבָּא «са́ба» (дедушка). Не путать с ש (син) — звук тот же, буквы разные."),
    ("ע", "", "ain", "Аин", "עַיִן", "гортанная; в современном иврите почти не звучит", 70,
     "Древняя гортанная буква. В современном иврите большинство говорящих её не произносит — звучит гласная огласовки: עֶרֶב «э́рев» (вечер), עִיר «ир» (город). Название буквы значит «глаз»."),
    ("פ", "ף", "pey", "Пей", "פֵּא", "«п» или «ф»", 80,
     "С дагешем — «п»: פֶּרַח «пэ́рах» (цветок), без — «ф»: טֶלֶפוֹן. Финальная форма ף читается «ф»: כֶּסֶף «кэ́сеф» (деньги)."),
    ("צ", "ץ", "tsadi", "Цади", "צָדִי", "«ц»", 90,
     "Читается «ц»: צָהֳרַיִם «цаhора́им» (полдень). Финальная форма ץ: אֶרֶץ «э́рец» (страна). С апострофом (צ׳) — звук «ч»: צ׳יפְּס (чипсы)."),
    ("ק", "", "kof", "Коф", "קוֹף", "«к»", 100,
     "Читается «к», на слух не отличается от כּ (каф с дагешем): קָפֶה «кафэ́» (кофе), קָטָן «ката́н» (маленький)."),
    ("ר", "", "resh", "Реш", "רֵישׁ", "грассированное «р»", 200,
     "Израильское «р» — грассированное, ближе к французскому: רְחוֹב «рехо́в» (улица), בֹּקֶר «бо́кер» (утро). Русское раскатистое «р» тоже поймут."),
    ("ש", "", "shin", "Шин", "שִׁין", "«ш» или «с»", 300,
     "С точкой справа (שׁ) — «ш»: שָׁלוֹם «шало́м», с точкой слева (שׂ) — «с»: שָׂפָה «сафа́» (язык). Без огласовок точку не пишут — слово нужно знать."),
    ("ת", "", "tav", "Тав", "תָּו", "«т»", 400,
     "Последняя буква алфавита. Читается «т»: תּוֹדָה «тода́» (спасибо), תֵּל אָבִיב (Тель-Авив). Окончание ות часто встречается во множественном числе женского рода."),
]

NIKUD = set("ְֱֲֳִֵֶַָֹֺֻּֽ־ׁׂ")

def base_letter(s):
    for ch in s or "":
        if "א" <= ch <= "ת":
            return ch
    return ""

FINAL_TO_BASE = {"ך": "כ", "ם": "מ", "ן": "נ", "ף": "פ", "ץ": "צ"}

def page(idx, slovar_by_letter):
    he, final, slug, name, name_he, sound, gematria, about = LETTERS[idx]
    title = f"Буква {name.lower()} ({he}) — алфавит иврита: произношение и примеры | AlefBet"
    desc = f"Буква иврита {name.lower()} {he}: как читается ({sound}), гематрия {gematria}, примеры слов с произношением. Алфавит иврита по буквам."

    facts = f"""<div class="al-facts">
        <div class="al-fact"><span class="al-fact-label">Звук</span><span class="al-fact-value">{esc(sound)}</span></div>
        <div class="al-fact"><span class="al-fact-label">Номер в алфавите</span><span class="al-fact-value">{idx + 1} из 22</span></div>
        <div class="al-fact"><span class="al-fact-label">Гематрия</span><span class="al-fact-value">{gematria}</span></div>
        {f'<div class="al-fact"><span class="al-fact-label">Конечная форма</span><span class="al-fact-value" lang="he" dir="rtl">{final}</span></div>' if final else ''}
      </div>"""

    examples = slovar_by_letter.get(he, [])[:8]
    ex_block = ""
    if examples:
        links = "".join(
            f'<li><a href="../slovar/{s}.html"><span lang="he" dir="rtl">{esc(w["he"])}</span> {esc(first_ru(w["ru"]))}</a></li>'
            for s, w in examples)
        ex_block = f"""
      <h2>Слова на букву {esc(name.lower())}</h2>
      <ul class="sl-links">{links}</ul>"""

    prev_l = LETTERS[idx - 1] if idx > 0 else None
    next_l = LETTERS[idx + 1] if idx < len(LETTERS) - 1 else None
    nav = '<p class="sl-backlinks">'
    if prev_l:
        nav += f'<a href="{prev_l[2]}.html">← {esc(prev_l[3])} {prev_l[0]}</a> '
    nav += '<a href="index.html">Весь алфавит</a> '
    if next_l:
        nav += f'<a href="{next_l[2]}.html">{esc(next_l[3])} {next_l[0]} →</a>'
    nav += "</p>"

    body = f"""    <article>
      <p class="sl-breadcrumb"><a href="../index.html">AlefBet</a> → <a href="index.html">Алфавит иврита</a> → {esc(name.lower())}</p>
      <h1>Буква {esc(name.lower())} — {he}</h1>
      <div class="sl-card">
        <span class="sl-ghost" aria-hidden="true">{he}</span>
        <div class="sl-chips"><span class="sl-chip">буква {idx + 1} из 22</span></div>
        <div class="sl-he-row"><span class="sl-he" lang="he" dir="rtl">{he}{(' ' + final) if final else ''}</span></div>
        <div class="sl-ru">{esc(name)}</div>
        <div class="sl-tr"><span lang="he" dir="rtl">{esc(name_he)}</span></div>
      </div>
      <h2>Как читается</h2>
      {facts}
      <p class="sg-body">{about}</p>{ex_block}
      {cta("ru")}
      {nav}
    </article>"""

    jsonld = [
        faq_ld([(f"Как читается буква {name.lower()} ({he}) в иврите?",
                 f"Буква {name} ({he}) — {sound}. {idx + 1}-я буква еврейского алфавита, гематрия {gematria}.")]),
        breadcrumb_ld([("AlefBet", f"{SITE}/"), ("Алфавит иврита", f"{SITE}/alfavit/"), (name, None)]),
    ]
    return shell(lang="ru", title=title, desc=desc, canonical=f"{SITE}/alfavit/{slug}.html",
                 body=body, jsonld=jsonld)

def index_page():
    cells = "".join(
        f'<a class="al-cell" href="{slug}.html"><span class="al-cell-he" lang="he" dir="rtl">{he}</span>'
        f'<span class="al-cell-name">{esc(name)}</span></a>'
        for he, final, slug, name, *_ in LETTERS)
    finals = " ".join(f"{f} ({FINAL_TO_BASE[f]})" for f in ("ך", "ם", "ן", "ף", "ץ"))
    body = f"""    <h1>Алфавит иврита: 22 буквы с произношением</h1>
    <p class="sl-lead">Еврейский алфавит (алеф-бет) состоит из 22 букв. Пишут на иврите справа налево,
    заглавных букв нет, а гласные передаются огласовками — значками под буквами и над ними.
    Нажмите на букву, чтобы узнать, как она читается, и увидеть примеры слов.</p>
    <div class="al-grid">{cells}</div>
    <h2>Пять конечных форм</h2>
    <p class="sl-note">Пять букв в конце слова меняют начертание: {finals}. Звук при этом остаётся тем же
    (только כ в конце слова всегда читается «х»).</p>
    <h2>Как учить</h2>
    <p class="sl-note">Начните с букв, из которых состоят самые частотные слова: ש, ל, מ, ב, א — и сразу
    читайте короткие слова целиком: שָׁלוֹם, אַבָּא, בַּיִת. В приложении <a href="{APP_URL}">AlefBet</a>
    можно собрать флешкарты по любой букве и довести чтение до автоматизма.</p>
    {cta("ru")}"""
    return shell(lang="ru",
                 title="Алфавит иврита — все 22 буквы с произношением и примерами | AlefBet",
                 desc="Еврейский алфавит: 22 буквы иврита с произношением, конечными формами, гематрией и примерами слов. Учим алеф-бет с озвучкой.",
                 canonical=f"{SITE}/alfavit/", body=body, alternates=f"""
    <link rel="alternate" hreflang="ru" href="{SITE}/alfavit/">
    <link rel="alternate" hreflang="en" href="{SITE}/en/hebrew-alphabet.html">""")

def generate():
    words = json.load(open(WORDS_JSON))
    from generate_slovar import build_entries
    entries = build_entries(words, {"A1"})
    slovar_by_letter = {}
    for s, w in entries:
        b = base_letter(w["he"])
        b = FINAL_TO_BASE.get(b, b)
        slovar_by_letter.setdefault(b, []).append((s, w))

    os.makedirs(OUT_DIR, exist_ok=True)
    for f in os.listdir(OUT_DIR):
        if f.endswith(".html"):
            os.remove(os.path.join(OUT_DIR, f))
    for i in range(len(LETTERS)):
        with open(os.path.join(OUT_DIR, f"{LETTERS[i][2]}.html"), "w") as f:
            f.write(page(i, slovar_by_letter))
    with open(os.path.join(OUT_DIR, "index.html"), "w") as f:
        f.write(index_page())
    print(f"alfavit: {len(LETTERS)} letter pages + index")
    return [l[2] for l in LETTERS]

if __name__ == "__main__":
    generate()
