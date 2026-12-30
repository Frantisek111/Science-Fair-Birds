# Winter orchard W05 | Thin cloud and the opening route

**Keep thin cloud for the next comparison.** Day has the cleaner garden framing. Arc shows the tray and lid well, and Eye separates the bill from the trees. Check motion between these cameras before choosing the opening. The dark throat, regular wing edge and rounded pad still need work. These are isolated development views.

## Feeding camera at 1068

![Clean sensor](review/garden-w05-view.jpg)

Keep View2048/001068.png with its original receipt for the indoor comparison. The other three looks are controls. The 13 mm lens brings the cocked head forward. Compared with [Rožė](https://commons.wikimedia.org/wiki/File:Great_Tit_(Parus_major)_male.jpg) and [Sharp](https://commons.wikimedia.org/wiki/File:Great_tit_(Parus_major)_male.jpg), the black collar now turns in earlier and both yellow sides are obvious. The central line is still very straight. The widening at its base and the irregular thigh tufts in the photographs are barely suggested. The lower edge forms a nearly level arc over two exposed legs. The near eye holds a compact glint. The far one is a bright sliver.

Across x 960, the contiguous run below L 30 measures 155, 107, 51, 41, 40 and 41 px at y 415, 430, 450, 480, 500 and 515. [W04 View1](review/garden-w04-view1.jpg) measured 129 and 62 at 430 and 480. Switching off the extra barb response leaves those two W05 widths unchanged. Removing extra contrast gives 103 and 38. The threshold is sensitive to lighting and does not directly measure the pigment boundary.

The extra response lifts the crown median from 13 to 16. The numbered print still loses the middle of the throat. Removing the contrast look lifts throat p90 from 2 to 7, with little additional strand detail. The gain is more apparent on the hood than under the bill. Compare [AgX alone](review/garden-w05-viewagx.jpg), [plain feathers](review/garden-w05-plain.jpg) and [both controls](review/garden-w05-plainagx.jpg).

| Region | LTRB | 04View1 | View | ViewAgX | ViewPlain | ViewPlainAgX |
|---|---|---|---|---|---|---|
| Bib | 910,356,1010,456 | 2/5 | 2/10 | 8/19 | 2/9 | 6/17 |
| Throat | 936,317,1020,350 | 1/3 | 1/2 | 5/7 | 1/2 | 5/7 |
| Crown | 958,216,1030,260 | 15/22 | 16/24 | 25/34 | 13/20 | 22/29 |
| Iris | 909,248,922,270 | 18/129 | 17/128 | 25/126 | 17/128 | 26/126 |
| Cheek | 895,288,930,315 | 152/170 | 149/167 | 144/160 | 149/167 | 144/160 |
| Bill | 1016,286,1056,304 | 37/45 | 35/42 | 44/51 | 35/42 | 44/51 |
| Yellow left | 870,442,899,475 | 74/83 | 68/77 | 76/84 | 68/77 | 76/84 |
| Yellow right | 1015,442,1044,475 | 89/97 | 83/92 | 89/97 | 83/92 | 89/97 |
| Snow | 1270,356,1370,456 | 141/145 | 135/150 | 133/145 | 135/150 | 133/145 |

### Threads and pixels

ViewBuild supplied all three developments. The two AgX controls at 1068 reuse the respective linear render results. With automatic threads and then -t 3, minimum free commit was 1459 and 2570 MiB. Wall times were 26.75 and 28.25 s, of which 11.724 and 15.257 s were renders. The slower setting gained 1111 MiB. Across all RGB16 channels the mean absolute difference was 4.758 code values, p99 37 and maximum 846. At least one channel changed at 1,503,512 of 1,543,680 pixels. The two dark widths were unchanged. Switching off barb response instead gave mean 18.124, p99 392 and maximum 4794. Small changes between separate renders cannot all be attributed to the material.

## Weather at 100

![Thin cloud](review/garden-w05-day.jpg)

[Cloud](review/garden-w05-cloud.jpg) holds the snow but softens the ridge. [Break](review/garden-w05-sun.jpg) gives the best local relief beside the pole and the strongest diagonal shadows. The sunlit left bank competes with the feeder. Cloud, veil and break peak at L 224, 246 and 254 respectively. Only the break reaches L 250, covering 0.0555% of the gate. Veil retains a bright opening without losing the rough snow above it. [AgX alone](review/garden-w05-dayagx.jpg) compresses the brightest bank and weakens separation of the distant trunks. The small pits and long bands of blue shade in [Luke’s morning snow](https://commons.wikimedia.org/wiki/File:Sun_rays_on_the_snow_in_the_morning.jpg) are less distinct here.

Compared with [W04](review/garden-w04-day.jpg), the right fir fills a larger part of the sky and its outer tips approach the roof. The smaller trees at the crest break the flat skyline. Thin twigs are still tangled around the thick left fork. The foreground curved branch ends in an abrupt change of direction. Root hollows and wind-shaped banks give depth to the snow. The pole leaves the gate before reaching the ground. Garden 04/05/05b logged 372,022 / 475,438 / 264,744 unique triangles. The last group placed 3,540,990 triangles in 792 objects across 43 meshes, up from 3,385,270 in 677 objects across 37 meshes.

| Region | LTRB | 04Day | Cloud | Day | DayAgX | Sun |
|---|---|---|---|---|---|---|
| Left glass | 1132,365,1154,474 | 73/93 | 71/94 | 71/93 | 78/97 | 75/95 |
| Right glass | 1218,365,1240,474 | 92/117 | 88/116 | 88/113 | 93/113 | 90/112 |
| Lower left | 1132,460,1154,489 | 56/69 | 55/68 | 56/69 | 64/76 | 60/72 |
| Lower right | 1218,460,1240,489 | 76/99 | 75/95 | 72/94 | 79/98 | 73/92 |
| Lit bank | 415,390,470,445 | 199/213 | 198/212 | 224/238 | 213/226 | 236/247 |
| Ridge | 955,370,1030,425 | 150/154 | 149/154 | 149/157 | 144/151 | 156/166 |
| Near pole | 1160,715,1205,792 | 133/144 | 132/142 | 128/139 | 126/135 | 131/146 |
| Sky | 995,30,1180,130 | 186/187 | 186/187 | 179/181 | 170/172 | 179/181 |

## Cabinet at 243

![Pane](review/garden-w05-pane.jpg)

The [installed product](https://cdn.shopify.com/s/files/1/0782/9346/7416/files/Feeder_Bamboo5.6_480x480.jpg?v=1697612277) has a pale dowel, unequal overhang, dark return and thin cheek ends. Pane separates the pale rail from its darker lip more clearly than [W04](review/garden-w04-pane.jpg). Vertical grain runs through the cover. The hinge reads as small alternating catches under the lid. The dark camera surround remains distinct. The white patch on the right upright persists. The left seed bed is dense at the bottom, but the loose pieces across the central gap remain distinct. The lid snow merges into distant twigs. Neither socket can be measured at this distance. See [the neutral close-up](PRODUCT-W06.md) for section measurements.

| Region | LTRB | 04Pane | Pane |
|---|---|---|---|
| Left bin | 825,235,875,590 | 70/115 | 69/113 |
| Right bin | 1066,235,1116,590 | 84/132 | 78/127 |
| Right lower | 1066,385,1116,590 | 87/139 | 80/133 |
| Bamboo | 920,180,1020,390 | 147/159 | 140/154 |
| Roof | 850,104,1140,117 | 50/50 | 49/49 |
| Snow | 1250,525,1320,610 | 142/146 | 136/146 |

## Head at 411

![Head](review/garden-w05-head.jpg)

[SunHead](review/garden-w05-sunhead.jpg) picks out individual feather margins over the bill. Veil retains much of that definition. The 1300–1350 crown-edge patch reaches 43/62, close to W04 break at 43/65. The iris catch stays at (1193,333), peak 197 under veil and 196 under break. Both have 14 pixels above L 150 in the same 65 × 51 patch. At 1068 the near glint peaks at 165 at (916,250) with and without added reflections. These are compact catches. No bright line floats above the hood.

[Head with AgX alone](review/garden-w05-headagx.jpg) opens up the throat at the expense of cheek brightness. Yellow feathers remain visible with either look. The W05 olive and blue fibres run together more smoothly than [W04](review/garden-w04-head.jpg). Some dark slits remain in the olive shoulder. At native width the blue panel meets yellow at a conspicuously straight upright edge near x 930. The white bar still reads as a regular series of scallops. The background around the crown shows grain at twenty samples.

| Region | LTRB | 04Head | 04SunHead | Head | HeadAgX | SunHead |
|---|---|---|---|---|---|---|
| Throat | 1090,545,1190,630 | 11/14 | 13/16 | 13/17 | 22/25 | 15/18 |
| Crown | 1100,220,1230,285 | 22/28 | 20/26 | 23/31 | 32/40 | 22/30 |
| Crown edge | 1300,220,1350,272 | 33/45 | 43/65 | 43/62 | 52/69 | 52/79 |
| Eye | 1138,316,1225,386 | 18/43 | 18/41 | 17/40 | 26/49 | 18/41 |
| Cheek | 1025,402,1145,475 | 159/169 | 156/167 | 155/165 | 149/158 | 155/166 |
| Bill | 1430,363,1470,388 | 32/40 | 30/40 | 29/38 | 39/47 | 30/39 |
| Yellow | 990,685,1080,764 | 113/126 | 112/124 | 110/122 | 112/121 | 111/123 |

## Grip and joint

![First contact](review/garden-w05-grasp.jpg)
![Hold](review/garden-w05-hold.jpg)

At 683 the yellow fringe covers the abrupt cuff seen in [W04](review/garden-w04-grasp.jpg). Individual tips fall unevenly down the shank. The near shaft has broad shield bands. The low round pad still looks bulbous. A close shadow follows the near toes. The far set looks softer and casts a separated shadow. Both sets of points project beyond the rail. At 689 the rear toe hooks underneath and the near central and adjacent tips overlap in projection. The contact remains legible against lengthwise grain. The scattered white flecks beside the foot and a few bright tips against grey need a motion check.

Near joint L p10/median/p90 at 683 (938,441 to 976,474) was 57/71/87 against 127/134/141 on bamboo (895,533 to 960,630). At 689 the corresponding patches (942,448 to 978,479 and 882,548 to 990,623) read 56/72/86 and 124/131/139. The lower plane of the tray lip has a dotted centre between smooth strips. The depth of field softens the mesh and lone grain at the right. Contact depth is measured separately in [Clearance W02](CLEARANCE-W02.md).

## Alternate opening

![Dawn](review/garden-w05-dawn.jpg)

At 100 the 32 mm camera 0.302 m below the rail opens up the sky, but a long brown stem crosses the entire gate from x 1506 at y 0 to x 1492 at y 800. A thin twig meets the left roof corner. The dark underside and projection of the top board are clearer. The sky at (1030,35 to 1390,187) reads 183/186 against 176/179 in Day. The left willow frames the feeder, with little snow visible at the bottom. Keep the higher control until those tangencies are addressed.

![Arc](review/garden-w05-arc.jpg)

At 243 the elevated 76 mm view separates the broken patches of roof snow from the background. The alternating hinge catches follow the left seam. The upper right tip almost meets a diagonal twig. The lower angle of the left cheek against a background fork needs checking as the lens moves. The wire tray and loose seeds are clearer, and the smooth bank on the right gives useful room. At x 683–740, y 230–588 and x 921–977, y 233–586 the bin readings are 65/107 and 76/125. There is no strong diagonal reflection across the seed. The upright retains a bright narrow patch.

![Eye](review/garden-w05-eye.jpg)

At 411 the 159 mm lens leaves a light gap in front of the bill. Vertical trunks are soft and the upper crown still separates. The glint peaks at 193 with 15 pixels above L 150 in (1109,277 to 1161,327). Cheek median/p90 is 156/168 (1010,370 to 1160,450), throat 13/16 (1120,525 to 1200,589) and crown 25/32 (1110,184 to 1240,245). The edge against the yellow is still abrupt. This angle gives more space above the head and a cleaner view of the breast. The bright background reveals sampling noise around the bill.

## Windows receipt

Clean isolated Science-Fair-Birds on Win32NT, indy/video/frantisek111, 8b4e4bf075cde714a7cf0e80693b8ebd8d9dcad9. Existing Film/V11/Library and preserved MapV2 edit checked against the prior clock. Blender 5.1.2, OptiX, RTX 4060 Laptop GPU on driver 617.14. Free/total KiB before the first build were 8638948/33233400 RAM and 9268044/59835492 commit. Free/total GPU 5910/8188 MiB. Disk free 87,163,564,032 bytes. Serial fresh processes with 1024 MiB free RAM and commit floors, 8100 MiB GPU ceiling and a 4096 MiB start floor.

### Commands and controls

Private originals stay under Film/V11/Tests/Garden05. For a repeat use a fresh root. Each name has a Build folder with its project, a 2048 folder with the numbered print, and study.json in both. The two extra View developments use ViewPlain and ViewT3. The four look comparisons are AgX.png beside the corresponding normal print. The special feather control uses Plain.png. Source, project, edit and RGB16 signatures were checked against receipts. No records.py, vocals or overlays. The small physical product mark is part of the feeder. Review JPEGs retain 1920 × 804, quality 97 and 4:4:4 sampling, with only JFIF structure.

Use --background --factory-startup --disable-autoexec --python-exit-code 1 before --python in each Blender command. Run from the checkout with the private home argument. For ViewT3 only, insert -t 3 before --python.

```text
--python hidden_hours/v11/stage.py -- --home <home> --out Tests/Garden05/<name>Build --component all --width 1920 --samples 20 --light day --weather veil --build-only --kind <kind> --frame <frame>
--python hidden_hours/v11/develop.py -- --home <home> --input Tests/Garden05/<name>Build --out Tests/Garden05/<name>2048 --maps 2048
```

View is capture 1068. Day, Cloud and Sun use garden 100, Pane product 243 and Head and SunHead portrait 411. Replace veil with cloud for Cloud and break for Sun and SunHead. Grasp and Hold use feet 683 and 689 with --angle grasp. Dawn, Arc and Eye repeat Day, Pane and Head with --opening-route dawn. Use --compare-agx in develop for View, Day and Head. From ViewBuild use --compare-agx --plain-barbs for ViewPlain and ordinary development for ViewT3.

### Light and display

Exposure −0.36 EV, shutter 0, mist 0.014 per metre, bounce drop 0.465 m, unit opening, bounce and low fill. The three weather states retain the same 4K snow-field panorama, rotation −1.455009 rad and sun direction (0.725167,0.618809,0.302006). Sun colour (1,.914,.808). Lamp readings in W were 5.8 skylight, 11.6 below lip, .86 through alder, .165 open eave and .205 across rail.

| Weather | Diffuse | Background | Sun degrees | Key W/m² |
|---|---:|---:|---:|---:|
| Cloud | .700 | .86025 | 3.20 | 1.56 |
| Veil | .475 | .58374 | 1.18 | 4.55 |
| Break | .345 | .42398 | .84 | 7.65 |

All window probes returned zero inside and peak fraction. Left/right white return radii were 1.190/1.264 at 100 under all three skies, 1.689/2.209 at Pane, 1.791/1.877 at Dawn and 1.481/1.947 at Arc.

The standard look is AgX Medium High Contrast. AgX comparison prints disable the extra look on the same render result. Image tables give median/p90 of Pillow L on the upper eight bits, left/top inclusive and right/bottom exclusive. They include lighting, material and sampling. W04 comparisons span source changes. The W05 weather controls share one revision.

### Benchmarks

Each timing column gives the last sample in seconds followed by minimum free RAM, minimum free commit and peak GPU use in MiB. Monitoring at roughly 0.65 s intervals can miss transients. Hash prefixes identify the native prints and any companion AgX print. Logs and CSVs remain beside the study folders.

All 12 builds and 14 developments completed without crossing the guard. Grasp left the least free commit, 1366 MiB. No 1024 fallback was needed. Thirteen study prints and four display comparisons are included. The separate thread benchmark stays private.

| Study | Build s / RAM / commit / GPU | Develop s / RAM / commit / GPU | Reopen / render s | Lens / stop / focus m | SHA-256 prefix |
|---|---|---|---|---|---|
| View2048 | 80.00 / 5556 / 6008 / 2047 | 26.11 / 3313 / 1459 / 4676 | 6.242 / 11.724 | 13 / 9.5 / 0.0785 | e2fa432f5006 / 57add10e0652 |
| ViewPlain | same | 24.64 / 3508 / 1855 / 4630 | 6.163 / 10.915 | 13 / 9.5 / 0.0785 | ec4381092426 / 2c0a2dd8873d |
| ViewT3 | same | 27.59 / 5208 / 2570 / 4270 | 5.722 / 15.257 | 13 / 9.5 / 0.0785 | 346c7a8379d6 |
| Day2048 | 29.53 / 6484 / 6776 / 2047 | 17.91 / 4527 / 3123 / 3952 | 2.116 / 10.036 | 35 / 6.3 / 2.8172 | 1e95fac43b16 / a347ef1452b2 |
| Cloud2048 | 28.45 / 6486 / 6177 / 2047 | 17.03 / 4559 / 3185 / 3954 | 1.901 / 10.457 | 35 / 6.3 / 2.8172 | 77bd3869b75e |
| Sun2048 | 28.45 / 6481 / 6390 / 2047 | 16.31 / 4477 / 2955 / 3952 | 1.844 / 9.779 | 35 / 6.3 / 2.8172 | 01ad6e1dc9e7 |
| Pane2048 | 28.81 / 6639 / 6617 / 2047 | 17.06 / 4601 / 3126 / 3952 | 2.046 / 10.327 | 64 / 13.0 / 1.7842 | 943c8075374e |
| Head2048 | 79.77 / 5582 / 6005 / 2047 | 25.38 / 3242 / 1486 / 4262 | 6.397 / 11.069 | 148 / 14.0 / 0.4290 | 56231f605046 / 019b09a17403 |
| SunHead2048 | 77.47 / 5501 / 5391 / 2047 | 24.73 / 3190 / 1456 / 4255 | 5.725 / 11.887 | 148 / 14.0 / 0.4290 | 44df89f79801 |
| Grasp2048 | 77.19 / 6430 / 5812 / 2040 | 24.50 / 4464 / 1366 / 4263 | 6.387 / 11.218 | 100 / 22.0 / 0.2505 | c017ad62ddeb |
| Hold2048 | 78.45 / 6429 / 5911 / 2040 | 23.67 / 4202 / 1409 / 4669 | 5.346 / 11.757 | 100 / 22.0 / 0.2364 | 27f65f0c31cd |
| Dawn2048 | 27.70 / 7406 / 6744 / 2040 | 15.45 / 5346 / 2901 / 3945 | 1.756 / 9.286 | 32 / 7.1 / 2.7301 | 9b0f3e2316c4 |
| Arc2048 | 28.59 / 7431 / 6823 / 2040 | 16.89 / 5149 / 2876 / 3947 | 2.083 / 10.235 | 76 / 16.0 / 2.3217 | c68a9f7b301b |
| Eye2048 | 80.91 / 6488 / 5985 / 2040 | 23.77 / 4374 / 1550 / 4419 | 5.488 / 10.913 | 159 / 18.0 / 0.4583 | 6fd5e3fa8e94 |
