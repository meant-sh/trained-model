"""Lab probes, round 2."""
import sys
from lib import put, text, write_jsonl
from probe1 import probe
P = []
def add(setup, cmd):
    P.append(probe(len(P) + 1, setup, cmd))
g = "\n".join(put(f"grad{i}.png", f"g{i}.png") for i in range(8))
add(g, "for f in g?.png; do pngquant --quality 60-80 $f; echo -n \"$? \"; done; for f in g?.png; do pngquant --quality 40-80 --ext -b.png $f; echo -n \"$? \"; done; ls -l | awk '{print $5,$9}' | tr '\\n' ' '")
add("true", "ffmpeg -hide_banner -encoders | grep -E 'mp3|aac|opus|flac|vpx' | cut -c1-30")
add(put("p_gps.jpg", "g.jpg"), "exiftool -G1 -a -s g.jpg | tail -22 | tr -s ' '")
add(put("p_q95_a.jpg", "a.jpg") + "\n" + put("p_plain_a.jpg", "b.jpg") + "\n" + put("p_q95_c.jpg", "d.jpg"),
    "jpegoptim -n -m60 a.jpg b.jpg | cut -c1-90; jpegoptim -n --size=50% d.jpg| cut -c1-90; jpegoptim -p d.jpg >/dev/null; jpegoptim -m70 a.jpg >/dev/null;  magick identify -format '%f %Q %b\\n' a.jpg d.jpg")
add(put("sine_1s_8k_mono.wav", "a.wav") + "\n" + put("sine_2s_44k_stereo.wav", "b.wav"),
    "soxi -T -D a.wav b.wav; soxi -D a.wav b.wav; sox --norm=-1 a.wav n.wav; sox n.wav -n stat 2>&1 | grep -i 'maximum amp'; sox a.wav b.wav j.wav 2>&1; sox -m a.wav b.wav m.wav 2>&1; soxi -D m.wav; soxi -c m.wav; soxi -r m.wav")
add(put("sine_2s_48k_stereo.wav", "a.wav"), "opusenc --quiet --bitrate 24 --title 'Harbor Lights' --artist 'The Dunes' --downmix-mono a.wav a.opus; opusinfo a.opus | tr -s ' ' | tail -16")
add(put("tone2s.opus", "a.opus"), "opusdec --quiet --rate 16000 a.opus d.wav; soxi d.wav | tr -s ' '; opusdec a.opus e.wav 2>&1 | tail -3; soxi -r e.wav; afinfo e.wav | head -5")
add(put("v3s_mpeg4.mkv", "v.mkv"), "mediainfo --Output=JSON v.mkv | head -c 300; mediainfo --Output=JSON v.mkv | jq -r '.media.track[] | .[\"@type\"]' | tr '\\n' ' '")
add(put("anim6.gif", "a.gif"), "gifsicle -I a.gif | head -9; gifsicle --info a.gif '#1' | head -3")
write_jsonl(sys.argv[1], P)
