#!/usr/bin/env python3
"""Build the language pages of chessleo.de from index.html.

index.html is the only page to edit. It holds the German text plus all translations (the i18n
table in its script). This script writes

  en/index.html, es/index.html, fr/index.html, tr/index.html, zh/index.html, zh-hant/index.html

with the text already in that language (search engines see real text, not a JavaScript switch),
their own title, description, canonical link and Open Graph tags, and it fills the
SEO-LANG block (hreflang links, og:locale, JSON-LD) on every page, the German one included.
It also writes sitemap.xml, each address with the day its file last changed (from git).

  python3 tools/build_languages.py          build
  python3 tools/build_languages.py --check  exit 1 if a generated file is out of date

A GitHub Action runs it after every push to main, so forgetting it only costs a minute.
"""
import html
import json
import re
import subprocess
import sys
from datetime import date
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://chessleo.de"
LANGS = ["de", "en", "es", "fr", "tr", "zh", "zh-hant"]
HTML_LANG = {"de": "de", "en": "en", "es": "es", "fr": "fr", "tr": "tr", "zh": "zh-Hans", "zh-hant": "zh-Hant"}
OG_LOCALE = {"de": "de_DE", "en": "en_US", "es": "es_ES", "fr": "fr_FR", "tr": "tr_TR", "zh": "zh_CN", "zh-hant": "zh_TW"}
FLAG = {"de": "🇩🇪", "en": "🇬🇧", "es": "🇪🇸", "fr": "🇫🇷", "tr": "🇹🇷", "zh": "简", "zh-hant": "繁"}
CODE = {"zh-hant": "ZH"}  # menu code where it is not simply the language in capitals
MEDIA_LANG = {}  # gameplay video and poster per language (zh-hant has its own since 2026-11-25)
TITLE = {
    "en": "Learn Chess for Kids – ChessLeo, the Ad-Free Chess App",
    "es": "Ajedrez para niños – ChessLeo, la app sin anuncios",
    "fr": "Échecs pour enfants – ChessLeo, l’appli sans publicité",
    "tr": "Çocuklar için satranç – ChessLeo, reklamsız uygulama",
    "zh": "儿童学国际象棋 – ChessLeo，无广告的学棋 App",
    "zh-hant": "兒童西洋棋 App – ChessLeo，無廣告學國際象棋",
}
OG_TITLE = TITLE
DESCRIPTION_KEY = "meta_description"  # i18n text used as meta description of the language pages
APP_STORE_COUNTRY = {"de": "de", "en": "us", "es": "es", "fr": "fr", "tr": "tr", "zh": "sg", "zh-hant": "tw"}
APP_STORE_LANG_PARAM = {"tr": "tr", "zh": "zh"}
OFFERS = [("4.99", "EUR"), ("3.99", "USD")]
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
GENERATED_NOTE = "<!-- Generated from /index.html by tools/build_languages.py. Edit index.html, not this file. -->"


PRESS_URLS = {"de": "https://chessleo.de/presse.html", "en": "https://chessleo.de/en/press.html"}

# The 32-second trailer exists in all seven languages (Spanish, Turkish and Traditional Chinese on the start pages since
# 2026-12-31): its captions are part of the video. A language missing here loses every
# <!-- TRAILER:BEGIN --> … <!-- TRAILER:END --> block.
# Source: scripts/build_trailer.py in the app repo (YouTube master, re-encoded for the web at 1080p).
TRAILER_LANGS = ("de", "en", "es", "fr", "tr", "zh", "zh-hant")
# The button "Hear Coach Bird" (2026-12-31): only the languages whose lessons are recorded in the app. The others use the
# device's own voice and lose the <!-- VOICE:BEGIN --> … <!-- VOICE:END --> block. Files: assets/coach-voice-<lang>.mp3.
VOICE_LANGS = ("de", "en", "zh", "zh-hant")
TRAILER_BLOCKS = 2  # the button next to the App Store button and the video window
TRAILER = {
    "de": {
        "name": "ChessLeo Academy – Schach lernen für Kinder (Trailer)",
        "description": "Die werbefreie Schachschule für Kinder von 6 bis 10 in 32 Sekunden: Coach Vogel liest alles "
                       "vor, 5 Schulklassen, 29 Minispiele, 6.300+ Rätsel und Gegner, die mitwachsen.",
    },
    "en": {
        "name": "ChessLeo Academy – Learn Chess for Kids (Trailer)",
        "description": "The ad-free chess school for kids aged 6 to 10 in 32 seconds: Coach Bird reads it all aloud, "
                       "5 school grades, 29 mini-games, 6,300+ puzzles and opponents who grow with your child.",
    },
    "fr": {
        "name": "ChessLeo Academy – Apprendre les échecs pour les enfants (Bande-annonce)",
        "description": "L’école d’échecs sans publicité pour les enfants de 6 à 10 ans en 32 secondes : Coach Oiseau "
                       "lit tout à voix haute, 5 classes, 29 mini-jeux, 6 300+ énigmes et des adversaires à sa mesure.",
    },
    "zh": {
        "name": "ChessLeo Academy – 儿童学国际象棋（32 秒宣传片）",
        "description": "专为 6 至 10 岁儿童打造的无广告国际象棋小学：小鸟教练全程语音朗读，5 个进阶年级、29 款趣味小游戏、6,300+ 道战术谜题以及陪孩子一起成长的对弈伙伴。",
    },
    "es": {
        "name": "ChessLeo Academy – Ajedrez para niños (Tráiler)",
        "description": "La escuela de ajedrez sin anuncios para niños de 6 a 10 años en 32 segundos: el Entrenador Pájaro "
                       "lo lee todo en voz alta, 5 cursos, 29 minijuegos, más de 6.300 puzles y rivales que crecen "
                       "con tu hijo.",
        "uploaded": "2026-12-05T12:00:00+01:00",
    },
    "tr": {
        "name": "ChessLeo Academy – Çocuklar için satranç (Fragman)",
        "description": "6-10 yaş arası çocuklar için reklamsız satranç okulu 32 saniyede: Koç Kuş her şeyi sesli okur, "
                       "5 okul sınıfı, 29 mini oyun, 6.300'den fazla bulmaca ve çocuğunuzla büyüyen rakipler.",
        "uploaded": "2026-12-05T12:00:00+01:00",
    },
    "zh-hant": {
        "name": "ChessLeo Academy – 兒童學國際象棋（32 秒宣傳片）",
        "description": "專為 6 至 10 歲兒童打造的無廣告國際象棋小學：小鳥教練全程語音朗讀，5 個進階年級、29 款趣味小遊戲、6,300+ 道戰術謎題以及陪孩子一起成長的對弈夥伴。",
        "uploaded": "2026-12-05T12:00:00+01:00",
    },
}
TRAILER_UPLOAD_DATE = "2026-11-28T12:00:00+01:00"
TRAILER_DURATION = "PT32S"


# The school page /schach-ag-grundschule.html (German only, generated by tools/build_ag.py) is public since 2026-12.
GERMAN_ONLY_URLS = [
    f"{SITE}/schach-ag-grundschule.html",
    f"{SITE}/ratgeber/schach-ag-gruenden.html",
]

# Ratgeber pages (hand-written, German since 2026-12-06, English /en/guide/ since 2026-12-17; plan:
# docs/RATGEBER_PLAN.md in the app repository). Each pair links the other with hreflang.
GUIDE_PAIRS = [
    ("/ratgeber/", "/en/guide/"),
    ("/ratgeber/schachregeln-einfach-erklaert.html", "/en/guide/chess-rules-for-kids.html"),
    ("/ratgeber/schach-lernen-ab-welchem-alter.html", "/en/guide/what-age-can-kids-learn-chess.html"),
    ("/ratgeber/gute-schach-app-fuer-kinder.html", "/en/guide/good-chess-app-for-kids.html"),
    ("/ratgeber/schachraetsel-kinder.html", "/en/guide/chess-puzzles-for-kids.html"),
    ("/ratgeber/schachfiguren-poster.html", "/en/guide/chess-pieces-poster.html"),
]


def page_url(lang):
    return f"{SITE}/" if lang == "de" else f"{SITE}/{lang}/"


def read_i18n(page):
    match = re.search(r"^(\s*const i18n = )(\{.*\});$", page, flags=re.M)
    if not match:
        sys.exit("index.html: i18n table not found")
    return json.loads(match.group(2))


def plain(fragment):
    text = re.sub(r"<[^>]+>", "", fragment)
    return re.sub(r"\s+", " ", html.unescape(text)).strip()


class OutermostI18n(HTMLParser):
    """Finds the inner range of every data-i18n element that is not inside another one.

    The page's own script replaces innerHTML of all [data-i18n] elements in document order, so an
    element inside another data-i18n element never shows its own translation; we do the same.
    """

    def __init__(self, text):
        super().__init__(convert_charrefs=True)
        self.line_starts = [0]
        for match in re.finditer("\n", text):
            self.line_starts.append(match.end())
        self.stack = []  # [tag, inner_start, key or None, outermost]
        self.i18n_depth = 0
        self.ranges = []
        self.feed(text)
        self.close()

    def position(self):
        line, column = self.getpos()
        return self.line_starts[line - 1] + column

    def handle_starttag(self, tag, attrs):
        if tag in VOID:
            return
        key = dict(attrs).get("data-i18n")
        outermost = key is not None and self.i18n_depth == 0
        if key is not None:
            self.i18n_depth += 1
        self.stack.append([tag, self.position() + len(self.get_starttag_text()), key, outermost])

    def handle_endtag(self, tag):
        if not any(entry[0] == tag for entry in self.stack):
            return
        end = self.position()
        while self.stack:
            entry_tag, inner_start, key, outermost = self.stack.pop()
            if key is not None:
                self.i18n_depth -= 1
            if entry_tag == tag:
                if outermost:
                    self.ranges.append((inner_start, end, key))
                return


def translate_body(page, i18n, lang):
    ranges = OutermostI18n(page).ranges
    for start, end, key in sorted(ranges, reverse=True):
        value = (i18n.get(key) or {}).get(lang)
        if value:
            page = page[:start] + value + page[end:]
    return page, len(ranges)


# Attributes that carry text for screen readers. index.html marks them with the i18n key; the value there is German.
ATTRIBUTE_KEYS = {"data-i18n-alt": "alt", "data-i18n-aria-label": "aria-label"}


def translate_attributes(page, i18n, lang):
    """Fills alt and aria-label of every element marked data-i18n-alt / data-i18n-aria-label (plain text)."""
    def fill(match):
        tag = match.group(0)
        for source, target in ATTRIBUTE_KEYS.items():
            key = re.search(source + r'="([^"]+)"', tag)
            if not key:
                continue
            value = (i18n.get(key.group(1)) or {}).get(lang)
            if not value:
                sys.exit(f"index.html: no {lang} text for {key.group(1)}")
            tag, count = re.subn(r'(\s' + target + r'=")[^"]*(")',
                                 lambda m: m.group(1) + html.escape(value, quote=True) + m.group(2), tag, count=1)
            if count != 1:
                sys.exit(f"index.html: {source}=\"{key.group(1)}\" without {target}")
        return tag

    return re.sub(r'<[a-z][^>]*\sdata-i18n-(?:alt|aria-label)="[^"]*"[^>]*>', fill, page)


def app_store_url(lang):
    country = APP_STORE_COUNTRY[lang]
    l_param = APP_STORE_LANG_PARAM.get(lang)
    suffix = f"?l={l_param}" if l_param else ""
    return f"https://apps.apple.com/{country}/app/id6814943166{suffix}"


def seo_block(lang, description):
    lines = ["  <!-- SEO-LANG:BEGIN (generated by tools/build_languages.py, do not edit by hand) -->"]
    for other in LANGS:
        lines.append(f'  <link rel="alternate" hreflang="{HTML_LANG[other]}" href="{page_url(other)}">')
    lines.append(f'  <link rel="alternate" hreflang="x-default" href="{page_url("en")}">')
    lines.append(f'  <meta property="og:locale" content="{OG_LOCALE[lang]}">')
    for other in LANGS:
        if other != lang:
            lines.append(f'  <meta property="og:locale:alternate" content="{OG_LOCALE[other]}">')
    data = {
        "@context": "https://schema.org",
        "@type": "SoftwareApplication",
        "name": "ChessLeo Academy",
        "url": page_url(lang),
        "inLanguage": HTML_LANG[lang],
        "description": description,
        "applicationCategory": "EducationalApplication",
        "operatingSystem": "iOS, iPadOS, macOS",
        "image": f"{SITE}/assets/logo-artistic-square.jpg",
        "logo": f"{SITE}/assets/logo-artistic-square.jpg",
        "installUrl": app_store_url(lang),
        "author": {"@type": "Person", "name": "Tobias Schudy"},
        "publisher": {
            "@type": "Organization",
            "name": "ChessLeo Academy",
            "url": f"{SITE}/",
            "logo": {
                "@type": "ImageObject",
                "url": f"{SITE}/assets/logo-artistic-square.jpg",
                "width": 1024,
                "height": 1024,
            },
            # Offizieller Kanal (2026-11-28): Damit Suchmaschinen ihn der App zuordnen, nicht einem fremden „chessleo“-Video.
            "sameAs": ["https://www.youtube.com/@ChessLeoAcademy"],
        },
        "offers": [{"@type": "Offer", "price": price, "priceCurrency": currency} for price, currency in OFFERS],
    }
    blocks = [data]
    if lang in TRAILER_LANGS:
        blocks.append({
            "@context": "https://schema.org",
            "@type": "VideoObject",
            "name": TRAILER[lang]["name"],
            "description": TRAILER[lang]["description"],
            "inLanguage": HTML_LANG[lang],
            "thumbnailUrl": f"{SITE}/assets/trailer-thumbnail-{lang}.webp",
            "contentUrl": f"{SITE}/assets/trailer-{lang}.mp4",
            "uploadDate": TRAILER[lang].get("uploaded", TRAILER_UPLOAD_DATE),
            "duration": TRAILER_DURATION,
        })
    for block in blocks:
        ld = json.dumps(block, ensure_ascii=False, indent=2).replace("</", "<\\/")
        lines.append('  <script type="application/ld+json">')
        lines.extend("  " + line for line in ld.split("\n"))
        lines.append("  </script>")
    lines.append("  <!-- SEO-LANG:END -->")
    return "\n".join(lines) + "\n"


def replace_once(page, pattern, replacement, what):
    new, count = re.subn(pattern, lambda m: replacement(m) if callable(replacement) else replacement, page,
                         count=1, flags=re.S)
    if count != 1:
        sys.exit(f"index.html: {what} not found")
    return new


def set_meta(page, attribute, name, value):
    return replace_once(page, r'(<meta ' + attribute + r'="' + re.escape(name) + r'" content=")[^"]*(")',
                        lambda m: m.group(1) + html.escape(value, quote=True) + m.group(2), f"meta {name}")


def build_page(source, i18n, lang, root_description):
    description = root_description if lang == "de" else plain(i18n[DESCRIPTION_KEY][lang])
    page = replace_once(source, r"  <!-- SEO-LANG:BEGIN.*?<!-- SEO-LANG:END -->\n",
                        seo_block(lang, description), "SEO-LANG block")
    if lang == "de":
        return page, 0

    page = replace_once(page, r"<!DOCTYPE html>\n", lambda m: m.group(0) + GENERATED_NOTE + "\n", "doctype")
    page = replace_once(page, r'<html lang="de" data-page-lang="de"',
                        f'<html lang="{HTML_LANG[lang]}" data-page-lang="{lang}"', "html tag")
    page = replace_once(page, r"<title>.*?</title>", f"<title>{html.escape(TITLE[lang], quote=False)}</title>", "title")
    page = set_meta(page, "name", "description", description)
    page = set_meta(page, "property", "og:title", OG_TITLE[lang])
    page = set_meta(page, "property", "og:description", description)
    page = set_meta(page, "property", "og:url", page_url(lang))
    page = set_meta(page, "name", "twitter:title", OG_TITLE[lang])
    page = set_meta(page, "name", "twitter:description", description)
    page = replace_once(page, r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{page_url(lang)}">',
                        "canonical")

    # Parts that only exist in German, e.g. the link to the school page.
    page = re.sub(r"[ \t]*<!-- DE-ONLY:BEGIN -->.*?<!-- DE-ONLY:END -->\n", "", page, flags=re.S)
    # Parts for other languages only (the English guide, the poster PDF of each language). In index.html they sit in a
    # comment, so the German page never shows them: "<!-- ONLY:en,fr" on its own line, the HTML, then "ONLY:END -->".
    # The HTML must not contain a comment of its own. Texts with a data-i18n key are translated below, others are not.
    page = re.sub(r"[ \t]*<!-- ONLY:([a-z,-]+)\n(.*?)\n[ \t]*ONLY:END -->\n",
                  lambda m: m.group(2) + "\n" if lang in m.group(1).split(",") else "", page, flags=re.S)
    if "ONLY:" in page.replace("DE-ONLY", ""):
        sys.exit(f"index.html: an ONLY block was not recognised ({lang})")
    if lang not in TRAILER_LANGS:
        page, removed = re.subn(r"[ \t]*<!-- TRAILER:BEGIN -->.*?<!-- TRAILER:END -->\n", "", page, flags=re.S)
        if removed != TRAILER_BLOCKS:
            sys.exit(f"index.html: {removed} TRAILER blocks found, expected {TRAILER_BLOCKS}")
    if lang not in VOICE_LANGS:
        page, removed = re.subn(r"[ \t]*<!-- VOICE:BEGIN -->.*?<!-- VOICE:END -->\n", "", page, flags=re.S)
        if removed != 1:
            sys.exit(f"index.html: {removed} VOICE blocks found, expected 1")
    page, count = translate_body(page, i18n, lang)
    page = translate_attributes(page, i18n, lang)

    # Screenshots and media that exist per language.
    def localize_media(match):
        tag = match.group(0)
        if ('id="heroMockupImg"' in tag or 'id="diplomaMockupImg"' in tag or "data-screen-base=" in tag or
            'id="gameplayVideo"' in tag or 'id="gameplayVideoSource"' in tag or 'id="gameplayFallbackImg"' in tag or
            'id="trailerVideo"' in tag or 'id="trailerSource"' in tag):
            gameplay = 'id="gameplay' in tag
            suffix = MEDIA_LANG.get(lang, lang) if gameplay else lang
            tag = tag.replace("-de.webp", f"-{suffix}.webp").replace("-de.mp4", f"-{suffix}.mp4")
        if 'class="store-badge-img"' in tag:
            # Apple's badge has another width in every language; the attributes keep the page from jumping.
            svg = (ROOT / "assets" / "appstore" / f"badge-{lang}.svg").read_text(encoding="utf-8")
            width, height = map(float, re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', svg).groups())
            tag = tag.replace("badge-de.svg", f"badge-{lang}.svg")
            tag = re.sub(r'width="\d+" height="56"', f'width="{round(width / height * 56)}" height="56"', tag)
        return tag

    page = re.sub(r"<(img|video|source)\b[^>]*>", localize_media, page)
    # App pictures of the overview, the chess school and the game analysis: same name, one file per language. Not only in
    # <img>: the overview buttons name their large picture in data-large.
    page = re.sub(r"(/assets/(?:ueberblick-[a-z]+|schule-[a-z]+|partieanalyse))-de\b", rf"\g<1>-{lang}", page)

    page = page.replace("/assets/coach-voice-de.mp3", f"/assets/coach-voice-{lang}.mp3")

    # The press page exists in German and English only; every other language links the English one.
    if lang != "de":
        page = page.replace('href="/presse.html"', 'href="/en/press.html"')

    # Localize App Store links to the storefront matching the language page.
    store_country = APP_STORE_COUNTRY[lang]
    store_l = APP_STORE_LANG_PARAM.get(lang)
    l_suffix = f"&amp;l={store_l}" if store_l else ""
    page = re.sub(
        r'https://apps\.apple\.com/de/app/apple-store/id6814943166\?([^"]*)',
        lambda m: f"https://apps.apple.com/{store_country}/app/apple-store/id6814943166?{m.group(1)}{l_suffix}",
        page,
    )

    # Language menu shows this page's language without waiting for the script.
    page = replace_once(page, r'(id="langCurrentFlag">)[^<]*(<)', lambda m: m.group(1) + FLAG[lang] + m.group(2),
                        "menu flag")
    page = replace_once(page, r'(id="langCurrentCode">)[^<]*(<)', lambda m: m.group(1) + CODE.get(lang, lang.upper()) + m.group(2),
                        "menu code")
    page = page.replace('class="lang-dropdown-item active" data-lang="de"', 'class="lang-dropdown-item" data-lang="de"')
    page = replace_once(page, r'class="lang-dropdown-item" data-lang="' + lang + '"',
                        f'class="lang-dropdown-item active" data-lang="{lang}"', "menu item")
    return page, count


def git(*args):
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True, check=True).stdout.strip()


def last_change(url, changed):
    """The day the page behind this address last changed, for <lastmod>. Google only trusts the value while it is true,
    so it comes from git: today for a file with uncommitted changes, else the day of its last commit."""
    path = url.removeprefix(SITE).lstrip("/")
    if not path or path.endswith("/"):
        path += "index.html"
    if path in changed or git("status", "--porcelain", "--", path):
        return date.today().isoformat()
    return git("log", "-1", "--format=%as", "--", path)


def sitemap(changed):
    """`changed`: files this run rewrites, relative to the repository."""
    if git("rev-parse", "--is-shallow-repository") == "true":
        sys.exit("sitemap.xml needs the full git history for <lastmod> (GitHub Action: fetch-depth: 0)")
    lines = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for lang in LANGS:
        lines.append("  <url>")
        lines.append(f"    <loc>{page_url(lang)}</loc>")
        lines.append(f"    <lastmod>{last_change(page_url(lang), changed)}</lastmod>")
        for other in LANGS:
            lines.append(f'    <xhtml:link rel="alternate" hreflang="{HTML_LANG[other]}" href="{page_url(other)}"/>')
        lines.append(f'    <xhtml:link rel="alternate" hreflang="x-default" href="{page_url("en")}"/>')
        lines.append("  </url>")
    # Press pages: German and English only, hand-written (not built from index.html).
    for url in PRESS_URLS.values():
        lines.append("  <url>")
        lines.append(f"    <loc>{url}</loc>")
        lines.append(f"    <lastmod>{last_change(url, changed)}</lastmod>")
        for other, other_url in PRESS_URLS.items():
            lines.append(f'    <xhtml:link rel="alternate" hreflang="{other}" href="{other_url}"/>')
        lines.append(f'    <xhtml:link rel="alternate" hreflang="x-default" href="{PRESS_URLS["en"]}"/>')
        lines.append("  </url>")
    # Ratgeber / guide: German and English.
    for de, en in GUIDE_PAIRS:
        for url in (de, en):
            lines += ["  <url>", f"    <loc>{SITE}{url}</loc>",
                      f"    <lastmod>{last_change(url, changed)}</lastmod>",
                      f'    <xhtml:link rel="alternate" hreflang="de" href="{SITE}{de}"/>',
                      f'    <xhtml:link rel="alternate" hreflang="en" href="{SITE}{en}"/>',
                      f'    <xhtml:link rel="alternate" hreflang="x-default" href="{SITE}{en}"/>',
                      "  </url>"]
    # German only.
    for url in GERMAN_ONLY_URLS:
        lines += ["  <url>", f"    <loc>{url}</loc>",
                  f"    <lastmod>{last_change(url, changed)}</lastmod>", "  </url>"]
    lines.append("</urlset>")
    return "\n".join(lines) + "\n"


def main():
    check = "--check" in sys.argv[1:]
    source_path = ROOT / "index.html"
    source = source_path.read_text(encoding="utf-8")
    i18n = read_i18n(source)
    match = re.search(r'<meta name="description" content="([^"]*)"', source)
    root_description = html.unescape(match.group(1))

    outputs = {source_path: build_page(source, i18n, "de", root_description)[0]}
    for lang in LANGS[1:]:
        page, count = build_page(outputs[source_path], i18n, lang, root_description)
        outputs[ROOT / lang / "index.html"] = page
        print(f"{lang}: {count} translated text blocks")
    changed = {path.relative_to(ROOT).as_posix() for path, content in outputs.items()
               if not path.exists() or path.read_text(encoding="utf-8") != content}
    outputs[ROOT / "sitemap.xml"] = sitemap(changed)

    stale = []
    for path, content in outputs.items():
        old = path.read_text(encoding="utf-8") if path.exists() else None
        if old != content:
            stale.append(path.relative_to(ROOT).as_posix())
            if not check:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(content, encoding="utf-8")
    if check and stale:
        print("out of date:", ", ".join(stale))
        sys.exit(1)
    print("updated:" if stale else "up to date", ", ".join(stale))


if __name__ == "__main__":
    main()
