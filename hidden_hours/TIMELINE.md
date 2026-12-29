# Edit the private Blender sequence

Open the verified edit in Blender on the production PC. Move the pointer over the strips and press **Home** to fit the whole film. Do the same over the preview to fit the monitor. **Space** plays the cut. The frame numbers in the editor begin at 1.

| Channel | Material | What to change |
|---|---|---|
| 3 | One PNG sequence per camera cut | Trim a cut or open its source camera to revise the performance, light or 3D lettering. |
| 2 | Packed original effects | Select the strip and adjust its volume in the sidebar. Mute to hear the recording alone. |
| 1 | Packed recording excerpt | Keep at normal speed to preserve the measured cue positions. |

Both volumes start at 1. The files already include the headroom and the outer fades. Keep the two separate tracks together when moving a section. Adding the combined WAV would double the sound.

## Find the important moments

In the 287-picture proof, **22** is the launch, **142** begins the macro, **215** is the first pad contact and **243** begins the wide recovery. The same moments in the full 110-second editor are **456**, **576**, **649** and **677**. In the individual 05 camera file the first pad touches at **74**. Read [the clock](TIMING.md) to relate the Blender timeline to zero-based picture filenames and music samples.

In Blender's Text Editor, **The Hidden Hours | Source shots** lists each camera file relative to the edit directory. **The Hidden Hours | Robin attribution** holds the artist credit and changes made to the supplied model. Keep both in any review copy. An individual shot project contains the editable animation, materials, lights, camera and letter objects. The timeline plays its rendered pictures, which already include AgX. Leave the timeline's display transform at Standard.

## Build a new edit from checked material

Use the same isolated Windows checkout, Blender flags, FFmpeg path and original map as [the proof](PROOF.md). Complete [the assembly](ASSEMBLY.md) first. Use a fresh name and point to the matching shot, picture and screening folders.

```powershell
& $blender @flags --python hidden_hours/timeline.py -- --map $editMap --reel "$pass\Screening" --shots "$pass\Shots" --frames "$pass\Frames" --out "$pass\Edit\Approach.blend"
if ($LASTEXITCODE) { throw 'Read the failed timeline check before using this edit' }
```

The script checks the map, shot hashes, frame receipts, music length and landing marker. It creates a new file beside the requested destination, reopens it without project scripts and checks each cut and source filename. It mixes the two packed tracks in Blender and compares them with the original mix at four points. It also renders the first picture of each cut, selected action frames and the last picture through the sequencer. It compares those images against the original PNGs at 320 × 134. Only a verified edit receives the requested name.

The audio travels with the edit. The picture strips use relative file paths, so keep the edit and the original frame folders in the same relative positions. Keep the shot files alongside them for revisions. All footage and project files stay on the production PC. Saving a new version of a camera leaves the earlier pictures intact. Render that revision to a fresh sequence folder before updating the edit.
