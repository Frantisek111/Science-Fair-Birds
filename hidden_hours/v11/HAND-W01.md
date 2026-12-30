# Hands W01 | Windows technical review

**Contact revision required.** All five studies built, reopened and rendered. The phone poses contain hand-to-hand intersections missed by the device checks. The right thumb passes through the analytical laptop deck during the Enter stroke. These stills isolate the hands and cuffs. No physical devices, display, sensor image or room were loaded.

## Phone at 75 mm

![Approach at 1212](review/hand-w01-1212.jpg)
![Contact at 1214](review/hand-w01-1214.jpg)

The left thumb opposes the index with a middle pad underneath. The right index extends toward the glass while the remaining fingers fan out. The division of support and tap agrees with the two-handed index condition in [Lehmann and Kipp, figure 1](https://michaelkipp.de/publication/LehmannKipp18.pdf#page=3). The right thumb crowds the left thumbnail. The left supporting digit bends abruptly and the right webs have sharp grooves. The cuff meets the right wrist continuously. The lower crop hides the left wrist. Neutral light leaves the dorsal surface very smooth and the pale nail edges stand out sharply.

The saved device measurements give **no review flags** from 1211 through 1215. Right index gaps to the glass in order were 5.8765, 2.1395, 0.3229, 0 and 0 mm. The target error was zero to reported precision. At both 1212 and 1214 the left thumb gap was +0.0041 mm and the left index and middle gaps rounded to zero. Thumb lateral errors were 0.0340 and 0.0339 mm. Right index lateral error was 0.0001 mm in both. The nearest case vertices were on skin. The saved minimum alone does not quantify nail clearance.

| Picture | Left / right case mm | Left / right desk mm | Right deck mm | Skin pairs | Left thumbnail vs right skin pairs |
|---|---|---|---:|---:|---:|
| 1212 | 0 / 2.140 | 20.790 / 37.822 | 184.145 | 68 | 138 |
| 1214 | 0 / 0 | 20.785 / 38.817 | 196.316 | 80 | 82 |

Reopened the saved studies read-only with scripts disabled. Built world-space BVH trees from evaluated polygons for seven visible meshes per hand and checked every opposing pair. The last two columns count overlapping polygon pairs. They measure neither penetration depth nor distinct collision sites. The overlap around the thumbs is real. Clear the right thumb while retaining the index target and the three left contacts. Same-hand crossings and between-frame clearance remain unverified.

## Desk at 60 mm

![Enter at 1382](review/hand-w01-1382.jpg)
![Release at 1396](review/hand-w01-1396.jpg)

**Right deck warning at 1381, 1382 and 1383.** A separate read-only check of the reopened 1382 study used the footprint, well exclusion and 11.5 mm top plane from `interaction.py`. The lowest right skin vertex at 1382 was evaluated ID 16912 at world XYZ (126.4475, -19.4511, 9.1283) mm. Its only positive weight was `Thumb 3` at 1.000. The minimum had the same XY at both adjacent pictures. Raise or rotate the distal thumb clear of the deck while holding the index on the moving cap.

| Picture | Right deck mm | Skin vertices below deck | Right desk mm | Enter mm | Right Shift mm |
|---|---:|---:|---:|---:|---:|
| 1381 | -0.872 | 147 | 10.628 | 0 | 8.631 |
| 1382 | -2.372 | 368 | 9.128 | 0 | 7.131 |
| 1383 | -1.622 | 259 | 9.878 | 0 | 7.881 |
| 1396 | +4.691 | n/a | 16.191 | inactive | 12.974 |

The Enter pad lateral error was 0.0001 mm through the three loaded pictures. At 1396 the right pad hovered 12.9739 mm above Right Shift with zero reported lateral error. The released study had no flags at 1395–1397. Left cuff clearance to the desk was 20.065 mm and left skin clearance to the case was 131.770 mm throughout both desk studies. The right case gaps were 292.785 and 302.418 mm at 1382 and 1396.

The desk lens shows the curled right hand low at picture right. The wrist is cut off, the left hand is outside the gate and the index contact surface is hidden. The thumb splays away from the curled fingers, but the release silhouette changes little. Compare the independent little finger and thumb postures in [the keyboard study, figure 6](https://stacks.cdc.gov/view/cdc/185811/cdc_185811_DS1.pdf#page=9). The isolated lens cannot establish a plausible key shadow or the full wrist transition.

## Neutral pair

![Open hands from above](review/hand-w01-open.jpg)

The dorsal view shows five distinct digits on each side, inward-facing thumbnails and continuous ribbed cuffs. The digit lengths and splay follow the [Studio intake](HAND-INTAKE.md). The mirrored spacing, smooth knuckles, pale uniform plates and nearly identical sleeve folds make the pair look stiff. The neutral pose does not run device contact checks. No visible exposed wrist cut or failed topology guard. No anatomical approval is implied.

## Reproduction and integrity

Clean isolated Windows Science-Fair-Birds checkout `indy/video/frantisek111` at `0687ccf2d5d8f531961b06a3b59f95dba3016bac`. Verified the private Studio bundle, Blender 5.1.2 and Cycles OptiX on NVIDIA GeForce RTX 4060 Laptop GPU, driver 617.14. Available at start were 8.74 GiB of 31.7 GiB RAM, 5565 of 8188 MiB GPU memory and 87.2 GiB free disk. HIP discovery warned during startup. OptiX ran and all five processes exited zero. Used indy-team-rules, indy-vault, cinematic-film and verify-and-stop.

Each study had 23 objects and 15 meshes. The saved pose summaries survived reload for all four animated studies. Verified MapV2 identity, 36 source hashes per receipt, project and RGB16 PNG digests, 1600 x 670 resolution and disabled words. Only full-width JPEGs at quality 97 with 4:4:4 sampling and this report enter Git. Checked for EXIF, comments, profiles and source metadata.

| Folder under `Film/V11/Tests/Hand01/` | Project | PNG | Build and reopen s | Render s |
|---|---|---|---:|---:|
| 1214 | phone.blend | 001214.png | 5.909 | 1.351 |
| 1212 | phone.blend | 001212.png | 7.399 | 1.197 |
| 1382 | desk.blend | 001382.png | 5.056 | 1.039 |
| 1396 | desk.blend | 001396.png | 5.163 | 0.905 |
| open | desk.blend | 001396.png | 2.906 | 1.300 |

Each folder includes `study.json`. Console and memory logs sit alongside the folders. Use the private root and executable from [STAGE.md](STAGE.md). These commands record the original serial run. Choose unused folders for future checks.

```powershell
$base = @('--background','--factory-startup','--disable-autoexec',
          '--python-exit-code','1','--python','hidden_hours/v11/stage.py',
          '--','--home',$homeFilm)
& $blender @base --out Tests/Hand01/1214 --width 1600 --samples 16 --component hands --light neutral --sharp --kind phone --frame 1214
& $blender @base --out Tests/Hand01/1212 --width 1600 --samples 16 --component hands --light neutral --sharp --kind phone --frame 1212
& $blender @base --out Tests/Hand01/1382 --width 1600 --samples 16 --component hands --light neutral --sharp --kind desk --frame 1382
& $blender @base --out Tests/Hand01/1396 --width 1600 --samples 16 --component hands --light neutral --sharp --kind desk --frame 1396
& $blender @base --out Tests/Hand01/open --width 1600 --samples 16 --component hands --light neutral --sharp --kind desk --frame 1396 --open-palms --camera 0 -0.235 1.335 0 0 0.061 0 0 0.061 60 14
```
