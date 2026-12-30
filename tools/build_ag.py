#!/usr/bin/env python3
"""Baut die Schach-AG für die Grundschule (Plan: docs/SCHACH_AG_PLAN.md im App-Repo).

  ../ChessLeo/venv/bin/python -I tools/build_ag.py [--page-only | --only schulantrag | --eduki]

Schreibt
  downloads/chessleo-schach-ag-leitfaden.pdf        Leitfaden für die Lehrkraft (6 Treffen à 45 Minuten)
  downloads/chessleo-schach-ag-kopiervorlagen.pdf   Schach-Pass, Rätselblätter, Spielkarten, Urkunde
  downloads/chessleo-schach-ag-elternbrief.pdf      Elternbrief zum Ausfüllen
  downloads/chessleo-schul-ipads-app-antrag.pdf     Infoblatt mit den Angaben für den App-Antrag beim Schulträger
  assets/schach-ag/*.webp                           Brettbilder und Vorschaubilder für die Seite
  schach-ag-grundschule.html                        die Seite selbst (aus denselben Texten)
Zwischendateien liegen in _build/ag (nicht im Git). --eduki baut nur die Fassung für eduki.com (tools/ag/eduki.py)
nach _build/ag/eduki und lässt Seite und Downloads unberührt.

Vor dem Bauen: alle Stellungen prüfen (tools/ag/positions.py, python-chess + Stockfish). Nach dem Bauen: kein Text
läuft über den Seitenrand (Chrome misst jede Seite), und kein gesperrter fremder Name steht im Text (BLOCKLIST).
Alle Texte, Spiele, Verse und Stellungen sind eigene (HARD RULE 13.12.2026). Figuren: nur „Klassisch“. Schrift: Outfit.
"""
import argparse
import html
import re
import subprocess
import sys
import time
from pathlib import Path

import chess
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tools" / "ratgeber"))
sys.path.insert(0, str(ROOT / "tools" / "ag"))
import boards  # noqa: E402
import build_ratgeber as rg  # noqa: E402
import content as C  # noqa: E402
import eduki  # noqa: E402
import page_template  # noqa: E402
import positions  # noqa: E402

BUILD = ROOT / "_build" / "ag"
DOWNLOADS = ROOT / "downloads"
WEB = ROOT / "assets" / "schach-ag"
PAGE = ROOT / "schach-ag-grundschule.html"
URL = "https://chessleo.de/schach-ag-grundschule.html"
HOME_URL = "https://chessleo.de/"  # QR auf Kinder- und Elternblättern: dort stehen keine Lösungen
STAND = "Stand: Dezember 2026"
PDF_LEITFADEN = "chessleo-schach-ag-leitfaden.pdf"
PDF_KOPIEN = "chessleo-schach-ag-kopiervorlagen.pdf"
PDF_ELTERN = "chessleo-schach-ag-elternbrief.pdf"
PDF_ANTRAG = "chessleo-schul-ipads-app-antrag.pdf"

# Fremde Namen und Ausdrücke, die nie in unseren Texten stehen dürfen (Urheberrecht, Marken, kein Vergleich mit
# benannten Mitbewerbern). Treffer brechen den Build ab.
BLOCKLIST = ["ChessKid", "Chess Kid", "Story Time", "Storytime", "Stappen", "Fritz", "Fertig &", "Chess Tigers",
             "Chesslandia", "Meet the", "Capture the Flag", "Brave Gäule", "Sumo", "Bonbon", "Chess.com", "Großmeister", "Grandmaster", "Weltmeister", "CSC", "KNSB", "NSCF", "Schachbund", "Chess in Schools",
             "🦜", "Birdie", "Vogel-Coach"]

PIECE_NAMES = {chess.KING: "König", chess.QUEEN: "Dame", chess.ROOK: "Turm", chess.BISHOP: "Läufer",
               chess.KNIGHT: "Springer", chess.PAWN: "Bauer"}
PLURAL = {"König": "Könige", "Dame": "Damen", "Turm": "Türme", "Läufer": "Läufer", "Springer": "Springer",
          "Bauer": "Bauern"}

# --- Brettbilder -----------------------------------------------------------------------------------------------

PALETTES = {"book": ((240, 230, 210), (190, 160, 120)),   # wie im Ratgeber
            "sheet": ((255, 255, 255), (214, 206, 190))}  # Rätselblätter: hell genug zum Anmalen


def render(fen, square=90, palette="book", dots=(), rings=(), crosses=(), coins=(), stars=(), quest=(), arrows=(),
           area=None):
    board = positions.board(fen)
    light, dark = PALETTES[palette]
    img = Image.new("RGB", (8 * square, 8 * square), light)
    draw = ImageDraw.Draw(img)

    def box(name):
        sq = chess.parse_square(name)
        return chess.square_file(sq) * square, (7 - chess.square_rank(sq)) * square

    for sq in chess.SQUARES:
        if (chess.square_file(sq) + chess.square_rank(sq)) % 2 == 0:
            x, y = chess.square_file(sq) * square, (7 - chess.square_rank(sq)) * square
            draw.rectangle([x, y, x + square - 1, y + square - 1], fill=dark)
    for name in coins:
        x, y = box(name)
        r, w = square * 0.3, max(3, square // 22)
        cx, cy = x + square / 2, y + square / 2
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(236, 190, 70), outline=(140, 100, 20), width=w)
        draw.ellipse([cx - r * 0.55, cy - r * 0.55, cx + r * 0.55, cy + r * 0.55], outline=(170, 125, 30), width=w)
    for name in stars:
        x, y = box(name)
        cx, cy, ro, ri = x + square / 2, y + square / 2, square * 0.38, square * 0.16
        import math
        pts = [(cx + (ro if i % 2 == 0 else ri) * math.sin(math.pi * i / 5),
                cy - (ro if i % 2 == 0 else ri) * math.cos(math.pi * i / 5)) for i in range(10)]
        draw.polygon(pts, fill=(245, 196, 40), outline=(120, 85, 10), width=max(3, square // 26))
    for sq, piece in board.piece_map().items():
        x, y = chess.square_file(sq) * square, (7 - chess.square_rank(sq)) * square
        pi = boards.piece_image(piece, square)
        img.paste(pi, (x, y), pi)
    for name in quest:  # Geheimfigur: Fragezeichen geometrisch gezeichnet (keine Systemschrift im Bild)
        x, y = box(name)
        cx, cy, r, w = x + square / 2, y + square / 2, square * 0.38, max(3, square // 22)
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255), outline=(40, 40, 40), width=w)
        hook, hw, top = square * 0.13, max(4, square // 11), cy - square * 0.08
        draw.arc([cx - hook, top - hook, cx + hook, top + hook], start=180, end=90, fill=(25, 25, 25), width=hw)
        draw.line([cx, top + hook - hw / 2, cx, cy + square * 0.1], fill=(25, 25, 25), width=hw)
        d = square * 0.05
        draw.ellipse([cx - d, cy + square * 0.2 - d, cx + d, cy + square * 0.2 + d], fill=(25, 25, 25))
    if area:
        (f0, r0), (f1, r1) = [(chess.square_file(chess.parse_square(n)), chess.square_rank(chess.parse_square(n)))
                              for n in area]
        w = max(4, square // 12)
        draw.rectangle([min(f0, f1) * square + w / 2, (7 - max(r0, r1)) * square + w / 2,
                        (max(f0, f1) + 1) * square - w / 2, (8 - min(r0, r1)) * square - w / 2],
                       outline=(30, 110, 60), width=w)
    for name in dots:
        x, y = box(name)
        r = square * 0.16
        draw.ellipse([x + square / 2 - r, y + square / 2 - r, x + square / 2 + r, y + square / 2 + r], fill=(30, 110, 60))
    for name in rings:
        x, y = box(name)
        w = max(4, square // 14)
        draw.ellipse([x + w, y + w, x + square - w, y + square - w], outline=(190, 40, 40), width=w)
    for name in crosses:
        x, y = box(name)
        m, w = square * 0.3, max(4, square // 14)
        draw.line([x + m, y + m, x + square - m, y + square - m], fill=(190, 40, 40), width=w)
        draw.line([x + square - m, y + m, x + m, y + square - m], fill=(190, 40, 40), width=w)
    if arrows:
        import math
        layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
        pen = ImageDraw.Draw(layer)
        for a, b in arrows:
            (ax, ay), (bx, by) = [(box(n)[0] + square / 2, box(n)[1] + square / 2) for n in (a, b)]
            length = math.hypot(bx - ax, by - ay)
            ux, uy = (bx - ax) / length, (by - ay) / length
            head, half, shaft = square * 0.4, square * 0.22, square * 0.07
            bx, by = bx - ux * square * 0.08, by - uy * square * 0.08
            sx, sy = ax + ux * square * 0.12, ay + uy * square * 0.12
            ex, ey = bx - ux * head, by - uy * head
            px, py = -uy, ux
            pen.polygon([(sx + px * shaft, sy + py * shaft), (ex + px * shaft, ey + py * shaft),
                         (ex + px * half, ey + py * half), (bx, by), (ex - px * half, ey - py * half),
                         (ex - px * shaft, ey - py * shaft), (sx - px * shaft, sy - py * shaft)],
                        fill=(30, 120, 70, 205))
        img = Image.alpha_composite(img.convert("RGBA"), layer).convert("RGB")
    return img


def marks_for(key):
    fen, marks = positions.P[key]
    marks = dict(marks)
    if key in positions.COINS:
        marks["coins"] = positions.COINS[key]
    return fen, marks


_printed = {}


def board_src(key, palette="book"):
    """PNG for print (data URI, cached)."""
    if (key, palette) not in _printed:
        fen, marks = marks_for(key)
        out = BUILD / f"{key}-{palette}.png"
        render(fen, palette=palette, **marks).save(out)
        _printed[(key, palette)] = rg.data_uri(out)
    return _printed[(key, palette)]


def web_board(key):
    fen, marks = marks_for(key)
    render(fen, **marks).resize((560, 560), Image.LANCZOS).save(WEB / f"ag-{key}.webp", quality=88)
    return f"/assets/schach-ag/ag-{key}.webp"


ALT = {"prolog-start": "Grundstellung: Weiß unten, Schwarz oben, jede Seite mit 16 Figuren.",
       "prolog-matt": "Weiß: König g6, Turm a8. Schwarz: König h8. Schwarz ist matt, die Felder g7, g8 und h7 sind mit "
                      "Kreuzen markiert."}


def describe(key):
    """Alt text: pieces per side, then the marks."""
    if key in ALT:
        return ALT[key]
    fen, marks = marks_for(key)
    b = positions.board(fen)
    parts = []
    for color, label in ((chess.WHITE, "Weiß"), (chess.BLACK, "Schwarz")):
        groups = {}
        for sq, piece in sorted(b.piece_map().items()):
            if piece.color == color:
                groups.setdefault(PIECE_NAMES[piece.piece_type], []).append(chess.square_name(sq))
        if groups:
            order = ["König", "Dame", "Turm", "Läufer", "Springer", "Bauer"]
            text = ", ".join(f"{PLURAL[n] if len(groups[n]) > 1 else n} {' und '.join(groups[n])}"
                             for n in order if n in groups)
            parts.append(f"{label}: {text}.")
    for name, label in (("coins", "Spielsteine"), ("stars", "Stern"), ("quest", "Geheimfigur auf"),
                        ("dots", "Zielfelder"), ("rings", "Schlagen"), ("crosses", "Falle")):
        if marks.get(name):
            parts.append(f"{label}: {', '.join(marks[name])}.")
    if marks.get("arrows"):
        parts.append("Pfeile: " + ", ".join(f"{a} nach {b}" for a, b in marks["arrows"]) + ".")
    if marks.get("area"):
        parts.append(f"Quadrat von {marks['area'][0]} bis {marks['area'][1]}.")
    if not parts:
        parts.append("Leeres Brett.")
    return " ".join(parts)


def diagram(key, palette="book"):
    return rg.diagram(board_src(key, palette), describe(key))


def piece_icon(piece_type, color=chess.WHITE, size=160):
    out = BUILD / f"icon-{piece_type}-{int(color)}.png"
    if not out.exists():
        boards.piece_image(chess.Piece(piece_type, color), size).save(out)
    return rg.data_uri(out)


PIECE_TYPES = {"rook": chess.ROOK, "queen": chess.QUEEN, "king": chess.KING, "knight": chess.KNIGHT,
               "pawn": chess.PAWN, "bishop": chess.BISHOP}


def image_uri(path, width=None):
    """Site pictures (WebP) as PNG data URI, optionally scaled."""
    img = Image.open(path).convert("RGBA")
    if width:
        img = img.resize((width, round(img.height * width / img.width)), Image.LANCZOS)
    out = BUILD / (Path(path).stem + f"-{width or 'full'}.png")
    img.save(out)
    return rg.data_uri(out)


# Kleine Bretter für den Schnellstart: jede Figur mit ihren Feldern
def rule_boards():
    specs = {
        "regel-turm": ("8/8/8/8/3R4/8/8/8", chess.parse_square("d4")),
        "regel-laeufer": ("8/8/8/8/3B4/8/8/8", chess.parse_square("d4")),
        "regel-dame": ("8/8/8/8/3Q4/8/8/8", chess.parse_square("d4")),
        "regel-koenig": ("8/8/8/8/4K3/8/8/8", chess.parse_square("e4")),
        "regel-springer": ("8/8/8/8/3N4/8/8/8", chess.parse_square("d4")),
    }
    for key, (fen, sq) in specs.items():
        b = positions.board(fen)
        positions.P[key] = (fen, dict(dots=[chess.square_name(s) for s in b.attacks(sq)]))
    positions.P["regel-bauer"] = ("8/8/1npn4/2P5/8/8/4P3/8", dict(dots=["e3", "e4"], rings=["b6", "d6"]))
    b = positions.board("8/8/1npn4/2P5/8/8/4P3/8")
    assert positions.captures(b, "c5") == ["b6", "d6"] and b.piece_at(chess.parse_square("c6"))


def _star_points():
    import math
    return " ".join(f"{10 + (9.5 if i % 2 == 0 else 4) * math.sin(math.pi * i / 5):.2f},"
                    f"{10.5 - (9.5 if i % 2 == 0 else 4) * math.cos(math.pi * i / 5):.2f}" for i in range(10))


STAR = (f'<svg class="star" viewBox="0 0 20 20" aria-hidden="true"><polygon points="{_star_points()}" '
        f'fill="#f2c230" stroke="#8a5a00" stroke-width="1.2" stroke-linejoin="round"/></svg>')


def star_icons(n):
    return f'<span class="stars" title="{n} von 3 Sternen">{STAR * n}</span>'


def esc(text):
    return html.escape(text, quote=False).replace("\n", "<br>")


# --- Druck: gemeinsame Teile -------------------------------------------------------------------------------------

PRINT_CSS = """
.page { padding: 0; }
.content { position: absolute; left: 13mm; right: 13mm; top: 11mm; bottom: 28mm; overflow: hidden; }
.content.full { bottom: 11mm; }
h1 { font-size: 24pt; line-height: 1.1; }
h2 { font-size: 15pt; line-height: 1.2; margin: 0 0 2mm; }
h3 { font-size: 11pt; line-height: 1.25; margin: 3.2mm 0 1mm; color: #0f172a; }
p { margin: 0 0 1.4mm; }
ul, ol { margin: 0 0 1.4mm; padding-left: 4.5mm; }
li { margin: 0.5mm 0; }
.kicker { font-weight: 700; letter-spacing: 0.05em; color: #8a5a00; font-size: 8.5pt; text-transform: uppercase; }
.head { display: flex; align-items: flex-end; justify-content: space-between; border-bottom: 0.5mm solid #d6c7a6;
        padding-bottom: 2mm; margin-bottom: 3mm; }
.head h2 { margin: 0; }
.head .nr { font-size: 30pt; font-weight: 800; color: #e5c46b; line-height: 0.9; }
.box { border: 0.35mm solid #d6c7a6; border-radius: 2.5mm; padding: 2.5mm 3.5mm; margin-bottom: 2.6mm; }
.box h3 { margin-top: 0; }
.tint { background: #f6f1e4; border-color: #f6f1e4; }
.motto { background: #fff7e0; border: 0.4mm solid #e5c46b; border-radius: 3mm; padding: 2.5mm 4mm; margin-bottom: 3mm; }
.motto p { font-size: 11.5pt; font-weight: 700; margin: 0.5mm 0; }
.motto .kicker { margin-bottom: 0.5mm; }
.cols { display: grid; grid-template-columns: 1fr 1fr; gap: 4mm; }
.cols3 { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 4mm; }
table { width: 100%; border-collapse: collapse; font-size: 9pt; }
th, td { text-align: left; vertical-align: top; padding: 1.3mm 1.6mm; border-bottom: 0.3mm solid #e2d8c3; }
th { font-size: 8.5pt; color: #8a5a00; text-transform: uppercase; letter-spacing: 0.03em; }
td.min { white-space: nowrap; font-weight: 700; width: 12mm; }
td.say { font-style: italic; color: #334155; }
.check li { list-style: none; position: relative; padding-left: 1mm; }
.check li::before { content: ""; position: absolute; left: -4.5mm; top: 0.9mm; width: 3mm; height: 3mm;
                    border: 0.35mm solid #0f172a; border-radius: 0.6mm; }
.answer { padding-left: 2.5mm; border-left: 0.6mm solid #e5c46b; }
.small { font-size: 8.5pt; color: #475569; }
.diagram { width: 100%; }
.dia-row { display: flex; gap: 3mm; align-items: flex-start; }
.dia-row figure { margin: 0; flex: 1; }
figure { margin: 0; }
figcaption { font-size: 8.5pt; text-align: center; margin-top: 0.8mm; font-weight: 600; }
.routine { display: flex; height: 13mm; border-radius: 2mm; overflow: hidden; margin: 1mm 0 2mm; }
.routine div { display: flex; flex-direction: column; justify-content: center; padding: 0 2mm; color: #0f172a;
               font-size: 8.5pt; line-height: 1.15; border-right: 0.5mm solid #fff; }
.routine b { font-size: 10pt; }
.routine .r0 { background: #e2e8f0; } .routine .r1 { background: #fde68a; } .routine .r2 { background: #fed7aa; }
.routine .r3 { background: #bbf7d0; } .routine .r4 { background: #e2e8f0; }
.coach { float: right; width: 30mm; margin: 0 0 2mm 4mm; }
"""


def page(inner, footer_label, full=False):
    return (f'<section class="page"><div class="content{" full" if full else ""}">{inner}</div>'
            f'{{FOOTER}}</section>', footer_label, full)


def assemble(title, css, pages, label, qr_url, licence=None):
    """licence: eigener Nutzungssatz in der Fußzeile (eduki-Fassung), sonst der Satz der Website."""
    qr = rg.qr_svg(qr_url)
    total = len(pages)
    out = []
    for i, (body, footer_label, full) in enumerate(pages, start=1):
        foot = "" if full else (
            f'<div class="footer">{qr}<div><div class="site">chessleo.de</div>'
            f'<div class="small">{footer_label or label} von ChessLeo Academy · {licence or rg.LICENCE} · {STAND}</div></div>'
            f'<div class="pageno">Seite {i} von {total}</div></div>')
        out.append(body.replace("{FOOTER}", foot))
    script = ("<script>window.addEventListener('load',function(){document.fonts.ready.then(function(){"
              "document.querySelectorAll('.content').forEach(function(c,i){var d=c.scrollHeight-c.clientHeight;"
              "if(d>1){c.parentNode.setAttribute('data-overflow',(i+1)+':'+d);}});"
              "document.body.setAttribute('data-checked','1');});});</script>")
    return rg.document(title, PRINT_CSS + css, out).replace("</body>", script + "</body>")


def routine_bar():
    widths = {"5": 11, "10": 22, "8": 18, "17": 38}
    cells = "".join(f'<div class="r{i}" style="width:{widths[m]}%"><b>{m} Min</b>{esc(name)}</div>'
                    for i, (m, name, _) in enumerate(C.ROUTINE))
    return f'<div class="routine">{cells}</div>'


# --- Leitfaden ---------------------------------------------------------------------------------------------------

LEITFADEN_CSS = """
.cover { display: grid; grid-template-columns: 1fr 62mm; gap: 6mm; align-items: end; margin-top: 8mm; }
.cover img { width: 62mm; display: block; }
.cover .sub { font-size: 14pt; font-weight: 600; color: #8a5a00; margin-top: 3mm; }
.bubble { background: #fff7e0; border: 0.4mm solid #e5c46b; border-radius: 4mm; padding: 4mm 5mm; margin-top: 8mm;
          font-size: 11.5pt; }
.toc { margin-top: 8mm; columns: 2; column-gap: 8mm; }
.toc li { break-inside: avoid; }
.toc span { color: #475569; }
.meetings td:first-child { font-weight: 800; font-size: 11pt; width: 7mm; }
.task { display: grid; grid-template-columns: 50mm 1fr; gap: 4mm; }
.solution-dia { width: 34mm; float: right; margin: 0 0 1mm 3mm; }
.solution-dia.two { width: 100%; float: none; margin: 0 0 1.5mm 0; }
.solution-dia.two .dia-row figure { flex: 0 0 30mm; max-width: 30mm; }
.rules-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 3mm 5mm; margin-bottom: 2mm; }
.rules-grid figure p { font-size: 8.8pt; margin-top: 1mm; }
.prolog-dia { display: grid; grid-template-columns: 51mm 51mm; justify-content: center; gap: 14mm; margin: 1.5mm 0 1.5mm; }
.prolog-steps td.min { width: 5mm; } .prolog-steps td.say { width: 43%; }
.team { display: grid; grid-template-columns: repeat(6, 1fr); gap: 2.5mm; margin-bottom: 3mm; }
.team div { text-align: center; font-size: 8.8pt; line-height: 1.3; border: 0.35mm solid #d6c7a6; border-radius: 2.5mm;
            padding: 1.5mm; }
.team img { width: 11mm; display: block; margin: 0 auto 0.5mm; }
.team i { display: block; color: #334155; margin-top: 0.5mm; }
.observe td, .observe th { border: 0.3mm solid #cbbf9f; height: 8.6mm; }
.observe th { height: auto; font-size: 7.5pt; text-transform: none; letter-spacing: 0; color: #0f172a; }
.observe td:first-child { width: 48mm; }
.idea { display: grid; grid-template-columns: 31mm 1fr; gap: 4mm; border: 0.35mm solid #d6c7a6;
        border-radius: 2.5mm; padding: 2mm 3mm; margin-bottom: 2mm; break-inside: avoid; }
.idea p { margin-bottom: 0.8mm; }
.idea h3 { margin-top: 0; }
.sol h3 { margin-top: 2.5mm; }
.rrl-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 2.2mm 4mm; }
.rrl { display: grid; grid-template-columns: 35mm 1fr; gap: 2.5mm; border: 0.35mm solid #d6c7a6; border-radius: 2.5mm;
       padding: 2mm 2.5mm; break-inside: avoid; }
.rrl p { margin: 0 0 0.8mm; font-size: 8.6pt; line-height: 1.28; }
.rrl p.q { color: #334155; }
.rrl .t { font-size: 9.5pt; font-weight: 700; display: flex; align-items: center; gap: 1.2mm; margin-bottom: 0.8mm; }
.stars { display: inline-flex; gap: 0.3mm; }
.star { width: 3.2mm; height: 3.2mm; }
.t .stars { vertical-align: -0.4mm; margin-left: 1.2mm; }
.sol p { margin-bottom: 0.6mm; font-size: 9pt; line-height: 1.3; }
"""


def overview_table():
    rows = "".join(
        f"<tr><td>{m['n']}</td><td><b>{esc(m['short'])}</b></td><td>{esc(m['app'])}</td>"
        f"<td>{esc(m['game']['name'])}</td><td>{esc(m['motto'][0])}</td></tr>" for m in C.MEETINGS)
    return (f'<table class="meetings"><tr><th>Nr.</th><th>Thema</th><th>App im Treffen</th><th>Spielen</th>'
            f'<th>Merksatz</th></tr>{rows}</table>')


def prolog_page():
    p = C.PROLOG
    assert sum(count for _, _, count, _ in p["team"]) == 16
    dias = "".join(f"<figure>{diagram(k)}<figcaption>{esc(cap)}</figcaption></figure>" for k, cap in p["boards"])
    steps = "".join(f'<tr><td class="min">{i}</td><td><b>{esc(part)}</b><br>{esc(do)}</td><td class="say">{esc(say)}</td>'
                    f'</tr>' for i, (part, do, say) in enumerate(p["steps"], start=1))
    team = "".join(f'<div><img src="{piece_icon(PIECE_TYPES[k])}" alt=""><b>{count} × {esc(name)}</b><i>„{esc(line)}“</i>'
                   f'</div>' for k, name, count, line in p["team"])
    questions = "".join(f"<li>{esc(q)} <span class='small'>({esc(a)})</span></li>" for q, a in p["questions"])
    asks = "".join(f"<p><b>{esc(q)}</b> {esc(a)}</p>" for q, a in p["asks"])
    return page(
        f'<div class="head"><div><div class="kicker">Zum Start von Treffen 1 · etwa 4 Minuten</div>'
        f'<h2>{esc(p["title"])}</h2></div></div><p>{esc(p["intro"])}</p><div class="prolog-dia">{dias}</div>'
        f'<table class="prolog-steps"><tr><th></th><th>Was Sie tun</th><th>Was Sie sagen können</th></tr>{steps}</table>'
        f'<h3>Das Team: Sätze zum Vorlesen</h3><div class="team">{team}</div>'
        f'<div class="cols"><div class="box"><h3>Drei Fragen zum Schluss</h3><ol>{questions}</ol></div>'
        f'<div class="box"><h3>Wenn ein Kind fragt</h3>{asks}</div></div>'
        f'<p class="small">{esc(p["later"])}</p><p class="small"><b>Mit der App:</b> {esc(p["app"])}</p>', None)


def meeting_pages(m):
    n = m["n"]
    head = (f'<div class="head"><div><div class="kicker">Treffen {n} von 6 · 45 Minuten</div>'
            f'<h2>{esc(m["title"])}</h2></div><div class="nr">{n}</div></div>')
    motto = "".join(f"<p>{esc(t)}</p>" for t in m["motto"])
    steps = "".join(f'<tr><td class="min">{esc(t)}</td><td><b>{esc(phase)}</b><br>{esc(do)}</td>'
                    f'<td class="say">{esc(say)}</td></tr>' for t, phase, do, say in m["steps"])
    quiz = ""
    if m.get("quiz"):
        quiz = ('<div class="box"><h3>Schnell-Quiz</h3><ol>' +
                "".join(f"<li>{esc(q)} <span class='small'>({esc(a)})</span></li>" for q, a in m["quiz"]) +
                "</ol></div>")
    a = (f'{head}<p><b>Ziel:</b> {esc(m["goal"])}</p>'
         f'<div class="motto"><div class="kicker">Merksatz an die Tafel</div>{motto}</div>'
         f'<div class="box tint"><h3>Vorbereitung</h3><ul>'
         f'<li><b>Je Brett:</b> {esc(m["material"])}.</li>'
         f'<li><b>Kopien:</b> {esc(m["copies"])} ({esc(copy_pages(m["n"]))}).</li>'
         f'<li><b>App:</b> Lektion {esc(m["app"])}. {esc(m["app_plan"])}</li></ul></div>'
         f'<h3>Ablauf</h3><table><tr><th>Min</th><th>Was Sie tun</th><th>Was Sie sagen können</th></tr>{steps}</table>'
         f'{quiz}')
    t = m["task"]
    dias = f'<figure>{diagram(t["board"])}</figure>'
    if t.get("board2"):
        dias = (f'<div class="dia-row"><figure>{diagram(t["board"])}<figcaption>A</figcaption></figure>'
                f'<figure>{diagram(t["board2"])}<figcaption>B</figcaption></figure></div>')
    sol_dia = (f'<div class="solution-dia">{diagram(t["solution_board"])}</div>' if t.get("solution_board") else "")
    if t.get("solution_board2"):
        sol_dia = (f'<div class="solution-dia two"><div class="dia-row"><figure>{diagram(t["solution_board"])}'
                   f'<figcaption>A</figcaption></figure><figure>{diagram(t["solution_board2"])}'
                   f'<figcaption>B</figcaption></figure></div></div>')
    g = m["game"]
    rules = "".join(f"<li>{esc(r)}</li>" for r in g["rules"])
    mistakes = "".join(f"<tr><td>{esc(f)}</td><td>{esc(r)}</td></tr>" for f, r in m["mistakes"])
    task_w = "62mm" if t.get("board2") else "44mm"
    b = (f'<div class="kicker">Treffen {n} · {esc(m["short"])} · Rätsel-Runde {n} mit Lösungen: nächste Seite</div>'
         f'<div class="cols" style="grid-template-columns: 1fr 1fr; margin-top: 1.5mm">'
         f'<div class="box"><h3>{esc(t.get("label", "Rätseln: Aufgabe des Tages"))}</h3><div style="width:{task_w}">{dias}</div>'
         f'<p style="margin-top:2mm">{esc(t["question"])}</p>'
         f'<div class="answer">{sol_dia}<p><b>Lösung:</b> {esc(t["solution"])}</p></div></div>'
         f'<div class="box"><h3>Spielen: {esc(g["name"])}</h3><div style="width:44mm">{diagram(g["board"])}</div>'
         f'<p style="margin-top:2mm">{esc(g["setup"])}</p><ul>{rules}</ul><p><b>Gewonnen hat:</b> {esc(g["win"])}</p>'
         f'</div></div>'
         f'<h3>Typische Fehler und was Sie tun</h3><table>{mistakes}</table>'
         f'<div class="cols" style="margin-top:2.5mm"><div class="box"><h3>Für Schnelle</h3><p>{esc(m["fast"])}</p>'
         f'<h3>Wenn es hakt</h3><p>{esc(m["stuck"])}</p></div>'
         f'<div class="box"><h3>Geschafft, wenn …</h3><p>{esc(m["done"])}</p>'
         f'<h3>Zu Hause (etwa 10 Minuten)</h3><p><b>Mit der App:</b> {esc(m["home_app"])}.<br>'
         f'<b>Ohne App:</b> {esc(m["home_paper"])}.</p>'
         f'<h3>Wird es knapp?</h3><p>{esc(m["tight"])} Das Spielen fällt nie weg.</p></div></div>')
    if m.get("timing"):
        a = a.replace("<h3>Ablauf</h3>", "<h3>Ablauf (dieses Treffen hat einen eigenen Ablauf)</h3>", 1)
    return [page(a, None), page(b, None), raetsel_loesungen(n)]


RR_HOW = ("Die Kinder lösen zu zweit, am Brett oder auf dem Blatt, jedes Paar in seinem Tempo. Ein Stern ist leicht, "
          "zwei sind mittel, drei zum Knobeln. Niemand muss alle schaffen, was offen bleibt, geht mit nach Hause. "
          "Zum Schluss ein oder zwei Rätsel gemeinsam besprechen. Kurzschrift: T Turm, D Dame, L Läufer, S Springer, "
          "x schlägt, + Schach, # Matt.")


def raetsel_loesungen(n):
    rr = C.RAETSEL_RUNDEN[n]
    items = "".join(
        f'<div class="rrl"><div>{diagram(key + "-l")}</div><div><div class="t"><span>{i}. {esc(name)}'
        f'{star_icons(stars)}</span></div><p class="q">{esc(text)}</p><p><b>Lösung:</b> {esc(answer)}</p></div></div>'
        for i, (key, stars, name, text, answer) in enumerate(rr["items"], start=1))
    body = (f'<div class="head"><div><div class="kicker">Treffen {n} · Kopiervorlage „Rätsel-Runde {n}“</div>'
            f'<h2>Rätsel-Runde {n}: {esc(rr["title"])}</h2></div><div class="nr">{n}</div></div>'
            f'<p class="small">{RR_HOW}</p><div class="rrl-grid">{items}</div>')
    return page(body, None)


NOTATION = ("Kurzschrift in Klammern: T = Turm, D = Dame, L = Läufer, S = Springer, x = schlägt, "
            "+ = Schach, # = Matt. Tb8# heißt: Der Turm zieht nach b8 und setzt matt.")


def leitfaden():
    pages = []
    coach = image_uri(ROOT / "assets" / "coach-vogel-freigestellt-preview.webp")
    toc_items = [("Der Kurs auf einer Seite", 2), ("Vorbereitung", 3), ("Schnellstart: alle Regeln", 4),
                 ("Die App im Treffen", 5), (C.PROLOG["title"], 6)] + [(f"Treffen {m['n']}: {m['short']}", 7 + 3 * i)
                                               for i, m in enumerate(C.MEETINGS)] + \
                [("Häufige Situationen", 25), ("Beobachtungsbogen", 26), ("Lösungen der Rätselblätter", 27),
                 ("Wer Lust hat, macht weiter", 28), ("Gut zu wissen für Schulen", 29)]
    toc = "".join(f"<li>{esc(t)} <span>· Seite {p}</span></li>" for t, p in toc_items)
    pages.append(page(
        f'<div class="kicker">ChessLeo Academy · Leitfaden für die Lehrkraft</div>'
        f'<div class="cover"><div><h1>Schach-AG in der Grundschule</h1>'
        f'<div class="sub">Grundkurs in 6 Treffen zu je 45 Minuten</div>'
        f'<div class="bubble"><b>Ein Vorschlag, kein Pflichtprogramm.</b> Passen Sie den Kurs an Ihre Gruppe an. '
        f'Sie brauchen keine Schachkenntnisse: Alle Regeln stehen auf Seite 4, alle Lösungen sind ausgeschrieben. '
        f'Wer nach sechs Treffen Lust hat, macht weiter.</div></div>'
        f'<img src="{coach}" alt="Coach Vogel"></div>'
        f'<h3 style="margin-top:10mm">Inhalt</h3><ol class="toc">{toc}</ol>'
        f'<div class="box tint" style="margin-top:6mm"><h3>Dazu gehören</h3><ul>'
        f'<li><b>Kopiervorlagen:</b> Schach-Pass, sechs Rätsel-Runden mit je acht Rätseln, sechs Rätselblätter, '
        f'fünf Spielkarten, Regelkarte, Urkunde.</li>'
        f'<li><b>Elternbrief</b> zum Ausfüllen: Seite 1 vor dem ersten Treffen, Seite 2 nach dem letzten.</li>'
        f'<li><b>Wer möchte:</b> die App ChessLeo Academy auf einem iPad oder Mac am Beamer. Der Kurs funktioniert '
        f'auch ohne App.</li></ul><p class="small">Alles kostenlos auf chessleo.de/schach-ag-grundschule.html</p></div>',
        None))

    goals = "".join(f"<li>{esc(g)}</li>" for g in C.GOALS)
    pages.append(page(
        f'<div class="head"><h2>Der Kurs auf einer Seite</h2></div>'
        f'<p><b>Nach sechs Treffen kann jedes Kind</b></p><ul>{goals}</ul>'
        f'<h3>Jedes Treffen läuft gleich ab (45 Minuten)</h3>{routine_bar()}'
        f'<ul>' + "".join(f"<li><b>{esc(name)} ({m} Min):</b> {esc(text)}</li>" for m, name, text in C.ROUTINE) +
        f'</ul><p>Die <b>Rätsel-Runde</b> hat acht Rätsel von leicht bis knifflig. Niemand muss alle schaffen, aber '
        f'kein Paar wartet auf die nächste Aufgabe. Das <b>Spielen fällt nie weg</b>. Wird es knapp, geht die '
        f'Rätsel-Runde mit nach Hause. Bei einer Doppelstunde: zwei Treffen hintereinander, dazwischen 5 Minuten '
        f'Pause. Treffen 1 beginnt mit dem Prolog „Was ist Schach?“, Treffen 6 hat einen eigenen Ablauf.</p>'
        f'<h3>Die sechs Treffen</h3>{overview_table()}'
        f'<h3>Warum diese Reihenfolge?</h3><p>Erst die Figuren, die gerade und schräg fahren (Turm, Läufer, Dame). Dann '
        f'der König mit Schach, Matt und Patt. Springer und Bauer kommen zum Schluss, weil sie besondere Regeln haben. '
        f'Die ganze Partie kommt am Ende, wenn alle Regeln bekannt sind. So ist auch die 1. Klasse in ChessLeo '
        f'Academy aufgebaut.</p>', None))

    mat_rows = "".join(f"<tr><td><b>{m['n']}</b></td><td>{esc(m['material'])}</td><td>{esc(m['copies'])}</td></tr>"
                       for m in C.MEETINGS)
    rules = "".join(f"<li>{esc(r)}</li>" for r in C.AG_RULES)
    pages.append(page(
        f'<div class="head"><h2>Vorbereitung</h2></div>'
        f'<div class="cols"><div><h3>Vor dem ersten Treffen</h3><ul class="check">'
        f'<li>Raum: Tische zu zweit, ein Tisch vorn für das Vorführbrett.</li>'
        f'<li>Ein Schachspiel für je zwei Kinder, dazu ein Vorführbrett oder ein großes Brett.</li>'
        f'<li>Zehn Spielsteine je Brett (Knöpfe, Münzen oder Muggelsteine).</li>'
        f'<li>Kopien: Schach-Pass, Rätsel-Runde 1 und Rätselblatt 1 für jedes Kind, Spielkarten für jedes '
        f'Brett.</li>'
        f'<li>Ein Stempel oder Sticker für den Schach-Pass (abhaken geht auch).</li>'
        f'<li>Elternbrief ausgefüllt und verteilt.</li>'
        f'<li>Kinderliste in den Beobachtungsbogen eingetragen.</li>'
        f'<li>Wer mit der App arbeitet: Gerät, Beamer mit Ton, passender Adapter. Die acht Lektionen der 1. Klasse '
        f'einmal selbst durchspielen (zusammen etwa eine Stunde). Das ist zugleich Ihr Schachkurs.</li></ul></div>'
        f'<div><h3>Vor jedem Treffen (10 Minuten)</h3><ul class="check">'
        f'<li>Die drei Seiten des Treffens lesen.</li>'
        f'<li>Merksatz an die Tafel schreiben.</li>'
        f'<li>Je Brett die Figuren und die Spielkarte bereitlegen.</li>'
        f'<li>Die Lektion des Tages in der App öffnen, Ton prüfen.</li>'
        f'<li>Rätsel-Runde und Rätselblatt kopieren.</li></ul>'
        f'<h3>AG-Regeln (für das erste Treffen)</h3><ul>{rules}</ul>'
        f'<h3>Tipp</h3><p>Legen Sie auf jedes Brett die Spielkarte des Tages. Dann bauen die Kinder selbst auf, und '
        f'Sie müssen keine Stellung auswendig wissen.</p></div></div>'
        f'<h3>Material je Treffen</h3><table><tr><th>Nr.</th><th>Je Brett</th><th>Kopien</th></tr>{mat_rows}</table>',
        None))

    rule_boards()
    piece_rules = [
        ("regel-turm", "Turm (5 Punkte)", "fährt gerade, so weit er will."),
        ("regel-laeufer", "Läufer (3 Punkte)", "fährt schräg und bleibt immer auf seiner Feldfarbe."),
        ("regel-dame", "Dame (9 Punkte)", "fährt gerade und schräg, wie Turm und Läufer zusammen."),
        ("regel-koenig", "König", "geht ein Feld in jede Richtung, nie auf ein angegriffenes Feld."),
        ("regel-springer", "Springer (3 Punkte)", "springt im L (zwei gerade, eins zur Seite), auch über Figuren."),
        ("regel-bauer", "Bauer (1 Punkt)", "zieht ein Feld geradeaus, beim ersten Zug auch zwei. Er schlägt schräg "
                                           "nach vorn."),
    ]
    grid = "".join(f'<figure>{diagram(k)}<p><b>{esc(t)}</b> {esc(d)}</p></figure>' for k, t, d in piece_rules)
    pages.append(page(
        f'<div class="head"><h2>Schnellstart: alle Regeln auf einer Seite</h2></div>'
        f'<p><b>Ziel:</b> Zwei spielen, Weiß gegen Schwarz, immer abwechselnd. Gewonnen hat, wer den König des '
        f'anderen matt setzt.</p>'
        f'<p class="small">Grüne Punkte: Felder, auf die die Figur ziehen kann. Rote Kreise: was sie schlagen kann.</p>'
        f'<div class="rules-grid">{grid}</div>'
        f'<div class="cols"><div>'
        f'<p><b>Schlagen:</b> Eine Figur zieht auf das Feld einer gegnerischen Figur und nimmt sie vom Brett. Nur der '
        f'Springer springt über Figuren, alle anderen werden aufgehalten. Eigene Figuren schlägt man nie.</p>'
        f'<p><b>Brett und Aufbau:</b> Rechts unten liegt ein helles Feld. Türme in die Ecken, daneben die Springer, '
        f'dann die Läufer. Die Dame steht auf ihrer Farbe, der König daneben. Davor die Bauern. Weiß beginnt.</p>'
        f'<p><b>Schach:</b> Der König wird angegriffen. Drei Auswege: weglaufen, blockieren (eine Figur dazwischen), '
        f'den Angreifer schlagen. Der König darf nie im Schach stehen bleiben.</p></div><div>'
        f'<p><b>Matt:</b> Schach, und es gibt keinen Ausweg. Das Spiel ist aus. Den König schlägt man nie.</p>'
        f'<p><b>Patt:</b> Kein Schach, aber der Spieler am Zug kann nicht ziehen. Unentschieden.</p>'
        f'<p><b>Rochade:</b> Der König zieht zwei Felder zu einem Turm, der Turm springt über ihn auf das Feld daneben. '
        f'Nur wenn beide noch nicht gezogen haben, nichts dazwischen steht und der König weder im Schach steht noch '
        f'über ein angegriffenes Feld zieht oder darauf landet.</p>'
        f'<p><b>Umwandlung:</b> Ein Bauer auf der letzten Reihe wird zu Dame, Turm, Läufer oder Springer, meistens zur '
        f'Dame.</p>'
        f'<p class="small"><b>Wenn ein Kind fragt:</b> Zieht ein Bauer zwei Felder und landet neben einem gegnerischen '
        f'Bauern, darf dieser ihn im nächsten Zug schräg schlagen, als wäre er nur ein Feld gezogen (Schlagen im '
        f'Vorbeigehen). Im Grundkurs muss das niemand können, im Bauern-Krieg lassen wir es weg.</p></div></div>', None))

    app_rows = "".join(f"<tr><td><b>{m['n']}</b></td><td>{esc(m['app'])}</td><td>{esc(m['app_plan'])}</td></tr>"
                       for m in C.MEETINGS)
    pages.append(page(
        f'<div class="head"><h2>Die App im Treffen</h2></div>'
        f'<p>ChessLeo Academy ist eine Hilfe, kein Muss. Coach Vogel erklärt die Figur, die Kinder schauen gemeinsam '
        f'zu und antworten. Alles, was die App zeigt, steht auch in diesem Leitfaden.</p>'
        f'<div class="cols"><div><h3>So geht es</h3><ul>'
        f'<li>Ein iPad oder Mac für die ganze Gruppe, am Beamer oder großen Bildschirm, mit Ton.</li>'
        f'<li>Die Lektionen stehen in der <b>Schach-Grundschule</b>, 1. Klasse. Alle acht sind von Anfang an offen, '
        f'in beliebiger Reihenfolge.</li>'
        f'<li><b>„Weiter“</b> beendet den Satz von Coach Vogel und geht zum nächsten Schritt. Bei Minispielen geht '
        f'„Weiter“ erst, wenn die Aufgabe gelöst ist.</li>'
        f'<li>Auf einem neuen Gerät startet beim Öffnen der Schach-Grundschule zuerst der <b>Prolog „Was ist '
        f'Schach?“</b> (knapp 3 Minuten). In Treffen 1 kann er den Einstieg am Brett ersetzen (Seite 6). Sonst tippen '
        f'Sie auf „Überspringen“.</li>'
        f'<li>Erscheint vor einer Lektion ein <b>Aufwärm-Quiz</b>, lösen Sie es gemeinsam oder tippen auf '
        f'„Überspringen“.</li>'
        f'<li>Halten Sie an, wann Sie wollen. Fragen Sie: „Was hat Coach Vogel gerade gesagt?“</li>'
        f'<li>Bei Aufgaben kommt ein Kind nach vorn und macht den Zug.</li></ul></div>'
        f'<div><h3>Zu Hause üben</h3><ul>'
        f'<li>Nach jedem Treffen etwa 10 Minuten: dieselbe Lektion noch einmal, dazu das passende Spiel aus der '
        f'<b>Mini-Games Arena</b>. Die Arena ist immer offen.</li>'
        f'<li>Familien ohne App nehmen das Rätselblatt. Im Schach-Pass zählen beide Wege gleich.</li>'
        f'<li>Wer alle acht Lektionen geschafft hat, hat die 2. Klasse offen. Genau richtig für „Wer Lust hat, macht '
        f'weiter“.</li></ul>'
        f'<h3>Gut zu wissen</h3><ul><li>Der Spielstand liegt nur auf dem Gerät. Sie sehen den Fortschritt der Kinder '
        f'nicht, der Schach-Pass ersetzt das.</li><li>„Geteiltes iPad“ mit wechselnder Anmeldung ist nicht geeignet.'
        f'</li><li>Die App gibt es nur für Apple-Geräte (iPhone, iPad, Mac), nicht für Android. Darum geht alles '
        f'auch auf Papier.</li></ul></div></div>'
        f'<h3>Was Sie in welchem Treffen zeigen</h3><table><tr><th>Nr.</th><th>Lektion</th><th>Im Treffen</th></tr>'
        f'{app_rows}</table><p class="small">Die Zeiten gelten für den Klassenraum: Die App wurde einmal ganz durchgespielt und gemessen, dazu kommen ein bis zwei Minuten für Erklären, Ruhe und den Weg der Kinder nach vorn. Je nach Stimme auf dem Gerät kann es etwas mehr oder weniger sein. Spielen Sie die Lektion einmal vorher durch.</p>',
        None))

    pages.append(prolog_page())
    for m in C.MEETINGS:
        pages.extend(meeting_pages(m))

    sit = "".join(f'<div class="box"><h3>{esc(s)}</h3><p>{esc(a)}</p></div>' for s, a in C.SITUATIONS)
    pages.append(page(f'<div class="head"><h2>Häufige Situationen</h2></div><div class="cols">{sit}</div>', None))

    heads = "".join(f"<th>{m['n']}. {esc(m['short'])}</th>" for m in C.MEETINGS)
    rows = "".join("<tr><td></td>" + "<td></td>" * 6 + "</tr>" for _ in range(20))
    done = "".join(f"<li><b>{m['n']}:</b> {esc(m['done'])}</li>" for m in C.MEETINGS)
    pages.append(page(
        f'<div class="head"><h2>Beobachtungsbogen</h2></div>'
        f'<p class="small">Ein Haken, wenn „Geschafft, wenn …“ erfüllt ist. Kein Kind muss alles schaffen.</p>'
        f'<table class="observe"><tr><th>Name</th>{heads}</tr>{rows}</table>'
        f'<ol class="small" style="margin-top:2mm; list-style:none; padding-left:0">{done}</ol>', None))

    sols = []
    for n, ws in C.WORKSHEETS.items():
        items = "".join(f"<p><b>{i}:</b> {esc(t['answer'])}</p>" for i, t in enumerate(ws["tasks"], start=1))
        sols.append(f'<div class="sol"><h3>Rätselblatt {n}: {esc(ws["title"])}</h3>{items}</div>')
    fast3 = ('<div class="sol"><h3>Treffen 3, Für Schnelle (Weißer König f7, Dame g5, schwarzer König h8)</h3>'
             '<p>Matt setzen Dg8, Dg7, Dh6, Dh5 und Dh4. Patt machen Dg6 und Df5: Dann hat der schwarze König kein '
             'Feld mehr, steht aber nicht im Schach.</p></div>')
    pages.append(page(f'<div class="head"><h2>Lösungen der Rätselblätter</h2></div>'
                      f'<p class="small">Die Zahlen sind die Aufgaben auf dem Blatt, die Buchstaben A, B, C … die Bilder. '
                      f'Feldnamen wie a2 helfen beim Besprechen: erst die Linie (Buchstabe), dann die Reihe (Zahl). {NOTATION}</p>'
                      f'<div class="cols">{"".join(sols[:3])}</div><div class="cols">{"".join(sols[3:])}</div>{fast3}',
                      None))

    ideas = []
    for idea in C.IDEAS:
        dia = diagram(idea["board"]) if idea["board"] else ""
        ans = f'<p class="answer"><b>Lösung:</b> {esc(idea["answer"])}</p>' if idea["answer"] else ""
        ideas.append(f'<div class="idea"><div>{dia}</div><div><h3>{esc(idea["title"])}</h3><p>{esc(idea["text"])}</p>'
                     f'{ans}<p class="small"><b>In der App:</b> {esc(idea["app"])}</p></div></div>')
    pages.append(page(
        f'<div class="head"><h2>Wer Lust hat, macht weiter</h2></div>'
        f'<p>Sechs Ideen für weitere Treffen, im gleichen Ablauf. Jede passt in ein Treffen.</p>'
        f'<p class="small">{NOTATION}</p>'
        f'{"".join(ideas)}', None))

    facts = "".join(f"<li><b>{esc(k)}:</b> {esc(v)}</li>" for k, v in C.SCHOOL_FACTS)
    pages.append(page(
        f'<div class="head"><h2>Gut zu wissen für Schulen</h2></div><ul>{facts}</ul>'
        f'<h3>Weitere kostenlose Downloads</h3><ul>'
        f'<li><b>Poster „So ziehen die Schachfiguren“</b> (A4 und A3) für das Klassenzimmer.</li>'
        f'<li><b>Rätselheft „Matt in 1“</b> mit 24 Rätseln und Lösungen, für schnelle Kinder.</li></ul>'
        f'<h3>Fragen, Erfahrungen, Ideen?</h3><p>Lehrkräfte, AG-Leitungen und Vereine dürfen gern schreiben: '
        f'<b>chessleoacademy@gmail.com</b>. Bitte keine Namen oder Daten von Kindern mitschicken.</p>'
        f'<h3>Nutzung</h3><p>Kostenlos für Familie, Schule und Verein. Sie dürfen alles kopieren, weitergeben und für '
        f'Ihre Gruppe anpassen, auch wenn Sie für die AG oder den Kurs bezahlt werden. Nicht erlaubt ist, das Material '
        f'oder eine geänderte Fassung zu verkaufen oder als eigenes Produkt anzubieten. Alle Texte, Spiele, Rätsel und '
        f'Brettbilder sind von ChessLeo Academy. Die '
        f'Schachfiguren sind der eigene Satz „Klassisch“.</p>'
        f'<h3>Transparenz</h3><p>{esc(C.TRANSPARENZ)}</p>', None))
    return pages


# --- Kopiervorlagen ----------------------------------------------------------------------------------------------

KOPIEN_CSS = """
.sheet-head { display: grid; grid-template-columns: 1fr 26mm; gap: 4mm; align-items: center;
              border-bottom: 0.5mm solid #d6c7a6; padding-bottom: 2mm; margin-bottom: 3mm; }
.sheet-head img { width: 26mm; display: block; }
.sheet-head h2 { font-size: 17pt; margin: 0.5mm 0 1mm; }
.name { display: flex; gap: 2mm; align-items: flex-end; font-size: 10pt; }
.name span { flex: 1; border-bottom: 0.3mm solid #94a3b8; height: 5mm; }
.coachline { font-size: 10.5pt; font-weight: 600; color: #8a5a00; margin-top: 1.5mm; }
.tasks { display: grid; grid-template-columns: 1fr 1fr; gap: 3mm 5mm; grid-auto-flow: row dense; }
.task-k { border: 0.35mm solid #d6c7a6; border-radius: 2.5mm; padding: 2.5mm 3mm; break-inside: avoid; }
.task-k.wide { grid-column: span 2; }
.task-k p.q { font-size: 10.5pt; font-weight: 600; margin-bottom: 2mm; }
.where { display: inline-block; font-size: 7.5pt; font-weight: 700; text-transform: uppercase; letter-spacing: 0.05em;
         border-radius: 1mm; padding: 0.3mm 1.5mm; margin-bottom: 1mm; }
.where.treffen { background: #fde68a; } .where.zuhause { background: #bbf7d0; }
.task-k .dia-row figure { max-width: 50mm; }
.task-k.half .dia-row figure { max-width: 40mm; }
.line { border-bottom: 0.3mm solid #94a3b8; height: 7mm; }
.verse { font-size: 11pt; font-style: italic; }
.pass { display: grid; grid-template-columns: 1fr 1fr; grid-auto-rows: 68mm; gap: 5mm; margin-top: 4mm; }
.station { border: 0.45mm solid #d6c7a6; border-radius: 3mm; padding: 4mm; display: grid;
           grid-template-columns: 24mm 1fr; gap: 3.5mm; }
.station img { width: 24mm; }
.station h3 { margin: 0 0 1.5mm; font-size: 14pt; }
.station ul { padding-left: 6mm; }
.station li { list-style: none; position: relative; margin: 2.2mm 0; font-size: 11.5pt; line-height: 1.3; }
.station .home { font-size: 9.5pt !important; }
.station li::before { content: ""; position: absolute; left: -5mm; top: 0.4mm; width: 3.6mm; height: 3.6mm;
                      border-radius: 50%; border: 0.4mm solid #0f172a; }
.station .home { font-size: 8.5pt; color: #334155; margin-top: 1.5mm; }
.station .home i { display: inline-block; width: 3mm; height: 3mm; border: 0.35mm solid #0f172a; border-radius: 0.5mm;
                   vertical-align: -0.4mm; margin: 0 0.8mm 0 2mm; }
.stamp { width: 22mm; height: 22mm; border: 0.4mm dashed #94a3b8; border-radius: 50%; margin-top: 2mm;
         font-size: 6.5pt; color: #94a3b8; display: flex; align-items: center; justify-content: center; }
.card { height: 129mm; position: relative; border: 0.5mm solid #d6c7a6; border-radius: 4mm; padding: 4mm 5mm; display: grid;
        grid-template-columns: 80mm 1fr; gap: 5mm; }
.card h2 { font-size: 18pt; margin: 0.5mm 0 2mm; }
.card p, .card li { font-size: 10.5pt; }
.card .win { background: #fff7e0; border-radius: 2mm; padding: 2mm 3mm; margin-top: 2mm; font-weight: 600; }
.cut { border-top: 0.4mm dashed #94a3b8; margin: 4.5mm -13mm; position: relative; }
.card .src { position: absolute; left: 5mm; bottom: 3mm; font-size: 7pt; color: #64748b; }
.cut span { position: absolute; left: 50%; top: -2.3mm; background: #fff; padding: 0 2mm; font-size: 7pt; color: #94a3b8;
            transform: translateX(-50%); }
.values { font-size: 9pt; color: #334155; margin-top: 2mm; }
.certificate { border: 2.5mm double #b98f2d; height: 100%; border-radius: 3mm; text-align: center; padding: 14mm 14mm 0;
               position: relative; }
.certificate .site { position: absolute; left: 0; right: 0; bottom: 5mm; font-size: 8pt; color: #7a5a10; }
.certificate img { width: 52mm; }
.certificate h1 { font-size: 46pt; color: #7a5a10; margin: 3mm 0 2mm; }
.certificate .course { font-size: 15pt; font-weight: 700; }
.certificate p { font-size: 13pt; }
.sig { margin: 22mm auto 2mm; max-width: 120mm; border-top: 0.35mm solid #222; font-size: 9pt; padding-top: 1mm; }
.sigs { display: grid; grid-template-columns: 1fr 1fr; gap: 10mm; }
.sigs .sig { margin-top: 26mm; width: 100%; }
.rr-intro { font-size: 9.5pt; margin: 0 0 2.5mm; display: flex; align-items: center; gap: 1.5mm; flex-wrap: wrap; }
.rr-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 2.6mm 4mm; }
.rr { display: grid; grid-template-columns: 44mm 1fr; gap: 2.5mm; border: 0.35mm solid #d6c7a6; border-radius: 2.5mm;
      padding: 2mm 2.5mm; break-inside: avoid; }
.rr p { font-size: 10pt; line-height: 1.3; margin: 0; }
.rr .t { font-size: 10.5pt; font-weight: 700; display: flex; align-items: flex-start; gap: 1.5mm; line-height: 1.25;
         margin-bottom: 1mm; }
.rr .t .tick { margin-top: 0.2mm; }
.t .stars { vertical-align: -0.4mm; margin-left: 1.4mm; }
.tick { display: inline-block; flex: none; width: 3.8mm; height: 3.8mm; border: 0.4mm solid #0f172a;
        border-radius: 0.7mm; }
.stars { display: inline-flex; gap: 0.3mm; }
.star { width: 3.4mm; height: 3.4mm; }
"""


def worksheet(n):
    """One or two pages (a task with newpage=True starts the back page)."""
    ws = C.WORKSHEETS[n]
    coach = image_uri(ROOT / "assets" / "coach-vogel-freigestellt-preview.webp", 240)
    sheets = [[]]
    for i, t in enumerate(ws["tasks"], start=1):
        if t.get("newpage"):
            sheets.append([])
        boards_ = t.get("boards", [])
        labels = t.get("labels", [""] * len(boards_))
        half = t.get("half", False)
        wide = len(boards_) >= 2 and not half
        multi = len(boards_) >= 2
        dias = "".join(f'<figure>{diagram(k, "sheet")}<figcaption>{esc(lb)}</figcaption>'
                       f'{"<div class=line></div>" if t.get("line") and wide else ""}</figure>'
                       for k, lb in zip(boards_, labels))
        text = t["text"]
        verse = ""
        if text.startswith("Wer bin ich?"):
            q, v = text.split("\n", 1)
            text, verse = q, f'<p class="verse">{esc(v)}</p>'
        line = '<div class="line"></div>' if t.get("line") and not wide else ""
        where = "Aus dem Treffen" if t["where"] == "treffen" else "Zu Hause"
        dia_html = ""
        if multi:
            dia_html = f'<div class="dia-row">{dias}</div>'
        elif boards_:
            dia_html = f'<div style="width:56mm; margin: 0 auto">{dias}</div>'
        cls = " wide" if wide else (" half" if half else "")
        sheets[-1].append(f'<div class="task-k{cls}"><span class="where {t["where"]}">{where}</span>'
                          f'<p class="q">{i}. {esc(text)}</p>{verse}{dia_html}{line}</div>')
    pages = []
    for k, tasks in enumerate(sheets):
        side = "" if len(sheets) == 1 else (" · Vorderseite" if k == 0 else " · Rückseite")
        body = (f'<div class="sheet-head"><div><div class="kicker">Schach-AG · Rätselblatt {n}{side}</div>'
                f'<h2>{esc(ws["title"])}</h2><div class="name">Name:<span></span></div>'
                f'<div class="coachline">{esc(ws["coach"])}</div></div><img src="{coach}" alt="Coach Vogel"></div>'
                f'<div class="tasks">{"".join(tasks)}</div>')
        pages.append(page(body, "Schach-AG, Rätselblatt"))
    return pages


def raetsel_runde(n):
    rr = C.RAETSEL_RUNDEN[n]
    coach = image_uri(ROOT / "assets" / "coach-vogel-freigestellt-preview.webp", 240)
    items = "".join(
        f'<div class="rr"><div>{diagram(key, "sheet")}</div><div><div class="t"><span class="tick"></span>'
        f'<span>{i}. {esc(name)}{star_icons(stars)}</span></div><p>{esc(text)}</p></div></div>'
        for i, (key, stars, name, text, _) in enumerate(rr["items"], start=1))
    body = (f'<div class="sheet-head"><div><div class="kicker">Schach-AG · Rätsel-Runde {n}</div>'
            f'<h2>{esc(rr["title"])}</h2><div class="name">Name:<span></span></div>'
            f'<div class="coachline">{esc(rr["coach"])}</div></div><img src="{coach}" alt="Coach Vogel"></div>'
            f'<p class="rr-intro">Löst zu zweit, am Brett oder auf dem Blatt. Hakt ab, was ihr geschafft habt. '
            f'{star_icons(1)} leicht {star_icons(2)} mittel {star_icons(3)} zum Knobeln</p>'
            f'<div class="rr-grid">{items}</div>')
    return [page(body, "Schach-AG, Rätsel-Runde")]


def game_card(m):
    g = m["game"]
    rules = "".join(f"<li>{esc(r)}</li>" for r in g["rules"])
    values = ('<p class="values"><b>Werte:</b> Bauer 1 · Springer 3 · Läufer 3 · Turm 5 · Dame 9</p>'
              if m["n"] in (2, 6) else "")
    kind = "Regelkarte" if "Regelkarte" in m["copies"] else "Spielkarte"
    return (f'<div class="card"><div>{diagram(g["board"])}</div><div><div class="kicker">{kind} · Treffen '
            f'{m["n"]}</div><h2>{esc(g["name"])}</h2><p>{esc(g["setup"])}</p><ol>{rules}</ol>'
            f'<div class="win">Gewonnen hat: {esc(g["win"])}</div>{values}</div>'
            f'<div class="src">chessleo.de · Schach-AG von ChessLeo Academy · {rg.LICENCE}</div></div>')


_COPY_PAGES = {}


def copy_pages(n):
    """„Kopiervorlagen S. 2–3 und 15“: welche Seiten für Treffen n kopiert werden."""
    if not _COPY_PAGES:
        kopiervorlagen()
    nums = sorted(set(_COPY_PAGES[n]))
    groups = []
    for x in nums:
        if groups and x == groups[-1][-1] + 1:
            groups[-1].append(x)
        else:
            groups.append([x])
    parts = [f"{g[0]}–{g[-1]}" if len(g) > 1 else str(g[0]) for g in groups]
    text = parts[0] if len(parts) == 1 else ", ".join(parts[:-1]) + " und " + parts[-1]
    return f"Kopiervorlagen S.\u00a0{text}"


def kopiervorlagen():
    _COPY_PAGES.clear()
    pages = []
    stations = []
    for n, piece, title, items in C.PASS_STATIONS:
        icon = piece_icon(PIECE_TYPES[piece])
        lis = "".join(f"<li>{esc(t)}</li>" for t in items)
        stations.append(f'<div class="station"><div><img src="{icon}" alt=""><div class="stamp">Stempel</div></div>'
                        f'<div><div class="kicker">Station {n}</div><h3>{esc(title)}</h3><ul>{lis}</ul>'
                        f'<div class="home">Zu Hause geübt:<br><i></i>App<i></i>Rätselblatt</div></div></div>')
    coach = image_uri(ROOT / "assets" / "coach-vogel-freigestellt-preview.webp", 240)
    pages.append(page(
        f'<div class="sheet-head"><div><div class="kicker">Schach-AG</div><h2>Mein Schach-Pass</h2>'
        f'<div class="name">Name:<span></span></div><div class="coachline">Coach Vogel sagt: Male einen Kreis an, '
        f'wenn du es kannst!</div></div><img src="{coach}" alt="Coach Vogel"></div>'
        f'<div class="pass">{"".join(stations)}</div>', "Schach-AG, Schach-Pass"))
    _COPY_PAGES.setdefault(1, []).append(len(pages))
    for n in C.WORKSHEETS:
        first = len(pages) + 1
        pages.extend(raetsel_runde(n))
        pages.extend(worksheet(n))
        _COPY_PAGES.setdefault(n, []).extend(range(first, len(pages) + 1))
    cards = [m for m in C.MEETINGS]
    for i in range(0, len(cards), 2):
        pair = cards[i:i + 2]
        for m in pair:
            _COPY_PAGES.setdefault(m["n"], []).append(len(pages) + 1)
        body = game_card(pair[0])
        if len(pair) > 1:
            body += f'<div class="cut"><span>✂ hier schneiden</span></div>' + game_card(pair[1])
        pages.append(page(body, None, full=True))
    coach_big = image_uri(ROOT / "assets" / "coach-vogel-freigestellt-preview.webp", 500)
    pages.append(page(
        f'<div class="certificate"><img src="{coach_big}" alt="Coach Vogel"><h1>Urkunde</h1>'
        f'<p class="course">Schach-AG · Grundkurs</p><p class="sig" style="margin-top:16mm">Name</p>'
        f'<p>hat beim Grundkurs der Schach-AG mitgemacht und dabei gelernt, wie alle Figuren ziehen, was Schach, '
        f'Matt und Patt bedeuten und wie eine ganze Partie gespielt wird.</p>'
        f'<div class="sigs"><p class="sig">Ort und Datum</p><p class="sig">Leitung der Schach-AG</p></div>'
        f'<div class="site">chessleo.de · Schach-AG von ChessLeo Academy</div></div>',
        None, full=True))
    _COPY_PAGES.setdefault(C.MEETINGS[-1]["n"], []).append(len(pages))
    return pages


# --- Elternbrief -------------------------------------------------------------------------------------------------

ELTERN_CSS = """
.letter p { font-size: 10.5pt; line-height: 1.45; margin-bottom: 2.5mm; }
.letter h3 { font-size: 11.5pt; margin-top: 4mm; }
.fill { display: inline-block; min-width: 60mm; border-bottom: 0.3mm solid #94a3b8; height: 5mm; vertical-align: bottom; }
.dates { display: grid; grid-template-columns: repeat(3, 1fr); gap: 2mm 6mm; margin: 2mm 0 3mm; }
.dates div { border-bottom: 0.3mm solid #94a3b8; height: 7mm; font-size: 8.5pt; color: #475569; }
.letter ul li { font-size: 10.5pt; }
.box-tick { display: inline-block; width: 3.6mm; height: 3.6mm; border: 0.35mm solid #0f172a; border-radius: 0.6mm;
            vertical-align: -0.5mm; margin-right: 1.5mm; }
"""


def elternbrief():
    dates = "".join(f"<div>Treffen {m['n']}: {esc(m['short'])}</div>" for m in C.MEETINGS)
    body = (f'<div class="letter"><div class="kicker">Schach-AG · Elternbrief</div>'
            f'<h2 style="margin-top:2mm">Ihr Kind lernt Schach</h2>'
            f'<p>Liebe Eltern,</p>'
            f'<p>Ihr Kind macht bei unserer Schach-AG mit. In sechs Treffen zu je 45 Minuten lernen die Kinder alle '
            f'Figuren und Regeln kennen. Zum Schluss spielen sie eine ganze Partie. Vorkenntnisse braucht niemand.</p>'
            f'<h3>Die Termine</h3><div class="dates">{dates}</div>'
            f'<p>Ort: <span class="fill"></span> &nbsp; Uhrzeit: <span class="fill" style="min-width:35mm"></span></p>'
            f'<h3>So läuft ein Treffen</h3>'
            f'<p>Erst lernen die Kinder etwas Neues, oft mit einer kurzen Lektion am großen Bildschirm. Dann lösen sie '
            f'zu zweit Rätsel und spielen am Brett, meist kleine Spiele, in denen nur die neuen Figuren mitmachen.</p>'
            f'<h3>Üben zu Hause (etwa 10 Minuten in der Woche)</h3><ul>'
            f'<li><b>Rätselblatt:</b> Nach jedem Treffen bringt Ihr Kind ein Blatt mit, oft auch offene Rätsel aus '
            f'dem Treffen. Es freut sich, wenn Sie mitraten.</li>'
            f'<li><b>Mitspielen:</b> Haben Sie ein Schachbrett? Lassen Sie sich das Spiel der Woche erklären und spielen '
            f'Sie eine Runde mit. Sie müssen dafür kein Schach können.</li>'
            f'<li><b>Wer möchte, mit einer App:</b> In der AG nutzen wir ChessLeo Academy (nur für iPhone, iPad und Mac). Coach '
            f'Vogel erklärt dort unter anderem die Figuren, und es gibt passende Spiele. Die App ist ein Einmalkauf, ohne Abo, '
            f'ohne Werbung und ohne Konto für das Kind.</li></ul>'
            f'<p><b>Die App ist kein Muss.</b> Das Rätselblatt zählt genauso. Im Schach-Pass Ihres Kindes wird beides '
            f'abgehakt.</p>'
            f'<h3>Und danach?</h3><p>Wer Lust hat, macht weiter: in der AG, zu Hause oder in einem Schachverein in Ihrer '
            f'Nähe. Nach dem letzten Treffen bekommen Sie hierzu einen Informationsbrief.</p>'
            f'<p style="margin-top:5mm">Viele Grüße</p>'
            f'<p>Leitung der Schach-AG: <span class="fill"></span></p>'
            f'<p>Kontakt: <span class="fill"></span></p></div>')
    after = (f'<div class="letter"><div class="kicker">Schach-AG · Elternbrief nach dem Kurs</div>'
             f'<h2 style="margin-top:2mm">Wer Lust hat, macht weiter!</h2>'
             f'<p>Liebe Eltern,</p>'
            f'<p>unser Schach-Grundkurs ist geschafft. Ihr Kind kennt jetzt alle Figuren und Regeln und hat eine erste ganze '
            f'Partie gespielt. Nicht alles sitzt schon sicher, das ist ganz normal.</p>'
            f'<h3>Das hat Ihr Kind gelernt</h3><ul>'
            f'<li>wie alle Figuren ziehen und schlagen und was sie wert sind,</li>'
            f'<li>was Schach, Matt und Patt bedeuten,</li>'
            f'<li>wie man die Figuren aufstellt und eine ganze Partie spielt.</li></ul>'
            f'<p>Im Schach-Pass sehen Sie, was Ihr Kind schon kann.</p>'
            f'<h3>So geht es weiter</h3><ul>'
            f'<li><b>Zu Hause spielen:</b> Spielen Sie ab und zu eine Partie mit Ihrem Kind, auch wenn Sie selbst kein '
            f'Schach können: Ihr Kind erklärt Ihnen die Regeln. Die Spielkarten aus der AG gehen auch zu Hause.</li>'
            f'<li><b>Rätsel:</b> Kostenlos gibt es auf chessleo.de das Rätselheft „Matt in 1“ zum Ausdrucken.</li>'
            f'<li><b>Wer die App besitzt:</b> In ChessLeo Academy geht es mit der 2. Klasse weiter, sobald alle acht '
            f'Lektionen der 1. Klasse geschafft sind. Dazu gibt es jeden Tag neue Rätsel.</li>'
            f'<li><b>Schachverein:</b> Viele Vereine haben Kindergruppen. Einen Verein in Ihrer Nähe finden Sie über den '
            f'Schachverband Ihres Bundeslandes.</li></ul>'
            f'<h3>Geht die AG weiter?</h3>'
            f'<p><span class="box-tick"></span> Ja, ab dem <span class="fill" style="min-width:40mm"></span> um '
            f'<span class="fill" style="min-width:25mm"></span> Uhr</p>'
            f'<p><span class="box-tick"></span> Nein, in diesem Halbjahr nicht.</p>'
            f'<p style="margin-top:5mm">Danke, dass Sie Ihr Kind unterstützt haben!</p>'
            f'<p>Leitung der Schach-AG: <span class="fill"></span></p></div>')
    return [page(body, "Schach-AG, Elternbrief"), page(after, "Schach-AG, Elternbrief")]


# --- Infoblatt für den App-Antrag -----------------------------------------------------------------------------------

ANTRAG_CSS = """
.sheet { font-size: 9pt; line-height: 1.32; }
.sheet .lead { margin: 0 34mm 2.4mm 0; }
.sheet h3 { margin: 3mm 0 1mm; }
.sheet td { padding: 0.95mm 1.6mm; font-size: 8.8pt; line-height: 1.28; }
.sheet td.k { width: 47mm; font-weight: 600; }
.sheet td.a { width: 25mm; font-weight: 800; }
.sheet .box { padding: 2mm 3mm; margin-bottom: 1.8mm; }
.sheet .box p { margin: 0; }
.sheet .box b { display: block; color: #8a5a00; font-size: 8.5pt; }
.sheet .coach { position: absolute; right: 0; top: 0; width: 25mm; margin: 0; float: none; }
"""


def schulantrag():
    app = "".join(f'<tr><td class="k">{esc(k)}</td><td>{esc(v)}</td></tr>' for k, v in C.SCHULANTRAG_APP)
    fragen = "".join(f'<tr><td class="k">{esc(q)}</td><td class="a">{esc(a)}</td><td>{esc(t)}</td></tr>'
                     for q, a, t in C.SCHULANTRAG_FRAGEN)
    texte = "".join(f'<div class="box tint"><b>{esc(k)}</b><p>{esc(t)}</p></div>' for k, t in C.SCHULANTRAG_TEXTE)
    body = (f'<div class="sheet"><img class="coach" src="{image_uri(ROOT / "assets" / "coach-vogel-freigestellt-preview.webp", 420)}" alt="">'
            f'<div class="kicker">Für Schulen · {esc(C.SCHULANTRAG_STAND)}</div>'
            f'<h1 style="margin:1mm 0 1.6mm">ChessLeo auf dem Schul-iPad</h1>'
            f'<p class="lead">In vielen Orten kommt eine App nur auf Antrag beim Schulträger oder Medienzentrum auf das '
            f'Schul-iPad. Hier stehen die Angaben, nach denen solche Formulare fragen. Alles darf übernommen werden.</p>'
            f'<h3>Angaben zur App</h3><table>{app}</table>'
            f'<h3>Daten, Werbung und Käufe</h3><table>{fragen}</table>'
            f'<h3>Textbausteine zum Übernehmen</h3>{texte}'
            f'<p class="small"><b>Vor dem Antrag:</b> Manche Schulträger verlangen die Zustimmung der Fach- oder '
            f'Gesamtkonferenz oder haben feste Stichtage. Die Angaben kommen vom Anbieter und ersetzen nicht die Prüfung '
            f'durch die Schule. Datenschutzerklärung: chessleo.de/#privacy. Fragen: chessleoacademy@gmail.com</p></div>')
    return [page(body, "Infoblatt für Schulen")]


# --- Prüfen ------------------------------------------------------------------------------------------------------

def check_blocklist(texts):
    hits = []
    for name, text in texts:
        plain = re.sub(r"<[^>]+>|data:[^\"')]+", " ", text)
        for word in BLOCKLIST:
            if word.lower() in plain.lower():
                hits.append(f"{name}: „{word}“")
    return hits


def check_overflow(server, page_path):
    url = f"http://127.0.0.1:{server.server_address[1]}/{page_path.relative_to(ROOT).as_posix()}"
    profile = ROOT / "_build" / "chrome-profile"
    cmd = [rg.CHROME, "--headless=new", "--disable-gpu", "--no-first-run", "--no-default-browser-check",
           f"--user-data-dir={profile}", "--virtual-time-budget=8000", "--dump-dom", url]
    for attempt in range(3):  # Chrome now and then exits with 2 right after the previous run (profile lock)
        run = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
        if run.returncode == 0:
            break
        time.sleep(2)
    run.check_returncode()
    dom = run.stdout
    if 'data-checked="1"' not in dom:
        return [f"{page_path.name}: Messung lief nicht"]
    return [f"{page_path.name}: Seite {m.split(':')[0]} läuft {m.split(':')[1]} px über"
            for m in re.findall(r'data-overflow="([^"]+)"', dom)]


def previews(pdf, prefix, pages, width=700):
    tmp = BUILD / f"preview-{prefix}"
    subprocess.run(["swift", str(ROOT / "tools" / "ratgeber" / "pdf_pages.swift"), str(pdf), str(tmp), "110"],
                   check=True, capture_output=True)
    for p in pages:
        img = Image.open(f"{tmp}-{p}.png").convert("RGB")
        img = img.resize((width, round(img.height * width / img.width)), Image.LANCZOS)
        img.save(WEB / f"{prefix}-seite-{p}.webp", quality=86)


def build_eduki(draft=False):
    problems = eduki.check_boards(chess)
    if problems:
        sys.exit("eduki, Stellungen fehlerhaft:\n" + "\n".join(problems))
    eduki.adapt(C)
    folder = BUILD / "eduki"
    folder.mkdir(parents=True, exist_ok=True)
    rule_boards()
    kopien = kopiervorlagen()  # zuerst: legt die Seitenzahlen für den Leitfaden fest
    docs = [("leitfaden", "Schach-AG: Leitfaden für die Lehrkraft", LEITFADEN_CSS, leitfaden(), "Schach-AG, Leitfaden",
             "1-schach-ag-leitfaden.pdf"),
            ("kopiervorlagen", "Schach-AG: Kopiervorlagen", KOPIEN_CSS, kopien, "Schach-AG, Kopiervorlagen",
             "2-schach-ag-kopiervorlagen.pdf"),
            ("elternbrief", "Schach-AG: Elternbrief", ELTERN_CSS, elternbrief(), "Schach-AG, Elternbrief",
             "3-schach-ag-elternbrief.pdf")]
    texts, built = [], []
    for key, title, css, pages, label, pdf_name in docs:
        pages = eduki.rewrite(key, pages, page, esc, C, URL)
        doc = assemble(title, css, pages, label, URL if key == "leitfaden" else HOME_URL, licence=eduki.LICENCE)
        out = folder / f"{key}.html"
        out.write_text(doc, encoding="utf-8")
        texts.append((key, doc))
        built.append((out, folder / pdf_name))
    hits = check_blocklist(texts) + eduki.check(texts)
    if hits:
        sys.exit("eduki, nicht erlaubt im Text:\n" + "\n".join(hits))
    server = rg.serve()
    try:
        over = [line for out, _ in built for line in check_overflow(server, out)]
        if over:
            print("Text läuft über:\n" + "\n".join(over))
            if not draft:
                sys.exit(1)
        for out, pdf in built:
            rg.print_pdf(server, out, pdf)
    finally:
        server.shutdown()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--eduki", action="store_true", help="only the version for eduki.com, into _build/ag/eduki")
    parser.add_argument("--page-only", action="store_true", help="only the web page and its pictures, no PDFs")
    parser.add_argument("--draft", action="store_true", help="print the PDFs even if text overflows (to look at it)")
    parser.add_argument("--only", choices=["leitfaden", "kopiervorlagen", "elternbrief", "schulantrag"],
                        help="build just this PDF (and the page), leave the others untouched")
    args = parser.parse_args()
    problems = positions.check()
    if problems:
        sys.exit("Stellungen fehlerhaft:\n" + "\n".join(problems))
    # Schleichwege: positions.safe_routes zählt nur Wege ohne Schlagen, also muss das auch im Text stehen
    # (Tester 16.12.2026 fand sonst Zusatzwege über einen geschlagenen Läufer).
    def strings(x):
        if isinstance(x, str):
            yield x
        elif isinstance(x, dict):
            for v in x.values():
                yield from strings(v)
        elif isinstance(x, (list, tuple)):
            for v in x:
                yield from strings(v)
    routes = [t for name, v in vars(C).items() if name.isupper() for t in strings(v) if t.startswith("Schleichweg:")]
    routes += [item[3] for rr in C.RAETSEL_RUNDEN.values() for item in rr["items"] if item[2] == "Schleichweg"]
    missing = [t[:60] for t in routes if "nicht schlagen" not in t]
    if len(routes) < 3 or missing:
        sys.exit(f"Schleichweg ohne „nicht schlagen“: {missing or routes}")
    if args.eduki:
        return build_eduki(args.draft)
    for folder in (BUILD, DOWNLOADS, WEB):
        folder.mkdir(parents=True, exist_ok=True)
    rule_boards()

    page_counts = {"leitfaden": len(leitfaden()), "kopiervorlagen": len(kopiervorlagen()), "copy_pages": copy_pages}
    assert page_counts["leitfaden"] == 29, "Inhaltsverzeichnis des Leitfadens anpassen"
    page_html = page_template.render(C, web_board, describe, esc, page_counts)
    texts = [("Seite", page_html)]
    docs = []
    if not args.page_only:
        docs = [("leitfaden", "Schach-AG: Leitfaden für die Lehrkraft", LEITFADEN_CSS, leitfaden(),
                 "Schach-AG, Leitfaden", PDF_LEITFADEN),
                ("kopiervorlagen", "Schach-AG: Kopiervorlagen", KOPIEN_CSS, kopiervorlagen(),
                 "Schach-AG, Kopiervorlagen", PDF_KOPIEN),
                ("elternbrief", "Schach-AG: Elternbrief", ELTERN_CSS, elternbrief(), "Schach-AG, Elternbrief",
                 PDF_ELTERN),
                ("schulantrag", "ChessLeo auf dem Schul-iPad: Angaben für den App-Antrag", ANTRAG_CSS, schulantrag(),
                 "Infoblatt für Schulen", PDF_ANTRAG)]
        if args.only:
            docs = [d for d in docs if d[0] == args.only]
        built = []
        for key, title, css, pages, label, _ in docs:
            out = BUILD / f"{key}.html"
            doc = assemble(title, css, pages, label, URL if key in ("leitfaden", "schulantrag") else HOME_URL)
            out.write_text(doc, encoding="utf-8")
            texts.append((key, doc))
            built.append(out)
    hits = check_blocklist(texts)
    if hits:
        sys.exit("Gesperrte Namen im Text:\n" + "\n".join(hits))

    if not args.page_only:
        server = rg.serve()
        try:
            over = []
            for out in built:
                over += check_overflow(server, out)
            if over and not args.draft:
                sys.exit("Text läuft über:\n" + "\n".join(over))
            if over:
                print("ENTWURF, Text läuft über:\n" + "\n".join(over))
            for (key, *_rest, pdf_name), out in zip(docs, built):
                rg.print_pdf(server, out, DOWNLOADS / pdf_name)
        finally:
            server.shutdown()
        shots = {"leitfaden": [1], "kopiervorlagen": [2], "elternbrief": [1], "schulantrag": [1]}
        for key, *_rest, pdf_name in docs:
            previews(DOWNLOADS / pdf_name, key, shots[key])
    PAGE.write_text(page_html, encoding="utf-8")
    print(f"{PAGE.relative_to(ROOT)} geschrieben")


if __name__ == "__main__":
    main()
