# The V11 winter clearing

The [garden survey](refs/GARDEN.md) contains the four photographic comparisons and publisher licences. The [Windows intake](WINTER-INTAKE.md) records the selected files. The [first pictures](GARDEN-W01.md) and [second Windows comparison](GARDEN-W02.md) are technical studies. The revised woodland awaits W03.

## Reading the grove in the pictures

The W01 horizon ran straight through the shot. At 100 in W02 the ground rises near 13 and 29 m and the lid clears the nearest branches. Both Day and Sky reveal repeated upright stems and flat dark trunk bottoms. The same crossed pairs stand beside the cabinet in On and Off at 243. Daylight changes contrast, while the silhouettes persist across each pair.

| W02 observation, approximate pixels from top left | Cause in the source and change for W03 |
|---|---|
| At 100, x 720–910, several thick stems make sharp elbows. Behind the roof the thin verticals repeat from x 980 to 1420. | The old leaders changed direction at independent knots. Each scrub copy had nine tall shoots up to 3.86 m in length with much thinner twigs. The [Oettern apple tree](https://commons.wikimedia.org/wiki/File:Kahler_Apfelbaum_mit_%C3%84pfeln_im_Schnee_Ende_November,_Oettern,_Th%C3%BCringen_01.jpg) has unequal low arms and fine lateral growth. The new leaders curve continuously. Some split early. Low bowed canes branch before their first bend and carry scattered curled leaves. |
| Dark flat bases near x 720 and 1760 at 100. At 243, x 315–680 and 1240–1680, sticks appear to stop on the snow. | W02 gave drifts only to the nine close trees. Each linked group now has a separate asymmetrical drift following the local snow grid. The [spruce reference](https://commons.wikimedia.org/wiki/File:Spruce_sapling_in_snow.jpg) shows a small mound at the stem. The woodland bark shares the original willow maps with additional streaks and patches of pale lichen. |
| Isolated straw and smooth white seed heads at the bottom of Day. Much of the visible snow below the feeder is bare. | The earlier grass arc centred around 4.9 m fell largely below these low camera angles. Twenty broken strips now carry bent blades, native tufts, leaves and grit, many between 7 and 15 m. Check the open spaces between them and the ragged dark rims under the frost against [Wisley](https://www.rhs.org.uk/garden-inspiration/seasonal/winter-seedheads). |
| The reverse camera at 1068 shows a vertical between the legs around x 930. At 411 the blurred background leaves a clear profile. | The near fir at Y −0.13 m projected through the stance. Its root now sits at Y +0.89 m. The outer tip still frames the left edge at 100. `forest._behind_subject` reserves low growth along the reverse view and both roof bearings. Keep the 411 bill and cheek clear. |

## Building the set

The [stage](STAGE.md) passes a [Study](contract.py) to `environment.build(ctx)`. Use the private Windows `Film/V11/Library` and the existing MapV2 edit. The driver owns the shot camera, view transform, extra key and bounce. Garden construction uses no operators, frame callbacks, drivers or disk caches. It appends named Blender meshes with their maps and creates editable collections in the saved project. A missing or ambiguous input stops the study.

The return value exposes `root` (the garden collection), `terrain` (the snow mesh), `height(x, y)` (the analytic grade), `plant_height(x, y)` (bilinear elevation from the sampled grid), `shed` (the outer twig deposit) and `sun` (a unit vector from the set to the brightest sky patch). In the outer wood the grid steps out to 83 cm. Plant bases extend below the interpolated level to allow for triangle diagonals. Product-only and neutral character studies can omit the garden. The isolated `land` study needs the same assets and the bird's `motion.seconds` clock, even without the bird mesh.

### Space, exposure and motion

* The Y-axis rail top is the origin. The ground passes through `SUPPORT` at `GROUND`. The top of the launch grip is `TAKEOFF`, with the 6 mm radius giving a centre at Z 0.079 m. The 60 mm straight, bare section contains both feet, 10 mm on either side of the midpoint. The end shoots, bud scales, lenticels and crust start outside that section.
* `weather.py` reads the upper half of the 4K scene-linear EXR. It finds the brightest 16 × 16 pixel block and rotates the panorama horizontally to put that patch toward +X and +Y. Elevation stays photographic. For an unobstructed horizontal white diffuse surface the sky contribution targets 0.70 in linear light. The estimate weights each latitude by its solid angle and incidence on that surface. Inspect the world custom properties and the V11 sky log line before adjusting the separate day light in `cinema.py`.
* The snow uses three fixed volumes and shared crystal meshes with different fall speeds and orientations. Only the free twig and its loose grains respond to launch. Through pictures 480–719 the physical time comes from the same clock as the bird. A new falling pass gets a separate object so motion blur cannot stretch a flake from ground to sky. Motion keys are native to the saved shot range.

### Surface controls

In `terrain.py`, `FRESH_REPEAT_M` for Snow014 and `THAW_REPEAT_M` for Snow015 each start at **2 m by artistic estimate**. The archive metadata reports no physical dimensions. Compare against the 1 m willow repeat and the measured plant heights. The two Value nodes on the track material allow quick UV comparisons. For a final comparison change the source values and rebuild so the sampled mesh relief and the triplanar snow caps use the same metre scales.

The snow mesh samples filtered displacement below the gravel, grass and roots. Each scan keeps its own colour, roughness and normal maps together. `Thaw` is a vertex field for the path, hedge and sheltered roots. A texture modulates that boundary. The near caps add physical edges and a separate fine grain shader. The feeder builder owns the roof snow. No garden snow may intersect the rail grip or lens.

## What goes into memory

The [source inspection](WINTER-INTAKE.md) gives these dimensions and counts for Blender 5.1.2 before placement. The loader matches case and separator changes within one asset folder. It resolves material dependencies by their file paths because some image datablock labels have a different extension.

| Private input | How the builder uses it |
|---|---|
| `snow_field_puresky/snow_field_puresky_4k.exr` | 4096 × 2048. Windows found a peak at elevation 16.655° and unrotated azimuth −43.374°. The average of a patch can differ from the brightest pixel. |
| `bark_willow/bark_willow_…_4k` | Diffuse JPG, GL normal and roughness PNGs, displacement EXR. Axial sweep UVs unwrap in metres with the seam under horizontal branches. |
| `Snow014` and `Snow015` | Each matching 2K PNG pack supplies Color, Roughness, NormalGL and Displacement. Cycles supplies the contact shadows. |
| `dry_branches_medium_01` | Meshes a–c total 16,803 triangles. Their Y spans are 1.299, 1.039 and 0.777 m. A sample of the underside places each on uneven ground. The unrelated demo environment stays out. |
| `grass_medium_02` | Five static tufts a–e total 7,842 triangles and stand 0.157–0.403 m high. Each placement shares the selected mesh. The 1,028,242-triangle distribution example stays out. |
| `fir_sapling` | The three native variants total 433,021 triangles. W03 selects a and c at 1.301 and 0.736 m high. The source lineup translations are removed before planting by the root. The near fir carries separate folded needles and distant firs carry folded groups. |

The ten selected meshes total **306,790 unique triangles** by intake counts. Leaving out the intermediate sapling saves 150,876 unique triangles. Seven placements of a and c give 971,178 sapling triangles before modifiers, down from 1,299,063 in W02. The ground sheet still contributes 236,672. Its build-time height lookup needs about 0.46 MiB for 345 × 345 floats. The two bark finishes use the same four image files. No additional library inputs are needed.

The W02 build at `fceb2da` logged 252,090 unique and 6,376,576 placed triangles in `05b  •  Wooded banks`. The W03 bands start with 40, 66 and 103 candidate positions, down from 48, 84 and 137. Some outer southern positions stay empty and some plants have an offset neighbour. The layout stays fixed across cuts. Up to fourteen sets share their meshes. The first occurrence is a planted tree. Make a tree's parts single user before editing just that mesh.

Expect fewer placed triangles in the banks. Drifts add 84 unique triangles per placement. The nearer straw and leaves add geometry outside that collection. Check the actual `Root forms`, `Plantings`, `Unique triangles` and `Placed triangles` properties and console lines beginning `V11 garden`. These counts exclude modifier evaluation, textures, acceleration structures and the bird. No Windows memory saving has been measured for W03.

## Windows review order

Use the [separate Windows processes](STAGE.md#when-the-garden-leaves-too-little-committed-memory) serially in new private folders such as `Tests/Garden03/DayBuild` and `Tests/Garden03/Day2048`. Match W02 with `stage.py --component all --width 1920 --samples 20 --exposure -.36 --shutter 0 --build-only` plus the case arguments below, then `develop.py --maps 2048`. Retain the two receipts, project and PNG digests, source revision, timings, minimum free commit, available RAM and GPU peak. The W02 portrait reached **1489 MiB free commit**, only 465 MiB above the Windows guard. Keep that guard active.

1. Compare **100** using `--kind garden --light day` with Day, then **243** using `--kind product --light day --bounce 1` with On. Check the pixel areas above, the low opening over the lid and the reflected edge. Repeat Sky with `--light sky` or Off with `--bounce 0` to isolate remaining silhouette problems.
2. Check **411** with `--kind portrait --light day` and **1068** with `--kind capture --light day`. Compare `--openings 0` and `--openings 1` on this same revision for the effects of the new light. W02 predates these returns. Compare the cheek against Berlin. For the launch grip and buds use the separate portrait override `--camera -1.60 -.26 .104 -1.52 .12 .091 -1.52 .11 .085 105 16`.
3. Inspect the dry grip at **489**, the wing corridor at **574**, both rail contacts across **682–684** and the recovery at **710**. Check loose ice at 489 and after, then parallax and still-air drift in the 480–719 preview. Compare a single frame with the same frame evaluated in the range. Report memory, visual defects and any substitutions before accepting the set.
