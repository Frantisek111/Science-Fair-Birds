# Shared production specification

## Physical stage

Use the Windows installation of Blender 5.1.2. The builder starts a clean background process per project with automatic scripts disabled. Cycles uses the verified NVIDIA RTX 4060 Laptop GPU through OptiX. All shots have a 36 mm horizontal sensor, square pixels, a 3840 × 1608 gate, 24 fps and AgX tone mapping. The [V8 rendering guide](RENDERING.md) gives the measured sample limits, storage and commands. Inspect representative images again if the cameras, lighting or hardware change.

The Python search path contains `hidden_hours/` first and `film/` second. Use flat imports such as `import world as w`. A fresh process imports the original helpers into a single scene. Leave the earlier studies intact. The lead owns the camera. Keep native actions, NLA strips and editable keys so a saved file reopens without scripts or runtime callbacks. Keep deterministic seeds. Subsequent runs must not touch the previous camera files.

Distances follow the existing feeder. One metre spans 15 Blender units outdoors, positive Z points up, positive X runs from launch toward the feeder. The camera usually looks from negative Y. The rail runs parallel to Y, centre X = 0 and Z = −0.115, radius 0.115, top at the origin. The feeder objective apex is at (1.84, 0, 0.91). Its optical axis points along negative X. The launch branch crosses Y under **(−10.0, 0.2, 1.30)** with the same effective upper radius as the rail and a clear patch under the pads. Do not put loose snow between the grip and its support. Keep the line from this branch to the feeder clear. The branch can leave frame on takeoff. Keep the entire bird in 04. Let it exit deliberately in 12.

## One clock per file

The [two-minute map](SCORE.md) defines a [Shot](edit.py) context named `ctx`. Local offset `i` is Blender frame `i+1`, global picture `ctx.start+i` and edit sample frame `2000*(ctx.start+i)` at 48 kHz. Add the 800-sample offset only when reading the recording. The timed words already use edit time. Every shot has its own file. Scrubbing directly to a frame must give the same pose as sequential playback.

| Property | Meaning |
|---|---|
| `ctx.id` | `01` to `09`, `10a` through `10f`, `11` and `12` |
| `ctx.shot` | Integer chapter from 1 to 12 |
| `ctx.start`, `ctx.n`, `ctx.fps` | First global offset, local frame count and 24 |
| `ctx.u(i)` | Normalized 0 to 1 from the first to last local picture |
| `ctx.contact` | First toe contact inside 05, near the middle of the chapter |
| `ctx.event(name)` | Zero-based local offset. Names include `launch` in 04, `contact` in 05, `bite` in 06, `capture` in 07, `notice` and `tap` in 08, `key` in 09 and `depart` in 12. |
| `ctx.cuts` | Sorted tuple of any internal camera-cut offsets, excluding zero and the end |
| `ctx.segment(i)` | Zero-based camera segment and normalized time within that segment |
| `ctx.type_box(i)` | Optional projected rectangle in unit camera coordinates, left, bottom, right, top. Origin at lower left. |
| `ctx.day(i)` | Winter light. 0 at blue dawn, 0.5 at noon and 1 at sunset. |
| `ctx.photo` | Local packed camera image for the phone or None before capture |
| `ctx.data` | Validated private records and chart data. The lead supplies labels and the demonstration flag. |

Chapter 10 is six short scenes. 10a shows a morning visit, 10b the phone, 10c a midday visit, 10d the laptop, 10e an afternoon visit and 10f the empty feeder at sunset. Match the rail position between visits and turn toward the open side of the eye in 10e. Chapter 12 begins perched and ends on the empty scene with the final card. All cue changes must propagate from the edit map. Read `ctx.n` for each duration.

## Exterior build order

The [builder](build.py) produces all 17 camera files on the [board](PRODUCTION.md), including the [04–05 proof](PROOF.md). Use the same private edit and timed words throughout a version. When the clock changes, rebuild the clean feeder exposure before the five interior shots. Its filename follows the new global capture frame. The [camera guide](CAMERAS.md) describes the sequence. Use `w.group` for collections, `w.obj` and the existing mesh helpers for native geometry. Give new materials and controls unique names.

1. For outdoor scenes, `prop = world.feeder()` creates the animated seed and loose tray grains. `feeder_root = feeder.make()` adds the original bamboo geometry, lens, sides and bins. These names and dimensions are fixed.
2. `winter.make(ctx, feeder_root)` builds and keys the entire outdoor garden, material refinements, lights, snow, launch branch and contact particles. It owns exterior lighting. The lead does not add the old night studio or grove. Avoid dense world volumes or particle systems that need an external cache.
3. `actor = robin_cast.make(ctx, path)` creates one supplied **Eurasian robin** in 03–07, 10a, 10c, 10e and 12. Pass the original private FBX path via `--model`. Use `actor = None` in 01, 02 and 10f.
4. [bough.animate(ctx, actor, prop)](bough.py) samples the posed sockets, keys the parent motion and feet, and animates the tray response. For shots with a bird, record the actor and landmark names in the scene's `HH bird` property. Reset to Blender frame 1.
5. [camera.build(ctx, actor, prop)](camera.py) keys the camera from the evaluated actor. The [closing title](title.py) has its own three depth planes. Bake private lettering only after the lens and framing are final.

## Supplied rig and motion

Keep `eurasian robin_free.fbx` beside its seven original PNGs on the PC. [robin_cast](robin_cast.py) briefly sets unit scale 1 and 30 fps for [robin._import(path)](../film/robin.py), then restores the stage's 1/15 scale length and 24 fps. This prevents a second scale conversion and preserves native frame numbers. The import removes the demonstration plane and cylinder from the scene copy. The [archive inspection](../film/ROBIN-ASSET.md) gives source coordinates and clip identities.

| Actor field | Space and purpose |
|---|---|
| `root` | Unparented carrier in stage units. Travel and heading follow `kinematics.pose(ctx, i)`, including the launch branch's dip in 04 through `bough`. |
| `align` | Direct child of `root`. Uniform scale 15 and a +π/2 rotation about Z turn the supplied −Y bill toward +X. Bank, twist and body offset act here. |
| `rig`, `meshes` | The 609-bone `Bird` armature under `align`, with its skinned `robin_body`, `robin_wings` and `robin_feather`. Preserve the source weights and UVs. |
| `eyes`, `wrists`, `sockets` | Posed pairs in R, L order, negative Y side first in the forward stance. Follow `Eyeball.R`, `wing.R.007` and `Leg.R.005` and their L counterparts. |
| `bill` | One tip empty at (0, 20, 0.95) mm in `Head.Upperpeck` space. Follow its world position for the seed and focus. |
| `feet` | Two editable ankle controls under `root` in the same order as the sockets. Keep their digit and talon names. |

During casting, call [robin_time.animate(ctx, rig)](robin_time.py) after import, before parenting the armature. Keep all 15 native actions. Use timed NLA strips for the selected clips. The [measured poses](ROBIN-POSES.md) use one-based frames of the 30 fps source clips. Start and Land refer to `land_fly_start_A` and `land_fly_end_A`. Preserve the supplied body, wings and plumage. Use a reversible Mask modifier on the body to hide the original lower legs where the new articulated feet take over.

[robin_materials.dress](../film/robin_materials.py) packs the five used maps. Preserve the colour on `UVMap`. Use `UVMap.001` for feather tangent normals and opacity from `UV2_eurasianrobin_normal.png`. Maintain at least 64 transparent bounces in Cycles to avoid dark streaks through overlapping feather cards.

[robin_feet.feet(root)](robin_feet.py) returns `(ankles, digits, shins)`. Assign the first element to `actor.feet`. For each frame, set the scene to `i+1`, key the carrier and alignment, then use `flight._foot` for each side. Update the dependency graph before calling `robin_feet.connect(foot, world_socket, i+1)` with the corresponding socket's evaluated world translation. This keeps the shin attached while the ankle grips the support.

## Camera and edit handoff

Follow the nearest evaluated eye from the actual camera station. Smooth the dolly independently of the wingbeat. Measure the deformed skinned meshes, including feather cards, and the articulated feet when fitting the full silhouette. Target at least 5% clearance at every edge in 04 and after the wide cut in 05. The macro deliberately isolates the grip.

| MapV2 cue | Local offset | Blender frame in shot | Global picture | Pose and focus |
|---|---:|---:|---:|---|
| 04 launch | 21 | 22 | 489 | Start 15. Feet release from the dipping branch. Track the eye. |
| 04 last | 140 | 141 | 608 | Raised fan, Land 11, carrier at (−0.65, 0, 0.34). |
| 05 first | 0 | 1 | 609 | Same Land 11 pose and carrier. Cut to the descending near foot. |
| 05 contact | 73 | 74 | 682 | Land 16. Near pad reaches bamboo at `ctx.contact` with carrier at the origin. Transfer focus to the rail. |
| 05 far pad | 75 | 76 | 684 | The far pad settles two pictures later. Check each contact independently of the original masked toes. |
| 05 recovery | 101 | 102 | 710 | Land 37 joins idle. Restore full silhouette and near-eye focus. |

The [landing prototype](SCREENING.md) used [MapV1](TIMING.md). In that older edit the same first contact falls at picture 648. Both versions use sample 1,364,800 of the recording. The new start restores 34 pictures before launch and preserves the local rig timing.

For 07, use the actual feeder viewpoint at `ctx.event("capture")` to save a clean robin image. Reuse it for the phone. Build 08, 09, 10b, 10d and 11 separately indoors with independent hand, screen and focus controls. Label illustrative rows and charts **Demonstration data**. Use **Eurasian robin** for the illustrated species and leave authentic observation records untouched. Use `edit.QUESTION` for the study and `edit.END_QUESTION` on the closing card.

[spatial.bake(ctx, path)](spatial.py) receives the private UTF-8 word array via `--words`. Each entry contains `text`, `startMs` and `endMs` relative to the global edit. Use the owner's 30 supplied lines as the only source of wording. Preserve rests and continuity across the 04–05 cut. Leave at least 5% between measured glyphs and each frame edge. Keep the grip, eye, notification and scientific values clear. [Verify the saved lettering](WORDS.md) and check the moving entrances and exits for [foreground occlusion](SONG-CHECK.md). Omit `--words` for clean checks. The final card and observation labels are authored separately.

## Checks

Before any work on the PC, verify the OS, isolated checkout and exact committed revision. Preserve prior source material and renders. Use only one Windows worker and one expensive process at once. All Linux lanes are for inspection, source edits, documentation, planning, review and Git. Every specialist requests real Blender checks through the lead. Only the PC runs user-provided media, checks, compilation, rendering and encoding. Report any uncertainty or untested condition. Never infer a pass from a code review alone.

Reopen the private projects with automatic scripts disabled. Inspect the skinning, action strips, packed maps, [model credit](CREDITS.md), eye visibility, full silhouette and lettered frames. Scrub across the cut and contact to check both shin joins, pad clearance, grip and snow response. Check the movie comment after export. Keep the FBX, textures, projects, records, audio, transcript and every robin image or movie on the PC, including clean checks.
