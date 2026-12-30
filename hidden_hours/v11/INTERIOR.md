# The observation desk · Windows inspection

The [study driver](STAGE.md) calls [interior.build(ctx)](interior.py) once
for either indoor view. Use the clean V11 1068 sensor photograph and its
matching receipt. Both devices are present in both views, including their
reflections. Use `--component all` for the [anatomical hands](HUMAN.md) or
`--component desk` to isolate the room. [W01](ROOM-W01.md) records the first
Windows images and gaps. The revised surfaces, new cameras and hand poses
still need an integrated Windows comparison.

## Physical controls

The owner of each motion is listed below. All anchors have unit scale.
Coordinates are metres. [interaction.py](interaction.py) supplies the poses
and absolute picture numbers for both the hardware and the hands.

| Room field | Surface and editable controls |
|---|---|
| `case`, `band`, `back` | [devices.py](devices.py) keys the centre of the 75 × 157 × 10 mm fitted case. The flat grip sides reach above the opposing pad centres. Buttons sit at positive local Y. The rear lens rings clear the desk. |
| `phone`, `screen` | These two empties sit on the outer glass at its active centre. X points right, Y up, Z out. The moving phone uses `GLASS_LOCAL`. The open laptop uses `SCREEN_LOCAL` under `hinge`. |
| `glass`, `cover` | The physical plates extend from −0.45 mm to 0 in the respective mounts. The fingertip touches the outside. The masks have 8 mm and 3 mm active corner radii. |
| `displays` | [displays.build](displays.py) receives the two empties once. The artwork spans −0.77 to −0.53 mm with −0.65 mm as its centre. The backplane ends at −0.84 mm. Keep the two [display fonts](DESIGN.md) external. |
| `deck`, `trackpad`, `bed` | The palm and pad tops sit at Z 0.0115. The key well is cut through to the dark upper face of the lower housing at Z 0.0078. |
| `keys`, `switches`, `scissors` | All 78 independent caps pivot at their top centres. Matching sizes share mesh data. Ink is attached to each cap. The three recorded keys move 1.5 mm. Their domes compress while rigid paired levers rotate and their ends slide under the hollow caps. `enter` is the same object as `keys["Enter"]`. |

The contact centre on each moving key stays free of raised lettering. The
printed marks use Blender's built-in outlines and four shaped arrows. Use
the [interaction guide](INTERACTION.md) for all grip targets and event cues.

## Surface and light

[desk.py](desk.py) reads three verified [Wood Table 001](https://polyhaven.com/a/wood_table_001)
maps from `Film/V11/Library/wood_table_001`. See [the intake](WORKSPACE-INTAKE.md#desktop-wood)
for publisher credit, file sizes and hashes. The 8192² diffuse is sRGB.
The 4096² roughness and tangent OpenGL normal are Non-Color. One repeat is
1.5 m, with V along the long side of the table. W01 shows red streaks and a
broad varnished reflection. The new material mixes 48% luminance into the
scan before a near-neutral oil tint. The roughness map now spans 0.342–0.598
and the coat weight is 0.039. Compare grain in shadow and under the window.
Leave all three maps registered when adjusting the stain.

The veneer and nine edge plies share a bore. The 1.9 mm radius jacket rests
on the wood, rises 0.36 mm to the rolled rim and turns down inside it. In
the field notebook, a 0.16 mm ribbon leaves the gap between sections four
and five and bends onto the worktop. Look for an unbroken elastic over both
ends, a soft highlight on the bookcloth, leaf edges in shadow and two fine
rolled rims on the pencil ferrule. The book has no entries.

Compare the long highlights in [Daniel Thomas’s overhead photograph](https://unsplash.com/photos/person-using-macbook-pro-on-black-table-gWlBxOAgXgQ)
and the pad edge by the hand in [Lilly Rum’s phone photograph](https://unsplash.com/photos/person-holding-smartphone-and-laptop-15YTRXKuJ14).
The laptop has horizontal brushing, a brighter cut on the existing palm
bevel and a polished bevel around the etched pad. A small change in roughness
at the finger seat varies per cap. Contact height and travel stay fixed.
The open lid has a 1.30 mm rebate above the hinge axis. In a YZ
section at X 160 mm, check the 0.86 mm radius shaft inside the 0.92 mm bore
and the 3.50 mm outer radius against the saddle at Z 8.50 mm. The bearing is
modelled for this fixed angle. Closing the laptop is outside the study.

The left opening and brass lamp follow the centres of the winter window
and linen lights in [cinema.py](cinema.py). The default return is near the
window. Glass uses IOR 1.47 with real transmission.
The practicals add apparent brightness on camera and glossy paths. The
shade lets shadow rays reach the area light, which already represents the
softened output of the lamp. Check reflection strength in the day setup.
No person or room photograph supplies any part of the reflection.

## Verification on the PC

Use the [Windows study recipe](STAGE.md) in a fresh directory for each
inspection. Record the revision, project, PNG, study.json, timings, peak
memory and any failures. The `Desk | Surface datum` empty stores measurements
of the selected picture. [interior.measure](interior.py) reads evaluated
meshes and transforms. It checks display depth and orientation, the case,
worktop and controls, every cap and the moving switches. It also casts rays
at the three grip targets, tap and N, T and Enter seats. A deviation above
0.003 mm fails the construction check. At full travel the skirt should clear
the bed by 1.15 mm. The independent hand report measures actual skin gaps.

Repeat the two-process [W01 procedure](ROOM-W01.md) in fresh folders, with
daylight, 1920 width, 20 samples, zero shutter and `--maps 2048` on reopen.
At 1212 (75 mm) and 1396 (56 mm), compare `--room-return corner` with
`--room-return wide` under the same lens and focus. See [DESIGN.md](DESIGN.md)
for the glare and label checks. W01 used a different desk lens, so a change
from W01 alone cannot isolate the finish. Inspect 1214, 1235 and 1382 with
the default return. Look for an unobscured thumbnail, a legible accepted row
and **Demonstration data**, faint room reflections without doubles, clean
edges on the coloured glass and contact shadows around fingers and keys.
Check the full tap at 1214, the matched grip at 1255 and 1256, the set-down
at 1281, the N and T cues and the presses at 1382 and 1761. Inspect at least
one picture before and two after each stroke, including return travel.

Repeat the focused W01 key profile with hands at
`--kind desk --frame 1382 --camera -.215 .010 .052 .1564 .050 .0113 .1564 .050 .0113 100 18`.
Check the pressed skirt and finger shadow against the earlier image. Watch
for sparkles in the brushing or a distracting polished spot on every key.

These optional diagnostic views use `--sharp` and the normal capture argument.
Use them only at the indicated poses. The room measurements do not check
the bearing clearance, cable tangency or book seams. Inspect the reopened
meshes in section if a gap is unclear. Recheck the delivery lens afterward.

| Subject | Extra stage arguments |
|---|---|
| Resting handset and desk grain | `--kind phone --frame 1105 --camera -.19 -.302 .465 -.208 -.052 .01 -.208 -.052 .01 43 12` |
| Tap in profile | `--kind phone --frame 1214 --camera -.430 -.164 .224 -.184 -.098 .198 -.184 -.098 .198 86 14` |
| Rear lens recess, isolated | `--kind phone --frame 1212 --component desk --camera -.279 .218 .045 -.204 -.066 .226 -.204 -.066 .226 64 14` |
| All caps and speaker bores | `--kind desk --frame 1396 --camera .035 -.018 .523 .035 .052 .011 .035 .052 .011 45 14` |
| Enter at bottom travel | `--kind desk --frame 1382 --camera .301 -.038 .052 .15644 .05 .0113 .15644 .05 .0113 88 17` |
| Right bearing, connector and deck edge | `--kind desk --frame 1396 --component desk --camera .386 -.180 .084 .154 .103 .012 .160 .120 .012 95 18` |
| Elastic, marker and paper | `--kind desk --frame 1396 --component desk --camera -.350 -.240 .130 -.306 .122 .011 -.306 .122 .011 70 16` |
| Jacket crossing the ferrule | `--kind desk --frame 1396 --component desk --camera .511 .203 .034 .390 .300 .001 .390 .300 .001 95 16` |

Compare the delivered stills and native crops with the references in
[INTERACTION.md](INTERACTION.md) and [the hand study](refs/HANDS.md).
Check for clipped screen corners, marks under the pad, missing glyphs,
intersecting hardware, desk penetration, drifting shadows and any face in
reflection. Retain the clean study and issue list for Mark's review.
