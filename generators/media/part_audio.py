"""Audio cases: afconvert and afinfo."""
from common import C, chk, wav


def made(path, how, rate=44100, channels=2, seconds=2):
    """Setup line for a non-WAV file, converted from a silent WAV."""
    return wav("$E/t.wav", rate, channels, seconds) + "; afconvert %s $E/t.wav '%s'" % (how, path)


C("audio-convert", "changes", "tone.wav to m4a (aac)",
  wav("tone.wav", 44100, 2, 2) + "\n" + wav("tone-long.wav", 44100, 2, 3),
  "afconvert -f m4af -d aac tone.wav tone.m4a",
  chk("ai tone.m4a | grep -q 'File type ID: *m4af'", "ai tone.m4a | grep -q 'Hz, aac'",
      "ai tone.m4a | grep -q 'estimated duration: 2\\.0'", 'kept'),
  "cp tone.wav tone.m4a",
  "afconvert tone.wav tone.m4a -d aac -f m4af")

C("audio-convert", "changes", "chime.wav -> aiff, how?",
  wav("chime.wav", 44100, 1, 1) + "\n" + wav("chime-2.wav", 44100, 1, 1),
  "afconvert -f AIFF -d BEI16 chime.wav chime.aiff",
  chk("o=$(first chime.aiff chime.aif)", "ai $o | grep -q 'File type ID: *AIFF'",
      "ai $o | grep -q '1 ch, *44100 Hz'", '[ ! -e chime-2.aiff ]', 'kept'),
  "mv chime.wav chime.aiff",
  "afconvert chime.wav chime.aif -f AIFF -d BEI16")

C("audio-convert", "changes", "voice.aiff needs to be a wav file for the transcription tool",
  made("voice.aiff", "-f AIFF -d BEI16", 22050, 1, 2) + "\n" + made("voice-raw.aiff", "-f AIFF -d BEI16", 22050, 1, 1),
  "afconvert -f WAVE -d LEI16 voice.aiff voice.wav",
  chk("ai voice.wav | grep -q 'File type ID: *WAVE'", "ai voice.wav | grep -q '1 ch, *22050 Hz'", 'kept'),
  "afconvert -f WAVE voice.aiff voice.wav",
  "afconvert voice.aiff -o voice.wav -f WAVE -d LEI16")

C("audio-convert", "changes", "I would like a caf version of loop.wav",
  wav("loop.wav", 48000, 2, 1) + "\n" + wav("loop-b.wav", 48000, 2, 1),
  "afconvert -f caff -d LEI16 loop.wav loop.caf",
  chk("ai loop.caf | grep -q 'File type ID: *caff'", "ai loop.caf | grep -q '2 ch, *48000 Hz'", 'kept'),
  "mv loop.wav loop.caf",
  "afconvert loop.wav -o loop.caf -f caff -d LEI16")

C("audio-convert", "changes", "downsample interview.wav to 16 kHz, save it as interview-16k.wav",
  wav("interview.wav", 44100, 2, 2) + "\n" + wav("interview-b.wav", 44100, 2, 1),
  "afconvert -f WAVE -d LEI16@16000 interview.wav interview-16k.wav",
  chk("ai interview-16k.wav | grep -q 'File type ID: *WAVE'", "ai interview-16k.wav | grep -q '2 ch, *16000 Hz'", 'kept'),
  "afconvert -f WAVE -d LEI16 interview.wav interview-16k.wav",
  "afconvert interview.wav interview-16k.wav -d LEI16@16000 -f WAVE")

C("audio-convert", "changes", "mix stereo-take.wav down to mono, as mono-take.wav",
  wav("stereo-take.wav", 44100, 2, 2) + "\n" + wav("stereo-take-2.wav", 44100, 2, 1),
  "afconvert -f WAVE -d LEI16 -c 1 stereo-take.wav mono-take.wav",
  chk("ai mono-take.wav | grep -q 'File type ID: *WAVE'", "ai mono-take.wav | grep -q '1 ch, *44100 Hz'", 'kept'),
  "afconvert -f WAVE -d LEI16 stereo-take.wav mono-take.wav",
  "afconvert stereo-take.wav mono-take.wav -c 1 -f WAVE -d LEI16")

C("audio-convert", "changes", "podcast.wav -> podcast.m4a. AAC, mono, 22050 Hz",
  wav("podcast.wav", 44100, 2, 3) + "\n" + wav("podcast-intro.wav", 44100, 2, 1),
  "afconvert -f m4af -d aac@22050 -c 1 podcast.wav podcast.m4a",
  chk("ai podcast.m4a | grep -q 'File type ID: *m4af'", "ai podcast.m4a | grep -q '1 ch, *22050 Hz, aac'", 'kept'),
  "afconvert -f m4af -d aac@22050 podcast.wav podcast.m4a",
  "afconvert podcast.wav podcast.m4a -c 1 -d aac@22050 -f m4af")

C("audio-convert", "changes", "every wav in samples/ as an aiff file inside the aiff/ folder pleas",
  "mkdir samples aiff\n" + wav("samples/kick.wav", 44100, 1, 1) + "\n" + wav("samples/snare.wav", 44100, 1, 1) + "\n"
  + wav("samples/hi hat.wav", 44100, 2, 1) + "\nprint 'recorded in the garage' > samples/readme.txt\nprint x > aiff/.keep",
  """for f in samples/*.wav; do afconvert -f AIFF -d BEI16 "$f" "aiff/${f:t:r}.aiff"; done""",
  chk('for n in kick snare "hi hat"; do o=$(first "aiff/$n.aiff" "aiff/$n.aif") || exit 1; ai "$o" | grep -q "File type ID: *AIFF" || exit 1; done',
      '[ "$(find aiff -type f | wc -l)" -eq 4 ]', 'kept'),
  "cp samples/*.wav aiff/",
  """for f in samples/*.wav; do afconvert "$f" -o "aiff/${f:t:r}.aif" -f AIFF -d BEI16; done""")

C("audio-convert", "changes", "song.m4a back to an uncompressed 16 bit wav",
  made("song.m4a", "-f m4af -d aac") + "\n" + made("song-demo.m4a", "-f m4af -d aac", seconds=1),
  "afconvert -f WAVE -d LEI16 song.m4a song.wav",
  chk("ai song.wav | grep -q 'File type ID: *WAVE'", "ai song.wav | grep -q '2 ch, *44100 Hz, Int16'", 'kept'),
  "cp song.m4a song.wav",
  "afconvert song.m4a song.wav -f WAVE -d LEI16")

C("audio-info", "reports", "how long is talk.wav?",
  wav("talk.wav", 8000, 1, 3.5) + "\n" + wav("talk-full.wav", 8000, 1, 12),
  "afinfo talk.wav",
  chk("grep -Eq '(^|[^0-9.])3\\.50*([^0-9]|$)' $O", "! grep -q 'talk-full' $O", 'kept'),
  "afinfo talk-full.wav",
  "afinfo -b talk.wav")

C("audio-info", "reports", "what's the sample rate of mix.aiff",
  made("mix.aiff", "-f AIFF -d BEI16", 48000, 2, 1) + "\n" + wav("mix.wav", 44100, 2, 1),
  "afinfo mix.aiff",
  chk("grep -Eiq '48000|48 ?khz' $O", 'kept'),
  "file mix.aiff",
  "afinfo mix.aiff | grep 'Data format'")

C("audio-info", "reports", "is jingle.m4a mono or stereo",
  made("jingle.m4a", "-f m4af -d aac -c 1") + "\n" + made("jingle-wide.m4a", "-f m4af -d aac"),
  "afinfo jingle.m4a",
  chk("grep -Eiq '(^|[^0-9])1 ch|mono' $O", "! grep -Eiq '(^|[^0-9])2 ch|stereo' $O", 'kept'),
  "afinfo jingle-wide.m4a",
  "afinfo jingle.m4a | grep 'Data format'")

C("audio-info", "reports", "clip.audio has no proper extension. what audio format is that file?",
  made("clip.audio", "-f AIFF -d BEI16", 44100, 1, 1) + "\n" + wav("clip.wav", 44100, 1, 1),
  "afinfo clip.audio",
  chk("grep -iq 'aiff' $O", 'kept'),
  "ls -l clip.audio",
  "file clip.audio")
