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

## What the second comparison revealed

The [Windows W02 report](PRODUCT-W02.md) records the failed first build,
the Blender math node correction and the successful studies at `5fded64`.
O retained the proportions and showed a less repetitive mix. The panes
remain subtle against a neutral background. W at 64 samples resolved the
upper lens reflection, with residual grain low on the left. Retain the
optical stack for the comparison under winter light.

T exposed a broad brown wedge between the seeds. It ended in a sharp line
above the mesh. The earlier backing also showed between the grains in W.
The [tray detail](https://cdn.shopify.com/s/files/1/0782/9346/7416/files/Feeder_Bamboo2.7_480x480.jpg?v=1697610509)
shows the open wire floor and clear outlet. The revised model removes the
backing throughout both chambers. Every visible seed is a closed mesh island.

## What W03 resolved and what to keep

[T2, W64 and O2](PRODUCT-W03.md) at `6baf682` show separate grains down
to the wires. The straight backing has gone. T2 still shows six similar
russet grains shoulder to shoulder. O2 shows four near-equal white strokes
along the lid. In [daylight at 100](GARDEN-W03.md) they almost merge into
one line. The W04 changes address those two details.

**Keep the shadow below the camera compartment.** The installed front in
the [product survey](refs/BAMBOO.md) shows a suspended centre and dark floor.
The bottom of the cover and the underside of that floor are both at Z 13 mm.
The upper wires reach 4 mm. The resulting 9 mm slot runs back under the
compartment, admitting very little light. T2 loses detail there, while O2
retains the lower edge of the door. Check that the loose seeds still separate
from the wires in the daylight product view at 243. If the slot remains
featureless, inspect it under rake light before adjusting the lateral return.
Preserve the opening and existing finishes.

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
| `panes`, `chambers` | First +Y, then −Y. Each bank starts with a control empty, followed by its linked mesh objects and the outlet. Scattered tray pieces share mesh data. Inspect the 0.016 opening beneath each sheet. |
| `lens`, `objective`, `door` | World Vector (0.105, 0, 0.050), the convex glass object and the cut cover. The sensor view starts 0.001 in front of the glass, looking along −X. Check the small uppercase mark against installed view F. |
| `roof`, `snow`, `pole`, `bracket` | Side hinge toward +Y, 0.060 overhang toward −Y. The lid carries its drifts and meltwater. `snow` holds the cheek frost. Two bands pass through slotted steel to the rear post at X 0.300. Its stake continues below GROUND. |

[cabinet.py](cabinet.py) cuts the stock before bevels, checks projected area
against each outline less the through-holes, then closes the walls of every
opening. Inspect bevels in evaluated geometry. [seeds.py](seeds.py) uses a
fixed distribution per bin. The point attribute `Hull striation` varies
the pigment over a twisted shell, including faded tips and plain dark hulls.

The oblique survey shows a flat lid. Its closed surface at Z 0.296 stays
level. **Wind on the lid** is a child mesh seated against the local top
face. The high bank on the long overhang slopes away towards +X and +Y.
Follow the [winter survey](refs/GARDEN.md) for gaps between deposits and
the uneven transition from loose snow to a thin wet edge. Inspect the
seven low beads and the pressed frost where the snow thins below 1.2 mm.
The snow mesh records `crest_m` and `footprint_upper_m2`. The latter sums
the plan area including buried edges. Expect less than 0.0259 m², half the
lid. The mesh checks 0.8 mm clearance from the outer edges around a 0.72 mm
bevel. The root's `cheek_frost_min_y_m` records the closest low deposit to
the centre plane. Construction stops below 0.099 m.

## Building a supported pile

Each layer settles from the wires up. The widest outlines of its grains lie
in a shared vertical plane. For each tilt, the builder tries several positions
and lowers the grain until its underside touches the upper contour of the
pile. It checks the vertices of both curves. A grain that reaches the floor
shifts its lowest point onto a wire at the 1.26 mm pitch, then seats again.
This models contact in a static pile. It does not simulate friction or rolling
after a disturbance.

The three distinct window meshes use 3.60, 2.60 and 3.70 mm of depth.
Fourteen groups span 138.6 mm behind the slide. Deeper groups reuse the
three meshes in varying order with occasional half turns about a centre
chosen to map wires onto wires. Each bin has one more mesh containing nine
shorter piles under the opening. The outlet widens beyond the guides and
leans toward the front along the wires. Individual grains stay selectable
as linked islands in Edit Mode. Editing a shared mesh affects all its uses.

Inspect **Left grain** and **Right grain** on reopening. Their properties
`pane_gap_m` and `outlet_gap_m` give the minimum separation behind and
below the slide. Both should be positive. Compare `wire_contacts` and
`unique_vertices` with the console, and `pieces` and `on_wires` per object.
The source measurement `wire_error_m` records the largest lateral or height
error at a grounded grain’s lowest vertex before Blender stores the mesh.
Check the evaluated geometry independently.
The feeder root's `bin_pieces` includes the deep copies. Report actual build
time, peak commit and VRAM alongside the image checks.

## Closed hinge and W05 inspection

The [W04 Windows pair](PRODUCT-W04.md) at `169f257` confirmed the two
colour changes and matching geometry in all 156 inspected grain objects.
In T2 a pale grain and a golden grain interrupt the red stripe. The six
silhouettes still line up on the wires. Keep the pile fixed for daylight.
If the line remains conspicuous, inspect the similarity of their highlights
and hull markings before touching their verified seats.

O2 now shows a higher broken drift over the long overhang. Its low camera
hid a separate mechanical fault. The solid hinge barrels crossed the wood
above and below by 1.09 mm and the seal by 0.19 mm. The pin ran through
solid metal. The [open-cover survey](refs/BAMBOO.md) and [assembly
guide](https://support.birdfy.com/product/birdfy-feeder-bamboo/assembly-and-device-care/)
establish the location and use of the hinge. The internal fit below is a
reconstruction for a closed still. An opening motion would need a separate
study of the leaves, fasteners and swept clearances.

### Nominal section in millimetres

The X axis of the pin passes through Y 108.4, Z 283.5. Both ledges start
with a slope at Y 105.9 and reach their bearing flats at 107.1. The axis
lies 1.3 mm beyond that shoulder and 1.6 mm inside the outer edge.
The lower seat continues from the dark return into the rear wall at X 258.

| Part | Closed geometry to check |
| --- | --- |
| Lid | Top 296, underside 284, seat 285.09. Preserve the 185 × 280 plan and the bevel. |
| Return and rear | Top 283, seat 281.91. Both flats touch the 1.59 radius barrels. |
| Nine knuckles | Centres X 100 through 252 at 19 pitch. Length 18.55, gap 0.45. Through bore radius 0.75 with a short taper to 0.69 at the centre of each end knuckle. |
| Steel pin | X 89–263, radius 0.69. Nominal radial clearance 0.06 along the straight bore, decreasing to zero at the two locating rings. Matching 64-sided sections share the same angular registration. |
| Rubber seal | Z 283–284. Outer Y −107 to +105. The unchanged opening ends at +98. The 7 mm strip clears the nearest barrel by 1.81 mm. |

### Windows pair and mesh checks

Use the [Windows stage recipe](STAGE.md) at the integrated revision in fresh
private directories. For 243 repeat O2 exactly as below with defocus and
zero shutter. Compare the black side joint against W04, including the front
corner, dark gaps in the snow and camera rim. Add **H** from +Y, with the
same product component, width and sample count. Use rake light to read the
barrel rims. The 36 mm gate spans about 225 mm here. Each gap should occupy
about four pixels at 1920. Inspect the eight gaps, the two ends and any
light leaking through the seam. H-end is optional if the rear join is unclear.

| Diagnostic | Arguments for the stage |
| --- | --- |
| H · entire hinge | `--light rake --sharp --camera .176 .734 .2835 .176 .1084 .2835 .176 .1084 .2835 100 19` |
| H-end · rear join | `--light rake --sharp --camera .333 .307 .2885 .247 .1084 .2835 .247 .1084 .2835 100 19` |

Reopen with automatic execution disabled. Inspect evaluated world meshes
after bevels. At X 100, 119, 252 and 260 intersect triangles with the YZ
plane. Check closed contours and signed gaps against the actual facets.
Expect contact at both bearing flats and at the two locating rings. At
119 and 260 the pin should clear the bore all around. Report any penetration
beyond 0.001 mm and the minimum clearance on the ramps. Inspect the whole
seal for continuity and compare its opening, the rear cable port, post,
rail and lens apex against W04. Check matching UVs on unchanged board faces.
The original snow measured 8.957 mm high, 0.01267788 m² at the base with
1.000 mm minimum setback and seven seated beads. Compare those values
and the grain measurements below before accepting the change.

## W05 exposed bamboo and perch

The [installed front](https://www.birdfy.com/blogs/tutorial/how-to-mount-your-birdfy-feeder-bamboo-on-a-pole-birdfy-feeder-bamboo-tutorial)
has one dowel. In the [field photographs and tray detail](https://www.techradar.com/cameras/netvue-birdfy-bamboo-review)
the extra rails belong to the extension. Use those views for finish only.
In the 1200 px lawn view the pale front edge at right is about 15 px wide
near the top. A darker, irregularly divided strip occupies roughly half.
It also shows along the tops of the cheeks. The camera cover has long
upright strands. The paler bars sit in small, dull cut sockets in front
of a striped lip. The project embeds none of these photographs.

The [neutral W04 cabinet](PRODUCT-W04.md) already shows a rounded highlight
on the dowel. In [W04 Pane](GARDEN-W04.md) at 243 it merges with the lip.
Both wide weather views leave the cabinet shaded. Grasp at 683 resolves
grain and ice under the near foot. Keep that fine scale and the 6 mm radius.

### Reading a cut

The following are modelling estimates. The right return and both cheeks
have **3.1 / 4.8 / 3.1 mm** layers. The cover and lip have **2.6 / 4.8 / 2.6 mm**
layers. Each remains one solid. In [bamboo.py](bamboo.py) the point attribute
`Bamboo stock · metres` stores distance along and across the outer grain
with a fixed offset per piece, then signed depth from its midplane. The
core occupies the central ±2.4 mm, with a 0.14 mm transition at each bond.
Check it on profiles, inside cuts and over the nicked lip.

The middle strips run across the outer grain. Their nominal spacing is
about 15 mm with unequal divisions. Their pores affect colour, roughness
and bump together. Long groups in the skins span about 1.2 mm across the
grain. The registered maps and the [fine dowel fibres](RAIL.md) retain
their physical scales. The lip is darker and the turned bamboo a little
paler. The bored walls use the transverse cut finish. Geometry and light
provide the contact shadow. No material displaces the mesh.

On reopen inspect the five `skin_m` readings on **Bamboo | Grip origin**.
Both `socket_gap_m` values compare the 64 flats of each 6.04 mm bore with
the full round dowel. Expected clearance at a flat is about **0.0327 mm**,
increasing to 0.040 mm at a vertex. The construction checks precede bevels.
Inspect the evaluated XZ sections at Y ±104.5 mm and the four bore mouths.
Reject penetration, an unbroken dark ring painted over the rod, a core
stripe on the broad face or a discontinuity through a bevel.

### Matched views and held-out checks

Use the O2 and T2 settings below in fresh **Product05** folders. Reuse O2
from the hinge check. For daylight use the [two-process W04 settings](GARDEN-W04.md)
at 1920 × 804 with 20 samples, zero shutter, `--maps 2048` on development,
`--weather cloud` and the 0.465 m return. Keep at least 1024 MiB each of
free RAM and commit and the 8100 MiB GPU guard. Record the actual revision,
projects, images, receipts and peaks. Reuse the [lighting study](LIGHT.md)
for the other skies. Compare like exposures and focus.

Use native windows with upper-left origin and exclusive upper bounds.
Inspect the W04 originals first. Reserve the controls for checking the
proposed finish after the wood comparison.

| Study | X × Y in pixels | Inspect |
|---|---|---|
| Product O2 243 | 1166–1185 × 175–578 | Darker segmented centre between two pale edges. Compare with the grain on the cover at 926–1006 × 201–403. |
| Product O2 243 | 929–1156 × 648–722 | Read the roll of the rod against the lip. Follow it into the socket at 1214–1276 × 641–717. |
| Garden Pane 243 | 1172–1194 × 160–395 | Check the same edge in diffuse light above the bright patch. Compare the rod at 951–1118 × 665–740. |
| Control · Product T2 243 | 770–1607 × 202–231 | The slide edge remains continuous across individual grains. Check the original two pale accents below. |
| Control · Product O2 243 | 924–1020 × 414–609 | The small lettering and silver rim remain readable against the stronger grain. |
| Control · Garden Grasp 683, `--angle grasp` | 955–967 × 486–489 and 955–967 × 500–503 | Near heel shadow and wood. W04 median L was 31 and 117. Check the frost left of the heel and all toe tips. |
| Control · Garden Day and SunDay 100 | 1084–1285 × 490–525 | Inspect the rod and both cheeks in cloud and break. Keep the two lower pane probes clear as in W04. |

[W05](PRODUCT-W05.md) at `1e55ef8` shows a pale rod against the darker lip
in O2. T2 retains the pane line and two front accents. H resolves all eight
hinge gaps and both pin ends. The hinge sections pass for the closed pose.
The matched daylight comparison remains open.

## W06 cheek repair and comparison

The sharp [W05 E view](review/product-w05-e.jpg) reveals two fans between
the rail end, pilot hole and screw. Thin lines extend towards the corners.
The original broad surfaces face out. After the bevel, eight of 136
triangles on **each** face point inwards, totalling 31.038 mm² per face.
The broad material slot, signed depth and UVs agree across the streaks.

In [cabinet.py](cabinet.py) the flat field ends 1.20 mm inside the stock
perimeter and 1.20 mm radially beyond each drill radius. Four strips and
three rings of quads connect those fixed edges to the real outline. Only
the outer edges of those strips and the actual hole mouths meet the
0.44 mm bevel. The closest two support rings still have 2.66 mm between
them. Keep both cheeks editable with the four-segment modifier intact.

### Windows repeat

Use the [stage base](STAGE.md) at the integrated revision in fresh private
`Tests/Product06` folders. Match W05 exposure, gate and zero shutter.
Keep E sharp and O2 focused on the objective. Read the original 1920 × 804
images at native size. Reuse O2 if already scheduled at that revision.

```powershell
$product = @('--kind','product','--component','product','--width','1920','--samples','16','--frame','243')
& $blender @base @product --out Tests/Product06/E --light neutral --sharp --camera -.140 -.284 .060 .017 -.105 -.004 0 -.110 -.006 88 16
if ($LASTEXITCODE) {throw 'Inspect the cheek geometry before continuing'}
& $blender @base @product --out Tests/Product06/O2 --light neutral --camera -1.52 .74 .13 .13 0 .135 .105 0 .05 64 13
if ($LASTEXITCODE) {throw 'Inspect the oblique comparison'}
```

In E follow the upper wedge from (805,395) towards (1155,365) and the
lower one from (810,625) to the screw. Look past the holes to both corners.
Reject residual lines, a visible ring at a support edge, pinched highlights
or a break in the grain. Check the bore shadow, recessed end, screw and
thin frost. In O2 inspect the opposite cheek at X 798–898, Y 640–735 and
the rod against the lip. The nominal clearance is subpixel in E.

### Four faces and two bores

Reopen with automatic execution disabled. Compare raw and evaluated meshes
on both sides of **Left dowel cheek** and **Right dowel cheek**.

* Check world X −14 to 84, Z −24 to 13 and absolute Y 99 to 110 mm.
  Expect 136 interior triangles and 132 margin quads per raw cap. Check for
  two opposite uses of each mesh edge. On the evaluated mesh,
  measure the cross product on every planar loop triangle at each Y boundary,
  including split quads. Require positive area towards local −Y on the low
  side of each board and +Y on the high side. Report reversed area, collapsed
  triangles and movement of the 132 inner vertices per face.
* Check slot 0 on both flats, slot 1 on all 64 straight socket walls per
  board and signed stock depth against local Y. The planar UVs follow local
  X and +Z for −Y normals, X and −Z for +Y normals, plus fixed offsets.
  Check all four transitions into the bevel and the two 3.1 mm skins.
* Repeat the W05 sections at Y ±104.5 mm. The three holes share Z −6 mm
  with X 0, 13 and 27 mm and radii 6.04, 1.90 and 3.00 mm. Check the
  64 flats against both a 6 mm circle and the actual 192-sided rail.
  W05 measured minima of 0.03272 and 0.03352 mm respectively. Record
  the radius range at each eased mouth. Expect a uniform radius near
  6.48 mm and a 0.2 mm end recess. W05 varied from 6.3535 to 6.6484 mm.
  Compare the rail, screw seats and frost directly with W05.

## W07 exposed fibres

[W06](PRODUCT-W06.md) at `c94c128` removed the dark fans and held all
four cheek mouths round. In [E](review/product-w06-e.jpg) three straight
lines still divide the end of the perch. The middle of the front cut looks
almost solid. In [Pickup](review/product-w06-pickup.jpg) the exposed strip
along the bottom of the picture looks covered with round dots.

[Birdfy's tray](https://www.birdfy.com/blogs/tutorial/how-to-disassemble-and-clean-your-birdfy-feeder-bamboo-tutorial)
shows long streaks on the lip and irregular short marks along its top.
The [installed perch](refs/BAMBOO.md) establishes the pale roll, but the
photographs cannot resolve its vessels. Compare the clumps and clearer
spaces in [Huang et al., figures 3–4](https://orca.cardiff.ac.uk/id/eprint/107197/1/10.1007%252Fs00226-016-0865-6.pdf#page=8)
and the perpendicular sections in [Ahvenainen et al., figure 1](https://doi.org/10.1186/s13007-016-0155-1).
Both studies of moso bamboo are [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
They guide the structure by analogy. The feeder's species is unknown.
No reference pixels enter the material.

### Following one bundle around a corner

The [grip field](RAIL.md) now drives the crosscut in slot 1 of **Landing rail**.
Both slots read local metres. The side retains its crown polish and lower
arc blend. **Bamboo | Dowel section** cuts through the same strands at
Y ±109.8 mm. The original divided end stock remains on the plain boards
and stained parts. Check the six image nodes on the roll and three on the
ends. All nine should resolve to the original three external images.

| Member | Skin fibres and end plane | Core fibres and end plane |
|---|---|---|
| Round rail | Y along the rod, XZ at either end | One continuous field |
| Cheek | X across the broad face, YZ at the front | Z up the front, XY at the top |
| Tray lip | Y along the rail, XZ at the cheek | Z up the ends, XY along the top |
| Right return | Z up the face, XY at the top | X into the case, YZ at the front |
| Cover | Z up the door, XY at the top | Y across the door, XZ at the sides |

In the material editor follow **Vessel profile**, **Pale tissue** and
**Sanded fibres**. Openings darken the stock, interrupt the reflection
and lower the bump. The core variation reaches at most 0.64. Each strip
adds up to 0.12 to the colour input alone. This preserves fibre detail up
to the ramp's 0.76 stop. The bond mask and the outer face maps stay fixed.

### Matched Windows inspection

Use the [stage base](STAGE.md#first-use) on the integrated revision in
fresh private `Tests/Product07/<view>` folders. Match W06 at 1920 × 804,
AgX −0.36 EV, zero shutter and default denoising. Use
`--kind product --component product --light neutral --width 1920 --samples 16 --frame 243`.
Keep the memory guard and reopen with automatic execution disabled.

| View | Extra stage arguments |
|---|---|
| E | `--sharp --camera -.140 -.284 .060 .017 -.105 -.004 0 -.110 -.006 88 16` |
| O2 | `--camera -1.52 .74 .13 .13 0 .135 .105 0 .05 64 13` |
| Pickup | `--sharp --camera -.101 -.038 .106 .050 0 .0052 .050 0 .0052 100 19` |
| High tray | `--sharp --camera -.128 -.213 .156 .022 -.082 .008 .027 -.0771 .011 88 16` |

* **E.** Follow the two narrow skins down the front edge. In the core
  at x 452–485, y 250–545 compare the 90th percentile of absolute luma
  changes three pixels across and three down. Expect more variation across
  than along the upright fibres. Inspect x 690–834, y 458–580 for a natural
  spread of small openings without the three rulings. A central 0.15 mm
  vessel spans about three pixels before foreshortening. Keep the shadow
  above, light crescent below and W06 grain slope of 11.95° on the flat.
* **O2.** Check both sockets and the pale roll against the lip. Use the
  W05 windows above for the upright, door, lettering and camera rim.
* **Pickup and High tray.** At lower left in Pickup follow the middle ply
  across a strip boundary. Keep the isolated heart, wires and shadows.
  The new 88 mm view spans about 102 × 43 mm at the aim. Follow the top
  past the nick at Y −77.1 mm to the joint at −99 mm. Look for varied
  bundle ends between long skins. Reject punched dots or a painted border.
* **Grasp.** Reuse the [daylight recipe](GARDEN-W04.md) at 683 with
  `--kind feet --frame 683 --component all --angle grasp --light day --weather cloud --width 1920 --samples 20 --build-only`
  and develop at `--maps 2048`. Check the W05 control patches, dry crown,
  heel shadow and frost. Record any pose or lighting changes separately.

Compare the W06 raw and evaluated meshes, UVs, stock depths, slot indices,
screw seats and slotted hanging plate. Preserve the 0.2 mm recess,
0.033526 mm minimum clearance to the faceted rail and the 156 feed objects
from the W06 audit. Return the revision, image and receipt paths, memory
peaks and native views for review.

## W04 comparison settings and grain checks

Use the [Windows stage recipe](STAGE.md) at the integrated revision. Match
the W03 T2 and O2 overrides below at 243 with
`--kind product --component product --light neutral --width 1920 --samples 16`.
Keep defocus and zero shutter. Verify the three maps and object counts survive
reopening with auto-execution off. Inspect the saved project, `study.json`
and `000243.png`. W64, R and the raised view are optional diagnostics for
Mark to schedule. Use a fresh private Tests directory for each study.

| View | Arguments for the stage |
| --- | --- |
| O · black left wall, offset lid, both bins | `--camera -1.52 .74 .13 .13 0 .135 .105 0 .05 64 13` |
| T · wire deck, feed outlet and glazing | `--camera -.17 -.058 .040 .09 -.055 .011 .112 -.065 .012 84 19` |
| W · lens depth, PIR, status light and trim | `--camera -.50 .125 .112 .11 0 .075 .105 0 .05 82 16` |
| R · plate slots, rear hook, screws and straps | `--camera .88 -.36 .196 .275 0 .145 .275 0 .145 66 13` |
| Raised · lid surface and meltwater | `--camera -.365 .195 .711 .1765 -.03 .296 .145 -.03 .296 42 16 --sharp` |

**T2.** At 1920 × 804 compare x 830–1055, y 467–510 and the continuous
acrylic edge near y 215. On the right outlet check `retinted_grains` for two
changes. At Y −50.4 and −56.7 mm the builder selects the foremost grounded
red grain within one wire pitch of each mark, from courses with X below
103 mm. It assigns the existing `straw` and `millet` slots respectively.
Compare the evaluated positions, face connectivity and pickup against W03.
Expect identical positions and connectivity throughout both banks.

| Bank | Pieces / at outlet | Unique vertices | Wire contacts | Pane / outlet gaps in mm |
| --- | ---: | ---: | ---: | ---: |
| Left | 44,474 / 360 | 167,778 | 596 | 0.15416 / 0.33562 |
| Right | 42,611 / 359 | 159,750 | 531 | 0.22066 / 0.35644 |

These are W03 measurements. Its largest stored offset from a wire centre
was 0.00000746 mm. Recheck all 87,085 pieces and reject any vertex below
the deck by more than 0.00001 mm. Inspect gaps higher in the pile by eye.

**O2 and 100.** Compare x 670–1290, y 60–136 in O2. Look for dark breaks,
one stronger catch on the right, a low broken edge on the left and a clean
hinge. Inspect the same silhouette at x 1100–1330, y 286–327 in the
[daylight studies](LIGHT.md) at 100. Reuse those images. Changes in lighting
and planting affect this comparison. Reject a continuous white trim, repeated
peaks, detached tips or a visible mesh grid. If the low views hide the
contact, inspect the raised view. Compare W at 64 samples if the unaltered
optics or rear shells appear to have changed.

At 243 use the daylight product view from the same lighting review with
`--kind product --component all --light day` and the default camera.
Locate both window interiors anew. Compare medians and 90th percentiles
in matching regions clear of timber and the sill. Inspect reflections
against individual seeds, the dark face, pale stock and roof snow before
changing any colours. Check the second band and right exterior separately.

The [first motion study](MOTION-W01.md) measured bare rail contact and the
pickup before these changes. Inspect the grip through 682–684 at native size, including
between-frame motion. Keep the front claws clear of the lip and check that
the near pad seats first, the far foot settles second and neither slides.
At 1068 verify the bird, tray and seed from the physical camera. Review the
clean stills and the approved 480–719 interval personally before sign-off.
Return the actual revision, image paths, timing, peak memory and any defects
to Mark. No full render is authorized by this inspection.
