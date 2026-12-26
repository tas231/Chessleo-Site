#!/usr/bin/env python3
"""Baut die Pinterest-Bilder (1000 × 1500 px, Hochformat 2:3) für die Ratgeber-Seiten.

  ../ChessLeo/venv/bin/python -I tools/build_pins.py [--out ORDNER] [--only 06 07 …]

Plan: docs/RATGEBER_PLAN.md im App-Repo. Die Bilder zeigen echte Seiten der PDFs und die Brettbilder der Artikel,
also erst tools/build_ratgeber.py laufen lassen. Ausgabe als JPG (Standard: _build/pinterest/, nicht im Git).
Bilder: nur der eigene Figurensatz „Klassisch“ und Coach Vogel. Schrift: nur Outfit (OFL).
Jeder Pin nennt nur, was auf der Zielseite steht (keine Superlative, keine Wirkversprechen).
"""
import argparse
import html
import subprocess
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_ratgeber import BUILD, CHROME, DOWNLOADS, ROOT, data_uri, serve  # noqa: E402

W, H = 1000, 1500
# Ganze iPad-Bildschirme für die App-Pins (nur lokal im App-Repo, ohne Emojis und Datum)
APP_SCREENS = ROOT.parent / "ChessLeo" / "RawAssets" / "Advertisement" / "Pinterest" / "Quellen_App-Pins"

CSS = """
* { box-sizing: border-box; }
html, body { margin: 0; width: 1000px; height: 1500px; overflow: hidden; }
body { font-family: 'Outfit', sans-serif; background: #fbf5e6; color: #0f172a; }
.pin { position: relative; width: 1000px; height: 1500px; display: flex; flex-direction: column; }
/* Pinterest zeigt Pinnwand-Titelbilder als Quadrat aus der Mitte (y 250 bis 1250): Titel erst ab y 300. */
.head { height: 140px; flex: none; display: flex; align-items: center; justify-content: space-between; padding: 0 70px;
        background: #0f172a; color: #fff; }
.brand { font-weight: 700; font-size: 25px; letter-spacing: 0.08em; color: #fbbf24; text-transform: uppercase; }
.top { padding: 36px 70px 0; }
h1 { margin: 52px 0 0; font-size: 88px; line-height: 1.02; font-weight: 800; letter-spacing: -0.02em; }
h1.long { font-size: 76px; }
.sub { margin-top: 18px; font-size: 42px; line-height: 1.18; font-weight: 600; color: #b45309; }
.visual { position: relative; flex: 1; margin: 34px 70px 40px; }
.paper { position: absolute; background: #fff; border-radius: 6px; box-shadow: 0 22px 50px rgba(15, 23, 42, 0.28); }
.board { display: block; border: 5px solid #5b4a2e; border-radius: 6px; box-shadow: 0 18px 40px rgba(15, 23, 42, 0.22); }
.coach { position: absolute; filter: drop-shadow(0 14px 24px rgba(15, 23, 42, 0.25)); }
.grid { display: grid; grid-template-columns: 1fr 1fr; gap: 34px 40px; }
.grid figure { margin: 0; }
.grid .board { width: 100%; }
.grid figcaption { margin-top: 12px; font-size: 34px; font-weight: 700; text-align: center; }
.points { margin: 34px 0 0; padding: 0; list-style: none; font-size: 34px; font-weight: 600; line-height: 1.25; }
.points li { position: relative; padding-left: 40px; margin-top: 14px; }
.points li::before { content: ""; position: absolute; left: 4px; top: 13px; width: 16px; height: 16px;
                     border-radius: 50%; background: #f59e0b; }
.check { margin: 6px 20px 0; padding: 34px 44px; background: #fff; border-radius: 18px;
         box-shadow: 0 18px 40px rgba(15, 23, 42, 0.16); list-style: none; counter-reset: q; }
.check li { position: relative; padding: 19px 0 19px 76px; font-size: 40px; font-weight: 600; line-height: 1.2;
            border-top: 2px solid #f1e7cf; counter-increment: q; }
.check li:first-child { border-top: none; }
.check li::before { content: ""; position: absolute; left: 0; top: 50%; width: 44px; height: 44px; margin-top: -22px;
                    border: 4px solid #b45309; border-radius: 10px; box-sizing: border-box; }
.check li::after { content: counter(q); position: absolute; left: 0; top: 50%; width: 44px; height: 44px;
                   margin-top: -22px; font-size: 26px; line-height: 44px; font-weight: 800; color: #b45309;
                   text-align: center; }
.badge { display: inline-block; padding: 12px 28px; border-radius: 999px; background: #fbbf24; color: #0f172a; font-weight: 800; font-size: 34px; }
.app { display: flex; justify-content: center; gap: 24px; }
.app .side { display: flex; flex-direction: column; gap: 24px; }
.ipad { display: block; border: 9px solid #0f172a; border-radius: 26px; background: #0f172a;
        box-shadow: 0 20px 44px rgba(15, 23, 42, 0.30); }
.app .main { height: 784px; }
.app .side .ipad { height: 380px; border-width: 7px; border-radius: 20px; }
.facts { margin-top: 30px; font-size: 36px; font-weight: 700; text-align: center; }
.site { font-size: 50px; font-weight: 800; letter-spacing: -0.01em; }
"""


def page_images(pdf, prefix, dpi=150):
    """Renders the PDF pages once more, sharper than the web previews."""
    out = BUILD / f"pin-{prefix}"
    subprocess.run(["swift", str(ROOT / "tools" / "ratgeber" / "pdf_pages.swift"), str(pdf), str(out), str(dpi)],
                   check=True, capture_output=True)
    return lambda page: data_uri(Path(f"{out}-{page}.png"))


def pin(title, sub, visual, badge, long_title=False, brand="ChessLeo Academy · Ratgeber", lang="de"):
    return (f'<!DOCTYPE html><html lang="{lang}"><head><meta charset="UTF-8"><title>{html.escape(title)}</title>'
            f'<link href="/assets/fonts/fonts.css" rel="stylesheet"><style>{CSS}</style></head><body>'
            f'<div class="pin"><div class="head"><span class="brand">{brand}</span><span class="site">chessleo.de</span></div>'
            f'<div class="top"><span class="badge">{badge}</span>'
            f'<h1{" class=long" if long_title else ""}>{title}</h1><div class="sub">{sub}</div></div>'
            f'<div class="visual">{visual}</div>'
            f'</div></body></html>')


def paper(src, left, top, width, angle):
    return (f'<img class="paper" src="{src}" alt="" style="left:{left}px; top:{top}px; width:{width}px; '
            f'transform: rotate({angle}deg);">')


def board(name):
    return data_uri(BUILD / f"{name}.png")


def coach(left, top, width):
    src = data_uri(ROOT / "assets" / "coach-vogel-freigestellt.png")
    return f'<img class="coach" src="{src}" alt="" style="left:{left}px; top:{top}px; width:{width}px;">'


def app_visual(lang, facts):
    """Startseite groß, daneben eine Lektion und ein Minispiel: immer der ganze Bildschirm."""
    src = {name: data_uri(APP_SCREENS / f"{name}-{lang}.png") for name in ("start", "lektion", "springer")}
    return (f'<div class="app"><img class="ipad main" src="{src["start"]}" alt=""><div class="side">'
            f'<img class="ipad" src="{src["lektion"]}" alt=""><img class="ipad" src="{src["springer"]}" alt="">'
            f'</div></div><div class="facts">{facts}</div>')


def pins():
    heft = page_images(DOWNLOADS / "chessleo-schachraetsel-matt-in-1.pdf", "heft")
    plakat = page_images(DOWNLOADS / "chessleo-schachfiguren-poster-a4.pdf", "poster")
    yield "01-schachraetsel-kinder", pin(
        "Schachrätsel für Kinder", "24 × Matt in 1 zum Ausdrucken, mit Lösungen",
        paper(heft(2), 0, 50, 580, -5) + paper(heft(1), 280, 10, 580, 4),
        "Kostenloses PDF")
    yield "02-raetselheft-winterferien", pin(
        "Schach-Rätselheft für die Winterferien", "Zwei Stufen: leicht und knifflig",
        paper(heft(6), 0, 90, 520, -7) + paper(heft(3), 170, 50, 520, -1) + paper(heft(1), 340, 10, 520, 5),
        "Kostenloses PDF", long_title=True)
    yield "03-schachfiguren-poster", pin(
        "So ziehen die Schachfiguren", "Poster zum Ausdrucken, A4 und A3",
        paper(plakat(1), 140, 0, 580, 2),
        "Kostenloses PDF")
    grid = "".join(f'<figure><img class="board" src="{board(name)}" alt=""><figcaption>{label}</figcaption></figure>'
                   for name, label in [("aufstellung", "Aufstellung"), ("regeln-rochade-vorher", "Rochade"),
                                       ("regeln-matt", "Matt"), ("regeln-patt", "Patt")])
    yield "04-schachregeln-einfach-erklaert", pin(
        "Schachregeln einfach erklärt", "Für Eltern, die mit ihrem Kind anfangen",
        f'<div class="grid" style="padding: 0 40px;">{grid}</div>',
        "Ratgeber für Eltern")
    yield "05-ab-welchem-alter", pin(
        "Ab welchem Alter können Kinder Schach lernen?", "Warum das Tempo mehr zählt als das Alter",
        f'<img class="board" src="{board("alter-bauernkrieg")}" alt="" style="width: 560px; margin-top: 6px;">'
        + coach(560, 110, 300)
        + '<ul class="points"><li>Woran Sie merken, dass Ihr Kind so weit ist</li>'
          '<li>Fünf Lernschritte im eigenen Tempo</li><li>Auch mit 10, 12 oder 14 nicht zu spät</li></ul>',
        "Ratgeber für Eltern", long_title=True)
    # 18.12.2026: je ein Pin für die neuen Seiten (Schach-AG gründen, App-Prüffragen, englisches Poster).
    leitfaden = page_images(DOWNLOADS / "chessleo-schach-ag-leitfaden.pdf", "ag-leitfaden")
    vorlagen = page_images(DOWNLOADS / "chessleo-schach-ag-kopiervorlagen.pdf", "ag-vorlagen")
    yield "06-schach-ag-gruenden", pin(
        "Eine Schach-AG an der Grundschule gründen", "Sieben Schritte, mit Kosten und Checkliste",
        paper(leitfaden(1), 0, 70, 570, -5) + paper(vorlagen(2), 290, 20, 570, 4),
        "Ratgeber für Schulen", long_title=True)
    fragen = ["Werbung, Abo oder Käufe?", "In der Kategorie „Kinder“?", "Welche Daten sammelt sie?",
              "Chat oder Spiele mit Fremden?", "Lernweg Schritt für Schritt?", "Geht es ohne viel Lesen?",
              "Passen Gegner und Hilfen?", "Läuft sie ohne Internet?"]
    yield "07-gute-schach-app-fuer-kinder", pin(
        "Schach-App für Kinder: Woran Eltern eine gute erkennen", "Acht Fragen, die Sie selbst prüfen",
        '<ul class="check">' + "".join(f"<li>{html.escape(q)}</li>" for q in fragen) + "</ul>",
        "Ratgeber für Eltern", long_title=True)
    poster_en = page_images(DOWNLOADS / "chessleo-chess-pieces-poster-en-a4.pdf", "poster-en")
    yield "08-chess-pieces-poster-en", pin(
        "How the Chess Pieces Move", "Poster to print, A4 and A3",
        paper(poster_en(1), 140, 0, 580, 2),
        "Free PDF", brand="ChessLeo Academy · Guide", lang="en")
    # 26.12.2026: die App selbst, zeitlos (ohne Festschmuck), Ziel ist die Startseite.
    yield "09-schach-app-fuer-kinder", pin(
        "Schach-App für Kinder von 6 bis 10", "Coach Vogel liest jede Lektion vor",
        app_visual("de", "Ohne Werbung · ohne Abo · einmal kaufen"),
        "Für iPad, iPhone und Mac", brand="ChessLeo Academy")
    yield "10-chess-app-for-kids-en", pin(
        "Chess App for Kids Ages 6 to 10", "Coach Bird reads every lesson aloud",
        app_visual("en", "No ads · no subscription · pay once"),
        "For iPad, iPhone and Mac", brand="ChessLeo Academy", lang="en")


def screenshot(server, page, out_png):
    url = f"http://127.0.0.1:{server.server_address[1]}/{page.relative_to(ROOT).as_posix()}"
    profile = ROOT / "_build" / "chrome-profile"
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-first-run", "--no-default-browser-check",
                    f"--user-data-dir={profile}", "--hide-scrollbars", "--force-device-scale-factor=1",
                    f"--window-size={W},{H}", "--virtual-time-budget=8000", f"--screenshot={out_png}", url],
                   check=True, capture_output=True, timeout=180)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=ROOT / "_build" / "pinterest")
    parser.add_argument("--only", nargs="*", default=[], metavar="NR",
                        help="nur diese Pins bauen, z. B. --only 06 07 (die veröffentlichten bleiben unberührt)")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    folder = BUILD / "pins"
    folder.mkdir(parents=True, exist_ok=True)
    server = serve()
    try:
        for name, page_html in pins():
            if args.only and name.split("-")[0] not in args.only:
                continue
            page = folder / f"{name}.html"
            page.write_text(page_html, encoding="utf-8")
            png = folder / f"{name}.png"
            screenshot(server, page, png)
            img = Image.open(png).convert("RGB")
            if img.size != (W, H):
                img = img.crop((0, 0, W, H))
            out = args.out / f"chessleo-pin-{name}.jpg"
            img.save(out, quality=90, optimize=True)
            print(f"{out}: {img.size[0]}×{img.size[1]}, {out.stat().st_size // 1024} KB")
    finally:
        server.shutdown()


if __name__ == "__main__":
    main()
