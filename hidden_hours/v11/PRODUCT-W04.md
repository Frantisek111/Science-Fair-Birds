# Bamboo W04 | Windows product inspection

**The two new colours break up the red row. The revised snow leaves broad dark gaps.** The closed lid reads cleanly from O2. Laura should check the hinge fit before any opening study. The nine knuckles extend 1.09 mm above the nominal underside of the lid.

## T2 at 84 mm

![Outlet and tray](review/product-w04-t.jpg)

In [W03](PRODUCT-W03.md) six reddish grains lined up near the wire floor. The second and fifth now look pale and golden. The grains still sit in a line but no longer form a continuous red stripe. In x 830–1055, y 467–510 the 10th percentile / median / 90th percentile changed from 10 / 75 / 153 to 12 / 87 / 168. Pixel checks use Pillow L on the upper eight bits of the original RGB16 PNGs.

The clear slide edge remains continuous near y 215. It appears to cut across some grain outlines. Both banks clear the nominal planes. The outlet pile falls past the guide ends in distinct kernels, dark husks and small millet, with irregular shadows and strips of exposed wire. The [tray photograph](https://cdn.shopify.com/s/files/1/0782/9346/7416/files/Feeder_Bamboo2.7_480x480.jpg?v=1697610509) shows fine dark mesh immediately behind the lip. The foreground lip is defocused here. Individual wires disappear in the deep shadow under the door.

The evaluated cover and compartment floor both start at Z 13 mm. The wire tops at 4 mm leave the intended 9 mm centre slot. The separate opening under the slide is 16 mm high, up to Z 20 mm. Pane clearances use X 119 mm.

| Bank | Pieces / at outlet | Unique vertices | Wire seats | Pane / outlet gap mm |
|---|---:|---:|---:|---:|
| Left | 44,474 / 360 | 167,778 | 596 | 0.15416 / 0.33562 |
| Right | 42,611 / 359 | 159,750 | 531 | 0.22066 / 0.35644 |

Reopened W03 T2 and both W04 projects with scripts disabled. All 156 compared objects matched by name and digest of evaluated world coordinates, world transform, face starts and loop vertex indices. This includes 43 batches per bank, loose tray objects and the pickup at (50, 0, 5.2) mm. The outlet counts carry over from W03 with identical geometry. Both W04 roots report 87,085 bank pieces. Only the right outlet changed face assignments. Its `retinted_grains` is 2. Of the red faces, 48 changed to straw and 48 to millet. No other material index changed in this set.

Recounted all wire seats within 0.00001 mm of the deck. No bank vertex lay below that tolerance. Maximum offset from the nearest 1.26 mm wire centre was 0.00000746 mm. This checks vertices against the nominal surfaces. It cannot establish support or exclude intersections throughout the deeper pile.

## O2 at 64 mm

![Lid and cabinet](review/product-w04-o.jpg)

The [filled oblique view](https://www.birdfy.com/cdn/shop/files/nest_3.png?v=1753254737&width=720) and [installed front](https://cdn.shopify.com/s/files/1/0782/9346/7416/files/Feeder_Bamboo5.6_480x480.jpg?v=1697612277) show a dark left return, long right overhang, narrow pale upright, suspended centre and one dowel between projecting cheeks. These proportions read well here. The bin contents appear coarser and darker than in the catalogue. Both windows show individual grains and unequal fill levels. The glazing is subtle in neutral light. The silver camera rim, blue point, lens highlights and physical product mark remain visible. Left and right window median / 90th percentile stayed at 64 / 143 and 66 / 128 in the W03 regions.

In x 670–1290, y 60–136, columns with any value above 160 now span 837–854, 893–939, 1040–1099 and 1102–1246. W03 spanned 814–912, 946–1099, 1107–1140 and 1163–1273. The lower broken left edge and stronger right bank replace the similarly sized bright patches. No continuous white trim, repeated peak pattern, detached tip or mesh grid is apparent. The low camera cannot resolve individual beads or the rear contact line.

### Closed lid measurements

- The lid spans 185 × 280 mm, from Z 284 to 296 mm. The weather seal reaches 284 mm. The nine knuckles have 0.45 mm axial gaps and reach Z 285.09 mm. No opening motion was tested.
- Laura checked the section in [cabinet.py](cabinet.py) against those bounds. The knuckles have no cut seats. They intersect the lid and the left return/rear stock by 1.09 mm and the seal by 0.19 mm. The pin passes through solid, unbored barrels. These hidden intersections predate W04 and are independent of the snow.
- The snow is parented to the lid. Its base reaches Z 295.640 mm, seated by 0.360 mm. Its crest is 8.957 mm above the top. The 373 basal faces total 0.01267788 m², matching the recorded upper footprint, about 24.5% of the lid and below 0.0259 m². Minimum outer setback is 1.000 mm, beyond the 0.72 mm bevel.
- Both studies have 5,369 snow and 8,647 crust faces. Seven flattened beads straddle the top, with bases 0.0495–0.123 mm below and peaks 0.1485–0.369 mm above. Nearest cheek frost is 101.183 mm from centre, above the 99 mm minimum.

## Windows evidence

Clean isolated Science-Fair-Birds checkout `indy/video/frantisek111` at `169f2576111ac6ee6cd1f2c52bfed4efb51e6a09`, Windows Win32NT, private V11 Library present. Blender 5.1.2 Cycles OptiX, RTX 4060 Laptop GPU on driver 617.14. Free / total MiB at preflight were 8712 / 32454 RAM, 8833 / 58433 commit and 5974 / 8188 GPU. Free disk 89,227,010,048 bytes. Serial processes exited zero with RAM and commit floors of 1024 MiB and GPU limit 8100 MiB. System samples may miss short peaks.

| Folder | Build and reopen s | Render s | Wall s | Min RAM free MiB | Free commit start / min MiB | Peak GPU MiB |
|---|---:|---:|---:|---:|---:|---:|
| T2 | 7.321 | 4.756 | 17.03 | 7579 | 8614 / 5843 | 3582 |
| O2 | 6.850 | 3.454 | 14.05 | 7846 | 8818 / 6321 | 3618 |
| Read-only inspection | — | — | 25.20 | 7981 | 8731 / 7768 | 1983 |

Each private folder under `Film/V11/Tests/Product04/` holds product.blend, 000243.png and study.json. Logs and CSVs sit alongside. Verified project, image, source and MapV2 hashes. Both studies match W03 cameras, frame 243, settings, sharp flags, exposure and lighting. Shutter zero. Review JPEGs are 1920 × 804, quality 97, 4:4:4 with source metadata removed. These two technical views do not test daylight, the raised angle or motion.

Used the [W02 PowerShell base](PRODUCT-W02.md) with factory startup and automatic execution disabled.

```powershell
& $blender @base --out Tests/Product04/T2 --width 1920 --samples 16 --kind product --component product --light neutral --camera -.17 -.058 .040 .09 -.055 .011 .112 -.065 .012 84 19
& $blender @base --out Tests/Product04/O2 --width 1920 --samples 16 --kind product --component product --light neutral --camera -1.52 .74 .13 .13 0 .135 .105 0 .05 64 13
```
