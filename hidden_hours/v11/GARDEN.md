# The V11 winter clearing

The [garden survey](refs/GARDEN.md) contains the four photographic comparisons and publisher licences. The [Windows intake](WINTER-INTAKE.md) records the selected files. These measurements establish input scale and identity. The Cycles shots still need inspection.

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

These eleven source meshes total **457,666 unique triangles**. Additional geometry includes the 236,672-triangle terrain grid, branch, needle sprays, seedheads, leaves, stones, weather and grove. Check the console lines beginning `V11 garden` or the two custom counts on each collection for unique and placed triangle budgets before modifiers. This accounting does not measure texture memory, Cycles acceleration structures or the bird. Record peak GPU use with the complete rehearsal.

## Windows review order

Follow [STAGE.md](STAGE.md) in a new private destination for each approved study. Reopen with automatic execution disabled and check image paths before judging the frame.

1. For picture **100** use `--kind garden --component all --light sky`. Compare with `--light day` at the same lens and exposure. Use `--component land` to isolate planting if needed. Check branch tip edges, texture repetition, grounded stones, grass colour and snow highlights. Compare against Oettern and Wisley.
2. At **243** check the feeder silhouette, foreground clearance, grain scale and reflection direction. At **411** compare the contact area, bud scale and light behind the cheek against Berlin. Check reverse coverage from the lens at **1068**. Request native crops before deciding whether twig alpha, sharpness and the snow repeat work.
3. Inspect the dry grip at **489**, the wing corridor at **574**, both rail contacts across **682–684** and the recovery at **710**. Check loose ice at 489 and after, then parallax and still-air drift in the 480–719 preview. Compare a single frame with the same frame evaluated in the range. Report memory, visual defects and any substitutions before accepting the set.
