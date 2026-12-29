# Make a change to The Hidden Hours

## Find the right file

Paste `%USERPROFILE%\Videos\The Hidden Hours` into File Explorer. The **Proof** folder holds experiments. **Film** holds the full camera selections. Each version has its own files. Open an existing project with Blender 5.1.2 on this PC and use **File → Save As** in a new folder before making changes.

| What you want to do | Where to start |
|---|---|
| Watch the full review | In the selected version use `Review\Animatic\The Hidden Hours.mp4` after [review assembly](RENDERING.md). |
| Locate a word or change a sound | The [full edit](TIMELINE.md) has line markers **L01–L30**, an index of the actual text objects and two separate audio strips. |
| Get a still for the fair | The [stills folder](STILLS.md) uses the photographed compositions without song text. Keep the credit and all demonstration labels. |
| Open the original 3D assets | [Append a collection](LIBRARY.md) from `Delivery\Library` to a fresh scene. |
| Watch the robin land | `Proof\RobinV2\Screening\Approach.mp4` |
| Scrub the flight, cut and impact with sound | `Proof\RobinV2\Edit\Approach.blend` |
| Change a wingbeat or adjust the macro focus in that test | `Proof\RobinV2\Shots\04.blend` or `05.blend` |
| Change one camera in the complete film | Open its file inside the selected film version's `Shots` folder. Chapter 10 has six files, 10a to 10f. |
| Change the pace or sound | Open the matching [sequencer project](TIMELINE.md) inside `Edit`. Keep the frame folders in place. |

In the flight proof, move the pointer over the strip area and press **Home**. **Space** plays the film. Enter **215** in the current frame field to reach the first toe contact. In the separate 05 camera file that same pose is **74**. Use **Numpad 0** to return to the camera view if you orbit away. The picture sequence already includes the camera's AgX look. Leave the sequencer at Standard to avoid applying it twice.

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
