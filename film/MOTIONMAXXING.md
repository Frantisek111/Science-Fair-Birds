# MotionMaxxing for Daybreak

We use Tejas Makwana's [MotionMaxxing](https://github.com/Tejashmakwana/motionmaxxing/tree/8c8ec0f2a6f6c9a0da15cd24f7b1298ab298368c) for shot design, timing and MP4 review. Blender owns the geometry, lights, camera and editable keys. The original skill is Apache-2.0. Its `NOTICE` lists separate licenses for bundled components.

## Reproduce the install

In PowerShell with the default Codex home, run this once if the destination is absent. Keep existing copies intact.

```powershell
$skills = Join-Path $HOME '.codex/skills'
python "$skills/.system/skill-installer/scripts/install-skill-from-github.py" --repo Tejashmakwana/motionmaxxing --ref 8c8ec0f2a6f6c9a0da15cd24f7b1298ab298368c --path . --name motionmaxxing --method download
```

## Stage a six-second study

At 30 fps, plan 180 frames. In Clockwork, carry the bird's screen direction across the cut through the dial. Keep its silhouette clear against the rim with one directional key and a softer edge light. Check both sides of the cut at thumbnail size.

Use the measured curves from `runtime/motion.js` for camera moves. For elapsed fraction `t` clamped to [0, 1], settle a 12-frame reframe with `softLand = (1 - exp(-3.41*t)) / (1 - exp(-3.41))`. Accelerate into a cut with `accelExit = t**2.6`. Sample directly at each frame to preserve the same pose when scrubbing. Time wing joints and foot contact separately.

## Review a local preview

Make FFmpeg and ffprobe available in the current shell. From the directory containing the preview, run

```powershell
python -X utf8 "$HOME/.codex/skills/motionmaxxing/scripts/look.py" clockwork.mp4 --out look-clockwork --expect 6 --strict
```

Supply actual cuts as `--events cuts.json` if available, using entries like `[{"type":"cut","frame":60}]` with zero-based offsets. Add `--expect-audio` for a planned mix.

Read `gates.json` for playback, motion and duration (G0), runs of more than three flat frames (G2), and the ending (G3). Allow at most 45 frames for the last shot and 42 for an unchanged hold. Inspect `sheet.jpg`, cut strips and real-time playback for readable action (G1) and a single focal subject (G4). HTML lint (G5) cannot evaluate Blender output. Check manually for stray labels and overlays.
