# Edit the private Blender sequence

Open the verified edit in Blender on the production PC. Move the pointer over the strips and press **Home** to fit the whole film. Do the same over the preview to fit the monitor. **Space** plays the cut. The frame numbers in the editor begin at 1.

| Channel | Material | What to change |
|---|---|---|
| 3 | One PNG sequence per camera cut | Trim a cut or open its source camera to revise the performance, light or 3D lettering. |
| 2 | Packed original effects | Select the strip and adjust its volume in the sidebar. Mute to hear the recording alone. |
| 1 | Packed recording excerpt | Keep at normal speed to preserve the measured cue positions. |

Both volumes start at 1. The files already include the headroom and the outer fades. Keep the two separate tracks together when moving a section. Adding the combined WAV would double the sound.

## Find the important moments

In the 287-picture proof, **22** is the launch, **142** begins the macro, **215** is the first pad contact and **243** begins the wide recovery. The same moments in the [two-minute edit](SCORE.md) are **490**, **610**, **683** and **711**. In the individual 05 camera file the first pad touches at **74**.

### Locate a line in 3D

The full edit has **L01** to **L30** beside the camera and action markers. If two events occur together, they share a marker. Open **The Hidden Hours | Vocal index** in Blender's Text Editor. Search for a number or a word. Read the one-based edit frames on the left. The middle column gives the exact object to find in the Outliner of the indicated camera project.

Try **L08.2**. The first object is **Voice 04 • 0134** in `04.blend`. The same sung phrase continues on **Voice 05 • 0001** in `05.blend`. Adjust both for a wording change, then render the affected pictures. The index is a reference. Only the text objects in the camera files appear in the film. The [earlier proof](TIMING.md) has action markers only.

In Blender's Text Editor, **The Hidden Hours | Source shots** lists each camera file relative to the edit directory. **The Hidden Hours | Robin attribution** holds the artist credit and changes made to the supplied model. Keep both in any review copy. An individual shot project contains the editable animation, materials, lights, camera and letter objects. The timeline plays its rendered pictures, which already include AgX. Leave the timeline's display transform at Standard.

## Build a new edit from checked material

Complete [the assembly](ASSEMBLY.md) first. Use the same isolated Windows checkout, Blender flags, FFmpeg path, private map and film version as [the cameras](CAMERAS.md). Keep `words.json` beside MapV2's `edit.json`. Use a fresh name and point to the matching shot, picture and screening folders.

```powershell
$common = @('--map',$map,'--shots',"$root\Shots")
& $blender @flags --python hidden_hours/timeline.py -- @common --reel "$root\Review\Animatic" --frames "$root\Frames\Review" --out "$root\Edit\Review.blend"
if ($LASTEXITCODE) {throw 'Inspect the review sequence'}
```

After final image rendering and encoding, use the native pictures and matching viewing mix.

```powershell
& $blender @flags --python hidden_hours/timeline.py -- @common --reel "$root\Delivery\Viewing" --frames "$root\Frames\Final" --out "$root\Edit\The Hidden Hours.blend"
if ($LASTEXITCODE) {throw 'Inspect the final sequence'}
```

The script checks the map, shot hashes, frame receipts, music length and landing marker. It creates a new file beside the requested destination, reopens it without project scripts and checks each cut, source filename, line marker and private index. Each packed soundtrack must match its original WAV byte for byte. Blender then mixes them and the script compares timing at four points. It also renders the first picture of each cut, the opening and closing line starts, selected actions and the last picture through the sequencer. It compares those images against the original PNGs at 320 × 134. Only a verified edit receives the requested name.

The audio travels with the edit. The picture strips use relative file paths, so keep the edit and the original frame folders in the same relative positions. Keep the shot files alongside them for revisions. All footage and project files stay on the production PC. Saving a new version of a camera leaves the earlier pictures intact. Render that revision to a fresh sequence folder before updating the edit.
