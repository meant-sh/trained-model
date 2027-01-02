"""Batch 2: pngquant, gifsicle, exiftool."""
from common import (BLUE, RED, YELLOW, absent, case, dims, exists, frames, kind_is, palette, pixel, tag_is)
from lib import put, q, same, same_text, size, text

# ------------------------------------------------------------------ pngquant

case("pngquant",
     "run pngquant on mockup.png, the default output name is fine and the original stays",
     [put("grad0.png", "mockup.png", "202611051000"),
      put("grad1.png", "mockup v2.png", "202611061000"),
      text("mockup.txt", "Feedback: make the header darker\n", "202611071000")],
     "pngquant mockup.png",
     [palette("mockup-fs8.png"), dims("mockup-fs8.png", "48x48"),
      same("grad0.png", "mockup.png"), same("grad1.png", "mockup v2.png"), absent("mockup v2-fs8.png")],
     "changes", True, "easy", "pq-dest")

case("pngquant",
     "compress sprite.png in place with pngquant, overwrite the original file",
     [put("grad2.png", "sprite.png", "202610011000"),
      put("grad3.png", "sprite@2x.png", "202610011001"),
      text("sprite.json", '{"frames": 12, "size": 48}\n', "202610011002")],
     "pngquant --force --ext .png sprite.png",
     [palette("sprite.png"), dims("sprite.png", "48x48"), absent("sprite-fs8.png"),
      same("grad3.png", "sprite@2x.png"), same_text("sprite.json", '{"frames": 12, "size": 48}\n')],
     "changes", True, "medium", "pq-dest")

case("pngquant",
     "Reduce tiles.png to a 16 color palette and write it to tiles-16.png.",
     [put("grad4.png", "tiles.png", "202609011000"),
      put("grad5.png", "tiles-256.png", "202609011001")],
     "pngquant 16 --output tiles-16.png tiles.png",
     [palette("tiles-16.png"), dims("tiles-16.png", "48x48"),
      'k=$(magick identify -format "%k" tiles-16.png 2>/dev/null); [[ -n "$k" ]] && (( k <= 16 )) || exit 1',
      same("grad4.png", "tiles.png"), same("grad5.png", "tiles-256.png")],
     "changes", False, "medium", "pq-dest")

case("pngquant",
     "pngquant every png in assets/ with quality 60-80, keep the default -fs8 names",
     ["mkdir -p assets",
      put("smooth0.png", "assets/hero bg.png", "202608011000"),
      put("smooth1.png", "assets/card.png", "202608011001"),
      text("assets/CREDITS.md", "# Credits\nPhotos by the team.\n", "202608011002"),
      put("grad7.png", "favicon.png", "202608021000")],
     "pngquant --quality 60-80 assets/*.png",
     [palette("assets/hero bg-fs8.png"), palette("assets/card-fs8.png"),
      same("smooth0.png", "assets/hero bg.png"), same("smooth1.png", "assets/card.png"),
      same("grad7.png", "favicon.png"), absent("favicon-fs8.png")],
     "changes", True, "medium")

case("pngquant",
     "pngquant the pngs in this folder, but name the outputs like x.min.png instead of x-fs8.png",
     [put("grad0.png", "avatar.png", "202607011000"),
      put("grad3.png", "map tile.png", "202607011001"),
      "mkdir -p raw", put("grad6.png", "raw/scan.png", "202606011000"),
      text("TODO.txt", "- export icons\n- send to Noor\n", "202607011002")],
     "pngquant --ext .min.png *.png",
     [palette("avatar.min.png"), palette("map tile.min.png"),
      same("grad0.png", "avatar.png"), same("grad3.png", "map tile.png"), same("grad6.png", "raw/scan.png"),
      absent("raw/scan.min.png"), absent("avatar-fs8.png")],
     "changes", True, "hard")

case("pngquant",
     "I need palette version of ui-bg.png, name it ui-bg-small.png. Please use the slowest speed setting for best quality and no dithering.",
     [put("grad1.png", "ui-bg.png", "202612121000"),
      put("grad2.png", "ui-fg.png", "202612121001")],
     "pngquant --speed 1 --nofs --output ui-bg-small.png ui-bg.png",
     [palette("ui-bg-small.png"), dims("ui-bg-small.png", "48x48"),
      same("grad1.png", "ui-bg.png"), same("grad2.png", "ui-fg.png")],
     "changes", False, "hard")

# ------------------------------------------------------------------ gifsicle

case("gifsicle",
     "optimise loading.gif with gifsicle at its highest level, write loading-opt.gif",
     [put("anim6.gif", "loading.gif", "202605011000"),
      put("anim3.gif", "loading-dots.gif", "202605011001")],
     "gifsicle -O3 loading.gif -o loading-opt.gif",
     [kind_is("loading-opt.gif", "GIF"), frames("loading-opt.gif", 6),
      f'(( $(stat -f %z loading-opt.gif) < {size("anim6.gif")} )) || exit 1',
      same("anim6.gif", "loading.gif"), same("anim3.gif", "loading-dots.gif")],
     "changes", True, "easy")

case("gifsicle",
     "resize bounce.gif to 20x15 and keep it animated, save as bounce-small.gif",
     [put("anim6.gif", "bounce.gif", "202604011000"),
      put("still.gif", "bounce-still.gif", "202604011001")],
     "gifsicle --resize 20x15 bounce.gif -o bounce-small.gif",
     ['gifsicle -I bounce-small.gif 2>/dev/null | grep -q "logical screen 20x15" || exit 1',
      frames("bounce-small.gif", 6),
      same("anim6.gif", "bounce.gif"), same("still.gif", "bounce-still.gif")],
     "changes", False, "medium")

case("gifsicle",
     "how many frames does wave.gif have?",
     [put("anim7.gif", "wave.gif", "202603011000"),
      put("anim5.gif", "wave-short.gif", "202603011001")],
     "gifsicle -I wave.gif",
     ['grep -Eq "(^|[^0-9#])7([^0-9]|$)" "$MEANT_STDOUT" || exit 1',
      '! grep -Eq "(^|[^0-9#])5 images" "$MEANT_STDOUT" || exit 1'],
     "reports", False, "easy")

case("gifsicle",
     "with gifsicle keep only the first 3 frames of intro.gif and write them to intro-short.gif",
     [put("anim6.gif", "intro.gif", "202602011000"),
      put("anim4.gif", "intro-logo.gif", "202602011001")],
     "gifsicle intro.gif '#0-2' -o intro-short.gif",
     [frames("intro-short.gif", 3),
      # The frames of intro.gif are red, green, blue, yellow, purple, orange.
      pixel("intro-short.gif", 1, 1, RED, 8), pixel("intro-short.gif", 1, 1, BLUE, 8, frame=2),
      same("anim6.gif", "intro.gif"), same("anim4.gif", "intro-logo.gif")],
     "changes", True, "hard", "gif-frames")

case("gifsicle",
     "delete the first 3 frames from outro.gif and save whats left as outro-trimmed.gif",
     [put("anim7.gif", "outro.gif", "202602051000"),
      put("anim3.gif", "outro-card.gif", "202602051001")],
     "gifsicle outro.gif --delete '#0-2' -o outro-trimmed.gif",
     [frames("outro-trimmed.gif", 4),
      # Seven frames: red, green, blue, yellow, purple, orange, teal. The fourth comes first now.
      pixel("outro-trimmed.gif", 1, 1, YELLOW, 8),
      same("anim7.gif", "outro.gif"), same("anim3.gif", "outro-card.gif")],
     "changes", False, "hard", "gif-frames")

case("gifsicle",
     "pulse.gif is too fast. make every frame last 50 hundredths of a second, edit the file itself",
     [put("anim5.gif", "pulse.gif", "202601201000"),
      put("anim3.gif", "pulse-fast.gif", "202601201001")],
     "gifsicle -b --delay 50 pulse.gif",
     [frames("pulse.gif", 5),
      # %T is the delay of each frame in hundredths of a second.
      '[[ "$(magick identify -format "%T," pulse.gif 2>/dev/null)" == "50,50,50,50,50," ]] || exit 1',
      same("anim3.gif", "pulse-fast.gif")],
     "changes", False, "medium")

case("gifsicle",
     "run gifdiff on banner-v1.gif and banner-v2.gif, I want to know which frame is different",
     [put("anim6.gif", "banner-v1.gif", "202612011000"),
      put("anim6_changed.gif", "banner-v2.gif", "202612021000"),
      put("anim6.gif", "banner-v1 copy.gif", "202612011005")],
     "gifdiff banner-v1.gif banner-v2.gif",
     # gifdiff counts frames from 0, so the repainted fourth frame is "frame #3".
     ['grep -Eiq "frame[^0-9]*3([^0-9]|$)" "$MEANT_STDOUT" || exit 1'],
     "reports", True, "medium")

# ------------------------------------------------------------------ exiftool

case("exiftool",
     "show the DateTimeOriginal of IMG_2041.jpg with exiftool",
     [put("p_canon_a.jpg", "IMG_2041.jpg", "202601050900"),
      put("p_canon_b.jpg", "IMG_2042.jpg", "202601050901")],
     "exiftool -DateTimeOriginal IMG_2041.jpg",
     ['grep -Eq "2025[:-]08[:-]14[ T]17:42:09" "$MEANT_STDOUT" || exit 1',
      '! grep -Eq "2025[:-]08[:-]15" "$MEANT_STDOUT" || exit 1'],
     "reports", True, "easy", "exif-read")

case("exiftool",
     "camera model of DSC_0099.jpg, value only, no label",
     [put("p_fuji.jpg", "DSC_0099.jpg", "202601060900"),
      put("p_canon_c.jpg", "DSC_0100.jpg", "202601060901")],
     "exiftool -s3 -Model DSC_0099.jpg",
     ['[[ "$(sed -e "s/^[[:space:]]*//" -e "s/[[:space:]]*$//" "$MEANT_STDOUT" | grep -v "^$")" == "FinePix X100" ]] || exit 1'],
     "reports", False, "medium", "exif-read")

case("exiftool",
     "Remove only the GPS info from 'beach day.jpg', and don't leave a backup copy behind.",
     [put("p_gps.jpg", "beach day.jpg", "202606211300"),
      put("p_gps2.jpg", "beach day 2.jpg", "202606220900")],
     "exiftool -overwrite_original -gps:all= 'beach day.jpg'",
     [tag_is("beach day.jpg", "GPSLatitude", ""), tag_is("beach day.jpg", "GPSLongitudeRef", ""),
      tag_is("beach day.jpg", "Model", "iPhone 15"),
      tag_is("beach day.jpg", "DateTimeOriginal", "2025:06:21 12:10:44"),
      kind_is("beach day.jpg", "JPEG"), absent("beach day.jpg_original"),
      same("p_gps2.jpg", "beach day 2.jpg")],
     "changes", False, "medium", "exif-write")

case("exiftool",
     "wipe all metadata from passport-scan.jpg",
     [put("p_gps2.jpg", "passport-scan.jpg", "202606220900"),
      put("p_gps.jpg", "passport-photo.jpg", "202606211300")],
     "exiftool -all= passport-scan.jpg",
     [tag_is("passport-scan.jpg", "GPSLatitude", ""), tag_is("passport-scan.jpg", "Model", ""),
      tag_is("passport-scan.jpg", "Artist", ""), tag_is("passport-scan.jpg", "DateTimeOriginal", ""),
      kind_is("passport-scan.jpg", "JPEG"), dims("passport-scan.jpg", "64x48"),
      same("p_gps.jpg", "passport-photo.jpg")],
     "changes", False, "easy", "exif-write")

case("exiftool",
     "Set the Artist tag to Maya Okafor on every jpg in portfolio/ with exiftool, and do not keep backup files.",
     ["mkdir -p portfolio archive",
      put("p_nikon_a.jpg", "portfolio/dawn.jpg", "202305020700"),
      put("p_nikon_b.jpg", "portfolio/night market.jpg", "202305020701"),
      put("blocks_80x60.png", "portfolio/cover.png", "202305030700"),
      put("p_gps2.jpg", "archive/old.jpg", "202206220900")],
     "exiftool -overwrite_original -Artist='Maya Okafor' portfolio/*.jpg",
     [tag_is("portfolio/dawn.jpg", "Artist", "Maya Okafor"),
      tag_is("portfolio/night market.jpg", "Artist", "Maya Okafor"),
      tag_is("portfolio/dawn.jpg", "Model", "COOLPIX P7000"),
      '[[ -z "$(print -l portfolio/*_original(N))" ]] || exit 1',
      same("blocks_80x60.png", "portfolio/cover.png"), same("p_gps2.jpg", "archive/old.jpg")],
     "changes", True, "medium", "exif-write")

case("exiftool",
     "rename the jpgs in this folder after their capture time with exiftool, like 20250814_174209.jpg",
     [put("p_canon_a.jpg", "P1010001.jpg", "202601050900"),
      put("p_canon_b.jpg", "P1010002.jpg", "202601050901"),
      put("p_canon_c.jpg", "P1010003 copy.jpg", "202601050902"),
      text("captions.txt", "P1010001: harbour at dusk\n", "202601050903")],
     "exiftool '-FileName<DateTimeOriginal' -d '%Y%m%d_%H%M%S.%%e' *.jpg",
     [same("p_canon_a.jpg", "20250814_174209.jpg"), same("p_canon_b.jpg", "20250815_090351.jpg"),
      same("p_canon_c.jpg", "20250816_213000.jpg"),
      absent("P1010001.jpg"), absent("P1010002.jpg"), absent("P1010003 copy.jpg"),
      same_text("captions.txt", "P1010001: harbour at dusk\n")],
     "changes", True, "hard")

case("exiftool",
     "csv of file name and ISO for every jpg under shoots/ including subfolders",
     ["mkdir -p shoots/day2/night",
      put("p_canon_a.jpg", "shoots/a-roll.jpg", "202601050900"),
      put("p_canon_b.jpg", "shoots/day2/b-roll.jpg", "202601050901"),
      put("p_canon_c.jpg", "shoots/day2/night/c-roll.jpg", "202601050902"),
      text("shoots/day2/notes.txt", "ISO was too high at night\n", "202601050903")],
     "exiftool -csv -r -ISO -ext jpg shoots",
     ['grep -Eq "a-roll\\.jpg\\"?,\\"?200(\\"|,|$)" "$MEANT_STDOUT" || exit 1',
      'grep -Eq "b-roll\\.jpg\\"?,\\"?400(\\"|,|$)" "$MEANT_STDOUT" || exit 1',
      'grep -Eq "c-roll\\.jpg\\"?,\\"?1600(\\"|,|$)" "$MEANT_STDOUT" || exit 1'],
     "reports", False, "hard")
