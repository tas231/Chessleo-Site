#!/usr/bin/env python3
"""Baut die kostenlosen Downloads der Ratgeber-Seiten (Plan: docs/RATGEBER_PLAN.md im App-Repo).

  ../ChessLeo/venv/bin/python -I tools/build_ratgeber.py [--season winter|none]

Schreibt
  downloads/chessleo-schachraetsel-matt-in-1.pdf     Rätselheft: 24 × Matt in 1 mit Lösungen (P1/P2)
  downloads/chessleo-schachfiguren-poster-a4.pdf     Poster „So ziehen die Schachfiguren“ (P4)
  downloads/chessleo-schachfiguren-poster-a3.pdf
  assets/ratgeber/*.webp                             Brett- und Vorschaubilder für die Webseiten
Zwischendateien liegen in _build/ (nicht im Git).

--season winter (Standard bis zum Ende der Weihnachtsferien) gibt dem Heft das Winter-Deckblatt,
--season none das ganzjährige. Die Adresse der PDF-Datei bleibt dieselbe.

Braucht python-chess und Pillow (venv der App), Google Chrome und swift (macOS). Jedes Rätsel wird vor dem
Bauen geprüft: gültige Stellung, genau ein Mattzug (tools/ratgeber/puzzles.py).
Bilder: nur der eigene Figurensatz „Klassisch“ (piece_classic_*) und Coach Vogel. Schrift: nur Outfit (OFL).
"""
import argparse
import base64
import functools
import html
import http.server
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

BUILD = ROOT / "_build" / "ratgeber"
DOWNLOADS = ROOT / "downloads"
WEB_ASSETS = ROOT / "assets" / "ratgeber"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
SITE = "https://chessleo.de"
URL_RAETSEL = f"{SITE}/ratgeber/schachraetsel-kinder.html"
URL_POSTER = f"{SITE}/ratgeber/schachfiguren-poster.html"
LICENCE = "Kostenlos für Familie, Schule und Verein. Weitergeben erlaubt. Verkaufen nicht erlaubt, auch nicht in "\
          "geänderter Form."
STAND = "Stand: Dezember 2026"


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


def footer(qr, label, page, pages):
    return (f'<div class="footer">{qr}<div><div class="site">chessleo.de</div>'
            f'<div class="small">{label} von ChessLeo Academy · {LICENCE} · {STAND}</div></div>'
            f'<div class="pageno">Seite {page} von {pages}</div></div>')


def document(title, css, pages_html):
    return (f'<!DOCTYPE html><html lang="de"><head><meta charset="UTF-8"><title>{html.escape(title)}</title>'
            f'<link href="/assets/fonts/fonts.css" rel="stylesheet"><style>{BASE_CSS}{css}</style></head>'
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


def booklet(season):
    BUILD.mkdir(parents=True, exist_ok=True)
    qr = qr_svg(URL_RAETSEL)
    label = "Rätselheft"
    pages_total = 6
    winter = season == "winter"
    deco = SNOWFLAKE if winter else STAR
    title = "Schachrätsel für die Winterferien" if winter else "Schachrätsel für Kinder"
    tracker = "".join(f"<div>{deco}{n}</div>" for n in range(1, 25))
    cover = f"""
<section class="page cover">
  <div class="brand">ChessLeo Academy · Rätselheft zum Ausdrucken</div>
  <div class="top">
    <div>
      <h1>{title}</h1>
      <p class="sub">24 × Matt in 1 – mit Lösungen</p>
      <p class="bubble">Findest du den einen Zug, der den König mattsetzt? Ich bin Coach Vogel und drücke dir die Daumen!</p>
    </div>
    <img class="coach" src="{data_uri(ROOT / 'assets' / 'coach-vogel-freigestellt.png')}" alt="Coach Vogel">
  </div>
  <div class="box">
    <h2>So geht’s</h2>
    <ol>
      <li>Schau zuerst, wer am Zug ist: <span class="turn"><i class="white"></i>Weiß</span> oder <span class="turn"><i class="black"></i>Schwarz</span>.</li>
      <li>Suche den Zug, der mattsetzt: Der König steht im Schach und kann sich nicht mehr retten.</li>
      <li>Male einen Pfeil auf das Brett oder schreibe den Zug auf die Linie.</li>
      <li>Stufe 1 ist leicht, Stufe 2 ist knifflig. Die Lösungen stehen auf der letzten Seite.</li>
    </ol>
  </div>
  <div class="box">
    <h2>So schreibt man einen Zug</h2>
    <p>Zuerst der Buchstabe der Figur, dann das Feld, auf das sie zieht. Beim Bauern steht nur das Feld.</p>
    <div class="letters">
      <span><b>K</b>König</span><span><b>D</b>Dame</span><span><b>T</b>Turm</span>
      <span><b>L</b>Läufer</span><span><b>S</b>Springer</span><span><b>x</b>schlägt</span>
    </div>
    <p style="margin-top:1.5mm">Beispiel: <b>Td8</b> heißt „Turm zieht nach d8“. Ein <b>#</b> hinter dem Zug heißt Matt.</p>
  </div>
  <div class="box">
    <h2>Coach Vogels Trick</h2>
    <p>Ein König im Schach hat drei Rettungen: <b>wegziehen</b>, <b>eine Figur dazwischenstellen</b> oder
    <b>den Angreifer schlagen</b>. Prüfe bei deinem Zug alle drei. Klappt keine davon, ist es Matt!</p>
  </div>
  <div class="box">
    <h2>Mein Rätselplan</h2>
    <p>Male für jedes gelöste Rätsel {'eine Schneeflocke' if winter else 'einen Stern'} an.</p>
    <div class="tracker">{tracker}</div>
  </div>
  {footer(qr, label, 1, pages_total)}
</section>"""
    pages = [cover]
    for level, (heading, hint) in ((1, ("Stufe 1 – leicht", "Turm, Dame und ihre Helfer")),
                                   (2, ("Stufe 2 – knifflig", "Springer, Läufer, Bauern und Tricks"))):
        items = [(n, p) for n, p in enumerate(PUZZLES, 1) if p["level"] == level]
        for half in (items[:6], items[6:]):
            cells = []
            for number, puzzle in half:
                board = chess.Board(puzzle["fen"])
                src = save_board(f"raetsel-{number:02d}", puzzle["fen"], web=False)
                white = board.turn == chess.WHITE
                turn = (f'<span class="turn"><i class="{"white" if white else "black"}"></i>'
                        f'{"Weiß" if white else "Schwarz"} am Zug</span>')
                cells.append(f'<div class="puzzle"><div class="p-head"><span class="num">Aufgabe {number}</span>{turn}</div>'
                             f'{diagram(src, f"Aufgabe {number}")}'
                             f'<div class="answer">Dein Zug:<span></span></div></div>')
            page_no = len(pages) + 1
            pages.append(f"""
<section class="page">
  <div class="level-head"><h2>{heading}</h2><p>{hint} · Finde das Matt in einem Zug.</p></div>
  <div class="grid">{''.join(cells)}</div>
  {footer(qr, label, page_no, pages_total)}
</section>""")
    solutions = []
    for number, puzzle in enumerate(PUZZLES, 1):
        board = chess.Board(puzzle["fen"])
        move = german(puzzle["move"])
        if "=" in puzzle["move"]:
            move += " (oder " + move.replace("=D", "=T") + ")"
        side = "" if board.turn == chess.WHITE else " (Schwarz)"
        solutions.append(f'<div class="solution"><div class="s-head"><b>{number}.</b> <b class="move">{move}</b>{side} – '
                         f'<b>{html.escape(puzzle["name"])}</b></div>{html.escape(puzzle["text"])}</div>')
    pages.append(f"""
<section class="page">
  <div class="level-head"><h2>Lösungen</h2><p>Erst selbst probieren, dann nachschauen!</p></div>
  <div class="solutions">{''.join(solutions)}</div>
  <div class="more">
    <div>
      <h3>Weiter üben mit Coach Vogel</h3>
      <p>Das Poster „So ziehen die Schachfiguren“ und die Schachregeln einfach erklärt gibt es kostenlos auf
      <b>chessleo.de</b>. In der App ChessLeo Academy lernen Kinder mit Coach Vogel Schritt für Schritt Schach, vom
      ersten Zug bis zum Matt – für iPhone, iPad und Mac, als Einmalkauf ohne Werbung.</p>
    </div>
  </div>
  {footer(qr, label, len(pages) + 1, pages_total)}
</section>""")
    assert len(pages) == pages_total, len(pages)
    path = BUILD / "raetselheft.html"
    path.write_text(document(f"{title} – ChessLeo", BOOKLET_CSS, pages), encoding="utf-8")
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

POSTER_PIECES = [
    ("König", "K", "unersetzlich", chess.KING, "e4",
     "Zieht ein Feld in jede Richtung. Er darf nie auf ein Feld, das angegriffen ist."),
    ("Dame", "D", "9", chess.QUEEN, "d4", "Zieht so weit sie will: gerade und schräg."),
    ("Turm", "T", "5", chess.ROOK, "d4", "Zieht so weit er will: gerade nach vorn, nach hinten und zur Seite."),
    ("Läufer", "L", "3", chess.BISHOP, "c4", "Zieht so weit er will, aber nur schräg. Er bleibt immer auf seiner Feldfarbe."),
    ("Springer", "S", "3", chess.KNIGHT, "d4",
     "Springt im „L“: zwei Felder gerade und eins zur Seite oder eins gerade und zwei zur Seite. Er darf über andere Figuren springen."),
    ("Bauer", "–", "1", chess.PAWN, None,
     "Zieht ein Feld vorwärts, beim ersten Zug auch zwei. Er schlägt schräg nach vorn. Steht eine Figur direkt vor ihm, ist er blockiert."),
]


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


def poster(size):
    BUILD.mkdir(parents=True, exist_ok=True)
    qr = qr_svg(URL_POSTER)
    panels = []
    for name, letter, value, piece_type, square, rule in POSTER_PIECES:
        fen, marks = piece_board(piece_type, square)
        src = save_board(f"figur-{chess.piece_name(piece_type)}", fen, **marks)
        icon = boards.piece_image(chess.Piece(piece_type, chess.WHITE), 256)
        icon.save(BUILD / f"icon-{chess.piece_name(piece_type)}.png")
        icon.resize((96, 96), Image.LANCZOS).save(WEB_ASSETS / f"icon-{chess.piece_name(piece_type)}.webp", quality=90)
        letter_text = "Buchstabe: <b>keiner</b>" if letter == "–" else f"Buchstabe: <b>{letter}</b>"
        panels.append(f'<div class="piece"><div class="name"><img src="{data_uri(BUILD / f"icon-{chess.piece_name(piece_type)}.png")}" alt="">'
                      f'<div><h2>{name}</h2><div class="meta">{letter_text}<br>Wert: <b>{value}</b></div></div></div>'
                      f'{diagram(src, name)}<p class="rule">{rule}</p></div>')
    start = save_board("aufstellung", chess.STARTING_BOARD_FEN)
    page = f"""
<section class="page poster">
  <div class="brand">ChessLeo Academy · Poster zum Aufhängen</div>
  <h1>So ziehen die Schachfiguren</h1>
  <div class="legend"><span><i class="dot"></i>hierhin kann die Figur ziehen</span>
    <span><i class="ring"></i>hier kann sie schlagen</span>
    <span>Alle Figuren schlagen so, wie sie ziehen – nur der Bauer nicht.</span></div>
  <div class="pieces">{''.join(panels)}</div>
  <div class="bottom">
    <div>
      <h3>Die Aufstellung</h3>
      {diagram(start, "Grundstellung")}
    </div>
    <div class="rules">
      <h3>Aufstellen und los</h3>
      <p>Rechts unten liegt ein helles Feld. Die Dame steht auf ihrer Farbe: die weiße auf d1 (hell), die schwarze
      auf d8 (dunkel). Weiß beginnt, dann wird abwechselnd gezogen.</p>
      <h3 style="margin-top:2.5mm">Schach, Matt und Patt</h3>
      <p><b>Schach:</b> Der König wird angegriffen. Er muss sofort gerettet werden: wegziehen, dazwischenziehen oder den Angreifer schlagen.</p>
      <p><b>Matt:</b> Der König steht im Schach und kann nicht gerettet werden. Wer mattsetzt, gewinnt die Partie.</p>
      <p><b>Patt:</b> Wer am Zug ist, steht nicht im Schach, hat aber keinen erlaubten Zug. Die Partie endet unentschieden.</p>
    </div>
    <div class="rules">
      <h3>Drei Sonderregeln</h3>
      <p><b>Rochade:</b> König und Turm ziehen in einem Zug: Der König geht zwei Felder zum Turm, der Turm springt über ihn auf das Feld daneben.
      Nur erlaubt, wenn beide noch nicht gezogen haben und alles dazwischen frei ist. Der König darf dabei nicht im Schach stehen, über kein angegriffenes Feld ziehen und auf keinem landen.</p>
      <p><b>Umwandlung:</b> Erreicht ein Bauer die letzte Reihe, wird er sofort zu Dame, Turm, Läufer oder Springer – meistens zur Dame.</p>
      <p><b>En passant:</b> Zieht ein Bauer zwei Felder vor und landet direkt neben einem gegnerischen Bauern, darf dieser ihn im nächsten Zug schräg schlagen, als wäre er nur ein Feld gezogen.</p>
    </div>
  </div>
  {footer(qr, "Poster", 1, 1)}
</section>"""
    css = POSTER_CSS
    if size == "A3":  # same layout, scaled up 1.414 onto an A3 sheet
        css += "@page { size: A3; margin: 0; } .page { zoom: 1.41421; }"
    path = BUILD / f"poster-{size.lower()}.html"
    path.write_text(document("So ziehen die Schachfiguren – ChessLeo", css, [page]), encoding="utf-8")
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


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--season", choices=["winter", "none"], default="winter")
    parser.add_argument("--images-only", action="store_true",
                        help="only the article pictures; leaves the PDFs untouched (Chrome stamps a new date into them)")
    args = parser.parse_args()
    if args.images_only:
        BUILD.mkdir(parents=True, exist_ok=True)
        WEB_ASSETS.mkdir(parents=True, exist_ok=True)
        article_boards()
        return
    problems = check_puzzles()
    if problems:
        sys.exit("Rätsel fehlerhaft:\n" + "\n".join(problems))
    for folder in (BUILD, DOWNLOADS, WEB_ASSETS):
        folder.mkdir(parents=True, exist_ok=True)
    server = serve()
    try:
        heft = DOWNLOADS / "chessleo-schachraetsel-matt-in-1.pdf"
        print_pdf(server, booklet(args.season), heft)
        previews(heft, "raetselheft", [1, 2, 6])
        for size in ("A4", "A3"):
            out = DOWNLOADS / f"chessleo-schachfiguren-poster-{size.lower()}.pdf"
            print_pdf(server, poster(size), out)
        previews(DOWNLOADS / "chessleo-schachfiguren-poster-a4.pdf", "poster", [1])
        article_boards()
    finally:
        server.shutdown()


if __name__ == "__main__":
    main()
