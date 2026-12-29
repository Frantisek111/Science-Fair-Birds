# Eurasian robin import and landing

## Model credit

[Eurasian Robin (Free download)](https://sketchfab.com/3d-models/eurasian-robin-free-download-1fe1c2ba2c854eaca7703cce3c296b57) by **Nestaeric**. The matching model on Sketchfab carries a [Creative Commons Attribution 4.0 licence](https://creativecommons.org/licenses/by/4.0/). Daybreak retimes the native flight and landing, rebuilds the Cycles materials and curves the approach toward the round bamboo perch. This attribution covers the bird model alone. It appears in the robin movies' comment metadata and in the editable copies under **Daybreak | Robin attribution** in Blender's Text Editor.

The [Sketchfab metadata](https://api.sketchfab.com/v3/models/1fe1c2ba2c854eaca7703cce3c296b57) names the creator and reports 33,298 triangles. The full supplied FBX gives that exact count in Blender. The body has 11,350 triangles, the wings 6,812 and the remaining feathers 15,090. The demonstration cylinder and plane add 44 and 2. Removing those props leaves 33,252 triangles in the film. The [creator's Fab page](https://www.fab.com/listings/41a8352b-d3cf-49bc-9364-8e8862ac1998) also lists the model.

This is a strong match. The supplied archive has no licence document and the FBX Author field is empty. The download channel and terms for this specific copy remain unconfirmed. Keep the model, images and proofs private and confirm provenance before publication.

## Import in Blender 5.1.2

In a fresh private directory place `eurasian robin_free.fbx` (binary 7400) beside its seven archived PNGs. Launch with factory settings and automatic scripts disabled. Use `bpy.ops.import_scene.fbx(filepath=path, use_image_search=False)` in an empty scene. The Windows inspection used the default orientation, metres and 30 fps. The bill faces −Y, right wing points toward −X and +Z is up.

`Bird` is an unparented 609-bone armature. It and the three skinned children have identity transforms to measurement precision. All three use Armature modifiers. Hide the unweighted demonstration props `Cylinder` and `Plane`. The legs belong to the body rig. Raw mesh bounds below precede posing, in mm.

| Object | Vertices | Faces | Slots | Groups | Minimum XYZ | Maximum XYZ |
| --- | ---: | ---: | --- | ---: | --- | --- |
| robin_body | 5747 | 5897 | body, eyes | 99 | −58.15 −46.47 −0.43 | 58.15 40.40 79.10 |
| robin_wings | 6686 | 3406 | feather | 239 | −106.48 −14.10 −15.75 | 106.48 70.09 74.52 |
| robin_feather | 20250 | 7545 | feather | 45 | −22.47 −35.95 13.17 | 22.47 43.80 82.98 |

All linked textures resolved. Keep the 2048² RGB UV1 color on `UVMap` and read normal, rough and spec as non-color data. Explicitly connect `UVMap.001` to **both** feather samplers using `UV2_eurasianrobin_normal.png` and select that UV for tangent normals. Its 1600² RGBA alpha drives opacity (49.70% transparent, 37.43% opaque). The unused UV2 subsurface image has different alpha. The ground image is also unused. Neutral side and front proofs showed clean plumage with Cycles transparent bounces at 64 and feather normal strength 0.28. Low transparency depth left black streaks.

## Authored timing

All 15 action names start with `Bird|Bird|`. Assign the action to the armature and select its first action slot (`OBSlot`). Evaluate with `scene.frame_set`. Each range starts at frame 1.

- The active `_static_pose` is a single spread pose.
- `air_fly_A0/A1/A2` end at 31/47/61 respectively. `air_fly_revolve_A0` ends at 61.
- `land_fly_start_A` and `land_fly_end_A` end at 37. `land_hop_1`, `land_hop_start` and `land_hop_end` end at 25.
- `land_idle_A0/A1/A2` end at 26/73/75. `land_idle_turnL_A` and `land_idle_turnR_A` end at 17.

Loop Air (air_fly_A0) over 1–30. Frame 31 repeats frame 1 and joins Land (land_fly_end_A) at 1. Land 37 joins land_idle_A0 at 1. Sampled landmarks agree within 0.00005 mm. Root stays at the origin. Use a separate carrier for travel.

Land 11 shows a broad raised fan. A second lift peaks around 17. On the final approach the body mesh minimum Z falls from 4.12 mm at 15 to −0.31 at 16, then −1.23 at 17. This marks the first crossing after extension, not a fully planted foot. The ankle lowers through 19–20. Compensate for fore-aft travel of both feet against the rail. At 37 the right shoulder base (`wing.R.000`) is at (−3.76, 6.60, 57.62), bill tip near (7.10, −30.03, 75.98) and rear tip near (20.99, 90.90, 0.07) mm.

<details>
<summary>Evaluated XYZ landmarks in millimetres</summary>

Use the heads of `Eyeball.R`, `Leg.R.007` and `Toe.R.010_end`. The apex is the highest vertex of robin_wings and may switch sides. Bounds include all three deformed meshes, including transparent feather cards.

| Clip frame | Eye | Ankle | Front toe | Wing apex | Minimum | Maximum |
| --- | --- | --- | --- | --- | --- | --- |
| Air 1 | -9.3 -39.6 41.6 | -14.7 13.4 7.4 | -16.6 26.2 2.2 | -34.3 -1.7 58.2 | -95.4 -60.0 -1.4 | 92.7 98.7 58.2 |
| Air 5 | -8.6 -39.4 39.9 | -12.5 13.0 7.9 | -13.7 25.7 1.9 | 13.4 3.7 50.2 | -105.7 -59.8 -0.6 | 103.0 98.3 54.3 |
| Air 9 | -6.6 -39.1 39.4 | -9.3 12.4 7.9 | -9.4 25.1 3.2 | 58.8 0.1 67.3 | -90.2 -60.0 -0.8 | 92.4 98.2 67.3 |
| Air 13 | -4.5 -38.8 42.0 | -8.0 13.6 6.4 | -7.6 26.3 3.6 | 8.1 -3.0 49.2 | -94.7 -60.1 -3.1 | 102.4 98.6 54.9 |
| Air 17 | -3.1 -38.8 42.6 | -7.7 14.5 7.0 | -7.2 27.5 3.9 | 62.4 10.7 92.3 | -80.7 -59.9 -1.9 | 76.6 98.7 92.3 |
| Air 21 | -4.3 -39.1 41.4 | -10.7 13.2 8.8 | -10.3 25.9 3.6 | -1.9 -0.3 50.0 | -82.5 -59.8 -29.8 | 79.7 98.2 54.4 |
| Air 25 | -6.5 -39.4 40.7 | -14.3 12.4 8.8 | -14.9 24.9 3.0 | -71.9 3.9 102.0 | -78.5 -60.1 -1.4 | 78.8 98.4 102.0 |
| Air 29 | -8.5 -39.7 42.0 | -14.9 13.3 7.4 | -16.5 26.0 2.3 | -8.1 -2.4 49.3 | -75.1 -60.1 -42.0 | 61.9 98.7 55.2 |
| Air 31 | -9.3 -39.6 41.6 | -14.7 13.4 7.4 | -16.6 26.2 2.2 | -34.3 -1.7 58.2 | -95.4 -60.0 -1.4 | 92.7 98.7 58.2 |
| Land 1 | -9.3 -39.6 41.6 | -14.7 13.4 7.4 | -16.6 26.2 2.2 | -34.3 -1.7 58.2 | -95.4 -60.0 -1.4 | 92.7 98.7 58.2 |
| Land 5 | -9.1 -37.7 42.2 | -12.6 19.6 6.6 | -12.3 32.8 1.7 | 99.1 2.6 54.0 | -106.6 -58.5 -0.4 | 103.7 99.2 55.7 |
| Land 9 | -9.0 -21.8 61.1 | -11.0 18.6 11.7 | -7.0 18.7 -2.6 | 86.6 -1.6 107.3 | -93.2 -43.9 -4.2 | 86.8 102.8 107.3 |
| Land 11 | -7.9 -12.2 79.5 | -10.7 4.6 18.8 | -12.3 -9.1 11.1 | 90.0 8.7 125.1 | -92.0 -34.2 8.2 | 92.2 98.7 125.1 |
| Land 13 | -5.7 -21.9 87.1 | -11.1 -20.4 24.3 | -18.9 -33.8 28.1 | 59.0 -8.3 102.6 | -95.5 -44.2 2.9 | 101.3 85.2 102.6 |
| Land 16 | -5.9 -51.3 78.4 | -12.8 -39.0 10.5 | -19.0 -53.3 11.5 | 27.0 20.4 122.8 | -29.7 -74.2 -0.3 | 38.1 60.7 122.8 |
| Land 17 | -6.5 -57.4 73.2 | -13.5 -41.0 6.6 | -18.9 -55.4 6.0 | 40.6 19.3 126.6 | -41.9 -80.4 -1.2 | 40.6 57.9 126.6 |
| Land 19 | -6.4 -55.1 64.5 | -14.4 -37.4 3.0 | -18.9 -51.6 1.1 | 37.1 -36.6 75.8 | -99.1 -78.4 -0.4 | 101.3 65.2 75.8 |
| Land 21 | -4.8 -44.3 55.3 | -14.5 -21.9 2.9 | -18.8 -36.2 1.0 | -35.8 18.9 98.1 | -42.2 -67.6 -1.0 | 73.3 85.7 98.1 |
| Land 25 | -6.0 -19.0 49.8 | -14.3 14.3 3.2 | -18.8 0.0 1.3 | -67.0 59.3 83.4 | -71.0 -40.3 -0.4 | 82.5 119.3 83.4 |
| Land 29 | -9.8 -12.7 71.3 | -14.0 29.1 6.7 | -18.6 15.2 2.6 | 10.9 15.8 77.1 | -37.9 -32.0 -0.2 | 35.0 108.9 83.5 |
| Land 33 | -6.4 -11.1 74.1 | -13.1 15.0 10.9 | -17.9 1.6 5.3 | -7.9 7.9 66.9 | -25.1 -31.5 -5.2 | 29.3 89.7 83.2 |
| Land 37 | -5.6 -10.1 77.3 | -13.0 15.1 3.1 | -17.9 1.0 0.9 | 10.2 5.2 69.4 | -24.1 -30.0 -1.0 | 28.6 90.9 86.5 |

</details>
