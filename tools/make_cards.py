# -*- coding: utf-8 -*-
"""Картинки-карточки 1200×630 для превью ссылок на слова: img/w/<id>.jpg.

Иврит с огласовками рисует Chrome (Pillow без raqm не умеет огласовки), пачками по 20 карточек
на один снимок, затем снимок режется на карточки. Уже готовые карточки не перерисовываются,
так что после пополнения словаря скрипт дорисует только новые слова.

Запуск из website/:  python3 tools/make_cards.py   (потом python3 build.py — страницы подхватят картинки)
"""
import html, json, os, subprocess, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from PIL import Image
from gen_common import WORDS_JSON, CARD_DIR, first_ru
import slugs

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
W, H, BATCH = 1200, 630, 20

CSS = """
@import url('https://fonts.googleapis.com/css2?family=Rubik:wght@400;500&family=Noto+Sans+Hebrew:wght@300;400&display=block');
* { margin: 0; padding: 0; box-sizing: border-box; }
body { width: 1200px; background: #1A1433; }
.c { width: 1200px; height: 630px; position: relative; overflow: hidden; display: flex; flex-direction: column;
     align-items: center; justify-content: center; font-family: Rubik, sans-serif; color: #fff;
     background: radial-gradient(ellipse 70% 60% at 50% 42%, #2E2566 0%, #1A1433 70%); }
.ghost { position: absolute; right: 60px; top: -80px; font: 300 520px 'Noto Sans Hebrew'; color: rgba(127,119,221,.10); }
.he { font: 300 150px/1.25 'Noto Sans Hebrew'; direction: rtl; max-width: 1080px; text-align: center; white-space: nowrap; }
.he.m { font-size: 110px; } .he.s { font-size: 80px; }
.tr { margin-top: 6px; font: italic 400 38px Rubik; color: #B9B3F5; }
.tx { margin-top: 26px; font: 500 34px Rubik; color: rgba(255,255,255,.88); max-width: 1000px; text-align: center;
      white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.tx span { color: #7F77DD; padding: 0 14px; }
.brand { position: absolute; left: 56px; bottom: 44px; display: flex; align-items: center; gap: 14px;
         font: 500 28px Rubik; color: rgba(255,255,255,.75); }
.logo { width: 52px; height: 52px; border-radius: 13px; background: #534AB7; display: flex; align-items: center;
        justify-content: center; font: 300 34px 'Noto Sans Hebrew'; color: #fff; }
.url { position: absolute; right: 56px; bottom: 50px; font: 400 24px Rubik; color: rgba(255,255,255,.45); }
"""

def first(s):
    return first_ru(s or "")

def card(w):
    he = w["he"]
    size = "" if len(he) <= 9 else ("m" if len(he) <= 16 else "s")
    ghost = next((ch for ch in he if "א" <= ch <= "ת"), "א")
    tr = w.get("transcription_en") or ""
    en, ru = first(w.get("en")), first(w.get("ru"))
    tx = f"{html.escape(en)}<span>·</span>{html.escape(ru)}" if en and ru else html.escape(en or ru)
    return (f'<div class="c"><div class="ghost">{ghost}</div><div class="he {size}">{html.escape(he)}</div>'
            f'<div class="tr">{html.escape(tr)}</div><div class="tx">{tx}</div>'
            f'<div class="brand"><div class="logo">א</div>AlefBet</div><div class="url">alefbet.tech</div></div>')

def page_words():
    words = {w["id"]: w for w in json.load(open(WORDS_JSON))}
    data = slugs.load()
    ids = set(data["slovar"]) | set(data["glagoly"])
    return [words[i] for i in sorted(ids) if i in words]

def main():
    os.makedirs(CARD_DIR, exist_ok=True)
    todo = [w for w in page_words() if not os.path.exists(os.path.join(CARD_DIR, f"{w['id']}.jpg"))]
    print(f"карточек нарисовать: {len(todo)}")
    with tempfile.TemporaryDirectory() as tmp:
        for start in range(0, len(todo), BATCH):
            batch = todo[start:start + BATCH]
            src, shot = os.path.join(tmp, "b.html"), os.path.join(tmp, "b.png")
            with open(src, "w") as f:
                f.write(f"<!DOCTYPE html><html><head><meta charset='utf-8'><style>{CSS}</style></head><body>"
                        + "".join(card(w) for w in batch) + "</body></html>")
            subprocess.run([CHROME, "--headless=new", "--hide-scrollbars", "--force-device-scale-factor=1",
                            f"--window-size={W},{H * len(batch)}", "--virtual-time-budget=6000",
                            f"--screenshot={shot}", f"file://{src}"], check=True, capture_output=True)
            img = Image.open(shot).convert("RGB")
            for i, w in enumerate(batch):
                img.crop((0, i * H, W, (i + 1) * H)).save(os.path.join(CARD_DIR, f"{w['id']}.jpg"),
                                                         quality=80, optimize=True, progressive=True)
            print(f"  {start + len(batch)}/{len(todo)}", flush=True)

if __name__ == "__main__":
    main()
