#!/usr/bin/env python3
"""Sets the number of mini-games everywhere on the website (start page, press pages, guides, factsheets).

The app counts its Arena games in DailyArenaGame (28 up to version 1.0.11, 29 from 1.0.12 on). The number may only go
live once the app version that has the games is in the App Store.

Usage: python3 tools/set_game_count.py 29           replace the current number in all source files
       python3 tools/set_game_count.py 29 --check   exit 1 if a source file states another number

Afterwards: python3 tools/build_languages.py, then tools/build_presskits.py with the app repo's venv (the kits contain
the factsheets).
"""

import re
import sys
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent
FILES = ["index.html", "presse.html", "en/press.html", "ratgeber/gute-schach-app-fuer-kinder.html",
         "en/guide/good-chess-app-for-kids.html", "tools/build_languages.py", *(
             f"assets/ChessLeo_Factsheet_{name}.txt" for name in ("Presse", "EN", "FR", "ES", "TR", "ZH", "ZH-Hant"))]
# The number stands right before the word, sometimes with one adjective in between.
WORD = (r"(?:(?:eğlenceli|dinámicos|abwechslungsreiche) )?"
        r"(?:mini-?games|minispiele|minijuegos|mini-jeux|mini oyun)|款(?:趣味)?(?:小游戏|小遊戲)")
PATTERN = re.compile(rf"(?<![\d.,])(\d\d)(?=\s(?:{WORD}))", re.IGNORECASE)


def main():
    if len(sys.argv) < 2 or not sys.argv[1].isdigit():
        sys.exit(__doc__)
    wanted, check, wrong = sys.argv[1], "--check" in sys.argv, 0
    for name in FILES:
        path = SITE / name
        text = path.read_bytes().decode("utf-8")   # bytes: keeps the byte order mark and the line ends
        found = PATTERN.findall(text)
        if not found:
            sys.exit(f"{name}: no number of mini-games found, has the wording changed?")
        stale = sum(number != wanted for number in found)
        wrong += stale
        if stale and not check:
            path.write_bytes(PATTERN.sub(wanted, text).encode("utf-8"))
        print(f"{name}: {len(found)} places, {stale} {'to change' if check else 'changed'}")
    sys.exit(1 if check and wrong else 0)


if __name__ == "__main__":
    main()
