# Hand intake for the observer

**Use Blender Studio’s CC0 right hand.** The cage is closed and the fingers are separate through their webs. It needs a rig, skin and a check of fingertip compression against glass and keys. No Artec data is included.

![Dorsal, palmar and thumb-side orthographic views of the CC0 hand](review/hand-base.jpg)

Blender 5.1.2 Workbench, level 1, neutral studio shading, same scale in each view. The slight faceting is visible at this level. Nail ends are subtle and continuous with the fingertip surface. There are no separate nail objects, colour masks assigned by material or photographic skin maps. Inspect the nail folds and silhouettes in the actual contact close-ups before deciding how much detail to add.

## File and geometry

On the isolated Windows Science-Fair-Birds checkout at `e8d77e2d2c7d724a5c1fb688d6c5528c549147e7`, I used indy-team-rules, indy-vault and verify-and-stop. Blender ran offline in background factory mode with automatic scripts disabled. I appended only the mesh object to an empty scene and used linked copies of that mesh for the three views.

The private file is `Film/V11/Library/human_base_meshes/human_base_meshes_bundle.blend`. Select **`Hand  - Realistic`** with two spaces before the hyphen. Its local rotation is identity and scale is one. Discard the display translation (1.404782, 0.011328, 0.353646) m when fitting. The inspection scene used one metre per Blender unit. Evaluated dimensions along XYZ are 151.19 × 65.05 × 282.86 mm including the forearm.

- Base mesh has 831 vertices, 1,649 edges and 820 faces. There are 819 quads and one 22-sided forearm cap. No boundary or non-manifold edges were found. The cap centre is (4.65, −10.71, 75.96) mm.
- Multires has one level, set to 1 for viewport, sculpt and render. Evaluation gave 3,300 vertices and 3,298 faces. Keep the cage for deformation. The single UVMap spans about 0.033–0.975 U and 0.045–0.839 V.
- No parent, vertex groups, shape keys or material slots. The palm faces roughly +Y, dorsum −Y, thumb +X and fingers −Z. Mirror local X for a left-hand starting shape and verify normals and thumb opposition.

## Local landmarks

All coordinates are in millimetres before the display translation. Vertex IDs are zero-based on the original cage. Joint centres are fitting estimates because the bundle supplies no bones.

| Landmark | XYZ in mm | Basis |
|---|---|---|
| Wrist | −0.03, 0.35, 0 | Midpoint of the cage section bounds at Z = 0, width 59.67 and depth 43.26 |
| Index MCP | 31.93, −0.22, −88.07 | Midpoint of opposing cage vertices 645 and 346 |
| Middle MCP | 9.54, −1.63, −84.40 | Midpoint of 767 and 352 |
| Thumb saddle | 24, 9, −22 | Approximate pivot inside the thumb root, adjust during opposition |
| Thumb tip | 86.3, 21.1, −112.7 | Vertex 341 |
| Index tip | 53.9, 12.6, −189.3 | Vertex 233 |
| Middle tip | 18.3, 13.8, −204.7 | Vertex 212 |
| Ring tip | −11.5, 20.6, −193.8 | Vertex 49 |
| Little tip | −53.3, 20.6, −165.7 | Vertex 225 |

Interpolating cage edges across Z = −85 mm gives 86.11 mm breadth after excluding the thumb at X > 50 mm. The tip IDs mark distal extrema. Use the evaluated finger pad for contact and clearance tests.

## Provenance and exclusions

The [Blender source record](https://github.com/blender/blender/commit/4c4293010c2e21122b54681cd22556b727efbb11) and embedded bundle README agree on [CC0](https://creativecommons.org/publicdomain/zero/1.0/). The [official 1.4.1 ZIP](https://download.blender.org/demo/asset-bundles/human-base-meshes/human-base-meshes-bundle-v1.4.1.zip) contained 29 entries including directories. Entry types, paths, expansion limits and CRCs passed before selective extraction. The separate embedded attribution notice names the Rain Rig, which was excluded. The original bundle, catalog, both notices, resolved URLs, dates and checksums remain private.

**Exclude the [Artec Hand](https://www.artec3d.com/3d-models/hand).** Its public page links to [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Both listed archives instead include a notice naming [CC BY 3.0 Unported](https://creativecommons.org/licenses/by/3.0/). Inspection stopped at the conflicting terms. The two archives remain isolated in `Film/V11/Library/artec_hand`. Colour and texture contents are unverified. No model import, external texture request, transfer or redistribution took place.
