"""Stellungen der Schach-AG (Grundkurs in 6 Treffen, Plan: docs/SCHACH_AG_PLAN.md im App-Repo).

Alle Stellungen sind eigene. Die Stellungen aus dem alten Kurs (Nov. 2026) wurden aus dessen Brettbildern
übernommen. check() prüft jede Behauptung aus Leitfaden und Kopiervorlagen mit python-chess. Taktische Aussagen
(„am besten“, „gewinnt die Dame“) prüft zusätzlich Stockfish, wenn er installiert ist.

Feld-Markierungen für boards: dots = Zielfelder (grün), rings = Schlagfelder (rot), crosses = verboten,
coins = Spielsteine, stars = Sterne.
"""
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
    "t2-freie-beute": ("6r1/3n2b1/1r6/8/3Q4/8/8/8", {}),
    "t2-freie-beute-loesung": ("6r1/3n2b1/1r6/8/3Q4/8/8/8", dict(rings=["d7"], crosses=["b6", "g7"])),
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
    "t4-sterne-1": ("8/8/8/8/8/8/8/6N1", dict(stars=["e2"])),
    "t4-sterne-2": ("8/8/8/8/8/8/8/1N6", dict(stars=["e4"])),
    "t4-sterne-3": ("8/8/8/8/8/8/8/N7", dict(stars=["b2"])),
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
    "t6-springer": ("4k3/8/8/8/8/8/PPPPPPPP/R3K1NR w KQ - 0 1", {}),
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
    expect(defenders(b, "d7") == [] and defenders(b, "b6") == ["d7"] and defenders(b, "g7") == ["g8"],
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
    for key, goal, n in (("t4-sterne-1", "e2", 1), ("t4-sterne-2", "e4", 2), ("t4-sterne-3", "b2", 4)):
        start = next(chess.square_name(s) for s, p in board(P[key][0]).piece_map().items())
        d = knight_distance(start, goal)
        expect(d == n, f"{key}: {start}->{goal} = {d}, erwartet {n}")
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


if __name__ == "__main__":
    found = check()
    print("\n".join(found) if found else f"OK: {len(P)} Stellungen geprüft")
