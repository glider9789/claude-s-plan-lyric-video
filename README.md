# claude-s-plan-lyric-video

**Night Shift Sunrise** is an original 50-second lyric video (1080p, 30 fps). The song, words and mascot are all original; it does not contain the song "Claude's Plan". Pip, a teal raindrop on a paper glider, flies in to say "Hello Glide!".

Watch it: [`night-shift-sunrise.mp4`](night-shift-sunrise.mp4)

## Files

- `scene.html`: the artwork, words and timing, drawn on a canvas
- `music.py`: makes the music and mixes in the voice (writes `song.wav`)
- `voice.wav`: Pip's voice line, made with espeak-ng
- `render.js`: renders the frames and encodes the video

## Build

Needs Python with NumPy, Node.js with Playwright and Chromium, ffmpeg, and the Inter Display font. Run from this folder:

```sh
python3 music.py              # writes song.wav
node render.js s 1.56         # optional: test frames s00.jpg to s11.jpg
node render.js full 1.56      # writes night-shift-sunrise.mp4
```

`1.56` is the length of `voice.wav` in seconds; it times Pip's mouth.
