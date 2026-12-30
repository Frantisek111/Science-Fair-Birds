# Clearance W01 | Windows measurements

**The upper bill crosses the kernel at all four pickup samples. No wing–tail triangle overlaps were detected at the six inspected poses.** All ten private projects saved and reopened. All exits were zero. Selected frames, measurements, review flags and traces agreed on 22 samples at 19 distinct frames.

## Folded wing

The apparent overlap in [Back411 and Back719](BIRD-W06.md) does not produce a measured transverse intersection. The six wing studies cover 2,736 blade pairs. Of 1,351 overlapping XZ boxes, 861 separate along Y and 490 require detailed triangle tests. All 490 return empty hit lists. There are no core, rim, barb, distal or grazing pairs to locate. The tested IDs are tabulated below with N and F denoting near and far rectrices. The probe records closest distal coordinates only for intersections. It does not measure minimum positive wing-tip separation. The visible opening beside the tail remains a separate silhouette question.

## Landing and obstacle interpretation

Near pad clearance reaches zero at 682. The far pad trails by 1.850 mm there, then 0.925 mm at 683 and seats at 684. Both stay on the nominal cylinder through 719. Each planted pad returns 16 rail triangle pairs, three straddling both planes and 13 unresolved or grazing. At 683 the nearest near-pad vertex is 14 on rail triangle 3072. The sampled interval is 0–0.000503 mm. The analytical cylinder encloses the faceted rail and has zero signed pad gap. Treat these as crown contacts within the 0.005 mm tolerance. The tables retain the raw straddle counts. They do not measure penetration depth.

The near central claw at 689 and all eight claws at 701, 710 and 719 have zero lower bounds to the rail. No talon triangle crosses it. The complete digit cylinder minima remain positive, as small as 0.00385 mm. Positive lower bounds separate the feet from fixed and moving ice. No wing or tail surface crossing with the cabinet or rail was found at the measured approach and landing pictures. At 701 the overlapping boxes require 17 detailed checks. Near primaries 03–09 and far 02–09 approach cheek frost. Far 07 and 08 approach the rail.

For the tables, N and F denote near and far, I the hallux and II–IV the forward digits. Each full digit includes the nail. Talon subsets start at the last scute edge. Signed cylinder distances use the complete triangulated part against a 6 mm radius. Mesh intervals allow 0.0005 mm at each end. The upper end uses a sampled vertex, the lower end subtracts an incident edge length to bound each triangle. A zero lower bound alone cannot prove contact. Prefixes v and t indicate the sampled source vertex and target loop triangle. Bracketed pairs list zero-based source and target triangles.

## Pickup requires review

The kernel is on the wire plane within 0.000001 mm through 835. Transfer influence goes from 0 to 1 at 834. At 836 the low point is 0.33664 mm above the deck. Each of the four poses returns 105 transverse culmen / kernel triangle pairs, including [28556,104]. The tiny nearest-sample distance does not bound penetration depth. The mandible returns no triangle hits and a conservative interval from zero to at most 0.05109 mm. Two-sided support remains unverified. Inspect the upper intersection before changing the transfer timing.

## Camera interpretation

The tightest regular gate edge is the top of the culmen at 836, 18.95 px. The smallest measured foot margin is 101.30 px below the near hallux at 689. Far P 07 limits the top at 501 and 608 with 220.52 and 244.83 px. Both eyes and the bill fit at 1068. These are native projection margins with depth of field disabled. They cannot establish visibility through the head or feeder. The foot macro covers digits only, excluding upper shanks and wing tips. Launch and flight use the selected eye, bill, wing and tail meshes. The pickup camera is a 100 mm inspection angle. Repeated frames in the margin table list the ordinary check first and the wing-tail check second.

The grip, obstacle and framing fields at 701 and 710 match exactly between the two runs. Grip and obstacle tables include those poses once. In the obstacle table each detailed pair ends with the number of hit groups. A positive box gap is a conservative lower bound.

## Windows evidence

Clean isolated Science-Fair-Birds on Win32NT, branch `indy/video/frantisek111` at `d1583f90dd65d8cf7811f69a128b247f7b488cf8`. Private Film/V11/Library present. Blender 5.1.2, RTX 4060 Laptop GPU on driver 617.14. Free / total MiB at preflight were 8261 / 32454 RAM, 8813 / 58433 commit and 5910 / 8188 GPU. Free disk 85,494,226,944 bytes. One fresh background process per command. The guard stops below 1024 MiB RAM or free commit or above 8100 MiB GPU use. Samples may miss transient peaks.

Used [CLEARANCE.md](CLEARANCE.md) with factory startup, scripts disabled and Python exit code 1 on error. Folders are under `Film/V11/Tests/`. Each holds clearance.blend, summary.json and poses.jsonl. Matching logs and memory CSVs sit alongside. No rendering, camera gate sweep or intervening shutter samples.

```powershell
& $blender @options --out Tests/Clearance683A --only landing --frames 683
& $blender @options --out Tests/ClearanceLandA --only landing --frames 681 682 684 689 701 710
& $blender @options --out Tests/ClearanceAirA --only flight
& $blender @options --out Tests/ClearanceLaunchA --only launch
& $blender @options --out Tests/ClearanceFeedA --only pickup
& $blender @options --out Tests/ClearanceViewA --only capture
& $blender @options --out Tests/WingTail411A --wing-tail --only portrait --frames 411
& $blender @options --out Tests/WingTail480A --wing-tail --only launch --frames 480
& $blender @options --out Tests/WingTailRestA --wing-tail --only landing --frames 701 710 719
& $blender @options --out Tests/WingTail1068A --wing-tail --only capture --frames 1068
```

The wing check compares 38 long feathers to 12 rectrices. XZ overlap is a side-view box test in the thorax frame. X points toward the bill, Y toward the far wing and Z toward the back. A lateral gap over 0.001 mm excludes a pair. The rest undergo evaluated triangle checks. Transverse wing-tail hits require both planes straddled by over 0.0001 mm and a shared segment longer than 0.0001 mm. Core includes webs and shafts. Distal means within 30 mm of the authored wing tip. For the other contact probes the across count uses the plane straddle alone. Grazing and enclosure can escape classification. None of these poses establishes continuous clearance.

## Run receipts

|Folder|Measured frames|Study / wall s|Min RAM MiB|Free commit start / minimum MiB|Peak GPU MiB|
|---|---|---|---|---|---|
|Clearance683A|683|60.948 / 66.5|7073|8798 / 7618|2047|
|ClearanceLandA|681, 682, 684, 689, 701, 710|73.559 / 77.39|6836|8851 / 6976|2047|
|ClearanceAirA|574, 608|56.999 / 61.05|6980|8784 / 7546|2047|
|ClearanceLaunchA|489, 501|57.504 / 61.67|6437|8826 / 6893|2055|
|ClearanceFeedA|833, 834, 835, 836|55.548 / 59.94|6303|8539 / 6977|2047|
|ClearanceViewA|1068|54.404 / 58.83|6241|8478 / 7132|2047|
|WingTail411A|411|57.437 / 61.61|6290|8378 / 7167|2047|
|WingTail480A|480|58.905 / 63.78|6273|8475 / 7168|2047|
|WingTailRestA|701, 710, 719|66.715 / 71.98|6410|8426 / 6749|2047|
|WingTail1068A|1068|58.602 / 63.44|6770|8635 / 7336|2047|

## SHA-256 receipts

|Folder|Summary|Project|Trace|
|---|---|---|---|
|Clearance683A|40c9a9b0105fc50320fd18a4b2c8b0644e9d5b856dd8a466114b636ab44107e1|ccb246e8f22bb3c7c17c4ea0486796fb5809daac35685e253b177c153255f4b8|edf789a41fa5723df6fa680b2b4c009c2a9443feebfb09cec9322ef4b2f04e4a|
|ClearanceLandA|25865d8c678f90dace0b1672ccd722cb3cd43015c1c45df0c07ac6c335e1066b|b35053eda9c073b0d8d3dae2f48b2ad7e502b0b211920a24e6cb5f0dc24b40a9|866507a8ac6f1b982b8ba00fa2ebc6a63663c7921e35a0dd7854bd8d53dc3e4e|
|ClearanceAirA|25cea5c34d479fe8abd117d3897c5355b775b03dd3e723e37e8ad4496836c6ef|8ef5b660c48f32f61d960d10f5ef7a6383ffb01f78945b28c49a819b69c2dd4d|a2c20603b4dc6c85d1a3f9ab97464a73bbc432183c86c16ee19b569e2360703d|
|ClearanceLaunchA|8dbf63b60ffcfad97268523d6023cbbf6dac3baf976c26f716476f444d44b7c1|1b56992dcb361dd3ab76655f87b3c39657b35389a3647d36fa7aa81b499c2332|380cac61a3eca5bcedb65d12bf022413af6c127f4f6a1a873b609feda18979ba|
|ClearanceFeedA|8b58586fa5b8d2f6d572499842948b37849e4aac484e85e9748c7aa3593f3985|b180d92bbfaa795244fce5f3d244209597136b4201c69100160cdb7f3aa154a4|9e19b9e4c701001a490a13c6bf3ca8223e8537a3db5d9c22cc8617745ac17fe1|
|ClearanceViewA|e97d029171537a210aba26c80a04d3a050a0bdb6ce2adcba920ef87f0d217bfd|9a13a25922cf2963418e11e60705aa29bb0ab925fe4695301a3cf49dace9989e|dd846b9649f45d6ee169c54cc8d04c0bdaaeddf915d7fe5685dc28186d9615d2|
|WingTail411A|e7e4463d2ae9dd5ceeb70322d25125e4a4f7393081c7cbd249191fa9264e7cfb|44a0918c30914de39f8d6ce0e854cef90f43747066b42e2492046151293ad498|99937d616305485c8aed7dfb7154274d3b986f4b72b9c44f9d30a52762ed9cf5|
|WingTail480A|a2409ad51c95ea1025223a8c2b70c6023ba08b8b18a0440070e9d81881099e87|75e801bfce26a20a143c8d06ccef2e4a604dc661c506760b48af55181ce733fb|59af77a0789c00ca72de1af421d57ea9ae2e297b617233f30748bf3585f213f9|
|WingTailRestA|d34a4971513a19dc64f3347fd0cfa8564058cad1c37cfdd6355f0a2cd5d6d056|a16ab2afdf7df7d24c8dc2192c90c2e5ab636d70f45752acdb193be2e307de0f|7b516d52a7e024d1c6e39dac0b91ebf536104e96e41d7247c3355cce465b7de6|
|WingTail1068A|ba865a3fe56a2d25aea713bd84caa310a9e5efe7542ebc2ac154c42503f51e70|5d7fd7eb39579aeeaff0360e4457b4b05bdbb13bf831d2c56338a51f45ad63bb|4b672c4f46b2958dcc887a0ebedb91a73ba7407c0c0a8861dd7e129aa3978d99|

MapV2 SHA-256 `069eaec998af055800aa009fdccdf756a9bd85e87686df45e08ac009b47fa3d3`. Source dictionary SHA-256 `8ce819894a9e124a83370781f2fe24523cd728d2d45f28df4b8ffd959d0e7823` using compact sorted JSON. All 51 source hashes and all three linked map records matched across the runs.

## Wing against tail

|Frame|Pairs|XZ overlap|Separated in Y|Tested|Triangle pairs|Across|Core across|Distal 30|Core distal 30|
|---|---|---|---|---|---|---|---|---|---|
|411|456|320|179|141|0|0|0|0|0|
|480|456|240|135|105|0|0|0|0|0|
|701|456|234|234|0|0|0|0|0|0|
|710|456|5|5|0|0|0|0|0|0|
|719|456|244|136|108|0|0|0|0|0|
|1068|456|308|172|136|0|0|0|0|0|

## Blade pairs sent to triangle tests

|Frame|Wing|Rectrices tested|
|---|---|---|
|411|Near / P 01|N5, N6|
|411|Near / P 02|N3, N4, N5, N6|
|411|Near / P 03|N3, N4, N5, N6|
|411|Near / P 04|N3, N4, N5, N6|
|411|Near / P 05|N2, N3, N4, N5, N6|
|411|Near / P 06|N2, N3, N4, N5, N6|
|411|Near / P 07|N3, N4, N5, N6|
|411|Near / P 08|N3, N4, N5, N6|
|411|Near / P 09|N4, N5, N6|
|411|Near / S 01|N3, N4, N5, N6|
|411|Near / S 02|N3, N4, N5, N6|
|411|Near / S 03|N3, N4, N5, N6|
|411|Near / S 04|N3, N4, N5|
|411|Far / P 01|F2, F3, F4, F5, F6|
|411|Far / P 02|F2, F3, F4, F5, F6|
|411|Far / P 03|F1, F2, F3, F4, F5, F6|
|411|Far / P 04|N1, F1, F2, F3, F4, F5, F6|
|411|Far / P 05|N1, N2, F1, F2, F3, F4, F5, F6|
|411|Far / P 06|N1, N2, F1, F2, F3, F4, F5, F6|
|411|Far / P 07|N1, N2, F1, F2, F3, F4, F5, F6|
|411|Far / P 08|N1, F1, F2, F3, F4, F5, F6|
|411|Far / P 09|F2, F3, F4, F5, F6|
|411|Far / S 01|F1, F2, F3, F4, F5, F6|
|411|Far / S 02|N1, F1, F2, F3, F4, F5, F6|
|411|Far / S 03|N1, F1, F2, F3, F4, F5, F6|
|411|Far / S 04|N1, F1, F2, F3, F4, F6|
|411|Far / S 05|F1, F2, F3|
|411|Far / S 06|F1, F2, F3|
|480|Near / P 01|N2, N3, N4, N5, N6|
|480|Near / P 02|N2, N3, N4, N5, N6|
|480|Near / P 03|N1, N2, N3, N4, N5, N6|
|480|Near / P 04|N1, N2, N3, N4, N5, N6, F1|
|480|Near / P 05|N1, N2, N3, N4, N5, N6, F1|
|480|Near / P 06|N1, N2, N3, N4, N5, F1|
|480|Near / P 07|N1, N2, N3, N4, N5, F1|
|480|Near / P 08|N1, N2, N3, N4, N5, F1|
|480|Near / P 09|N2, N3, N4, N5|
|480|Near / S 01|N1, N2, N3, N4, N5, N6|
|480|Near / S 02|N1, N2, N3, N4, N5, F1|
|480|Far / P 01|F4, F5, F6|
|480|Far / P 02|F4, F5, F6|
|480|Far / P 03|F3, F4, F5, F6|
|480|Far / P 04|F2, F3, F4, F5, F6|
|480|Far / P 05|N1, F2, F3, F4, F5, F6|
|480|Far / P 06|N1, F2, F3, F4, F5, F6|
|480|Far / P 07|F2, F3, F4, F6|
|480|Far / P 08|F2, F3, F6|
|480|Far / S 01|F3, F4, F5, F6|
|480|Far / S 02|F3, F4, F6|
|719|Near / P 01|N3, N4, N5, N6|
|719|Near / P 02|N3, N4, N5, N6|
|719|Near / P 03|N3, N4, N5, N6|
|719|Near / P 04|N2, N3, N4, N5, N6|
|719|Near / P 05|N1, N2, N3, N4, N5, N6, F1|
|719|Near / P 06|N1, N2, N3, N4, N5, N6, F1|
|719|Near / P 07|N1, N2, N3, N4, N5|
|719|Near / P 08|N2, N3, N4, N5|
|719|Near / P 09|N3, N4, N5|
|719|Near / S 01|N3, N4, N5, N6|
|719|Near / S 02|N2, N3, N4, N5|
|719|Far / P 01|F3, F4, F5, F6|
|719|Far / P 02|F2, F3, F4, F5, F6|
|719|Far / P 03|F2, F3, F4, F5, F6|
|719|Far / P 04|N1, F1, F2, F3, F4, F5, F6|
|719|Far / P 05|N1, F1, F2, F3, F4, F5, F6|
|719|Far / P 06|N1, F1, F2, F3, F4, F5, F6|
|719|Far / P 07|N1, F1, F2, F3, F4, F6|
|719|Far / P 08|N1, F1, F2, F3, F4, F6|
|719|Far / P 09|F3|
|719|Far / S 01|F2, F3, F4, F5, F6|
|719|Far / S 02|F2, F3, F4, F6|
|1068|Near / P 01|N2, N3, N4, N5, N6|
|1068|Near / P 02|N1, N2, N3, N4, N5, N6|
|1068|Near / P 03|N1, N2, N3, N4, N5, N6|
|1068|Near / P 04|N1, N2, N3, N4, N5, N6, F1|
|1068|Near / P 05|N1, N2, N3, N4, N5, N6, F1, F2|
|1068|Near / P 06|N1, N2, N3, N4, N5, N6, F1, F2|
|1068|Near / P 07|N1, N2, N3, N4, N5, N6, F1|
|1068|Near / P 08|N1, N2, N3, N4, N5, N6, F1|
|1068|Near / P 09|N1, N2, N3, N4, N5, N6|
|1068|Near / S 01|N1, N2, N3, N4, N5, N6, F1|
|1068|Near / S 02|N1, N2, N3, N4, N5, N6, F1|
|1068|Near / S 03|N1, N2, N3, N4, N5, N6, F1|
|1068|Near / S 04|N1, N2, N3, N4, N5, F1|
|1068|Far / P 01|F4, F5, F6|
|1068|Far / P 02|F4, F5, F6|
|1068|Far / P 03|F4, F5, F6|
|1068|Far / P 04|F3, F4, F5, F6|
|1068|Far / P 05|F2, F3, F4, F5, F6|
|1068|Far / P 06|F2, F3, F4, F5, F6|
|1068|Far / P 07|F2, F3, F4, F5, F6|
|1068|Far / P 08|F3, F4, F5, F6|
|1068|Far / P 09|F4, F5, F6|
|1068|Far / S 01|F4, F5, F6|
|1068|Far / S 02|F3, F4, F5, F6|
|1068|Far / S 03|F3, F4, F5, F6|
|1068|Far / S 04|F3|
|1068|Far / S 05|F3|
|1068|Far / S 06|F3|

## Frame margins at 3840 ? 1608

|Frame|Camera mm|Group|Left / top / right / bottom px|Limiting meshes in order|Depth clips|
|---|---|---|---|---|---|
|411|148.0|Near / Iris and cornea|2274.18 / 626.62 / 1391.58 / 844.97|Near / Iris and cornea, Near / Iris and cornea, Near / Iris and cornea, Near / Iris and cornea|0|
|411|148.0|Far / Iris and cornea|2576.97 / 523.57 / 1132.19 / 952.26|Far / Iris and cornea, Far / Iris and cornea, Far / Iris and cornea, Far / Iris and cornea|0|
|411|148.0|bill|2643.58 / 669.31 / 756.79 / 778.34|Culmen, Culmen, Culmen, Mandible / Gape|0|
|480|108.0|Near / Iris and cornea|1856.56 / 772.42 / 1956.02 / 813.76|Near / Iris and cornea, Near / Iris and cornea, Near / Iris and cornea, Near / Iris and cornea|0|
|480|108.0|Far / Iris and cornea|1934.95 / 747.42 / 1887.40 / 838.56|Far / Iris and cornea, Far / Iris and cornea, Far / Iris and cornea, Far / Iris and cornea|0|
|480|108.0|bill|1922.69 / 780.00 / 1853.14 / 800.29|Culmen, Culmen, Culmen, Mandible / Gape|0|
|480|108.0|Near|1471.03 / 778.21 / 2039.68 / 690.90|Near / P 07, Near / Mantle over scapula, Near / Leading coverts, Near / Wrist / Marginals|0|
|480|108.0|Far|1510.26 / 758.90 / 1947.18 / 720.77|Far / P 07, Far / Mantle over scapula, Far / Mantle over scapula, Far / P 01|0|
|480|108.0|Tail|1321.13 / 884.01 / 2182.25 / 676.32|Near / Rectrix 3, Far / Rectrix 4, Far / Rectrix 6, Near / Rectrix 6|0|
|489|108.0|Near / Iris and cornea|1852.73 / 805.07 / 1959.84 / 781.13|Near / Iris and cornea, Near / Iris and cornea, Near / Iris and cornea, Near / Iris and cornea|0|
|489|108.0|Far / Iris and cornea|1931.15 / 781.45 / 1891.06 / 804.22|Far / Iris and cornea, Far / Iris and cornea, Far / Iris and cornea, Far / Iris and cornea|0|
|489|108.0|bill|1915.45 / 819.01 / 1861.33 / 753.02|Mandible / Gape, Culmen, Culmen, Mandible / Gape|0|
|489|108.0|Near|1399.52 / 640.72 / 2058.17 / 708.69|Near / P 07, Near / P 08, Near / Mantle over scapula, Near / Mantle over scapula|0|
|489|108.0|Far|1567.65 / 572.36 / 1941.62 / 753.01|Far / P 05, Far / P 08, Far / Leading coverts, Far / Mantle over scapula|0|
|489|108.0|Tail|1260.01 / 801.64 / 2210.73 / 722.78|Near / Rectrix 6, Far / Rectrix 6, Far / Rectrix 6, Near / Rectrix 6|0|
|501|108.0|Near / Iris and cornea|1878.94 / 787.14 / 1933.44 / 798.95|Near / Iris and cornea, Near / Iris and cornea, Near / Iris and cornea, Near / Iris and cornea|0|
|501|108.0|Far / Iris and cornea|1957.86 / 764.45 / 1864.35 / 821.33|Far / Iris and cornea, Far / Iris and cornea, Far / Iris and cornea, Far / Iris and cornea|0|
|501|108.0|bill|1944.53 / 797.62 / 1831.04 / 781.59|Mandible / Gape, Culmen, Culmen, Mandible / Gape|0|
|501|108.0|Near|1408.53 / 353.89 / 2025.08 / 708.61|Near / P 04, Near / P 07, Near / Mantle over scapula, Near / Mantle over scapula|0|
|501|108.0|Far|1654.68 / 220.52 / 1807.10 / 743.03|Far / S 07, Far / P 07, Far / P 09, Far / Mantle over scapula|0|
|501|108.0|Tail|1311.72 / 883.65 / 2169.89 / 654.85|Near / Rectrix 6, Far / Rectrix 5, Far / Rectrix 6, Near / Rectrix 6|0|
|574|108.0|Near / Iris and cornea|2114.52 / 848.19 / 1696.09 / 736.42|Near / Iris and cornea, Near / Iris and cornea, Near / Iris and cornea, Near / Iris and cornea|0|
|574|108.0|Far / Iris and cornea|2189.79 / 838.18 / 1630.14 / 746.27|Far / Iris and cornea, Far / Iris and cornea, Far / Iris and cornea, Far / Iris and cornea|0|
|574|108.0|bill|2178.99 / 868.78 / 1591.42 / 706.09|Mandible / Gape, Culmen, Culmen, Mandible / Gape|0|
|574|108.0|Near|1665.58 / 347.62 / 1804.34 / 662.15|Near / S 01, Near / P 07, Near / Mantle over scapula, Near / Mantle over scapula|0|
|574|108.0|Far|1883.74 / 320.67 / 1455.78 / 680.10|Far / S 07, Far / P 07, Far / P 09, Far / Mantle over scapula|0|
|574|108.0|Tail|1472.37 / 849.63 / 1984.11 / 676.22|Near / Rectrix 6, Far / Rectrix 3, Far / Rectrix 6, Near / Rectrix 6|0|
|608|108.0|Near / Iris and cornea|2233.22 / 824.67 / 1576.53 / 759.79|Near / Iris and cornea, Near / Iris and cornea, Near / Iris and cornea, Near / Iris and cornea|0|
|608|108.0|Far / Iris and cornea|2271.24 / 809.43 / 1543.37 / 774.83|Far / Iris and cornea, Far / Iris and cornea, Far / Iris and cornea, Far / Iris and cornea|0|
|608|108.0|bill|2290.39 / 838.48 / 1471.70 / 739.89|Mandible / Gape, Culmen, Culmen, Mandible / Gape|0|
|608|108.0|Near|1750.52 / 305.91 / 1685.02 / 651.41|Near / S 03, Near / P 07, Near / Mantle over scapula, Near / Mantle over scapula|0|
|608|108.0|Far|1847.77 / 244.83 / 1573.54 / 676.13|Far / S 04, Far / P 07, Far / P 09, Far / Mantle over scapula|0|
|608|108.0|Tail|1516.92 / 979.23 / 1919.76 / 506.28|Near / Rectrix 3, Far / Rectrix 1, Far / Rectrix 6, Near / Rectrix 6|0|
|681|100.0|Near / Plantar pad and tarsus digits|1585.09 / 747.55 / 1015.29 / 304.53|Near / I / Hallux, Near / II / Medial, Near / IV / Lateral, Near / I / Hallux|0|
|681|100.0|Far / Plantar pad and tarsus digits|940.16 / 594.32 / 1813.03 / 502.78|Far / I / Hallux, Far / IV / Lateral, Far / II / Medial, Far / I / Hallux|0|
|682|100.0|Near / Plantar pad and tarsus digits|1621.85 / 800.19 / 980.29 / 249.61|Near / I / Hallux, Near / II / Medial, Near / IV / Lateral, Near / I / Hallux|0|
|682|100.0|Far / Plantar pad and tarsus digits|974.72 / 644.01 / 1782.72 / 449.38|Far / I / Hallux, Far / IV / Lateral, Far / II / Medial, Far / I / Hallux|0|
|683|100.0|Near / Plantar pad and tarsus digits|1635.82 / 804.40 / 977.19 / 230.00|Near / I / Hallux, Near / II / Medial, Near / IV / Lateral, Near / I / Hallux|0|
|683|100.0|Far / Plantar pad and tarsus digits|972.03 / 698.15 / 1782.88 / 391.65|Far / I / Hallux, Far / IV / Lateral, Far / II / Medial, Far / I / Hallux|0|
|684|100.0|Near / Plantar pad and tarsus digits|1673.17 / 795.86 / 974.12 / 182.08|Near / I / Hallux, Near / II / Medial, Near / IV / Lateral, Near / III / Central|0|
|684|100.0|Far / Plantar pad and tarsus digits|969.38 / 740.25 / 1783.03 / 346.54|Far / I / Hallux, Far / IV / Lateral, Far / II / Medial, Far / I / Hallux|0|
|689|100.0|Near / Plantar pad and tarsus digits|1828.19 / 799.58 / 1143.65 / 101.30|Near / I / Hallux, Near / II / Medial, Near / IV / Lateral, Near / I / Hallux|0|
|689|100.0|Far / Plantar pad and tarsus digits|1115.46 / 746.79 / 1921.03 / 193.52|Far / I / Hallux, Far / IV / Lateral, Far / II / Medial, Far / I / Hallux|0|
|701|108.0|Near / Iris and cornea|2248.17 / 820.13 / 1562.17 / 764.40|Near / Iris and cornea, Near / Iris and cornea, Near / Iris and cornea, Near / Iris and cornea|0|
|701|108.0|Far / Iris and cornea|2271.40 / 798.92 / 1541.79 / 785.46|Far / Iris and cornea, Far / Iris and cornea, Far / Iris and cornea, Far / Iris and cornea|0|
|701|108.0|bill|2299.98 / 830.73 / 1461.68 / 747.78|Mandible / Gape, Culmen, Culmen, Mandible / Gape|0|
|701|108.0|Near|1746.78 / 835.54 / 1664.71 / 419.21|Near / P 05, Near / Mantle over scapula, Near / Mantle over scapula, Near / P 08|0|
|701|108.0|Far|1828.24 / 816.99 / 1641.94 / 541.89|Far / S 07, Far / Mantle over scapula, Far / Leading coverts, Far / P 08|0|
|701|108.0|Tail|1544.59 / 992.96 / 1911.21 / 440.66|Near / Rectrix 3, Far / Rectrix 1, Far / Rectrix 1, Near / Rectrix 6|0|
|701|108.0|Near / Iris and cornea|2248.17 / 820.13 / 1562.17 / 764.40|Near / Iris and cornea, Near / Iris and cornea, Near / Iris and cornea, Near / Iris and cornea|0|
|701|108.0|Far / Iris and cornea|2271.40 / 798.92 / 1541.79 / 785.46|Far / Iris and cornea, Far / Iris and cornea, Far / Iris and cornea, Far / Iris and cornea|0|
|701|108.0|bill|2299.98 / 830.73 / 1461.68 / 747.78|Mandible / Gape, Culmen, Culmen, Mandible / Gape|0|
|701|108.0|Near|1746.78 / 835.54 / 1664.71 / 419.21|Near / P 05, Near / Mantle over scapula, Near / Mantle over scapula, Near / P 08|0|
|701|108.0|Far|1828.24 / 816.99 / 1641.94 / 541.89|Far / S 07, Far / Mantle over scapula, Far / Leading coverts, Far / P 08|0|
|701|108.0|Tail|1544.59 / 992.96 / 1911.21 / 440.66|Near / Rectrix 3, Far / Rectrix 1, Far / Rectrix 1, Near / Rectrix 6|0|
|710|108.0|Near / Iris and cornea|2241.28 / 806.46 / 1569.11 / 777.89|Near / Iris and cornea, Near / Iris and cornea, Near / Iris and cornea, Near / Iris and cornea|0|
|710|108.0|Far / Iris and cornea|2264.86 / 787.47 / 1548.45 / 796.91|Far / Iris and cornea, Far / Iris and cornea, Far / Iris and cornea, Far / Iris and cornea|0|
|710|108.0|bill|2295.57 / 813.92 / 1465.79 / 765.95|Culmen, Culmen, Culmen, Mandible / Gape|0|
|710|108.0|Near|1700.30 / 834.13 / 1665.66 / 610.12|Near / P 07, Near / Mantle over scapula, Near / Mantle over scapula, Near / P 01|0|
|710|108.0|Far|1726.91 / 816.08 / 1646.55 / 639.74|Far / P 07, Far / Mantle over scapula, Far / Mantle over scapula, Far / P 01|0|
|710|108.0|Tail|1521.00 / 999.26 / 1908.70 / 526.32|Near / Rectrix 3, Far / Rectrix 1, Far / Rectrix 1, Near / Rectrix 6|0|
|710|108.0|Near / Iris and cornea|2241.28 / 806.46 / 1569.11 / 777.89|Near / Iris and cornea, Near / Iris and cornea, Near / Iris and cornea, Near / Iris and cornea|0|
|710|108.0|Far / Iris and cornea|2264.86 / 787.47 / 1548.45 / 796.91|Far / Iris and cornea, Far / Iris and cornea, Far / Iris and cornea, Far / Iris and cornea|0|
|710|108.0|bill|2295.57 / 813.92 / 1465.79 / 765.95|Culmen, Culmen, Culmen, Mandible / Gape|0|
|710|108.0|Near|1700.30 / 834.13 / 1665.66 / 610.12|Near / P 07, Near / Mantle over scapula, Near / Mantle over scapula, Near / P 01|0|
|710|108.0|Far|1726.91 / 816.08 / 1646.55 / 639.74|Far / P 07, Far / Mantle over scapula, Far / Mantle over scapula, Far / P 01|0|
|710|108.0|Tail|1521.00 / 999.26 / 1908.70 / 526.32|Near / Rectrix 3, Far / Rectrix 1, Far / Rectrix 1, Near / Rectrix 6|0|
|719|108.0|Near / Iris and cornea|2216.26 / 837.61 / 1593.57 / 747.32|Near / Iris and cornea, Near / Iris and cornea, Near / Iris and cornea, Near / Iris and cornea|0|
|719|108.0|Far / Iris and cornea|2283.38 / 804.27 / 1535.09 / 780.01|Far / Iris and cornea, Far / Iris and cornea, Far / Iris and cornea, Far / Iris and cornea|0|
|719|108.0|bill|2280.93 / 846.54 / 1485.76 / 726.92|Mandible / Gape, Culmen, Culmen, Mandible / Gape|0|
|719|108.0|Near|1714.36 / 834.60 / 1666.54 / 601.78|Near / P 07, Near / Mantle over scapula, Near / Mantle over scapula, Near / P 01|0|
|719|108.0|Far|1724.66 / 815.24 / 1645.85 / 619.14|Far / P 07, Far / Mantle over scapula, Far / Mantle over scapula, Far / P 01|0|
|719|108.0|Tail|1519.89 / 997.28 / 1909.00 / 539.52|Near / Rectrix 3, Far / Rectrix 1, Far / Rectrix 1, Near / Rectrix 6|0|
|833|100.0|kernel|1795.08 / 707.81 / 1766.79 / 681.78|Pickup · kernel, Pickup · kernel, Pickup · kernel, Pickup · kernel|0|
|833|100.0|bill|1727.25 / 39.11 / 1777.55 / 805.14|Mandible / Gape, Culmen, Culmen, Mandible / Gape|0|
|834|100.0|kernel|1795.08 / 707.81 / 1766.79 / 681.78|Pickup · kernel, Pickup · kernel, Pickup · kernel, Pickup · kernel|0|
|834|100.0|bill|1727.25 / 39.11 / 1777.55 / 805.14|Mandible / Gape, Culmen, Culmen, Mandible / Gape|0|
|835|100.0|kernel|1795.08 / 707.81 / 1766.79 / 681.78|Pickup · kernel, Pickup · kernel, Pickup · kernel, Pickup · kernel|0|
|835|100.0|bill|1727.25 / 39.11 / 1777.55 / 805.14|Mandible / Gape, Culmen, Culmen, Mandible / Gape|0|
|836|100.0|kernel|1802.35 / 688.28 / 1759.37 / 701.71|Pickup · kernel, Pickup · kernel, Pickup · kernel, Pickup · kernel|0|
|836|100.0|bill|1727.29 / 18.95 / 1773.28 / 823.41|Mandible / Gape, Culmen, Culmen, Mandible / Gape|0|
|1068|13.0|Near / Iris and cornea|1807.85 / 485.39 / 1972.37 / 1055.82|Near / Iris and cornea, Near / Iris and cornea, Near / Iris and cornea, Near / Iris and cornea|0|
|1068|13.0|Far / Iris and cornea|2144.76 / 537.66 / 1661.98 / 1007.69|Far / Iris and cornea, Far / Iris and cornea, Far / Iris and cornea, Far / Iris and cornea|0|
|1068|13.0|bill|1993.94 / 550.63 / 1718.27 / 975.50|Mandible / Gape, Culmen, Culmen, Mandible / Gape|0|
|1068|13.0|Near / Iris and cornea|1807.85 / 485.39 / 1972.37 / 1055.82|Near / Iris and cornea, Near / Iris and cornea, Near / Iris and cornea, Near / Iris and cornea|0|
|1068|13.0|Far / Iris and cornea|2144.76 / 537.66 / 1661.98 / 1007.69|Far / Iris and cornea, Far / Iris and cornea, Far / Iris and cornea, Far / Iris and cornea|0|
|1068|13.0|bill|1993.94 / 550.63 / 1718.27 / 975.50|Mandible / Gape, Culmen, Culmen, Mandible / Gape|0|

## Wing and tail obstacle boxes

|Frame|Group|Obstacle|Box minimum mm|Nearest box pair|Detailed tests and hits|
|---|---|---|---|---|---|
|574|Near|rail|390.41191|Near / Mantle over scapula vs Landing rail|-|
|574|Near|cabinet|383.38837|Near / Mantle over scapula vs Cheek frost|-|
|574|Far|rail|388.41333|Far / Mantle over scapula vs Landing rail|-|
|574|Far|cabinet|378.51071|Far / P 09 vs Left dowel cheek|-|
|574|Tail|rail|429.23008|Far / Rectrix 1 vs Landing rail|-|
|574|Tail|cabinet|422.13205|Far / Rectrix 6 vs Left dowel cheek|-|
|608|Near|rail|178.11027|Near / Mantle over scapula vs Landing rail|-|
|608|Near|cabinet|168.25150|Near / Mantle over scapula vs Cheek frost|-|
|608|Far|rail|177.25832|Far / Mantle over scapula vs Landing rail|-|
|608|Far|cabinet|167.38563|Far / Mantle over scapula vs Cheek frost|-|
|608|Tail|rail|200.91476|Far / Rectrix 4 vs Landing rail|-|
|608|Tail|cabinet|193.73226|Far / Rectrix 4 vs Cheek frost|-|
|681|Near|rail|35.57785|Near / Mantle over scapula vs Landing rail|-|
|681|Near|cabinet|21.18346|Near / Mantle over scapula vs Cheek frost|-|
|681|Far|rail|35.66883|Far / Mantle over scapula vs Landing rail|-|
|681|Far|cabinet|21.27445|Far / Mantle over scapula vs Cheek frost|-|
|681|Tail|rail|29.33008|Near / Rectrix 6 vs Landing rail|-|
|681|Tail|cabinet|27.54620|Near / Rectrix 6 vs Cheek frost|-|
|682|Near|rail|34.62913|Near / Mantle over scapula vs Landing rail|-|
|682|Near|cabinet|20.23475|Near / Mantle over scapula vs Cheek frost|-|
|682|Far|rail|34.72019|Far / Mantle over scapula vs Landing rail|-|
|682|Far|cabinet|20.32580|Far / Mantle over scapula vs Cheek frost|-|
|682|Tail|rail|28.59472|Near / Rectrix 6 vs Landing rail|-|
|682|Tail|cabinet|26.81084|Near / Rectrix 6 vs Cheek frost|-|
|683|Near|rail|34.30778|Near / Mantle over scapula vs Landing rail|-|
|683|Near|cabinet|19.91339|Near / Mantle over scapula vs Cheek frost|-|
|683|Far|rail|34.46551|Far / Mantle over scapula vs Landing rail|-|
|683|Far|cabinet|20.07112|Far / Mantle over scapula vs Cheek frost|-|
|683|Tail|rail|28.56415|Near / Rectrix 6 vs Landing rail|-|
|683|Tail|cabinet|26.78027|Near / Rectrix 6 vs Cheek frost|-|
|684|Near|rail|33.48014|Near / Mantle over scapula vs Landing rail|-|
|684|Near|cabinet|19.08575|Near / Mantle over scapula vs Cheek frost|-|
|684|Far|rail|33.81092|Far / Mantle over scapula vs Landing rail|-|
|684|Far|cabinet|19.41654|Far / Mantle over scapula vs Cheek frost|-|
|684|Tail|rail|28.47564|Near / Rectrix 6 vs Landing rail|-|
|684|Tail|cabinet|26.69177|Near / Rectrix 6 vs Cheek frost|-|
|689|Near|rail|28.67601|Near / Mantle over scapula vs Landing rail|-|
|689|Near|cabinet|14.28162|Near / Mantle over scapula vs Cheek frost|-|
|689|Far|rail|30.11348|Far / Mantle over scapula vs Landing rail|-|
|689|Far|cabinet|15.71910|Far / Mantle over scapula vs Cheek frost|-|
|689|Tail|rail|27.62809|Near / Rectrix 6 vs Landing rail|-|
|689|Tail|cabinet|25.84421|Near / Rectrix 6 vs Cheek frost|-|
|701|Near|rail|4.73303|Near / P 08 vs Landing rail|-|
|701|Near|cabinet|0.00000|Near / P 03 vs Cheek frost|Near / P 03 vs Cheek frost 0, Near / P 04 vs Cheek frost 0, Near / P 05 vs Cheek frost 0, Near / P 06 vs Cheek frost 0, Near / P 07 vs Cheek frost 0, Near / P 08 vs Cheek frost 0, Near / P 09 vs Cheek frost 0|
|701|Far|rail|0.00000|Far / P 07 vs Landing rail|Far / P 07 vs Landing rail 0, Far / P 08 vs Landing rail 0|
|701|Far|cabinet|0.00000|Far / P 02 vs Cheek frost|Far / P 02 vs Cheek frost 0, Far / P 03 vs Cheek frost 0, Far / P 04 vs Cheek frost 0, Far / P 05 vs Cheek frost 0, Far / P 06 vs Cheek frost 0, Far / P 07 vs Cheek frost 0, Far / P 08 vs Cheek frost 0, Far / P 09 vs Cheek frost 0|
|701|Tail|rail|26.57374|Near / Rectrix 1 vs Landing rail|-|
|701|Tail|cabinet|24.78986|Near / Rectrix 1 vs Cheek frost|-|
|710|Near|rail|25.74530|Near / P 01 vs Landing rail|-|
|710|Near|cabinet|11.35091|Near / P 01 vs Cheek frost|-|
|710|Far|rail|26.28214|Far / P 01 vs Landing rail|-|
|710|Far|cabinet|11.88776|Far / P 01 vs Cheek frost|-|
|710|Tail|rail|28.38119|Far / Rectrix 4 vs Landing rail|-|
|710|Tail|cabinet|23.71697|Near / Rectrix 1 vs Cheek frost|-|
|719|Near|rail|23.53404|Near / P 01 vs Landing rail|-|
|719|Near|cabinet|9.13966|Near / P 01 vs Cheek frost|-|
|719|Far|rail|23.49576|Far / P 01 vs Landing rail|-|
|719|Far|cabinet|9.10137|Far / P 01 vs Cheek frost|-|
|719|Tail|rail|28.88425|Far / Rectrix 5 vs Landing rail|-|
|719|Tail|cabinet|23.50387|Far / Rectrix 1 vs Cheek frost|-|

## Bill and kernel

|Frame|Influence|Deck gap mm|Jaw|Interval mm|Nearest sample|Pairs / across|Crossing / touch|
|---|---|---|---|---|---|---|---|
|833|0.0|0.00000|Culmen|0.00000 to 0.00061|Pickup · kernel v14424 t105|105 / 105|[28556, 104] / –|
|833|0.0|0.00000|Mandible / Gape|0.00000 to 0.05108|Pickup · kernel v14420 t356|0 / 0|-|
|834|1.0|0.00000|Culmen|0.00000 to 0.00061|Pickup · kernel v14424 t105|105 / 105|[28556, 104] / –|
|834|1.0|0.00000|Mandible / Gape|0.00000 to 0.05108|Pickup · kernel v14420 t356|0 / 0|-|
|835|1.0|0.00000|Culmen|0.00000 to 0.00061|Pickup · kernel v14424 t105|105 / 105|[28556, 104] / –|
|835|1.0|0.00000|Mandible / Gape|0.00000 to 0.05108|Pickup · kernel v14420 t356|0 / 0|-|
|836|1.0|0.33664|Culmen|0.00000 to 0.00061|Pickup · kernel v14424 t105|105 / 105|[28556, 104] / –|
|836|1.0|0.33664|Mandible / Gape|0.00000 to 0.05109|Pickup · kernel v14420 t341|0 / 0|-|

## Landing distances in mm

|Frame|Near pad|Far pad|Minimum digit cylinder|Fixed ice minimum lower|Moving ice minimum lower|Minimum talon lower to rail / fixed / moving|
|---|---|---|---|---|---|---|
|681|0.96964|2.81833|0.91904|6.94380|7.68018|2.34673 / 8.49700 / 8.79778|
|682|0.00000|1.85000|0.13255|6.91459|7.41996|2.55802 / 7.75982 / 8.15617|
|683|0.00000|0.92500|0.13255|6.90664|7.35814|2.55802 / 7.51487 / 8.02270|
|684|0.00000|0.00000|0.12138|6.88725|7.29641|2.27341 / 7.36513 / 7.98607|
|689|0.00000|0.00000|0.00385|6.50559|7.03551|0.00000 / 6.84935 / 7.61622|
|701|0.00000|0.00000|0.00385|6.49661|7.50417|0.00000 / 6.83455 / 7.83943|
|710|0.00000|0.00000|0.00385|6.49661|8.11070|0.00000 / 6.83455 / 8.32716|
|719|0.00000|0.00000|0.00385|6.49661|8.11070|0.00000 / 6.83455 / 8.32716|

## Grip witnesses

|Frame|Part|Cylinder|Rail|Fixed|Moving|Talon rail|Talon fixed|Talon moving|
|---|---|---|---|---|---|---|---|---|
|681|Npad|0.96964|0.37668 to 0.97058|6.94380 to 7.15432|7.68018 to 7.89069|-|-|-|
|681|NI|1.29636|1.05530 to 1.29774|7.19265 to 7.31264|7.70004 to 7.81632|4.32767 to 4.40072|8.82634 to 8.89775|8.98561 to 9.06343|
|681|NII|0.91904|0.79723 to 0.91955|7.17200 to 7.74699|7.91879 to 8.49541|2.34673 to 2.41174|11.10866 to 11.15164|12.05238 to 12.09377|
|681|NIII|0.93192|0.80619 to 0.93324|8.07921 to 8.74980|9.06842 to 9.49365|3.28129 to 3.33828|13.48691 to 13.56865|15.54297 to 15.58250|
|681|NIV|0.92502|0.79901 to 0.92625|7.59888 to 7.95876|9.55311 to 10.10677|2.61238 to 2.66603|9.51601 to 9.56026|13.47476 to 13.52391|
|681|Fpad|2.81833|2.22048 to 2.81908|8.09739 to 8.30197|9.33306 to 9.54624|-|-|-|
|681|FI|3.05634|2.90481 to 3.05718|7.86889 to 7.99094|8.45082 to 8.56728|5.10363 to 5.17200|8.49700 to 8.57651|8.79778 to 8.87680|
|681|FII|2.73995|2.62669 to 2.74062|8.88881 to 9.33393|10.11542 to 10.55403|3.46230 to 3.52186|11.83013 to 11.89543|13.35731 to 13.40425|
|681|FIII|2.74198|2.62283 to 2.74336|9.16764 to 9.75015|10.39228 to 11.02735|4.03732 to 4.10883|14.60464 to 14.64370|15.80018 to 15.84364|
|681|FIV|2.74020|2.62009 to 2.74141|8.20728 to 8.78942|9.50818 to 10.09155|3.62251 to 3.69711|11.31201 to 11.36196|12.70544 to 12.75676|
|682|Npad|0.00000|0.00000 to 0.00050|6.95669 to 7.16291|7.68503 to 7.89095|-|-|-|
|682|NI|0.16393|0.02860 to 0.16511|6.91459 to 7.03728|7.41996 to 7.52338|3.34645 to 3.41426|8.54738 to 8.60566|8.69898 to 8.76334|
|682|NII|0.13255|0.00433 to 0.13305|7.31181 to 7.86823|8.04313 to 8.60315|2.55802 to 2.61333|11.88581 to 11.92613|12.77170 to 12.81188|
|682|NIII|0.18653|0.00000 to 0.18762|8.04053 to 8.84923|9.18872 to 9.57819|3.75277 to 3.80285|14.16006 to 14.23537|16.28821 to 16.32556|
|682|NIV|0.14727|0.01781 to 0.14858|7.62354 to 7.96904|9.57742 to 10.06402|2.91030 to 2.95621|10.28780 to 10.32824|14.12988 to 14.17625|
|682|Fpad|1.85000|1.24563 to 1.85050|7.90576 to 8.12052|9.16563 to 9.38039|-|-|-|
|682|FI|1.94890|1.81931 to 1.94964|7.21552 to 7.34193|7.78934 to 7.91070|4.00164 to 4.06584|7.75982 to 7.84388|8.15617 to 8.23414|
|682|FII|1.93402|1.81484 to 1.93482|8.65484 to 9.15621|9.87194 to 10.36887|3.45247 to 3.50406|12.37505 to 12.43840|13.81107 to 13.85408|
|682|FIII|1.97187|1.84474 to 1.97257|9.02763 to 9.67877|10.32433 to 10.96504|4.28585 to 4.34837|15.27238 to 15.30563|16.42272 to 16.46042|
|682|FIV|1.94320|1.81697 to 1.94453|8.12017 to 8.70310|9.41258 to 10.01677|3.69390 to 3.76081|11.98736 to 12.03379|13.32101 to 13.36884|
|683|Npad|0.00000|0.00000 to 0.00050|6.95669 to 7.16291|7.72781 to 7.93554|-|-|-|
|683|NI|0.15677|0.02829 to 0.15787|6.90664 to 7.02922|7.35814 to 7.46324|3.19525 to 3.26374|8.52179 to 8.58040|8.59671 to 8.66105|
|683|NII|0.13255|0.00433 to 0.13305|7.31181 to 7.86823|8.11488 to 8.67201|2.55802 to 2.61333|11.88581 to 11.92613|12.95345 to 12.99354|
|683|NIII|0.16803|0.00000 to 0.17033|8.04184 to 8.84964|9.25272 to 9.64008|3.30854 to 3.36210|14.06814 to 14.14713|16.23868 to 16.27607|
|683|NIV|0.14727|0.01781 to 0.14858|7.62354 to 7.96904|9.67347 to 10.16234|2.91030 to 2.95621|10.28780 to 10.32824|14.33409 to 14.38046|
|683|Fpad|0.92500|0.32065 to 0.92550|7.54146 to 7.74700|8.82223 to 9.03699|-|-|-|
|683|FI|1.05226|0.92251 to 1.05285|7.02015 to 7.12614|7.51972 to 7.64369|3.64358 to 3.70096|7.51487 to 7.59700|8.02270 to 8.09186|
|683|FII|1.03013|0.91036 to 1.03068|8.21230 to 8.73082|9.40190 to 9.91100|2.96989 to 3.01569|12.37487 to 12.43746|13.68111 to 13.72095|
|683|FIII|1.07512|0.94784 to 1.07567|8.68403 to 9.38797|9.96330 to 10.65220|3.98379 to 4.03969|15.36047 to 15.38754|16.46836 to 16.49978|
|683|FIV|1.04174|0.91570 to 1.04326|7.84240 to 8.38914|9.10755 to 9.67976|3.26677 to 3.32790|12.04608 to 12.08734|13.31035 to 13.35565|
|684|Npad|0.00000|0.00000 to 0.00050|6.95669 to 7.16291|7.77871 to 7.98946|-|-|-|
|684|NI|0.13715|0.00952 to 0.13821|6.88725 to 7.01035|7.29641 to 7.40178|2.79089 to 2.86427|8.47358 to 8.53316|8.49235 to 8.55723|
|684|NII|0.12202|0.00000 to 0.12258|7.31188 to 7.86857|8.19514 to 8.74931|2.33067 to 2.38977|11.80000 to 11.84053|13.03524 to 13.07425|
|684|NIII|0.12138|0.00000 to 0.12614|8.04514 to 8.85065|9.32398 to 9.71087|2.27341 to 2.33910|13.93922 to 14.02478|15.93179 to 15.97041|
|684|NIV|0.14727|0.01781 to 0.14858|7.62354 to 7.96904|9.77834 to 10.26944|2.91030 to 2.95621|10.28780 to 10.32824|14.54312 to 14.58946|
|684|Fpad|0.00000|0.00000 to 0.00050|7.22157 to 7.42598|8.47484 to 8.66272|-|-|-|
|684|FI|0.16393|0.03478 to 0.16511|6.89316 to 6.99092|7.33986 to 7.44978|3.36288 to 3.41427|7.36513 to 7.43616|7.98607 to 8.04972|
|684|FII|0.13255|0.01246 to 0.13305|7.84475 to 8.38129|8.99132 to 9.51673|2.55900 to 2.59848|12.43588 to 12.50062|13.60572 to 13.64751|
|684|FIII|0.18653|0.02894 to 0.18762|8.41745 to 9.13480|9.66978 to 10.40252|3.75991 to 3.81028|15.50168 to 15.52268|16.56525 to 16.59071|
|684|FIV|0.14727|0.01731 to 0.15024|7.61364 to 8.14697|8.87894 to 9.41077|2.91393 to 2.96879|12.16763 to 12.20678|13.36332 to 13.40643|
|689|Npad|0.00000|0.00000 to 0.00050|6.95669 to 7.16291|8.17303 to 8.39144|-|-|-|
|689|NI|0.02250|0.00000 to 0.02367|6.85435 to 6.97926|7.36198 to 7.47870|0.31746 to 0.41116|8.39971 to 8.46700|8.53554 to 8.62768|
|689|NII|0.00805|0.00000 to 0.00902|7.31423 to 7.87532|8.70460 to 9.26234|0.07519 to 0.14296|10.83443 to 10.88672|12.86684 to 12.91726|
|689|NIII|0.00385|0.00000 to 0.00468|8.05953 to 8.85602|9.78291 to 10.17730|0.00000 to 0.04399|13.33095 to 13.38876|14.03771 to 14.09436|
|689|NIV|0.02023|0.00000 to 0.02159|7.63404 to 7.98069|10.29444 to 10.93975|0.25758 to 0.33506|9.89643 to 9.94737|12.75592 to 12.82865|
|689|Fpad|0.00000|0.00000 to 0.00050|7.22157 to 7.42598|8.79586 to 8.98813|-|-|-|
|689|FI|0.05480|0.00000 to 0.05610|6.50559 to 6.60371|7.03551 to 7.13635|1.07204 to 1.14939|6.84935 to 6.92220|7.61622 to 7.68015|
|689|FII|0.03838|0.00000 to 0.03966|7.85257 to 8.38482|9.38990 to 9.91875|0.50753 to 0.57215|11.69769 to 11.74839|13.11259 to 13.16715|
|689|FIII|0.01144|0.00000 to 0.01302|8.43431 to 9.13903|10.02678 to 10.77338|0.15015 to 0.23695|13.70271 to 13.77289|14.12209 to 14.18397|
|689|FIV|0.07204|0.00000 to 0.08145|7.61397 to 8.15172|9.29433 to 9.82832|1.27090 to 1.34364|11.60402 to 11.64992|13.50776 to 13.57934|
|701|Npad|0.00000|0.00000 to 0.00050|6.95669 to 7.16291|9.97855 to 10.17360|-|-|-|
|701|NI|0.00387|0.00000 to 0.00455|6.87041 to 6.98966|8.02048 to 8.11984|0.00000 to 0.02726|8.36734 to 8.42524|8.49700 to 8.60015|
|701|NII|0.00390|0.00000 to 0.00451|7.31444 to 7.87582|10.95210 to 11.56233|0.00000 to 0.04212|10.79745 to 10.85000|15.69544 to 15.74893|
|701|NIII|0.00385|0.00000 to 0.00468|8.05953 to 8.85602|11.32496 to 11.76244|0.00000 to 0.04399|13.33095 to 13.38876|14.03578 to 14.09239|
|701|NIV|0.00390|0.00000 to 0.00461|7.63690 to 7.98385|10.42965 to 10.99393|0.00000 to 0.03397|9.83959 to 9.88028|12.40466 to 12.45556|
|701|Fpad|0.00000|0.00000 to 0.00050|7.22157 to 7.42598|9.70132 to 9.91693|-|-|-|
|701|FI|0.00387|0.00000 to 0.00455|6.49661 to 6.59603|7.50417 to 7.60620|0.00000 to 0.02726|6.83455 to 6.92729|7.83943 to 7.93390|
|701|FII|0.00390|0.00000 to 0.00451|7.85865 to 8.38808|11.48385 to 12.00375|0.00000 to 0.04212|11.35592 to 11.40063|15.12251 to 15.17364|
|701|FIII|0.00385|0.00000 to 0.00468|8.43568 to 9.13947|10.91202 to 11.54254|0.00000 to 0.04399|13.61091 to 13.68405|13.94731 to 14.00396|
|701|FIV|0.00390|0.00000 to 0.00461|7.61561 to 8.15991|10.11963 to 10.79506|0.00000 to 0.03397|10.96016 to 11.01845|12.36594 to 12.41769|
|710|Npad|0.00000|0.00000 to 0.00050|6.95669 to 7.16291|9.97855 to 10.17360|-|-|-|
|710|NI|0.00387|0.00000 to 0.00455|6.87041 to 6.98966|8.34021 to 8.42784|0.00000 to 0.02726|8.36734 to 8.42524|8.49700 to 8.60015|
|710|NII|0.00390|0.00000 to 0.00451|7.31444 to 7.87582|12.11756 to 12.57269|0.00000 to 0.04212|10.79745 to 10.85000|16.68156 to 16.76787|
|710|NIII|0.00385|0.00000 to 0.00468|8.05953 to 8.85602|11.44369 to 11.76244|0.00000 to 0.04399|13.33095 to 13.38876|14.03578 to 14.09239|
|710|NIV|0.00390|0.00000 to 0.00461|7.63690 to 7.98385|10.42965 to 10.99393|0.00000 to 0.03397|9.83959 to 9.88028|12.40466 to 12.45556|
|710|Fpad|0.00000|0.00000 to 0.00050|7.22157 to 7.42598|9.70132 to 9.91693|-|-|-|
|710|FI|0.00387|0.00000 to 0.00455|6.49661 to 6.59603|8.11070 to 8.21593|0.00000 to 0.02726|6.83455 to 6.92729|8.32716 to 8.42403|
|710|FII|0.00390|0.00000 to 0.00451|7.85865 to 8.38808|11.86593 to 12.38606|0.00000 to 0.04212|11.35592 to 11.40063|16.58307 to 16.65533|
|710|FIII|0.00385|0.00000 to 0.00468|8.43568 to 9.13947|10.91202 to 11.54254|0.00000 to 0.04399|13.61091 to 13.68405|13.94731 to 14.00396|
|710|FIV|0.00390|0.00000 to 0.00461|7.61561 to 8.15991|10.11963 to 10.79506|0.00000 to 0.03397|10.96016 to 11.01845|12.36594 to 12.41769|
|719|Npad|0.00000|0.00000 to 0.00050|6.95669 to 7.16291|9.97855 to 10.17360|-|-|-|
|719|NI|0.00387|0.00000 to 0.00455|6.87041 to 6.98966|8.34021 to 8.42784|0.00000 to 0.02726|8.36734 to 8.42524|8.49700 to 8.60015|
|719|NII|0.00390|0.00000 to 0.00451|7.31444 to 7.87582|12.11756 to 12.57269|0.00000 to 0.04212|10.79745 to 10.85000|16.68156 to 16.76787|
|719|NIII|0.00385|0.00000 to 0.00468|8.05953 to 8.85602|11.44369 to 11.76244|0.00000 to 0.04399|13.33095 to 13.38876|14.03578 to 14.09239|
|719|NIV|0.00390|0.00000 to 0.00461|7.63690 to 7.98385|10.42965 to 10.99393|0.00000 to 0.03397|9.83959 to 9.88028|12.40466 to 12.45556|
|719|Fpad|0.00000|0.00000 to 0.00050|7.22157 to 7.42598|9.70132 to 9.91693|-|-|-|
|719|FI|0.00387|0.00000 to 0.00455|6.49661 to 6.59603|8.11070 to 8.21593|0.00000 to 0.02726|6.83455 to 6.92729|8.32716 to 8.42403|
|719|FII|0.00390|0.00000 to 0.00451|7.85865 to 8.38808|11.86593 to 12.38606|0.00000 to 0.04212|11.35592 to 11.40063|16.58307 to 16.65533|
|719|FIII|0.00385|0.00000 to 0.00468|8.43568 to 9.13947|10.91202 to 11.54254|0.00000 to 0.04399|13.61091 to 13.68405|13.94731 to 14.00396|
|719|FIV|0.00390|0.00000 to 0.00461|7.61561 to 8.15991|10.11963 to 10.79506|0.00000 to 0.03397|10.96016 to 11.01845|12.36594 to 12.41769|

## Rail contacts and unresolved talon distances

|Frame|Part|Surface|Nearest sample|Pairs / across|Crossing / touch|
|---|---|---|---|---|---|
|682|Npad|rail|Landing rail v14 t3072|16 / 3|[26, 3072] / [28, 3072]|
|683|Npad|rail|Landing rail v14 t3072|16 / 3|[26, 3072] / [28, 3072]|
|684|Npad|rail|Landing rail v14 t3072|16 / 3|[26, 3072] / [28, 3072]|
|684|Fpad|rail|Landing rail v42 t3072|16 / 3|[28, 3075] / [29, 3072]|
|689|Npad|rail|Landing rail v14 t3072|16 / 3|[26, 3072] / [28, 3072]|
|689|NIII|rail talon|Landing rail v8350 t3400|-|-|
|689|Fpad|rail|Landing rail v42 t3072|16 / 3|[28, 3075] / [29, 3072]|
|701|Npad|rail|Landing rail v14 t3072|16 / 3|[26, 3072] / [28, 3072]|
|701|NI|rail talon|Landing rail v7990 t3512|-|-|
|701|NII|rail talon|Landing rail v7910 t3374|-|-|
|701|NIII|rail talon|Landing rail v8350 t3400|-|-|
|701|NIV|rail talon|Landing rail v8230 t3382|-|-|
|701|Fpad|rail|Landing rail v42 t3072|16 / 3|[28, 3075] / [29, 3072]|
|701|FI|rail talon|Landing rail v7990 t3512|-|-|
|701|FII|rail talon|Landing rail v7910 t3374|-|-|
|701|FIII|rail talon|Landing rail v8350 t3400|-|-|
|701|FIV|rail talon|Landing rail v8230 t3382|-|-|
|710|Npad|rail|Landing rail v14 t3072|16 / 3|[26, 3072] / [28, 3072]|
|710|NI|rail talon|Landing rail v7990 t3512|-|-|
|710|NII|rail talon|Landing rail v7910 t3374|-|-|
|710|NIII|rail talon|Landing rail v8350 t3400|-|-|
|710|NIV|rail talon|Landing rail v8230 t3382|-|-|
|710|Fpad|rail|Landing rail v42 t3072|16 / 3|[28, 3075] / [29, 3072]|
|710|FI|rail talon|Landing rail v7990 t3512|-|-|
|710|FII|rail talon|Landing rail v7910 t3374|-|-|
|710|FIII|rail talon|Landing rail v8350 t3400|-|-|
|710|FIV|rail talon|Landing rail v8230 t3382|-|-|
|719|Npad|rail|Landing rail v14 t3072|16 / 3|[26, 3072] / [28, 3072]|
|719|NI|rail talon|Landing rail v7990 t3512|-|-|
|719|NII|rail talon|Landing rail v7910 t3374|-|-|
|719|NIII|rail talon|Landing rail v8350 t3400|-|-|
|719|NIV|rail talon|Landing rail v8230 t3382|-|-|
|719|Fpad|rail|Landing rail v42 t3072|16 / 3|[28, 3075] / [29, 3072]|
|719|FI|rail talon|Landing rail v7990 t3512|-|-|
|719|FII|rail talon|Landing rail v7910 t3374|-|-|
|719|FIII|rail talon|Landing rail v8350 t3400|-|-|
|719|FIV|rail talon|Landing rail v8230 t3382|-|-|
