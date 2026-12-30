# Wind-set snow above the perch sockets

The [W06 socket close-up](review/product-w06-e.jpg) shows flat white
caps at x 558–614 and 717–870. Their steep sides come from the three-ring
deposits in the old cheek mesh. In [W.carter’s Brastad fence post](https://commons.wikimedia.org/wiki/File:Hoar_frost_crystals_on_a_fence_post_in_Brastad.jpg)
the thicker frost joins into a bank. Short branching edges break the light
and reveal dark wood between them. The [W04 grip](review/garden-w04-grasp.jpg)
also retains small flecks and gaps beside the rear toe. These guide the
edge shapes. All dimensions below are modelling choices. The photograph
supplies no pixels to the asset.

## Across the cheek

In [product.py](product.py) each cheek has two closed strips. The exposed
shape comes from overlapping crests on one surface per strip. The short
windward faces have longer tails towards +X, drifting 0.19 mm in +Y per
millimetre of run as on the lid. Both sides follow that bearing. Each has
its own crests and random stream. The rear board begins at X 84 mm.

* The top of the wood is Z 13 mm. A ruled return at Z 12.79 mm closes
  each strip below the wood. All four edges sink 0.072 mm into the flat.
  Shallow troughs expose the actual grain. The unequal shoulders share
  vertices, so there is no seam where the powder joins.
* The mean face height selects **Pressed frost** below 0.14 mm and
  **Loose frost** above. Faceted crystal branches start on the wood
  where the drift is under 0.105 mm high. Their feet sink 0.025 mm.
  Gaps between the tips let the wood show through. Both shared finishes
  remain opaque. The round grip has its own [moving ice](IMPACT.md).
* X spans −10.6 to 20.8 and 33.6 to 80.8 mm. This leaves the front cut
  at −14 and the lip joint at 22–32 open. The builder checks absolute
  Y from 100 to 109 mm. The cheek spans 99–110 with a 0.44 mm bevel.
  No strip joins the two sides across the landing corridor.

## Matched Windows views

Mark schedules the private Windows checks with Zoe. Reuse the
[W07 fibre views](PRODUCT.md#matched-windows-inspection) from the same
revision. Keep the memory guard and [stage setup](STAGE.md#first-use),
Blender 5.1.2 with automatic execution disabled, AgX −0.36 EV,
zero shutter and normal denoising. Use fresh `Tests/Product07/<view>`
directories. Run one study at a time and inspect the exit and receipt.
For the first three use
`--kind product --component product --frame 243 --light neutral --width 1920 --samples 16`.

| Study | Additional stage arguments |
|---|---|
| E | `--sharp --camera -.140 -.284 .060 .017 -.105 -.004 0 -.110 -.006 88 16` |
| O2 | `--camera -1.52 .74 .13 .13 0 .135 .105 0 .05 64 13` |
| High tray | `--sharp --camera -.128 -.213 .156 .022 -.082 .008 .027 -.0771 .011 88 16` |

For **Grasp** reuse the [W04 daylight setup](GARDEN-W04.md) and its
`$develop` arguments. Run development separately after checking the build.

```powershell
& $blender @base --kind feet --frame 683 --component all --angle grasp --light day --weather cloud --width 1920 --samples 20 --build-only --out Tests/Product07/GraspBuild
if ($LASTEXITCODE) {throw 'Inspect the Grasp build'}
& $blender @develop --input Tests/Product07/GraspBuild --out Tests/Product07/Grasp2048 --maps 2048
if ($LASTEXITCODE) {throw 'Inspect the Grasp development'}
```

Inspect the original 1920 × 804 images from the upper left.

1. In E compare x 558–614, y 110–155 and x 717–870, y 65–130 with W06.
   At roughly 19 pixels per millimetre a 0.15 mm ridge should rise about
   three pixels. Look for taper, broken shadow and bare bamboo. Reject
   white blocks, hovering tips and straight dark cuts. Keep the core at
   x 452–485, y 250–545, socket rim, pilot and screw readable.
2. In [O2](review/product-w06-o.jpg) inspect both top edges around
   x 798–898 and 1170–1276, y 625–675. Look for small intermittent
   highlights. Follow the lid silhouette separately at x 670–1290,
   y 60–136. The seven beads and hinge-local roof drift should persist.
3. In High tray follow the lip past the nick at Y −77.1 mm to the
   −99 mm joint. Inspect the bare strip near x 1200–1510, y 350–560
   and the shadows at both ends. Check for repeated grids, exposed
   rectangular edges and white bridges across the lamination.
4. In Grasp compare the rail flecks near x 795–840, y 560–630, six
   forward tips, two rear hooks and dry heel. At x 955–967 the W04
   medians were 31 at y 486–489 and 117 at y 500–503. The
   [W02 geometry check](CLEARANCE-W02.md#landing) seated the near pad
   and left the far pad 0.925 mm high. Verify the moving fragment and
   two slips separately against [the impact timing](IMPACT.md#what-moves).

## Reopened geometry

On **Cheek frost** read `cheek_crest_m`, `edge_crystals` and the two
material slots in loose, pressed order. Check the root's
`cheek_frost_min_y_m`, every cap and the underside in section. The
formula limits the peak to 0.604 mm. Four strips give 16,422 vertices
and 32,828 triangles before up to 66 branching crystals of 36 triangles
each. These are source estimates pending Windows measurement. Compare
the other [W06 controls](PRODUCT-W06.md) on the same poses. Count 155
seed objects sharing 26 meshes, or 156 objects including **Tray lip**.
Record the revision, material changes in the companion studies, timings,
peak GPU, minimum free RAM and commit, private paths and image receipts.
