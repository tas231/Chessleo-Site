#!/bin/sh
# Builds the WebP images the pages load from the PNG/JPG originals in assets/.
# Run it after replacing or adding a screenshot, then commit the .webp files too.
# Needs cwebp (brew install webp). The originals stay in assets/ as the source.
set -eu
cd "$(dirname "$0")/../assets"

# Screenshots: full size, they fill the mockup frames on retina screens.
for base in screen-zaubertisch screen-design-edel screen-design-bunt screen-school-prolog \
            screen-school-bishop screen-school-italian screen-diplom screen-elo; do
  for lang in de en es fr tr zh zh-hant; do
    cwebp -quiet -q 82 -m 6 -sharp_yuv "$base-$lang.png" -o "$base-$lang.webp"
  done
done
cwebp -quiet -q 82 -m 6 -sharp_yuv screen-freeplay.png -o screen-freeplay.webp
# Gift cards on the start pages (Christmas in every language, Lunar New Year in Chinese, Ramazan Bayrami in Turkish):
# shown 150 px wide (84 px on phones), a tablet screenshot in portrait.
for name in xmas-zaubertisch-de xmas-zaubertisch-en xmas-zaubertisch-es xmas-zaubertisch-fr xmas-zaubertisch-tr \
            xmas-zaubertisch-zh xmas-zaubertisch-zh-hant cny-zaubertisch-zh cny-zaubertisch-zh-hant bayram-zaubertisch-tr; do
  cwebp -quiet -q 82 -m 6 -sharp_yuv -resize 450 0 "$name.jpg" -o "$name.webp"
done

# Start pages: six overview cards (iPad, landscape, 1640 x 1192; shown up to 480 px wide, a click opens the large one),
# three lessons and the game analysis (iPad, landscape, 2360 x 1536). Only the German originals are in the repository; those
# of the other languages (about 80 MB) are in the app folder, RawAssets/Advertisement/Website-Bilder. To rebuild one,
# copy its PNG to assets/ first; a missing PNG leaves the WebP as it is.
for lang in de en es fr tr zh zh-hant; do
  for name in lektion minispiel raetsel gegner sticker eltern; do
    [ -f "ueberblick-$name-$lang.png" ] || continue
    cwebp -quiet -q 82 -m 6 -sharp_yuv -resize 1400 0 "ueberblick-$name-$lang.png" -o "ueberblick-$name-$lang.webp"
    cwebp -quiet -q 82 -m 6 -sharp_yuv -resize 800 0 "ueberblick-$name-$lang.png" -o "ueberblick-$name-$lang-thumb.webp"
  done
  for name in schule-prolog schule-laeufer schule-italienisch partieanalyse; do
    [ -f "$name-$lang.png" ] || continue
    cwebp -quiet -q 82 -m 6 -sharp_yuv -resize 1400 0 "$name-$lang.png" -o "$name-$lang.webp"
  done
done

# Logo is shown 148 px wide, contact badge 92 px, avatars 96 px: three times that is enough for every screen.
cwebp -quiet -q 85 -m 6 -alpha_q 90 -resize 444 0 logo-artistic-transparent.png -o logo-artistic-transparent.webp
cwebp -quiet -q 85 -m 6 -alpha_q 90 -resize 276 0 logo-print-dark.png -o logo-print-dark.webp
for name in avatar_max avatar_lina avatar_theo avatar_titan; do
  cwebp -quiet -q 82 -m 6 -resize 288 0 "$name.jpg" -o "$name.webp"
done
for name in pieces-kawaii pieces-asia pieces-fantasy; do
  cwebp -quiet -q 82 -m 6 "$name.jpg" -o "$name.webp"
done

# Press page previews (presse.html, en/press.html): small WebP copies, the download buttons keep the originals.
for name in coach-vogel-freigestellt leo-freigestellt lina-freigestellt; do
  cwebp -quiet -q 85 -m 6 -alpha_q 90 -resize 0 570 "$name.png" -o "$name-preview.webp"
done
cwebp -quiet -q 85 -m 6 -resize 330 0 app-icon.png -o app-icon-preview.webp
cwebp -quiet -q 80 -m 6 -resize 1200 0 universal-family-banner.jpg -o universal-family-banner-preview.webp
cwebp -quiet -q 80 -m 6 -resize 1200 0 chessleo-key-visual.jpg -o chessleo-key-visual-preview.webp

# Devices section (#geraete, German only so far): Apple's own frames with real app screens, on a transparent background. The PNG
# originals are only in the app folder, RawAssets/Advertisement/Website-Bilder/2027-01-02_geraete/website; copy one here to
# rebuild it. Three pictures have a smaller copy for phones.
for entry in "mac 1876 1000" "ipad 1280 860" "duo-buch 2100 1050" "iphone 510" "duo-zu 500" "duo-offen 1000" "analyse 1808 1100"; do
  set -- $entry
  [ -f "geraete-$1-de.png" ] || continue
  cwebp -quiet -q 86 -alpha_q 100 -m 6 -sharp_yuv -resize "$2" 0 "geraete-$1-de.png" -o "geraete-$1-de.webp"
  [ -n "${3:-}" ] || continue
  cwebp -quiet -q 86 -alpha_q 100 -m 6 -sharp_yuv -resize "$3" 0 "geraete-$1-de.png" -o "geraete-$1-de-klein.webp"
done

# Empty iPad frame that lies over the German gameplay video (geraete-spiel-de.mp4), and the video's poster.
[ -f geraete-ipad-rahmen.png ] && cwebp -quiet -q 90 -alpha_q 100 -m 6 -sharp_yuv -resize 1808 0 geraete-ipad-rahmen.png -o geraete-ipad-rahmen.webp
[ -f geraete-spiel-de.png ] && cwebp -quiet -q 84 -m 6 -sharp_yuv geraete-spiel-de.png -o geraete-spiel-de.webp

echo "WebP images rebuilt."
