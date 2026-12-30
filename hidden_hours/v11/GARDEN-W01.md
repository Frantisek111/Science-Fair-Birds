# Feeder and garden W01 | Unapproved technical inspection

**All four builds passed. Revise the daylight and planting before approval.** The product silhouette, single perch and camera module read clearly. Seed separation drops sharply in daylight. The clearing has an exposed horizon and several conspicuously similar shrubs.

## Feeder

![Isolated oblique view at 243](review/garden-w01-o.jpg)

**O.** Compare the [official oblique view](https://www.birdfy.com/cdn/shop/files/nest_3.png?v=1753254737&width=720) with the [installed front](https://cdn.shopify.com/s/files/1/0782/9346/7416/files/Feeder_Bamboo5.6_480x480.jpg?v=1697612277). The black left return, pale opposite upright, right roof overhang, suspended centre and projecting cheeks around a single dowel agree. The two bins have different fill heights and mixes. The modelled uppercase mark follows the installed version. The render shows darker bamboo and a heavier dark band beneath the centre than the bright studio view. The oblique reference includes a separate panel outside the cabinet. This study uses the battery configuration from the [survey](refs/BAMBOO.md).

The housing reads at the expected scale relative to the 12 mm diameter grip. The product builder passed its unposed rail, deck, lip, lens and kernel checks. The [standard envelope](refs/BAMBOO.md) is 283 x 280 x 320 mm. Perspective and the uncalibrated reference views limit external scale comparisons. The wire floor is largely hidden by the rail and tray lip. Grip, mounting and underside clearances have no direct visual test here.

![Isolated optical module at 243](review/garden-w01-w.jpg)

**W.** Grain follows the vertical centre stock as in the [door photograph](https://cdn.shopify.com/s/files/1/0782/9346/7416/files/Feeder_Bamboo2.4_480x480.jpg?v=1697603399) and runs horizontally along the lower trim in O. The trim, raised dark sensor, blue indicator, pale dot and recessed convex lens are distinct. Bright speckles interrupt reflections inside the lens at 16 samples. Confirm their stability before changing the glass. The seed mix separates into fine grains, pale kernels and striped husks. Very similar stripes recur, and the front layer is unusually dense and even. The glazing reads mainly at the lower edges in neutral light. A dark horizontal seam crosses the bottom of each window. Check outlet depth and the transition to loose seeds from below.

## Winter clearing

![Sky-only clearing at 100](review/garden-w01-g.jpg)

**G.** The feeder sits clear of the blurred left foreground and is about 215 pixels tall including the snow cap. A branch nearly touches the right roof corner. The broad diffuse sky leaves the black trim and bins very dark. The snow has some relief and a winding green thaw line. Stones and fallen wood interrupt it, but strong green patches and clean radial roots draw attention away from the pole. Some distant trunks appear cut off at snow level. The far snow meets sky in a nearly straight line across a large open area.

[Kai Kemmann's Oettern photograph](https://commons.wikimedia.org/wiki/File:Kahler_Apfelbaum_mit_%C3%84pfeln_im_Schnee_Ende_November,_Oettern,_Th%C3%BCringen_01.jpg) has much denser secondary branching, uneven spacing, a layered dark background and fine grass through thin snow. Here bare stems repeatedly fan from a single point with long straight sections and sharp bends. Vary the major forks, bury the exposed roots and break the horizon with distant vegetation. The [RHS winter seedhead photographs](https://www.rhs.org.uk/garden-inspiration/seasonal/winter-seedheads) show frost following individual spines and uneven stem edges. The render has small isolated white deposits and largely bare seedheads. At this distance individual frost crystals and the physical accuracy of the estimated 2 m snow repeats remain unresolved.

![Daylit product at 243](review/garden-w01-p.jpg)

**P.** The rail and camera are unobstructed. A thin uneven roof cap and small cheek deposits leave the grip clear. A dark trunk appears to grow from the roof and the straight horizon remains visible. Both integrated builds logged the bright sky direction (+0.7252, +0.6188, +0.3020) at strength 0.86025. P shows a stronger pool of light on the left snow and shadows toward the lower right. The camera-facing panel remains shaded. The pale right return and dark left edge are distinguishable. The right pane now reflects a broad grey strip that reduces seed contrast.

On the displayed 8-bit grayscale scale, left/right seed-window medians were **46/50 in O and 23/29 in P**. The 90th percentiles fell from 118/116 to 36/39. Samples were 44 pixels wide at y 255–549, centred at x 850/1080 in O and 821/1050 in P, measured from the PNGs with top-left origin. These are different views. The readings include both lighting and reflection changes. Check a softer front bounce and the same camera under both light setups before adjusting the seed colour.

## Windows evidence

Clean isolated Science-Fair-Birds checkout `indy/video/frantisek111` at `4d85d804e543e8004646c167f720d40911389d71`. Private `Film/V11/Library` present. Blender 5.1.2 used Cycles OptiX on an NVIDIA GeForce RTX 4060 Laptop GPU, driver 617.14. HIP discovery issued a warning. OptiX was selected before building and again after reopening. No errors or memory stops. Used indy-team-rules, indy-vault, cinematic-film and verify-and-stop.

All studies used 1920 x 804, 16 samples, RGB16 PNG and no overlays. The modelled product mark remains. All four projects reopened with auto-execution disabled. Verified the project and PNG digests, MapV2 identity and 27 source hashes against each receipt. Full-width review JPEGs use quality 97 and 4:4:4 sampling. Checked for EXIF, comments, profiles and source metadata. Only this report and four review JPEGs enter Git. G and P were shared for technical inspection.

| Folder | Lens | Objects / meshes | Maps | Build and reopen s | Render s | Min available RAM MiB | Max used VRAM MiB |
|---|---|---|---:|---:|---:|---:|---:|
| O | 64 mm f/13 | 200 / 142 | 3 | 3.115 | 2.226 | 8113 | 2828 |
| W | 82 mm f/16 | 200 / 142 | 3 | 2.816 | 2.556 | 8043 | 3554 |
| G | 32 mm f/5.6 | 644 / 193 | 31 | 9.374 | 4.088 | 5611 | 5660 |
| P | 64 mm f/13 | 645 / 193 | 31 | 7.577 | 4.101 | 5639 | 5660 |

Initial available RAM was 8.71 GiB of 31.7 GiB, disk free 87.3 GiB and free GPU memory 5566 of 8188 MiB. Machine-wide samples roughly 0.75 seconds apart may miss brief peaks. Each private folder under `Film/V11/Tests/Garden01/` contains `study.json`, with `garden.blend` and `000100.png` in G or `product.blend` and `000243.png` in O, W and P. Corresponding logs and memory CSVs sit alongside the folders.

Use the [stage setup](STAGE.md) for the private root and Blender executable. These are the recorded arguments. Choose fresh destinations for any future checks. Run serially.

```powershell
$base = @('--background','--factory-startup','--disable-autoexec',
          '--python-exit-code','1','--python','hidden_hours/v11/stage.py',
          '--','--home',$homeFilm)
& $blender @base --out Tests/Garden01/O --width 1920 --samples 16 --kind product --component product --light neutral --camera -1.52 .74 .13 .13 0 .135 .105 0 .05 64 13
& $blender @base --out Tests/Garden01/W --width 1920 --samples 16 --kind product --component product --light neutral --camera -.50 .125 .112 .11 0 .075 .105 0 .05 82 16
& $blender @base --out Tests/Garden01/G --width 1920 --samples 16 --kind garden --component all --light sky
& $blender @base --out Tests/Garden01/P --width 1920 --samples 16 --kind product --component all --light day
```
