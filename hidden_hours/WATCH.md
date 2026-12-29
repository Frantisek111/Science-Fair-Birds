# Watching The Hidden Hours

Open `Review\Animatic\The Hidden Hours.mp4` in the selected film version or `Delivery\Viewing\The Hidden Hours.mp4` after delivery. The earlier landing movie is in `Proof\RobinV2\Screening\Approach.mp4`. Use a local player with picture interpolation off. Play the entire edit at normal speed and listen to both channels before stepping frame by frame. Check for sudden scale changes, interrupted strokes, drifting feet, crunchy snow sounds, unreadable words and jumps in the music.

## Check the edit against the picture

Use the [Windows setup](PC.md), the exact [two-minute map](SCORE.md), and the [finished screening](ASSEMBLY.md). Run from the project root. Use the same `$root` and `$map` as [the render](RENDERING.md). Keep `words.json` beside MapV2's `edit.json` and FFmpeg and ffprobe on the current process path. Choose a new review directory on the same local NTFS volume as the movie each time.

```powershell
$reel = Join-Path $root 'Review\Animatic'
$review = Join-Path $root 'Review\First screening'
py -3.11 hidden_hours/watch.py --map $map --reel $reel --out $review
if ($LASTEXITCODE) { throw 'Read the failed check before continuing' }
py -3.11 hidden_hours/continuity.py --map $map --reel $reel --out "$review\Continuity"
if ($LASTEXITCODE) { throw 'Inspect the decoded image continuity' }
```

[watch.py](watch.py) verifies the map hash, continuous picture ranges, duration of the mix and exact landing sample against `audit.json`. It runs the installed [MotionMaxxing](../film/MOTIONMAXXING.md) inspection with the expected duration, audio and actual cuts. Read the sheets under **Look** and the [continuity report](CONTINUITY.md) under **Continuity**. Inspect the frames around every cut and view each transition at speed. The new macro begins at movie offset 609. The first grip is 682 and the wide recovery is 710. In the 287-picture proof the equivalent offsets are 141, 214 and 242.

## Scrub the local Remotion player

The [EveryInc checkout](../film/PRODUCT-LAUNCH.md) on the PC already includes Remotion. Supply its path in `$everyInc`. The two generated entry files provide the picture size, frame rate, duration and detail ranges without access to the private transcript. The player directory has one hard link to the local movie. Keep this directory private. Leave the existing starter, other review entries and their dependencies intact.

```powershell
$guard = (Resolve-Path film/remotion/loopback.cjs).Path
$section = 'HiddenHoursFirstScreening'
$entry = Join-Path $everyInc "src\$section"
if (Test-Path -LiteralPath $entry) { throw 'Choose a new section for this screening' }
Copy-Item -Recurse -LiteralPath "$review\Entry" -Destination $entry -ErrorAction Stop
Push-Location $everyInc
try {
    node node_modules/typescript/bin/tsc --noEmit
    if ($LASTEXITCODE) { throw 'Check the TypeScript report before watching' }
    node --require $guard node_modules/@remotion/cli/remotion-cli.js studio "src/$section/Viewer.tsx" --ipv4 --disable-git-source --public-dir="$review\Player" --no-open --port=3051
} finally {
    Pop-Location
}
```

Verify that Studio is bound only to `127.0.0.1` on the selected port and open `http://127.0.0.1:3051/The-Hidden-Hours` on that PC. **Detail** contains one view per chapter and short views around the action markers. Use **Launch-04** to check the branch release, **Contact-05** for the slow footfall, and **Shot-05** for the cut back to the perched bird. Check the continuous view for both sides of any edit. Stop the new Studio process with Ctrl+C after review.

The **Lines** folder in a MapV2 screening contains **Line-01** through **Line-30**. Each view starts half a second before the supplied line and ends half a second after its final group, clipped at the beginning and end of the movie. Try **Line-08** to check the wing crossing through the edit. The player gets only numbers and times for these sections. The [Blender vocal index](TIMELINE.md) gives the actual camera object names.

Keep the actual media, word timings, reports, contact sheets and local player entry outside shared source. For the final check, set `$reel` to `$root\Delivery\Viewing` and use a new section and a fresh review folder.
