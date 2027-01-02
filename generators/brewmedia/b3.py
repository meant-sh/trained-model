"""Batch 3: sox, opus-tools, jpegoptim, jhead."""
from common import (absent, case, dims, duration_between, exists, kind_is, probe_a, tag_is)
from lib import put, q, same, same_text, size, text


def mtime_is(path, stamp):
    """The file's modification time, as YYYYmmddHHMMSS in local time."""
    return f'[[ "$(stat -f %Sm -t %Y%m%d%H%M%S {q(path)} 2>/dev/null)" == {stamp} ]] || exit 1'


def smaller(path, fixture):
    return f'(( $(stat -f %z {q(path)} 2>/dev/null || echo 999999) < {size(fixture)} )) || exit 1'


def quality(path):
    """The JPEG quality that ImageMagick estimates from the tables in the file."""
    return f'$(magick identify -format "%Q" {q(path)} 2>/dev/null)'


# ------------------------------------------------------------------ sox

case("sox",
     "sox memo.wav to flac",
     [put("sine_1s_8k_mono.wav", "memo.wav", "202611151000"),
      put("sine_2s_8k_mono.wav", "memo-long.wav", "202611151001"),
      text("memo.txt", "call the plumber back\n", "202611151002")],
     "sox memo.wav memo.flac",
     ['[[ "$(head -c 4 memo.flac 2>/dev/null)" == fLaC ]] || exit 1',
      duration_between("memo.flac", 0.9, 1.1),
      same("sine_1s_8k_mono.wav", "memo.wav"), same("sine_2s_8k_mono.wav", "memo-long.wav")],
     "changes", True, "easy")

case("sox",
     "podcast.wav is 44.1k stereo, I need it as 16 kHz mono in podcast-16k.wav",
     [put("sine_2s_44k_stereo.wav", "podcast.wav", "202610151000"),
      put("sine_1s_8k_mono.wav", "podcast-jingle.wav", "202610151001")],
     "sox podcast.wav -r 16000 -c 1 podcast-16k.wav",
     [f'[[ "{probe_a("podcast-16k.wav", "sample_rate")}" == 16000 ]] || exit 1',
      f'[[ "{probe_a("podcast-16k.wav", "channels")}" == 1 ]] || exit 1',
      duration_between("podcast-16k.wav", 1.9, 2.1),
      same("sine_2s_44k_stereo.wav", "podcast.wav"), same("sine_1s_8k_mono.wav", "podcast-jingle.wav")],
     "changes", False, "medium")

case("sox",
     "glue intro.wav and episode.wav together one after the other into full.wav",
     [put("sine_1s_8k_mono.wav", "intro.wav", "202609151000"),
      put("sine_2s_8k_mono.wav", "episode.wav", "202609151001"),
      put("sine_1p5s_8k_mono.wav", "outro.wav", "202609151002")],
     "sox intro.wav episode.wav full.wav",
     [duration_between("full.wav", 2.9, 3.1),
      f'[[ "{probe_a("full.wav", "sample_rate")}" == 8000 ]] || exit 1',
      same("sine_1s_8k_mono.wav", "intro.wav"), same("sine_2s_8k_mono.wav", "episode.wav"),
      same("sine_1p5s_8k_mono.wav", "outro.wav")],
     "changes", False, "easy", "sox-combine")

case("sox",
     "use sox to mix voice.wav over music.wav so both play at the same time, output mixed.wav",
     [put("sine_1p5s_8k_mono.wav", "voice.wav", "202608151000"),
      put("sine_2s_8k_mono.wav", "music.wav", "202608151001"),
      put("sine_1s_8k_mono.wav", "mixed-old.wav", "202607151000")],
     "sox -m voice.wav music.wav mixed.wav",
     # Mixed, the result is as long as the longer input: 2 seconds, not 3.5.
     [duration_between("mixed.wav", 1.9, 2.1),
      same("sine_1p5s_8k_mono.wav", "voice.wav"), same("sine_2s_8k_mono.wav", "music.wav"),
      same("sine_1s_8k_mono.wav", "mixed-old.wav")],
     "changes", True, "medium", "sox-combine")

case("sox",
     "keep only 0.5s to 1.5s of take3.wav, save as take3-clip.wav",
     [put("sine_2s_8k_mono.wav", "take3.wav", "202607151000"),
      put("sine_1s_8k_mono.wav", "take1.wav", "202607150900"),
      put("sine_1p5s_8k_mono.wav", "take2.wav", "202607150930")],
     "sox take3.wav take3-clip.wav trim 0.5 1",
     [duration_between("take3-clip.wav", 0.95, 1.05),
      same("sine_2s_8k_mono.wav", "take3.wav"), same("sine_1s_8k_mono.wav", "take1.wav"),
      same("sine_1p5s_8k_mono.wav", "take2.wav")],
     "changes", False, "hard")

case("sox",
     "soxi: total duration in seconds of all the wavs in stems/",
     ["mkdir -p stems/old",
      put("sine_1s_8k_mono.wav", "stems/drums.wav", "202606151000"),
      put("sine_2s_8k_mono.wav", "stems/bass line.wav", "202606151001"),
      put("sine_1p5s_8k_mono.wav", "stems/vox.wav", "202606151002"),
      put("sine_2s_16k_mono.wav", "stems/old/guitar.wav", "202605151000"),
      text("stems/bpm.txt", "120\n", "202606151003")],
     "soxi -T -D stems/*.wav",
     # 1 + 2 + 1.5 seconds. The last number printed must be the total.
     ['n=$(grep -Eo "[0-9]+(\\.[0-9]+)?" "$MEANT_STDOUT" | tail -1)',
      '[[ -n "$n" ]] && (( n > 4.45 && n < 4.55 )) || exit 1'],
     "reports", True, "hard")

# ------------------------------------------------------------------ opus-tools

case("opus-tools",
     "opusenc speech.wav to speech.opus at 24 kbps",
     [put("sine_2s_48k_mono.wav", "speech.wav", "202611011000"),
      text("speech.txt", "Good evening, everyone.\n", "202611011001")],
     "opusenc --bitrate 24 speech.wav speech.opus",
     [f'[[ "{probe_a("speech.opus", "codec_name")}" == opus ]] || exit 1',
      duration_between("speech.opus", 1.9, 2.1),
      same("sine_2s_48k_mono.wav", "speech.wav")],
     "changes", True, "easy", "opus-enc")

case("opus-tools",
     "Please encode 'live set.wav' to an opus file beside it and tag it with the title Harbor Lights and the artist The Dunes.",
     [put("sine_3s_48k_mono.wav", "live set.wav", "202610011000"),
      put("tone2s.opus", "live-set-demo.opus", "202609011000")],
     "opusenc --title 'Harbor Lights' --artist 'The Dunes' 'live set.wav' 'live set.opus'",
     [f'[[ "{probe_a("live set.opus", "codec_name")}" == opus ]] || exit 1',
      'opusinfo "live set.opus" 2>/dev/null | grep -qi "title=Harbor Lights$" || exit 1',
      'opusinfo "live set.opus" 2>/dev/null | grep -qi "artist=The Dunes$" || exit 1',
      duration_between("live set.opus", 2.9, 3.1),
      same("sine_3s_48k_mono.wav", "live set.wav"), same("tone2s.opus", "live-set-demo.opus")],
     "changes", False, "medium")

case("opus-tools",
     "opusenc stereo-mix.wav into stereo-mix.opus but fold it down to mono",
     [put("sine_2s_48k_stereo.wav", "stereo-mix.wav", "202609011000"),
      text("stereo-mix.cue", 'FILE "stereo-mix.wav" WAVE\n', "202609011001")],
     "opusenc --downmix-mono stereo-mix.wav stereo-mix.opus",
     [f'[[ "{probe_a("stereo-mix.opus", "codec_name")}" == opus ]] || exit 1',
      f'[[ "{probe_a("stereo-mix.opus", "channels")}" == 1 ]] || exit 1',
      duration_between("stereo-mix.opus", 1.9, 2.1),
      same("sine_2s_48k_stereo.wav", "stereo-mix.wav")],
     "changes", True, "medium", "opus-enc")

case("opus-tools",
     "decode chime.opus to wav",
     [put("tone2s.opus", "chime.opus", "202608011000"),
      put("tone3s.opus", "chime-long.opus", "202608011001")],
     "opusdec chime.opus chime.wav",
     ['[[ "$(head -c 4 chime.wav 2>/dev/null)" == RIFF ]] || exit 1',
      duration_between("chime.wav", 1.9, 2.1),
      same("tone2s.opus", "chime.opus"), same("tone3s.opus", "chime-long.opus"), absent("chime-long.wav")],
     "changes", False, "easy", "opus-dec")

case("opus-tools",
     "Could you decode bell.opus into bell.wav with a sample rate of 16000 Hz?",
     [put("tone3s.opus", "bell.opus", "202607011000"),
      put("sine_1s_8k_mono.wav", "bell-raw.wav", "202607011001")],
     "opusdec --rate 16000 bell.opus bell.wav",
     ['[[ "$(head -c 4 bell.wav 2>/dev/null)" == RIFF ]] || exit 1',
      f'[[ "{probe_a("bell.wav", "sample_rate")}" == 16000 ]] || exit 1',
      duration_between("bell.wav", 2.9, 3.1),
      same("tone3s.opus", "bell.opus"), same("sine_1s_8k_mono.wav", "bell-raw.wav")],
     "changes", False, "medium", "opus-dec")

case("opus-tools",
     "opusinfo track07.opus, i want to see its tags",
     [put("tagged.opus", "track07.opus", "202606011000"),
      put("tone2s.opus", "track08.opus", "202606011001")],
     "opusinfo track07.opus",
     ['grep -qi "Night Ferry" "$MEANT_STDOUT" || exit 1',
      'grep -qi "Salt Marsh Trio" "$MEANT_STDOUT" || exit 1'],
     "reports", True, "easy")

# ------------------------------------------------------------------ jpegoptim

case("jpegoptim",
     "lossless jpegoptim pass over header.jpg",
     [put("p_plain_a.jpg", "header.jpg", "202611201000"),
      put("p_plain_b.jpg", "header-bg.jpg", "202611201001")],
     "jpegoptim header.jpg",
     [kind_is("header.jpg", "JPEG"), dims("header.jpg", "64x48"), smaller("header.jpg", "p_plain_a.jpg"),
      # Lossless: the quality the file was saved at is still 95.
      f'[[ "{quality("header.jpg")}" == 95 ]] || exit 1',
      same("p_plain_b.jpg", "header-bg.jpg")],
     "changes", True, "easy", "jo-mode")

case("jpegoptim",
     "no jpg in gallery/ should be above quality 70, recompress the ones that are",
     ["mkdir -p gallery",
      put("p_q95_a.jpg", "gallery/one.jpg", "202610201000"),
      put("p_q95_b.jpg", "gallery/two final.jpg", "202610201001"),
      put("p_q50.jpg", "gallery/low.jpg", "202610201002"),
      text("gallery/order.txt", "one\ntwo final\nlow\n", "202610201003"),
      put("p_q95_c.jpg", "hero.jpg", "202610211000")],
     "jpegoptim -m70 gallery/*.jpg",
     [kind_is("gallery/one.jpg", "JPEG"), kind_is("gallery/two final.jpg", "JPEG"), kind_is("gallery/low.jpg", "JPEG"),
      f'v={quality("gallery/one.jpg")}; [[ -n "$v" ]] && (( v >= 60 && v <= 71 )) || exit 1',
      f'v={quality("gallery/two final.jpg")}; [[ -n "$v" ]] && (( v >= 60 && v <= 71 )) || exit 1',
      # The one that was already below 70 must not grow.
      f'(( $(stat -f %z gallery/low.jpg) <= {size("p_q50.jpg")} )) || exit 1',
      tag_is("gallery/one.jpg", "Model", "ILCE-7M3"),
      same("p_q95_c.jpg", "hero.jpg"), same_text("gallery/order.txt", "one\ntwo final\nlow\n")],
     "changes", False, "medium", "jo-mode")

case("jpegoptim",
     "bring splash.jpg down to roughly half of its current file size with jpegoptim",
     [put("p_q95_c.jpg", "splash.jpg", "202609201000"),
      put("p_q95_b.jpg", "splash-dark.jpg", "202609201001")],
     "jpegoptim --size=50% splash.jpg",
     [kind_is("splash.jpg", "JPEG"), dims("splash.jpg", "80x60"),
      f'z=$(stat -f %z splash.jpg); (( z > {int(size("p_q95_c.jpg") * 0.3)} && z < {int(size("p_q95_c.jpg") * 0.62)} )) || exit 1',
      same("p_q95_b.jpg", "splash-dark.jpg")],
     "changes", True, "medium", "jo-mode")

case("jpegoptim",
     "run jpegoptim on the jpgs in photos/ and write the results into optimized/, with all metadata stripped. originals stay untouched",
     ["mkdir -p photos optimized",
      put("p_canon_a.jpg", "photos/pier.jpg", "202508141800"),
      put("p_comment.jpg", "photos/old town.jpg", "202502030500"),
      text("photos/captions.txt", "pier: low tide\n", "202508141801"),
      text("optimized/README", "generated files, safe to delete\n", "202501010000")],
     "jpegoptim --strip-all -d optimized photos/*.jpg",
     [kind_is("optimized/pier.jpg", "JPEG"), kind_is("optimized/old town.jpg", "JPEG"),
      tag_is("optimized/pier.jpg", "Model", ""), tag_is("optimized/old town.jpg", "Model", ""),
      tag_is("optimized/old town.jpg", "Comment", ""),
      same("p_canon_a.jpg", "photos/pier.jpg"), same("p_comment.jpg", "photos/old town.jpg"),
      same_text("optimized/README", "generated files, safe to delete\n")],
     "changes", True, "hard")

case("jpegoptim",
     "losslessly optimize report-cover.jpg but the modification time must stay how it is",
     [put("p_plain_c.jpg", "report-cover.jpg", "202503140926.53"),
      put("p_plain_a.jpg", "report-back.jpg", "202503140927")],
     "jpegoptim -p report-cover.jpg",
     [kind_is("report-cover.jpg", "JPEG"), smaller("report-cover.jpg", "p_plain_c.jpg"),
      f'[[ "{quality("report-cover.jpg")}" == 95 ]] || exit 1',
      mtime_is("report-cover.jpg", "20250314092653"),
      same("p_plain_a.jpg", "report-back.jpg")],
     "changes", False, "hard")

case("jpegoptim",
     "dry run only: what would jpegoptim save on the jpgs here with max quality 60? dont touch the files",
     [put("p_q95_a.jpg", "front.jpg", "202612011000"),
      put("p_q95_b.jpg", "back side.jpg", "202612011001"),
      put("blocks_80x60.png", "front.png", "202612011002")],
     "jpegoptim -n -m60 *.jpg",
     ['grep -q "front.jpg" "$MEANT_STDOUT" || exit 1',
      'grep -q "back side.jpg" "$MEANT_STDOUT" || exit 1',
      'grep -q "%" "$MEANT_STDOUT" || exit 1',
      same("p_q95_a.jpg", "front.jpg"), same("p_q95_b.jpg", "back side.jpg")],
     "reports", True, "hard")

# ------------------------------------------------------------------ jhead

case("jhead",
     "show me the exif summary of IMG_0007.jpg with jhead",
     [put("p_canon_a.jpg", "IMG_0007.jpg", "202601050900"),
      put("p_fuji.jpg", "IMG_0008.jpg", "202601050901")],
     "jhead IMG_0007.jpg",
     ['grep -q "PowerShot S95" "$MEANT_STDOUT" || exit 1',
      'grep -Eq "2025[:-]08[:-]14[ T]17:42:09" "$MEANT_STDOUT" || exit 1',
      '! grep -q "FinePix" "$MEANT_STDOUT" || exit 1'],
     "reports", True, "easy")

case("jhead",
     "rename all jpgs here by exif date using jhead, format YYYYMMDD-HHMMSS",
     [put("p_nikon_a.jpg", "DSCN0412.jpg", "202601050900"),
      put("p_nikon_b.jpg", "DSCN0413.jpg", "202601050901"),
      put("p_fuji.jpg", "DSCN0414 edit.jpg", "202601050902"),
      text("readme.txt", "card 2 of 3\n", "202601050903")],
     "jhead -n%Y%m%d-%H%M%S *.jpg",
     [same("p_nikon_a.jpg", "20230502-061520.jpg"), same("p_nikon_b.jpg", "20230502-064755.jpg"),
      same("p_fuji.jpg", "20241231-235807.jpg"),
      absent("DSCN0412.jpg"), absent("DSCN0413.jpg"), absent("DSCN0414 edit.jpg"),
      same_text("readme.txt", "card 2 of 3\n")],
     "changes", True, "medium")

case("jhead",
     "set the modification time of the jpgs in import/ to the moment each foto was taken",
     ["mkdir -p import",
      put("p_canon_a.jpg", "import/a.jpg", "202601050900"),
      put("p_canon_b.jpg", "import/b.jpg", "202601050901"),
      text("import/list.txt", "a.jpg\nb.jpg\n", "202601050902")],
     "jhead -ft import/*.jpg",
     [mtime_is("import/a.jpg", "20250814174209"), mtime_is("import/b.jpg", "20250815090351"),
      kind_is("import/a.jpg", "JPEG"), tag_is("import/b.jpg", "Model", "PowerShot S95"),
      mtime_is("import/list.txt", "20260105090200")],
     "changes", False, "medium")

case("jhead",
     "my camera clock was one hour behind. add an hour to the exif timestamps of the jpgs in trip/",
     ["mkdir -p trip",
      put("p_nikon_a.jpg", "trip/p1.jpg", "202305030900"),
      put("p_nikon_b.jpg", "trip/p 2.jpg", "202305030901"),
      put("p_canon_a.jpg", "home.jpg", "202508150900")],
     "jhead -ta+1:00 trip/*.jpg",
     [tag_is("trip/p1.jpg", "DateTimeOriginal", "2023:05:02 07:15:20"),
      tag_is("trip/p 2.jpg", "DateTimeOriginal", "2023:05:02 07:47:55"),
      tag_is("trip/p1.jpg", "Model", "COOLPIX P7000"),
      same("p_canon_a.jpg", "home.jpg")],
     "changes", False, "hard", "jh-time")

case("jhead",
     "use jhead to set the exif time of 'scan 01.jpg' to 2024-03-09 10:15:00",
     [put("p_comment.jpg", "scan 01.jpg", "202502030900"),
      put("p_canon_c.jpg", "scan 02.jpg", "202502030901")],
     "jhead -ts2024:03:09-10:15:00 'scan 01.jpg'",
     [tag_is("scan 01.jpg", "DateTimeOriginal", "2024:03:09 10:15:00"),
      tag_is("scan 01.jpg", "Model", "EOS 80D"),
      same("p_canon_c.jpg", "scan 02.jpg")],
     "changes", True, "medium", "jh-time")

case("jhead",
     "jhead: strip everything from upload.jpg that is not needed to show the picture - exif, comment, all of it",
     [put("p_comment.jpg", "upload.jpg", "202502030900"),
      put("p_canon_b.jpg", "upload-next.jpg", "202502030901")],
     "jhead -purejpg upload.jpg",
     [kind_is("upload.jpg", "JPEG"), dims("upload.jpg", "64x48"),
      tag_is("upload.jpg", "Model", ""), tag_is("upload.jpg", "DateTimeOriginal", ""),
      tag_is("upload.jpg", "Comment", ""),
      same("p_canon_b.jpg", "upload-next.jpg")],
     "changes", True, "hard")
