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

## Let the camera pass the words

The standard `--words` build gives most phrases a position, orientation and physical width at the middle of their time in the shot. Each legal line break is measured using the actual Blender curve with the chosen face. The largest fitting lettering wins. The two-line choice has to clear the minimum size relative to a single line. Both printed lines still belong to one cue.

The vertices at the four outside corners of this print are projected through the camera at every whole picture in the phrase. The movement allowance is 5.1% of the gate width and 6.9% of the height beyond the designed box. The border stays clear by at least 2.7% horizontally and 4.4% vertically. An additional constraint keeps the nearest corner behind the subject's focus plane. When the shot travels too far for one fixed location, the animation retains as much of the original position, orientation and scale as will fit. One blend factor applies to the whole move. Building just the contact frame still uses the entire relevant interval.

In the study receipt, look for `word_motion`, then `world_fraction` and `lines` on the visible page. A fraction of 1 holds the type in place once its entrance and tracking have settled. At 0 the mount follows the camera. The garden rises into view across an extended beat. The cabinet enters laterally. The flying shot makes a short, faster sweep. A finely restrained entrance over the perch leaves room for the foot to strike. The hand and laptop shots use opposite vertical directions. The original, continuous cue age sets the wipe position across a cut.

For comparison, add `--tracked-words` to an individual private `--words` study in a fresh folder. This uses the earlier line-break estimate and tracking, reported as −1. Match the camera, frame, set, lighting, shutter and output settings. Compare the 574 crossing and 683 grip, then follow 608 and 609 through the cut. At 640 verify that both the vocal collection and the receipt show no active phrase. Check the first and last exposed frame too. The corner projection is a planning check. Occlusion, focus, contrast and motion blur still need the actual exposed image. Keep the comparison switch off for the take.

## Changing lenses in the middle of a phrase

The first Windows print at 574 lost most of the final three characters on the right, although the brighter strokes elsewhere stood out from the background. At 608 and 609 the same page continued at ages seven and eight. Its centre moved 63 px right and 31 px down on a 1920 px gate. Its width changed from 763 to 683 px. On the first macro picture just half of the last character stayed bright.

The [landing views](ANGLES.md) have a separate set of placements in `_LANDING`. On takeoff at 489 the blocked strokes occupied the lower right of the two lines, from 44.8% to 52.3% across the image. Raise the bottom of the block from 48.2% to 55.4% of the gate and keep the last stroke left of 43.2%. At 574 the outer limit is 43.9% of the width. The end of the phrase at the lens change must stay left of 30.9%. For the 128 mm lens use the last visible picture, 608, to set the type. The 100 mm camera uses its first picture, 609. Both cameras share the gate, typeface, slant, spacing and uninterrupted reveal clock. Depth changes from 215 mm behind focus to 16 mm. The tracking settles by picture 607. `--tracked-words` still uses the original placements.

On Windows repeat the private 1920 × 804 neutral prints with 20 samples, zero shutter and the same poses. Compare visible character interiors, the 72 scattered points and the four actual edges. The `register` field should be 608 then 609. Check that the centre moves no more than 4 px and the width changes by less than 1%. Inspect the last three characters of the second word of 7.2 and all four of 8.2, including punctuation as supplied. Check again at the real shutter setting under the winter sky. A narrow bright stroke in a dark gap needs less clearance than a fine stroke against pale snow. The final choice depends on seeing the photographs together.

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
