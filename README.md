# claude-s-plan-lyric-video

**Night Shift Sunrise** is an original 50-second lyric video with robot-style vocals (1080p, 30 fps). The song, words and mascot are all original; it does not contain the song "Claude's Plan". Pip, a teal raindrop on a paper glider, flies in to say "Hello Glide!".

Watch it: [`night-shift-sunrise.mp4`](night-shift-sunrise.mp4)

## Files

- `scene.html`: the artwork, words and timing, drawn on a canvas
- `vocals.py`: sings the lyrics with a robot-style voice (writes `vocals.wav` and `timings.json`)
- `music.py`: makes the music and mixes in the voices (writes `song.wav`)
- `voice.wav`: Pip's voice line, made with espeak-ng
- `render.js`: renders the frames and encodes the video

## Build

Needs Python with NumPy, espeak-ng, Node.js with Playwright and Chromium, ffmpeg, and the Inter Display font. Run from this folder:

```sh
python3 vocals.py             # writes vocals.wav and timings.json
python3 music.py              # writes song.wav
node render.js s 1.56         # optional: test frames s00.jpg to s11.jpg
node render.js full 1.56      # writes night-shift-sunrise.mp4
```

`1.56` is the length of `voice.wav` in seconds; it times Pip's mouth.
