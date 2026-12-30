# The two-minute song edit

The owner supplied 30 time-coded lines. The last line begins 116.15 seconds into the approved recording. **MapV2** fits the complete set inside 120 seconds at 24 fps. It plays one continuous passage at the original speed. The earlier [MapV1](TIMING.md) remains the reference for the [landing prototype](SCREENING.md).

## What stays in sync

At 48 kHz one picture spans exactly 2,000 stereo sample frames. The new start is 800 samples, or 1/60 second, into the decoded audio. The flight edit moves 34 pictures later, exactly recovering the 68,000 samples added before it. This keeps the original launch, contact, bite, capture, main notification, phone tap and first Enter stroke on the same recorded sounds. The complete window is 5,760,000 stereo sample frames. A 10 ms fade at the head finishes before the first supplied line. The final 120 ms fade follows the [last measured energy](LINE-CHECK.md).

| Moment | File | Blender frame in file | Global PNG number | Blender frame in full edit |
|---|---|---:|---:|---:|
| Launch | 04 | 22 | 000489 | 490 |
| First grip | 05 | 74 | 000682 | 683 |
| Wide recovery | 05 | 102 | 000710 | 711 |
| Bite | 06 | 80 | 000834 | 835 |
| Feeder photograph | 07 | 126 | 001068 | 1069 |
| Phone tap | 08 | 121 | 001214 | 1215 |
| Enter | 09 | 127 | 001382 | 1383 |
| Departure | 12 | 210 | 002582 | 2583 |
| Title begins | 12 | 305 | 002677 | 2678 |

## Build the clock once

Use the approved private Windows recording as `$music`. Work from the matching checkout with Python 3.11 and FFmpeg on the process path. Choose a fresh private destination if the edit already exists.

```powershell
$homeFilm = Join-Path $env:USERPROFILE 'Videos\The Hidden Hours'
$private = Join-Path $homeFilm 'Private'
$new = Join-Path $private 'MapV2'
py -3.11 hidden_hours/score.py --map "$private\MapV1\edit.json" --lines "$private\OwnerV1\Timing.lrc" --voice "$private\VoiceV1\confirmed.json" --music $music --out $new
if ($LASTEXITCODE) {throw 'Inspect the private timing source and accent measurements'}
$map = Join-Path $new 'edit.json'
$words = Join-Path $new 'words.json'
```

[score.py](score.py) reads the supplied UTF-8 lines and preserves the spelling, punctuation and order of all 194 words. Each supplied onset goes to the nearest picture with a maximum rounding error of 20.83 ms. A line can have several short groups of text. Inside a line, a nearby matching reading from the local recording can refine an editorial change. Where the recording lacks a reliable match, an accent near the planned phrase break guides it. The owner supplied line starts. **Interior changes and ends are estimates.** The text always comes from the owner's file.

The private `markers.csv` lists camera, event and phrase positions without words. The `sections.json` arrays are local first picture, exclusive stop, midpoint, line number and group number in that order. The [type parser](type_design.py) reads the private `words.json` back before accepting the map. Every group must cover exactly the intended pictures through cuts, without doubling or losing a word.

## Inspect the moving text

For a revised edit, make a fresh [set of cameras](CAMERAS.md). For each camera, include every section midpoint when calling `inspect_shot.py -- --type-rays 32 --frames …`. Render the same positions and inspect the actual silhouettes, especially the pale sky behind 04, the seed against 06, the phone glass, chart and closing card.

The [early trial](WING-CHECK.md) moved a phrase by eight pictures. In [V8](ANIMATIC.md) the tip of the wing covered up to 3.59% of the projected letter strokes after weighting for feather opacity. The [native check](MASTER-FRAMES.md) found the wing tips inside the frame on picture 608, before the cut to the feet at 609. In the full edit, step through Blender frames 609–610 to check this transition. The phrase continues on two separate text objects listed under **L08.2** in the [vocal index](TIMELINE.md).

Keep the screen photograph clean. Check the first grip at movie time 28.417 s and source sample 1,364,800. Leave the extended vocal break around the start of the chart free of type. At the end, give the voice the high part of the landscape and leave the three title lines clear below. Retain the previous proof, recording and input files unchanged.
