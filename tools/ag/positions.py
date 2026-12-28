"""Stellungen der Schach-AG (Grundkurs in 6 Treffen, Plan: docs/SCHACH_AG_PLAN.md im App-Repo).

Alle Stellungen sind eigene. Die Stellungen aus dem alten Kurs (Nov. 2026) wurden aus dessen Brettbildern
übernommen. check() prüft jede Behauptung aus Leitfaden und Kopiervorlagen mit python-chess. Taktische Aussagen
(„am besten“, „gewinnt die Dame“) prüft zusätzlich Stockfish, wenn er installiert ist.

Feld-Markierungen für boards: dots = Zielfelder (grün), rings = Schlagfelder (rot), crosses = verboten,
coins = Spielsteine, stars = Sterne, quest = Fragezeichen (Geheimfigur), arrows = Pfeile (von, nach),
area = Rahmen um ein Rechteck (Ecke, Ecke).
"""
import re
import shutil
import subprocess

import chess


def board(fen):
    return chess.Board(fen) if " " in fen else chess.Board(fen + " w - - 0 1")


def names(squares):
    return sorted(chess.square_name(s) for s in squares)


def reach(b, square, blockers=()):
    """Squares a piece on `square` can move to (pseudo-legal, ignores check), with extra blocker squares."""
    b = b.copy()
    for name in blockers:
        b.set_piece_at(chess.parse_square(name), chess.Piece(chess.PAWN, not b.piece_at(chess.parse_square(square)).color))
    sq = chess.parse_square(square)
    piece = b.piece_at(sq)
    out = []
    for t in b.attacks(sq):
        if chess.square_name(t) in blockers:
            continue
        other = b.piece_at(t)
        if other is None or other.color != piece.color:
            out.append(t)
    return names(out)


def captures(b, square):
    sq = chess.parse_square(square)
    piece = b.piece_at(sq)
    if piece.piece_type == chess.PAWN:
        targets = [t for t in b.attacks(sq) if b.piece_at(t) and b.piece_at(t).color != piece.color]
    else:
        targets = [t for t in b.attacks(sq) if b.piece_at(t) and b.piece_at(t).color != piece.color]
    return names(targets)


def defenders(b, square):
    """Pieces of the target's own colour that guard `square`."""
    piece = b.piece_at(chess.parse_square(square))
    return names(b.attackers(piece.color, chess.parse_square(square)))


def knight_distance(start, goal, walls=()):
    """Fewest knight jumps from start to goal (BFS); walls are squares the knight may not land on."""
    s, g = chess.parse_square(start), chess.parse_square(goal)
    blocked = {chess.parse_square(w) for w in walls}
    seen, frontier, steps = {s}, [s], 0
    while frontier:
        if g in frontier:
            return steps
        nxt = []
        for sq in frontier:
            for t in chess.SquareSet(chess.BB_KNIGHT_ATTACKS[sq]):
                if t not in seen and t not in blocked:
                    seen.add(t)
                    nxt.append(t)
        frontier, steps = nxt, steps + 1
    return None


def mates_in_one(b):
    out = []
    for move in b.legal_moves:
        b.push(move)
        if b.is_checkmate():
            out.append(move)
        b.pop()
    return out


def german(san):
    return san.translate(str.maketrans("QRBN", "DTLS"))


# --- Die Stellungen ------------------------------------------------------------------------------------------
# key: (fen, marks). fen ohne Zugrecht = Minispiel/Bild ohne Könige.

P = {
    # Prolog (vor Treffen 1): Grundstellung und das Mattbild aus dem Prolog der App
    "prolog-start": ("rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1", {}),
    "prolog-matt": ("R6k/8/6K1/8/8/8/8/8 b - - 0 1", dict(crosses=["g7", "g8", "h7"])),
    # Treffen 1 – Turm und Läufer
    "t1-aufgabe": ("3r4/8/p2n4/8/6b1/8/3R4/5B2", {}),
    "t1-aufgabe-loesung": ("3r4/8/p2n4/8/6b1/8/3R4/5B2", dict(rings=["d6", "a6"])),
    "t1-turm-felder": ("8/8/2P5/8/8/2R2n2/8/8", {}),
    "t1-turm-felder-loesung": ("8/8/2P5/8/8/2R2n2/8/8",
                               dict(dots=["c4", "c5", "c2", "c1", "a3", "b3", "d3", "e3"], rings=["f3"])),
    "t1-laeufer-felder": ("8/8/4P3/8/2B5/8/4n3/8", {}),
    "t1-laeufer-felder-loesung": ("8/8/4P3/8/2B5/8/4n3/8",
                                  dict(dots=["d5", "b5", "a6", "b3", "a2", "d3"], rings=["e2"])),
    "t1-laeufer-weg": ("8/8/8/8/8/4P3/8/2B5", dict(stars=["f8"])),
    # Treffen 2 – Dame und Figurenwerte
    "t2-aufgabe": ("8/4b3/3n3r/8/8/8/3Q4/8", {}),
    "t2-aufgabe-loesung": ("8/4b3/3n3r/8/8/8/3Q4/8", dict(rings=["h6"], crosses=["d6"])),
    # Nur Figuren aus Treffen 1 und 2: Den Turm b6 beschützt der Läufer a7 (vorher ein Springer d7, dessen
    # Gangart erst in Treffen 4 kommt; Hinweis aus einer Prüfung am 16.12.2026).
    "t2-freie-beute": ("6r1/b2b2b1/1r6/8/3Q4/8/8/8", {}),
    "t2-freie-beute-loesung": ("6r1/b2b2b1/1r6/8/3Q4/8/8/8", dict(rings=["d7"], crosses=["b6", "g7"])),
    # Treffen 3 – König, Schach, Matt, Patt
    "t3-matt": ("7k/5KQ1/8/8/8/8/8/8 b - - 0 1", {}),
    "t3-patt": ("7k/5K2/6Q1/8/8/8/8/8 b - - 0 1", {}),
    "t3-c": ("R3k3/8/8/8/8/8/8/4K3 b - - 0 1", {}),
    "t3-d": ("R3k3/8/4K3/8/8/8/8/8 b - - 0 1", {}),
    "t3-e": ("k1K5/7R/8/8/8/8/8/8 b - - 0 1", {}),
    "t3-flucht": ("8/8/8/3k4/8/8/8/3RK3 b - - 0 1", {}),
    "t3-matt1-a": ("6k1/8/6K1/8/8/8/8/1R6 w - - 0 1", {}),
    "t3-matt1-b": ("k7/8/1K6/8/8/8/8/3Q4 w - - 0 1", {}),
    # Treffen 4 – Springer
    "t4-aufgabe": ("8/8/2np4/3qbr2/3N4/8/8/8", {}),
    "t4-aufgabe-loesung": ("8/8/2np4/3qbr2/3N4/8/8/8", dict(rings=["c6", "f5"], crosses=["d5", "e5", "d6"])),
    "t4-weg": ("8/3N4/8/1r4b1/8/8/8/8", dict(stars=["a6"])),
    "t4-mitte": ("8/8/8/8/4N3/8/8/8", {}),
    "t4-ecke": ("8/8/8/8/8/8/8/7N", {}),
    # Treffen 5 – Bauer und Grundstellung
    "t5-aufgabe": ("8/8/8/3pp3/4P3/5b2/3N4/8", {}),
    "t5-aufgabe-loesung": ("8/8/8/3pp3/4P3/5b2/3N4/8", dict(rings=["d5", "f3"], crosses=["e5"])),
    "t5-bauern": ("8/8/8/1n1p2r1/2P1P2P/1p6/P6P/8", {}),
    "t5-suchbild": ("rnbqknbr/pppppppp/8/8/8/4P3/PPPP1PPP/RNBKQBNR", {}),  # 3 Fehler: d1/e1, e2→e3, f8/g8
    "t5-ep": ("8/3p4/8/4P3/8/8/8/8", {}),
    # Treffen 6 – Rochade und erste Partie
    "t6-aufgabe": ("4k3/8/8/1b6/8/8/PPP2PPP/R3K2R w KQ - 0 1", {}),
    "t6-schach": ("4k3/8/8/8/1b6/8/PPP2PPP/R3K2R w KQ - 0 1", {}),
    "t6-springer": ("4k3/8/8/8/4P3/3P4/PPP2PPP/R3K1NR w KQ - 0 1", {}),
    "t6-zaehlen": ("6k1/5pp1/8/3n4/8/2B5/5PPP/3R2K1", {}),
    # Minispiel-Karten
    "spiel-sammel-duell": ("5b1r/8/8/8/8/8/8/R1B5", {}),
    "spiel-beutejagd": ("4qb1r/8/8/8/8/8/8/R1BQ4", {}),
    "spiel-koenigsjagd": ("8/8/8/4k3/8/8/8/R2QK2R w KQ - 0 1", {}),
    "spiel-springer": ("6n1/8/8/8/8/8/8/1N6", {}),
    "spiel-bauern-krieg": ("8/pppppppp/8/8/8/8/PPPPPPPP/8", {}),
    "spiel-aufbau": (chess.STARTING_BOARD_FEN, {}),
    # Wer Lust hat, macht weiter (aus dem alten Kurs, Treffen 7–11)
    "idee-haengt": ("rnbqkbnr/pppp1pp1/7p/4p3/4P3/5N2/PPPP1PPP/RNBQKB1R w KQkq - 0 3", {}),
    "idee-gedeckt": ("r1bqkbnr/pppp1ppp/2n5/4p3/4P3/5N2/PPPP1PPP/RNBQKB1R w KQkq - 2 3", {}),
    "idee-retter": ("4r1k1/5ppp/8/1B6/3PNB2/8/5PPP/6K1 w - - 0 1", {}),
    "idee-drohung": ("r1bqkbnr/pppp1ppp/2n5/4p2Q/2B1P3/8/PPPP1PPP/RNB1K1NR b KQkq - 3 3", {}),
    "idee-df3": ("r1bqkbnr/pppp1p1p/2n3p1/4p3/2B1P3/5Q2/PPPP1PPP/RNB1K1NR b KQkq - 1 4", {}),
    "idee-treppe": ("4k3/R7/8/8/8/8/8/1R4K1 w - - 0 1", {}),
    "idee-gabel": ("2q3k1/5ppp/8/3N4/8/7P/5PP1/6K1 w - - 0 1", {}),
}

# Spielsteine der Minispiele (die Platzhalter-Bauern oben werden beim Zeichnen durch Steine ersetzt)
COINS = {
    "spiel-sammel-duell": ["d3", "e6", "c4", "f5", "e4", "d5", "c3", "f6", "e3", "d6"],
    "spiel-springer": ["d3", "e6", "f3", "c6", "d5", "e4", "b4", "g5", "c5", "f4"],
}


def mirror(name):
    sq = chess.parse_square(name)
    return chess.square_name(chess.square(7 - chess.square_file(sq), 7 - chess.square_rank(sq)))


def stockfish_best(fen, depth=20):
    """Best move (SAN) and score (kind, value) from the side to move, or None without Stockfish."""
    exe = shutil.which("stockfish")
    if not exe:
        return None
    proc = subprocess.Popen([exe], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
    proc.stdin.write(f"uci\nisready\nposition fen {fen}\ngo depth {depth}\n")
    proc.stdin.flush()
    best, score = None, None
    for line in proc.stdout:
        if " score " in line:
            parts = line.split()
            i = parts.index("score")
            score = (parts[i + 1], int(parts[i + 2]))
        if line.startswith("bestmove"):
            best = line.split()[1]
            break
    proc.stdin.write("quit\n")
    proc.stdin.flush()
    proc.wait(timeout=10)
    return board(fen).san(chess.Move.from_uci(best)), score


def check(problems=None, use_stockfish=True):
    problems = [] if problems is None else problems

    def expect(cond, text):
        if not cond:
            problems.append(text)

    # Prolog: Grundstellung mit 16 Figuren je Seite; Bild B ist matt, der Turm gibt Schach, die Kreuze sind genau
    # die Felder neben dem König, und jedes davon greift Weiß an
    b = board(P["prolog-start"][0])
    expect(b == chess.Board() and all(chess.popcount(b.occupied_co[c]) == 16 for c in chess.COLORS), "Prolog A")
    b = board(P["prolog-matt"][0])
    king = b.king(chess.BLACK)
    expect(b.is_checkmate() and names(b.checkers()) == ["a8"], "Prolog B kein Matt durch den Turm")
    expect(names(b.attacks(king)) == P["prolog-matt"][1]["crosses"], "Prolog B: Kreuze falsch")
    expect(all(b.attackers(chess.WHITE, s) for s in b.attacks(king)), "Prolog B: Fluchtfeld frei")
    # Treffen 1
    b = board(P["t1-aufgabe"][0])
    expect(captures(b, "d2") == ["d6"], f"t1 Turm schlägt {captures(b, 'd2')}")
    expect(captures(b, "f1") == ["a6"], f"t1 Läufer schlägt {captures(b, 'f1')}")
    expect(not b.attackers(chess.WHITE, chess.parse_square("g4")), "t1 Läufer g4 erreichbar")
    # Turm in zwei Zügen nach g4 (Schwarz zieht dazwischen nicht): über g2 oder über d4
    two = sorted(chess.square_name(m) for m in b.attacks(chess.parse_square("d2"))
                 if b.piece_at(m) is None and chess.parse_square("g4") in board_with_rook(b, m).attacks(m))
    expect(two == ["d4", "g2"], f"t1 zwei Turmzüge nach g4 über {two}")
    b = board(P["t1-turm-felder"][0])
    expect(reach(b, "c3") == names([chess.parse_square(s) for s in
                                    ["c4", "c5", "c2", "c1", "a3", "b3", "d3", "e3", "f3"]]), f"t1 Turmfelder {reach(b, 'c3')}")
    # Läufer-Felder (Treffen 1, Bild B): eigener Bauer bremst, Springer schlagbar, alle Felder hell
    b = board(P["t1-laeufer-felder"][0])
    lf = ["d5", "b5", "a6", "b3", "a2", "d3", "e2"]
    expect(reach(b, "c4") == sorted(lf), f"t1 Läuferfelder {reach(b, 'c4')}")
    expect(all(chess.BB_SQUARES[chess.parse_square(s)] & chess.BB_LIGHT_SQUARES for s in lf + ["c4"]),
           "t1 Läuferfelder nicht alle hell")
    expect(P["t1-laeufer-felder-loesung"][1]["dots"] + P["t1-laeufer-felder-loesung"][1]["rings"] == lf,
           "t1 Läuferfelder-Lösung passt nicht zur Prüfung")
    # Läufer-Weg c1 -> f8 in zwei Zügen, e3 ist Mauer: nur über a3
    b = board(P["t1-laeufer-weg"][0])
    via = []
    for mid in b.attacks(chess.parse_square("c1")):
        if b.piece_at(mid):
            continue
        b2 = board_with_piece(b, "c1", mid)
        if chess.parse_square("f8") in b2.attacks(mid):
            via.append(chess.square_name(mid))
    expect(via == ["a3"], f"t1 Läufer-Weg über {via}")
    expect(chess.BB_SQUARES[chess.parse_square("e8")] & chess.BB_LIGHT_SQUARES, "t1 e8 ist hell")
    expect(chess.BB_SQUARES[chess.parse_square("c1")] & chess.BB_DARK_SQUARES, "t1 c1 ist dunkel")

    # Treffen 2
    b = board(P["t2-aufgabe"][0])
    expect(captures(b, "d2") == ["d6", "h6"], f"t2 Dame schlägt {captures(b, 'd2')}")
    expect(defenders(b, "h6") == [] and defenders(b, "d6") == ["e7", "h6"], "t2 Beschützer")
    expect(len(board("8/8/8/8/3Q4/8/8/8").attacks(chess.parse_square("d4"))) == 27, "t2 Dame d4 27 Felder")
    expect(len(board("8/8/8/8/8/8/8/Q7").attacks(chess.parse_square("a1"))) == 21, "t2 Dame a1 21 Felder")
    expect(len(board("8/8/8/4Q3/8/8/8/8").attacks(chess.parse_square("e5"))) == 27, "t2 Dame e5 27 Felder")
    b = board(P["t2-freie-beute"][0])
    expect(captures(b, "d4") == ["b6", "d7", "g7"], f"t2 freie Beute Ziele {captures(b, 'd4')}")
    expect(defenders(b, "d7") == [] and defenders(b, "b6") == ["a7"] and defenders(b, "g7") == ["g8"],
           "t2 freie Beute Beschützer")

    # Treffen 3
    expect(board(P["t3-matt"][0]).is_checkmate(), "t3 A kein Matt")
    expect(board(P["t3-patt"][0]).is_stalemate(), "t3 B kein Patt")
    b = board("7k/5K2/8/6Q1/8/8/8/8 w - - 0 1")
    mates = sorted(german(b.san(m)) for m in mates_in_one(b))
    expect(mates == sorted(["Dg8#", "Dg7#", "Dh6#", "Dh5#", "Dh4#"]), f"t3 fünf Matts {mates}")
    stale = []
    for m in list(b.legal_moves):
        san = german(b.san(m))
        b.push(m)
        if b.is_stalemate():
            stale.append(san)
        b.pop()
    expect(sorted(stale) == ["Df5", "Dg6"], f"t3 Patt-Züge {stale}")
    c = board(P["t3-c"][0])
    expect(c.is_check() and not c.is_checkmate(), "t3 C soll Schach ohne Matt sein")
    expect(sorted(german(c.san(m)) for m in c.legal_moves) == ["Kd7", "Ke7", "Kf7"], "t3 C Auswege")
    expect(board(P["t3-d"][0]).is_checkmate(), "t3 D kein Matt")
    expect(board(P["t3-e"][0]).is_stalemate(), "t3 E kein Patt")
    f = board(P["t3-flucht"][0])
    expect(f.is_check(), "t3 Flucht: kein Schach")
    flee = sorted(chess.square_name(m.to_square) for m in f.legal_moves)
    expect(flee == ["c4", "c5", "c6", "e4", "e5", "e6"], f"t3 Fluchtfelder {flee}")
    for key, move in (("t3-matt1-a", "Rb8#"), ("t3-matt1-b", "Qd8#")):
        b = board(P[key][0])
        ms = [b.san(m) for m in mates_in_one(b)]
        expect(ms == [move], f"{key}: Matts {ms}, erwartet {move}")

    # Treffen 4
    b = board(P["t4-aufgabe"][0])
    expect(captures(b, "d4") == ["c6", "f5"], f"t4 Springer schlägt {captures(b, 'd4')}")
    expect(defenders(b, "f5") == [] and defenders(b, "c6") == ["d5"], "t4 Turm frei, Springer von der Dame gedeckt")
    b = board(P["t4-weg"][0])
    length, routes = safe_routes(b, "d7", "a6")
    expect((length, routes) == (4, [["d7", "f8", "e6", "c7", "a6"]]), f"t4 Schleichweg: {length} {routes}")
    expect(len(board(P["t4-mitte"][0]).attacks(chess.parse_square("e4"))) == 8, "t4 Mitte 8")
    expect(len(board(P["t4-ecke"][0]).attacks(chess.parse_square("h1"))) == 2, "t4 Ecke 2")

    # Treffen 5
    b = board(P["t5-aufgabe"][0])
    expect(captures(b, "e4") == ["d5"], f"t5 Bauer schlägt {captures(b, 'e4')}")
    expect(captures(b, "d2") == ["f3"], f"t5 Springer schlägt {captures(b, 'd2')}")
    expect(board(P["t5-aufgabe"][0]).piece_at(chess.parse_square("e5")) is not None, "t5 e5 blockiert")
    b = board(P["t5-bauern"][0])
    pawn_caps = {chess.square_name(sq): captures(b, chess.square_name(sq))
                 for sq in b.pieces(chess.PAWN, chess.WHITE)}
    hits = {k: v for k, v in pawn_caps.items() if v}
    expect(hits == {"a2": ["b3"], "c4": ["b5", "d5"], "e4": ["d5"], "h4": ["g5"]}, f"t5 Bauern {hits}")
    wrong = suchbild_fehler(P["t5-suchbild"][0])
    expect(wrong == ["d1", "e1", "e2", "e3", "f8", "g8"], f"t5 Suchbild: falsche Felder {wrong}")
    b = board(P["t5-bauern"][0])
    doubles = sorted(chess.square_name(m.from_square) for m in b.legal_moves
                     if b.piece_at(m.from_square).piece_type == chess.PAWN and abs(m.to_square - m.from_square) == 16)
    expect(doubles == ["a2"], f"t5 Doppelschritt nur a2: {doubles}")
    ep = chess.Board("8/3p4/8/4P3/8/8/8/K6k b - - 0 1")
    ep.push_san("d5")
    expect("exd6" in [ep.san(m) for m in ep.legal_moves], "t5 en passant")

    # Treffen 6
    b = board(P["t6-aufgabe"][0])
    sans = [b.san(m) for m in b.legal_moves]
    expect("O-O-O" in sans and "O-O" not in sans, "t6 Rochade lang ja, kurz nein")
    b.remove_piece_at(chess.parse_square("b5"))
    sans = [b.san(m) for m in b.legal_moves]
    expect("O-O-O" in sans and "O-O" in sans, "t6 ohne Läufer beide")
    b = board(P["t6-schach"][0])
    sans = [b.san(m) for m in b.legal_moves]
    expect(b.is_check() and "O-O" not in sans and "O-O-O" not in sans, "t6 im Schach keine Rochade")
    b = board(P["t6-springer"][0])
    sans = [b.san(m) for m in b.legal_moves]
    expect("O-O" not in sans and "O-O-O" in sans, "t6 Springer g1: kurz nein, lang ja")
    # Tester 16.12.2026: Dame und Läufer sind weg, also müssen d- und e-Bauer gezogen haben.
    expect(not b.piece_at(chess.D2) and not b.piece_at(chess.E2), "t6 Springer: d- und e-Bauer gezogen")
    b = board(P["t6-zaehlen"][0])
    white = material(b, chess.WHITE)
    black = material(b, chess.BLACK)
    expect((white, black) == (11, 5), f"t6 Zählen {white}:{black}")

    # Minispiele
    for key, coins in COINS.items():
        expect(len(coins) == 10 and len(set(coins)) == 10, f"{key}: 10 verschiedene Steine")
        expect(sorted(coins) == sorted(mirror(c) for c in coins), f"{key}: Steine nicht punktsymmetrisch")
        b = board(P[key][0])
        for sq, piece in b.piece_map().items():
            expect(chess.square_name(sq) not in coins, f"{key}: Stein unter Figur")
    b = board(P["spiel-springer"][0])
    for start in ("b1", "g8"):
        first = {chess.square_name(t) for t in b.attacks(chess.parse_square(start))}
        expect(not first & set(COINS["spiel-springer"]), f"Springer-Sammeln: Stein im ersten Sprung von {start}")
    b = board(P["spiel-beutejagd"][0])
    expect(not any(b.piece_at(t) and b.piece_at(t).color == chess.BLACK
                   for sq in b.pieces(chess.QUEEN, chess.WHITE) | b.pieces(chess.ROOK, chess.WHITE) |
                   b.pieces(chess.BISHOP, chess.WHITE) for t in b.attacks(sq)), "Beutejagd: Schlag im ersten Zug")
    expect(all(mirror(chess.square_name(s)) in {chess.square_name(x) for x in b.piece_map()} for s in b.piece_map()),
           "Beutejagd nicht punktsymmetrisch")
    expect(board(P["spiel-koenigsjagd"][0]).is_valid(), "Königsjagd ungültig")

    # Ideen
    b = board(P["idee-haengt"][0])
    expect("Nxe5" in [b.san(m) for m in b.legal_moves] and not defenders(b, "e5"), "Idee hängt: e5 frei")
    b = board(P["idee-gedeckt"][0])
    expect(defenders(b, "e5") == ["c6"], "Idee gedeckt: e5 von c6")
    b = board(P["idee-treppe"][0])
    expect([b.san(m) for m in mates_in_one(b)] == ["Rb8#"], "Idee Treppe")
    b = board("4k3/8/8/R7/8/8/8/1R4K1 w - - 0 1")
    b = board("8/8/5k2/R7/8/8/8/1R4K1 w - - 0 1")
    expect(mate_in_three_staircase(b), "Idee Treppe: Matt in 3 mit Tb6+, Ta7+, Tb8#")
    b = board(P["idee-drohung"][0])
    expect(b.turn == chess.BLACK and "g6" in [b.san(m) for m in b.legal_moves], "Idee Drohung")
    probe = b.copy()
    probe.push(chess.Move.null())
    expect([probe.san(m) for m in mates_in_one(probe)] == ["Qxf7#"], "Idee Drohung: Dxf7 matt")
    for defence in ("g6", "Qe7", "Qf6"):
        probe = b.copy()
        probe.push_san(defence)
        expect(not mates_in_one(probe), f"Idee Drohung: nach {defence} trotzdem Matt")
    b = board(P["idee-df3"][0])
    probe = b.copy()
    probe.push(chess.Move.null())
    expect([probe.san(m) for m in mates_in_one(probe)] == ["Qxf7#"], "Idee Df3: Dxf7 matt droht")
    probe = b.copy()
    probe.push_san("d6")
    expect([probe.san(m) for m in mates_in_one(probe)] == ["Qxf7#"], "Idee Df3: nach d6 matt")
    probe = b.copy()
    probe.push_san("Nf6")
    expect(not mates_in_one(probe), "Idee Df3: nach Sf6 kein Matt")
    b = board(P["idee-gabel"][0])
    expect(b.is_valid() and "Ne7+" in [b.san(m) for m in b.legal_moves], "Idee Gabel")

    check_raetsel(expect, use_stockfish)
    check_taught(expect)

    if use_stockfish and shutil.which("stockfish"):
        for key, want in (("idee-retter", "Bxe8"), ("idee-gabel", "Ne7+")):
            best, score = stockfish_best(P[key][0])
            expect(best == want, f"{key}: Stockfish spielt {best} ({score}), erwartet {want}")
        best, _ = stockfish_best(P["idee-df3"][0])
        expect(best in ("Nf6", "Qf6", "Qe7"), f"idee-df3: Stockfish spielt {best}, erwartet eine Deckung von f7")
        after = board(P["idee-df3"][0])
        after.push_san("Nf6")
        _, score = stockfish_best(after.fen())
        expect(score[0] == "cp" and score[1] < 100, f"idee-df3: nach Sf6 steht Weiß {score}")
    return problems


def board_with_rook(b, square):
    b2 = b.copy()
    b2.remove_piece_at(chess.parse_square("d2"))
    b2.set_piece_at(square, chess.Piece(chess.ROOK, chess.WHITE))
    return b2


def board_with_piece(b, start, square):
    b2 = b.copy()
    piece = b2.remove_piece_at(chess.parse_square(start))
    b2.set_piece_at(square, piece)
    return b2


VALUES = {chess.PAWN: 1, chess.KNIGHT: 3, chess.BISHOP: 3, chess.ROOK: 5, chess.QUEEN: 9, chess.KING: 0}


def material(b, color):
    return sum(VALUES[p.piece_type] for p in b.piece_map().values() if p.color == color)


def suchbild_fehler(fen):
    """Squares that differ from the starting position."""
    start = chess.Board(chess.STARTING_FEN)
    b = board(fen)
    return [chess.square_name(sq) for sq in chess.SQUARES if b.piece_at(sq) != start.piece_at(sq)]


def mate_in_three_staircase(b):
    """1. Tb6+ 2. Ta7+ 3. Tb8# against every black defence."""
    for first in ("Rb6+",):
        b1 = b.copy()
        b1.push_san(first)
        for reply in list(b1.legal_moves):
            b2 = b1.copy()
            b2.push(reply)
            b2.push_san("Ra7+") if "Ra7+" in [b2.san(m) for m in b2.legal_moves] else None
            if b2.turn != chess.BLACK:
                return False
            for reply2 in list(b2.legal_moves):
                b3 = b2.copy()
                b3.push(reply2)
                if "Rb8#" not in [b3.san(m) for m in b3.legal_moves]:
                    return False
    return True


# --- Rätsel-Runden (14.12.2026): acht Rätsel je Treffen, ★ bis ★★★ -----------------------------------------------
# rrN-i = Rätsel i der Runde N (Kopiervorlage), rrN-i-l = Lösungsbild (Leitfaden). Texte: content.RAETSEL_RUNDEN.
# Ohne Zugrecht = Bild ohne Könige; Schwarz zieht dann nicht (Wege, Rettung, Sammeln).

EMPTY = "8/8/8/8/8/8/8/8"
RR = {
    # 1: Turm und Läufer
    "rr1-1": ("8/3p2n1/8/8/8/8/8/8", dict(quest=["d4"])),
    "rr1-1-l": ("8/3p2n1/8/8/3B4/8/8/8", dict(arrows=[("d4", "g7")], rings=["g7"])),
    "rr1-2": ("8/8/8/8/8/8/8/2B5", dict(coins=["e4", "c6", "g2", "f4", "b6", "h6"])),
    "rr1-2-l": ("8/8/8/8/8/8/8/2B5", dict(coins=["e4", "c6", "g2", "f4", "b6", "h6"], crosses=["e4", "c6", "g2"])),
    "rr1-3": ("3R4/8/8/2b2n2/8/8/8/8", {}),
    "rr1-3-l": ("3R4/8/8/2b2n2/8/8/8/8", dict(arrows=[("d8", "d5")], rings=["c5", "f5"])),
    "rr1-4": ("2b5/8/2B5/5r2/8/3r4/8/8", {}),
    "rr1-4-l": ("2b5/8/2B5/5r2/8/3r4/8/8", dict(arrows=[("c6", "e4")], rings=["f5", "d3"], crosses=["d7"])),
    "rr1-5": ("8/8/8/2b5/5R2/8/2b5/8", dict(stars=["a2"])),
    "rr1-5-l": ("8/8/8/2b5/5R2/8/2b5/8", dict(stars=["a2"], arrows=[("f4", "f1"), ("f1", "a1"), ("a1", "a2")],
                                             crosses=["f2", "a4"])),
    "rr1-6": ("8/8/2r5/B5b1/8/8/8/r7", {}),
    "rr1-6-l": ("8/8/2r5/B5b1/8/8/8/r7", dict(arrows=[("a5", "b4")], crosses=["b6", "c7", "d8", "c3", "d2", "e1"])),
    "rr1-7": ("3b4/5R2/8/8/r7/2B5/8/8", dict(coins=["b4", "e5", "f6", "g6", "b7", "c7"])),
    "rr1-7-l": ("3b4/5R2/8/8/r7/2B5/8/8", dict(coins=["b4", "e5", "f6", "g6", "b7", "c7"], arrows=[("c3", "e5")],
                                              crosses=["b4", "f6", "c7"])),
    "rr1-8": (EMPTY, {}),
    "rr1-8-l": ("1BBBBBB1/8/8/8/8/8/8/BBBBBBBB", {}),
    # 2: Dame und Figurenwerte
    "rr2-1": ("4r3/1n6/8/8/8/8/8/8", dict(quest=["e4"])),
    "rr2-1-l": ("4r3/1n6/8/8/4Q3/8/8/8", dict(rings=["b7", "e8"])),
    "rr2-2": ("8/8/8/2r5/8/5B2/8/8", {}),
    "rr2-2-l": ("8/8/8/2r5/8/5B2/8/8", {}),
    "rr2-3": ("5b2/8/8/8/5b2/8/6Q1/1r6", {}),
    "rr2-3-l": ("5b2/8/8/8/5b2/8/6Q1/1r6", dict(arrows=[("g2", "e4")], rings=["f4", "b1"], crosses=["f1"])),
    "rr2-4": ("3Qr3/1r1b4/8/8/3b4/8/8/8", {}),
    "rr2-4-l": ("3Qr3/1r1b4/8/8/3b4/8/8/8", dict(arrows=[("d8", "h4")], rings=["d4"], crosses=["e8", "d7"])),
    "rr2-5": ("8/7Q/8/4r3/8/2r5/b7/6b1", dict(stars=["a1"])),
    "rr2-5-l": ("8/7Q/8/4r3/8/2r5/b7/6b1", dict(stars=["a1"], arrows=[("h7", "b7"), ("b7", "b2"), ("b2", "a1")])),
    "rr2-6": ("Q7/5b2/8/3r4/8/8/6B1/8", {}),
    "rr2-6-l": ("Q7/5b2/8/3r4/8/8/6B1/8", dict(arrows=[("g2", "d5")], rings=["d5"])),
    "rr2-7": ("8/1b1r4/2r5/6Q1/8/5b2/8/8", {}),
    "rr2-7-l": ("8/1b1r4/2r5/6Q1/8/5b2/8/8", dict(arrows=[("g5", "f5")], rings=["d7", "f3"])),
    "rr2-8": ("8/8/8/8/8/8/8/3Q4", {}),
    "rr2-8-l": ("5Q2/2Q5/6Q1/1Q6/7Q/4Q3/Q7/3Q4", {}),
    # 3: König, Schach, Matt und Patt
    "rr3-1": ("k1K5/7R/8/8/4Br2/8/8/8 b - - 0 1", {}),
    "rr3-1-l": ("k1K5/7R/8/8/4Br2/8/8/8 b - - 0 1", dict(arrows=[("f4", "e4")])),
    "rr3-2": ("5k2/7R/8/8/8/8/8/2RK4 w - - 0 1", {}),
    "rr3-2-l": ("5k2/7R/8/8/8/8/8/2RK4 w - - 0 1", dict(arrows=[("c1", "c8")])),
    "rr3-3": ("4k3/8/6b1/4K3/8/3r4/8/8 w - - 0 1", {}),
    "rr3-3-l": ("4k3/8/6b1/4K3/8/3r4/8/8 w - - 0 1", dict(dots=["e6", "f6", "f4"],
                                                         crosses=["d6", "d5", "d4", "e4", "f5"])),
    "rr3-4": ("8/k3B3/8/6Q1/3R4/8/6K1/8 w - - 0 1", {}),
    "rr3-4-l": ("8/k3B3/8/6Q1/3R4/8/6K1/8 w - - 0 1", dict(arrows=[("e7", "c5"), ("g5", "c5"), ("g5", "a5"),
                                                                 ("d4", "d7"), ("d4", "a4")])),
    "rr3-5": ("6k1/8/7K/8/8/8/8/Q7 w - - 0 1", dict(dots=["g7", "f6"])),
    "rr3-5-l": ("6k1/8/7K/8/8/8/8/Q7 w - - 0 1", dict(dots=["g7"], crosses=["f6"])),
    "rr3-6": ("7k/2K5/8/3Q4/8/6R1/8/8 w - - 0 1", {}),
    "rr3-6-l": ("7k/2K5/8/3Q4/8/6R1/8/8 w - - 0 1", dict(arrows=[("d5", "g8"), ("d5", "h5"), ("d5", "h1")])),
    "rr3-7": ("3K4/8/8/8/8/6k1/4Q3/2r5 w - - 0 1", {}),
    "rr3-7-l": ("3K4/8/8/8/8/6k1/4Q3/2r5 w - - 0 1", dict(arrows=[("e2", "e3")], rings=["c1"])),
    "rr3-8": (EMPTY, {}),
    "rr3-8-l": ("8/K1K1K1K1/8/K1K1K1K1/8/K1K1K1K1/8/K1K1K1K1", {}),
    # 4: Springer
    "rr4-1": ("8/3b4/4q3/1r6/8/8/8/8", dict(quest=["d4"])),
    "rr4-1-l": ("8/3b4/4q3/1r6/3N4/8/8/8", dict(rings=["b5", "e6"])),
    "rr4-2": ("1q6/N7/8/7K/3k4/8/2b5/8 w - - 0 1", {}),
    "rr4-2-l": ("1q6/N7/8/7K/3k4/8/2b5/8 w - - 0 1", dict(arrows=[("a7", "c6")], rings=["d4", "b8"])),
    "rr4-3": ("3b4/8/2r5/3N4/3r4/8/8/8", {}),
    "rr4-3-l": ("3b4/8/2r5/3N4/3r4/8/8/8", dict(arrows=[("d5", "e3")],
                                               crosses=["b4", "b6", "c3", "c7", "e7", "f6", "f4"])),
    "rr4-4": ("3n4/8/8/5B2/2R5/8/8/8", {}),
    "rr4-4-l": ("3n4/8/8/5B2/2R5/8/8/8", dict(arrows=[("c4", "c7")], crosses=["b7", "c6", "e6", "f7"])),
    "rr4-5": ("8/8/8/8/8/8/8/1N6", dict(stars=["d5", "g5"])),
    "rr4-5-l": ("8/8/8/8/8/8/8/1N6", dict(stars=["d5", "g5"], arrows=[("b1", "d2"), ("d2", "f3"), ("f3", "g5")])),
    "rr4-6": ("8/1N6/8/r7/K7/2q5/1k6/8 w - - 0 1", {}),
    "rr4-6-l": ("8/1N6/8/r7/K7/2q5/1k6/8 w - - 0 1", dict(arrows=[("b7", "a5")])),
    # Läufer h7 statt Bauer: Sg6+ scheitert an Lxg6, nicht am schrägen Bauernschlagen (kommt erst in Treffen 5).
    "rr4-7": ("5Brk/6pb/8/4N3/8/8/8/2K5 w - - 0 1", {}),
    "rr4-7-l": ("5Brk/6pb/8/4N3/8/8/8/2K5 w - - 0 1", dict(arrows=[("e5", "f7")])),
    "rr4-8": (EMPTY, {}),
    "rr4-8-l": ("N1N1N1N1/1N1N1N1N/N1N1N1N1/1N1N1N1N/N1N1N1N1/1N1N1N1N/N1N1N1N1/1N1N1N1N", {}),
    # 5: Bauer
    "rr5-1": ("1k6/8/2n1r3/8/3P4/5K2/8/8 w - - 0 1", {}),
    "rr5-1-l": ("1k6/8/2n1r3/8/3P4/5K2/8/8 w - - 0 1", dict(arrows=[("d4", "d5")], rings=["c6", "e6"])),
    "rr5-2": ("1k6/3P4/1K6/p7/8/8/8/8 w - - 0 1", {}),
    "rr5-2-l": ("1k6/3P4/1K6/p7/8/8/8/8 w - - 0 1", dict(arrows=[("d7", "d8")])),
    "rr5-3": ("8/8/1K6/3b4/2p3pn/1P1P2P1/7k/8 w - - 0 1", {}),
    "rr5-3-l": ("8/8/1K6/3b4/2p3pn/1P1P2P1/7k/8 w - - 0 1", dict(arrows=[("g3", "h4")], crosses=["c4"])),
    "rr5-4": ("5R2/2k5/2P5/2KP4/8/8/3p2p1/8 w - - 0 1", {}),
    "rr5-4-l": ("5R2/2k5/2P5/2KP4/8/8/3p2p1/8 w - - 0 1", dict(arrows=[("d5", "d6")])),
    "rr5-5": ("8/8/8/7k/2P5/8/8/K7 w - - 0 1", {}),
    "rr5-5-l": ("8/8/8/7k/2P5/8/8/K7 w - - 0 1", dict(area=("c4", "g8"), arrows=[("c4", "c8")])),
    "rr5-6": ("8/p7/P5p1/1P4p1/6P1/4p3/3P4/8", {}),
    "rr5-6-l": ("8/p7/P5p1/1P4p1/6P1/4p3/3P4/8", dict(arrows=[("d2", "e3")])),
    "rr5-7": ("6br/5Ppk/7p/8/8/8/8/4K3 w - - 0 1", {}),
    "rr5-7-l": ("6br/5Ppk/7p/8/8/8/8/4K3 w - - 0 1", dict(arrows=[("f7", "f8")])),
    "rr5-8": ("8/ppp5/8/PPP5/8/8/8/8", {}),
    "rr5-8-l": ("8/ppp5/8/PPP5/8/8/8/8", dict(arrows=[("b5", "b6")])),
    # 6: Rochade und ganze Partie
    "rr6-1": ("4k3/8/8/2b5/8/8/PPPP2PP/R3K2R w KQ - 0 1", {}),
    "rr6-1-l": ("4k3/8/8/2b5/8/8/PPPP2PP/R3K2R w KQ - 0 1", dict(arrows=[("e1", "c1")], crosses=["g1"])),
    "rr6-2": ("1r2k3/8/8/8/8/8/P1PP1PPP/R3K2R w KQ - 0 1", {}),
    "rr6-2-l": ("1r2k3/8/8/8/8/8/P1PP1PPP/R3K2R w KQ - 0 1", dict(arrows=[("e1", "c1"), ("e1", "g1")])),
    "rr6-3": ("r2qk1nr/ppp2ppp/2np4/2b1p3/2B1P1b1/3P1N1P/PPP2PP1/RNBQK2R w KQkq - 1 6", {}),
    "rr6-3-l": ("r2qk1nr/ppp2ppp/2np4/2b1p3/2B1P1b1/3P1N1P/PPP2PP1/RNBQK2R w KQkq - 1 6", dict(arrows=[("h3", "g4")])),
    "rr6-4": ("rnb3k1/ppp2ppp/8/8/3q4/2N5/PPPQ1PPP/2B1R1K1 w - - 0 1", {}),
    "rr6-4-l": ("rnb3k1/ppp2ppp/8/8/3q4/2N5/PPPQ1PPP/2B1R1K1 w - - 0 1", dict(arrows=[("e1", "e8")])),
    "rr6-5": ("rnb1k1nr/pppp1ppp/8/2b1p3/2B1P2q/2N5/PPPP1PPP/R1BQK1NR w KQkq - 4 4", {}),
    "rr6-5-l": ("rnb1k1nr/pppp1ppp/8/2b1p3/2B1P2q/2N5/PPPP1PPP/R1BQK1NR w KQkq - 4 4",
                dict(rings=["f2"], dots=["e2", "f3", "g3", "d4", "h3"])),
    "rr6-6": ("rnb1kb1r/pp1pqppp/5n2/1Np1p3/4P3/5N2/PPPPBPPP/R1BQ1RK1 w kq - 0 1", {}),
    "rr6-6-l": ("rnb1kb1r/pp1pqppp/5n2/1Np1p3/4P3/5N2/PPPPBPPP/R1BQ1RK1 w kq - 0 1",
                dict(arrows=[("b5", "c7")], rings=["e8", "a8"])),
    "rr6-7": ("8/8/8/8/7B/2N2k1P/3P4/4K2R w K - 0 1", {}),
    "rr6-7-l": ("8/8/8/8/7B/2N2k1P/3P4/5RK1 b - - 0 1", dict(arrows=[("f1", "f3")])),  # nach 0-0: Schach
    "rr6-8": (chess.STARTING_BOARD_FEN, {}),
    "rr6-8-l": ("rnb1kbnr/pppp1ppp/8/4p3/6Pq/5P2/PPPPP2P/RNBQKBNR w KQkq - 1 3", dict(arrows=[("d8", "h4")])),
}
P.update(RR)

STEPS = {chess.ROOK: [(1, 0), (-1, 0), (0, 1), (0, -1)], chess.BISHOP: [(1, 1), (1, -1), (-1, 1), (-1, -1)]}
STEPS[chess.QUEEN] = STEPS[chess.ROOK] + STEPS[chess.BISHOP]
JUMPS = {chess.KNIGHT: [(1, 2), (2, 1), (-1, 2), (-2, 1), (1, -2), (2, -1), (-1, -2), (-2, -1)],
         chess.KING: [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)]}


def sq_targets(sq, piece_type, occupied):
    """Squares a piece attacks; rays stop at the first occupied square (included). Coins count as occupied."""
    f, r = chess.square_file(sq), chess.square_rank(sq)
    out = []
    if piece_type in JUMPS:
        return [chess.square(f + df, r + dr) for df, dr in JUMPS[piece_type] if 0 <= f + df < 8 and 0 <= r + dr < 8]
    for df, dr in STEPS[piece_type]:
        x, y = f + df, r + dr
        while 0 <= x < 8 and 0 <= y < 8:
            t = chess.square(x, y)
            out.append(t)
            if t in occupied:
                break
            x, y = x + df, y + dr
    return out


def hit(b, color, target, coins=()):
    """Is `target` attacked by `color` (coins block like pieces)?"""
    occ = set(b.piece_map()) | {chess.parse_square(c) for c in coins}
    for sq, p in b.piece_map().items():
        if p.color != color:
            continue
        if p.piece_type == chess.PAWN:
            if target in chess.SquareSet(chess.BB_PAWN_ATTACKS[color][sq]):
                return True
        elif target in sq_targets(sq, p.piece_type, occ):
            return True
    return False


def landings(b, start, coins=()):
    """(square, safe, attacked enemy squares) for every landing of the piece on `start` (captures and coins
    included). Safe = no enemy piece attacks it afterwards."""
    frm = chess.parse_square(start)
    piece = b.piece_at(frm)
    occ = set(b.piece_map()) | {chess.parse_square(c) for c in coins}
    out = []
    for t in sq_targets(frm, piece.piece_type, occ):
        if b.piece_at(t) and b.color_at(t) == piece.color:
            continue
        b2 = b.copy()
        b2.remove_piece_at(frm)
        b2.set_piece_at(t, piece)
        left = [c for c in coins if chess.parse_square(c) != t]
        occ2 = set(b2.piece_map()) | {chess.parse_square(c) for c in left}
        enemies = names(x for x in sq_targets(t, piece.piece_type, occ2) if b2.color_at(x) == (not piece.color))
        out.append((chess.square_name(t), not hit(b2, not piece.color, t, left), enemies))
    return out


def safe_routes(b, start, goal):
    """Fewest moves from start to goal landing only on empty, unattacked squares (Schwarz zieht nicht), and every
    route of that length."""
    piece = b.piece_at(chess.parse_square(start))
    base = b.copy()
    base.remove_piece_at(chess.parse_square(start))
    frontier = [[start]]
    for length in range(1, 8):
        nxt = []
        for route in frontier:
            here = chess.parse_square(route[-1])
            occ = set(base.piece_map())
            for t in sq_targets(here, piece.piece_type, occ):
                name = chess.square_name(t)
                if base.piece_at(t) or name in route:
                    continue
                probe = base.copy()
                probe.set_piece_at(t, piece)
                if hit(probe, not piece.color, t):
                    continue
                nxt.append(route + [name])
        done = sorted(r for r in nxt if r[-1] == goal)
        if done:
            return length, done
        frontier = nxt
    return None, []


def route_ok(b, route):
    piece = b.piece_at(chess.parse_square(route[0]))
    base = b.copy()
    base.remove_piece_at(chess.parse_square(route[0]))
    for a, c in zip(route, route[1:]):
        if chess.parse_square(c) not in sq_targets(chess.parse_square(a), piece.piece_type, set(base.piece_map())):
            return False
        probe = base.copy()
        probe.set_piece_at(chess.parse_square(c), piece)
        if base.piece_at(chess.parse_square(c)) or hit(probe, not piece.color, chess.parse_square(c)):
            return False
    return True


def peaceful(fen):
    """No piece attacks another (Knobelstern: Türme, Läufer, Damen, Könige, Springer)."""
    b = board(fen)
    occ = set(b.piece_map())
    return all(not set(sq_targets(sq, p.piece_type, occ)) & occ for sq, p in b.piece_map().items())


def checks_of(b):
    return sorted(b.san(m) for m in b.legal_moves if b.gives_check(m))


def mates_of(b):
    return sorted(b.san(m) for m in mates_in_one(b))


# Bauern-Krieg: nur Bauern, kein Schlagen im Vorbeigehen. Gewonnen: Bauer auf der letzten Reihe, alle gegnerischen
# Bauern geschlagen, oder der Gegner ist am Zug und kann nicht ziehen („Blockiert verliert“, HARD RULE).
def pawn_war_moves(state, white_to_move):
    w, bl = state
    me, opp = (w, bl) if white_to_move else (bl, w)
    d, start = (1, 1) if white_to_move else (-1, 6)
    occ = w | bl
    out = []
    for f, r in me:
        if (f, r + d) not in occ:
            out.append(((f, r), (f, r + d)))
            if r == start and (f, r + 2 * d) not in occ:
                out.append(((f, r), (f, r + 2 * d)))
        for df in (-1, 1):
            if (f + df, r + d) in opp:
                out.append(((f, r), (f + df, r + d)))
    return out


def pawn_war_apply(state, white_to_move, move):
    w, bl = set(state[0]), set(state[1])
    me, opp = (w, bl) if white_to_move else (bl, w)
    me.discard(move[0])
    me.add(move[1])
    opp.discard(move[1])
    return frozenset(w), frozenset(bl)


_pawn_memo = {}


def pawn_war_wins(state, white_to_move):
    key = (state, white_to_move)
    if key not in _pawn_memo:
        _pawn_memo[key] = any(_pawn_war_winning(state, white_to_move, m)
                              for m in pawn_war_moves(state, white_to_move))
    return _pawn_memo[key]


def _pawn_war_winning(state, white_to_move, move):
    new = pawn_war_apply(state, white_to_move, move)
    if move[1][1] == (7 if white_to_move else 0) or not new[1 if white_to_move else 0]:
        return True
    return not pawn_war_wins(new, not white_to_move)


def pawn_war(fen):
    """Winning moves for White (square names) and Black's number of replies after each."""
    b = board(fen)
    sq = lambda s: (chess.square_file(s), chess.square_rank(s))
    state = (frozenset(sq(s) for s in b.pieces(chess.PAWN, chess.WHITE)),
             frozenset(sq(s) for s in b.pieces(chess.PAWN, chess.BLACK)))
    name = lambda t: chr(97 + t[0]) + str(t[1] + 1)
    wins = [m for m in pawn_war_moves(state, True) if _pawn_war_winning(state, True, m)]
    return [(name(a), name(c), len(pawn_war_moves(pawn_war_apply(state, True, (a, c)), False))) for a, c in wins]


def pawn_runs_through(fen):
    """Weiß zieht nur den Bauern: wird er eine Dame, bevor der schwarze König ihn schlägt?"""
    memo = {}

    def white(b):
        key = b.fen()
        if key in memo:
            return memo[key]
        memo[key] = False
        result = False
        if b.turn == chess.WHITE:
            for m in b.legal_moves:
                if b.piece_type_at(m.from_square) != chess.PAWN or (m.promotion and m.promotion != chess.QUEEN):
                    continue
                b.push(m)
                if m.promotion:
                    ok = not b.is_attacked_by(chess.BLACK, m.to_square) or b.is_attacked_by(chess.WHITE, m.to_square)
                else:
                    ok = white(b)
                b.pop()
                if ok:
                    result = True
                    break
        else:
            if b.pieces(chess.PAWN, chess.WHITE):
                result = True
                for m in b.legal_moves:
                    b.push(m)
                    ok = white(b)
                    b.pop()
                    if not ok:
                        result = False
                        break
        memo[key] = result
        return result

    return white(board(fen))


def check_taught(expect):
    """Keine Aufgabe braucht eine Regel, bevor sie im Kurs drankommt (Prüfung vom 16.12.2026).

    - Vor Treffen 4 (Springer) deckt oder bedroht kein Springer eine Figur: Wer die Gangart nicht kennt, sieht
      das nicht.
    - Vor Treffen 5 (Bauer) kann kein Bauer etwas schlagen, weder sofort noch als Antwort auf ein Schach oder
      ein Schlagen: Das schräge Schlagen lernen die Kinder erst dort.
    Betrifft Aufgaben (t1–t4) und Rätsel-Runden (rr1–rr4), auch die Lösungsbilder.
    """
    for key, (fen, _) in P.items():
        found = re.match(r"(?:t|rr)(\d)-", key)
        if not found:
            continue
        meeting = int(found.group(1))
        b = board(fen)
        if meeting < 4:
            for color in (chess.WHITE, chess.BLACK):
                for square in b.pieces(chess.KNIGHT, color):
                    hit = [chess.square_name(t) for t in b.attacks(square) if b.piece_at(t)]
                    expect(not hit, f"{key}: Springer {chess.square_name(square)} deckt/bedroht {hit} vor Treffen 4")
        if meeting < 5:
            for color in (chess.WHITE, chess.BLACK):
                for square in b.pieces(chess.PAWN, color):
                    hit = [chess.square_name(t) for t in b.attacks(square)
                           if b.piece_at(t) and b.piece_at(t).color != color]
                    expect(not hit, f"{key}: Bauer {chess.square_name(square)} kann {hit} schlagen vor Treffen 5")
            for move in list(b.legal_moves):
                if not (b.gives_check(move) or b.is_capture(move)):
                    continue
                after = b.copy()
                after.push(move)
                pawn_takes = [after.san(r) for r in after.legal_moves
                              if after.piece_type_at(r.from_square) == chess.PAWN and after.is_capture(r)]
                expect(not pawn_takes, f"{key}: nach {b.san(move)} schlägt ein Bauer ({pawn_takes}) vor Treffen 5")


def check_raetsel(expect, use_stockfish=True):
    sq = chess.parse_square
    B = lambda key: board(P[key][0])
    marks = lambda key: P[key][1]

    def only_type(square, hits, misses):
        out = []
        for t in (chess.QUEEN, chess.ROOK, chess.BISHOP, chess.KNIGHT, chess.KING):
            seen = sq_targets(sq(square), t, set())
            if all(sq(h) in seen for h in hits) and not any(sq(m) in seen for m in misses):
                out.append(t)
        return out

    # Geheimfiguren
    expect(only_type("d4", ["g7"], ["d7"]) == [chess.BISHOP] and only_type("d4", ["d7"], ["g7"]) == [chess.ROOK],
           "rr1-1 Geheimfigur")
    expect(only_type("e4", ["b7", "e8"], []) == [chess.QUEEN], "rr2-1 Geheimfigur")
    expect(only_type("d4", ["b5", "e6"], ["d7"]) == [chess.KNIGHT], "rr4-1 Geheimfigur")
    expect(B("rr4-1-l").piece_at(sq("d4")).piece_type == chess.KNIGHT, "rr4-1 Lösungsbild")

    # 1: Turm und Läufer
    coins = marks("rr1-2")["coins"]
    light = [c for c in coins if chess.BB_SQUARES[sq(c)] & chess.BB_LIGHT_SQUARES]
    expect(sorted(light) == sorted(marks("rr1-2-l")["crosses"]) and len(light) == 3, f"rr1-2 helle Münzen {light}")
    expect(chess.BB_SQUARES[sq("c1")] & chess.BB_DARK_SQUARES, "rr1-2 Läufer auf Dunkel")
    two = [(t, safe) for t, safe, en in landings(B("rr1-3"), "d8") if len(en) >= 2]
    expect(two == [("d5", True)], f"rr1-3 Turm-Doppelangriff {two}")
    two = sorted((t, safe) for t, safe, en in landings(B("rr1-4"), "c6") if len(en) >= 2)
    expect([t for t, safe in two if safe] == ["e4"] and ("d7", False) in two, f"rr1-4 Läufer {two}")
    b = B("rr1-5")
    length, routes = safe_routes(b, "f4", "a2")
    expect(length == 3 and ["f4", "f1", "a1", "a2"] in routes and ["f4", "f6", "a6", "a2"] in routes,
           f"rr1-5 Schleichweg {length}")
    expect(hit(b, chess.BLACK, sq("f2")) and hit(b, chess.BLACK, sq("a4")), "rr1-5 Fallen f2 und a4")
    b = B("rr1-6")
    land = landings(b, "a5")
    expect(hit(b, chess.BLACK, sq("a5")) and [t for t, safe, _ in land if safe] == ["b4"] and len(land) == 7,
           f"rr1-6 Rettung {land}")
    expect(sorted(t for t, safe, _ in land if not safe) == sorted(marks("rr1-6-l")["crosses"]), "rr1-6 Kreuze")
    b, coins = B("rr1-7"), marks("rr1-7")["coins"]
    grabs = [(t, safe) for start in ("c3", "f7") for t, safe, _ in landings(b, start, coins) if t in coins]
    expect(sorted(grabs) == [("b4", False), ("c7", False), ("e5", True), ("f6", False)], f"rr1-7 Steine {grabs}")
    expect(peaceful("1BBBBBB1/8/8/8/8/8/8/BBBBBBBB") and peaceful("7R/6R1/5R2/4R3/3R4/2R5/1R6/R7"), "rr1-8")

    # 2: Dame
    b = B("rr2-2")
    expect((17 - material(b, chess.BLACK), 17 - material(b, chess.WHITE)) == (12, 14), "rr2-2 Punkte")
    two = sorted((t, safe) for t, safe, en in landings(B("rr2-3"), "g2") if len(en) >= 2)
    expect([t for t, safe in two if safe] == ["e4"] and ("f1", False) in two, f"rr2-3 Dame {two}")
    b = B("rr2-4")
    land = landings(b, "d8")
    safe = [t for t, s, _ in land if s]

    def free_prey(t, enemies):
        b2 = board_with_piece(b, "d8", sq(t))
        return [x for x in enemies if not b2.attackers(chess.BLACK, sq(x))]
    expect(hit(b, chess.BLACK, sq("d8")) and len(safe) == 3 and
           [t for t, s, en in land if s and free_prey(t, en)] == ["h4"], f"rr2-4 Rettung {safe}")
    expect(("e8", False) in [(t, s) for t, s, _ in land] and ("d7", False) in [(t, s) for t, s, _ in land],
           "rr2-4 Fallen")
    b = B("rr2-5")
    length, routes = safe_routes(b, "h7", "a1")
    expect(length == 3 and ["h7", "b7", "b2", "a1"] in routes and ["h7", "d7", "d1", "a1"] in routes,
           f"rr2-5 Schleichweg {length} {len(routes)}")
    b = B("rr2-6")
    expect(names(b.attackers(chess.WHITE, sq("d5"))) == ["a8", "g2"] and defenders(b, "d5") == ["f7"],
           "rr2-6 Tausch")
    b = B("rr2-7")
    two = [(t, s, en) for t, s, en in landings(b, "g5") if len(en) >= 2]

    def all_free(t, en):
        b2 = board_with_piece(b, "g5", sq(t))
        return all(not b2.attackers(chess.BLACK, sq(x)) for x in en)
    expect([t for t, s, en in two if s and all_free(t, en)] == ["f5"], f"rr2-7 {two}")
    expect(any(t == "b5" and s and not all_free(t, en) for t, s, en in two), "rr2-7 b5: zwei beschützte Figuren")
    expect(peaceful(P["rr2-8-l"][0]) and len(board(P["rr2-8-l"][0]).pieces(chess.QUEEN, chess.WHITE)) == 8 and
           board(P["rr2-8-l"][0]).piece_at(sq("d1")), "rr2-8 acht Damen")

    # 3: König
    b = B("rr3-1")
    expect(b.is_check() and [b.san(m) for m in b.legal_moves] == ["Rxe4"], "rr3-1 Notausgang")
    expect(mates_of(B("rr3-2")) == ["Rc8#"], f"rr3-2 {mates_of(B('rr3-2'))}")
    b = B("rr3-3")
    kings = names(m.to_square for m in b.legal_moves if m.from_square == sq("e5"))
    expect(kings == ["e6", "f4", "f6"], f"rr3-3 Königsfelder {kings}")
    expect(sorted(marks("rr3-3-l")["crosses"]) == sorted(names(t for t in b.attacks(sq("e5")) if b.is_attacked_by(chess.BLACK, t))),
           "rr3-3 Kreuze")
    expect(checks_of(B("rr3-4")) == sorted(["Bc5+", "Qc5+", "Qa5+", "Rd7+", "Ra4+"]), f"rr3-4 {checks_of(B('rr3-4'))}")
    b = B("rr3-4")
    # Tester 16.12.2026: kein Schach darf eine Figur verschenken, sonst zweifeln die Kinder, ob es zählt.
    for m in [m for m in b.legal_moves if b.gives_check(m)]:
        b2 = b.copy()
        b2.push(m)
        expect(not any(b2.is_capture(r) for r in b2.legal_moves), f"rr3-4 {b.san(m)} verschenkt eine Figur")
    b.turn = chess.BLACK
    expect(not any(b.is_capture(r) for r in b.legal_moves), "rr3-4 Figur hängt schon")
    b.turn = chess.WHITE
    expect(all(not b.gives_check(b.parse_san(t)) for t in ("Qg7", "Qe3")), "rr3-4 Fallen Dg7 und De3")
    b = B("rr3-5")
    b1, b2 = b.copy(), b.copy()
    b1.push_san("Qg7#")
    b2.push_san("Qf6")
    expect(b1.is_checkmate() and b2.is_stalemate(), "rr3-5 Matt und Patt")
    expect(mates_of(B("rr3-6")) == sorted(["Qg8#", "Qh5#", "Qh1#"]), f"rr3-6 {mates_of(B('rr3-6'))}")
    b = B("rr3-7")
    b.push_san("Qe3+")
    expect(b.is_check() and sq("c1") in b.attacks(sq("e3")), "rr3-7 Schach und Angriff")
    expect(peaceful(P["rr3-8-l"][0]) and len(board(P["rr3-8-l"][0]).piece_map()) == 16, "rr3-8 16 Könige")

    # 4: Springer
    b = B("rr4-2")
    expect(checks_of(b) == ["Nb5+", "Nc6+"], f"rr4-2 Schachs {checks_of(b)}")
    land = {t: (s, en) for t, s, en in landings(b, "a7")}
    expect(land["c6"][0] and "b8" in land["c6"][1] and "b8" not in land["b5"][1], "rr4-2 Gabel")
    b = B("rr4-3")
    land = landings(b, "d5")
    expect(hit(b, chess.BLACK, sq("d5")) and [t for t, s, _ in land if s] == ["e3"] and len(land) == 8,
           f"rr4-3 {land}")
    b = B("rr4-4")
    flights = sq_targets(sq("d8"), chess.KNIGHT, set())
    cages = [t for t, s, _ in landings(b, "c4")
             if s and all(hit(board_with_piece(b, "c4", sq(t)), chess.WHITE, f) for f in flights)]
    expect(cages == ["c7"], f"rr4-4 Käfig {cages}")
    expect(sorted(marks("rr4-4-l")["crosses"]) == names(sq_targets(sq("d8"), chess.KNIGHT, set())), "rr4-4 Kreuze")
    walks = {sq("b1")}
    for _ in range(3):
        walks = {t for w in walks for t in sq_targets(w, chess.KNIGHT, set())}
    expect(sq("g5") in walks and sq("d5") not in walks and knight_distance("b1", "d5") == 2, "rr4-5 Farbwechsel")
    expect(route_ok(B("rr4-5"), ["b1", "d2", "f3", "g5"]), "rr4-5 Weg")
    b = B("rr4-6")
    expect(b.is_check() and [b.san(m) for m in b.legal_moves] == ["Nxa5"], "rr4-6 Notausgang")
    b = B("rr4-7")
    expect(mates_of(b) == ["Nf7#"] and {"Bxg7+", "Ng6+"} <= set(checks_of(b)), f"rr4-7 {mates_of(b)}")
    after = B("rr4-7")
    after.push_san("Ng6+")
    expect([after.san(m) for m in after.legal_moves] == ["Bxg6"], "rr4-7 Sg6+: nur der Läufer schlägt")
    expect(peaceful(P["rr4-8-l"][0]) and len(board(P["rr4-8-l"][0]).piece_map()) == 32 and
           all(chess.BB_SQUARES[s] & chess.BB_LIGHT_SQUARES for s in board(P["rr4-8-l"][0]).piece_map()),
           "rr4-8 32 Springer")

    # 5: Bauer
    b = B("rr5-1")
    forks = []
    for m in b.legal_moves:
        if b.piece_type_at(m.from_square) == chess.PAWN:
            b2 = b.copy()
            b2.push(m)
            hits = [t for t in b2.attacks(m.to_square) if b2.color_at(t) == chess.BLACK]
            if len(hits) >= 2:
                forks.append((b.san(m), b2.is_attacked_by(chess.BLACK, m.to_square)))
    expect(forks == [("d5", False)], f"rr5-1 Bauerngabel {forks}")
    expect(mates_of(B("rr5-2")) == ["d8=Q#", "d8=R#"], f"rr5-2 {mates_of(B('rr5-2'))}")
    b = B("rr5-3")
    caps = {}
    for m in b.legal_moves:
        if b.piece_type_at(m.from_square) == chess.PAWN and b.is_capture(m):
            b2 = b.copy()
            b2.push(m)
            caps[b.san(m)] = not b2.is_attacked_by(chess.BLACK, m.to_square)
    expect(caps == {"bxc4": False, "dxc4": False, "gxh4": True}, f"rr5-3 {caps}")
    expect(mates_of(B("rr5-4")) == ["d6#"], f"rr5-4 {mates_of(B('rr5-4'))}")
    expect(pawn_runs_through(P["rr5-5"][0]) and not pawn_runs_through("8/8/8/6k1/2P5/8/8/K7 w - - 0 1"),
           "rr5-5 Wettlauf: h5 zu spät, g5 holt ihn")
    expect(pawn_war(P["rr5-6"][0]) == [("d2", "e3", 0)], f"rr5-6 Bauern-Krieg {pawn_war(P['rr5-6'][0])}")
    expect(mates_of(B("rr5-7")) == ["f8=N#"], f"rr5-7 {mates_of(B('rr5-7'))}")
    expect([w[:2] for w in pawn_war(P["rr5-8"][0])] == [("b5", "b6")], f"rr5-8 {pawn_war(P['rr5-8'][0])}")

    # 6: Rochade und ganze Partie
    castles = lambda b: sorted(b.san(m) for m in b.legal_moves if b.is_castling(m))
    b = B("rr6-1")
    expect(castles(b) == ["O-O-O"] and b.is_attacked_by(chess.BLACK, sq("g1")), "rr6-1 Rochade")
    b = B("rr6-2")
    expect(castles(b) == ["O-O", "O-O-O"] and b.is_attacked_by(chess.BLACK, sq("b1")), "rr6-2 Rochade")
    expect(mates_of(B("rr6-4")) == ["Re8#"], f"rr6-4 {mates_of(B('rr6-4'))}")
    b = B("rr6-5")
    probe = b.copy()
    probe.push(chess.Move.null())
    expect(mates_of(probe) == ["Qxf2#"], "rr6-5 Drohung Dxf2#")
    for defence in ("Qe2", "Qf3", "g3", "d4", "Nh3"):
        probe = b.copy()
        probe.push_san(defence)
        expect(not mates_in_one(probe), f"rr6-5 nach {defence} trotzdem Matt")
    # Alle Züge, die das Matt verhindern. Kommt ein neuer dazu (Stellung geändert), muss die Lösung ihn nennen
    # oder bewusst weglassen (Bxf7+, Ke2, Qh5, Qg4: schlechter, die Lösung sagt „am Brett prüfen“).
    stops = set()
    for move in b.legal_moves:
        probe = b.copy()
        probe.push(move)
        if not mates_in_one(probe):
            stops.add(b.san(move))
    expect(stops == {"Qe2", "Qf3", "g3", "d4", "Nh3", "Bxf7+", "Ke2", "Qh5", "Qg4"}, f"rr6-5 Abwehrzüge {sorted(stops)}")
    b = B("rr6-6")
    expect(sorted(m for m in checks_of(b) if m.startswith("N")) == ["Nc7+", "Nd6+"], f"rr6-6 {checks_of(b)}")
    expect(mates_of(B("rr6-7")) == ["O-O#"], f"rr6-7 {mates_of(B('rr6-7'))}")
    after = B("rr6-7")
    after.push_san("O-O#")
    expect(after.board_fen() == B("rr6-7-l").board_fen(), "rr6-7 Lösungsbild = Stellung nach der Rochade")
    for line in (["f3", "e5", "g4", "Qh4#"], ["f4", "e6", "g4", "Qh4#"], ["f3", "e6", "g4", "Qh4#"]):
        g = chess.Board()
        for move in line:
            g.push_san(move)
        expect(g.is_checkmate(), f"rr6-8 {line}")
    g = chess.Board()
    for move in ["f3", "e5", "g4", "Qh4#"]:
        g.push_san(move)
    expect(g.board_fen() == board(P["rr6-8-l"][0]).board_fen(), "rr6-8 Lösungsbild")

    for key in RR:
        if " " in P[key][0] and len(board(P[key][0]).pieces(chess.KING, chess.WHITE)) == 1:
            expect(board(P[key][0]).is_valid(), f"{key}: ungültige Stellung")

    if use_stockfish and shutil.which("stockfish"):
        for key, want in (("rr3-7", "Qe3+"), ("rr4-2", "Nc6+"), ("rr6-3", "hxg4"), ("rr6-4", "Re8#"),
                          ("rr6-6", "Nc7+")):
            best, score = stockfish_best(P[key][0])
            expect(best == want, f"{key}: Stockfish spielt {best} ({score}), erwartet {want}")
        best, _ = stockfish_best(P["rr6-5"][0])
        expect(best in ("Qe2", "Qf3", "g3"), f"rr6-5: Stockfish spielt {best}")


if __name__ == "__main__":
    found = check()
    print("\n".join(found) if found else f"OK: {len(P)} Stellungen geprüft")
