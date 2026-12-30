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

Laura owns the feeder, its seeds, smaller fasteners, bracket, post and roof deposits. Adam owns terrain, planting, sky environment, falling snow and branch. Keep the rail clear directly below each foot. Toby owns the great tit surface, eyes, bill, legs and animal motion. Mark owns the feather groom, wing and tail mechanisms, shot cameras, final lights, type and edit. Nora owns the anatomical hand and physical gestures. The workspace builder supplies explicit surface transforms for the phone and keys. These shared points supersede approximations from the old studies.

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

| Study | Picture | Primary check |
|---|---:|---|
| garden | 100 | 28–35 mm, depth through real branches to a visible feeder |
| product | 243 | 65–85 mm, correct roof, camera, edge joins and grain |
| portrait | 411 | 135–200 mm, eye and feather boundaries |
| feet | 683 | 100 mm macro, first foot loaded, second still approaching |
| phone | 1212 | 65–85 mm, nail, skin compression and readable photo |
| desk | 1396 | 50–70 mm, realistic hand and keys, legible observation |
| capture | 1068 | Clean feeder viewpoint needed by both interior displays |
| flight | 574 | Extra check on the airborne silhouette and vane separation |

Approve the lighting and pose on actual Windows frames. Review all six principal stills at inspection size, plus important native crops. Compare with real photographs and repair weaknesses first. The subsequent motion proof spans pictures 480 through 719 inclusive, 240 pictures or 10 seconds. Launch is 489, first contact is 682, the second is 684 and the wide recovery begins at 710. Use the existing recording and only the supplied cues. Inspect velocity continuity, shutter blur, natural grip, disturbed snow, word occlusion and level of the new landing sound. Present the six and the clip for the owner's review before committing to a full render.
