# Make a change to The Hidden Hours

## Find the right file

Paste `%USERPROFILE%\Videos\The Hidden Hours` into File Explorer. All paths in this table start there. **Film → V8** contains the [two-minute film and native edit](MASTER-CHECK.md). **Proof → RobinV2** is the earlier landing study. Open an existing project with Blender 5.1.2 on this PC and use **File → Save As** in a new folder before making changes.

| What you want to do | Where to start |
|---|---|
| Watch the 4K film | `Film\V8\Delivery\Viewing\The Hidden Hours.mp4`. See [the file list](README.md#watch-the-film) for the master and projector copy. |
| Edit the finished cut at native resolution | `Film\V8\Edit\The Hidden Hours.blend` uses the 2,880 images in `Film\V8\Frames\Final`. Keep the camera folders and PNG names intact. |
| Locate a word or change a sound | Both edits have [line markers L01–L30](TIMELINE.md), an index of 78 text sections and two separate audio strips. |
| Review the smaller images | `Film\V8\Edit\Review.blend` reads `Film\V8\Frames\Review`. The top-level `Preview.mp4` matches `Film\V8\Review\Animatic\The Hidden Hours.mp4`. |
| Get a still for the fair | `Film\V8\Delivery\Stills` contains [13 photographs plus a second lens exposure](STILLS.md). Keep the credit and all demonstration labels. |
| Open the original 3D assets | [Append a collection](LIBRARY.md) from `Film\V8\Delivery\Library` to a fresh scene. |
| Change one camera in the complete film | `Film\V8\Shots` has 17 projects. Chapter 10 has six files, 10a to 10f. |
| Watch the robin land | `Proof\RobinV2\Screening\Approach.mp4` |
| Scrub the flight, cut and impact with sound | `Proof\RobinV2\Edit\Approach.blend` |
| Change a wingbeat or adjust the macro focus in that test | `Proof\RobinV2\Shots\04.blend` or `05.blend` |

## Jump to the same pose in two files

In the edit, move the pointer over the strips and press **Home** to fit the cut. **Space** plays it. Enter a frame number from the second column in the current frame field. To change the performance, open the matching camera from **Shots** and enter its local frame from the last column. Use **Numpad 0** to return to the camera view if you orbit away.

| Moment | Full edit | Camera | Camera frame |
|---|---:|---|---:|
| Launch | 490 | `04.blend` | 22 |
| First grip | 683 | `05.blend` | 74 |
| The seed meets the bill | 835 | `06.blend` | 80 |
| The photograph shown on the phone | 1069 | `07.blend` | 126 |
| The finger taps the glass | 1215 | `08.blend` | 121 |
| Enter key | 1383 | `09.blend` | 127 |
| Last frame of the demonstration chart | 2373 | `11.blend` | 420 |
| Departure | 2583 | `12.blend` | 210 |
| Title begins | 2678 | `12.blend` | 305 |

In the **11.96-second study** the first grip occurs at edit frame **215**. The [two-minute clock](SCORE.md) puts it at **683**. Both use local frame **74** of their respective 05 cameras.

To balance the sound effects against the recording, select the effects strip on channel **2** and adjust its volume in the sidebar. This changes every effect. For a local change, key its volume before, during and after the impact. Channel **1** holds the recording. The two edits are independent. If you try a change in the review, repeat it in a copy of the full edit to hear it against the native images.

Keep the image folders in place. The pictures already include the camera's AgX look. Leave the sequencer at Standard to avoid applying it twice. The [delivery process](ASSEMBLY.md#native-finish) adds fine grain to the MP4 and ProRes. It leaves the original Blender images clean.

### Watch a change made directly in the sequencer

The saved edit defaults to numbered PNGs. For a short private review with sound, work in the new copy of the edit, choose a fresh output name and set the frame range around the change. Try frames **635–731** for two seconds on either side of the impact. Keep the sequencer enabled. For video output, choose the MPEG-4 container, H.264 picture and stereo AAC sound in [Blender’s encoding settings](https://docs.blender.org/api/5.1/bpy.types.FFmpegSettings.html). Keep 24 fps and 48 kHz. Use **Render → Render Animation**, then play the new file and restore the full frame range, **1–2880**. Keep the [credit](CREDITS.md) with the export.

The production scripts rebuild the cut from numbered camera pictures, the edit map, the recording and the effects settings. They do not read manual strip edits from a saved timeline. Keep the modified project and its own export if you change the cut or key the sound in Blender. For a global effects change in a scripted rebuild, pass the same `--foley` value to both [assembly commands](ASSEMBLY.md#native-finish). The original value is 1.

## Adjust the performance

Use the Outliner search to find the following controls. The first column gives the camera filenames without the `.blend` extension. For a separate copy of the bird, bamboo feeder, winter set or hands, see [reusable Blender collections](LIBRARY.md).

| File | Control | Check after editing |
|---|---|---|
| 03–07, 10a, 10c, 10e, 12 | **Flight path** moves the bird. **Robin rail alignment** sets its bank and alignment. The **Bird** armature carries the original actions in the NLA Editor. | Preserve the supplied rig, five packed maps and **HH \| Fit macro feet** mask. Check the wing tips and the joints above the ankles. |
| 04 and 05 | The launch is frame 22 in 04. **Ankle**, **Toe** and **Talon** controls close around the rail in 05. | Step through frames 72–78 of 05. The two pads land at 74 and 76. Moving the body alone can disconnect the shins. |
| 06 | **Mandible \| opening** rotates the lower bill. | At frame 80, check both tips against the seed. Step to 121 to see the shell separate. |
| 07–09 | The clean 07 camera supplies a packed image named **Eurasian robin \| Photograph from 07** in the room. | If the capture changes, regenerate the clean image and rebuild 08, 09, 10b, 10d and 11 together. |
| 08 and 09 | Select **Observer \| right hand** to see Lift, Pressure and Gather in Shape Keys. The glass and Enter markers track the fingertip. | Scrub 08 frame 121 and 09 frame 127. Check the actual pad against the surface and match the left hand across the cut. |
| 11 | **11 \| Hourly visits** contains the moving records. | Check all 24 hours and the **Demonstration data** label. Each of the 20 marks represents one illustrative visit. |
| 12 | **12 \| Winter titles** contains **Film title**, **Research question** and **Author**. | Inspect the text after the bird clears the branch, including the accents in František Bajgar. |

### Change a sung phrase

Open the **Voice •** collection for the shot. Each text object has a start frame in its name. For a small correction, go to that frame, select the text and press **Tab** to edit it. Check the whole phrase from the camera, including both sides of any cut. Replacing a long word can move a letter outside the safe area. Scale, tracking, opacity, position and visibility are keyed. To change the timing across scenes, edit a private copy of the timed source and rebuild the affected cameras together. Use only text supplied by the owner. Never put the private words in a source commit.

### Test a revised grip

Save the new shot as `05.blend` inside a fresh `Shots` folder. Set `$revision` to its parent folder and `$blender` to Blender.exe. From the project source directory, run the following in PowerShell. These commands create five small review images. They leave the previous version and the edit untouched.

```powershell
$flags = @('--background','--factory-startup','--disable-autoexec','--python-exit-code','1')
$src = Join-Path $revision 'Shots\05.blend'
& $blender @flags $src --python hidden_hours/inspect_shot.py -- --type-rays 32 --frames 73 75
if ($LASTEXITCODE) {throw 'Inspect the revised shot before rendering'}
& $blender @flags $src --python hidden_hours/render.py -- --stage check --frames 71 72 73 74 75 --out "$revision\Check"
if ($LASTEXITCODE) {throw 'Check the review images and the Blender log'}
```

The renderer counts from zero within the shot, so offset 73 is Blender frame 74. File names count from zero across the entire film. The shot's **HH global first** property gives the number to add. The landing study uses a different starting picture from the complete song edit.

The sequencer reads finished PNGs. Saving a camera preserves all earlier rendered frames. After [rebuilding the cameras](CAMERAS.md), make a [new image sequence](RENDERING.md), [assemble it with sound](ASSEMBLY.md), [watch the cut](WATCH.md) and [rebuild the timeline](TIMELINE.md). Keep the original media, transcripts, model and project files private. Retain the [credits](CREDITS.md).

## When observations are available

The current example illustrates the method. It cannot answer the research question. Keep the observations in a separate UTF-8 CSV with the exact header `id,date,time,species`. Use a unique visit identifier, local dates in `YYYY-MM-DD` and local times in `HH:MM` or `HH:MM:SS`. Record a single visit start once, even if it generated several photographs.

[records.read_csv](records.py) checks formatting, ordering and duplicates by ID. The current [indoor builder](indoor.py) deliberately uses the example. A research cut needs a separate review of recording coverage, identification and the meaning of a visit, then a replacement of the illustrated rows and count animation together. Preserve tied counts. A gap in observation time cannot establish an hour with zero visits.
