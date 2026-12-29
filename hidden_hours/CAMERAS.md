# From the full garden to one hour on the clock

Use the Windows installation of Blender 5.1.2 with Cycles and OptiX. The saved files hold the model, materials, animation, focus and caption cues. The opening camera clears the first twig, travels along the branch, then hands focus to the bamboo and the glass lens. Match the robin's position on the three later visits and let the changing window light tell the time.

## Private Windows build

Set `$blender` to Blender.exe, `$model` to the owner's extracted Eurasian robin FBX with its matching textures, and `$root` to the new, private version directory. Use PowerShell from the approved checkout. Call one Blender process at a time. Keep the script sources on the same revision, with output outside the checkout.

```powershell
$homeFilm = Join-Path $env:USERPROFILE 'Videos\The Hidden Hours'
$map = Join-Path $homeFilm 'Private\MapV1\edit.json'
$words = Join-Path $homeFilm 'Private\MapV1\words.json'
$shots = Join-Path $root 'Shots'
$clean = Join-Path $root 'Clean'
$assets = Join-Path $root 'Assets'
$flags = @('--background','--factory-startup','--disable-autoexec','--python-exit-code','1')
$common = @('--map',$map,'--model',$model)
& $blender @flags --python hidden_hours/build.py -- @common --id '07' --out $clean
if ($LASTEXITCODE) {throw 'Build the unlettered feeder camera'}
$sensor = Join-Path $clean '07.blend'
& $blender @flags $sensor --python hidden_hours/inspect_shot.py -- --clean
if ($LASTEXITCODE) {throw 'Check the feeder sightline'}
& $blender @flags $sensor --python hidden_hours/render.py -- --stage still --out $assets --frames 125
if ($LASTEXITCODE) {throw 'Inspect the capture'}
$photo = Join-Path $assets '07\001034.png'
```

Look at the raw still before using it. In MapV1 the marker is global picture 1034, local picture 125, Blender frame 126 in 07. The camera sits just outside the front lens. The last look holds on native source frame 48. There is no physical flash. The UI uses the clean full-size picture from this marked instant. Its recipe, dimensions, PNG structure and clock are checked on import. The actual photo, its hash and the model credit are in each interior project.

The feeder stays fixed. The camera measures the angle from its lens to the highest and lowest vertices of the moving robin and its gripping feet, then bisects those angles. This protects the crown and foot at their different distances from the glass. Check the same silhouette on the unlettered still and on the version with foreground words. Use the same approved capture for every indoor build.

## Select the shots

Copy the verified private `Proof\RobinWordsV1\Shots\04.blend` and `Proof\RobinV2\Shots\05.blend` to new names `04.blend` and `05.blend` in the empty version's Shots folder. Keep the originals. See [the final feather trial](WING-CHECK.md) for the eight changed positions. Render the entire selected 04 for each new revision. A fresh generic 04 build has the initial typography.

To make the other camera files, select only IDs still needed in the new version. The first pass can omit the interiors until their display and gesture sources are present.

```powershell
$ids = @('01','02','03','06','07','08','09','10a','10b','10c','10d','10e','10f','11','12')
foreach ($id in $ids) {
    & $blender @flags --python hidden_hours/build.py -- @common --id $id --photo $photo --words $words --out $shots
    if ($LASTEXITCODE) {throw "Build $id"}
    $src = Join-Path $shots "$id.blend"
    & $blender @flags $src --python hidden_hours/inspect_shot.py
    if ($LASTEXITCODE) {throw "Inspect $id"}
}
```

Numbers passed to the renderer are local offsets. Blender timeline markers are one-based. The PNG filenames use the global offset with six digits. Keep a separate frame folder for each profile or camera revision. For colour and focus checks use the following samples, and review the gaps in motion before accepting the film.

| Scene | Check offsets | Look for |
|---|---|---|
| 01 | 0, 31, 57, 110, 173 | First frost, twig crossing, focus transfer and a clear destination |
| 02 | 0, 45, 76, 77, 139 | Roof and base, grain, seed level, lens reflection |
| 03 | 0, 40, 82, 119 | Feet on the twig, visible eye, bill, wing and tail |
| 04–05 | See [the reviewed proof](SCREENING.md) | Check the selected word placement as well as both foot contacts |
| 06 | 10, 46, 47, 74, 79, 84, 99, 118, 121, 126, 187 | Sightline, tip contact, lift, split hulls, kernel and swallow |
| 07 | 0, 55, 56, 88, 125, 150 | Front glass to actual feeder viewpoint, the held photograph |
| 08 | 0, 11, 33, 56, 90, 120, 139, 161 | No face, thumb position, screen brightness and the same picture |
| 09 | 0, 24, 42, 84, 86, 126, 174, 175, 266 | Phone continuity, keyboard, key travel and committed record |
| 10a–f | Beginning, midpoint, last picture and each cue | Matched rail, changing sunlight, later notification and next record |
| 11 | 0, 72, 73, 110, 150, 203, 246, 333 | All 20 example visits, 24 labelled hours and a clear demonstration label |
| 12 | 0, 120, 177, 185, 218, 255, 256, 272, 328, 390, 457 | Departure, wing tips, clean exit, full title, question and author |

## What stays editable

In 06 the world rotation of the unparented control named Mandible | opening is applied in the lower bill's local axes. The hock midpoint and both beak tips are measured from the supplied model at the bite. The target opening is approximately 6 mm across the sunflower seed. The upper carrier pivots around those hocks while both grips stay planted. Follow the striped husk through to the separate pieces on the tray in 07. The original source actions remain on the armature.

The laptop's screen, glass, return key and demonstration chart use [one coordinate system](INTERIOR.md). The camera moves back for an active vocal passage, leaving space above the screen. Every demonstration mark has an ID, an hour and a stack level. The inspector compares the records against the screen and checks actual fingertip proximity, panel margins and the handoff position. Inspect the displayed pixels too. Geometry alone cannot show whether a reflection, sleeve or foreground letter spoiled a shot.

The end card uses three independent type objects with the exact title, research question and name. The display and voice fonts stay external on the Windows PC. The film edit uses the 17 camera files and the [editable sequence](TIMELINE.md). Keep all private footage, sound and the supplied model on this PC.
