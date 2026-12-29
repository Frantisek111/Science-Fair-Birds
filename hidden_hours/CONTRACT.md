# Shared production specification

## Physical stage

Use the Windows installation of Blender 5.1.2. The builder starts a clean background process per project with automatic scripts disabled. Cycles uses the verified NVIDIA OptiX device. All shots have a 36 mm horizontal sensor, square pixels, a 3840 × 1608 gate, 24 fps and AgX tone mapping. Earlier performance numbers are only estimates. Measure a representative close-up and garden at the target size before choosing the final sample count.

The Python search path contains `hidden_hours/` first and `film/` second. Use flat imports such as `import world as w`. A fresh process imports the original helpers into a single scene. Do not edit the earlier studies, reconfigure the camera inside a model maker or register runtime callbacks. Bake all motion in native keys so a saved file reopens without any scripts. Keep deterministic seeds. Subsequent runs must not touch the previous camera files.

Distances follow the existing feeder. One metre spans 15 Blender units outdoors, positive Z points up, positive X runs from launch toward the feeder. The camera usually looks from negative Y. The rail runs parallel to Y, centre X = 0 and Z = −0.115, radius 0.115, top at the origin. The feeder objective apex is at (1.84, 0, 0.91). Its optical axis points along negative X. The launch branch crosses Y under **(−10.0, 0.2, 1.30)** with the same effective upper radius as the rail and a clear patch under the pads. Do not put loose snow between the grip and its support. Keep the line from this branch to the feeder clear. The branch and bird can leave the compositional frame deliberately on takeoff and departure.

## One clock per file

The lead supplies a context named `ctx`. All positions on the following interface are zero-based offsets. A local frame `i` is keyed at Blender frame `i+1`. Every shot has its own file. The edit keeps raw starts in whole 24 fps frames. No function reads the previous frame to derive motion.

| Property | Meaning |
|---|---|
| `ctx.id` | `01` to `09`, `10a` through `10f`, `11` and `12` |
| `ctx.shot` | Integer chapter from 1 to 12 |
| `ctx.start`, `ctx.n`, `ctx.fps` | First global offset, local frame count and 24 |
| `ctx.u(i)` | Normalized 0 to 1 from the first to last local picture |
| `ctx.contact` | First toe contact inside 05, near the middle of the chapter |
| `ctx.event(name)` | Zero-based local offset. Names include `launch` in 04, `contact` in 05, `bite` in 06, `capture` in 07, `notice` and `tap` in 08, `key` in 09 and `depart` in 12. |
| `ctx.cuts` | Sorted tuple of any internal camera-cut offsets, excluding zero and the end |
| `ctx.day(i)` | Winter light. 0 at blue dawn, 0.5 at noon and 1 at sunset. |
| `ctx.photo` | Local packed camera image for the phone or None before capture |
| `ctx.data` | Validated private records and chart data. The lead supplies labels and the demonstration flag. |

Chapter 10 is six short scenes. 10a shows a morning visit, 10b the phone, 10c a midday visit, 10d the laptop, 10e an afternoon visit and 10f the feeder at sunset. Use the same feeder framing for 10a, 10c and 10e. Chapter 12 begins perched and ends in flight. All cue changes must propagate from the edit map. Never assume a fixed 144-frame shot if `ctx.n` is available.

## Interfaces

The lead sets up the scene, calls the following functions in this order as needed, and supplies the lens, editorial timing, focus, camera animation, quality settings and export. Use `w.group` to make separate collections, `w.obj` and the existing mesh helpers for native geometry. Use unique names for new materials and controls. Use the original rig's interface wherever possible.

1. For outdoor scenes, `prop = world.feeder()` creates the animated seed and loose tray grains. `feeder_root = feeder.make()` adds the original bamboo geometry, lens, sides and bins. These names and dimensions are fixed.
2. `winter.make(ctx, feeder_root)` builds and keys the entire outdoor garden, material refinements, lights, snow, launch branch and contact particles. It owns exterior lighting. The lead does not add the old night studio or grove. Avoid dense world volumes or particle systems that need an external cache.
3. `actor = tit.make()` creates one original great tit. It returns the same fields as `film/bird.make()`. Keep `root`, `body`, `head`, `eyes`, `bill`, `wings`, `tail`, `fan`, `feet`, and the same pivot convention. In each wing return `(shoulder, wrist, list_of_primaries)`. Feet and toes wrap the stated rail using the same parent space. Preserve toe and talon names for animation. Control objects must remain editable. Do not use the earlier robin mesh or a blue cap.
4. `flight.animate(ctx, actor, prop)` keys all local actor and seed motion. It prepares any extra controls it needs. It leaves the lens, surroundings and lights alone. At the end of 04 the bird is braking at **(−0.65, 0, 0.34)** with wings raised and feet extended. Start 05 in the same pose. First contact occurs at `ctx.contact` with the root at the origin. The keys for body, neck, wings, ankles, digits and weight shift are independent. In 03 the feet meet the launch branch. Outdoor bird action runs in 03–07, 10a, 10c, 10e and 12. Skip the bird in 01, 02 and 10f.
5. The camera can now evaluate the world matrix of the nearer eye, toe, bill and wing mesh. Reserve the entire silhouette in wide flight. Macro inserts intentionally isolate a region. Use the actual 07 feeder viewpoint to create the clean image for the phone. For 08, 09, 10b, 10d and 11, use a separate indoor build with an explicitly designed hand, screen and focus interface.
6. `spatial.bake(ctx, path)` adds private animated typography after the camera is baked. The UTF-8 JSON array has entries with `text`, `startMs`, `endMs` relative to the global edit. All text follows the brief and includes only locally extracted confirmed words. Passing None omits lyrics for clean checks. The final film title and observation labels are authored separately.

## Checks

Before any work on the PC, verify the OS, isolated checkout and exact committed revision. Preserve prior source material and renders. Use only one Windows worker and one expensive process at once. All Linux lanes are for inspection, source edits, documentation, planning, review and Git. Every specialist requests real Blender checks through the lead. Only the PC runs user-provided media, checks, compilation, rendering and encoding. Report any uncertainty or untested condition. Never infer a pass from a code review alone.
