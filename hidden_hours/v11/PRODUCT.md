# Bamboo feeder · V11 Windows inspection

The [survey](refs/BAMBOO.md) records the standard single-rail configuration,
the eight reference views and which dimensions are estimates. This build uses
metres and [absolute MapV2 pictures](CONTRACT.md). **The Windows build,
save/reopen and rendered comparisons are pending.** Leave the prototypes in place.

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
member, with a seam under the dowel and a separate treatment for cut ends.
The fine fibre relief is shading only. The three JPEGs represent about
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
| `root`, `rail` | The cylinder runs along Y through (0, 0, −0.006). At Y ±0.095 and between, the radius is 0.006. No displacement or frost on the grip. |
| `deck`, `deck_z`, `lip` | Upper wires at Z 0.004. Nearest lip at X 0.022, top Z 0.011. Look underneath for open mesh and its side supports. |
| `kernel` | Independent mesh, unit scale, unrotated, rest centre (0.050, 0, 0.0052), XYZ size 0.0041 × 0.0083 × 0.0024. Only anatomy animates it. The long axis is Y. |
| `panes`, `chambers` | First +Y, then −Y. Each bank has an opaque interior and four editable batches of real husks, kernels and millet. Scattered tray objects share mesh data. Inspect the 0.016 gap beneath each sheet. |
| `lens`, `objective`, `door` | World Vector (0.105, 0, 0.050), the convex glass object and the cut cover. The sensor view starts 0.001 in front of the glass, looking along −X. Check the small uppercase mark against installed view F. |
| `roof`, `snow`, `pole`, `bracket` | Side hinge toward +Y, 0.060 overhang toward −Y. Snow sits on the lid and cheeks. The two bands pass through slotted steel to the rear post at X 0.300. Its stake continues below GROUND. |

[cabinet.py](cabinet.py) cuts the stock before bevels, checks projected area
against each outline less the through-holes, then closes the walls of every
opening. Inspect bevels in evaluated geometry. [seeds.py](seeds.py) uses a
fixed distribution per bin. Window layers sit behind X 0.119. The inclined
feed and upper silhouettes cover an inexpensive interior. Check for exposed
flat faces, hovering kernels or obvious overlaps in the actual viewing angles.

## Serial review with Mark and Zoe

Use the [Windows stage recipe](STAGE.md) at the integrated revision. Begin
with its isolated neutral product at 243 and a new output directory. Verify
the three maps and object counts survive reopening with auto-execution off.
Inspect the saved project, `study.json` and `000243.png`. Use the same
product settings with rake light and one of these optional camera overrides
to diagnose specific problems. Each needs its own fresh Tests directory.

| View | Arguments for the stage |
| --- | --- |
| O · black left wall, offset lid, both bins | `--camera -1.52 .74 .13 .13 0 .135 .105 0 .05 64 13` |
| T · wire deck, feed outlet and glazing | `--camera -.17 -.058 .040 .09 -.055 .011 .112 -.065 .012 84 19` |
| W · lens depth, PIR, status light and trim | `--camera -.50 .125 .112 .11 0 .075 .105 0 .05 82 16` |
| R · plate slots, rear hook, screws and straps | `--camera .88 -.36 .196 .275 0 .145 .275 0 .145 66 13` |

The main 243 camera sees the opposite return to O. Check its pale edge,
the grain direction on all stock, dark paint, reflections and seed separation
again in the integrated garden. The 3 mm acrylic uses IOR 1.49 for viewing
rays. Only direct shadow rays use a weakly tinted transparent path, an
approximation to keep both bins lit without special caustics. The second
band position, right exterior, pickup pose and fill levels need visual review.

Inspect the integrated grip through 682, 683 and 684 at native size, including
between-frame motion. Keep the front claws clear of the lip and check that
the near pad seats first, the far foot settles second and neither slides.
At 1068 verify the bird, tray and seed from the physical camera. Review the
clean stills and the approved 480–719 interval personally before sign-off.
Return the actual revision, image paths, timing, peak memory and any defects
to Mark. No full render is authorized by this inspection.
