# Photographs for the project

Open `%USERPROFILE%\Videos\The Hidden Hours\Film\V8\Delivery\Stills`. The thirteen compositions are 3840 × 1608 RGB16 PNGs. Each uses the screened camera, actual scene lighting, focus, shutter and AgX look. These images come straight from Cycles before movie grain, compression or chroma subsampling. The song text collection is hidden in memory for the exposure. The original 3D lettering stays in the camera project.

For a print of the camera glass, use **Fine glass → 07 - Inside the lens.png**. This separate exposure used a 384-sample cap at the same instant as the 48-sample original. The [three reflection areas](PROJECTOR-CHECK.md#clean-glass-photograph) look smoother at full resolution. A little texture remains on the bright edge. Keep its own **Credit.txt** and **Index** folder with it.

| Selection | Shot | Moment |
|---|---|---|
| First light · Bamboo in frost | 01, 02 | Warm fruit and the amber grain among cool branches |
| Eurasian robin · Wide wings | 03, 04 | The watchful pose and the wing fan just before the cut |
| The second foot · Sunflower seed | 05, 06 | The grip and the raised striped hull |
| Inside the lens | 07 | A close view of the glass. The actual clean photograph shown on the phone is separately available in `Assets\07\001068.png`. |
| A new visit · Enter | 08, 09 | The open phone image and the finger meeting the key |
| Afternoon light · Visits by hour | 10e, 11 | A later visit and the example chart at rest |
| Leaving the rail · The Hidden Hours | 12 | The second launch and the full title, question and author |

Keep the model attribution in **Credit.txt** with the selection. The example observations and chart are labelled demonstration data. They show how to organize records and cannot be cited as scientific findings. See the [complete asset register](CREDITS.md) before sharing any image.

## Make the selection

Use the approved Windows [camera folder](CAMERAS.md) and its matching complete [review audit](RENDERING.md). Use a new destination for each revision. The script checks the camera's SHA-256 against the animatic before launching a render. If an exposure stops, keep the completed photographs and run only the remaining camera IDs. A changed camera requires an updated review.

```powershell
$audit = Join-Path $root 'Review\Animatic\audit.json'
$out = Join-Path $root 'Delivery\Stills'
$ids = @('01','02','03','04','05','06','07','08','09','10e','11','12')
foreach ($id in $ids) {
    & $blender @flags "$root\Shots\$id.blend" --python hidden_hours/stills.py -- --audit $audit --out $out --samples 48
    if ($LASTEXITCODE) {throw "Inspect the exposure for $id"}
}
```

The twelve cameras yield thirteen photographs. Each receipt in **Index** records the source shot, one-based local frame, zero-based global picture, lens, shutter, Blender version, GPU, elapsed time and original and output hashes. Check all images at actual size, especially the eyes, feet, fingertip, smallest chart labels and title accents.

To reproduce the higher-sample glass exposure in a fresh selection, keep the same audit and use 07's default frame. This is local Blender frame 45, global picture 987.

```powershell
& $blender @flags "$root\Shots\07.blend" --python hidden_hours/stills.py -- --audit $audit --out "$out\Fine glass" --samples 384
if ($LASTEXITCODE) {throw 'Inspect the separate lens photograph'}
```

To select another pose, give [stills.py](stills.py) a local zero-based `--offset`. The first contact in 05 is local offset 73. The following example makes a new photograph of that frame.

```powershell
& $blender @flags "$root\Shots\05.blend" --python hidden_hours/stills.py -- --audit $audit --out "$root\Delivery\Alternate grip" --offset 73 --samples 48
if ($LASTEXITCODE) {throw 'Inspect the alternate grip'}
```
