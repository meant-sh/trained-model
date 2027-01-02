"""Batch 1: ffmpeg, imagemagick, webp."""
from common import (BLUE, GREEN, ORANGE, PURPLE, RED, TEAL, YELLOW, absent, case, dims, duration_between,
                    exists, kind_is, pixel, probe_a, probe_v)
from lib import put, q, same, same_text, text

# ------------------------------------------------------------------ ffmpeg

NOTES = "Call notes\n- ask about the budget\n- send the recording to Priya\n"

case("ffmpeg",
     "use ffmpeg to pull the audio track out of interview.mp4 into interview.m4a, no re-encoding",
     [put("v3s.mp4", "interview.mp4", "202611031410"),
      put("a2s.m4a", "intro.m4a", "202611011200"),
      text("interview.txt", NOTES, "202611031500")],
     "ffmpeg -i interview.mp4 -vn -c:a copy interview.m4a",
     [exists("interview.m4a"),
      f'[[ "{probe_a("interview.m4a", "codec_name")}" == aac ]] || exit 1',
      f'[[ -z "{probe_v("interview.m4a", "codec_name")}" ]] || exit 1',
      duration_between("interview.m4a", 2.7, 3.3),
      same("v3s.mp4", "interview.mp4"), same("a2s.m4a", "intro.m4a"), same_text("interview.txt", NOTES)],
     "changes", True, "easy", "ff-streams")

case("ffmpeg",
     "can I get just the sound from 'town hall.mov' as an mp3, same name?",
     [put("v3s.mov", "town hall.mov", "202610201900"),
      text("town hall agenda.txt", "1. Road works\n2. Library hours\n", "202610191000"),
      "mkdir -p exports", put("a2s.m4a", "exports/town hall.m4a", "202610211000")],
     "ffmpeg -i 'town hall.mov' -vn 'town hall.mp3'",
     [exists("town hall.mp3"),
      f'[[ "{probe_a("town hall.mp3", "codec_name")}" == mp3 ]] || exit 1',
      f'[[ -z "{probe_v("town hall.mp3", "codec_name")}" ]] || exit 1',
      duration_between("town hall.mp3", 2.7, 3.4),
      same("v3s.mov", "town hall.mov"), same("a2s.m4a", "exports/town hall.m4a")],
     "changes", False, "easy", "ff-streams")

case("ffmpeg",
     "Drop the audio from promo.mp4 but leave the video stream exactly as it is, and write the result to promo-silent.mp4.",
     [put("v3s.mp4", "promo.mp4", "202609121100"),
      put("v2s_noaudio.mp4", "promo-teaser.mp4", "202609121130"),
      text("promo-script.txt", "Scene 1: sunrise over the harbour\n", "202609101000")],
     "ffmpeg -i promo.mp4 -an -c:v copy promo-silent.mp4",
     [exists("promo-silent.mp4"),
      f'[[ -z "{probe_a("promo-silent.mp4", "codec_name")}" ]] || exit 1',
      f'[[ "{probe_v("promo-silent.mp4", "codec_name")}" == h264 ]] || exit 1',
      f'[[ "{probe_v("promo-silent.mp4", "width")}" == 64 ]] || exit 1',
      duration_between("promo-silent.mp4", 2.7, 3.3),
      same("v3s.mp4", "promo.mp4"), same("v2s_noaudio.mp4", "promo-teaser.mp4")],
     "changes", False, "medium", "ff-streams")

case("ffmpeg",
     "ffmpeg: demo.mp4 from second 1 to second 3 -> demo-cut.mp4",
     [put("v4s_noaudio.mp4", "demo.mp4", "202612011000"),
      put("v2s_noaudio.mp4", "demo-old.mp4", "202611011000"),
      text("demo-cut.txt", "cut list: 1-3\n", "202612011005")],
     "ffmpeg -i demo.mp4 -ss 1 -to 3 demo-cut.mp4",
     [exists("demo-cut.mp4"),
      f'[[ -n "{probe_v("demo-cut.mp4", "codec_name")}" ]] || exit 1',
      duration_between("demo-cut.mp4", 1.7, 2.3),
      same("v4s_noaudio.mp4", "demo.mp4"), same("v2s_noaudio.mp4", "demo-old.mp4")],
     "changes", True, "medium")

case("ffmpeg",
     "shrink screencast.mp4 to 48 pixels wide and keep the aspect ratio, save it as screencast-small.mp4",
     [put("v4s_noaudio.mp4", "screencast.mp4", "202612051530"),
      put("blocks_120x80.png", "screencast-thumb.png", "202612051531"),
      "mkdir -p small", text("small/README.txt", "old exports, do not delete\n", "202601010000")],
     "ffmpeg -i screencast.mp4 -vf scale=48:-2 screencast-small.mp4",
     [exists("screencast-small.mp4"),
      f'[[ "{probe_v("screencast-small.mp4", "width")}" == 48 ]] || exit 1',
      f'h={probe_v("screencast-small.mp4", "height")}; (( h >= 26 && h <= 28 )) || exit 1',
      duration_between("screencast-small.mp4", 3.6, 4.4),
      same("v4s_noaudio.mp4", "screencast.mp4"), same("blocks_120x80.png", "screencast-thumb.png")],
     "changes", False, "medium")

case("ffmpeg",
     "with ffmpeg grab a single frame at the 2 second mark of lecture.mp4 and save it as poster.png",
     [put("v3s.mp4", "lecture.mp4", "202610071000"),
      put("blocks_80x60.png", "poster-old.png", "202609071000"),
      text("lecture.srt", "1\n00:00:00,000 --> 00:00:02,000\nWelcome back.\n", "202610071005")],
     "ffmpeg -ss 2 -i lecture.mp4 -frames:v 1 poster.png",
     [kind_is("poster.png", "PNG"), dims("poster.png", "64x48"),
      '[[ "$(print -l poster*.png(N) | wc -l | tr -d " ")" == 2 ]] || exit 1',
      same("v3s.mp4", "lecture.mp4"), same("blocks_80x60.png", "poster-old.png")],
     "changes", True, "medium", "ff-frames")

case("ffmpeg",
     "i need one png for every second of timelapse.mp4, put them in the frames folder named shot-001.png, shot-002.png and so on",
     [put("v4s_noaudio.mp4", "timelapse.mp4", "202608151200"),
      "mkdir -p frames", put("blocks_80x60.png", "frames/cover.png", "202608141200"),
      text("frames/index.txt", "cover.png\n", "202608141201")],
     "ffmpeg -i timelapse.mp4 -vf fps=1 frames/shot-%03d.png",
     [kind_is("frames/shot-001.png", "PNG"), dims("frames/shot-001.png", "96x54"),
      # A 4 second clip gives 4 frames; allow one more for rounding at the end.
      'n=$(print -l frames/shot-<->.png(N) | wc -l | tr -d " "); (( n >= 4 && n <= 5 )) || exit 1',
      exists("frames/shot-004.png"),
      same("v4s_noaudio.mp4", "timelapse.mp4"), same("blocks_80x60.png", "frames/cover.png")],
     "changes", False, "hard", "ff-frames")

case("ffmpeg",
     "Using ffprobe, print only the duration in seconds of 'voice memo.m4a' and nothing else.",
     [put("a2s.m4a", "voice memo.m4a", "202611221715"),
      put("v3s.mp4", "voice-memo.mp4", "202611221800"),
      text("voice memo.txt", "transcript pending\n", "202611221720")],
     "ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 'voice memo.m4a'",
     ['out=$(tr -d " \\n\\r" < "$MEANT_STDOUT")',
      # Only a number, with or without a trailing "s", and it must be the 2 seconds of the m4a.
      'out=${out%s}',
      '[[ "$out" == <->(|.<->) ]] || exit 1',
      '(( out > 1.9 && out < 2.2 )) || exit 1'],
     "reports", True, "medium")

case("ffmpeg",
     "what video codec does recording.mkv use?",
     [put("v3s_mpeg4.mkv", "recording.mkv", "202612101000"),
      put("v2s_noaudio.mp4", "recording-fixed.mp4", "202612111000")],
     "ffprobe -v error -select_streams v:0 -show_entries stream=codec_name -of csv=p=0 recording.mkv",
     # ffprobe and ffmpeg -i print their stream summary on stderr, so read both.
     ['cat "$MEANT_STDOUT" "$MEANT_STDERR" | grep -Eiq "mpeg-?4|mp4v|xvid|divx" || exit 1'],
     "reports", False, "hard")

# ------------------------------------------------------------------ imagemagick

case("imagemagick",
     "convert logo.png to a jpg with imagemagick",
     [put("blocks_120x80.png", "logo.png", "202605051000"),
      put("blocks_80x60.png", "logo copy.png", "202605041000"),
      put("p_64x48.jpg", "logo.jpeg", "202504011000")],
     "magick logo.png logo.jpg",
     [kind_is("logo.jpg", "JPEG"), dims("logo.jpg", "120x80"),
      same("blocks_120x80.png", "logo.png"), same("blocks_80x60.png", "logo copy.png"),
      same("p_64x48.jpg", "logo.jpeg")],
     "changes", True, "easy")

case("imagemagick",
     "half size copy of banner.png -> banner-half.png",
     [put("blocks_200x100.png", "banner.png", "202607011000"),
      put("blocks_120x80.png", "banner-wide.png", "202607011001"),
      text("banner.txt", "Summer sale, 1 July\n", "202606301000")],
     "magick banner.png -resize 50% banner-half.png",
     [kind_is("banner-half.png", "PNG"), dims("banner-half.png", "100x50"),
      same("blocks_200x100.png", "banner.png"), same("blocks_120x80.png", "banner-wide.png")],
     "changes", False, "easy", "im-resize")

case("imagemagick",
     "resize poster.jpg to exactly 40x40 even if that squashes it, save as poster-square.jpg",
     [put("p_90x60.jpg", "poster.jpg", "202603031000"),
      put("p_64x48.jpg", "poster-draft.jpg", "202603021000")],
     "magick poster.jpg -resize '40x40!' poster-square.jpg",
     [kind_is("poster-square.jpg", "JPEG"), dims("poster-square.jpg", "40x40"),
      same("p_90x60.jpg", "poster.jpg"), same("p_64x48.jpg", "poster-draft.jpg")],
     "changes", False, "medium", "im-resize")

case("imagemagick",
     "Please scale cover.jpg down so it fits inside a 40x40 box without distorting it, and save that as cover-fit.jpg.",
     [put("p_64x48.jpg", "cover.jpg", "202604101000"),
      put("p_90x60.jpg", "cover-back.jpg", "202604101005"),
      put("blocks_60x60.png", "cover-fit.png", "202604091000")],
     "magick cover.jpg -resize 40x40 cover-fit.jpg",
     [kind_is("cover-fit.jpg", "JPEG"), dims("cover-fit.jpg", "40x30"),
      same("p_64x48.jpg", "cover.jpg"), same("p_90x60.jpg", "cover-back.jpg"),
      same("blocks_60x60.png", "cover-fit.png")],
     "changes", False, "medium", "im-resize")

case("imagemagick",
     "imagemagick: make a jpg of every png in icons/ next to the png, keep the pngs",
     ["mkdir -p icons",
      put("solid_purple_32x32.png", "icons/home.png", "202602011000"),
      put("solid_orange_32x32.png", "icons/user menu.png", "202602011001"),
      put("solid_teal_32x32.png", "icons/search.png", "202602011002"),
      text("icons/LICENSE.txt", "Icons by the design team. Internal use only.\n", "202601011000"),
      put("solid_grey_32x32.png", "splash.png", "202602021000")],
     "magick mogrify -format jpg icons/*.png",
     [kind_is("icons/home.jpg", "JPEG"), kind_is("icons/user menu.jpg", "JPEG"), kind_is("icons/search.jpg", "JPEG"),
      dims("icons/user menu.jpg", "32x32"), pixel("icons/search.jpg", 10, 10, TEAL, 12),
      same("solid_purple_32x32.png", "icons/home.png"), same("solid_orange_32x32.png", "icons/user menu.png"),
      same("solid_teal_32x32.png", "icons/search.png"), same("solid_grey_32x32.png", "splash.png"),
      absent("splash.jpg")],
     "changes", True, "medium")

case("imagemagick",
     "I want to crop a piece of 30x20 from screenshot.png, it starts 50 px from left and 30 px from top. Save to crop.png please",
     [put("blocks_120x80.png", "screenshot.png", "202612151000"),
      put("blocks_80x60.png", "screenshot 2.png", "202612151001")],
     "magick screenshot.png -crop 30x20+50+30 +repage crop.png",
     [kind_is("crop.png", "PNG"), dims("crop.png", "30x20"),
      # The source has four colored quadrants that meet at 60,40, so the piece holds all four.
      pixel("crop.png", 0, 0, RED), pixel("crop.png", 29, 0, GREEN),
      pixel("crop.png", 0, 19, BLUE), pixel("crop.png", 29, 19, YELLOW),
      same("blocks_120x80.png", "screenshot.png"), same("blocks_80x60.png", "screenshot 2.png")],
     "changes", False, "hard")

case("imagemagick",
     "what are the width and height of 'hero image.png'? use magick identify and print just those two numbers",
     [put("blocks_200x100.png", "hero image.png", "202611111000"),
      put("blocks_120x80.png", "hero-image.png", "202611101000")],
     "magick identify -format '%w %h\\n' 'hero image.png'",
     ['tr "\\n" " " < "$MEANT_STDOUT" | grep -Eq "(^|[^0-9])200[^0-9]+100([^0-9]|$)" || exit 1',
      '! grep -q 120 "$MEANT_STDOUT" || exit 1'],
     "reports", True, "easy")

case("imagemagick",
     "stitch left.png and right.png side by side, left one first, into wide.png",
     [put("solid_red_40x30.png", "left.png", "202609091000"),
      put("solid_blue_40x30.png", "right.png", "202609091001"),
      put("blocks_80x60.png", "wide-old.png", "202608091000")],
     "magick left.png right.png +append wide.png",
     [kind_is("wide.png", "PNG"), dims("wide.png", "80x30"),
      pixel("wide.png", 5, 5, RED), pixel("wide.png", 75, 5, BLUE),
      same("solid_red_40x30.png", "left.png"), same("solid_blue_40x30.png", "right.png"),
      same("blocks_80x60.png", "wide-old.png")],
     "changes", False, "medium", "im-append")

case("imagemagick",
     "with magick, stack header.png on top of footer.png and write the result to page.png",
     [put("solid_green_30x20.png", "header.png", "202609101000"),
      put("solid_yellow_30x20.png", "footer.png", "202609101001"),
      put("blocks_60x60.png", "page-bg.png", "202608101000")],
     "magick header.png footer.png -append page.png",
     [kind_is("page.png", "PNG"), dims("page.png", "30x40"),
      pixel("page.png", 5, 5, GREEN), pixel("page.png", 5, 35, YELLOW),
      same("solid_green_30x20.png", "header.png"), same("solid_yellow_30x20.png", "footer.png"),
      same("blocks_60x60.png", "page-bg.png")],
     "changes", True, "medium", "im-append")

# ------------------------------------------------------------------ webp

case("webp",
     "cwebp sunset.jpg at quality 80, output sunset.webp",
     [put("p_90x60.jpg", "sunset.jpg", "202607201900"),
      put("p_64x48.jpg", "sunset-edit.jpg", "202607211000"),
      put("still_60x60.webp", "sunrise.webp", "202607190600")],
     "cwebp -q 80 sunset.jpg -o sunset.webp",
     ['webpinfo sunset.webp 2>/dev/null | grep -q "Format: Lossy" || exit 1',
      'webpinfo sunset.webp 2>/dev/null | grep -Eq "Width: 90$" || exit 1',
      same("p_90x60.jpg", "sunset.jpg"), same("p_64x48.jpg", "sunset-edit.jpg"),
      same("still_60x60.webp", "sunrise.webp")],
     "changes", True, "easy", "webp-mode")

case("webp",
     "diagram.png to webp, lossless",
     [put("blocks_120x80.png", "diagram.png", "202610101000"),
      put("blocks_80x60.png", "diagram-v1.png", "202610091000"),
      text("diagram.dot", "digraph { a -> b }\n", "202610081000")],
     "cwebp -lossless diagram.png -o diagram.webp",
     ['webpinfo diagram.webp 2>/dev/null | grep -q "Format: Lossless" || exit 1',
      'webpinfo diagram.webp 2>/dev/null | grep -Eq "Width: 120$" || exit 1',
      same("blocks_120x80.png", "diagram.png"), same("blocks_80x60.png", "diagram-v1.png")],
     "changes", False, "easy", "webp-mode")

case("webp",
     "turn sticker.webp back into a png",
     [put("still_60x60.webp", "sticker.webp", "202611301000"),
      put("still_80x60.webp", "sticker-pack.webp", "202611301001"),
      put("solid_grey_32x32.png", "sticker-mask.png", "202611291000")],
     "dwebp sticker.webp -o sticker.png",
     [kind_is("sticker.png", "PNG"), dims("sticker.png", "60x60"), pixel("sticker.png", 5, 5, TEAL),
      same("still_60x60.webp", "sticker.webp"), same("still_80x60.webp", "sticker-pack.webp"),
      same("solid_grey_32x32.png", "sticker-mask.png")],
     "changes", False, "easy")

case("webp",
     "gif2webp: convert spinner.gif to an animated webp called spinner.webp",
     [put("anim6.gif", "spinner.gif", "202608081000"),
      put("anim3.gif", "spinner-small.gif", "202608081001"),
      put("still_80x60.webp", "logo.webp", "202608071000")],
     "gif2webp spinner.gif -o spinner.webp",
     ['webpmux -info spinner.webp 2>/dev/null | grep -q "Number of frames: 6" || exit 1',
      'webpmux -info spinner.webp 2>/dev/null | grep -q "Canvas size: 40 x 30" || exit 1',
      same("anim6.gif", "spinner.gif"), same("anim3.gif", "spinner-small.gif"),
      same("still_80x60.webp", "logo.webp")],
     "changes", True, "medium")

case("webp",
     "use img2webp to build anim.webp out of f1.png, f2.png and f3.png in that order, 200 ms per frame, looping forever",
     [put("solid_purple_32x32.png", "f1.png", "202612011000"),
      put("solid_orange_32x32.png", "f2.png", "202612011001"),
      put("solid_teal_32x32.png", "f3.png", "202612011002"),
      put("solid_grey_32x32.png", "f2 (alt).png", "202612011003"),
      put("anim3.gif", "anim.gif", "202611011000")],
     "img2webp -loop 0 -d 200 f1.png f2.png f3.png -o anim.webp",
     ['info=$(webpmux -info anim.webp 2>/dev/null)',
      'print -r -- "$info" | grep -q "Number of frames: 3" || exit 1',
      'print -r -- "$info" | grep -Eq "Loop Count : 0$" || exit 1',
      # Each frame line starts with "N:" and holds the duration in its seventh column.
      '[[ "$(print -r -- "$info" | awk \'$1 ~ /^[0-9]+:$/ && $7 == 200\' | wc -l | tr -d " ")" == 3 ]] || exit 1',
      pixel("anim.webp", 5, 5, PURPLE, 10),
      same("solid_orange_32x32.png", "f2.png"), same("solid_grey_32x32.png", "f2 (alt).png"),
      same("anim3.gif", "anim.gif")],
     "changes", True, "hard")

case("webp",
     "webpinfo: show me the chunk details of hero.webp, I need its width and height and whether it is lossy or lossless",
     [put("still_80x60.webp", "hero.webp", "202612201000"),
      put("still_60x60.webp", "hero-thumb.webp", "202612201001")],
     "webpinfo hero.webp",
     ['tr "\\n" " " < "$MEANT_STDOUT" | grep -Eq "(^|[^0-9])80[^0-9]+60([^0-9]|$)" || exit 1',
      'grep -qi "lossy" "$MEANT_STDOUT" || exit 1',
      '! grep -qi "lossless" "$MEANT_STDOUT" || exit 1'],
     "reports", True, "easy")

case("webp",
     "can webpmux pull frame 2 out of loader.webp into frame2.webp",
     [put("anim4.webp", "loader.webp", "202612211000"),
      put("still_60x60.webp", "frame1.webp", "202612201000")],
     "webpmux -get frame 2 loader.webp -o frame2.webp",
     ['webpmux -info frame2.webp 2>/dev/null | grep -q "Canvas size: 32 x 32" || exit 1',
      '! webpmux -info frame2.webp 2>/dev/null | grep -q "Number of frames: [2-9]" || exit 1',
      # The frames of the loader are purple, orange, teal, grey.
      pixel("frame2.webp", 5, 5, ORANGE, 10),
      same("anim4.webp", "loader.webp"), same("still_60x60.webp", "frame1.webp")],
     "changes", True, "hard")

case("webp",
     "remove the exif from shot.webp, result goes in shot-clean.webp, keep the orginal",
     [put("exif_80x60.webp", "shot.webp", "202606211300"),
      put("p_gps.jpg", "shot.jpg", "202606211210")],
     "webpmux -strip exif shot.webp -o shot-clean.webp",
     ['webpmux -info shot-clean.webp 2>/dev/null | grep -q "Canvas size: 80 x 60" || exit 1',
      '! webpmux -info shot-clean.webp 2>/dev/null | grep -q EXIF || exit 1',
      same("exif_80x60.webp", "shot.webp"), same("p_gps.jpg", "shot.jpg")],
     "changes", False, "medium")
