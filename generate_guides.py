# -*- coding: utf-8 -*-
"""Английские страницы под отдельные запросы: /en/hebrew-alphabet.html и т. д.

Озвучка и ссылки на слова подставляются из search.json по точному написанию с огласовками.
Запуск:  python3 generate_guides.py  (после generate_search.py)
"""
import json, os, re
from gen_common import SITE, app_url, esc, shell, audio_button, badge, breadcrumb_ld, faq_ld, APP_URL
from generate_dictionary import guide_cards

HERE = os.path.dirname(os.path.abspath(__file__))

H = lambda s: f'<bdi lang="he" dir="rtl">{s}</bdi>'

ALPHABET = [  # буква, конечная форма, имя, звук, число, пример, транскрипция, перевод
    ("א", "", "Alef", "silent; carries a vowel", 1, "אַבָּא", "ába", "dad"),
    ("ב", "", "Bet", "b, or v without a dot", 2, "בַּיִת", "báyit", "house"),
    ("ג", "", "Gimel", "g as in go", 3, "גָּדוֹל", "gadól", "big"),
    ("ד", "", "Dalet", "d", 4, "דֶּלֶת", "délet", "door"),
    ("ה", "", "He", "h; usually silent at the end of a word", 5, "הַר", "har", "mountain"),
    ("ו", "", "Vav", "v, or the vowels o and u", 6, "וֶרֶד", "véred", "rose"),
    ("ז", "", "Zayin", "z", 7, "זְמַן", "zman", "time"),
    ("ח", "", "Chet", "ch as in Bach", 8, "חָבֵר", "chavér", "friend"),
    ("ט", "", "Tet", "t", 9, "טוֹב", "tov", "good"),
    ("י", "", "Yod", "y, or the vowel i", 10, "יֶלֶד", "yéled", "boy, child"),
    ("כ", "ך", "Kaf", "k, or ch without a dot", 20, "כֶּלֶב", "kélev", "dog"),
    ("ל", "", "Lamed", "l", 30, "לֶחֶם", "léchem", "bread"),
    ("מ", "ם", "Mem", "m", 40, "מַיִם", "máyim", "water"),
    ("נ", "ן", "Nun", "n", 50, "נֵר", "ner", "candle"),
    ("ס", "", "Samech", "s", 60, "סֵפֶר", "séfer", "book"),
    ("ע", "", "Ayin", "silent for most speakers", 70, "עִיר", "ir", "city"),
    ("פ", "ף", "Pe", "p, or f without a dot", 80, "פֶּה", "pe", "mouth"),
    ("צ", "ץ", "Tsadi", "ts as in cats", 90, "צָהוֹב", "tsahóv", "yellow"),
    ("ק", "", "Kof", "k", 100, "קָפֶה", "kafé", "coffee"),
    ("ר", "", "Resh", "r, from the back of the throat", 200, "רֹאשׁ", "rosh", "head"),
    ("ש", "", "Shin", "sh, or s with the dot on the left", 300, "שָׁלוֹם", "shalóm", "peace, hello"),
    ("ת", "", "Tav", "t", 400, "תּוֹדָה", "todá", "thank you"),
]

def table(head, rows):
    return ('<div class="gd-scroll"><table class="gd-table"><thead><tr>' + "".join(f"<th>{h}</th>" for h in head)
            + "</tr></thead><tbody>" + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
            + "</tbody></table></div>")

def cell(he, tr):
    return f'<span lang="he" dir="rtl">{he}</span><br><i>{esc(tr)}</i>'

def alphabet_table():
    return table(("Letter", "Name", "Sound", "Number", "Example"), [
        (f'<span lang="he" dir="rtl">{l}{" " + fin if fin else ""}</span>', esc(name), esc(snd), num,
         f'<span lang="he" dir="rtl">{ex}</span><br><i>{esc(tr)}</i>, {esc(en)}')
        for l, fin, name, snd, num, ex, tr, en in ALPHABET])

NUMBERS = [
    ("0", "אֶפֶס", "éfes", "", ""), ("1", "אַחַת", "achát", "אֶחָד", "echád"), ("2", "שְׁתַּיִם", "shtáyim", "שְׁנַיִם", "shnáyim"),
    ("3", "שָׁלוֹשׁ", "shalósh", "שְׁלוֹשָׁה", "shloshá"), ("4", "אַרְבַּע", "arbá", "אַרְבָּעָה", "arba'á"),
    ("5", "חָמֵשׁ", "chamésh", "חֲמִישָּׁה", "chamishá"), ("6", "שֵׁשׁ", "shesh", "שִׁישָּׁה", "shishá"),
    ("7", "שֶׁבַע", "shéva", "שִׁבְעָה", "shiv'á"), ("8", "שְׁמוֹנֶה", "shmoné", "שְׁמוֹנָה", "shmoná"),
    ("9", "תֵּשַׁע", "tésha", "תִּשְׁעָה", "tish'á"), ("10", "עֶשֶׂר", "éser", "עֲשָׂרָה", "asará"),
]
TEENS = [("11", "אַחַת עֶשְׂרֵה", "achát esré"), ("12", "שְׁתֵּים עֶשְׂרֵה", "shtem esré"), ("13", "שְׁלוֹשׁ עֶשְׂרֵה", "shlosh esré"),
         ("14", "אַרְבַּע עֶשְׂרֵה", "arbá esré"), ("15", "חֲמֵשׁ עֶשְׂרֵה", "chamésh esré"), ("16", "שֵׁשׁ עֶשְׂרֵה", "shesh esré"),
         ("17", "שְׁבַע עֶשְׂרֵה", "shva esré"), ("18", "שְׁמוֹנֶה עֶשְׂרֵה", "shmoné esré"), ("19", "תְּשַׁע עֶשְׂרֵה", "tsha esré")]
TENS = [("20", "עֶשְׂרִים", "esrím"), ("30", "שְׁלוֹשִׁים", "shloshím"), ("40", "אַרְבָּעִים", "arba'ím"), ("50", "חֲמִישִּׁים", "chamishím"),
        ("60", "שִׁישִּׁים", "shishím"), ("70", "שִׁבְעִים", "shiv'ím"), ("80", "שְׁמוֹנִים", "shmoním"), ("90", "תִּשְׁעִים", "tish'ím"),
        ("100", "מֵאָה", "me'á"), ("200", "מָאתַיִם", "matáyim"), ("1000", "אֶלֶף", "élef")]

COLORS = [
    ("red", "אָדוֹם", "adóm", "אֲדוּמָּה", "adumá", "אֲדוּמִּים", "אֲדוּמּוֹת"),
    ("blue", "כָּחוֹל", "kachól", "כְּחוּלָּה", "kchulá", "כְּחוּלִּים", "כְּחוּלּוֹת"),
    ("green", "יָרוֹק", "yarók", "יְרוּקָּה", "yeruká", "יְרוּקִּים", "יְרוּקּוֹת"),
    ("yellow", "צָהוֹב", "tsahóv", "צְהוּבָּה", "tsehubá", "צְהוּבִּים", "צְהוּבּוֹת"),
    ("white", "לָבָן", "laván", "לְבָנָה", "levaná", "לְבָנִים", "לְבָנוֹת"),
    ("black", "שָׁחוֹר", "shachór", "שְׁחוֹרָה", "shchorá", "שְׁחוֹרִים", "שְׁחוֹרוֹת"),
    ("gray", "אָפוֹר", "afór", "אֲפוֹרָה", "aforá", "אֲפוֹרִים", "אֲפוֹרוֹת"),
    ("orange", "כָּתוֹם", "katóm", "כְּתוּמָּה", "ktumá", "כְּתוּמִּים", "כְּתוּמּוֹת"),
    ("pink", "וָרוֹד", "varód", "וְרוּדָּה", "vrudá", "וְרוּדִּים", "וְרוּדּוֹת"),
    ("purple", "סָגוֹל", "sagól", "סְגוּלָּה", "sgulá", "סְגוּלִּים", "סְגוּלּוֹת"),
    ("brown", "חוּם", "chum", "חוּמָה", "chumá", "חוּמִים", "חוּמוֹת"),
]

GUIDES = [
 {"slug": "hebrew-alphabet", "ru": "alfavit/", "h1": "Hebrew alphabet: all 22 letters",
  "title": "Hebrew Alphabet: 22 Letters, Names, Sounds and Final Forms | AlefBet",
  "desc": "The Hebrew alphabet in one chart: 22 letters with names, pronunciation, final forms, number values and an example word for each.",
  "lead": f"The Hebrew alphabet, or alef-bet, has 22 letters. It is written from right to left, has no capital letters, and most vowels are left out in everyday text. In the chart, a second letter in the first column is the form used at the end of a word.",
  "sections": [
   ("Hebrew alphabet chart", alphabet_table),
   ("Five letters change at the end of a word", f"<p class=\"sl-note\">Kaf, mem, nun, pe and tsadi have a final form: {H('ך ם ן ף ץ')}. The sound of mem, nun and tsadi stays the same. Final kaf is normally read <i>ch</i>, as in {H('מֶלֶךְ')} (mélech, king), and final pe is read <i>f</i>, as in {H('סוֹף')} (sof, end).</p>"),
   ("Letters with two sounds", f"<p class=\"sl-note\">A dot inside bet, kaf and pe gives the hard sound: {H('בּ')} b, {H('כּ')} k, {H('פּ')} p. Without it they are v, ch and f. Shin is <i>sh</i> with the dot on the right ({H('שׁ')}) and <i>s</i> with the dot on the left ({H('שׂ')}). Everyday text leaves these dots out, so you learn the sound together with the word.</p>"),
   ("How vowels work", f"<p class=\"sl-note\">Vowels are shown by small marks called nikud: {H('בַ')} is ba or va, {H('בִ')} is bi or vi. Children’s books, poetry, prayer books and dictionaries print them; newspapers and street signs do not. The letters alef, he, vav and yod often hint at a vowel instead.</p>"),
   ("How to start reading", f"<p class=\"sl-note\">Learn letters inside short words rather than in order. With only shin, lamed, vav and final mem you can already read {H('שלום')} (shalóm). Then practise the pairs that look alike: {H('ב')} and {H('כ')}, {H('ד')} and {H('ר')}, {H('ה')} and {H('ח')}, {H('ו')} and {H('ז')}.</p>")],
  "faq": [("How many letters are in the Hebrew alphabet?", "There are 22 letters. Five of them have a second shape used only at the end of a word, but these are not counted as separate letters."),
          ("Is Hebrew read from right to left?", "Yes, words are read from right to left. Numbers written in digits are read from left to right, as in English."),
          ("Does the Hebrew alphabet have vowels?", "All 22 letters are consonants. Vowels are written with marks called nikud, or suggested by the letters alef, he, vav and yod.")]},

 {"slug": "hebrew-numbers", "ru": "temy/chisla-na-ivrite.html", "h1": "Hebrew numbers from 0 to 1000",
  "title": "Hebrew Numbers 1–10, 11–19 and up to 1000: How to Count | AlefBet",
  "desc": "How to count in Hebrew: numbers 1 to 10 in feminine and masculine, 11 to 19, tens, hundreds and a thousand, with vowel marks and pronunciation.",
  "lead": "Hebrew numbers have a feminine and a masculine form. For counting out loud, phone numbers, bus lines and prices without a noun, use the feminine: achát, shtáyim, shalósh.",
  "sections": [
   ("Numbers 1 to 10", lambda: table(("", "Feminine (counting)", "Masculine"), [(n, cell(f, ft), cell(m, mt) if m else "same") for n, f, ft, m, mt in NUMBERS])),
   ("Numbers 11 to 19", lambda: '<p class="sl-note">Feminine forms, the ones used for counting.</p>' + table(("", "Hebrew", "Pronunciation"), [(n, f'<span lang="he" dir="rtl">{h}</span>', f"<i>{t}</i>") for n, h, t in TEENS])),
   ("Tens, hundreds and a thousand", lambda: table(("", "Hebrew", "Pronunciation"), [(n, f'<span lang="he" dir="rtl">{h}</span>', f"<i>{esc(t)}</i>") for n, h, t in TENS])),
   ("Building bigger numbers", f"<p class=\"sl-note\">Say the ten, then <i>ve-</i> (and), then the unit: 25 is {H('עֶשְׂרִים וְחָמֵשׁ')}, esrím ve-chamésh. Tens have one form for both genders.</p>"),
   ("Which gender to use with a noun", f"<p class=\"sl-note\">The number follows the noun: three girls is {H('שָׁלוֹשׁ בָּנוֹת')} (shalósh banót), three boys is {H('שְׁלוֹשָׁה בָּנִים')} (shloshá baním). It feels backwards to learners, because here the masculine form is the one ending in -á. “One” comes after the noun, all others before it. Two becomes shorter before a noun: {H('שְׁתֵּי בָּנוֹת')} (shtey banót), {H('שְׁנֵי בָּנִים')} (shney baním).</p>")],
  "faq": [("How do you count to 10 in Hebrew?", "Achát, shtáyim, shalósh, árba, chamésh, shesh, shéva, shmoné, tésha, éser. These are the feminine forms used for counting."),
          ("Do Israelis write numbers with digits or letters?", "With ordinary digits, written left to right. Hebrew letters stand for numbers in the Jewish calendar, in chapter and verse references and in school grades."),
          ("What is 18 in Hebrew?", "Shmóne esré. In letters it is חי, which also spells “alive”, so 18 is a popular number for gifts.")]},

 {"slug": "days-of-the-week-in-hebrew", "ru": "temy/dni-nedeli-na-ivrite.html", "h1": "Days of the week in Hebrew",
  "title": "Days of the Week in Hebrew: Sunday to Shabbat, with Audio | AlefBet",
  "desc": "The seven days of the week in Hebrew with vowel marks, pronunciation and audio, plus today, tomorrow, yesterday and how to say “on Monday”.",
  "lead": "Hebrew does not name its weekdays, it numbers them. The week starts on Sunday, “first day”, and only the seventh day has its own name: Shabbat.",
  "sections": [
   ("The seven days", [("יוֹם רִאשׁוֹן", "Sunday", "yom rishón", "first day"), ("יוֹם שֵׁנִי", "Monday", "yom shení", "second day"),
     ("יוֹם שְׁלִישִׁי", "Tuesday", "yom shlishí", "third day"), ("יוֹם רְבִיעִי", "Wednesday", "yom revi'í", "fourth day"),
     ("יוֹם חֲמִישִׁי", "Thursday", "yom chamishí", "fifth day"), ("יוֹם שִׁישִּׁי", "Friday", "yom shishí", "sixth day"),
     ("שַׁבָּת", "Saturday", "shabát", "day of rest")]),
   ("Today, tomorrow, yesterday", [("הַיּוֹם", "today", "hayóm", ""), ("מָחָר", "tomorrow", "machár", ""), ("אֶתְמוֹל", "yesterday", "etmól", ""),
     ("שָׁבוּעַ", "week", "shavúa", ""), ("סוֹף שָׁבוּעַ", "weekend", "sof shavúa", "")]),
   ("How to say “on Monday”", f"<p class=\"sl-note\">Add {H('בְּ')} (be-) to the front: {H('בְּיוֹם שֵׁנִי')}, be-yom shení, on Monday. For Saturday say {H('בְּשַׁבָּת')}, be-shabát.</p>"),
   ("How days look on signs and calendars", f"<p class=\"sl-note\">Calendars and opening hours shorten the days to letters: {H('א׳')} is Sunday, {H('ב׳')} Monday, {H('ג׳')} Tuesday, {H('ד׳')} Wednesday, {H('ה׳')} Thursday, {H('ו׳')} Friday. Opening hours marked {H('א׳–ה׳')} mean Sunday to Thursday, the usual Israeli working week. Shabbat runs from Friday evening to Saturday night, and many shops and most public transport stop.</p>")],
  "faq": [("What is the first day of the week in Hebrew?", "Sunday, yom rishón, which means “first day”. In Israel it is a regular working day."),
          ("How do you say Saturday in Hebrew?", "Shabát (שַׁבָּת). It is the only day with a name instead of a number."),
          ("Why is Tuesday popular for weddings in Israel?", "In the Book of Genesis the words “it was good” appear twice on the third day, so Tuesday is considered a lucky day.")]},

 {"slug": "colors-in-hebrew", "ru": "temy/tsveta-na-ivrite.html", "h1": "Colors in Hebrew",
  "title": "Colors in Hebrew: Masculine, Feminine and Plural Forms | AlefBet",
  "desc": "Eleven colors in Hebrew with vowel marks and pronunciation, in all four forms: masculine, feminine and both plurals, with example phrases.",
  "lead": "A color in Hebrew is an adjective: it comes after the noun and matches its gender and number. So “red” has four forms, and a dictionary shows you the first one, masculine singular.",
  "sections": [
   ("Color chart with all four forms", lambda: table(("Color", "Masculine", "Feminine", "Plural (m.)", "Plural (f.)"),
     [(en, cell(m, mt), cell(f, ft), f'<span lang="he" dir="rtl">{pm}</span>', f'<span lang="he" dir="rtl">{pf}</span>') for en, m, mt, f, ft, pm, pf in COLORS])),
   ("The pattern to remember", "<p class=\"sl-note\">The feminine adds <i>-á</i>, the masculine plural <i>-ím</i> and the feminine plural <i>-ót</i>. In most colors the first vowel also shortens and the <i>o</i> turns into <i>u</i>: adóm, adumá, adumím, adumót. White, black and gray keep their second vowel: laván, levaná.</p>"),
   ("Colors in a phrase", f"<p class=\"sl-note\">A red car is {H('מְכוֹנִית אֲדוּמָּה')} (mechonít adumá), because a car is feminine. A white house is {H('בַּיִת לָבָן')} (báyit laván). With “the”, both words take it: {H('הַבַּיִת הַלָּבָן')} (ha-báyit ha-laván), the white house.</p>"),
   ("Two words for blue", f"<p class=\"sl-note\">Hebrew treats dark and light blue as separate colors. {H('כָּחוֹל')} (kachól) is blue; {H('תְּכֵלֶת')} (tchélet) is light blue, a word that already appears in the Bible for a dyed thread. Light and dark in general are {H('בָּהִיר')} (bahír) and {H('כֵּהֶה')} (kehé): {H('יָרוֹק כֵּהֶה')} (yarók kehé) is dark green.</p>")],
  "faq": [("How do you say color in Hebrew?", "Color is צֶבַע (tséva); colors is צְבָעִים (tsva'ím)."),
          ("Do colors go before or after the noun in Hebrew?", "After it: báyit laván is literally “house white”."),
          ("What are the colors of the Israeli flag in Hebrew?", "Kachól ve-laván (כָּחוֹל וְלָבָן), blue and white. The phrase is also used for products made in Israel.")]},

 {"slug": "hebrew-greetings", "ru": "temy/privetstviya-na-ivrite.html", "h1": "Hebrew greetings and polite words",
  "title": "Hebrew Greetings: Hello, Thank You, Good Morning, Goodbye | AlefBet",
  "desc": "How to say hello, thank you, please, good morning, good night and goodbye in Hebrew, with vowel marks, pronunciation and what to answer.",
  "lead": "Shalom works for hello and goodbye, but in the street you will mostly hear hay, bay and ma nishmá. These are the phrases to know, and what to answer.",
  "sections": [
   ("Hello and how are you", [("שָׁלוֹם", "hello; goodbye; peace", "shalóm", "neutral, always correct"), ("הַיי", "hi", "hay", "informal"),
     ("מַה נִשְׁמָע?", "how are you? what’s up?", "ma nishmá", "to anyone, no gender to choose"),
     ("מַה שְּׁלוֹמְךָ?", "how are you? (to a man)", "ma shlomchá", "a little more formal; to a woman: ma shloméch"),
     ("הַכּוֹל בְּסֵדֶר", "everything is fine", "hakól beséder", "the usual answer"), ("נָעִים מְאוֹד", "nice to meet you", "na'ím me'ód", "")]),
   ("Morning, evening, night", [("בּוֹקֶר טוֹב", "good morning", "bóker tov", "a common reply is bóker or, “morning of light”"),
     ("עֶרֶב טוֹב", "good evening", "érev tov", ""), ("לַיְלָה טוֹב", "good night", "láyla tov", "when leaving or going to bed")]),
   ("Thank you, please, sorry", [("תּוֹדָה", "thank you", "todá", ""), ("תּוֹדָה רַבָּה", "thank you very much", "todá rabá", ""),
     ("בְּבַקָּשָׁה", "please; you’re welcome", "bevakashá", "also “here you are”"), ("סְלִיחָה", "excuse me; sorry", "slichá", "also to get someone’s attention")]),
   ("Goodbye", [("לְהִתְרָאוֹת", "goodbye, see you", "lehitra'ót", ""), ("בַּיי", "bye", "bay", "often yálla, bay"), ("יוֹם טוֹב", "have a good day", "yom tov", "also means a Jewish holiday")]),
   ("Shabbat and holidays", [("שַׁבָּת שָׁלוֹם", "have a peaceful Shabbat", "shabát shalóm", "from Friday; often from Thursday"),
     ("שָׁבוּעַ טוֹב", "have a good week", "shavúa tov", "from Saturday night"), ("חַג שָׂמֵחַ", "happy holiday", "chag saméach", ""), ("מַזָּל טוֹב", "congratulations", "mazál tov", "")])],
  "faq": [("How do you say hello in Hebrew?", "Shalóm (שָׁלוֹם) is always correct. Friends usually say hay or ahlan."),
          ("How do you say thank you in Hebrew?", "Todá (תּוֹדָה). For “thank you very much” say todá rabá. The reply is bevakashá."),
          ("What do you answer to “ma nishma”?", "Usually hakól beséder, everything is fine, or simply beséder. It is a greeting, so a short answer is expected.")]},

 {"slug": "family-in-hebrew", "ru": "temy/semya-na-ivrite.html", "h1": "Family members in Hebrew",
  "title": "Family in Hebrew: Mother, Father, Brother, Sister and More | AlefBet",
  "desc": "Family members in Hebrew with vowel marks and pronunciation: parents, children, grandparents, aunts and uncles, and how to say “my mother”.",
  "lead": "Israelis use ába and íma, dad and mom, at every age and even in official conversation. The formal words for father and mother exist, but you will meet them mostly in writing.",
  "sections": [
   ("Parents and children", [("מִשְׁפָּחָה", "family", "mishpachá", ""), ("אִימָּא", "mom, mother", "íma", "formal: em"), ("אַבָּא", "dad, father", "ába", "formal: av"),
     ("הוֹרִים", "parents", "horím", ""), ("בֵּן", "son", "ben", ""), ("בַּת", "daughter", "bat", ""), ("יְלָדִים", "children", "yeladím", "")]),
   ("Brothers, sisters, grandparents", [("אָח", "brother", "ach", ""), ("אָחוֹת", "sister", "achót", ""), ("סַבָּא", "grandfather", "sába", ""), ("סָבְתָא", "grandmother", "sávta", ""),
     ("נֶכֶד", "grandson", "néched", ""), ("נֶכְדָּה", "granddaughter", "nechdá", "")]),
   ("Husband, wife, relatives", [("בַּעַל", "husband", "bá'al", "my husband: ba'alí"), ("אִישָּׁה", "wife; woman", "ishá", "my wife: ishtí"), ("דּוֹד", "uncle", "dod", ""),
     ("דּוֹדָה", "aunt", "dóda", ""), ("בֶּן דּוֹד", "cousin (male)", "ben dod", ""), ("בַּת דּוֹדָה", "cousin (female)", "bat dóda", "")]),
   ("How to say “my”", f"<p class=\"sl-note\">Put {H('שֶׁלִּי')} (shelí) after the word with “the”: {H('הָאָח שֶׁלִּי')}, ha-ách shelí, my brother. Ába and íma need no “the”: {H('אִימָּא שֶׁלִּי')}, íma shelí. Close family also has short forms with an ending: {H('אָחִי')} (achí, my brother), {H('בְּנִי')} (bni, my son), {H('בִּתִּי')} (bití, my daughter). Achí is also how young Israelis say “bro”.</p>")],
  "faq": [("How do you say mother in Hebrew?", "Íma (אִימָּא) in speech; em (אֵם) in formal writing."),
          ("How do you say father in Hebrew?", "Ába (אַבָּא) in speech; av (אָב) in formal writing."),
          ("What do “ben” and “bat” mean in Hebrew names?", "Ben is “son of” and bat is “daughter of”, as in David ben Yosef or Sarah bat Miriam.")]},
]

def words():
    """Слова со страниц для поиска: [(иврит, en, транскрипция, страница)]."""
    out = [(ex, en, tr, "hebrew-alphabet") for *_, ex, tr, en in ALPHABET]
    out += [(h, n, t, "hebrew-numbers") for n, h, t, *_ in NUMBERS + TEENS + TENS]
    out += [(m, en, mt, "colors-in-hebrew") for en, m, mt, *_ in COLORS]
    out += [(it[0], it[1], it[2], g["slug"]) for g in GUIDES for _, c in g["sections"] if isinstance(c, list) for it in c]
    return [(he, en, tr, f"en/{slug}.html") for he, en, tr, slug in out]

def word_list(items, by_he):
    out = ""
    for he, en, tr, note in items:
        r = by_he.get(he)
        # омограф: у בַּעַל на сайте страница «master», а здесь это «husband»
        name = f'<a href="../{r[5]}">{esc(en)}</a>' if r and r[5] and he != "בַּעַל" else esc(en)
        audio = audio_button(r[7], "..", "en").replace('class="play"', 'class="play play-inline"') if r else ""
        ex = f'<span class="wl-ex">{esc(note)}</span>' if note else ""
        out += (f'<li><span lang="he" dir="rtl">{he}</span><span class="wl-ru">{name}</span>'
                f'<span class="wl-tr">{esc(tr)}</span>{audio}{ex}</li>')
    return f'<ul class="sl-wordlist">{out}</ul>'

def cta(slug):
    return ('<aside class="cta-band"><span class="cta-band-alef" aria-hidden="true">א</span><div class="cta-band-inner">'
            '<p>Learn these words with audio and flashcards in <strong>AlefBet</strong>, a free Hebrew dictionary for iPhone that works offline.</p>'
            + badge("en").replace(APP_URL, esc(app_url("en_" + slug.replace("-", "_")))) + "</div></aside>")

def page(g, by_he):
    secs = ""
    for name, content in g["sections"]:
        inner = content() if callable(content) else word_list(content, by_he) if isinstance(content, list) else content
        secs += f"<h2>{name}</h2>\n      {inner}\n      "
    faq = "".join(f'<h3>{esc(q)}</h3><p class="sl-note">{esc(a)}</p>' for q, a in g["faq"])
    url, ru = f'{SITE}/en/{g["slug"]}.html', f'{SITE}/{g["ru"]}'
    body = f"""    <article>
      <p class="sl-breadcrumb"><a href="index.html">AlefBet</a> → <a href="../dictionary/">Hebrew dictionary</a> → {esc(g["h1"])}</p>
      <h1>{esc(g["h1"])}</h1>
      <p class="sl-lead">{g["lead"]}</p>
      {secs}<h2>Common questions</h2>
      {faq}
      {cta(g["slug"])}
      <h2>More Hebrew basics</h2>
      {guide_cards("", g["slug"])}
      <p class="sl-backlinks"><a href="../dictionary/">Search the Hebrew dictionary</a></p>
    </article>"""
    return shell(lang="en", title=g["title"], desc=g["desc"], canonical=url, body=body,
                 alternates=f"""
    <link rel="alternate" hreflang="en" href="{url}">
    <link rel="alternate" hreflang="ru" href="{ru}">""",
                 jsonld=[faq_ld(g["faq"]), breadcrumb_ld([("AlefBet", f"{SITE}/en/"), ("Hebrew dictionary", f"{SITE}/dictionary/"), (g["h1"], None)])])

def link_ru_pages():
    """Ответный hreflang на готовых русских страницах: без него Google игнорирует пару."""
    for g in GUIDES:
        p = os.path.join(HERE, g["ru"] + ("index.html" if g["ru"].endswith("/") else ""))
        s = open(p, encoding="utf-8").read()
        if 'hreflang="en"' in s:
            continue
        s = re.sub(r'(<link rel="canonical"[^>]*>)', lambda m: m.group(1) + f"""
    <link rel="alternate" hreflang="ru" href="{SITE}/{g["ru"]}">
    <link rel="alternate" hreflang="en" href="{SITE}/en/{g["slug"]}.html">""", s, count=1)
        with open(p, "w", encoding="utf-8") as f:
            f.write(s)

def generate():
    by_he = {}
    for r in json.load(open(os.path.join(HERE, "search.json"), encoding="utf-8")):
        by_he.setdefault(r[0], r)
    for g in GUIDES:
        with open(os.path.join(HERE, "en", g["slug"] + ".html"), "w", encoding="utf-8") as f:
            f.write(page(g, by_he))
    link_ru_pages()
    print(f"guides: {len(GUIDES)} pages")
    return [g["slug"] for g in GUIDES]

if __name__ == "__main__":
    generate()
