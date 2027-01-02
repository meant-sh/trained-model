#!/usr/bin/env python3
"""Prove in the lab that the checks tell right answers from wrong ones.

Usage: python3 proofs.py CASES.jsonl WRONG.jsonl RIGHT.jsonl
WRONG.jsonl holds copies of cases whose reference is a plausible wrong answer:
the self-check must report every one as failing.
RIGHT.jsonl holds copies whose reference is a different right answer: every one
must be ok.
Cases are found by a phrase of their request, so that renumbering does not matter.
"""
import json
import sys

GS = "gs -q -dNOPAUSE -dBATCH"

WRONG = [
    ("'town hall.mov'", "ffmpeg -i 'town hall.mov' -vn -c:a copy 'town hall.m4a'"),
    ("demo-cut.mp4", "ffmpeg -i demo.mp4 -ss 1 -t 3 demo-cut.mp4"),
    ("screencast-small.mp4", "ffmpeg -i screencast.mp4 -vf scale=48:48 screencast-small.mp4"),
    ("promo-silent.mp4", "ffmpeg -i promo.mp4 -vn promo-silent.mp4"),
    ("poster-square.jpg", "magick poster.jpg -resize 40x40 poster-square.jpg"),
    ("cover-fit.jpg", "magick cover.jpg -resize '40x40!' cover-fit.jpg"),
    ("into wide.png", "magick left.png right.png -append wide.png"),
    ("crop.png", "magick screenshot.png -crop 30x20 crop.png"),
    ("sunset.webp", "cwebp -lossless sunset.jpg -o sunset.webp"),
    ("frame2.webp", "webpmux -get frame 1 loader.webp -o frame2.webp"),
    ("sprite.png in place", "pngquant sprite.png"),
    ("pngquant on mockup.png", "pngquant --force --ext .png mockup.png"),
    ("tiles-16.png", "pngquant --output tiles-16.png tiles.png"),
    ("intro-short.gif", "gifsicle intro.gif --delete '#0-2' -o intro-short.gif"),
    ("pulse.gif", "gifsicle --delay 50 pulse.gif -o pulse-slow.gif"),
    ("'beach day.jpg'", "exiftool -gps:all= 'beach day.jpg'"),
    ("DSC_0099.jpg", "exiftool -Model DSC_0099.jpg"),
    ("passport-scan.jpg", "exiftool -gps:all= passport-scan.jpg"),
    ("into full.wav", "sox -m intro.wav episode.wav full.wav"),
    ("mixed.wav", "sox voice.wav music.wav mixed.wav"),
    ("stems/", "soxi -D stems/*.wav"),
    ("bell.wav", "opusdec bell.opus bell.wav"),
    ("stereo-mix.opus", "opusenc stereo-mix.wav stereo-mix.opus"),
    ("header.jpg", "jpegoptim -m60 header.jpg"),
    ("report-cover.jpg", "jpegoptim report-cover.jpg"),
    ("optimized/", "jpegoptim --strip-all photos/*.jpg"),
    ("jpgs in trip/", "jhead -ta-1:00 trip/*.jpg"),
    ("upload.jpg", "jhead -de upload.jpg"),
    ("tile-200.png", "rsvg-convert -w 200 -h 200 -a tile.svg -o tile-200.png"),
    ("sticker.png", "rsvg-convert sticker.svg -o sticker.png"),
    ("holiday.mp4", "mediainfo --Inform='Video;%Width%' holiday.mp4"),
    ("renders/", "mediainfo --Inform='General;%FileName% %Duration/String3%\\n' renders/*.mp4"),
    ("receipt.txt", "tesseract receipt.png receipt.txt"),
    ("sign.png", "tesseract sign.png sign"),
    ("excerpt.pdf", f"{GS} -sDEVICE=pdfwrite -dFirstPage=2 -sOutputFile=excerpt.pdf manual.pdf"),
    ("handbook-p2.png", f"{GS} -sDEVICE=png16m -r72 -dFirstPage=1 -dLastPage=1 -sOutputFile=handbook-p2.png handbook.pdf"),
    ("combined.pdf", f"{GS} -sDEVICE=pdfwrite -sOutputFile=combined.pdf part2.pdf part1.pdf"),
    ("CHANGELOG.md", "figlet -f small v2.4.1 > CHANGELOG.md"),
    ("slant font", "figlet 'Build OK'"),
    ("RELEASE", "figlet -w 100 RELEASE"),
]

RIGHT = [
    ("interview.m4a", "ffmpeg -i interview.mp4 -vn -acodec copy interview.m4a"),
    ("demo-cut.mp4", "ffmpeg -ss 1 -t 2 -i demo.mp4 demo-cut.mp4"),
    ("poster.png", "ffmpeg -i lecture.mp4 -ss 2 -vframes 1 poster.png"),
    ("'voice memo.m4a'", "ffprobe -v error -show_entries format=duration -of csv=p=0 'voice memo.m4a'"),
    ("recording.mkv", "ffprobe recording.mkv"),
    ("recording.mkv", "mediainfo recording.mkv"),
    ("logo.png to a jpg", "magick mogrify -format jpg logo.png"),
    ("icons/", 'for f in icons/*.png; do magick "$f" "${f%.png}.jpg"; done'),
    ("'hero image.png'", "magick identify 'hero image.png'"),
    ("'hero image.png'", "sips -g pixelWidth -g pixelHeight 'hero image.png'"),
    ("sticker.webp", "magick sticker.webp sticker.png"),
    ("shot-clean.webp", "exiftool -all= -o shot-clean.webp shot.webp"),
    ("wave.gif", "magick identify wave.gif | wc -l"),
    ("bounce-small.gif", "magick bounce.gif -coalesce -resize '20x15!' bounce-small.gif"),
    ("IMG_2041.jpg", "jhead IMG_2041.jpg"),
    ("20250814_174209.jpg", "jhead -n%Y%m%d_%H%M%S *.jpg"),
    ("portfolio/", 'exiftool -overwrite_original -Artist="Maya Okafor" -ext jpg portfolio'),
    ("podcast-16k.wav", "ffmpeg -i podcast.wav -ar 16000 -ac 1 podcast-16k.wav"),
    ("take3-clip.wav", "sox take3.wav take3-clip.wav trim 0.5 '=1.5'"),
    ("chime.opus", "ffmpeg -i chime.opus chime.wav"),
    ("gallery/", "jpegoptim --max=70 gallery/*.jpg"),
    ("import/", "exiftool '-FileModifyDate<DateTimeOriginal' import/*.jpg"),
    ("'scan 01.jpg'", "exiftool -overwrite_original '-AllDates=2024:03:09 10:15:00' 'scan 01.jpg'"),
    ("logo.svg to logo.png", "rsvg-convert logo.svg > logo.png"),
    ("icon-256.png", "rsvg-convert -w 256 -a icon.svg -o icon-256.png"),
    ("holiday.mp4", "ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=s=x:p=0 holiday.mp4"),
    ("narration.m4a", "afinfo narration.m4a"),
    ("sign.png", "tesseract sign.png -"),
    ("meter.png", "tesseract meter.png stdout digits"),
    ("combined.pdf", "pdfunite part1.pdf part2.pdf combined.pdf"),
    ("excerpt.pdf", "qpdf manual.pdf --pages . 2-3 -- excerpt.pdf"),
    ("handbook-p2.png", "pdftoppm -png -r 72 -f 2 -l 2 -singlefile handbook.pdf handbook-p2"),
    ("report.ps", f"{GS} -sDEVICE=pdfwrite -sOutputFile=report.pdf report.ps"),
    ("minutes.pdf", "pdftotext minutes.pdf -"),
    ("title.txt", 'figlet "$(cat title.txt)" > banner.txt'),
    ("Deploy Done", "figlet 'Deploy Done'"),
]


def build(cases, swaps, tag):
    rows = []
    for n, (phrase, command) in enumerate(swaps, 1):
        hits = [c for c in cases if phrase in c["request"]]
        assert len(hits) == 1, (phrase, [c["id"] for c in hits])
        row = dict(hits[0])
        row["id"] = f"{row['id']}-{tag}{n:02d}"
        row["reference"] = command
        rows.append(row)
    return rows


def main():
    src, wrong_out, right_out = sys.argv[1:4]
    cases = [json.loads(line) for line in open(src)]
    for path, swaps, tag in ((wrong_out, WRONG, "w"), (right_out, RIGHT, "r")):
        with open(path, "w") as f:
            for row in build(cases, swaps, tag):
                f.write(json.dumps(row, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
