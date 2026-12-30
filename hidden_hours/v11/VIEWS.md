# Looking at one pose from several directions

Use [viewpoints.py](viewpoints.py) after building an isolated, unlettered, neutral great tit on the Windows workstation. This examines a single copy of each actual rig. The editable file contains both the original lens and the inspection cameras. The illumination, pose, material detail, AgX transform and sensor response stay fixed through a change in viewpoint.

## Run one row at a time

Start in the clean isolated checkout with the variables in [STAGE.md](STAGE.md). Use a new group and new folders on every revision. This example takes the 411 views.

```powershell
$group = 'Tests/Bird06'
& $blender @base --kind portrait --component bird --light neutral --frame 411 --width 1920 --samples 20 --build-only --out "$group/Pose411"
# Continue only after a successful independent build and memory check.
$views = (Resolve-Path 'hidden_hours\v11\viewpoints.py').Path
& $blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python $views -- --home $homeFilm --input "$group/Pose411" --out "$group/Check411"
```

| Pose | Kind | Width | Samples | Extra build option | Prints to inspect |
|---:|---|---:|---:|---|---|
| 393 | portrait | 1920 | 20 | | Blink, Eye392, Eye393, Eye394 |
| 411 | portrait | 1920 | 20 | | Head, Profile, Front, Open, Back411 |
| 574 | flight | 1600 | 16 | `--sharp` | Flight, Under |
| 701 | flight | 1600 | 16 | `--sharp` | Fold, Side701 |
| 719 | flight | 1600 | 16 | `--sharp` | Rest, Side719, Back719 |
| 1068 | capture | 1920 | 20 | `--sharp` | Sensor, Axis |

The program accepts exactly these six pose and kind combinations. The default `hero` setting and zero shutter must remain in effect. Use no angle, take, lettering or diagnostic override at build time. The tool opens the saved project with automatic scripts disabled, matches the build digest against the current source, rejects linked assets and checks the original lens. It saves the additional cameras as **Views.blend** in a new directory. It then verifies their locations, orientations, focal lengths, focus and stops on reopening. The Windows OptiX device prints one RGB16 image at a time. **views.json** records the source, editable project and individual image signatures, settings, optics and times. The untouched private source and clock stay in their original directories.

## What to compare

* **Eyelids**. Compare three separate stills from the actual handles around 393 with the open iris at 411. Use the same hard-focus 165 mm inspection lens for the highlights, brow ends, membrane, any leaking iris and the closed seam. The main 148 mm portrait retains optical focus.
* **Folded feathers**. Profile and Front retain both 105 mm [W05 camera positions](BIRD-W05.md). Front gives an oblique view down the flank. The earlier Profile used 16 samples. It now shares the 20-sample Head settings. Inspect the long margins over the tail and their order from above at 411 and 719. Confirm potential crossings in the [geometry checks](CLEARANCE.md).
* **Wrist and shoulder**. Follow the small coverts at 574 and the part-open wing at 701. Look from beneath, then along the wing from the side as it closes. Keep the primary tips and white bar distinct. These controls do not establish between-frame behaviour.
* **Chest**. Compare `Sensor.png` with `Axis.png` on the same uncluttered pose. The 105 mm camera sits 105/13 times farther from the common aim than the 13 mm lens. Both project the same width on that plane. Head magnification, the widths of the collar, yellow patches and intervening black stripe at different depths can still differ. Compare the [male reference photographs](refs/BREAST.md) and the separate day studies at 1068 before choosing a pigment correction. These optics omit the cabinet and cannot replace the genuine feeder display image.

## Which surface makes that edge?

Add `--trace` to **viewpoints.py** on the 1920-wide 411 and 1068 studies. Use the same build command as before. In the private `views.json` each of Head, Sensor and Axis gains a `surfaces` list. Each sample records its pixel from the top left and the first evaluated mesh in that direction. A hit includes the face index when available, the hit position in millimetres relative to **Thorax | Flight** and the projection error. A miss records a null object. Projection must recover each hit within a tenth of a pixel.

* **Head** samples the upright blue edge at y 675, 700, 725 and 740. The corresponding position in [Eye](review/garden-w05-eye.jpg) is farther left because that camera sits lower and uses a different focal length. Keep the 148 mm Head for the measurements. Read across each row and find the change from the folded wing to the yellow body. Check whether a continuous tract or a set of separate vanes reaches that edge.
* **Sensor** and **Axis** sample five columns across the black stripe and down to the belly edge. Record the visible body X at the last central hit and beside it. Compare side hits with the matching RGB print to find the start of the flare. Changes in the relative positions of the two lenses can hide a mark that is present on the mesh.

These are geometric rays through pixel centres before lens blur, filtering or denoising. They locate the surface contributing to a feature. They cannot establish its colour or the contribution of an out-of-focus neighbour. Keep the camera and the original print together when interpreting a hit.
