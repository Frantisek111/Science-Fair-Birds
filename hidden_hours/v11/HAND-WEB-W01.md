# Hand web W01 | Windows contact measurements

**The left thumb tip passes through the desk. A separate region at the base of the thumb stretches under load.** Preserve the index targets while revisiting the left thumb path and first web. On the right, inspect the thumb base during retraction. All five inspections completed. Enter alone returned `measured`. The others reproduced warnings and returned `review`.

## Desktop collision and middle finger

Only vertices dominated by left Thumb 3 fall below the tabletop. Vertex 34252 is lowest from 1274 through 1281. It stays essentially fixed in phone coordinates as the phone descends with pinch 1. Its final phone position is (47.14489, −46.23343, −12.14814) mm and wrist position is (93.35502, 57.75300, −57.21143) mm. Lift 1150 and Setdown 1277 agree at (47.14487, −46.23345, −12.14813) mm in phone space with 2.92873 mm of desk clearance. At 1278 the phone still clears the desk by 4.6026 mm but skin has crossed it.

| Picture | Lowest world XYZ mm | Vertices below |
|---|---|---:|
|1278|−157.46100, −95.10772, −2.54554|353|
|1279|−157.21694, −94.39649, −5.67934|803|
|1280|−157.11597, −94.10851, −6.95127|988|
|1281|−157.10022, −94.06402, −7.14814|1013|

Middle 3 turns 29.02987° into 1272 as support falls from 0.7023 to 0.5324. This exceeds the 25° check while skin is still 29.72341 mm above the desk. The same pose on lift at 1160 has the same nearest vertex 15154. The reverse travel passes through 1161 with 15.48345° and then 13.71204° at 1162. By the time the thumb crosses the desk the measured middle steps are zero.

The middle tip is a bone endpoint. A dash indicates no consecutive preceding sample. Dominant labels indicate the highest skin weight. Distances are mm, rotations are degrees.

| Frame | Support / cup | Phone low | Skin low | Vertex and bone | Below | Middle 1 / 2 / 3 step | Middle tip world XYZ |
|---|---|---:|---:|---|---:|---|---|
|1150|0.0000 / 0.0000|10.0769|2.92873|34252 Thumb 3|0|–|-319.0572, -93.7345, 30.8974|
|1160|0.5324 / 0.4112|63.4181|29.72341|15154 Middle 3|0|–|-270.0871, -127.0844, 29.9960|
|1161|0.6281 / 0.5897|67.6721|28.67773|23979 Ring 3|0|2.47914 / 3.6021 / 15.48345|-259.3423, -126.4164, 36.9388|
|1162|0.7023 / 0.7222|71.148|27.6254|5563 Little 3|0|2.58228 / 5.80126 / 13.71204|-249.0733, -125.0164, 45.9239|
|1170|0.9555 / 0.9972|88.139|25.60063|39827 Forearm|0|–|-227.6161, -117.0673, 99.2546|
|1270|0.7973 / 0.8673|76.0658|24.95806|29998 Little 3|0|–|-237.3221, -122.1086, 62.5452|
|1271|0.7023 / 0.7222|71.148|27.6254|5563 Little 3|0|4.1407 / 9.66445 / 16.13507|-249.0733, -125.0164, 45.9239|
|1272|0.5324 / 0.4112|63.4181|29.72341|15154 Middle 3|0|5.02717 / 9.25847 / 29.02987|-270.0871, -127.0844, 29.9960|
|1273|0.2972 / 0.0581|52.8292|30.10929|39914 Middle 3|0|7.51813 / 8.95265 / 12.06362|-292.8788, -119.4424, 30.3476|
|1274|0.0922 / 0.0000|40.5943|33.6401|34252 Thumb 3|0|13.67643 / 18.76906 / 13.6168|-319.6518, -105.2661, 57.1727|
|1275|0.0066 / 0.0000|28.4917|21.35064|34252 Thumb 3|0|0.94796 / 1.30097 / 0.94385|-320.2731, -99.9432, 49.2263|
|1276|0.0000 / 0.0000|18.0745|10.92634|34252 Thumb 3|0|0.0 / 0.0 / 0.0|-319.6274, -96.4122, 38.8950|
|1277|0.0000 / 0.0000|10.0769|2.92873|34252 Thumb 3|0|0.0 / 0.0 / 0.0|-319.0572, -93.7345, 30.8974|
|1278|0.0000 / 0.0000|4.6026|-2.54554|34252 Thumb 3|353|0.0 / 0.0 / 0.0|-318.6368, -91.8909, 25.4232|
|1279|0.0000 / 0.0000|1.4688|-5.67934|34252 Thumb 3|803|0.0 / 0.0 / 0.0|-318.3854, -90.8318, 22.2894|
|1280|0.0000 / 0.0000|0.1969|-6.95127|34252 Thumb 3|988|0.0 / 0.0 / 0.0|-318.2812, -90.4011, 21.0174|
|1281|0.0000 / 0.0000|0.0|-7.14814|34252 Thumb 3|1013|0.0 / 0.0 / 0.0|-318.2649, -90.3344, 20.8205|

## Thumb and index web

At 1214 the original cup gives the **smallest affected area** of the three settings, 112.515 mm² or 18.1% of the sampled neutral area. Half strength gives a slightly lower maximum but adds 72 long edges. The zero control has 371. The midpoint position error is 0.0000186 mm. Under the linear interpolation check 146 edges exceed 1.8 at every strength and the common upper-limit interval is empty. Changing this scalar alone cannot resolve the stretch under the fixed pose. This estimate covers edge extension only.

Each sample uses 1,739 neutral edges and 935 faces with two subdivision levels. Rest area is 620.99333 mm² left and 620.99325 mm² right. Edge lengths exceed 0.1 mm at rest with the first endpoint within 12 mm of the landmark. The area column counts neutral faces touching an edge above 1.8. Each ratio divides the posed value by its neutral value.

| Study / frame | Side | Cup | Edge min / median / p95 / max | Above 1.8 / below 0.5 | Area mm² | Face min / median / p95 / max | Faces below half |
|---|---|---:|---|---|---:|---|---:|
|Tap 1214|L|1|0.91062 / 1.21524 / 1.93742 / 2.31979|160 / 0|112.51464|0.98898 / 1.71537 / 2.12206 / 2.21094|0|
|Tap 1214|L|0|0.94439 / 1.05626 / 2.12149 / 2.33434|371 / 0|268.04461|0.98898 / 1.77943 / 2.20707 / 2.29398|0|
|Tap 1214|L|0.5|0.95203 / 1.12134 / 1.99777 / 2.29112|232 / 0|164.74139|0.98898 / 1.74378 / 2.10602 / 2.20940|0|
|Setdown 1281|L|0|0.93405 / 1.05899 / 2.10626 / 2.29278|381 / 0|278.33526|0.96170 / 1.81844 / 2.23552 / 2.31063|0|
|Lift 1170|L|0.99724|0.91220 / 1.21516 / 1.93412 / 2.31400|157 / 0|110.15724|0.98647 / 1.71366 / 2.11997 / 2.20906|0|
|Enter 1382|R|—|0.54792 / 0.99787 / 1.04357 / 1.11488|0 / 0|0|0.53117 / 0.86322 / 1.06993 / 1.12776|0|
|Relax 1396|R|—|0.46298 / 0.99863 / 1.03705 / 1.10814|0 / 14|0|0.45510 / 0.84429 / 1.06862 / 1.12221|23|

Right Thumb 1 edge 35404–35405 shortens from 0.547919 of rest on Enter to 0.462982 on Relax. Both adjacent faces drop below half. Face 21918 reaches 0.320685 mm² from 0.704653 mm². Nearby face 21917 goes from 0.654130 at rest to 0.347455 on Enter and 0.298664 on Relax. This involves multiple adjoining faces.

## Contacts

All seven tissue samples have zero left self, right self and between-hand crossing pairs. At every Tap strength the right index stays on glass and the left thumb, index and middle gaps are +0.0043, 0 and 0 mm. Thumb lateral error is 0.0416 mm. Left and right nail-to-case clearances are 5.358 and 5.347 mm. At Lift and Setdown the left thumb gaps are +0.0044 and +0.0049 mm with lateral errors 0.0415 and 0.0423 mm, index seated and nail clearance 5.358 mm. Setdown also flags the desk.

Enter has full pressure and key travel with zero pad gap. Palm vertex 11682 at (188.229, −77.291, 12.628) mm clears the deck by 1.128 mm. Right Shift clearance is 1.541 mm. Relax releases pressure, with 6.718 mm deck clearance and a 12.9739 mm Shift hover gap. These analytical checks leave bevel contact, sleeve clearance, appearance and motion between samples unresolved.

## Retained edges

Tap ratios are in full, zero, half order. All other rows use the saved pose. Endpoints are listed in measurement order.

| Study | Vertex pair | Dominant bones | Neutral length mm | Posed / neutral |
|---|---|---|---:|---|
|Tap|6462–36758|Thumb 2|1.000132|1.385686 / 0.944388 / 1.164658|
|Tap|7429–7430|Thumb 1 / Palm|1.213612|0.91114 / 1.002182 / 0.956293|
|Tap|17303–2822|Thumb 1|0.580622|2.241628 / 2.327362 / 2.255836|
|Tap|17305–35419|Thumb 1|0.576693|2.292179 / 2.324371 / 2.279105|
|Tap|17306–35418|Thumb 1|0.575094|2.283859 / 2.334338 / 2.27957|
|Tap|33312–33313|Thumb 2|0.809428|0.953016 / 0.951872 / 0.95244|
|Tap|33315–33316|Thumb 2|0.811222|0.952206 / 0.951866 / 0.952029|
|Tap|35418–35421|Thumb 1|0.593044|2.306875 / 2.32237 / 2.291102|
|Tap|35419–35422|Thumb 1|0.594068|2.319789 / 2.309959 / 2.291116|
|Tap|35420–35423|Thumb 1|0.601148|2.295597 / 2.283566 / 2.266152|
|Tap|35496–35497|Palm|1.217417|0.910621 / 1.00528 / 0.957404|
|Setdown|17305–35419|Thumb 1|0.576693|2.291846|
|Setdown|17306–35418|Thumb 1|0.575094|2.292779|
|Setdown|33315–33316|Thumb 2|0.811222|0.93405|
|Setdown|33318–33319|Thumb 2|0.814972|0.936768|
|Setdown|35418–35421|Thumb 1|0.593044|2.29245|
|Lift|7429–7430|Thumb 1 / Palm|1.213612|0.912806|
|Lift|35418–35421|Thumb 1|0.593044|2.300869|
|Lift|35419–35422|Thumb 1|0.594068|2.314004|
|Lift|35420–35423|Thumb 1|0.601148|2.290148|
|Lift|35496–35497|Palm|1.217417|0.912202|
|Enter|6807–6808|Thumb 2|0.811618|1.114876|
|Enter|16590–33285|Thumb 2|0.789988|1.107859|
|Enter|33326–33329|Thumb 2|0.800135|1.107172|
|Enter|35404–35405|Thumb 1|0.581383|0.547919|
|Enter|35406–35407|Thumb 1|0.563857|0.549023|
|Relax|6807–6808|Thumb 2|0.811618|1.108137|
|Relax|16590–33285|Thumb 2|0.789988|1.099887|
|Relax|33326–33329|Thumb 2|0.800135|1.101804|
|Relax|35404–35405|Thumb 1|0.581383|0.462982|
|Relax|35407–35408|Thumb 1|0.566268|0.463764|

### Coordinates of the most affected edges

Neutral endpoints in mm on the detached, unposed skin follow.

| Edge | First XYZ | Second XYZ |
|---|---|---|
|35419–35422|43.85183, 64.99296, −7.52579|43.58419, 65.39902, −7.18462|
|17306–35418|44.47322, 64.12946, −7.06181|44.20048, 64.47447, −6.69125|
|35404–35405|−45.68179, 61.55791, −5.45995|−45.36164, 61.75559, −5.01674|

Posed coordinates and lengths use mm. Case distance is the smaller of the two endpoint gaps.

| Study and strength | Edge | Length | Case distance | Wrist XYZ | World XYZ | Phone XYZ |
|---|---|---:|---:|---|---|---|
|Tap 1.0|17306–35418|1.313425|18.93941|49.1426, 53.4239, -20.9486 to 48.3535, 54.0684, -20.1197|-174.0178, -169.5180, 131.6049 to -175.1384, -170.2030, 131.5991|19.1767, -84.0459, 23.1092 to 17.9933, -84.3942, 23.5601|
|Tap 0.0|17306–35418|1.342475|22.10374|55.2490, 57.5356, -19.2203 to 54.7842, 58.4521, -18.3565|-173.8319, -168.8121, 139.1314 to -174.9746, -169.3891, 139.5356|19.4322, -77.6303, 27.1037 to 18.2376, -77.5854, 27.7145|
|Tap 0.5|17306–35418|1.310952|20.24196|52.1958, 55.4797, -20.0845 to 51.5688, 56.2602, -19.2381|-173.9248, -169.1651, 135.3682 to -175.0565, -169.7961, 135.5674|19.3045, -80.8381, 25.1065 to 18.1154, -80.9898, 25.6373|
|Tap 1.0|35419–35422|1.378111|18.52109|47.9567, 54.4229, -20.9633 to 47.1595, 55.1465, -20.1031|-175.5087, -169.3638, 131.2075 to -176.7012, -170.0534, 131.2477|17.7087, -84.1806, 22.6284 to 16.4533, -84.4905, 23.1049|
|Tap 0.0|35419–35422|1.372285|21.80076|54.3763, 58.9148, -19.1758 to 53.8898, 59.8789, -18.3291|-175.4400, -168.5387, 139.2012 to -176.6300, -169.0875, 139.6084|17.8594, -77.3137, 26.8008 to 16.6206, -77.2467, 27.3872|
|Tap 0.5|35419–35422|1.361071|19.84224|51.1665, 56.6688, -20.0696 to 50.5247, 57.5127, -19.2161|-175.4744, -168.9512, 135.2043 to -176.6656, -169.5705, 135.4280|17.7840, -80.7471, 24.7146 to 16.5369, -80.8686, 25.2461|
|Setdown|17306–35418|1.318564|22.08292|57.5320, 56.0964, -14.7859 to 56.9671, 57.0805, -14.1143|-181.6366, -124.8023, 32.0829 to -182.7860, -124.6243, 32.7041|20.0875, -74.7777, 27.0829 to 18.9574, -74.5027, 27.7041|
|Lift|35419–35422|1.374665|18.58264|48.1034, 54.4498, -20.7466 to 47.3002, 55.1739, -19.8980|-182.6425, -163.9698, 104.1780 to -183.8134, -164.6780, 104.3095|17.6716, -83.9600, 22.7624 to 16.4187, -84.2616, 23.2411|
|Enter|35404–35405|0.318555|330.19695|-42.9472, 61.7123, 2.5964 to -42.7026, 61.8824, 2.7091|159.3722, -52.8691, 43.7064 to 159.5825, -52.6581, 43.8192|365.9721, -32.0550, 38.7064 to 366.1995, -31.8626, 38.8192|
|Relax|35404–35405|0.26917|341.18615|-41.6406, 62.5294, 1.9799 to -41.4459, 62.6621, 2.1100|171.4249, -68.9894, 47.5576 to 171.5928, -68.8240, 47.6877|376.6127, -49.1403, 42.5576 to 376.7940, -48.9898, 42.6877|

| Study and strength | Edge | Wrist unit direction | Adjacent edge range | Face ID (neutral area mm² × posed ratio) |
|---|---|---|---|---|
|Tap 1.0|17306–35418|-0.6008, 0.4908, 0.6311|0.95205–2.30687|21924 (0.617081 × 2.13102), 21925 (0.594828 × 2.19332)|
|Tap 0.0|17306–35418|-0.3463, 0.6827, 0.6435|0.98369–2.32283|21924 (0.617081 × 2.29398), 21925 (0.594828 × 2.28957)|
|Tap 0.5|17306–35418|-0.4783, 0.5954, 0.6456|0.96732–2.2911|21924 (0.617081 × 2.18143), 21925 (0.594828 × 2.20903)|
|Tap 1.0|35419–35422|-0.5785, 0.5251, 0.6242|0.94387–2.29218|21920 (0.622447 × 2.18636), 21921 (0.608735 × 2.20136)|
|Tap 0.0|35419–35422|-0.3546, 0.7026, 0.6170|0.98328–2.32437|21920 (0.622447 × 2.27745), 21921 (0.608735 × 2.25781)|
|Tap 0.5|35419–35422|-0.4716, 0.6200, 0.6270|0.96289–2.27911|21920 (0.622447 × 2.20663), 21921 (0.608735 × 2.20279)|
|Setdown|17306–35418|-0.4284, 0.7463, 0.5093|1.00864–2.29245|21924 (0.617081 × 2.31063), 21925 (0.594828 × 2.30655)|
|Lift|35419–35422|-0.5843, 0.5268, 0.6173|0.94519–2.28662|21920 (0.622447 × 2.18527), 21921 (0.608735 × 2.19927)|
|Enter|35404–35405|0.7680, 0.5338, 0.3540|0.55437–1.01657|21889 (0.677036 × 0.57288), 21891 (0.630216 × 0.55676)|
|Relax|35404–35405|0.7234, 0.4930, 0.4833|0.47347–1.01507|21889 (0.677036 × 0.49078), 21891 (0.630216 × 0.47718)|

## Windows evidence

Clean isolated Science-Fair-Birds on Win32NT, branch `indy/video/frantisek111`, revision `2552144fb601f6bb90bcc16c72516217236ea9b9`. Private Film/V11/Library present. Blender 5.1.2, RTX 4060 Laptop GPU on driver 617.14. Free / total MiB at preflight were 8282 / 32454 RAM, 8813 / 58433 commit and 5910 / 8188 GPU. Disk free 85,510,733,824 bytes.

Used [HAND-CHECKS.md](HAND-CHECKS.md) with factory startup, automatic scripts disabled and Python exit code 1 on error. Each new process reopened its authenticated [W03](HAND-MOTION-W03.md) study from revision 6fb8711. Tap kept the pose, bones, device and pad compression fixed while varying only the detached cup. No rendering, project save or source changes.

```powershell
& $blender @study --only tap --out Tests/WebTap01
& $blender @study --only setdown --out Tests/WebSetdown01
& $blender @study --only lift --out Tests/WebLift01
& $blender @study --only enter --out Tests/WebEnter01
& $blender @study --only relax --out Tests/WebRelax01
```

All paths below are under `Film/V11/Tests/`. Each output holds summary.json with a sibling log and memory CSV beside the folder. All five exits were zero. Before and after the runs the pinned receipts, original project and trace hashes, logs, memory CSVs, skin and MapV2 matched. Checked the probe digest in all five summaries. Sampled GPU use peaked at 2047 MiB. Guards stop below 1024 MiB RAM or free commit, or above 8100 MiB GPU use. Samples may miss transient peaks.

| Source | Output | Probe / wall s | Minimum free RAM MiB | Free commit start / minimum MiB |
|---|---|---:|---:|---:|
|HandsTap03|WebTap01|22.868 / 27.58|7793|8524 / 8245|
|HandsSetdown03|WebSetdown01|17.800 / 21.75|7807|8917 / 8270|
|HandsLift03|WebLift01|12.387 / 17.14|7820|8874 / 8222|
|HandsEnter03|WebEnter01|8.282 / 13.45|7773|8822 / 7795|
|HandsRelax03|WebRelax01|8.138 / 12.31|7721|8731 / 8177|
