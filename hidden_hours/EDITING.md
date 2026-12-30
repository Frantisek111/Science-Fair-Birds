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

In the edit, move the pointer over the strips and press **Home** to fit the cut. **Space** plays it. Enter the **Full edit** frame in the current frame field. To change the performance, open the matching camera from **Shots** and enter its local frame from the last column. Use **Numpad 0** to return to the camera view if you orbit away.

Movie times show minutes and seconds rounded to the nearest millisecond. Both Blender columns begin at frame 1. Subtract one from the full edit frame to get the numbered PNG.

| Moment | Movie time | Full edit | Camera | Camera frame |
|---|---:|---:|---|---:|
| Garden | 00:00.000 | 1 | `01.blend` | 1 |
| Bamboo reveal | 00:08.458 | 204 | `02.blend` | 1 |
| Robin on the branch | 00:14.500 | 349 | `03.blend` | 1 |
| Launch | 00:20.375 | 490 | `04.blend` | 22 |
| Lettering over snow | 00:27.833 | 669 | `05.blend` | 60 |
| First grip | 00:28.417 | 683 | `05.blend` | 74 |
| The seed meets the bill | 00:34.750 | 835 | `06.blend` | 80 |
| Lens reflection | 00:41.542 | 998 | `07.blend` | 55 |
| The photograph shown on the phone | 00:44.500 | 1069 | `07.blend` | 126 |
| The finger taps the glass | 00:50.583 | 1215 | `08.blend` | 121 |
| Enter key | 00:57.583 | 1383 | `09.blend` | 127 |
| Day montage begins | 01:04.708 | 1554 | `10a.blend` | 1 |
| First frame of the chart sequence | 01:21.375 | 1954 | `11.blend` | 1 |
| Last frame of the demonstration chart | 01:38.833 | 2373 | `11.blend` | 420 |
| Departure | 01:47.583 | 2583 | `12.blend` | 210 |
| Title begins | 01:51.542 | 2678 | `12.blend` | 305 |

In the **11.96-second study** the first grip occurs at edit frame **215**. The [two-minute clock](SCORE.md) puts it at **683**. Both use local frame **74** of their respective 05 cameras.

To balance the sound effects against the recording, select the effects strip on channel **2** and adjust its volume in the sidebar. This changes every effect. For a local change, key its volume before, during and after the impact. Channel **1** holds the recording. The two edits are independent. If you try a change in the review, repeat it in a copy of the full edit to hear it against the native images.

Keep the image folders in place. The pictures already include the camera's AgX look. Leave the sequencer at Standard to avoid applying it twice. The [delivery process](ASSEMBLY.md#native-finish) adds fine grain to the MP4 and ProRes. It leaves the original Blender images clean.

### Watch a change made directly in the sequencer

The saved edit defaults to numbered PNGs. To hear a change against the picture, try the [tested landing edit](TUNING-CHECK.md) in a private copy.

1. Use **File → Save As** with relative paths remapped. Choose a new folder. Set the range to **635–731** and leave the sequencer enabled. For an audible comparison, set channel 2 to **0.5** and keep channel 1 at **1.0**.
2. Set a fresh output prefix. In Output Properties change the media type from Image to Video. Choose MPEG-4, H.264 and stereo AAC in [Blender’s encoding settings](https://docs.blender.org/api/5.1/bpy.types.FFmpegSettings.html). Keep 24 fps and 48 kHz.
3. Use **Render → Render Animation**. The first foot touches the rail two seconds into this extract. The test on this PC kept that timing, but Blender added about 11 ms to the audio track at the end.
4. For an exact endpoint, keep the same range and choose **Render → Render Audio** for a separate 24-bit stereo WAV. Follow the [verified FFmpeg command](TUNING-CHECK.md#exact-duration-correction) to retain the picture and trim the sound to **194,000 sample frames**. That is 97 pictures at 2,000 samples each. For another range use `(end − start + 1) × 2000`.
5. Play the new file and restore **1–2880**. Keep the [credit](CREDITS.md) with the export. The isolated half-volume test leaves the delivered mix unchanged.

The production scripts rebuild the cut from numbered camera pictures, the edit map, the recording and the effects settings. They do not read manual strip edits from a saved timeline. Keep the modified project and its own export if you change the cut or key the sound in Blender. For a global effects change in a scripted rebuild, pass the same `--foley` value to both [assembly commands](ASSEMBLY.md#native-finish). The original value is 1.

### Tune the landing close-up

Open a copy of `Film\V10\Shots\05.blend`. At local frame **60**, select **Voice 05 • 0060**. The **Warm ivory** emission peaks at 1.569 and eases back to 1 by frame **74**. Edit the strength keys to change its brightness while keeping the separate fade. To locate other words, search the [vocal index](TIMELINE.md#locate-a-line-in-3d) in the full edit.

Step through frames **74–81** to inspect both landings. Select **Tarsus** and find **Robin | Lower shank** in the Shader Editor. The **To Min** field on **Fold to plated skin** adds 0.13 roughness at the base of each shank. Reducing it sharpens the glint. The [matched exposures](FOLD-CHECK.md) show how the highlight on the far foot responds. Leave the two **HH | Ankle fold** modifiers aimed at their own pads when adjusting the material.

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
