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

# Overview on the German start page (iPad, landscape, 1640 x 1192): the card shows it up to 480 px wide, a click opens the large one.
for name in lektion minispiel raetsel gegner sticker eltern; do
  cwebp -quiet -q 82 -m 6 -sharp_yuv -resize 1400 0 "ueberblick-$name-de.png" -o "ueberblick-$name-de.webp"
  cwebp -quiet -q 82 -m 6 -sharp_yuv -resize 800 0 "ueberblick-$name-de.png" -o "ueberblick-$name-de-thumb.webp"
done

# German start page: lessons in the school section and the game review (iPad, landscape, 2360 x 1536).
for name in schule-prolog schule-laeufer schule-italienisch partieanalyse; do
  cwebp -quiet -q 82 -m 6 -sharp_yuv -resize 1400 0 "$name-de.png" -o "$name-de.webp"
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

echo "WebP images rebuilt."
