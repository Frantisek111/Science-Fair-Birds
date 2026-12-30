# Sunflower and proso millet in the Bamboo tray

## What the camera resolves

The Windows [W05 tray](review/product-w05-t.jpg) and [oblique](review/product-w05-o.jpg)
at 1920 × 804 are the controls. Both came from `1e55ef8` and precede this finish.
In T2 the long pale kernels around x 925–1260, y 275–387 have spots across
their width. The dark hull near x 1420, y 315 has little surface direction.
Small russet grains repeat the same highlight above the wires. In O2 both
outlets are much paler than the grain behind the slides. Keep the two mixes
distinct and judge their balance again in [daylight](review/garden-w04-pane.jpg).

At the T2 focus plane the 84 mm lens on a 36 mm gate gives about 16 pixels
per millimetre. At the O2 windows the 64 mm lens gives about two. A seam
that reads as a fine line in T2 should merge into the kernel in O2.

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
  interpolation. On exposed kernels it places a narrow lip beside the
  recess. The short variants 4, 7 and 9 lighten across the existing slanted cut.
  Dark shells keep the original **Hull striation** and sometimes a fine
  companion. The unstriped variants remain plain.
* **Seed tone** varies colour, fibre phase and roughness together. The
  placement sequence consumes no extra random numbers. Linked copies still
  share the fields of their source. All relief uses the shading normal.

The two deeper source meshes per bank omit all three fields. Their shared
finishes receive zero fold strength and wear. No image, extra material slot,
subdivision or displacement is needed. Two float triples and one float cost
28 bytes per detailed point before Blender and Cycles overhead. Even charging
every one of [W05's 327,528 unique bank vertices](PRODUCT-W05.md) would be
8.75 MiB of raw attributes across both banks. Count the separate tray meshes
once per unique mesh. This estimate does not predict peak device or system
memory. [Garden W04](GARDEN-W04.md) had only 645 MiB above the commit guard
in SunHead.

## Windows inspection

Mark schedules one process at a time on the verified integrated checkout.
Use [the stage setup](STAGE.md), fresh private folders, disabled scripts,
the existing 1024 MiB RAM and commit floors and 8100 MiB GPU limit. Record
the revision, study receipts, image paths, times and memory peaks. Use
1920 × 804, exposure −0.36, zero shutter and no lettering. Inspect the
reopened project and original PNG at 100%.

1. Repeat [W05 T2 and O2](PRODUCT-W05.md#windows-receipt) at 243 under
   neutral light, 16 samples with the original defocus. Reuse an identical
   integrated O2 if already scheduled for the [cheeks](PRODUCT.md).
   Inspect T2 around row 215 for the continuous pane edge. Follow the
   tapered slivers across the dark hulls and the crease along each pale
   kernel. Reject broad black seams, identical spot highlights or bright
   pinstripes in O2. At x 830–1055, y 467–510 keep all six seated tips,
   straw second and gold fifth. The W05 median there was 89. Check the
   wire shadows alongside the reading.
2. Compare the 156 grain, tray and pickup objects against W05 by evaluated
   positions, connectivity, material indices, transforms and shared data.
   Expect 44,474 / 42,611 pieces, 167,778 / 159,750 unique vertices,
   596 / 531 wire contacts and two retinted grains on the right. Check
   pane gaps 0.15416 / 0.22066 mm and outlet gaps 0.33562 / 0.35644 mm.
   Keep the [wire and deck tolerances](PRODUCT.md) and five slots in order
   `shell`, `groat`, `millet`, `red`, `straw`.
3. Check the unturned pickup at (50, 0, 5.2) mm, size 4.1 × 8.3 × 2.4 mm
   on the 4 mm deck. To see the long face clear of the lip use the product
   setup at 243 with `--camera -.101 -.038 .106 .050 0 .0052 .050 0 .0052 100 19 --sharp`.
   Check for a single seam with a light shoulder and no painted shadow.
4. Repeat [the jaw check](CLEARANCE.md) with `--only pickup --frames 833 834 835 836`
   and [the native study](BIRD-CHECK.md) with `--only feeding`. For matched
   inspection at 834 and 836 use `--kind feet --component grip --light neutral --sharp`
   with `--camera .013 -.156 .064 .050 0 .0052 .050 0 .0052 100 19` and
   the corresponding `--frame`. Follow the same kernel and its fold through
   the transfer. [Motion W02](MOTION-W02.md#kernel) measured attachment at
   834, wire contact through 835 and 0.336641 mm lift at 836. Inspect both
   jaws and the clearance report separately.
5. Match [Pane at 243](GARDEN-W04.md#windows-receipts) under cloud, drop
   0.465 m, low fill 1, 20 samples and separate development with `--maps 2048`.
   Check the two lower windows for a solid reflection band or loss of the
   small loose pieces in the central slot. Hold visual approval for the
   integrated comparisons.
