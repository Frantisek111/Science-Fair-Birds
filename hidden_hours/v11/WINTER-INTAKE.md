# Winter library intake

Verified on the clean Windows Science-Fair-Birds checkout at `11c98cb1fa0da38bee966dd3910a801bac24c957` on `indy/video/frantisek111`. The eight approved assets occupy 867,726,833 bytes across 40 files including the original archives and extracted maps. Paths start at the private `Film/V11/Library/`. Only this inventory goes into Git.

## Sources and checks

[Poly Haven CC0](https://polyhaven.com/license) covers the six assets below. Following the [API guidance](https://polyhaven.com/our-api), the requests used `HiddenHours/1.0 (noncommercial school film; asset inspection)` and `https://api.polyhaven.com/files/{slug}`. All 28 HTTPS downloads matched the published sizes and MD5 values.

- [Bamboo veneer](https://polyhaven.com/a/bamboo_veneer) by Jenelle van Heerden. Align U with each strip. On a 1024 px grayscale sample, mean absolute differences along X and Y were 1.074 and 3.631 respectively. The grain runs predominantly horizontally.
- [Snow field pure sky](https://polyhaven.com/a/snow_field_puresky) by Sergej Majboroda with sky editing by Jarod Guest.
- [Willow bark](https://polyhaven.com/a/bark_willow) photographed by Dimitrios Savva and processed by Dario Barresi. Use the 1 m repeat in [the garden reference](refs/GARDEN.md).
- [Dry branches](https://polyhaven.com/a/dry_branches_medium_01) and [grass](https://polyhaven.com/a/grass_medium_02) by Rico Cilliers.
- [Fir sapling](https://polyhaven.com/a/fir_sapling) modelled by Rico Cilliers with photography by Rob Tuytel.

[Snow014](https://ambientcg.com/view?id=Snow014) and [Snow015](https://ambientcg.com/view?id=Snow015) are [ambientCG CC0](https://docs.ambientcg.com/license/) materials. Both original 2K PNG ZIPs matched the [published byte counts](https://ambientcg.com/api/v2/full_json?id=Snow014,Snow015&include=downloadData,physicalSize). No publisher digest was listed. Checked paths, duplicate names, links, expansion limits and CRC before extracting five named maps from each. The preview, DirectX normal and application files remain in the intact archives. Neither contained a separate notice file.

**Snow scale remains unknown.** Both API records give zero for dimensionX, dimensionY and dimensionZ. Unit scale in the shader files supplies no physical calibration. Treat any repeat or displacement depth as a scene choice. Use sRGB for colour and Non-Color for the other maps including OpenGL normals.

`WinterChecks/verified.json` holds the local file manifest with URLs, licence links, hashes, byte counts and image dimensions. `WinterChecks/manifest.jsonl` records requests and timestamps. The per-asset inspection JSON files retain measurements. Blender 5.1.2 ran offline in background factory mode with auto-execution disabled. It read 35 images and opened the three source projects without saving or rendering. This check covers source data only.

## Sky direction

The 4096 x 2048 EXR contained finite linear RGB values from 0.068999 to 5.708045. Rec.709 luminance ranged from 0.070477 to 4.114686. The brightest pixel by luminance was (2541, 1213), zero-based from bottom left. Its centre at UV (0.620483, 0.592529) gives azimuth -43.374 degrees from +X toward +Y and elevation 16.655 degrees for Blender's unrotated equirectangular mapping. The direction toward this patch is (0.696391, -0.657946, 0.286613). A bright cloud patch alone cannot establish the solar position.

## Plant selection

All three scenes use metric units at scale 1. No linked libraries or evaluated instances appeared. All 17 material images resolve inside the corresponding `textures/` directories. Source image datablock names can end in .png even for JPG and EXR paths. Diffuse and dry diffuse use sRGB. Other material images use Non-Color.

- Collection and material `dry_branches_medium_01` use the diffuse, normal and roughness maps. All three meshes have Weighted Normal enabled in viewport and render. Origins sit partway along Y. The separate `abandoned_hopper_terminal_02` shader tree references a missing `abandoned_hopper_terminal_02_1k.hdr`. It was outside scope and remains absent. Append the named meshes and use the winter sky.
- Under `grass_medium_02`, choose `grass_medium_02_static` for the five plain tufts. The `_geo` counterparts in `grass_medium_02_geometry` match their dimensions and counts. Both sets have no modifiers. Origins sit about 3 to 6 mm above the lowest geometry. Material `grass_medium_02` uses both diffuse variants, alpha, normal and roughness. The separate `grass_medium_02_geometry_nodes` collection and object include a Geometry Nodes demonstration with `grass_medium_02_sphere` and the grass material. Avoid importing the million-triangle demonstration for individual plants.
- Collection `fir_sapling` contains three unmodified meshes. Material `fir_sapling_branches` uses diffuse, displacement, normal and roughness. Material `fir_sapling_twigs` uses diffuse, alpha, mask, normal and roughness.

Viewport evaluation at the saved scene frame. Triples are XYZ in metres. Origins are world positions. Min and max are world-axis bounding box corners relative to each origin before placement. Dimensions come from the evaluated objects. Values are rounded.

| Mesh | Origin | Dimensions | Min offset | Max offset | Triangles |
|---|---|---|---|---|---:|
| `dry_branches_medium_01_a` | -0.41044, 0.05545, 0.12369 | 0.32306, 1.29915, 0.34098 | -0.13700, -0.66478, -0.14022 | 0.18606, 0.63438, 0.20077 | 5933 |
| `dry_branches_medium_01_b` | 0.01735, 0.06261, 0.06085 | 0.15116, 1.03850, 0.14189 | -0.05995, -0.58405, -0.06265 | 0.09122, 0.45446, 0.07924 | 5254 |
| `dry_branches_medium_01_c` | 0.45013, 0.05088, 0.04934 | 0.13057, 0.77713, 0.14326 | -0.06865, -0.37240, -0.05396 | 0.06192, 0.40473, 0.08930 | 5616 |
| `grass_medium_02_a` | 0.00000, 0.00000, 0.00000 | 0.11912, 0.11976, 0.15693 | -0.05557, -0.06319, -0.00284 | 0.06355, 0.05657, 0.15409 | 714 |
| `grass_medium_02_a_geo` | 0.00000, 0.00000, 0.00000 | 0.11912, 0.11976, 0.15693 | -0.05557, -0.06319, -0.00284 | 0.06355, 0.05657, 0.15409 | 714 |
| `grass_medium_02_b` | 0.20594, 0.00000, 0.00000 | 0.17913, 0.19927, 0.17956 | -0.06016, -0.09417, -0.00404 | 0.11896, 0.10509, 0.17553 | 1760 |
| `grass_medium_02_b_geo` | 0.20594, 0.00000, 0.00000 | 0.17913, 0.19927, 0.17956 | -0.06016, -0.09417, -0.00404 | 0.11896, 0.10509, 0.17553 | 1760 |
| `grass_medium_02_c` | 0.48833, 0.00000, 0.00000 | 0.26168, 0.24951, 0.23166 | -0.13893, -0.08858, -0.00551 | 0.12275, 0.16093, 0.22615 | 1215 |
| `grass_medium_02_c_geo` | 0.48833, 0.00000, 0.00000 | 0.26168, 0.24951, 0.23166 | -0.13893, -0.08858, -0.00551 | 0.12275, 0.16093, 0.22615 | 1215 |
| `grass_medium_02_d` | 0.78953, 0.00000, 0.00000 | 0.31738, 0.36193, 0.26038 | -0.18114, -0.20806, -0.00513 | 0.13624, 0.15387, 0.25524 | 2489 |
| `grass_medium_02_d_geo` | 0.78953, 0.00000, 0.00000 | 0.31738, 0.36193, 0.26038 | -0.18114, -0.20806, -0.00513 | 0.13624, 0.15387, 0.25524 | 2489 |
| `grass_medium_02_e` | 1.11278, 0.00000, 0.00000 | 0.35557, 0.43325, 0.40324 | -0.21329, -0.25784, -0.00343 | 0.14228, 0.17540, 0.39980 | 1664 |
| `grass_medium_02_e_geo` | 1.11278, 0.00000, 0.00000 | 0.35557, 0.43325, 0.40324 | -0.21329, -0.25784, -0.00343 | 0.14228, 0.17540, 0.39980 | 1664 |
| `grass_medium_02_geometry_nodes` | 2.77531, 0.00000, 0.00000 | 1.53053, 1.40653, 1.44829 | -0.78144, -0.70573, -0.66306 | 0.74909, 0.70080, 0.78522 | 1028242 |
| `fir_sapling_a` | 0.00000, 0.00000, 0.00000 | 0.86115, 0.82224, 1.30074 | -0.43696, -0.39603, -0.00790 | 0.42419, 0.42621, 1.29284 | 157402 |
| `fir_sapling_b` | 1.00000, 0.00000, 0.00000 | 0.63991, 0.81756, 0.95159 | -0.32576, -0.38718, -0.00001 | 0.31415, 0.43038, 0.95158 | 150876 |
| `fir_sapling_c` | 2.00000, 0.00000, 0.00000 | 0.62219, 0.63401, 0.73570 | -0.31642, -0.31407, -0.00007 | 0.30577, 0.31993, 0.73563 | 124743 |

## Verified files

| Path under `Film/V11/Library/` | Bytes | Pixels | SHA-256 |
|---|---:|---|---|
| `Snow014/Snow014_2K-PNG.zip` | 66630073 | n/a | `5ab8bb9694cc4b312b9992360d2b787e230b6ef347ce18cbf1798fef8cad62c3` |
| `Snow014/Snow014_2K-PNG_AmbientOcclusion.png` | 2005717 | 2048 x 2048 | `3a9a9db1e371f34c165ffb815bf8152d688de0d77f1f9f499aaf0e78eba8110c` |
| `Snow014/Snow014_2K-PNG_Color.png` | 4582143 | 2048 x 2048 | `0ae6dd827e565df0a07b4cd0782217c9511296d9dcd1ef835c4feb68e79a87b0` |
| `Snow014/Snow014_2K-PNG_Displacement.png` | 6358853 | 2048 x 2048 | `ef0cede90c404894c767658f4d4c549395090bec49a40f3fe0e355d638bf1abb` |
| `Snow014/Snow014_2K-PNG_NormalGL.png` | 24591881 | 2048 x 2048 | `eed6a11d5433d3340cb80e6b5c17a7f7f210add7cdeb24e8c511213f6e972086` |
| `Snow014/Snow014_2K-PNG_Roughness.png` | 3071961 | 2048 x 2048 | `2c74148a5998206bf66eff8f3a5223044ed532ae14a2d6608f07afed08cf20be` |
| `Snow015/Snow015_2K-PNG.zip` | 76678065 | n/a | `88a8aefc454ed23d8ad9f8693485658c4fbdfef59fa36ce7b66f08852a30605c` |
| `Snow015/Snow015_2K-PNG_AmbientOcclusion.png` | 3541946 | 2048 x 2048 | `a0a82e912dc403ee36bad41579c71873e4e37eec87212534ee656db8c80be29b` |
| `Snow015/Snow015_2K-PNG_Color.png` | 8929504 | 2048 x 2048 | `fef5a3d0be012c62d1631ed81e1da57b48fa8013dc935bb0ea9a8aca443d51c1` |
| `Snow015/Snow015_2K-PNG_Displacement.png` | 6853014 | 2048 x 2048 | `3770c670827961d7f1679b9dd56fd29f85ae4b61ba1327a6bb1b67e743a9ad9d` |
| `Snow015/Snow015_2K-PNG_NormalGL.png` | 26387582 | 2048 x 2048 | `28a03029172fa593dbee4beae62ecda5f9f759d6b91d92d64165b99ef2ef8ef7` |
| `Snow015/Snow015_2K-PNG_Roughness.png` | 2926958 | 2048 x 2048 | `a4e6723ba697e7f2d202e03fc339a0514f2bc13aa786c2e5d9bfae127d7fa287` |
| `bamboo_veneer/bamboo_veneer_diff_8k.jpg` | 27376620 | 8192 x 8192 | `0b33b0f618088dd67345c812af85762ca470b34aecd0068c74939afec3672c03` |
| `bamboo_veneer/bamboo_veneer_nor_gl_4k.jpg` | 5565054 | 4096 x 4096 | `5a2a229c092095c6e656f87db1ef07d2e08dc445a8c2cb1efff378015c9da96a` |
| `bamboo_veneer/bamboo_veneer_rough_4k.jpg` | 9939482 | 4096 x 4096 | `de7986e4e57e6cc9aca83242ca62ce484a259067adf969c73d263ab6d2404927` |
| `bark_willow/bark_willow_diff_4k.jpg` | 12194768 | 4096 x 4096 | `4052e65d21d5d61806d9839799ede0d37e8aa79cf00dc1c04eb7f577df00aa04` |
| `bark_willow/bark_willow_disp_4k.exr` | 12084289 | 4096 x 4096 | `13520247cd538b34b403429ac528791443413127bfd89acc4e2df0e5ccad94cc` |
| `bark_willow/bark_willow_nor_gl_4k.png` | 94860029 | 4096 x 4096 | `87d29327e12fee05c86169690b9bcd2026d23d27e3844d166bf4f9937600a69f` |
| `bark_willow/bark_willow_rough_4k.png` | 37306459 | 4096 x 4096 | `828b177867dedb7507e9d33c5777056fd2e25bee1f730b4d45e2bd9899629d33` |
| `dry_branches_medium_01/dry_branches_medium_01_4k.blend` | 768122 | n/a | `8bdb61602db6aec2800cd968c74b509f2db07952cba4d4129992d5faa23b6e18` |
| `dry_branches_medium_01/textures/dry_branches_medium_01_diff_4k.jpg` | 10185598 | 4096 x 4096 | `41ae8a25a683a853af95fd64e737040899b1172bf016627b88ea905b9ec9d593` |
| `dry_branches_medium_01/textures/dry_branches_medium_01_nor_gl_4k.exr` | 35384252 | 4096 x 4096 | `d9b66ed2687303d94e526d03b583925b14b85ed0d52c58346f9b134e25a1e8c7` |
| `dry_branches_medium_01/textures/dry_branches_medium_01_rough_4k.exr` | 12602798 | 4096 x 4096 | `990fe8aa2c7dbd2246e7c4a9601f9b938ecbc6b9c11776eca66418eea863c4cb` |
| `fir_sapling/fir_sapling_4k.blend` | 12702793 | n/a | `2cbb1cb5ccb9b3edf4333e5f9e87c6e6b75be799490ff751b04c2650b68ed559` |
| `fir_sapling/textures/fir_sapling_branches_diff_4k.png` | 84656423 | 4096 x 4096 | `e84a9a968aa57e6141a12d4efeeb3415b626ea9035c75670041ddee92513e805` |
| `fir_sapling/textures/fir_sapling_branches_disp_4k.png` | 20359528 | 4096 x 4096 | `208ce751783cfe5d20efb61891aca2f9a74f448c32a793ee76f5078cd3ba0215` |
| `fir_sapling/textures/fir_sapling_branches_nor_gl_4k.png` | 85406582 | 4096 x 4096 | `f141afed2862d8b6675924e28f6e4c40c05f8e659de59af47c846ee7a1ba00ca` |
| `fir_sapling/textures/fir_sapling_branches_rough_4k.png` | 26676728 | 4096 x 4096 | `a3e334322677c495afc1f6a7a17d076934a585bb4b8549efc5a1f9cbbcca1aef` |
| `fir_sapling/textures/fir_sapling_twigs_alpha_4k.png` | 539623 | 4096 x 4096 | `d48956c7f21fa29d62c06a9d78c9668b2d467061939fb6636ce659070fdf883f` |
| `fir_sapling/textures/fir_sapling_twigs_diff_4k.png` | 8133771 | 4096 x 4096 | `692872885f027424016ec57639c8abac048c58b558cc4c0f15bcd468651074a7` |
| `fir_sapling/textures/fir_sapling_twigs_mask_4k.png` | 958241 | 4096 x 4096 | `dca0919f14e4584bfb35a6f385fc32d5292206302c846ea4a9d09bb410afd587` |
| `fir_sapling/textures/fir_sapling_twigs_nor_gl_4k.png` | 10481656 | 4096 x 4096 | `acb81522454af8ba5be9a10fc6c0f29af5e7fc356a99487ee24f56e2533973ba` |
| `fir_sapling/textures/fir_sapling_twigs_rough_4k.png` | 2467411 | 4096 x 4096 | `e43357a11bdb918615ad2db5703d0e54c89ba9118494bc29bcd4affa4eb479f8` |
| `grass_medium_02/grass_medium_02_4k.blend` | 318884 | n/a | `d7b57fc7d77d963d84968d65e1a0f3edeb921b864c94893dcd71154250c22763` |
| `grass_medium_02/textures/grass_medium_02_alpha_4k.png` | 896528 | 4096 x 4096 | `f218f51125b15064ea0bd6064c9aa3439bad127368eca1aeae7f605c89fb8ac8` |
| `grass_medium_02/textures/grass_medium_02_diff_4k.jpg` | 1323661 | 4096 x 4096 | `a74f479fbd87b0b41fe040e2806d3c3118e1680c89f409e6d0bce42979206bf3` |
| `grass_medium_02/textures/grass_medium_02_dry_diff_4k.png` | 45759508 | 4096 x 4096 | `7fa6c6d8049150a224fd86c92c730e61ebcc1110fe89b6035bef129116c70f8d` |
| `grass_medium_02/textures/grass_medium_02_nor_gl_4k.exr` | 1726602 | 4096 x 4096 | `9bd37b64c630b1ca5444d228b475679a362bcd107bf3af4eeb1cbb56b1a4a171` |
| `grass_medium_02/textures/grass_medium_02_rough_4k.exr` | 3396220 | 4096 x 4096 | `4046b7fb753319a8a7c2718294f093abaa49333ff40e9c28b2ebdbdfbbf8822b` |
| `snow_field_puresky/snow_field_puresky_4k.exr` | 71097506 | 4096 x 2048 | `0f60bbdb6a3fcebf34789a15617c66fd85428e614389e89ed82e30797009e6a4` |
