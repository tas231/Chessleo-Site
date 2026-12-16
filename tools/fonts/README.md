# Build fonts

Used only by `tools/build_ratgeber.py` for the Chinese posters (the PDF embeds just the characters it needs).
The website never loads these files. The TTF files are not in git (30 MB); the licence texts are.

| File | Source | Licence |
|---|---|---|
| `NotoSansSC-wght.ttf` | https://github.com/google/fonts/blob/main/ofl/notosanssc/NotoSansSC%5Bwght%5D.ttf | SIL OFL 1.1, `OFL-NotoSansSC.txt` |
| `NotoSansTC-wght.ttf` | https://github.com/google/fonts/blob/main/ofl/notosanstc/NotoSansTC%5Bwght%5D.ttf | SIL OFL 1.1, `OFL-NotoSansTC.txt` |

Downloaded 2026-12-17 (17,772,300 and 11,941,968 bytes). Never use a macOS system font such as PingFang in a PDF:
the build checks every PDF and stops if it embeds anything but Outfit or Noto Sans SC/TC.
