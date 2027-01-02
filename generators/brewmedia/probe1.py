"""Lab probes: each case fails on purpose so that the report shows tool output."""
import sys
from lib import put, text, write_jsonl

SVG = '<svg xmlns="http://www.w3.org/2000/svg" width="100" height="50" viewBox="0 0 100 50"><rect x="10" y="10" width="80" height="30" fill="#c0392b"/></svg>'

def probe(n, setup, cmd):
    return {"id": f"pr-{n:04d}", "category": "probe", "request": "probe", "setup": setup,
            "reference": "{ " + cmd + " ; } >&2 2>&1; false", "check": "true", "kind": "reports",
            "needs": ["homebrew"]}

P = []
def add(setup, cmd):
    P.append(probe(len(P) + 1, setup, cmd))

add(put("anim6.gif", "a.gif") + "\n" + put("anim6_changed.gif", "b.gif"), "gifdiff a.gif b.gif; echo st=$?; gifsicle -I a.gif | head -4")
add(put("tagged.opus", "t.opus"), "opusinfo t.opus")
add(put("v3s.mp4", "v.mp4") + "\n" + put("v3s_12fps_noaudio.mp4", "w.mp4") + "\n" + put("a2s.m4a", "a.m4a"),
    "mediainfo --Inform='Video;%Width%x%Height%' v.mp4; echo; mediainfo --Inform='Video;%FrameRate%' w.mp4; echo; mediainfo --Inform='Audio;%SamplingRate%' a.m4a; echo; mediainfo --Inform='General;%FileName%.%FileExtension% %Duration%\\n' v.mp4 w.mp4; echo; mediainfo --Inform='General;%Duration/String3%' v.mp4")
add(put("blocks_120x80.png", "b.png") + "\n" + put("p_q95_a.jpg", "j.jpg") + "\n" + put("grad0.png", "g.png"),
    "magick identify -format '%w %h %Q %k %[type]\\n' b.png j.jpg g.png; magick b.png -format '%[pixel:p{10,5}] %[fx:(p{10,5}.r>0.6&&p{10,5}.b<0.4)?1:0]\\n' info:; magick -list format | grep -ciE 'webp|png|jpeg'")
add(put("p_canon_a.jpg", "a.jpg") + "\n" + put("p_comment.jpg", "c.jpg"), "jhead a.jpg; jhead c.jpg | grep -i comment; which jpegtran")
add(put("ocr_receipt.png", "r.png"), "tesseract r.png stdout; tesseract --list-langs")
add(put("ocr_meter.png", "m.png") + "\n" + put("ocr_label.png", "l.png") + "\n" + put("ocr_sign.png", "s.png"),
    "tesseract m.png stdout --psm 7 -c tessedit_char_whitelist=0123456789; tesseract m.png stdout; tesseract l.png stdout --psm 7; tesseract s.png -")
add(put("ocr_letter.png", "l.png") + "\n" + put("ocr_page.png", "p.png"),
    "tesseract l.png l pdf; ls; pdftotext l.pdf - ; tesseract p.png p tsv; head -3 p.tsv; tesseract p.png stdout")
add("true", "figlet -f slant Hi; figlet -I2; ls $(figlet -I2) | tr '\\n' ' '")
add(text("i.svg", SVG), "rsvg-convert --version; rsvg-convert -w 256 i.svg -o a.png; rsvg-convert -w 200 -h 200 i.svg -o b.png; rsvg-convert -w 200 -h 200 -a i.svg -o c.png; rsvg-convert -z 2 i.svg -o d.png;rsvg-convert -b white i.svg -o e.png; rsvg-convert -f pdf i.svg -o f.pdf; magick identify -format '%f %w %h\\n' ?.png; magick e.png -format '%[pixel:p{0,0}] ' info:; magick a.png -format '%[pixel:p{0,0}]' info:; head -c 8 f.pdf")
add("true", "ffmpeg -hide_banner -encoders | grep -E 'mp3|aac|264|gif|opus|png|mjpeg|flac|vpx' | cut -c1-40; which jpegtran cjpeg")
add(put("p_gps.jpg", "g.jpg"), "exiftool -G1 -a -s g.jpg | tail -32")
add(put("p_q95_a.jpg", "a.jpg") + "\n" + put("p_plain_a.jpg", "b.jpg") + "\n" + put("p_canon_a.jpg", "c.jpg") + "\n" + put("p_q95_c.jpg", "d.jpg"),
    "jpegoptim -n a.jpg b.jpg c.jpg d.jpg; jpegoptim -n -m60 a.jpg b.jpg; jpegoptim -n --size=50% d.jpg; jpegoptim -p d.jpg; ls -l d.jpg")
add(put("grad0.png", "g.png") + "\n" + put("grad1.png", "h.png"), "pngquant --quality 60-80 g.png; echo st=$?; pngquant 16 h.png; ls -l; magick identify -format '%f %k %[type]\\n' *.png; xxd -s 25 -l 1 -p g-fs8.png")
add(put("sine_1s_8k_mono.wav", "a.wav") + "\n" + put("sine_2s_44k_stereo.wav", "b.wav"),
    "sox --version; soxi a.wav; soxi -T -D a.wav b.wav; sox a.wav a.flac; soxi -t a.flac; sox --norm=-1 a.wav n.wav; sox n.wav -n stat 2>&1 | grep -i 'maximum amp'")
add(put("minutes.pdf", "m.pdf") + "\n" + put("two_pages_a.pdf", "a.pdf"),
    "gs -q -dNOPAUSE -dBATCH -sDEVICE=txtwrite -sOutputFile=- m.pdf; pdftotext a.pdf -; pdfinfo a.pdf | grep Pages; gs -q -dNOPAUSE -dBATCH -sDEVICE=png16m -r72 -dFirstPage=2 -dLastPage=2 -sOutputFile=p.png a.pdf; magick identify p.png")
add(put("v3s.mp4", "v.mp4"), "mediainfo v.mp4 | head -45 | tr -s ' '")
add(put("sine_2s_48k_stereo.wav", "a.wav"), "opusenc --bitrate 24 --title 'Harbor Lights' --downmix-mono a.wav a.opus; opusinfo a.opus; opusdec --rate 16000 a.opus d.wav; soxi d.wav; echo MS=$MEANT_STATUS")
add(put("anim6.gif", "a.gif"), "gifsicle -O3 a.gif -o o.gif; gifsicle a.gif '#0-2' -o f.gif; gifsicle a.gif --delete '#0-2' -o d.gif; gifsicle --resize 20x15 a.gif -o r.gif; cp a.gif s.gif; gifsicle -b --delay 50 s.gif; ls -l; gifsicle -I d.gif s.gif | head -12; magick identify -format '%T ' s.gif; magick 'd.gif[0]' -format '%[pixel:p{1,1}]' info:")
add(put("anim6.gif", "a.gif") + "\n" + put("exif_80x60.webp", "e.webp")+ "\n" + put("anim4.webp", "n.webp"), "gif2webp a.gif -o a.webp; webpmux -info a.webp; webpmux -info e.webp; webpinfo e.webp | head -20; webpmux -get frame 2 n.webp -o f2.webp; magick f2.webp -format '%[pixel:p{5,5}]' info:; exiftool -s e.webp | tail -5")
write_jsonl(sys.argv[1], P)
