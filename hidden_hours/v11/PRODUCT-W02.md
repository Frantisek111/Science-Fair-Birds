# Bamboo W02 | Unapproved product inspection

**All three angles passed after the material repair.** Use the 64-sample lens view for review. The tray close-up exposes the seed backing. Revise that spill before accepting a macro view.

## O | Status of the cabinet

![Oblique product study](review/product-w02-o.jpg)

The offset lid, flush black return, pale opposite upright, central module and round perch agree with the [official oblique view](https://www.birdfy.com/cdn/shop/files/nest_3.png?v=1753254737&width=720) and [installed front](https://cdn.shopify.com/s/files/1/0782/9346/7416/files/Feeder_Bamboo5.6_480x480.jpg?v=1697612277). The small physical product mark remains as in W01. No overlay or recording text appears. Vertical grain follows the door and horizontal grain follows the tray. The roof snow has more broken edges than [W01](GARDEN-W01.md), though the similarly bright, widely spaced clumps still look regular. Edge frost is sparse and the perch remains bare.

With the W01 neutral O camera and 16 samples, the two window medians rose from 46/50 to 51/52. The 90th percentiles moved from 118/116 to 128/115. These are 8-bit grayscale readings from the PNGs, 44 pixels wide around x 850 and 1080 at y 255–549. The mix is less repetitive and the surface heights vary. Both panes remain faint in the neutral setup. The changed seed layout also affects these readings. The winter environment and day bounce remain untested on this revision.

## W | Optical stack

![Optical module at 64 samples](review/product-w02-w.jpg)

The dark seat, separate trim and curved lens reflection are readable. The recurring pale stripes on dark husks are less obvious than in W01. Bright reflection patches still broke up at 16 samples. At 64 the upper reflection is continuous, with some residual grain at lower left. In the small left reflection at x 929–936 and y 556–573, the mean absolute horizontal difference between adjacent grayscale pixels dropped from 31.00 to 8.79 on the 0–255 scale. This measures local contrast. It cannot isolate noise from detail. The render took 6.423 s versus 2.643 s. The W16 source stays private.

## T | Slide and feed outlet

![Tray, glazing and feed outlet](review/product-w02-t.jpg)

The bottom edge of the acrylic is visible across the bin. The straight guides and fine dark wire lines are consistent with the [official tray detail](https://cdn.shopify.com/s/files/1/0782/9346/7416/files/Feeder_Bamboo2.7_480x480.jpg?v=1697610509). The central compartment casts a deep shadow over the left side. Loose kernels are easy to distinguish on the deck. Under the right window, widely spaced pieces expose a broad brown plane with a sharp lower boundary against the mesh. Break up and cover this edge with overlapping grains. The out-of-focus foreground lip hides the front of the deck. This angle cannot establish physical support for every kernel. Shared T as the unapproved technical inspection because it shows the failure most clearly.

## Windows evidence

Clean isolated Science-Fair-Birds checkout on `indy/video/frantisek111`. The first O attempt at `7e9227fd2249029a9c6ea9f2d19b4c4f599809a0` stopped before saving. The call went through stage.py 225 and 153, product.py 249, then bamboo.py 290, 186, 167 and 134. Blender rejected the math node enum `PING_PONG`. The original O log remains private. Mark corrected it to `PINGPONG` in #176. All successful studies used the verified clean revision `5fded641c29fadaa3e44d169d2e5d6e27984d8b5` and fresh folders.

Blender 5.1.2 used Cycles OptiX on NVIDIA GeForce RTX 4060 Laptop GPU, driver 617.14. Available before retry were 8.71 GiB of 31.7 GiB physical RAM, 5565 of 8188 MiB GPU memory and 86.5 GiB free disk. HIP discovery warned during startup. All four corrected runs exited zero. Machine-wide samples roughly 0.75 seconds apart may miss brief peaks.

| Folder | Samples | Build and reopen s | Render s | Min available RAM MiB | Max used VRAM MiB |
|---|---:|---:|---:|---:|---:|
| O2 | 16 | 3.043 | 1.902 | 8123 | 2837 |
| W2 | 16 | 2.884 | 2.643 | 8036 | 3563 |
| T2 | 16 | 3.056 | 2.465 | 7788 | 3563 |
| W64 | 64 | 3.284 | 6.423 | 7493 | 3800 |

Each private folder under `Film/V11/Tests/Product02/` holds `product.blend`, `study.json` and `000243.png`. Logs and memory CSVs sit alongside them. Verified the edit, all 36 source hashes, project and picture digests against the receipts. All used the three local bamboo maps. The three review JPEGs are 1920 x 804, quality 97 with 4:4:4 sampling, no EXIF, comments, profiles or source metadata. The [skin intake](SKIN-INTAKE.md) was verified separately and reused without downloading again. Used indy-team-rules, indy-vault, cinematic-film and verify-and-stop.

With the private variables in [STAGE.md](STAGE.md), the successful serial commands were as follows. Use fresh destinations for future checks.

```powershell
$base = @('--background','--factory-startup','--disable-autoexec',
          '--python-exit-code','1','--python','hidden_hours/v11/stage.py',
          '--','--home',$homeFilm)
& $blender @base --out Tests/Product02/O2 --width 1920 --samples 16 --kind product --component product --light neutral --camera -1.52 .74 .13 .13 0 .135 .105 0 .05 64 13
& $blender @base --out Tests/Product02/W2 --width 1920 --samples 16 --kind product --component product --light neutral --camera -.50 .125 .112 .11 0 .075 .105 0 .05 82 16
& $blender @base --out Tests/Product02/T2 --width 1920 --samples 16 --kind product --component product --light neutral --camera -.17 -.058 .040 .09 -.055 .011 .112 -.065 .012 84 19
& $blender @base --out Tests/Product02/W64 --width 1920 --samples 64 --kind product --component product --light neutral --camera -.50 .125 .112 .11 0 .075 .105 0 .05 82 16
```
