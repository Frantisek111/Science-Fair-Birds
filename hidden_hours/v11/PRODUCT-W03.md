# Bamboo W03 | Windows product inspection

**The exposed backing in W02 is covered.** The spill now reaches the wire floor in separate grains. The short row of reddish seeds at the front and deep shadow under the central compartment still deserve review. These three isolated stills are technical comparisons.

## Tray and slide

![T2 at 84 mm](review/product-w03-t.jpg)

The acrylic edge runs continuously near y 215 between the two guide ends. Its reflection cuts across the apparent outlines of several seeds. The measured clearance below rules out those vertices crossing the nominal slide. The outlet pile varies in height and reaches past the guides. There are small gaps and local shadows at the wires. A short line of similarly coloured round grains near x 845–1050, y 490 looks arranged. The broad, straight brown backing in [W02](PRODUCT-W02.md) is no longer visible. In x 830–1549, y 315–459 the 10th percentile / median / 90th percentile changed from 31 / 80 / 175 to 35 / 119 / 177.

The [product survey](refs/BAMBOO.md) records the [removable wire tray](https://cdn.shopify.com/s/files/1/0782/9346/7416/files/Feeder_Bamboo2.7_480x480.jpg?v=1697610509) behind the lip. Here the loose centre pieces are isolated against dark wires, with little detail under the camera door. The blurred foreground lip hides the front edge. This angle cannot verify the underside opening, the pickup animation or support between every pair of seeds. The direct reference image request failed during this pass. Comparisons use the earlier reference inspection and survey.

### Reopened T2 measurements

Read the saved project with automatic execution disabled and evaluated both grain banks. The nominal inside plane is X 119 mm, deck Z 4 mm and slide bottom Z 20 mm. The resulting 16 mm opening is separate from the small clearances below. Recomputed the closest bank X behind the pane and the highest outlet Z below it. Both agree with the stored properties within 0.00001 mm.

| Bank | Pieces including linked copies | Outlet pieces | Unique vertices | Wire contacts | Pane gap mm | Outlet gap mm |
|---|---:|---:|---:|---:|---:|---:|
| Left | 44,474 | 360 | 167,778 | 596 | 0.15416 | 0.33562 |
| Right | 42,611 | 359 | 159,750 | 531 | 0.22066 | 0.35644 |

Each bank has 43 batches. Their combined 87,085 pieces match the feeder root. The evaluated vertices within 0.00001 mm of the deck matched the reported contact totals. None lay below that tolerance. The largest Y offset from the nearest 1.26 mm wire centre was 0.00000746 mm after storage. The generator logged a worst wire error of 1.39 × 10⁻¹⁷ m before storage. These checks cover bank and outlet vertices against ideal planes and wire centres. They do not prove that every higher grain rests on another or exclude hidden intersections between grains.

## Optical module

![W64 at 82 mm](review/product-w03-w.jpg)

The [door reference](https://cdn.shopify.com/s/files/1/0782/9346/7416/files/Feeder_Bamboo2.4_480x480.jpg?v=1697603399) shows the central module against vertical bamboo. Here the smoked upper window, asymmetric light ports, separate silver trim and curved lens remain distinct. The top glint is continuous but angular. The lower left reflection remains speckled at 64 samples. Mean absolute horizontal difference in x 929–936, y 556–573 was 8.76 versus W02's 8.79. This describes contrast, not an isolated noise estimate. Dark hulls, pale kernels and small millet overlap with visible pieces in the recesses. The surfaces are dense. Glazing remains subtle away from the lower edge.

## Cabinet

![O2 at 64 mm](review/product-w03-o.jpg)

The [oblique reference](https://www.birdfy.com/cdn/shop/files/nest_3.png?v=1753254737&width=720) and [installed front](https://cdn.shopify.com/s/files/1/0782/9346/7416/files/Feeder_Bamboo5.6_480x480.jpg?v=1697612277) show the offset roof, dark return, opposite upright and single rail between projecting side cheeks. The cabinet silhouette follows those proportions. The rail meets both cheeks and the near fastener is visible. There is no obvious flange collision in projection. The dark slot under the centre is pronounced. The left seed line sits higher than the right. Roof deposits are broken but still similarly bright and regularly spaced. The physical product mark remains. No overlays were added.

Window medians / 90th percentiles changed from 51 / 128 to 64 / 143 on the left and 52 / 115 to 66 / 128 on the right. Each region is 44 pixels wide centred on x 850 or 1080 at y 255–549. All pixel measurements use Pillow L on the upper eight bits of the original RGB16 PNGs. Seed layout affects the readings. Neither outdoor reflections nor dimensional accuracy can be inferred from these neutral views alone.

## Reproduction

Clean isolated Science-Fair-Birds Windows checkout `6baf68241058406dfa7c854019612f086ed41f0e`, private V11 Library present. Blender 5.1.2 Cycles OptiX, RTX 4060 Laptop GPU on driver 617.14. Free / total MiB at preflight were 9078 / 32454 RAM, 8943 / 58433 commit and 5974 / 8188 GPU. Disk free 90590724096 bytes. Ran serially with 1024 MiB RAM and commit floors and 8100 MiB GPU guard. All three builds and the read-only T2 inspection exited zero. No additional pictures.

Use the [W02 PowerShell base](PRODUCT-W02.md) with factory startup and automatic execution disabled. Each private directory beneath `Film/V11/Tests/Product03/` retains product.blend, 000243.png and study.json. Logs and memory samples sit beside the directories. Verified project, picture, source and MapV2 hashes. The corresponding W02 cameras, frame numbers, image settings, sharp flags, exposure and lighting matched. Shutter zero. Review JPEGs are 1920 × 804, quality 97, 4:4:4 without descriptive metadata.

| Folder | Build and reopen s | Render s | Wall s | Minimum free RAM MiB | Free commit start / minimum MiB | Peak GPU MiB |
|---|---:|---:|---:|---:|---:|---:|
| T2 | 7.676 | 4.088 | 17.00 | 7994 | 9029 / 5793 | 3584 |
| W64 | 7.618 | 6.722 | 18.31 | 8005 | 8991 / 6328 | 3176 |
| O2 | 7.476 | 3.530 | 15.33 | 7942 | 8949 / 6287 | 3176 |

Read-only T2 inspection took 5.94 s. System-wide samples can miss brief peaks.

```powershell
& $blender @base --out Tests/Product03/T2 --width 1920 --samples 16 --kind product --component product --light neutral --camera -.17 -.058 .040 .09 -.055 .011 .112 -.065 .012 84 19
& $blender @base --out Tests/Product03/W64 --width 1920 --samples 64 --kind product --component product --light neutral --camera -.50 .125 .112 .11 0 .075 .105 0 .05 82 16
& $blender @base --out Tests/Product03/O2 --width 1920 --samples 16 --kind product --component product --light neutral --camera -1.52 .74 .13 .13 0 .135 .105 0 .05 64 13
```
