# Watching The Hidden Hours

Start with `Screening\Approach.mp4` for the landing study or `Screening\The Hidden Hours.mp4` for the full picture. Use a local player with picture interpolation off. Play the entire edit at normal speed and listen to both channels before stepping frame by frame. Check for sudden scale changes, interrupted strokes, drifting feet, crunchy snow sounds, unreadable words and jumps in the music.

## Check the edit against the picture

Use the [Windows setup](PC.md), the exact map from the [edit](TIMING.md), and the [finished screening](ASSEMBLY.md). Run from the project root. `$pass` is the current proof or film directory and `$editMap` is the original private `edit.json`. Keep FFmpeg and ffprobe on the current process path. Choose a new review directory on the same local NTFS volume as the movie each time.

```powershell
py -3.11 hidden_hours/watch.py --map $editMap --reel "$pass\Screening" --out "$pass\Review"
if ($LASTEXITCODE) { throw 'Read the failed check before continuing' }
```

[watch.py](watch.py) verifies the map hash, continuous picture ranges, duration of the mix and exact landing sample against `audit.json`. It runs the installed [MotionMaxxing](../film/MOTIONMAXXING.md) inspection with the expected duration, audio and actual cuts. Read its private reports and sheets in `Review\Look`. Inspect the frames around every cut and view each transition at speed. The proof uses zero-based offsets within the movie. In MapV1 the first frame of the macro is 141, the near foot touches at 214 and the wide recovery begins at 242. The corresponding footfall is at sample 428000 of this excerpt. Blender uses one-based local frames in each shot.

## Scrub the local Remotion player

The [EveryInc checkout](../film/PRODUCT-LAUNCH.md) on the PC already includes Remotion. Supply its path in `$everyInc`. The two generated entry files provide the picture size, frame rate, duration and detail ranges without access to the private transcript. The player directory has one hard link to the local movie. Keep this directory private. Leave the existing starter, other review entries and their dependencies intact.

```powershell
$guard = (Resolve-Path film/remotion/loopback.cjs).Path
$section = 'HiddenHoursProofV2'
$entry = Join-Path $everyInc "src\$section"
if (Test-Path -LiteralPath $entry) { throw 'Choose a new section for this screening' }
Copy-Item -Recurse -LiteralPath "$pass\Review\Entry" -Destination $entry -ErrorAction Stop
Push-Location $everyInc
try {
    node node_modules/typescript/bin/tsc --noEmit
    if ($LASTEXITCODE) { throw 'Check the TypeScript report before watching' }
    node --require $guard node_modules/@remotion/cli/remotion-cli.js studio "src/$section/Viewer.tsx" --ipv4 --disable-git-source --public-dir="$pass\Review\Player" --no-open --port=3051
} finally {
    Pop-Location
}
```

Verify that Studio is bound only to `127.0.0.1` on the selected port and open `http://127.0.0.1:3051/The-Hidden-Hours` on that PC. **Detail** contains one view per chapter and short views around the action markers. Use **Launch-04** to check the branch release, **Contact-05** for the slow footfall, and **Shot-05** for the cut back to the perched bird. Check the continuous view for both sides of any edit. Stop the new Studio process with Ctrl+C after review.

Keep the actual media, word timings, reports, contact sheets and local player entry outside shared source. Use a new section and a fresh review folder when the movie changes.
