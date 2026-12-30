# Bamboo feeder · V11 Windows inspection

The [survey](refs/BAMBOO.md) records the standard single-rail configuration,
the eight reference views and which dimensions are estimates. This build uses
metres and [absolute MapV2 pictures](CONTRACT.md). **The revised feeder awaits
its Windows build, reopen and image review.** Leave the prototypes in place.

## What changed after the first Windows pictures

The [four W01 studies](GARDEN-W01.md) at `4d85d80` reopened successfully
in Blender 5.1.2. The 1920 × 804, 16-sample views are in `f5a3c09`. O and W
show the single rail, dark left return, pale opposite upright and small
installed mark. Glazing almost disappears. The stripes repeat, the outlet is
very regular and bright speckles break up the lens. G puts a branch against
the roof. P reflects a grey strip across one bin and loses much of the seed
detail. The two window medians fell from 46/50 in O to 23/29 in P on an
8-bit scale. Both camera and light changed between those studies.

The [installed daylight view](https://cdn.shopify.com/s/files/1/0868/7173/6598/files/birdfy-feeder-bamboo-store-seeds_600x600.webp?v=1764226926)
shows reflections over a varied bed of light grains and dark hulls. Each
3 mm acrylic slide now has a wider polished edge, subtle surface variation
and fine directional wear. Viewing rays use IOR 1.49. Direct shadow rays
approximate 96% transmission per interface to admit light without requiring
refractive caustics. The bins, glazing, ice and objective use scene light.
The blue operating indicator remains the only emitting part of this asset.

The original lens profiles did not cross. The barrel overlapped the retaining
ring by 0.18 mm radially. The revised bore clears it. One closed glass element
has matched front and rear stations with a 0.4 mm minimum thickness check.
A dark seat surrounds the back edge. Check W again before attributing
speckles to the optics or to the sample count.

## Local material

Zoe confirmed the following publisher files under the owner's private
`Film/V11/Library/bamboo_veneer/`. The long grain runs along U. [Bamboo
Veneer](https://polyhaven.com/a/bamboo_veneer) by Jenelle van Heerden is a
1 m [CC0 asset](https://polyhaven.com/license). Use the asset maps alone
and retain the intake record with the files.

| Filename | Expected pixels | Interpretation |
| --- | --- | --- |
| `bamboo_veneer_diff_8k.jpg` | 8192² | sRGB |
| `bamboo_veneer_rough_4k.jpg` | 4096² | Non-Color |
| `bamboo_veneer_nor_gl_4k.jpg` | 4096² | Non-Color, tangent space OpenGL |

[bamboo.py](bamboo.py) resolves each map via `ctx.asset`, rejects missing
or wrongly sized files and reuses the images for all cuts. UVs follow the
member, with a seam under the dowel. Transverse cuts expose pores and ply
lines on pale and stained stock. Fine scratches change gloss and relief.
The nicks along the tray lip are geometry. The three JPEGs represent about
384 MiB at decoded RGBA8 before other buffers. Measure actual memory on the PC.

## What to inspect in Blender

The stage calls [product.build(ctx)](product.py) once before garden and bird.
The six collections belong to one identity root named **Bamboo | Grip origin**.
Its custom properties include unposed base mesh measurements and the number
of individual pieces in the bins. A mismatch above 0.000001 m fails the
named construction check. This tolerance catches internal arithmetic errors.
Photographic estimates have much larger uncertainty.

| Returned field | Construction and check |
| --- | --- |
| `root`, `rail` | The cylinder runs along Y through (0, 0, −0.006). At Y ±0.095 and between, the radius is 0.006. The separate [impact layer](IMPACT.md) adds rail frost only when the bird and feeder are present. |
| `deck`, `deck_z`, `lip` | Upper wires at Z 0.004. Nearest lip at X 0.022, top Z 0.011. Look underneath for open mesh and its side supports. |
| `kernel` | Independent mesh, unit scale, unrotated, rest centre (0.050, 0, 0.0052), XYZ size 0.0041 × 0.0083 × 0.0024. Only anatomy animates it. The long axis is Y. |
| `panes`, `chambers` | First +Y, then −Y. Each bank has an opaque interior and four editable batches of real husks, kernels and millet. Scattered tray objects share mesh data. Inspect the 0.016 gap beneath each sheet. |
| `lens`, `objective`, `door` | World Vector (0.105, 0, 0.050), the convex glass object and the cut cover. The sensor view starts 0.001 in front of the glass, looking along −X. Check the small uppercase mark against installed view F. |
| `roof`, `snow`, `pole`, `bracket` | Side hinge toward +Y, 0.060 overhang toward −Y. Snow sits on the lid and cheeks. The two bands pass through slotted steel to the rear post at X 0.300. Its stake continues below GROUND. |

[cabinet.py](cabinet.py) cuts the stock before bevels, checks projected area
against each outline less the through-holes, then closes the walls of every
opening. Inspect bevels in evaluated geometry. [seeds.py](seeds.py) uses a
fixed distribution per bin. Window layers sit behind X 0.119. The point
attribute `Hull striation` varies the pigment over a twisted shell, including
faded tips and plain dark hulls. The inclined feed and upper silhouettes
cover an inexpensive interior. Check both layers, chipped grains, the wavy
lower edge, wire contact and the transition to loose seeds from below.

The roof has a broken wind lip, three small melt beads and scattered crystals.
The root's `cheek_frost_min_y_m` records the closest low deposit to the centre
plane. Construction stops below 0.099 m. Inspect the edges for detached snow,
floating droplets and intersections with the hardware.

## Serial review with Mark and Zoe

Use the [Windows stage recipe](STAGE.md) at the integrated revision. Start
with the exact O and W overrides below at 243, `--kind product --component
product --light neutral --width 1920 --samples 16`. Verify the three maps
and object counts survive reopening with auto-execution off. Inspect the
saved project, `study.json` and `000243.png`. If bright points persist on W,
compare 64 samples with every other setting fixed. T and R are optional
diagnostic angles. Each study needs a fresh Tests directory.

| View | Arguments for the stage |
| --- | --- |
| O · black left wall, offset lid, both bins | `--camera -1.52 .74 .13 .13 0 .135 .105 0 .05 64 13` |
| T · wire deck, feed outlet and glazing | `--camera -.17 -.058 .040 .09 -.055 .011 .112 -.065 .012 84 19` |
| W · lens depth, PIR, status light and trim | `--camera -.50 .125 .112 .11 0 .075 .105 0 .05 82 16` |
| R · plate slots, rear hook, screws and straps | `--camera .88 -.36 .196 .275 0 .145 .275 0 .145 66 13` |

The revised 64 mm product camera at 243 looks from +Y, unlike W01 P. Use
`--kind product --component all --light day` without a camera override.
Compare `--bounce 0` and `--bounce 1` with mist, exposure, resolution and
samples held fixed. Locate both window interiors anew. Compare medians and
90th percentiles in matching regions clear of timber and the sill. Inspect
reflections against individual seeds, the dark face, pale stock and roof
snow before changing any colours. Check the second band and right exterior
separately.

The [first motion study](MOTION-W01.md) measured bare rail contact and the
pickup before these changes. Inspect the grip through 682–684 at native size, including
between-frame motion. Keep the front claws clear of the lip and check that
the near pad seats first, the far foot settles second and neither slides.
At 1068 verify the bird, tray and seed from the physical camera. Review the
clean stills and the approved 480–719 interval personally before sign-off.
Return the actual revision, image paths, timing, peak memory and any defects
to Mark. No full render is authorized by this inspection.
