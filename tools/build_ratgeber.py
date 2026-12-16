#!/usr/bin/env python3
"""Baut die kostenlosen Downloads der Ratgeber-Seiten (Plan: docs/RATGEBER_PLAN.md im App-Repo).

  ../ChessLeo/venv/bin/python -I tools/build_ratgeber.py [--season winter|none]

Schreibt
  downloads/chessleo-schachraetsel-matt-in-1.pdf     Rätselheft: 24 × Matt in 1 mit Lösungen (P1/P2)
  downloads/chessleo-chess-puzzles-mate-in-1.pdf     dasselbe Heft auf Englisch
  downloads/chessleo-schachfiguren-poster-a4.pdf     Poster „So ziehen die Schachfiguren“ (P4)
  downloads/chessleo-schachfiguren-poster-a3.pdf
  downloads/chessleo-chess-pieces-poster-<lang>-a4.pdf / -a3.pdf   das Poster in en, es, fr, tr, zh, zh-hant
  assets/ratgeber/*.webp                             Brett- und Vorschaubilder für die Webseiten
Texte aller Sprachen: tools/ratgeber/texts.py (Figurennamen und Begriffe wie in der App).
Zwischendateien liegen in _build/ (nicht im Git).

--season winter (Standard bis zum Ende der Weihnachtsferien) gibt dem Heft das Winter-Deckblatt,
--season none das ganzjährige. Die Adresse der PDF-Datei bleibt dieselbe.

Braucht python-chess und Pillow (venv der App), Google Chrome und swift (macOS). Jedes Rätsel wird vor dem
Bauen geprüft: gültige Stellung, genau ein Mattzug (tools/ratgeber/puzzles.py).
Bilder: nur der eigene Figurensatz „Klassisch“ (piece_classic_*) und Coach Vogel. Schrift: Outfit (OFL), für Chinesisch
Noto Sans SC/TC (OFL) aus tools/fonts/ – die TTF-Dateien liegen nicht im Git (30 MB), Quelle in tools/fonts/README.md.
Nach dem Bau prüft das Skript, dass jedes PDF nur diese Schriften enthält (keine Systemschrift wie PingFang).
"""
import argparse
import base64
import functools
import html
import http.server
import re
import subprocess
import sys
import threading
from pathlib import Path

import chess
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools" / "ratgeber"))
import boards  # noqa: E402
from puzzles import PUZZLES, check_puzzles  # noqa: E402
from texts import BOOKLET, FOOTER, POSTER, POSTER_ORDER  # noqa: E402

BUILD = ROOT / "_build" / "ratgeber"
DOWNLOADS = ROOT / "downloads"
WEB_ASSETS = ROOT / "assets" / "ratgeber"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
SITE = "https://chessleo.de"
FONTS = ROOT / "tools" / "fonts"
CJK_FONTS = {"SC": "NotoSansSC-wght.ttf", "TC": "NotoSansTC-wght.ttf"}
ALLOWED_FONTS = ("Outfit", "NotoSansSC", "NotoSansTC")  # what a PDF may embed
LICENCE = FOOTER["de"]["licence"]  # also used by tools/build_ag.py
STAND = FOOTER["de"]["stand"]


def german(san):
    """SAN with German piece letters: K König, D Dame, T Turm, L Läufer, S Springer."""
    return san.translate(str.maketrans("QRBN", "DTLS"))


# --- QR-Code -------------------------------------------------------------------------------------------------

def qr_svg(text):
    rows = subprocess.run(["swift", str(ROOT / "tools" / "ratgeber" / "qr_matrix.swift"), text],
                          check=True, capture_output=True, text=True).stdout.split()
    size = len(rows)
    path = "".join(f"M{x} {y}h1v1h-1z" for y, row in enumerate(rows) for x, bit in enumerate(row) if bit == "1")
    return (f'<svg class="qr" viewBox="0 0 {size} {size}" xmlns="http://www.w3.org/2000/svg" shape-rendering="crispEdges">'
            f'<rect width="{size}" height="{size}" fill="#fff"/><path d="{path}" fill="#000"/></svg>')


# --- Bilder --------------------------------------------------------------------------------------------------

def data_uri(path):
    """Images go into the print page itself, so Chrome never prints before one has loaded."""
    return "data:image/png;base64," + base64.b64encode(Path(path).read_bytes()).decode()


def save_board(name, fen, web=True, **marks):
    """Print PNG in _build (and a WebP in assets/ratgeber for the web pages); returns the PNG as data URI."""
    img = boards.render(fen, square=90, **marks)  # 720 px: about 300 dpi at 60 mm
    img.save(BUILD / f"{name}.png")
    if web:
        img.resize((560, 560), Image.LANCZOS).save(WEB_ASSETS / f"{name}.webp", quality=88)
    return data_uri(BUILD / f"{name}.png")


def diagram(src, alt):
    ranks = "".join(f"<span>{r}</span>" for r in range(8, 0, -1))
    files = "".join(f"<span>{f}</span>" for f in "abcdefgh")
    return (f'<div class="diagram"><div class="ranks">{ranks}</div><img src="{src}" alt="{html.escape(alt)}">'
            f'<div class="corner"></div><div class="files">{files}</div></div>')


SNOWFLAKE = ('<svg viewBox="-12 -12 24 24" class="flake"><g stroke="currentColor" stroke-width="1.4" '
             'stroke-linecap="round" fill="none">' +
             "".join(f'<g transform="rotate({a})"><path d="M0 0V-10M0 -6l-3 -2.5M0 -6l3 -2.5"/></g>'
                     for a in range(0, 360, 60)) + "</g></svg>")
STAR = ('<svg viewBox="-12 -12 24 24" class="flake"><path d="M0 -10L2.9 -3.1L10 -3.1L4.3 1.2L6.5 8.5L0 4.2'
        'L-6.5 8.5L-4.3 1.2L-10 -3.1L-2.9 -3.1Z" fill="none" stroke="currentColor" stroke-width="1.3" '
        'stroke-linejoin="round"/></svg>')


# --- Druckvorlage --------------------------------------------------------------------------------------------

BASE_CSS = """
@page { size: A4; margin: 0; }
* { box-sizing: border-box; }
html, body { margin: 0; padding: 0; }
body { font-family: 'Outfit', sans-serif; color: #0f172a; font-size: 10pt; line-height: 1.35;
       -webkit-print-color-adjust: exact; print-color-adjust: exact; }
.page { position: relative; width: 210mm; height: 297mm; padding: 12mm 13mm 0; overflow: hidden; break-after: page; }
.page:last-child { break-after: auto; }
h1, h2, h3, p { margin: 0; }
.brand { font-weight: 700; letter-spacing: 0.04em; color: #8a5a00; font-size: 9pt; text-transform: uppercase; }
.footer { position: absolute; left: 13mm; right: 13mm; bottom: 9mm; height: 17mm; display: flex; align-items: center;
          gap: 4mm; border-top: 0.4mm solid #d6c7a6; padding-top: 2.5mm; }
.footer .qr { width: 15mm; height: 15mm; flex: none; }
.footer .site { font-weight: 800; font-size: 13pt; color: #0f172a; }
.footer .small { font-size: 7.5pt; color: #475569; line-height: 1.3; }
.footer .pageno { margin-left: auto; font-size: 8pt; color: #475569; white-space: nowrap; }
.diagram { display: grid; grid-template-columns: 3.5mm 1fr; grid-template-rows: auto 3.5mm; }
.diagram img { display: block; width: 100%; border: 0.35mm solid #5b4a2e; }
.diagram .ranks { display: flex; flex-direction: column; justify-content: space-around; font-size: 6.5pt;
                  color: #475569; text-align: left; }
.diagram .files { display: flex; justify-content: space-around; font-size: 6.5pt; color: #475569; }
"""


def footer(qr, label, page, pages, lang="de"):
    f = FOOTER[lang]
    return (f'<div class="footer">{qr}<div><div class="site">chessleo.de</div>'
            f'<div class="small">{f["by"].format(label=label)} · {f["licence"]} · {f["stand"]}</div></div>'
            f'<div class="pageno">{f["page"].format(page=page, pages=pages)}</div></div>')


def cjk_css(script):
    """Chinese glyphs from Noto Sans SC/TC (OFL); Latin letters and digits stay in Outfit."""
    path = FONTS / CJK_FONTS[script]
    if not path.exists():
        sys.exit(f"{path.relative_to(ROOT)} fehlt – Quelle und Lizenz: tools/fonts/README.md")
    family = f"Noto Sans {script}"
    return (f"@font-face {{ font-family: '{family}'; font-weight: 100 900; "
            f"src: url('/tools/fonts/{CJK_FONTS[script]}') format('truetype'); }}\n"
            f"body {{ font-family: 'Outfit', '{family}', sans-serif; }}\n"
            f".brand {{ letter-spacing: 0.02em; }}\n")


def document(title, css, pages_html, html_lang="de", cjk=None):
    extra = cjk_css(cjk) if cjk else ""
    return (f'<!DOCTYPE html><html lang="{html_lang}"><head><meta charset="UTF-8"><title>{html.escape(title)}</title>'
            f'<link href="/assets/fonts/fonts.css" rel="stylesheet"><style>{BASE_CSS}{css}{extra}</style></head>'
            f'<body>{"".join(pages_html)}</body></html>')


# --- Rätselheft ----------------------------------------------------------------------------------------------

BOOKLET_CSS = """
.cover h1 { font-size: 30pt; line-height: 1.1; margin-top: 6mm; color: #0f172a; }
.cover .sub { font-size: 15pt; font-weight: 600; color: #8a5a00; margin-top: 2mm; }
.cover .top { display: grid; grid-template-columns: 1fr 52mm; gap: 6mm; align-items: end; }
.cover .coach { width: 52mm; display: block; }
.bubble { background: #fff7e0; border: 0.4mm solid #e5c46b; border-radius: 4mm; padding: 3mm 4mm; margin-top: 6mm;
          font-size: 12pt; font-weight: 600; }
.box { border: 0.4mm solid #d6c7a6; border-radius: 3mm; padding: 3.5mm 4.5mm; margin-top: 5mm; }
.box h2 { font-size: 12.5pt; margin-bottom: 1.5mm; }
.box ol, .box ul { margin: 0; padding-left: 5mm; }
.box li { margin: 0.8mm 0; }
.letters { display: grid; grid-template-columns: repeat(3, 1fr); gap: 1mm 4mm; margin-top: 1.5mm; }
.letters b { display: inline-block; width: 5mm; color: #8a5a00; }
.tracker { display: grid; grid-template-columns: repeat(12, 1fr); gap: 1.5mm; margin-top: 2mm; }
.tracker div { text-align: center; font-size: 7pt; color: #475569; }
.tracker .flake { width: 9mm; height: 9mm; display: block; margin: 0 auto 0.5mm; color: #7aa7c7; }
.level-head { display: flex; align-items: baseline; justify-content: space-between; border-bottom: 0.4mm solid #d6c7a6;
              padding-bottom: 2mm; }
.level-head h2 { font-size: 17pt; }
.level-head p { font-size: 9.5pt; color: #475569; }
.grid { display: grid; grid-template-columns: 1fr 1fr; column-gap: 12mm; row-gap: 4.5mm; margin-top: 4mm; }
.puzzle { width: 63mm; margin: 0 auto; }
.puzzle .p-head { display: flex; justify-content: space-between; align-items: center; font-size: 9.5pt; margin-bottom: 1mm; }
.puzzle .num { font-weight: 800; font-size: 11pt; }
.turn { display: inline-flex; align-items: center; gap: 1.5mm; font-weight: 600; }
.turn i { width: 3.2mm; height: 3.2mm; border-radius: 50%; border: 0.35mm solid #0f172a; display: inline-block; }
.turn i.black { background: #0f172a; }
.turn i.white { background: #fff; }
.answer { margin-top: 2mm; font-size: 9pt; display: flex; gap: 2mm; align-items: flex-end; }
.answer span { flex: 1; border-bottom: 0.3mm solid #94a3b8; height: 4mm; }
.solutions { columns: 2; column-gap: 8mm; margin-top: 4mm; }
.solution { break-inside: avoid; margin-bottom: 2.6mm; font-size: 8.6pt; line-height: 1.3; }
.solution .s-head { font-size: 9.5pt; }
.solution b.move { color: #8a5a00; font-size: 10.5pt; }
.more { background: #f6f1e4;
        border-radius: 3mm; padding: 4mm 5mm; margin-top: 2mm; }
.more h3 { font-size: 12pt; margin-bottom: 1mm; }
.more .qr { width: 26mm; height: 26mm; }
"""


def booklet(season, lang="de"):
    BUILD.mkdir(parents=True, exist_ok=True)
    t = BOOKLET[lang]
    qr = qr_svg(t["qr"])
    label = t["label"]
    pages_total = 6
    winter = season == "winter"
    deco = SNOWFLAKE if winter else STAR
    title = t["title_winter"] if winter else t["title_year"]
    tracker = "".join(f"<div>{deco}{n}</div>" for n in range(1, 25))
    white = f'<span class="turn"><i class="white"></i>{t["white"]}</span>'
    black = f'<span class="turn"><i class="black"></i>{t["black"]}</span>'
    how = "\n      ".join(f"<li>{line.format(white=white, black=black)}</li>" for line in t["how"])
    letters = "".join(f"<span><b>{a}</b>{b}</span>" for a, b in t["letters"])
    cover = f"""
<section class="page cover">
  <div class="brand">{t["brand"]}</div>
  <div class="top">
    <div>
      <h1>{title}</h1>
      <p class="sub">{t["sub"]}</p>
      <p class="bubble">{t["bubble"]}</p>
    </div>
    <img class="coach" src="{data_uri(ROOT / 'assets' / 'coach-vogel-freigestellt.png')}" alt="{t["coach_alt"]}">
  </div>
  <div class="box">
    <h2>{t["how_head"]}</h2>
    <ol>
      {how}
    </ol>
  </div>
  <div class="box">
    <h2>{t["write_head"]}</h2>
    <p>{t["write"]}</p>
    <div class="letters">{letters}</div>
    <p style="margin-top:1.5mm">{t["example"]}</p>
  </div>
  <div class="box">
    <h2>{t["trick_head"]}</h2>
    <p>{t["trick"]}</p>
  </div>
  <div class="box">
    <h2>{t["plan_head"]}</h2>
    <p>{t["plan_winter"] if winter else t["plan_year"]}</p>
    <div class="tracker">{tracker}</div>
  </div>
  {footer(qr, label, 1, pages_total, lang)}
</section>"""
    pages = [cover]
    for level, (heading, hint) in enumerate(t["levels"], 1):
        items = [(n, p) for n, p in enumerate(PUZZLES, 1) if p["level"] == level]
        for half in (items[:6], items[6:]):
            cells = []
            for number, puzzle in half:
                board = chess.Board(puzzle["fen"])
                src = save_board(f"raetsel-{number:02d}", puzzle["fen"], web=False)
                white_to_move = board.turn == chess.WHITE
                turn = (f'<span class="turn"><i class="{"white" if white_to_move else "black"}"></i>'
                        f'{t["to_move_white"] if white_to_move else t["to_move_black"]}</span>')
                name = t["puzzle"].format(n=number)
                cells.append(f'<div class="puzzle"><div class="p-head"><span class="num">{name}</span>{turn}</div>'
                             f'{diagram(src, name)}'
                             f'<div class="answer">{t["your_move"]}<span></span></div></div>')
            page_no = len(pages) + 1
            pages.append(f"""
<section class="page">
  <div class="level-head"><h2>{heading}</h2><p>{hint} · {t["find"]}</p></div>
  <div class="grid">{''.join(cells)}</div>
  {footer(qr, label, page_no, pages_total, lang)}
</section>""")
    solutions = []
    queen, rook = ("D", "T") if lang == "de" else ("Q", "R")
    for number, puzzle in enumerate(PUZZLES, 1):
        board = chess.Board(puzzle["fen"])
        move = german(puzzle["move"]) if lang == "de" else puzzle["move"]
        if "=" in puzzle["move"]:
            move += f" ({t['promotion_or']} " + move.replace(f"={queen}", f"={rook}") + ")"
        side = "" if board.turn == chess.WHITE else t["black_side"]
        name = puzzle["name"] if lang == "de" else puzzle["name_en"]
        text = puzzle["text"] if lang == "de" else puzzle["text_en"]
        solutions.append(f'<div class="solution"><div class="s-head"><b>{number}.</b> <b class="move">{move}</b>{side} – '
                         f'<b>{html.escape(name)}</b></div>{html.escape(text)}</div>')
    pages.append(f"""
<section class="page">
  <div class="level-head"><h2>{t["solutions"]}</h2><p>{t["solutions_hint"]}</p></div>
  <div class="solutions">{''.join(solutions)}</div>
  <div class="more">
    <div>
      <h3>{t["more_head"]}</h3>
      <p>{t["more"]}</p>
    </div>
  </div>
  {footer(qr, label, len(pages) + 1, pages_total, lang)}
</section>""")
    assert len(pages) == pages_total, len(pages)
    path = BUILD / ("raetselheft.html" if lang == "de" else f"raetselheft-{lang}.html")
    path.write_text(document(f"{title} – ChessLeo", BOOKLET_CSS, pages, t["html_lang"]), encoding="utf-8")
    return path


# --- Poster --------------------------------------------------------------------------------------------------

POSTER_CSS = """
.poster h1 { font-size: 27pt; line-height: 1.1; margin-top: 2mm; }
.poster .sub { font-size: 11.5pt; color: #475569; margin-top: 1mm; }
.pieces { display: grid; grid-template-columns: repeat(3, 1fr); gap: 4mm 5mm; margin-top: 4mm; }
.piece { border: 0.4mm solid #d6c7a6; border-radius: 3mm; padding: 2.5mm 3mm 3mm; }
.piece .name { display: flex; align-items: center; gap: 2mm; }
.piece .name img { width: 10mm; height: 10mm; }
.piece h2 { font-size: 14pt; line-height: 1; }
.piece .meta { font-size: 8pt; color: #475569; margin-top: 0.8mm; line-height: 1.25; }
.piece .diagram { width: 42mm; margin: 1.2mm auto 0; }
.piece .meta b { color: #8a5a00; }
.piece p.rule { font-size: 8.8pt; line-height: 1.3; margin-top: 1.5mm; }
.legend { display: flex; gap: 5mm; font-size: 8.6pt; margin-top: 2mm; align-items: center; }
.legend i { display: inline-block; width: 3.4mm; height: 3.4mm; border-radius: 50%; vertical-align: -0.6mm; margin-right: 1.2mm; }
.legend i.dot { background: #1e6e3c; }
.legend i.ring { border: 0.6mm solid #be2828; }
.bottom { display: grid; grid-template-columns: 50mm 1fr 1fr; gap: 5mm; margin-top: 4mm; }
.bottom h3 { font-size: 11.5pt; margin-bottom: 1mm; }
.bottom ul { margin: 1mm 0 0; padding-left: 4mm; font-size: 8.4pt; line-height: 1.3; }
.bottom li { margin: 0.7mm 0; }
.rules p { font-size: 8.1pt; line-height: 1.28; margin-top: 1mm; }
.rules b { color: #8a5a00; }
"""

PIECE_TYPES = {"king": chess.KING, "queen": chess.QUEEN, "rook": chess.ROOK, "bishop": chess.BISHOP,
               "knight": chess.KNIGHT, "pawn": chess.PAWN}


def piece_board(piece_type, square):
    """FEN and marks for one poster panel."""
    if piece_type == chess.PAWN:
        board = chess.Board(None)
        for sq, pc in (("e2", "P"), ("b4", "P"), ("b5", "p"), ("a5", "n"), ("c5", "r")):
            board.set_piece_at(chess.parse_square(sq), chess.Piece.from_symbol(pc))
        return board.board_fen(), dict(dots=["e3", "e4"], rings=["a5", "c5"])
    board = chess.Board(None)
    sq = chess.parse_square(square)
    board.set_piece_at(sq, chess.Piece(piece_type, chess.WHITE))
    if piece_type == chess.KNIGHT:  # own pawns around: the knight jumps over them
        for name in ("d3", "d5", "c4", "e4"):
            board.set_piece_at(chess.parse_square(name), chess.Piece(chess.PAWN, chess.WHITE))
    dots = [chess.square_name(t) for t in board.attacks(sq) if board.piece_at(t) is None]
    return board.board_fen(), dict(dots=dots)


def poster(size, lang="de"):
    BUILD.mkdir(parents=True, exist_ok=True)
    t = POSTER[lang]
    qr = qr_svg(t["qr"])
    panels = []
    for i, (kind, square, value) in enumerate(POSTER_ORDER):
        piece_type = PIECE_TYPES[kind]
        name, letter, rule = t["names"][i], t["letters"][i], t["rules"][i]
        fen, marks = piece_board(piece_type, square)
        src = save_board(f"figur-{chess.piece_name(piece_type)}", fen, web=False, **marks)
        icon = boards.piece_image(chess.Piece(piece_type, chess.WHITE), 256)
        icon.save(BUILD / f"icon-{chess.piece_name(piece_type)}.png")
        icon.resize((96, 96), Image.LANCZOS).save(WEB_ASSETS / f"icon-{chess.piece_name(piece_type)}.webp", quality=90)
        meta = (f'{t["letter"]}<b>{t["none"] if letter is None else letter}</b><br>'
                f'{t["value"]}<b>{t["king_value"] if value is None else value}</b>')
        panels.append(f'<div class="piece"><div class="name"><img src="{data_uri(BUILD / f"icon-{chess.piece_name(piece_type)}.png")}" alt="">'
                      f'<div><h2>{name}</h2><div class="meta">{meta}</div></div></div>'
                      f'{diagram(src, name)}<p class="rule">{rule}</p></div>')
    start = save_board("aufstellung", chess.STARTING_BOARD_FEN)
    page = f"""
<section class="page poster">
  <div class="brand">{t["brand"]}</div>
  <h1>{t["title"]}</h1>
  <div class="legend"><span><i class="dot"></i>{t["legend_move"]}</span>
    <span><i class="ring"></i>{t["legend_capture"]}</span>
    <span>{t["legend_note"]}</span></div>
  <div class="pieces">{''.join(panels)}</div>
  <div class="bottom">
    <div>
      <h3>{t["setup"]}</h3>
      {diagram(start, t["setup_alt"])}
    </div>
    <div class="rules">
      <h3>{t["start"]}</h3>
      <p>{t["start_text"]}</p>
      <h3 style="margin-top:2.5mm">{t["check_head"]}</h3>
      <p>{t["check"]}</p>
      <p>{t["mate"]}</p>
      <p>{t["stalemate"]}</p>
    </div>
    <div class="rules">
      <h3>{t["special_head"]}</h3>
      <p>{t["castling"]}</p>
      <p>{t["promotion"]}</p>
      <p>{t["en_passant"]}</p>
    </div>
  </div>
  {footer(qr, t["label"], 1, 1, lang)}
</section>"""
    css = POSTER_CSS
    if size == "A3":  # same layout, scaled up 1.414 onto an A3 sheet
        css += "@page { size: A3; margin: 0; } .page { zoom: 1.41421; }"
    suffix = "" if lang == "de" else f"-{lang}"
    path = BUILD / f"poster{suffix}-{size.lower()}.html"
    path.write_text(document(t["doc_title"], css, [page], t["html_lang"], t.get("cjk")), encoding="utf-8")
    return path


# --- Bilder für den Artikel „Schachregeln einfach erklärt“ ----------------------------------------------------

ARTICLE_BOARDS = {
    "regeln-matt": ("R3k3/8/4K3/8/8/8/8/8 b - - 0 1", {}),
    "regeln-patt": ("7k/5K2/6Q1/8/8/8/8/8 b - - 0 1", {}),
    "regeln-rochade-vorher": ("4k3/8/8/8/8/8/8/4K2R w K - 0 1", dict(dots=["g1"])),
    "regeln-rochade-nachher": ("4k3/8/8/8/8/8/8/5RK1 b - - 0 1", {}),
    "regeln-en-passant": ("4k3/8/8/3pP3/8/8/8/4K3 w - d6 0 1", dict(dots=["d6"], rings=["d5"])),
    # Artikel „Ab welchem Alter …“: Mini-Spiele ohne König
    "alter-bauernkrieg": ("8/pppppppp/8/8/8/8/PPPPPPPP/8", {}),
    "alter-turm-sammelt": ("8/8/1p4p1/8/8/1p4p1/8/3R4", dict(dots=["d2", "d3", "d4", "d5", "d6", "d7", "d8",
                                                              "a1", "b1", "c1", "e1", "f1", "g1", "h1"])),
}


def article_boards():
    """Checks what the article says about each picture, then writes the WebP files."""
    assert chess.Board(ARTICLE_BOARDS["regeln-matt"][0]).is_checkmate()
    assert chess.Board(ARTICLE_BOARDS["regeln-patt"][0]).is_stalemate()
    before = chess.Board(ARTICLE_BOARDS["regeln-rochade-vorher"][0])
    before.push_san("O-O")
    assert before.board_fen() == chess.Board(ARTICLE_BOARDS["regeln-rochade-nachher"][0]).board_fen()
    ep = chess.Board(ARTICLE_BOARDS["regeln-en-passant"][0])
    assert ep.is_valid() and ep.has_legal_en_passant() and "exd6" in [ep.san(m) for m in ep.legal_moves]
    for name, (fen, marks) in ARTICLE_BOARDS.items():
        save_board(name, fen, **marks)


# --- PDF und Vorschau ----------------------------------------------------------------------------------------

class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def serve():
    handler = functools.partial(QuietHandler, directory=str(ROOT))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def print_pdf(server, page, out):
    url = f"http://127.0.0.1:{server.server_address[1]}/{page.relative_to(ROOT).as_posix()}"
    profile = ROOT / "_build" / "chrome-profile"
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-first-run", "--no-default-browser-check",
                    f"--user-data-dir={profile}", "--no-pdf-header-footer", "--virtual-time-budget=8000",
                    f"--print-to-pdf={out}", url], check=True, capture_output=True, timeout=180)
    print(f"{out.relative_to(ROOT)}: {out.stat().st_size // 1024} KB")


def previews(pdf, prefix, pages, width=900):
    tmp = BUILD / f"preview-{prefix}"
    subprocess.run(["swift", str(ROOT / "tools" / "ratgeber" / "pdf_pages.swift"), str(pdf), str(tmp), "110"],
                   check=True, capture_output=True)
    for page in pages:
        img = Image.open(f"{tmp}-{page}.png").convert("RGB")
        img = img.resize((width, round(img.height * width / img.width)), Image.LANCZOS)
        img.save(WEB_ASSETS / f"{prefix}-seite-{page}.webp", quality=86)
        if page == pages[0]:  # social preview (Open Graph, Pinterest)
            img.save(WEB_ASSETS / f"{prefix}-vorschau.jpg", quality=84, optimize=True)


def overflowing(server, page):
    """Content that runs into the footer (the page cuts it off silently): returns the overlap in px, or 0."""
    script = ("<script>window.addEventListener('load',function(){document.fonts.ready.then(function(){"
              "var worst=0;document.querySelectorAll('.page').forEach(function(p){var f=p.querySelector('.footer');"
              "if(!f)return;var limit=f.getBoundingClientRect().top;"
              "p.querySelectorAll('h1,h2,h3,p,li,img,.diagram,.puzzle,.solution,.more,.tracker').forEach(function(e){"
              "var d=e.getBoundingClientRect().bottom-limit;if(d>worst)worst=d;});});"
              "document.body.setAttribute('data-overlap',Math.ceil(worst));});});</script>")
    probe = page.with_name(page.stem + "-probe.html")
    probe.write_text(page.read_text(encoding="utf-8").replace("</body>", script + "</body>"), encoding="utf-8")
    url = f"http://127.0.0.1:{server.server_address[1]}/{probe.relative_to(ROOT).as_posix()}"
    profile = ROOT / "_build" / "chrome-profile"
    run = subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-first-run", "--no-default-browser-check",
                          f"--user-data-dir={profile}", "--virtual-time-budget=8000", "--dump-dom", url],
                         capture_output=True, text=True, timeout=180, check=True)
    found = re.search(r'data-overlap="(-?\d+)"', run.stdout)
    if not found:
        sys.exit(f"{page.name}: Messung lief nicht")
    return max(0, int(found.group(1)))


def pdf_fonts(pdfs):
    """{pdf: font names without the subset prefix} (ABCDEF+Outfit-Thin → Outfit-Thin), read by pdf_fonts.swift."""
    run = subprocess.run(["swift", str(ROOT / "tools" / "ratgeber" / "pdf_fonts.swift"), *map(str, pdfs)],
                         check=True, capture_output=True, text=True)
    found = {Path(p): set() for p in pdfs}
    for line in run.stdout.splitlines():
        path, name = line.split("\t", 1)
        found[Path(path)].add(name.split("+", 1)[-1])
    return found


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--season", choices=["winter", "none"], default="winter")
    parser.add_argument("--images-only", action="store_true",
                        help="only the article pictures; leaves the PDFs untouched (Chrome stamps a new date into them)")
    parser.add_argument("--lang", action="append", choices=sorted(POSTER),
                        help="only these languages (repeatable); default: all")
    args = parser.parse_args()
    if args.images_only:
        BUILD.mkdir(parents=True, exist_ok=True)
        WEB_ASSETS.mkdir(parents=True, exist_ok=True)
        article_boards()
        return
    problems = check_puzzles()
    if problems:
        sys.exit("Rätsel fehlerhaft:\n" + "\n".join(problems))
    langs = args.lang or list(POSTER)
    for folder in (BUILD, DOWNLOADS, WEB_ASSETS):
        folder.mkdir(parents=True, exist_ok=True)
    server = serve()
    built, errors = [], []
    try:
        for lang in [x for x in BOOKLET if x in langs]:
            page = booklet(args.season, lang)
            overlap = overflowing(server, page)
            if overlap:
                errors.append(f"Rätselheft {lang}: {overlap} px laufen in die Fußzeile")
            out = DOWNLOADS / BOOKLET[lang]["pdf"]
            print_pdf(server, page, out)
            previews(out, BOOKLET[lang]["preview"], [1, 2, 6])
            built.append(out)
        for lang in langs:
            for size in ("A4", "A3"):
                page = poster(size, lang)
                if size == "A4":
                    overlap = overflowing(server, page)
                    if overlap:
                        errors.append(f"Poster {lang}: {overlap} px laufen in die Fußzeile")
                out = DOWNLOADS / POSTER[lang]["pdf"].format(size=size.lower())
                print_pdf(server, page, out)
                built.append(out)
            if lang in ("de", "en"):
                previews(DOWNLOADS / POSTER[lang]["pdf"].format(size="a4"), "poster" if lang == "de" else "poster-en", [1])
        article_boards()
    finally:
        server.shutdown()
    for pdf, names in pdf_fonts(built).items():
        bad = sorted(f for f in names if not f.startswith(ALLOWED_FONTS))
        if bad or not names:
            errors.append(f"{pdf.name}: fremde oder keine Schrift {bad}")
    if errors:
        sys.exit("\n".join(errors))


if __name__ == "__main__":
    main()
