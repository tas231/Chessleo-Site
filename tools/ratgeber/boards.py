"""Brettbilder aus FEN mit dem eigenen Figurensatz „Klassisch“ (App: piece_classic_*)."""
from pathlib import Path

import chess
from PIL import Image, ImageDraw

PIECES = Path(__file__).resolve().parents[3] / "ChessLeo" / "ChessLeo" / "Assets.xcassets"
NAMES = {chess.KING: "king", chess.QUEEN: "queen", chess.ROOK: "rook",
         chess.BISHOP: "bishop", chess.KNIGHT: "knight", chess.PAWN: "pawn"}
LIGHT = (240, 230, 210)
DARK = (190, 160, 120)
_cache = {}


def piece_image(piece, size):
    key = (piece.piece_type, piece.color, size)
    if key not in _cache:
        colour = "white" if piece.color == chess.WHITE else "black"
        path = PIECES / f"piece_classic_{colour}_{NAMES[piece.piece_type]}.imageset" / \
            f"piece_classic_{colour}_{NAMES[piece.piece_type]}.png"
        _cache[key] = Image.open(path).convert("RGBA").resize((size, size), Image.LANCZOS)
    return _cache[key]


def render(fen, square=120, dots=(), rings=(), crosses=()):
    """Board picture from White's side. dots: target squares (names), rings: capture squares, crosses: forbidden squares."""
    board = chess.Board(fen) if " " in fen else chess.Board(fen + " w - - 0 1")
    img = Image.new("RGB", (8 * square, 8 * square), LIGHT)
    draw = ImageDraw.Draw(img)
    for sq in chess.SQUARES:
        x, y = chess.square_file(sq) * square, (7 - chess.square_rank(sq)) * square
        if (chess.square_file(sq) + chess.square_rank(sq)) % 2 == 0:
            draw.rectangle([x, y, x + square - 1, y + square - 1], fill=DARK)
    for sq, piece in board.piece_map().items():
        x, y = chess.square_file(sq) * square, (7 - chess.square_rank(sq)) * square
        img.paste(pi := piece_image(piece, square), (x, y), pi)
    for name in dots:
        sq = chess.parse_square(name)
        cx, cy = (chess.square_file(sq) + 0.5) * square, (7.5 - chess.square_rank(sq)) * square
        r = square * 0.16
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(30, 110, 60))
    for name in rings:
        sq = chess.parse_square(name)
        x, y = chess.square_file(sq) * square, (7 - chess.square_rank(sq)) * square
        w = max(4, square // 14)
        draw.ellipse([x + w, y + w, x + square - w, y + square - w], outline=(190, 40, 40), width=w)
    for name in crosses:
        sq = chess.parse_square(name)
        x, y = chess.square_file(sq) * square, (7 - chess.square_rank(sq)) * square
        m, w = square * 0.3, max(4, square // 14)
        draw.line([x + m, y + m, x + square - m, y + square - m], fill=(190, 40, 40), width=w)
        draw.line([x + square - m, y + m, x + m, y + square - m], fill=(190, 40, 40), width=w)
    return img
