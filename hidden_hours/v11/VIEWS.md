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

## Flight and tail at 1600 × 670

The [W07 Windows prints](BIRD-W07.md#raised-and-closing-wings) set the zero-based pixel positions below. Each block in [`_transects`](viewpoints.py) samples all its listed columns across each row from the top left. The coordinates here give the outer pixel centres. Spacing tightens at the contours.

| Print and frame | Feature | X | Y | Columns × rows |
|---|---|---|---|---|
| [Under 574](review/bird-w07-under.jpg) | Pinch at (800, 195) | 745–865 | 118–264 | 15 × 14 |
| Under | Upright beside the bend | 795–870 | 20–107 | 11 × 4 |
| Under | Two pale slivers around x 550 | 526–590 | 115–215 | 10 × 14 |
| [Side701](review/bird-w07-side701.jpg) | Junction at (970, 368) and the thin line below | 868–1004 | 337–435 | 12 × 14 |
| [Side719](review/bird-w07-side719.jpg) | Point at (480, 371) | 474–575 | 346–388 | 10 × 12 |
| Side719 | Exposed blue tips across y 405 | 557–745 | 382–424 | 13 × 10 |

Expect 394, 168 and 250 rays respectively, including misses. In each view, `joints_body_mm` gives the shoulder, elbow and wrist on both sides and the tail pivot relative to the thorax. Each hit adds the mesh name and `local_mm` in the named `local_frame`. For an individually posed vane this is the shaft frame. For skin or marginal feathers it is their parent segment. The two grouped rump meshes use the current fan pivot because they bend with a weighted hook. These are positions on the evaluated bird. The X coordinate on a bent vane can differ from distance along its shaft.

### Measure the existing W07 files

Use the approved Windows checkout and the absolute local home from [STAGE.md](STAGE.md). Start with `$n` equal to 574. Run one fresh process per pose, then repeat for 701 and 719 in separate new destinations.

```powershell
$n = 574
$views = (Resolve-Path 'hidden_hours\v11\viewpoints.py').Path
$probe = @('--background','--factory-startup','--disable-autoexec',
           '--python-exit-code','1','--python',$views,'--','--home',$homeFilm)
& $blender @probe --measure-only --input "Tests/Bird07/Check$n" --out "Tests/Bird07Trace/Check$n"
```

Only the three registered **Check** folders qualify. The script checks the [published SHA-256 prefixes](BIRD-W07.md#windows-receipt) for the camera receipt, both projects and the selected print. The receipt supplies the full project and image digests. The original build receipt and MapV2 edit must agree. Keep the matching **Pose** folder and PNG in place. The only scene opened is the saved `Views.blend`, with scripts disabled. The original lens, added cameras, their exact recorded poses and optics, the sharp 36 mm horizontal gate, render settings and isolated rig must pass before measurement.

The sole output is a new `trace.json` outside Bird07. Its `w07_source` identifies the Windows build recorded at `0efcdb3`. Its `probe` identifies the current measurement script by digest. This historical comparison relies on the registered files. It does not certify the old source against today's checkout. No camera is built, no scene is saved and no image is rendered.

### Compare a fresh W08 study

For the same three values of `$n`, use the usual stage `$base` and the `$probe` arguments above. Keep the source unchanged between the two commands. Check each build and memory guard before printing.

```powershell
& $blender @base --kind flight --component bird --light neutral --frame $n --sharp --width 1600 --samples 16 --build-only --out "Tests/Bird08/Pose$n"
& $blender @probe --trace --input "Tests/Bird08/Pose$n" --out "Tests/Bird08/Check$n"
```

This route keeps the current source check, editable copy, RGB16 prints and `views.json`. Compare its `views` entry for Under, Side701 or Side719 against the corresponding W07 trace by pixel. Check the first surface changes on the prints before assigning a visible edge to the alula, wrist, remiges or tail. A centre ray cannot establish a physical crossing. Use [clearance measurements](CLEARANCE.md) for that question.

## What makes the dark shoulder partings

The [W07 Head](review/bird-w07-head.jpg) has several dark, roughly parallel marks near the hood. A line of light green ends appears above them. In a fresh 1920 × 804 neutral 411 study add `--trace` to the normal viewpoints command. Leave the lens and focus in place. The original 40 wrist rays remain in `views.Head.surfaces`. A separate `views.Head.mantle` contains 880 samples. These ten columns run from y 396 through 570 in steps of two, starting at the upper left of Head.png. Start with x 899, 907 and 916.

Compare the darkest parts of each vertical profile with the two brighter flanks close by. Record the pixel and printed brightness, first object, polygon and body coordinates. A positive change in `distance_mm` means the next surface lies farther from the lens. For one point between two neighbours in the same column subtract the mean of their distances to suppress the broad shoulder slope. Compare the depth steps against the local feather heights in [mantle.py](mantle.py).

`incidence` is the absolute cosine of the ray and the geometric hit normal, close to zero at grazing incidence. `face_rgb` is an unweighted linear mean of the three or four vertex tints before material shading. It is absent or null on bare skin, topology changes and meshes outside the fibre system. A similar tint with a much darker photographed result can indicate shadowing. A different first object or abrupt depth step calls for a geometry check. Compare the actual pixels before inferring a cause. The sharp ray cannot reproduce aperture spread, overlapping translucent barbs, indirect light or denoising.

## Following the eyelid and the opposite white wing bar

On a fresh Bird10 or later study use the normal Windows build settings at the top of this page and add `--trace` to **viewpoints.py** at 393, 411 and 574. The new samples use the existing cameras after reopening. Both sets record the first visible surface, depth in millimetres and incidence. A ray through the centre of a pixel can miss a strand contributing to its final colour.

**Eye.** Open at 411 and Eye392, Eye393 and Eye394 each store 1,694 entries in their own `surfaces`. The 165 mm lens frames the eye centre in Open. A second 165 mm camera stays fixed through the three adjacent blink pictures. Verify that both use the same scale before comparing them. The 14 columns include x790, 835, 875, 920, 960, 1005 and 1050. They run from y130 to 610 every four pixels. At (875,310) inspect the [W09 bright patch](review/bird-w09-eye393.jpg), central face and both neighbours. At (960,410) follow the lid past the globe. Count the rays that reach the cornea at each frame. At 393 check all columns through the seam. At 394 a glint can remain hidden even after the iris reappears. Compare fringe length and spacing in the actual prints.

**Far wing.** At 574 the original `views.Under.surfaces` still holds 394 entries for [wing_contact.py](UNDER.md). The new `views.Under.far_bar` holds 1,420 more on 20 columns, x910–1008 and y290–430 in two-pixel vertical steps. On x970 and x980 read the first and last visible face of each far greater covert, including any intervening primary. Look for a switch of object or a depth step under the white tip. Compare against the brightness boundaries above L140 in [W09](BIRD-W09.md) on the same pair of columns. A continuous run of mesh hits may still contain a deep shadow. Check the contours of the next four tips too. Keep historical W07 through W09 folders intact.
