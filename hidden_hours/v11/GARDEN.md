# The V11 winter clearing

The [garden survey](refs/GARDEN.md) contains the four photographic comparisons and publisher licences. The [Windows intake](WINTER-INTAKE.md) records the selected files. The [first Windows pictures](GARDEN-W01.md) informed the changes below. The replanted garden still needs its own Windows inspection.

## What changed after the first pictures

| Observed in W01 | Revised source | What to check in the next pictures |
|---|---|---|
| At 100 an almost horizontal strip of snow met grey sky. At 243 a dark trunk rose from the lid. | The ground rises around 13 and 29 m, then falls away. Three staggered bands of scrub, fir and bare trees follow the banks. `forest._behind_roof` favours low growth behind the feeder and allows fir crowns on the far rise. | Look for a low opening behind the lid, meandering snow edges, distance between layers and clean roof corners during the move. Check the brightest cloud still lights the clearing. |
| Shrubs formed fans of straight poles. Similar roots stood proud of the snow. | Nine hedge patches have staggered starts, uneven leans and forked side shoots. The larger trunks flare below the surface with drifts against one side. Broken caps follow the bends of thicker branches. | Use the Oettern tree as a guide to fork spacing. Check for floating roots, sharp elbows and repeating branches in silhouette. |
| The bright green track competed with the subject. Umbels looked bare. | The exposure field is narrower and patchier. Its shader caps the blend at 0.64 and reduces saturation on the thawed scan alone. Bent straw follows a curved margin. Snow sits on individual seed cups and on sprays of near needles. | Compare with the Wisley border and spruce photographs. Keep snow white in the open, check the stones sit down into it and look for stray frost above the growth. |

The 35 mm garden camera and the positive-Y 64 mm product camera differ from W01. Changes in apparent scale, colour and silhouette can also come from the new lenses, angle, bounce and air in [cinema.py](cinema.py). Compare lighting options from one fixed camera at a time.

## Building the set

The [stage](STAGE.md) passes a [Study](contract.py) to `environment.build(ctx)`. Use the private Windows `Film/V11/Library` and the existing MapV2 edit. The driver owns the shot camera, view transform, extra key and bounce. Garden construction uses no operators, frame callbacks, drivers or disk caches. It appends named Blender meshes with their maps and creates editable collections in the saved project. A missing or ambiguous input stops the study.

The return value exposes `root` (the garden collection), `terrain` (the snow mesh), `height(x, y)` (the elevation used when planting), `shed` (the outer twig deposit) and `sun` (a unit vector from the set to the brightest sky patch). Product-only and neutral character studies can omit the garden. The isolated `land` study needs the same assets and the bird's `motion.seconds` clock, even without the bird mesh.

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
| `fir_sapling` | Meshes a–c total 433,021 triangles, 1.301, 0.952 and 0.736 m high. Remove the source lineup translations before planting by the root. Near the wide lens, separate modelled needles provide real thickness and parallax. |

These eleven source meshes total **457,666 unique triangles**. The ground sheet adds 236,672. The near fir carries separate folded needles. Distant fir branchlets carry folded groups. The nine planted saplings and sixteen clumps of grass use the existing private meshes. No additional library inputs are needed.

In `05b  •  Wooded banks` the three bands start with 48, 84 and 137 positions. Some have a second, offset neighbour. They share up to thirteen sets of meshes, with independent rotations and proportions. The first occurrence is also a planted tree. To change one tree alone, make its parts single user before editing the mesh. The collection's `Root forms` property gives the number of sets used.

Check the console lines beginning `V11 garden` or the two custom counts on each collection for unique and placed triangle budgets before modifiers. This accounting excludes texture memory, Cycles acceleration structures and the bird. W01 G and P reached 5660 MiB of **sampled whole-device** GPU use, including other applications. Record the new peak and free system RAM on the 8188 MiB board for each still and the integrated rehearsal.

## Windows review order

Follow [STAGE.md](STAGE.md) in a new private destination for each approved study. Reopen with automatic execution disabled and check image paths before judging the frame.

1. For picture **100** use `--kind garden --component all --light sky`. Compare with `--light day` at the same lens and exposure. A separate daylight comparison with `--mist 0` isolates the role of air in separating the stands. Use `--component land` to isolate planting if needed. Inspect the nearest fir as it moves out of the left edge.
2. At **243** check the feeder silhouette, foreground clearance, grain scale and reflection direction. At **411** compare the light behind the cheek against Berlin. For the launch grip and buds use the separate portrait override `--camera -1.60 -.26 .104 -1.52 .12 .091 -1.52 .11 .085 105 16`. Check reverse coverage from the lens at **1068**. Request native crops before deciding whether twig alpha, sharpness and the snow repeat work.
3. Inspect the dry grip at **489**, the wing corridor at **574**, both rail contacts across **682–684** and the recovery at **710**. Check loose ice at 489 and after, then parallax and still-air drift in the 480–719 preview. Compare a single frame with the same frame evaluated in the range. Report memory, visual defects and any substitutions before accepting the set.
