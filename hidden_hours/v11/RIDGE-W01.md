# Rocky Ridge W01 | Dawn at frame 100

**Carry Cross at −0.36 EV into the next camera comparison.** At 86° the sky retains cloud texture, the rail stays readable and the front separates from the blue snow. Sun at the original bearing gives a clearer warm break through the left branches, but even one stop down the sky reaches full white. Cloud gives stronger snow relief and a greyer sky. No lighting selection for the film yet.

## Intake

[Rocky Ridge (Pure Sky)](https://polyhaven.com/a/rocky_ridge_puresky) by Greg Zaal, sky edits by Jarod Guest, [CC0](https://polyhaven.com/license). Used the [publisher record](https://api.polyhaven.com/files/rocky_ridge_puresky), the HiddenHours project agent in [WINTER-INTAKE](WINTER-INTAKE.md) and only the [4K EXR](https://dl.polyhaven.org/file/ph-assets/HDRIs/exr/4k/rocky_ridge_puresky_4k.exr). Verified EXR signature and data window (0,0) through (4095,2047). The file matched 73,881,929 bytes and MD5 `e15d83e43300a0a0b5e77d4f02622522`. SHA-256 before and after the studies was `5e50a4008006d4516e5def664ad2a6605e4b1f182384fa5891f939d624590375`.

Private paths relative to Film/V11 are Library/rocky_ridge_puresky/rocky_ridge_puresky_4k.exr and Library/WinterChecks/RockyRidge312.json. Both were created exclusively. The latter records the publisher metadata, licence, credits, request agent and digest.

## Light after reopening

The saved SunBuild and fresh Sun exposures agree on the entire winter_sky record. Cross preserves the original record separately. Its direction and sky rotation change together. Both ridge readings give elevation 0.100188661 rad (5.74038°), diameter 0.535°, 314 separated pixels, fraction 1.0 within 2°, ceiling 172.403610 and background strength 1.51393139. Unscaled horizontal sky RGB is (0.463082, 0.520753, 0.714300) and disk RGB is (0.045236, 0.022254, 0.003348). The cool broad source and warm disk remain distinct.

| Study | Bearing ° | Direction XYZ | Sky Z rotation rad | Sun W/m² | Sun RGB |
|---|---|---|---|---|---|
| Sun | 40.47523 | .756872, .645864, .100021 | −1.580346 | 2.151056 | 1, .491951, .074017 |
| Cross | 86 | .069407, .992562, .100021 | −2.374903 | 2.151056 | 1, .491951, .074017 |
| Cloud | 40.47523 | .725167, .618809, .302006 | −1.455009 | 4.55 | 1, .914, .808 |

With luminance weights (.2126, .7152, .0722), the scaled sky plus disk agrees with 0.83 within 0.000001. Independently using sun energy × tint luminance × direction Z / π gives 0.03902169 direct plus 0.79097826 diffuse = 0.82999995 on both ridge angles. The matched veil uses Snow Field at 17.578125°, background 0.583739. Its separate lighting recipe yields 0.475000 + 0.404432 = 0.879432. These are nominal unobstructed horizontal returns. The additional daylight panels, occlusion and air affect actual pixels.

## Prints

The left sky behind the dark foreground branches loses texture in Sun. A narrow bright strip crosses the snow just beyond the curled branch. Cross shifts that highlight away and keeps the layered bank cool. Its right trunk retains bark detail against the fir. Small twigs still look thin and broken up at the ridge, especially in the high contrast Sun view. There is no conspicuous straight sky boundary, broad orange wash, second disk or obvious mist streak. The 35 mm view cannot establish fine branch detail through motion.

The feeder is still mainly in shade. The rail lip and the right edge of the bamboo pick up a narrow return. Neither window shows a large bright rectangle. Seed texture remains visible, though the left column is dark at −1.36 EV. Four panel/window checks per study give zero inside samples and a nearest normalized radius of 1.19029 below the lip. The small camera highlight remains distinct. The half-stop bracket darkens both trunks and the seed columns. The full stop costs more foreground detail than it recovers in Sun.

At native 16-bit depth Sun, Sun05 and Sun10 have respectively 39,196 / 22,438 / 13,823 pixels at 65535 in at least one channel and 8,263 / 5,326 / 3,457 in all three. No Cross or Cloud pixel reaches 65535. The maximum channels on the three Cross prints are 60014, 57741 and 55028. Cloud peaks at 64650, 63106 and 61346. Plain AgX peaks at 61902. The medium-high look increases Cloud’s L95 minus L5 from 122 to 140 and deepens the trunk. Plain AgX lifts the seed bins and compresses the bank.

Table values use the RGB8 conversion of each original PNG. L is Pillow brightness. L 250+ and Any 255 are pixel counts at this precision. Cells are medians, top-left x,y and width × height. Sky 931,54 132×90. Trunk 1550,150 22×150. Bank 400,430 80×40. Snow 900,620 80×60. Front 1168,340 36×68. Seed 1132,365 20×90 and 1220,365 18×90. Rail 1110,508 100×10. Digests are PNG SHA-256 prefixes.

| Print | EV | L 5/50/95 | L 250+ | Any 255 | Sky | Trunk | Bank | Snow RGB | Front | Left/right seed | Rail | SHA-256 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| [Sun](review/ridge-w01-sun.jpg) | -0.36 | 43/130/248 | 60968 | 53794 | 238 | 51 | 207 | 150/156/172 | 146 | 69/87 | 157 | 6afdae66d448 |
| [Sun05](review/ridge-w01-sun05.jpg) | -0.86 | 32/107/241 | 24883 | 32697 | 229 | 39 | 193 | 127/135/153 | 124 | 54/69 | 136 | f5f510950cce |
| [Sun10](review/ridge-w01-sun10.jpg) | -1.36 | 23/86/233 | 13645 | 18094 | 220 | 29 | 177 | 104/112/131 | 102 | 41/53 | 113 | 2292e2a27206 |
| [Cross](review/ridge-w01-cross.jpg) | -0.36 | 40/119/208 | 0 | 0 | 191 | 60 | 155 | 117/132/159 | 150 | 68/85 | 160 | 2e55bd2bec18 |
| [Cross05](review/ridge-w01-cross05.jpg) | -0.86 | 30/97/194 | 0 | 0 | 175 | 46 | 134 | 93/109/137 | 128 | 53/67 | 139 | 43d079f9b8a6 |
| [Cross10](review/ridge-w01-cross10.jpg) | -1.36 | 22/77/178 | 0 | 0 | 156 | 35 | 111 | 73/87/113 | 105 | 40/52 | 116 | 2600d0a3782e |
| [Cloud](review/ridge-w01-cloud.jpg) | -0.36 | 39/115/179 | 16 | 0 | 177 | 45 | 240 | 133/135/136 | 141 | 67/84 | 153 | bdbb7d2454a0 |
| [Cloud05](review/ridge-w01-cloud05.jpg) | -0.86 | 29/93/161 | 0 | 0 | 159 | 34 | 233 | 110/111/113 | 119 | 52/66 | 131 | 21da9c5fd04f |
| [Cloud10](review/ridge-w01-cloud10.jpg) | -1.36 | 21/74/140 | 0 | 0 | 138 | 25 | 223 | 89/90/91 | 97 | 40/51 | 109 | 5e79cf9c54e2 |
| Cloud plain | -0.36 | 48/116/170 | 0 | 0 | 169 | 54 | 229 | 131/132/133 | 138 | 74/89 | 148 | 18d85fa81af6 |

## Windows receipt

Clean isolated Science-Fair-Birds on indy/video/frantisek111 at `4faf8812b912dc6f7f4502eb189dcbf0c1af1ff0`. Windows 10.0.26300, free RAM 8470696 of 33233400 KiB, free commit 8580192 KiB, disk free 77873364992 bytes. Blender 5.1.2 Cycles OptiX, RTX 4060 Laptop GPU, driver 617.14, 5917/8188 MiB GPU free. Five fresh serial factory-startup processes, background, autoexec disabled, Python exit code 1 on error. All exited zero. RAM and commit start threshold 4096 MiB, floor 1024 MiB. GPU start and stop thresholds 5500 and 8100 MiB used.

| Tests/Ridge01 folder | Wall s | Load / render s | Min free RAM / commit MiB | Max GPU MiB | Project SHA-256 prefix |
|---|---|---|---|---|---|
| SunBuild | 30.72 | build and reopen 25.968 | 6290 / 5993 | 2040 | 70c977a54076 |
| Sun2048 | 23.27 | 2.149 / 13.511 | 5899 / 3512 | 3949 | 70c977a54076 |
| Cross2048 | 23.11 | 2.256 / 13.311 | 6188 / 3835 | 3949 | 70c977a54076 |
| CloudBuild | 29.03 | build and reopen 25.360 | 6163 / 5978 | 2040 | f14bc8adcea7 |
| Cloud2048 | 24.52 | 2.135 / 14.129 | 6152 / 3842 | 3985 | f14bc8adcea7 |

Follow [LIGHT](LIGHT.md) using the same private film home. Both stage.py calls use `--kind garden --frame 100 --component all --width 1920 --samples 20 --light day --mist 0.006 --build-only` with ridge for SunBuild and veil for CloudBuild via --weather. Each develop.py process has -t 3 before --python and uses --maps 2048 --bracket. Sun2048 and Cross2048 read SunBuild, adding --sun-bearing 86 for Cross. Cloud2048 reads CloudBuild with --compare-agx. Inputs and outputs are Tests/Ridge01 paths via --input and --out.

All use the same 35 mm f/6.3 approach focused at 2.817216 m, eye (−2.62, −0.87, 0.11) m, no shutter or words. Original 000100.png (Bearing.png for Cross), Minus05.png and Minus10.png are AgX Medium High Contrast. Cloud AgX.png uses look None at −0.36. All ten 1920 × 804 RGB16 PNGs decoded and matched the saved hashes. Code, clock, projects and exposures checked. Only nine native quality 97 4:4:4 stripped review JPEGs accompany this note.

The map ceiling, one frame and one camera limit this comparison. Check the other opening lens, orbit, eye, grip and feeder view before adopting the direction. Skills used were indy-team-rules, indy-vault, cinematic-film and verify-and-stop.
