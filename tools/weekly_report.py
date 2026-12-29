# -*- coding: utf-8 -*-
"""Еженедельный отчёт по сайту и приложению AlefBet: ~/Desktop/HebrewTranslator/reports/<дата>.md

Google Search Console (сервисный ключ ~/.config/alefbet/gsc-key.json): показы, клики, позиции за 7 дней
против предыдущих 7, по разделам сайта, лучшие запросы и страницы, страницы под наблюдением.
App Store Connect (ключ из ~/.claude/skills/app-store-connect/config/credentials.local.md): загрузки
и покупки AlefBet по дням. Ключи не печатаются.

Запуск:  python3 tools/weekly_report.py   (только чтение, ничего не меняет)
"""
import collections, csv, datetime as dt, gzip, io, json, os, re, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

SITE = "https://alefbet.tech/"
OUT_DIR = os.path.expanduser("~/Desktop/HebrewTranslator/reports")
APP_ID = "6782951189"
VENDOR = "94478695"
SECTIONS = ["slovar", "dictionary", "glagoly", "temy", "sleng", "alfavit", "en"]

def gsc():
    from google.oauth2 import service_account
    from googleapiclient.discovery import build
    cr = service_account.Credentials.from_service_account_file(
        os.path.expanduser("~/.config/alefbet/gsc-key.json"), scopes=["https://www.googleapis.com/auth/webmasters"])
    return build("searchconsole", "v1", credentials=cr, cache_discovery=False)

def q(s, start, end, dims, limit=1000):
    body = {"startDate": str(start), "endDate": str(end), "dimensions": dims, "rowLimit": limit}
    return s.searchanalytics().query(siteUrl=SITE, body=body).execute().get("rows", [])

def tot(rows):
    imp = sum(r["impressions"] for r in rows); clk = sum(r["clicks"] for r in rows)
    pos = sum(r["position"] * r["impressions"] for r in rows) / imp if imp else 0
    return imp, clk, pos

def section(url):
    path = url.replace(SITE, "")
    first = path.split("/", 1)[0]
    return first if first in SECTIONS else ("главная" if path in ("", "en/") else "прочее")

def gsc_part(lines):
    s = gsc()
    end = dt.date.today() - dt.timedelta(days=3)  # данные Google отстают на 2–3 дня
    cur = (end - dt.timedelta(days=6), end)
    prev = (cur[0] - dt.timedelta(days=7), cur[0] - dt.timedelta(days=1))
    pc, pp = q(s, *cur, ["page"]), q(s, *prev, ["page"])
    (i1, c1, p1), (i0, c0, p0) = tot(pc), tot(pp)
    lines += [f"## Google: {cur[0]:%d.%m}–{cur[1]:%d.%m} против {prev[0]:%d.%m}–{prev[1]:%d.%m}", "",
              "| | Неделя | Прошлая | Разница |", "|---|---|---|---|",
              f"| Показы | {i1:.0f} | {i0:.0f} | {i1 - i0:+.0f} |",
              f"| Клики | {c1:.0f} | {c0:.0f} | {c1 - c0:+.0f} |",
              f"| Средняя позиция | {p1:.1f} | {p0:.1f} | {p1 - p0:+.1f} |", ""]
    by = collections.defaultdict(list)
    for r in pc:
        by[section(r["keys"][0])].append(r)
    lines += ["### По разделам", "", "| Раздел | Страниц с показами | Показы | Клики | Позиция |", "|---|---|---|---|---|"]
    for sec, rows in sorted(by.items(), key=lambda kv: -tot(kv[1])[0]):
        i, c, p = tot(rows)
        lines.append(f"| {sec} | {len(rows)} | {i:.0f} | {c:.0f} | {p:.1f} |")
    lines += ["", "### Лучшие запросы", "", "| Запрос | Показы | Клики | Позиция |", "|---|---|---|---|"]
    for r in sorted(q(s, *cur, ["query"]), key=lambda r: -r["impressions"])[:15]:
        lines.append(f"| {r['keys'][0]} | {r['impressions']:.0f} | {r['clicks']:.0f} | {r['position']:.1f} |")
    lines += ["", "### Страницы ближе всего к первой странице выдачи (позиция до 20)", "",
              "| Страница | Показы | Позиция |", "|---|---|---|"]
    near = sorted((r for r in pc if r["position"] <= 20), key=lambda r: -r["impressions"])[:15]
    lines += [f"| {r['keys'][0].replace(SITE, '/')} | {r['impressions']:.0f} | {r['position']:.1f} |" for r in near] or ["| — | | |"]
    try:
        import word_notes
        watch = [f"{SITE}dictionary/{n['en']}.html" for n in word_notes.load()] + \
                [f"{SITE}slovar/{n['ru']}.html" for n in word_notes.load()]
        got = {r["keys"][0]: r for r in pc}
        lines += ["", "### Страницы с ручным разбором (data/word_notes.json)", "", "| Страница | Показы | Позиция |", "|---|---|---|"]
        for u in watch:
            r = got.get(u)
            lines.append(f"| {u.replace(SITE, '/')} | {r['impressions']:.0f} | {r['position']:.1f} |" if r else f"| {u.replace(SITE, '/')} | 0 | — |")
    except Exception as e:  # отчёт не должен падать из-за раздела наблюдения
        lines.append(f"(страницы под наблюдением не прочитаны: {e})")
    sm = s.sitemaps().get(siteUrl=SITE, feedpath=SITE + "sitemap.xml").execute()
    lines += ["", f"Карта сайта: отправлена {sm.get('lastSubmitted', '?')[:10]}, прочитана Google {sm.get('lastDownloaded', '?')[:10]}, "
              f"адресов {sm.get('contents', [{}])[0].get('submitted', '?')}, ошибок {sm.get('errors')}.", ""]

def asc_part(lines):
    import jwt, requests
    t = open(os.path.expanduser("~/.claude/skills/app-store-connect/config/credentials.local.md")).read()
    kid = re.search(r"Key ID:\s*(\S+)", t).group(1)
    iss = re.search(r"Issuer ID:\s*(\S+)", t).group(1)
    kp = os.path.expanduser(re.search(r"Private Key path:\s*(\S+)", t).group(1))
    tok = jwt.encode({"iss": iss, "iat": int(time.time()), "exp": int(time.time()) + 1200, "aud": "appstoreconnect-v1"},
                     open(kp).read(), algorithm="ES256", headers={"kid": kid})
    lines += ["## App Store: AlefBet по дням", "", "| День | Загрузки | Обновления | Покупки | Выручка разработчика |", "|---|---|---|---|---|"]
    total = [0, 0, 0, collections.Counter()]
    for d in range(8, 0, -1):
        day = dt.date.today() - dt.timedelta(days=d)
        r = requests.get("https://api.appstoreconnect.apple.com/v1/salesReports", headers={"Authorization": "Bearer " + tok},
                         params={"filter[frequency]": "DAILY", "filter[reportType]": "SALES", "filter[reportSubType]": "SUMMARY",
                                 "filter[vendorNumber]": VENDOR, "filter[reportDate]": str(day), "filter[version]": "1_1"})
        if r.status_code != 200:
            lines.append(f"| {day:%d.%m} | отчёт Apple ещё не готов | | | |")
            continue
        rows = list(csv.DictReader(io.StringIO(gzip.decompress(r.content).decode()), delimiter="\t"))
        mine = [x for x in rows if x["Apple Identifier"] == APP_ID or x["Parent Identifier"].strip() in (APP_ID,)
                or x.get("SKU", "").lower().startswith("alefbet") or "alefbet" in x["Title"].lower()]
        dl = sum(int(x["Units"]) for x in mine if x["Product Type Identifier"] in ("1", "1F", "1T", "F1"))
        up = sum(int(x["Units"]) for x in mine if x["Product Type Identifier"] in ("7", "7F", "7T", "F7"))
        buy = [x for x in mine if x["Product Type Identifier"].startswith("IA") or x["Product Type Identifier"] in ("FI1",)]
        nb = sum(int(x["Units"]) for x in buy)
        pr = collections.Counter()  # выручка по валютам: складывать разные валюты нельзя
        for x in buy:
            pr[x["Currency of Proceeds"]] += float(x["Developer Proceeds"] or 0) * int(x["Units"])
        money = lambda c: ", ".join(f"{v:.2f} {k}" for k, v in sorted(c.items())) or "—"
        total = [total[0] + dl, total[1] + up, total[2] + nb, total[3] + pr]
        lines.append(f"| {day:%d.%m} | {dl} | {up} | {nb} | {money(pr)} |")
    lines += [f"| **Итого** | **{total[0]}** | **{total[1]}** | **{total[2]}** | **{money(total[3])}** |", ""]

def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    lines = [f"# AlefBet: недельный отчёт {dt.date.today():%d.%m.%Y}", ""]
    for name, part in (("Google", gsc_part), ("App Store", asc_part)):
        try:
            part(lines)
        except Exception as e:
            lines += [f"## {name}: не удалось получить данные", "", f"`{type(e).__name__}: {str(e)[:300]}`", ""]
    path = os.path.join(OUT_DIR, f"{dt.date.today()}.md")
    with open(path, "w") as f:
        f.write("\n".join(lines))
    print(path)

if __name__ == "__main__":
    main()
