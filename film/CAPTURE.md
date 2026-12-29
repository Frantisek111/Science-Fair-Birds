# Capture and the Eurasian robin

The feeder sees a bird before its feet reach the rail. The camera catches a glint of light. For a moment the wing feathers separate, the toes open and the camera moves around the bird. The light recedes as the bird lands, seeds lift and the eye carries us into the Birdfy screen. The student puts the phone down and records the visit.

Play `robin.mp4` or `robin-portrait.mp4` on the Windows PC. Compare it to the earlier blue tit in `capture.mp4` or `capture-portrait.mp4`. Both use the same eight seconds of music, with the original vocal timing. Listen for the accent while the bird is still in the air.

| Blender frames | What to look for |
|---|---|
| 1–22 | The words are already behind the bamboo feeder. |
| 23–48 | Track the approaching bird against the night trees. |
| 49–57 | The motion slows as the feeder lens comes into view. The glint peaks on frame 57. |
| 57–77 | The bird moves at 16% speed as the camera passes the raised flight feathers. Look for the wrists flexing and the claws opening. |
| 77–85 | The bird returns to normal speed, and the feet meet the bamboo on frame 85. |
| 86–112 | The breast compresses, the grains jump and the wings fold. |
| 113–185 | The same eye appears in the live view. The fingers slide back as the phone settles beside the notebook. |
| 186–240 | The ballpoint marks the row for Eurasian robin or Blue tit. |

## What moves at each speed

The camera, sung words and recording keep a common 30 fps clock. The bird has its own animation time, exposed as **Flight clock** on **Flight path**. The slowest 20 frame intervals span 3.2 frames of the bird's motion. Each output frame computes a fresh pose in 3D. A smooth velocity curve takes eight frame intervals to enter slow motion and another eight to leave it. The seed kick uses the same clock as the bird.

The light is a small reflection on the modeled objective and a short pulse from its position. It is an artistic cue for detection. The [supplied robin](ROBIN-ASSET.md) uses its own flight, landing and idle poses. The earlier blue tit’s landing posture draws on this [photograph of a blue tit using a feeder](https://www.nationalgeographic.com/animals/article/how-to-set-up-bird-feeders). The [field guide](https://www.rspb.org.uk/birds-and-wildlife/blue-tit/) helps distinguish the crown, pale cheek and dark eye stripe.

## Check a new build on the PC

Use the [Windows build commands](README.md#rebuild-on-windows) with `--study robin --model "$model"`, once per format in a fresh directory. Add the checked local caption file for the movie projects. Make separate clean copies without words. Keep all robin proofs and assets on this PC. To repeat the earlier blue tit comparison, use `--study capture` alone and substitute `capture` for `robin` in the checks below.

The example below assumes the clean projects are in `$out`. The preview program checks the markers, airborne position, lens framing, wing motion, speed change and foot contact in addition to the hand, ink and eye tests. It checks the original rig, the five packed maps and the journal label in the robin projects. Use `--measure-bird` to count geometry after the Blender modifiers.

```powershell
foreach ($name in 'robin','robin-portrait') {
    & $blender --background --factory-startup --disable-autoexec (Join-Path $out "$name.blend") --python-exit-code 1 --python film/preview.py -- --frames 0 22 35 48 55 56 60 66 76 81 84 89 111 112 139 171 221 --width 960 --samples 5 --measure-bird
    if ($LASTEXITCODE -ne 0) { throw "Inspect $name before export" }
}
```

These inspection offsets start at zero. Pay special attention to the far wing and tail during the arc, the space between the lettering and raised wing, then the small catchlight on the eye across offsets 111 and 112.

After visual approval use the [same movie and playback workflow](PROTOTYPES.md) on the captioned cameras. Run the new pair through the installed MotionMaxxing checks, with the original recording and a separate private folder for review.

```powershell
py -3.11 -X utf8 film/screen.py "$movies" "$music" --out "$proof" --start 4.000 --study robin
```
