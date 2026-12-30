# The V11 winter clearing

The [garden survey](refs/GARDEN.md) contains the four photographic comparisons and publisher licences. The [Windows intake](WINTER-INTAKE.md) records the selected files. Use the [W03 orchard studies](GARDEN-W03.md) as the current visual baseline. The next revision awaits Windows inspection.

## Reading the grove in the pictures

The [first horizon](GARDEN-W01.md) ran straight through the shot. [W02](GARDEN-W02.md) introduced two rises but had straight stems and crossed pairs around the cabinet. In W03 the snow gathers around the trunks, dry leaves break up the foreground and the reverse view sees snow between the legs. A few dark shapes still compete with the bird and feeder.

| W03 inspection window in the 1920 × 804 image, origin top left | What to compare in the same window next time |
|---|---|
| [Day 100](review/garden-w03-day.jpg), x 130–420, y 70–225. Two bright lumps cover the needle tips. | The old 9–17 mm half widths were large beside the needles. The new sprays carry intermittent 2.8–6.2 mm half widths, tapered again toward the tip. Compare exposed tips and contact against the [spruce photograph](https://commons.wikimedia.org/wiki/File:Spruce_sapling_in_snow.jpg). |
| Day, x 330–1080, y 55–435. Heavy forks meet abruptly. The lone leader near x 970 cuts an opening in two. | Look for flared joints, unequal upright tips and pale sky between low crowns as in [Oettern](https://commons.wikimedia.org/wiki/File:Kahler_Apfelbaum_mit_%C3%84pfeln_im_Schnee_Ende_November,_Oettern,_Th%C3%BCringen_01.jpg). Keep some of the open centres in the [Woodland Trust orchard](https://www.woodlandtrust.org.uk/blog/2026/01/how-to-prune-apple-trees-in-winter/). Check the left opening with private lettering. |
| Day, x 1230–1880, y 0–550. Tall conifers have similar sparse outlines. The foreground trunk at x 1510 looks flat. | All three firs had 44 regularly staggered branches. Compare the new whorls, unequal skirts and missing arms with [Oregon State's silver fir](https://landscapeplants.oregonstate.edu/plants/abies-alba). Check for textured grey bark, fine ridges and irregular snow lips at the roots. |
| [Pane 243](review/garden-w03-pane.jpg), x 310–697 and 1245–1750, y 120–530. Repeated forks flank the box. | Look for the different heights and lean of the new shoots behind each hedge. Preserve a clear lid, cheeks, pole and rail as in [Birdfy's installation](https://www.birdfy.com/blogs/tutorial/how-to-mount-your-birdfy-feeder-bamboo-on-a-pole-birdfy-feeder-bamboo-tutorial). Check the acrylic separately with the [light controls](LIGHT.md). |
| [View1 1068](review/garden-w03-view1.jpg), x 810–1240, y 136–446. A branch runs into the bill near (1084, 304). [Head1 411](review/garden-w03-head1.jpg) has a clear silhouette. | In View1 the limb should emerge lower, below the shoulder. Check for a second tangent at the crown and for clear space between the legs. The near fir now reaches in from (−3.32, −1.87) m. Preserve the soft gap around the cheek and bill in Head1. Check both full width and the 804 px square alert crop in View1. |

## Building the set

The [stage](STAGE.md) passes a [Study](contract.py) to `environment.build(ctx)`. Use the private Windows `Film/V11/Library` and the existing MapV2 edit. The driver owns the shot camera, view transform, extra key and bounce. Garden construction uses no operators, frame callbacks, drivers or disk caches. It appends named Blender meshes with their maps and creates editable collections in the saved project. A missing or ambiguous input stops the study.

The return value exposes `root` (the garden collection), `terrain` (the snow mesh), `height(x, y)` (the analytic grade), `plant_height(x, y)` (bilinear elevation from the sampled grid), `shed` (the outer twig deposit) and `sun` (a unit vector from the set to the brightest sky patch). In the outer wood the grid steps out to 83 cm. Plant bases extend below the interpolated level to allow for triangle diagonals. Product-only and neutral character studies can omit the garden. The isolated `land` study needs the same assets and the bird's `motion.seconds` clock, even without the bird mesh.

### Space, exposure and motion

* The Y-axis rail top is the origin. The ground passes through `SUPPORT` at `GROUND`. The top of the launch grip is `TAKEOFF`, with the 6 mm radius giving a centre at Z 0.079 m. The 60 mm straight, bare section contains both feet, 10 mm on either side of the midpoint. The end shoots, bud scales, lenticels and crust start outside that section.
* In the 13 mm reverse view the old fixed knot at (−1.609, 0.303, 0.062) m projects near the bill. `branch._lower_limb` bends the young wood, snow and buds together only beyond Y 0.171 m. It works after ring and grain generation so the seat, spring tip, random draws and snow release point stay the same. Check the joint at the old bark and the underside at launch.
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

W03 DayBuild at `726316e` logged **421,258** triangles in the border (04), **477,404** in the near wood (05) and **253,010 unique / 3,550,330 placed** in the banks (05b). W02 had 6,376,576 placed in the banks. The bands keep 40, 66 and 103 candidate positions and up to fourteen linked forms. `forest._habit` changes the plant at selected bearings without rerolling the next position. All views share the same planting. Make a tree's parts single user before editing just that mesh.

The new geometry shifts work from a fourth foreground fir arm and distant sprays into the five low coppices, branch collars, lifted points and closer drifts. Per distant bough the side sprays go from 6 × 136 to 5 × 126 triangles. The number of boughs varies. Close drifts use 442 triangles each and distant ones use 84. Compare the actual `Root forms`, `Plantings`, `Unique triangles` and `Placed triangles` properties and console lines beginning `V11 garden`. Total counts and Windows memory use for the revision are unmeasured.

## Windows review order

Use the [separate Windows processes](STAGE.md#when-the-garden-leaves-too-little-committed-memory) serially in new private folders such as `Tests/Garden04/DayBuild` and `Tests/Garden04/Day2048`. Use `stage.py --component all --light day --width 1920 --samples 20 --exposure -.36 --shutter 0 --build-only` and the case arguments below, then `develop.py --maps 2048`. Retain both receipts, project and PNG digests, source revision, timings, minimum free commit, available RAM and GPU peak. W03 View0 reached **1939 MiB free commit**. Preserve the 1024 MiB guard.

1. Reuse the [daylight pairs](LIGHT.md) at **100** (`--kind garden`) and **1068** (`--kind capture`). Inspect **243** (`--kind product`) and **411** (`--kind portrait`) with the chosen defaults. For a strict W03 lighting match use `--bounce-drop 0.314 --low-fill 0 --openings 1`. Record any other source changes with the comparison.
2. Compare the windows above, the grip and buds against [Berlin](https://commons.wikimedia.org/wiki/File:Great_tit_in_the_snow.jpg) and the edge of the snow against [Wisley](https://www.rhs.org.uk/garden-inspiration/seasonal/winter-seedheads). For the grip use the portrait override `--camera -1.60 -.26 .104 -1.52 .12 .091 -1.52 .11 .085 105 16`.
3. Use the [landing views](ANGLES.md) at **489**, **574**, both contacts across **682–684** and recovery at **710**. Check the loose ice origin at 489 and after. Once stills qualify, inspect branch parallax and falling flakes in the private 480–719 preview. Compare the same frame alone and in the range. Report memory, defects and substitutions before accepting the set.
