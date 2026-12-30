# Words at the depth of the subject

`stage.py` leaves every view clean unless the operator chooses `--words`. The [feeder capture](STAGE.md) remains clean in all cases. Render the vocal studies privately on the Windows computer. Keep all files with lettering in the private V11 tree, including project files, stills, sound and previews.

## Source and clock

The builder rechecks the supplied line digest against the local MapV2 edit, then audits the sixty-two entries in the private words file against the original 30 lines. It rejects changes to wording, phrase order or the six special holds. It preserves case, punctuation, and the original order when choosing a line break. The onsets come from the supplied timestamps rounded to 24 frames per second after the 800-sample trim. The interior divisions remain editorial timings. No missing words are inferred. The first picture of each page is inclusive and its stop is exclusive. A camera cut keeps the page's original age.

## Shooting plan

Use the PowerShell setup in [STAGE.md](STAGE.md). Use a new folder for each attempt. First compare neutral outline and photographic depth, then inspect the same composition with the real environment.

```powershell
& $blender @base --kind flight --component bird --light neutral --words --frame 574 --out Tests/Type01/Flight --samples 16
& $blender @base --kind feet --component grip --light neutral --words --frame 683 --out Tests/Type01/Foot --samples 16
& $blender @base --kind product --component all --light day --words --frame 243 --out Tests/Type01/Feeder --samples 24
```

| Camera | First check | Composition to examine |
|---|---:|---|
| Garden | 100 | Letters stand among the branches, well clear of the distant feeder |
| Product | 243 | Upper left with the last strokes crossing the cabinet edge |
| Portrait | 411 | Pale strokes sweep over the space beyond the nape, eye unobstructed |
| Approach | 574 | Rising wing separates foreground and the second phrase |
| Foot | 683 | Upper left behind the tarsus, beside the moving chips |
| Phone | 1212 | Beside the lifted handset without touching the notification |
| Desk | 1396 | Beyond the lid while the selected cell remains unambiguous |

At 640 the group should be empty. Check that the reveal resumes at 668 and the first impact remains at 682. Test both sides of 609 in the moving sequence. The future shot builder must use the same camera setup that supplies the lettering.

## Editing the composition

In the collection **Voice | In the scene** each object is a native Blender font curve with an external Segoe UI face. Its name contains the line and part numbers. In `lettering.py`, use `_MARKS` to choose a different treatment for the current page. Edit `_LAYOUTS` to change the left, bottom, right and top of the composition measured in fractions of the image. Offset is in metres behind focus. Change the camera or the available opening before increasing the light output. Segment timing, letter spacing, location, orientation, size and the shader reveal are editable keys. The reveal measures local outline position, so it travels in the plane of the letters through a lens move. A world anchor at the midpoint supplies parallax, held within a fraction of the frame.

The reopened `study.json` reports the layout, projected bounds and the number of 72 cap samples hidden by geometry. Samples follow cap triangle area and exclude the interiors of counters. They see geometry before material transparency, the travelling reveal, refraction and defocus. A low coverage count alone cannot guarantee a readable word. Inspect the full picture for actual contrast, body outlines, half-formed letters and focus, then play the nearby pictures on the PC. Never share a vocal study as a clean camera capture.

## Read the same photograph twice

Follow [the paired exposure procedure](PLATES.md) with a new study. Each of the 72 existing ray tests now records its position on the film gate in the private assembly receipt. After inspecting both renders, use the existing Windows Python, NumPy and FFmpeg on the PC.

```powershell
python hidden_hours/v11/plate_read.py --home $homeFilm --lettered "$v/Lettered" --clean "$v/Clean"
if ($LASTEXITCODE) {throw 'Inspect the pair before judging the words'}
```

The reader checks the saved assembly and edit, the lettered and clean receipts, their folders and the two photographs. It reads both RGB16 images unchanged. At each location it measures the signed median difference across a 3 × 3 pixel patch. Positive values mean the stroke is brighter than the underlying scene. Values are display codes on a scale of 0 to 255. They use the weights in [PLATES.md](PLATES.md). There is no physical luminance calibration.

* **visible** and **hidden** separate the unobstructed sites from geometric crossings. **clipped** counts points too near the frame edge to measure. These three counts should total 72.
* **thirds** runs from left to right across the projected outline. Compare **n** visible patches to **all** sites in that third. A small end stroke can disappear behind a twig even if the whole phrase reads brightly.
* **clean_background** measures the surfaces under the visible strokes. Compare **p10** and the lowest visible difference to **off_letter_abs_p90**, a rough estimate of change outside the outline. Outlying values can include reflections or a moving shadow as well as render noise.
* **age** counts pictures since the page began. **remaining** includes the current picture. A partially revealed phrase at the opening will have a smaller difference than a held one.

Review the two actual plates at projection size. If white strokes fade against a bright opening, move the phrase onto a darker part of the landscape or shift the branch in the shot. Preserve the subject's silhouette and the vocal time. Diagnose the result again on matched renders. No aggregate measurement certifies a readable line.
