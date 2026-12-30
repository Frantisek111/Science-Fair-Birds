# Observer hand and desktop intake

Verified the clean isolated Windows Science-Fair-Birds checkout at `7df6b58d4b128cb9644811534f48efca8cb4d5ea` on `indy/video/frantisek111`. Used indy-team-rules, indy-vault and verify-and-stop. Only this report goes into Git. No rendering, installs or edits to the source assets.

## Hand coordinates

Blender 5.1.2 ran in background factory mode offline with automatic execution disabled. Appended only `Hand  - Realistic` from `Film/V11/Library/human_base_meshes/human_base_meshes_bundle.blend`. The original right hand has palm toward +Y, thumb toward +X and fingers extending toward -Z. All positions are local XYZ millimetres before display translation, subdivision or posing. IDs are zero-based. All 831 vertex positions and 1,649 edge pairs matched the [earlier CC0 inspection](HAND-INTAKE.md) exactly. The 820 faces, thumb extremum 341 and index knuckle midpoint also agree.

### Nail orientation

These are dorsal surface candidates on continuous skin. The cage has no nail labels. Normals are outward unit vectors read from the base mesh. Thumb vertices 36, 39 and 41 form a connected distal-to-proximal line. The thumb nail faces strongly toward +X with a -Y component. Recompute normals after mirroring or posing.

| Site | ID | XYZ | Normal |
|---|---:|---|---|
| Thumb distal | 36 | 93.8,22.2,-107.3 | .908,-.410,.088 |
| Thumb centre | 39 | 89.3,22,-101 | .756,-.467,.458 |
| Thumb proximal | 41 | 86,21.7,-95.1 | .840,-.404,.362 |
| Index | 31 | 52.8,5.4,-178.9 | .041,-.909,-.416 |
| Middle | 18 | 17.7,6,-192.9 | -.093,-.903,-.420 |
| Ring | 9 | -13.1,11.9,-182.3 | -.132,-.882,-.452 |
| Little | 5 | -50.7,14,-155.8 | -.286,-.902,-.322 |

### Starting pivots

All joints are estimates. Finger MCP values are midpoints of opposing vertices. The PIP and DIP estimates use section centres at levels 8 and 5 near the bends. The thumb uses levels 9 and 6 for MCP and IP, with the tentative CMC from the earlier inspection. Individual finger CMCs are indistinct in the shared palm. Test the subdivided pad under load before fixing contact.

| Digit | Basis | MCP | PIP or thumb IP | DIP |
|---|---|---|---|---|
| Thumb | CMC 24,9,-22 | 57.9,16.5,-61.9 | 73,22.1,-82.2 | n/a |
| Index | 645 + 346 | 31.93,-0.22,-88.07 | 44.6,-1.2,-141.6 | 51,6.9,-166.6 |
| Middle | 767 + 352 | 9.54,-1.63,-84.40 | 14.5,-3.2,-148.8 | 17.2,7.5,-179.2 |
| Ring | 355 + 379 | -12.03,2.33,-85.37 | -13.5,2.3,-145.3 | -13.1,12.5,-170.1 |
| Little | 361 + 373 | -31.09,9.18,-82.41 | -41,9.4,-120.9 | -48.3,15.8,-145.3 |

### Wrist, palm and webs

Horizontal sections interpolate cage edges. Centres here are bounding-box midpoints. The thumb separates by Z = -75. The palm breadth at -85 reproduces the earlier 86.11 mm to rounding.

| Z | Section | Edge crossings | Centre XY | Full width and depth |
|---:|---|---:|---|---|
| 0 | Wrist | 22 | -0.03,0.35 | 59.67,43.26 |
| -40 | Palm with thumb root | 33 | 10.7,8.3 | 94.9,49.9 |
| -65 | Palm with thumb | 41 | 16.4,6.5 | 112.8,44.7 |
| -75 | Palm | 32 | 3.2,3.3 | 87.5,38.5 |
| -85 | Palm | 30 | 2,2.5 | 86.1,37.6 |
| -100 | Palm | 30 | 0.8,1.2 | 88.7,34.4 |
| -115 | Index through ring | 22 | 13.3,-2 | 69.8,24.3 |
| -115 | Little | 10 | -38.7,8.4 | 18.9,16.8 |

A sweep from negative toward positive Z tracked the first vertex connecting tip components along cage edges. These are web landmarks, distinct from joint centres.

| Web | ID | XYZ |
|---|---:|---|
| Thumb and index side | 386 | 49.8,12.4,-72 |
| Index and middle | 563 | 21.2,5.5,-120.4 |
| Middle and ring | 735 | -1.9,-0.4,-122.6 |
| Ring and little | 108 | -26.9,7.2,-111.4 |

### Tip sections

Breadth-first search (BFS) counts edges from each tip. In thumb, index, middle, ring and little order the first levels with a vertex equally close or closer to another tip are 13, 11, 11, 10 and 10. Strictly closer starts at 14, 11, 11, 11 and 11. Stop thumb fitting sooner because the shell expands into the palm at 10. Beyond the listed levels use the palm anchors to prevent weights crossing webs.

Equal-level vertices are staggered. A half-level cut even isolated a small extra loop by the thumbnail. For each nonzero row below, a plane through the BFS mean uses the vector between adjacent level means as its normal. Interpolate crossed edges, connect them through each face, check degree two and take the closed contour nearest the BFS mean. N counts shell vertices and K counts contour crossings. Centres are arithmetic means and half-spans are half the XYZ ranges. Spacing follows topology, typically 7–10 mm, with tighter samples around tips. The zero row is the extremum.

| Tip | Level | N | BFS centre | BFS half-span | K | Ring centre | Ring half-span |
|---:|---:|---:|---|---|---:|---|---|
| 341 | 0 | 1 | 86.3,21.1,-112.7 | 0,0,0 | - | - | - |
| 341 | 3 | 9 | 83.5,23.8,-103.5 | 11,10.4,6.8 | 12 | 84.5,25.1,-103.4 | 7.9,9.2,2.7 |
| 341 | 4 | 11 | 81.3,23.8,-97.5 | 13.1,10.9,9 | 14 | 81,23.9,-97.7 | 7.8,10,4.1 |
| 341 | 5 | 10 | 77,23.4,-90.6 | 13.4,11,10.5 | 10 | 74.7,22.8,-92.2 | 8,10,5.5 |
| 341 | 6 | 9 | 72,22.1,-82.9 | 14.2,11.5,11.1 | 10 | 73,22.1,-82.2 | 8,9.7,6 |
| 341 | 7 | 8 | 66,19.8,-74.2 | 11.8,11.2,7.1 | 8 | 66.2,19.7,-74.1 | 8,9.4,6 |
| 341 | 8 | 8 | 61.9,17.8,-68 | 11.5,11.6,6.2 | 10 | 63.2,17.5,-67.1 | 8.4,10,6.8 |
| 341 | 9 | 8 | 57.4,15.7,-62.8 | 11.3,13.5,9 | 11 | 57.9,16.5,-61.9 | 8.7,11.8,10.8 |
| 233 | 0 | 1 | 53.9,12.6,-189.3 | 0,0,0 | - | - | - |
| 233 | 3 | 10 | 53.4,11.1,-180.9 | 7.4,6.2,4.1 | 10 | 53.5,11.5,-180.7 | 7.6,5.6,1.6 |
| 233 | 4 | 10 | 52.5,9.1,-175.4 | 8.4,8.2,6.2 | 12 | 52.5,9.5,-175.3 | 8.3,6.2,2.3 |
| 233 | 5 | 8 | 50.9,6.8,-166.6 | 8.7,9.4,8.3 | 8 | 51,6.9,-166.6 | 8.6,6.9,2.6 |
| 233 | 6 | 8 | 49,3.6,-157.6 | 9.2,9.6,8.7 | 10 | 49,4.2,-157.4 | 8.6,7.4,3 |
| 233 | 7 | 8 | 47.1,1.1,-149.2 | 10.1,9.2,8.1 | 10 | 47.2,1.3,-149.1 | 9.2,8.2,3.1 |
| 233 | 8 | 8 | 45,-0.7,-141.4 | 10.4,9.7,8.3 | 10 | 44.6,-1.2,-141.6 | 9.7,9.3,3 |
| 233 | 9 | 8 | 42.8,-1.4,-133.6 | 10.6,9.9,9 | 10 | 41.8,-1.5,-133.9 | 9.9,9.9,2.9 |
| 233 | 10 | 8 | 40.4,-1.5,-125.7 | 10.9,10.2,9.5 | 10 | 40.1,-1.8,-125.8 | 9.6,10.1,4 |
| 212 | 0 | 1 | 18.3,13.8,-204.7 | 0,0,0 | - | - | - |
| 212 | 3 | 10 | 18.1,12.6,-195.6 | 7.6,7,4.1 | 10 | 18.2,13,-195.5 | 7.7,6.2,1.6 |
| 212 | 4 | 10 | 17.8,10.2,-189.5 | 8.4,8.3,6.7 | 12 | 17.8,11.2,-189.2 | 8.4,6.6,2.1 |
| 212 | 5 | 8 | 17.1,7.4,-179.3 | 8.4,9.5,9.4 | 8 | 17.2,7.5,-179.2 | 8.5,7,2.2 |
| 212 | 6 | 8 | 16.1,3.5,-168.6 | 8.7,9.8,10.1 | 10 | 16.2,4.2,-168.4 | 8.7,7.8,2.6 |
| 212 | 7 | 8 | 15,0.5,-158.4 | 9.6,9.4,9.3 | 10 | 15.2,0.5,-158.4 | 9.3,8.5,2.2 |
| 212 | 8 | 8 | 14,-1.4,-148.7 | 9.7,10,10.3 | 10 | 14.5,-3.2,-148.8 | 9.7,10,1.6 |
| 212 | 9 | 8 | 13.1,-2.1,-138.3 | 9.5,10.4,11.2 | 10 | 12.7,-2.2,-138.4 | 9.6,10.4,0.9 |
| 212 | 10 | 8 | 12.3,-2.3,-128.2 | 9.7,9.8,10.9 | 10 | 12.2,-2.7,-128.3 | 9.5,9.9,1.1 |
| 49 | 0 | 1 | -11.5,20.6,-193.8 | 0,0,0 | - | - | - |
| 49 | 3 | 10 | -12,19.1,-184.4 | 6.9,7,4.2 | 10 | -12,19.5,-184.2 | 6.9,6,2.1 |
| 49 | 4 | 10 | -12.5,16.3,-178.5 | 7.6,8.9,5.9 | 12 | -12.6,16.9,-178.3 | 7.4,5.8,2.5 |
| 49 | 5 | 8 | -12.9,13,-169.9 | 7.8,9.9,6.8 | 10 | -13.1,12.5,-170.1 | 7.8,6.2,2.7 |
| 49 | 6 | 8 | -13.4,8.8,-161.6 | 7.8,10.2,6.9 | 10 | -13.2,9.3,-161.4 | 7.8,6.8,3.2 |
| 49 | 7 | 8 | -13.6,5.3,-153.5 | 8.2,10.3,6.5 | 10 | -13.6,5.5,-153.4 | 8,7.4,2.8 |
| 49 | 8 | 8 | -13.4,2.6,-145.2 | 8.4,9.7,8.4 | 8 | -13.5,2.3,-145.3 | 8.5,8.6,1.9 |
| 49 | 9 | 8 | -12.9,1.2,-135.4 | 8.6,9.7,11.1 | 10 | -13.3,2.1,-135.3 | 8.8,9.6,1 |
| 225 | 0 | 1 | -53.3,20.6,-165.7 | 0,0,0 | - | - | - |
| 225 | 3 | 10 | -50.6,19.1,-158 | 6.1,5.6,4.5 | 10 | -50.7,19.5,-157.9 | 6.2,4.9,1.9 |
| 225 | 4 | 10 | -49.7,17.4,-153.3 | 6.7,6.7,6.3 | 11 | -49.7,18.2,-153 | 6.8,5.4,2 |
| 225 | 5 | 8 | -48.2,15.8,-145.4 | 7.1,7.6,7.8 | 8 | -48.3,15.8,-145.3 | 7,6.2,2.2 |
| 225 | 6 | 8 | -46.2,13.2,-137 | 7.9,7.8,8.7 | 10 | -46.3,12.9,-137.1 | 7,6.5,2.6 |
| 225 | 7 | 8 | -43.8,10.9,-128.6 | 8.4,7.9,9 | 10 | -43.8,10.7,-128.7 | 7.5,7.4,2.9 |
| 225 | 8 | 8 | -41.2,9.5,-120.8 | 8.6,8.2,8.9 | 10 | -41,9.4,-120.9 | 7.9,8.1,2.8 |
| 225 | 9 | 8 | -38.4,8.6,-113.6 | 9.1,8.4,8.9 | 10 | -38.3,8.4,-113.7 | 7.8,8.3,4 |

## Desktop wood

[Wood Table 001](https://polyhaven.com/a/wood_table_001) by Dimitrios Savva (photography) and Rico Cilliers (processing), [Poly Haven CC0](https://polyhaven.com/license). Use a 1.5 m repeat and **V along the desk length**. Mean absolute grayscale differences along U and V were 9.580 and 2.273 at 1024 square, 10.500 and 2.535 at 2048 square. The stronger change across U places the long grain along V. Use sRGB for diffuse and Non-Color for the OpenGL normal and roughness.

Used the [file API](https://api.polyhaven.com/files/wood_table_001) with the [winter intake](WINTER-INTAKE.md) user agent and HTTPS checks. All three decoded RGB JPEGs matched publisher MD5 values and byte counts. Private logs and metadata are in `Film/V11/Library/WinterChecks/wood-manifest.jsonl` and `wood-verified.json`. Paths below start at `Film/V11/Library/wood_table_001/`.

| File | Pixels | Bytes | SHA-256 |
|---|---|---:|---|
| `wood_table_001_diff_8k.jpg` | 8192 x 8192 | 12207870 | `7fa6be01bec1e394e714ad28c9de9f16d69cf83f27955abc7144e91e92de6de7` |
| `wood_table_001_nor_gl_4k.jpg` | 4096 x 4096 | 2326816 | `fc9f1d2600e7686504b36d805b79bd785a327b752a3e7943a41e7d6e9bdfe399` |
| `wood_table_001_rough_4k.jpg` | 4096 x 4096 | 3630403 | `1349d61fee3ccc6f6b4bfe5f49ebf4803c1d88bd4ba2c6e2fd3a40da84a459af` |
