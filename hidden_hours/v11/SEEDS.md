# Sunflower and proso millet in the Bamboo tray

## What the camera resolves

The [W06 Windows controls](PRODUCT-W06.md) came from `c94c128`. In
[Pickup](review/product-w06-pickup.jpg) the pointed end faces left. At
x 845–1075, y 358–449 the upper edge of the heart has a shallow fold.
The broad right end looks smooth even beside the fine fibres. On the
shell at x 1505–1740, y 245–335 one soft pale border dominates. Compare
the **separate lines** beside the broad margin in [Kaldari’s sunflower
pair](https://commons.wikimedia.org/wiki/File:Sunflower_Seeds_Kaldari.jpg)
and the dry exposed ends in [Delso’s kernels](https://commons.wikimedia.org/wiki/File:Pipas_de_girasol_peladas,_2021-01-05,_DD_041-080_FS.jpg).

At 1920 × 804 the sharp 100 mm pickup view gives about 29 pixels per
millimetre at focus. In [T2](review/product-w06-t.jpg) the 84 mm lens
gives about 16. The lengthwise fibres around x 925–1260, y 275–387 now
read more clearly than in [W05](review/product-w05-t.jpg). Keep them.
At the [O2 windows](review/product-w06-o.jpg) the 64 mm lens gives about
two pixels per millimetre. The narrow lines should merge into the shell
at that distance. Judge the two mixes again in [daylight](review/garden-w04-pane.jpg).

I inspected the following 960 px photographs for shape, colour and surface
direction. Only the observations informed the procedural materials. The
project contains no pixels from these photographs.

| Photograph | Surface observation |
|---|---|
| [Algont, mixed winter feed](https://commons.wikimedia.org/wiki/File:Birdseedmixture.JPG), CC BY-SA 3.0 | Very dark hulls sit next to striped ones. The stripes group unevenly on the shoulders. Smaller grains interrupt long outlines. The photograph also contains other foods outside this mix. |
| [Kaldari, sunflower pair](https://commons.wikimedia.org/wiki/File:Sunflower_Seeds_Kaldari.jpg), public domain | On the right a broad pale margin and several fine lines converge at the narrow end. The kernel on the left has a thin off-centre fold with a lighter rim. |
| [Benjamint444, whole seed and kernel](https://commons.wikimedia.org/wiki/File:Sunflower_seed_whole_and_kernel.jpg), CC BY-SA 3.0 | An almost black hull carries fine longitudinal ridges and a rubbed tip. The extracted heart has a short pale point. |
| [Diego Delso, exposed hearts](https://commons.wikimedia.org/wiki/File:Pipas_de_girasol_peladas,_2021-01-05,_DD_041-080_FS.jpg), CC BY-SA 4.0 | Buff and grey-beige fibres follow the long axis. Some ends are broken across it and show a paler, dry interior. |
| [Gaurav Dhwaj Khadka, white proso](https://commons.wikimedia.org/wiki/File:White_Proso_Millet.jpg), CC BY 4.0 | The small pointed ovals range from cream to honey. The size of the bright catch varies between neighbours. |
| [Miquel Pujol Palol, proso close-up](https://commons.wikimedia.org/wiki/File:LPCC-1018-Gra_de_mill.jpg), CC BY-SA 3.0 | A curved, pale overlap runs along one side of the glossy bracts. [Ontario's description](https://www.ontario.ca/page/proso-millet) also records orange-red hulls. |

## Surface coordinates and cost

[seeds.py](seeds.py) stores three point attributes on the first window mesh
of each bank, the two outlet meshes and the loose shapes including the
pickup. Each grain keeps its own coordinates through settling, shear and
the transfer to the bill.

* **Seed axis** records normalised width, length and depth. The whole pickup
  runs from −1 to +1 along local Y. The short fragments end at +0.70.
* **Seed fold and ends** holds signed distance across a curved meridian,
  strength and end wear. [bamboo.py](bamboo.py) narrows the line after
  interpolation. The short variants 4, 7 and 9 lighten across the existing
  slanted cut. The shell's **Hull striation** keeps the original broad marks.
* **Seed tone** varies colour, fibre phase and roughness together. The
  placement sequence consumes no extra random numbers. Linked copies still
  share the fields of their source. All relief uses the shading normal.

**W06 compared 156 objects.** Each bank has 42 stored batches and one
outlet. Add 68 loose tray pieces and the pickup for 155 seed objects.
The name filter also selected **Tray lip**, the bamboo board. Count
26 distinct seed meshes. Of these, 22 carry all three fields on 149,450
vertices in total. The two deeper sources per bank omit them. Two float
triples and one float cost 28 bytes per detailed point, about 3.99 MiB
before Blender and Cycles overhead. Linked copies share the data.

## What to look for in W07

The revised finish reuses those fields. It changes **Seed fold and ends**
on hearts and hulls. The longitudinal grain, random number sequence, five
colour slots and all vertices stay the same. These are source choices
awaiting Windows comparison.

* **Heart.** Follow the depression at sample 1 of 32 on the upper face.
  The near side rises to a pale lip. A smaller step follows the far edge.
  Towards the rounded heel and point a second noise field shortens the
  fibres to about 0.16 × 0.20 × 0.15 mm in local XYZ. It varies the pale
  surface, roughness and tiny pits only where the ends have worn. The
  broad end keeps its original silhouette.
* **Shell.** Each stripe follows the nearest of the original curved
  markings. The signed distance changes with the local shoulder width.
  One wide margin and three finer strokes pick up different interruptions
  from the existing longitudinal grain. The underlying pigment fades in
  those areas. Plain oil hulls keep their dark sides. Deep courses retain
  just the old broad markings.

## Windows inspection

Mark schedules one process at a time on the verified integrated checkout.
Use [the stage setup](STAGE.md), fresh private folders, disabled scripts,
the existing 1024 MiB RAM and commit floors and 8100 MiB GPU limit. Record
the revision, study receipts, image paths, times and memory peaks. Use
1920 × 804, exposure −0.36, zero shutter and no lettering. Inspect the
reopened project and original PNG at 100%.

Use `--kind product --component product --light neutral --width 1920 --samples 16 --frame 243`.
Share the matching [Product07 studies](PRODUCT.md#matched-windows-inspection)
on the same revision. Compare against the [W06 receipt](PRODUCT-W06.md#windows-receipt).

| Study | Extra stage arguments |
|---|---|
| Pickup | `--sharp --camera -.101 -.038 .106 .050 0 .0052 .050 0 .0052 100 19` |
| T2 | `--camera -.17 -.058 .040 .09 -.055 .011 .112 -.065 .012 84 19` |
| E | `--sharp --camera -.140 -.284 .060 .017 -.105 -.004 0 -.110 -.006 88 16` |
| O2 | `--camera -1.52 .74 .13 .13 0 .135 .105 0 .05 64 13` |

1. In Pickup compare the two crops above for a stepped pale rim, scattered
   wear on the heel and several irregular lines tapering on the same
   shell. Reject a black incision, spots across the middle or stripes
   running around the shoulder. Keep the unturned pickup at (50, 0, 5.2)
   mm, size 4.1 × 8.3 × 2.4 mm on the 4 mm deck.
2. In T2 follow the pane edge at y 215. At x 830–1055, y 467–510 keep
   all six seated tips and their wire shadows, straw second and gold
   fifth. Compare W06 luminance p10, median and p90 of 12, 90 and 170.
   In O2 compare the window medians of 58 at (820,215)–(885,573) and
   56 at (1054,238)–(1120,575). Check for a brighter band of stripes.
   In [E](review/product-w06-e.jpg) check the seeds just over the edge
   near x 1050. Review the separate dowel and ply changes against
   [the stock study](PRODUCT.md#matched-windows-inspection).
3. Compare the 155 seed objects and the separate lip against W06 by
   evaluated positions, connectivity, material indices, transforms and
   shared data. On the seed meshes compare **Seed axis**, **Seed tone**
   and **Hull striation** with W06. Check all three local fields on the
   same 22 meshes. Inspect the new fold and end values separately.
   Expect 44,474 / 42,611 pieces, 167,778 / 159,750 unique vertices,
   596 / 531 wire contacts and two retinted grains on the right. Check
   pane gaps 0.15416 / 0.22066 mm and outlet gaps 0.33562 / 0.35644 mm.
   Check for any vertex more than 0.00001 mm below the deck and compare
   the largest wire centre error with W06's 0.00000746 mm. Keep the
   seed slots in order `shell`, `groat`, `millet`, `red`, `straw`.
4. Use the [full feeding action](CLEARANCE.md#approach-and-lift-on-the-full-action)
   for the [quarter-picture approach](BIRD.md#windows-holds) through 836.
   Check positive jaw height, zero kernel crossings and 0.002–0.008 mm
   seating intervals from 833. Expect attachment at 834, vertex 113 on
   the centre wire through 835 and lift of 0.085282 mm at 835.5 on full
   keys, 0.336679 mm at 836. Inspect [the native study](BIRD-CHECK.md)
   with `--only feeding`. At 834 and 836 match the W06 camera with
   `--kind feeding --component grip --light neutral --samples 20 --sharp`
   and `--camera .013 -.156 .064 .050 0 .0052 .050 0 .0052 100 19`.
   Follow the fold through the lift, then compare the [moving view](FEED.md).
5. Match [Pane at 243](GARDEN-W04.md#windows-receipts) under cloud, drop
   0.465 m, low fill 1, 20 samples and separate development with `--maps 2048`.
   Check the two lower windows for a solid reflection band or loss of the
   small loose pieces in the central slot. Hold visual approval for the
   integrated comparisons.
