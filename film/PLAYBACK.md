# Daybreak playback on Windows

For a quick comparison, open [Wide](http://127.0.0.1:3000/Compare-Wide)
or [Phone](http://127.0.0.1:3000/Compare-Phone) in Chrome on the review PC.
The grid plays Impact's sound once. Capture is at bottom right. Select a
single composition in Widescreen or Portrait to hear that movie's own mix.
If Studio has stopped, follow the [local launch guide](PRODUCT-LAUNCH.md).

For editing, open a project in the private `Listening` folder. Choose the
stem below with `.blend` for wide or `-portrait.blend` for phone. Press Space
in the 3D viewport to play or pause with the default keymap. Drag the timeline
to scrub. Audio sync may skip viewport frames on a busy machine. Step through
contact while paused. The camera still supplies the rendered image.

## Reopened copies

Windows 11 Home, Blender 5.1.2, source revision `3a267de`. Each measurement
compares a fresh Blender mixdown with its matching screened movie.

| Edit | Stem | Blender contact frame | Wide delay (ms) | Phone delay (ms) | Correlation in both |
| --- | --- | ---: | ---: | ---: | ---: |
| A Impact | impact | 57 | 0.00 | 0.00 | 1.0000 |
| B Matchcut | matchcut | 57 | 0.00 | 0.00 | 1.0000 |
| C Ink | ink | 57 | 0.00 | 0.00 | 1.0000 |
| D Capture | capture | 85 | 0.00 | 0.00 | 1.0000 |

Blender starts at 1. The movie starts at 0. In Capture, Blender frame 57
marks the glint and frame 85 marks landing. All eight projects retained
camera and lens keys, lyric objects, fonts and edit markers. Each reopened
with a single unmuted, packed sound strip on channel 1 spanning frames
1–240 at 30 fps. All 29 original project and movie hashes stayed unchanged.

## Repeat the checks

1. Record hashes before starting. Follow [the copy procedure](PROTOTYPES.md)
   with a fresh destination outside Movies. Use the original private camera
   folder for A–C and the revised CaptureV3 private cameras for D. Match
   stems exactly. [playback.py](playback.py) packs 384,000 stereo sample
   frames at 48 kHz, deletes the temporary WAV and reopens the project to
   check packing, strip timing and both ankles at contact.
2. Reopen each saved copy in a fresh background Blender process with
   factory startup and automatic scripts disabled. Use
   `bpy.ops.sound.mixdown(filepath=wav, container="WAV", codec="PCM", format="S16")`
   with a unique temporary WAV outside the served directory. In Python with
   NumPy and [screen.py](screen.py) on the import path, run
   `delay, correlation = alignment(audio(movie), audio(wav))` using those
   functions from `screen`. Multiply seconds by 1,000 for milliseconds.
   Each analysis contained 96,000 mono samples. Remove temporary mixes and
   compare the original hashes again.
3. Serve only the eight screened MP4s using [the Studio entry](remotion/README.md).
   The installed Daybreak.tsx matched the repository copy. In Chrome all
   eight individual clips loaded and played at 1280 × 720 or 720 × 1280
   with an eight-second duration. Both grids played through seven seconds
   with all four clips advancing. The Studio process listened only on
   `127.0.0.1:3000`.

The rounded correlations measure timing and waveform agreement. Check the
words and listening level by ear before choosing an edit. These are review
copies. No final render was made. Blender flagged `frame_final_duration`
as deprecated, so recheck the strip duration API before moving to Blender 6.
