# A day at the same perch

The near eye stays above the same rail in three returns to the garden. A slow diagonal dolly brings the camera a little closer between visits. On the fourth cut the rail is empty. Follow the focus from the departed eye towards the feeder glass while the camera retreats to reveal the cabinet. A 96 mm lens at f/16 on a 36 mm gate keeps the perch, feathers and approaching roof in context. The consumed grain stays out of the tray and the two earlier disturbances remain in the frost.

The sweep is an edited passage of daylight. The direction turns by 0.34° per picture, including the two indoor shots. The sun and environment turn together, keeping the elevation of the original [winter sky](LIGHT.md). These are artistic choices with no astronomical or research significance. Every illustrated visit and all [hourly records](BY-HOUR.md) use demonstration data.

| MapV2 pictures inclusive | Camera | Inspect | Exposure trial |
|---|---|---|---|
| 1553–1617 | visits | 1575 dipped bill, 1583 blink, 1599 after the turn | −0.47 EV |
| 1618–1667 | phone | Second alert and its disclosure | Use the [room comparison](ROOM-W02.md) |
| 1668–1736 | visits | 1688 far look, 1703 near look, 1710 delayed tilt | −0.21 EV |
| 1737–1784 | desk | Key contact and new example entry | Match the previous desk light |
| 1785–1871 | visits | 1796 housing, 1825 raised eye, 1871 cut out | −0.52 EV |
| 1872–1952 | dusk | 1872 empty perch, 1911 focus on glass, 1922 and 1952 cabinet edges | −0.95 EV |

## Compare on Windows

Use the [study procedure](STAGE.md) and a fresh folder under Film/V11/Tests. First compare all four outdoor cuts at −0.36 EV for a common baseline. Try the individual offsets only if the pictures warrant them. Keep one weather setting across the day. The first example uses the launch garden's thin cloud. In an isolated shot switch to neutral or rake with the grip component for the occupied perch or product for the empty one. Keep the authored camera and omit weather controls when isolating.

```powershell
& $blender @base --kind visits --frame 1575 --component all --light day --weather veil --exposure -0.36 --samples 20 --width 1920 --shutter 0 --build-only --out Tests/Visits01/DipBuild
if ($LASTEXITCODE) {throw 'Inspect the build log'}
$develop = (Resolve-Path 'hidden_hours\v11\develop.py').Path
& $blender --background --factory-startup --disable-autoexec --python-exit-code 1 -t 3 --python $develop -- --home $homeFilm --input Tests/Visits01/DipBuild --out Tests/Visits01/Dip2048 --maps 2048
if ($LASTEXITCODE) {throw 'Inspect development before continuing'}
```

Check the reopened study.json field `visit_survey`. Its frame keys give the direction of the distant light on either side of the photographed pose and at the centre. The gate coordinates run from the bottom left. Positive focus errors are farther away. Compare the projected rail and lens positions across 1871 and 1872. Inspect the [bird's eyes, feet and bill](BIRD.md#three-daylight-visits) against the actual surrounding geometry. Look for an unexpected gap on a contact shadow or a repeated food transfer. Check that the pull reveals the whole roof, does not intersect the planting, and leaves room around the feeder silhouette.

## Voice and cuts

Keep each lettered study separate on the owner's PC. Use the same options with `--words` and the [paired comparison](TYPE-W01.md). The first outdoor phrases sit above the tail in three different positions. Across the indoor inserts keep the current phrase age and spacing, using the other lens's composition for that side of the cut. In the retreat the larger type occupies the left of the clearing. Check supports behind the letters, every open counter and the first visible frame after each cut. Preserve the instrumental gaps and separate clean capture.

The comparison is still pending. No sequence or full render is requested by these commands.
