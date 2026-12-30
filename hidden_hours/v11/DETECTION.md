# Through the feeder lens

The last [feeding camera](FEED.md) racks from the eye to the glass. The off-axis macro then closes the distance, cuts to the other side of the glass, and resolves on the iris. At 1068 the subject stops. The next phrase appears in space behind the captured bird and carries into the [phone scene](DESIGN.md). No lamp, screen effect or invented feature signals the detection.

| Absolute pictures, inclusive | Study | Lens and action |
|---|---|---|
| 943–998 | lens | A 100 mm macro at f/18 approaches the convex front element from the open cheek. The focal plane moves from the barrel lip to the glass. Leave the left of the frame for the voice. |
| 999–1067 | record | A 13 mm equivalent field at f/9.5 starts with the focus slightly past the iris. Its physical viewpoint, one millimetre in front of the glass, stays fixed. The focus correction is editorial. |
| 1068–1093 | record | Frozen photographic subject. Keep zero shutter. The words continue on their original clock. |
| 1068 only | capture | Separate clean study for the indoor screen. Leave all word options off. The phone builder accepts only the complete outdoor study and its matching receipt. |

The cut at 999 and capture at 1068 preserve the tested 07 offsets 56 and 125 in MapV2. The earlier picture numbers in [the archived exterior checks](../EXTERIOR-CHECK.md) belong to the previous clock. Keep all earlier bird renders out of the phone.

## One instant, two clocks

[detection.py](detection.py) rebuilds the subject from the original three pictures around the exposure, including the handles on both sides. A [Blender Limits modifier](https://raw.githubusercontent.com/blender/blender/v5.1.2/source/blender/blenkernel/intern/fmodifier.cc) with maximum X set to 1068 clamps evaluation time on the moving objects and shape keys in the subject. Their keys remain editable. This holds even the flakes visible between the limbs. The camera, focus marker and [vocal pages](lettering.py) have independent animation. Compare the projected sizes of the outgoing and incoming letters at 998 and 999. One page keeps its age and spacing across two separately mounted sets of letters.

After reopening, `detection_survey` gives the normalized positions of the iris, bill and glass in front of the lens and their signed distance behind the focal plane in millimetres. At the macro, five rays target the glass centre and four points 4 mm from the axis. The first hit on the central ray must be the convex objective. Inspect every other obstruction. In the reverse view check the original eye position and focus. After the capture the study verifies the time cap on each animated subject channel and compares its value at 1068 and 1093.

## Windows comparisons

Follow [STAGE.md](STAGE.md) in a clean, matching Windows checkout. Work only in a fresh private `Tests/DetectionNN` folder. Use one guarded process at a time. For an isolated geometry check choose `--component grip --light neutral` at 971, 998, 999, 1068 and 1085. Use the kind in the table. Include a separate clean capture 1068 at matching settings. Compare the light through the lower lip with the [installed view](refs/BAMBOO.md) before choosing the daylight angle.

For the integrated photographs use `--component all --light day --weather veil --width 1920 --samples 20 --shutter 0 --build-only` for each stage and a separate fresh Blender process with `-t 3` before `--python` for each development at `--maps 2048`. Match all weather and reflection options between prints. Check 951, 971, 998, 999, 1019, 1067, 1068, 1085 and 1093. The near iris, plumage, falling snow and rail in the held views should match the clean 1068 exposure. Compare geometric landmarks separately from small Monte Carlo differences.

Use new builds with `--words` and the [paired private comparison](TYPE-W01.md) at 971, 998, 999 and 1085. Inspect the letter outlines, physical obstruction and visibility over the cabinet, then against the branches on the opposite side. Check 1068 remains a gap. Inspect the final response against the first phone frame. Only the original unlettered `capture` exposure belongs on the handset. Keep the song, voice, private studies and all lettered prints on the owner's PC.

These are study instructions. The Windows comparison must precede selection.
