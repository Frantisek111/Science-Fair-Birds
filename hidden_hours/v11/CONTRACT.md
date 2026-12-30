# The Hidden Hours · V11 production guide

V8 and V10 are the animatics. Preserve them in place. All new Blender files, downloads and renders live under the owner's private `Film/V11`. Build a single photographic study at a time on the verified Windows PC. Keep the edit and develop the new art from the [references](refs). No full film render during asset development.

## Space and light

One Blender unit is one metre. Z is up. A great tit faces +X on the centre of a horizontal Y-axis rail. The top of the rail is world origin. Front product cameras look generally toward +X from negative X. From there screen right is −Y. A portrait from negative Y sees the bird moving screen right. The original film used a different scale.

The current working estimates are in [contract.py](contract.py). The light rolls across the snow from the rear and the camera side sees skylight. Use genuine dynamic range in a winter sky and keep the snow a neutral reference. A practical lamp should appear warmer than the window, while the paper, display and keyboard keep their own colours. Check both scenes against a neutral grey swatch before adding contrast.

| Landmark | World location or dimension |
|---|---|
| Front perch | Centre line (0, y, −0.006), radius 0.006, useful y ±0.095 |
| Feeder | Body along +X, rear support x 0.300, ground z −1.65 to allow [Birdfy's recommended clearance](https://support.birdfy.com/product/birdfy-feeder-bamboo/getting-started/) above snow |
| Objective | Apex near (0.105, 0, 0.050) looking toward −X |
| Branch | Upper grip surface at (−1.52, 0.12, 0.085), radius 0.006 at both contacts, tangent Y |
| Workspace | Separate local set, desk z 0, user at −Y, right +X, monitor toward +Y |

Use [the product](product.py) for the rail, seed bins, mount and roof deposits and [the garden](environment.py) for the terrain, planting, sky, snow and branch. Keep the rail clear directly below each foot. [Body motion](motion.py), [plumage](feathers.py) and [landing debris](impact.py) share the touchdown clock. In the room, [hand poses](hand.py) follow [device and key targets](interaction.py). [Camera and light](cinema.py) and [physical type](lettering.py) work in the same scene.

## Blender construction

The driver inserts `hidden_hours` into the search path and imports the package `v11`. Each asset module exposes `build(ctx)` and returns a small namespace with the agreed anchors. Import siblings with relative imports. The driver owns scene setup, view transform, active camera, file I/O and render settings. Asset builders may create collections, assign originals and instances, load approved library files and key local controls. Avoid clearing the scene, relying on selection state, registering background callbacks or embedding Python drivers. The saved shot must reopen and animate with auto-execution disabled.

Use the `Study` fields in [contract.py](contract.py) and native Blender 5.1.2. The driver assigns return values in this order.

1. Exterior `ctx.product = product.build(ctx)`, then `ctx.garden = environment.build(ctx)`. Supply `product.lens` as a world position and `product.root` as a transform. The garden sets the world and reports the sun direction pointing from the set to the brightest sky. Camera and area lights follow later.
2. With the bird present, `ctx.bird = anatomy.build(ctx)`, then `ctx.plumage = feathers.build(ctx)`. Use the same body-local rest mesh, eye centres, head transform, neck weighting and stroke clock. Every root keeps the same index and neighbours in every pose. The two builders agree on hinge coordinates and inspect half-fold and toe placement together.
3. Interior `ctx.room = interior.build(ctx)`, then `ctx.hands = hand.build(ctx)`. Use the new `ctx.capture` from the great tit at picture 1068. Every visible visit is labelled **Demonstration data**. No face geometry or face in a reflection. Use a completed T for Great tit and Enter on the actual data cue.
4. Compose the camera, shape the light and place large physical text beyond the subject. Produce an identical clean inspection pass without song text. Keep all versions with the user's private content on the PC.

`ctx.asset("folder/name.ext")` resolves a file in `Film/V11/Library`. Keep incoming Poly Haven downloads in `Library/<asset_slug>/` using the publisher filenames. Store each licence URL, author, role, file, size, hash, and any changes. Use sRGB for albedo, Non-Color for normals, roughness and height, and linear lighting data for EXR or HDR. Check normal handedness and calibrate UV repeat to the published scan scale. Exclude absent or unverified assets from finished images. Stop a study requiring missing content and report it, preserving the original files.

## Review clock

Use `edit.read` on the existing private MapV2 edit, its 48 kHz source trim at sample 800, and a timebase of 24 frames per second. V11 Blender study frames equal the zero-based absolute edit picture. `ctx.frames` is inclusive and `ctx.event("08", "tap")` is absolute. For stills, the driver may give an extra frame on either side for shutter evaluation. When the same pose is requested by itself or as part of a range, it must agree.

## Six photographs to review together

Follow the bird from the garden to the rail, then follow that visit from the alert to the saved row. These linked Windows studies come from different revisions. They show where to look in the [next matched set](STAGE.md#building-the-six-studies). All six still need review in the same light and materials as their respective scenes.

| Study and picture | What the existing print shows | What to check on the new print |
|---|---|---|
| [Garden 100](review/fir-bank-w01-change.jpg) | The 35 mm view keeps air between the fir tips and light in both bins. In the [lower view](review/garden-w06-dawn.jpg) a stem meets the lid. | Follow the broken snow cover over forks and gaps in the [winter photographs](refs/GARDEN.md). Check the revised wood and snow edges in the [long view](FIR-BANK-W01.md) and their shadows at 35 mm. |
| [Feeder 243](review/garden-w06-arc.jpg) | The oblique view separates roof, hinge, camera and two different seed mixes more clearly than the [frontal view](review/garden-w06-pane.jpg). A twig grazes the right overhang. | Compare the eaves, black return, grain direction and lens depth against [Birdfy's mounted feeder](refs/BAMBOO.md). Check detail in the darker left bin. |
| [Great tit 411](review/garden-w06-eye.jpg) | The eye and white cheek read together. Parallel grooves on the shoulder and evenly spaced wing edges break the impression of soft plumage. | Compare brow, bib and feather overlap with the [adult male photographs](refs/FEATHERS.md). Recheck the [revised fringe](review/bird-w10-head.jpg) in daylight. |
| [Feet 683](review/garden-w06-grasp.jpg) | The near pad has a contact shadow. The far pad still clears the ideal cylinder by [0.925 mm](CLEARANCE-W02.md). The toe roots look rounded and the scales smooth. | Compare rear claw curl and joint relief against the [perched bird](refs/GRIP.md) and [689](review/garden-w06-hold.jpg). Keep the two separate touchdowns. |
| [Hand and phone 1212](review/room-w02-alert.jpg) | The alert and bird are visible. The fingertip grazes the last letter of the location and the supporting thumb web looks taut. | Check the entire label, skin, nail and grip against the [phone photographs](GESTURE.md). Judge compression separately at [1214](review/room-w02-touch.jpg), when the finger reaches the glass. |
| [Computer 1396](review/room-w02-log.jpg) | The 56 mm view holds the released hand, keys and saved A017 row together. The wide return adds glare over the [same rows](review/room-w02-lwide.jpg). | Check the [keyboard reference](GESTURE.md), believable key depth and readable **Demonstration data**, 12 Jan, 08:59, Great tit and 17 visits. This is entry 17 of 20 fictional visits. Keep faces out of reflections. |

The [clean feeder view at 1068](review/garden-w06-view.jpg) supplies the photograph for both interiors. Check the bib in shadow, the eye and the outline of the bill at full size and again in the thumbnail. Match the same verified capture and visit across both sets. The [flight study at 574](review/bird-w10-flight.jpg) isolates the wing against neutral light. Check vane separation in the actual 128 mm pass as well. These are supporting checks outside the six.

Review the six Windows prints at viewing size and at native detail. Compare each with photographs, repair weaknesses and inspect the replacements before rendering motion. The [five landing cameras](ANGLES.md) cover pictures 480–719 inclusive, 240 pictures or 10 seconds. Launch is 489. The cuts are at 538, 609, 668 and 693. The nearer foot lands at 682, the farther at 684, and the 132 mm recovery starts at 693. Use the existing recording and only the supplied cues. Inspect velocity, shutter blur, grip, disturbed snow, word occlusion and landing sound. Present the six and the clip with remaining limitations and alternatives. Hold the full film for the owner's review.
