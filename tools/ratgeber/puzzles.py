"""Matt-in-1-Rätsel für das Rätselheft (docs/RATGEBER_PLAN.md, P1/P2).

Jede Aufgabe: Stufe, FEN, erwarteter Zug (SAN, englisch), Name des Mattbilds, Erklärung in Worten,
dazu name_en/text_en für das englische Heft (Namen wie in der App: Back-Rank Mate, Smothered Mate, …).
check_puzzles() prüft mit python-chess: gültige Stellung, genau EIN Mattzug (Umwandlung in Dame oder Turm
auf dasselbe Feld zählt als ein Zug), und es ist der erwartete.
"""
import chess

PUZZLES = [
    # Stufe 1 – leicht
    dict(level=1, fen="6k1/5ppp/8/8/8/8/5PPP/R5K1 w - - 0 1", move="Ra8#", name="Grundreihenmatt",
         text="Der Turm zieht nach a8 und gibt Schach. Die eigenen Bauern f7, g7 und h7 versperren dem König den Weg nach vorn.",
         name_en="Back-Rank Mate",
         text_en="The rook moves to a8 and gives check. Black’s own pawns on f7, g7 and h7 block the king’s way forward."),
    dict(level=1, fen="4k3/8/4K3/8/8/8/8/R7 w - - 0 1", move="Ra8#", name="Turm und König",
         text="Der Turm gibt auf der 8. Reihe Schach. Der weiße König auf e6 bewacht d7, e7 und f7.",
         name_en="Rook and King",
         text_en="The rook gives check on the 8th rank. The white king on e6 guards d7, e7 and f7."),
    dict(level=1, fen="4k3/R7/8/8/8/8/8/2K4R w - - 0 1", move="Rh8#", name="Treppenmatt",
         text="Der Turm auf a7 sperrt die 7. Reihe, der andere Turm setzt auf h8 matt.",
         name_en="Staircase Mate",
         text_en="The rook on a7 closes off the 7th rank, and the other rook gives mate on h8."),
    dict(level=1, fen="7k/8/6K1/8/8/8/8/3Q4 w - - 0 1", move="Qd8#", name="Dame und König",
         text="Die Dame gibt auf der 8. Reihe Schach. Der weiße König auf g6 bewacht g7 und h7.",
         name_en="Queen and King",
         text_en="The queen gives check on the 8th rank. The white king on g6 guards g7 and h7."),
    dict(level=1, fen="7k/R7/8/8/8/8/8/2Q3K1 w - - 0 1", move="Qc8#", name="Dame und Turm",
         text="Der Turm auf a7 sperrt die 7. Reihe, die Dame setzt auf c8 matt.",
         name_en="Queen and Rook",
         text_en="The rook on a7 closes off the 7th rank, and the queen gives mate on c8."),
    dict(level=1, fen="7k/7p/8/8/8/8/8/2B3RK w - - 0 1", move="Bb2#", name="Läufer und Turm",
         text="Der Läufer gibt auf der langen Diagonale Schach. Der Turm auf g1 bewacht g7 und g8, auf h7 steht der eigene Bauer.",
         name_en="Bishop and Rook",
         text_en="The bishop gives check on the long diagonal. The rook on g1 guards g7 and g8, and Black’s own pawn stands on h7."),
    dict(level=1, fen="5rk1/5pp1/8/6N1/8/3Q4/5PPP/6K1 w - - 0 1", move="Qh7#", name="Dame und Springer",
         text="Die Dame zieht nach h7. Der Springer auf g5 beschützt sie, und auf f8 steht der eigene Turm.",
         name_en="Queen and Knight",
         text_en="The queen moves to h7. The knight on g5 protects her, and Black’s own rook stands on f8."),
    dict(level=1, fen="5rk1/5ppp/8/7Q/8/3B4/5PPP/6K1 w - - 0 1", move="Qxh7#", name="Dame und Läufer",
         text="Die Dame schlägt den Bauern h7. Der Läufer auf d3 beschützt sie, darum kann der König sie nicht schlagen.",
         name_en="Queen and Bishop",
         text_en="The queen captures the pawn on h7. The bishop on d3 protects her, so the king cannot capture her."),
    dict(level=1, fen="5rk1/5p1p/5P1Q/8/8/8/5PPP/6K1 w - - 0 1", move="Qg7#", name="Dame-Kuss",
         text="Die Dame zieht direkt vor den König nach g7. Der Bauer auf f6 beschützt sie.",
         name_en="Kiss of Death",
         text_en="The queen moves right in front of the king, to g7. The pawn on f6 protects her."),
    dict(level=1, fen="r1bqkb1r/pppp1ppp/2n2n2/4p2Q/2B1P3/8/PPPP1PPP/RNB1K1NR w KQkq - 4 4", move="Qxf7#", name="Schäfermatt",
         text="Die Dame schlägt auf f7, der Läufer auf c4 beschützt sie. Gegen dieses frühe Matt muss man am Anfang aufpassen.",
         name_en="Scholar’s Mate",
         text_en="The queen captures on f7, and the bishop on c4 protects her. Watch out for this early mate at the start of a game."),
    dict(level=1, fen="3r2k1/5ppp/8/8/8/8/5PPP/6K1 b - - 0 1", move="Rd1#", name="Grundreihenmatt für Schwarz",
         text="Diesmal trifft es Weiß: Der Turm zieht nach d1, die weißen Bauern versperren dem König die Flucht.",
         name_en="Back-Rank Mate for Black",
         text_en="This time White is caught: the rook moves to d1, and White’s own pawns block the king’s escape."),
    dict(level=1, fen="rnbqkbnr/pppp1ppp/8/4p3/6P1/5P2/PPPPP2P/RNBQKBNR b KQkq g3 0 2", move="Qh4#", name="Narrenmatt",
         text="Das schnellste Matt im Schach: Weiß hat die Bauern f und g gezogen. Jetzt gibt die Dame von h4 Schach, und nichts kann mehr dazwischen.",
         name_en="Fool’s Mate",
         text_en="The fastest mate in chess: White has moved the f- and g-pawns. Now the queen gives check from h4, and nothing can block it."),
    # Stufe 2 – knifflig
    dict(level=2, fen="6rk/6pp/8/4N3/8/8/8/6K1 w - - 0 1", move="Nf7#", name="Ersticktes Matt",
         text="Der Springer springt nach f7. Der König ist von seinem eigenen Turm und seinen Bauern eingesperrt.",
         name_en="Smothered Mate",
         text_en="The knight jumps to f7. The king is shut in by its own rook and pawns."),
    dict(level=2, fen="7k/R7/5N2/8/8/8/8/6K1 w - - 0 1", move="Rh7#", name="Turm und Springer",
         text="Der Turm zieht nach h7. Der Springer auf f6 beschützt ihn und bewacht g8.",
         name_en="Rook and Knight",
         text_en="The rook moves to h7. The knight on f6 protects it and guards g8."),
    dict(level=2, fen="8/4N1pk/8/8/8/3R4/6PP/6K1 w - - 0 1", move="Rh3#", name="Anastasias Matt",
         text="Der Turm gibt auf der h-Linie Schach. Der Springer auf e7 bewacht g6 und g8, auf g7 steht der eigene Bauer.",
         name_en="Anastasia’s Mate",
         text_en="The rook gives check on the h-file. The knight on e7 guards g6 and g8, and Black’s own pawn stands on g7."),
    dict(level=2, fen="6rk/6pp/8/8/8/3B3R/6PP/6K1 w - - 0 1", move="Rxh7#", name="Matt durch Schlagen",
         text="Der Turm schlägt den Bauern h7. Der Läufer auf d3 beschützt ihn, und auf g8 steht der eigene Turm.",
         name_en="Mate by Capture",
         text_en="The rook captures the pawn on h7. The bishop on d3 protects it, and Black’s own rook stands on g8."),
    dict(level=2, fen="2kr4/p2p1ppp/8/8/5B2/8/4BPPP/6K1 w - - 0 1", move="Ba6#", name="Zwei Läufer",
         text="Der Läufer gibt von a6 Schach. Der andere Läufer bewacht b8 und c7, auf d7 und d8 stehen schwarze Figuren.",
         name_en="Two Bishops",
         text_en="The bishop gives check from a6. The other bishop guards b8 and c7, and black pieces stand on d7 and d8."),
    dict(level=2, fen="3rkr2/pp4pp/8/8/8/1Q6/5PPP/6K1 w - - 0 1", move="Qe6#", name="Epaulettenmatt",
         text="Die Dame gibt von e6 Schach. Die beiden Türme stehen dem König links und rechts im Weg.",
         name_en="Epaulette Mate",
         text_en="The queen gives check from e6. The two rooks block the king on the left and on the right."),
    dict(level=2, fen="6rk/7p/8/4R3/8/8/1B6/7K w - - 0 1", move="Re8#", name="Abzugsschach",
         text="Der Turm zieht weg, und der Läufer auf b2 gibt Schach. Gleichzeitig hält der Turm auf e8 den schwarzen Turm fest: Der darf nicht nach g7 dazwischen.",
         name_en="Discovered Check",
         text_en="The rook moves away, and the bishop on b2 gives check. At the same time the rook on e8 pins the black rook, so it may not block on g7."),
    dict(level=2, fen="7k/P7/6K1/8/8/8/8/8 w - - 0 1", move="a8=Q#", name="Umwandlung",
         text="Der Bauer zieht nach a8 und wird zur Dame (ein Turm geht auch). Der weiße König bewacht g7 und h7.",
         name_en="Promotion",
         text_en="The pawn moves to a8 and becomes a queen (a rook works too). The white king guards g7 and h7."),
    dict(level=2, fen="8/8/6pp/7k/5K2/8/5BP1/8 w - - 0 1", move="g4#", name="Der Bauer setzt matt",
         text="Der Bauer zieht zwei Felder nach g4 und gibt Schach. Der König auf f4 bewacht g4 und g5, der Läufer auf f2 bewacht h4.",
         name_en="The Pawn Gives Mate",
         text_en="The pawn moves two squares to g4 and gives check. The king on f4 guards g4 and g5, and the bishop on f2 guards h4."),
    dict(level=2, fen="rn1q1bnr/ppp1kB1p/3p2p1/4N3/4P3/2N5/PPPP1PPP/R1BbK2R w KQ - 1 7", move="Nd5#", name="Seekadettenmatt",
         text="Der Springer springt nach d5. Läufer und Springer bewachen alle Fluchtfelder. Weiß hat dafür sogar die Dame hergegeben.",
         name_en="Légal’s Mate",
         text_en="The knight jumps to d5. The bishop and the knights guard every escape square. White even gave up the queen for this."),
    dict(level=2, fen="6k1/5ppp/8/8/6n1/8/6PP/6RK b - - 0 1", move="Nf2#", name="Ersticktes Matt für Schwarz",
         text="Der Springer springt nach f2. Der weiße König ist von seinem Turm und seinen Bauern eingesperrt.",
         name_en="Smothered Mate for Black",
         text_en="The knight jumps to f2. The white king is shut in by its own rook and pawns."),
    dict(level=2, fen="6k1/5ppp/2q5/8/8/6Pb/5P1P/5RK1 b - - 0 1", move="Qg2#", name="Dame-Kuss für Schwarz",
         text="Die Dame zieht nach g2, der Läufer auf h3 beschützt sie.",
         name_en="Kiss of Death for Black",
         text_en="The queen moves to g2, and the bishop on h3 protects her."),
]


def mating_moves(board):
    """All moves that mate, grouped by (from, to) so that a8=Q# and a8=R# count once."""
    groups = {}
    for move in board.legal_moves:
        board.push(move)
        mate = board.is_checkmate()
        board.pop()
        if mate:
            groups.setdefault((move.from_square, move.to_square), []).append(board.san(move))
    return groups


def check_puzzles(puzzles=PUZZLES):
    problems = []
    for number, puzzle in enumerate(puzzles, 1):
        board = chess.Board(puzzle["fen"])
        if not board.is_valid():
            problems.append(f"{number}: invalid position {board.status()!r}")
            continue
        if board.is_check():
            problems.append(f"{number}: side to move is already in check")
        groups = mating_moves(board)
        expected = board.parse_san(puzzle["move"])
        if len(groups) != 1 or (expected.from_square, expected.to_square) not in groups:
            problems.append(f"{number}: mates {list(groups.values())}, expected {puzzle['move']}")
    return problems


if __name__ == "__main__":
    for number, puzzle in enumerate(PUZZLES, 1):
        board = chess.Board(puzzle["fen"])
        groups = mating_moves(board) if board.is_valid() else {}
        print(number, puzzle["move"], "->", [m for ms in groups.values() for m in ms], "" if board.is_valid() else board.status())
    problems = check_puzzles()
    print("\n".join(problems) if problems else f"OK: {len(PUZZLES)} puzzles, each with exactly one mating move")
