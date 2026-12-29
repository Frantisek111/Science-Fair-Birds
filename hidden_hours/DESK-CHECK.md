# Observation desk and delivery checks

All paths start at the private film folder. Shot offsets start at zero. PNG names use the MapV1 global picture offset. This review covers selected stills, scene inspection and short synthetic delivery tests. It does not certify continuous playback.

## Candidate set

Windows, clean isolated Science-Fair-Birds checkout on `indy/video/frantisek111`, revision `7bf4965c6671269b5551f9bc9f86fef3653bbffa`. I used the Indy team and vault skills for coordination and the cinematic-film and MotionMaxxing guidance for composition, timing and contact. I ran Blender 5.1.2 with factory startup and automatic scripts disabled, one job at a time on the RTX 4060 Laptop GPU with OptiX.

I copied the [approved exterior choices](EXTERIOR-CHECK.md) into a fresh `Film/V3/Shots`. The V1 files were 01, 03, 04, 05, 10a, 10c and 10f. V2 supplied 02, 07 and 12 plus `Clean/07.blend`, `Assets/07/001034.png` and its recipe. All 13 copies matched their originals by SHA-256. I built seven new projects with the same MapV1 timing and private cues, the approved FBX and the copied V2 exposure. Each of the five reopened interior projects contains that exact packed photograph, verified against the PNG hash.

## V3 camera evidence

The table gives elapsed seconds from log creation to last write, including startup. Inspection stopped early on the three marker errors described below. I checked the actual mesh independently before rendering those diagnostic pictures. The 78 sampled PNGs under `Film/V3/Check/<id>` passed PNG verification at 1280 × 536 and matched the planned offsets. All seven recipes matched the project hashes. All 15 active cue midpoint probes were clear, with zero blocked rays in 480. The smallest measured midpoint margin was 5.97% in 11. Additional diagnostic rays are in `cue.log`.

| Shot | Build / inspect / render seconds | Pictures | Findings |
|---|---|---:|---|
| 06 | 24.6 / 4.7 / 16.4 | 21 | Zero midpoint error and 0.09465 jaw opening at 79. Clear eye and grip at 95. Both striped halves separate at 119–120 and remain in view down to the tray through 125. The kernel is distinct against the bill. The wider view resolves the earlier crop. Largest lens change 1.34% at 103. |
| 10e | 19.1 / 3.1 / 9.4 | 8 | Profile at 0, 18, 35 and 69 shows a dark eye with a point highlight against amber plumage. All 13 sightlines reach the body. Minimum framing margin 13.26%. |
| 08 | 4.9 / 7.1 / 10.5 | 10 | Dark screen at 0, lit alert at 11, pickup and tap at 120. The index briefly covers the opening photograph. At 139–161 the picture, ID, date, time, species and demonstration label are legible. |
| 09 | 4.6 / 5.9 / 14.0 | 14 | Matching grip at 0, phone down by 42. The hand fills the first macro at 86. Focus picks out the key and fingertip at 125–127. The committed row and cursor are clear at 175 and 266. At 230 the wider framing leaves room above the screen. |
| 10b | 3.3 / 2.6 / 4.6 | 6 | The second alert is lit by 8 and remains clear through 49. The later ID and time match the preceding record on the next table. |
| 10d | 3.6 / 3.9 / 8.1 | 6 | The table changes from editing at 23 to committed at 24, with the next cell selected. The camera stays on the screen. The key contact is off camera. |
| 11 | 6.6 / 3.7 / 7.4 | 13 | The edit cuts at 73 and groups records before building the chart. The hold starts at 224. At 246, 280 and 333 both edge hours, local-time axis, visit axis, demonstration label and question read clearly. |

At 11/280 the inspector and an independent seek found 20 visible example marks in the 24 hourly bins. The inspector matched each ID, hour and stack position to the example data. The edge labels 00 and 23 project to about 51.5 native pixels high and the demonstration label to 49.2 pixels. These are illustrative records only.

## Hands and contact

The phone world matrices and all 18,482 evaluated left-hand vertices match exactly at 08/161 and 09/0. The left thumb looks elongated in the wide grip. The fingers curl separately and the cuffs meet the wrists without an obvious gap. No face or reflected face appeared in the samples. The right hand briefly obscures the keyboard at the macro cut.

The original V3 inspector reported a 0.1347 scene-unit tap error and 0.1432 on both Enter presses. On reopening I compared the actual subdivided pad vertex 6691 with the targets. It met the phone at 08/120 and the key at 09/125–127 and 10d/23–25. The contact vertex was within 0.000001 units in local coordinates. The key top went from 0.226 to 0.204 and back to 0.215, one frame either side of the press. The marker moved away from the surface as the finger pose changed. These diagnostics are in `Film/V3/pose.log`. Preserve the seated hand and correct the marker before using those three projects.

## Native stills and delivery

The following `Film/V3/Native` files are check exposures. All three are 3840 × 1608 RGB16 PNGs at 32 samples and match their respective project recipes. The time column uses Blender's reported render duration.

| File | Offset | Seconds | Picture |
|---|---:|---:|---|
| `08/001200.png` | 140 | 14.539 | Crisp phone lettering and the same full robin and feeder rail. No glare obscures the species or time. |
| `09/001348.png` | 126 | 30.172 | The return arrow and fingertip are sharp, with soft keys behind. Deep shadow under the pad reduces separation. This was the slowest native test. |
| `11/002128.png` | 280 | 6.652 | Clear teal stacks, light lettering and distinct zero counts on the dark display. |

The private `finish.py` run on the V2 sensor exposure took about 35.8 seconds. At grain amount 0.096 it measured luma bias −0.2602, deviation 0.6729, temporal change 0.9498 and zero chroma change. Both native probes decoded all 32 pictures. H.264 4:2:0 with AAC used 3,236,272 bytes. ProRes 10-bit 4:2:2 with 24-bit PCM used 90,416,980 bytes. Each returned zero sample offsets at all four synthetic clock checks. See `Film/V3/finish.log`. These temporary probes used a repeated photograph and filtered noise.

## Marker retest

The clean second checkout was `6f6bcf2d8e2d273e39e2fac39c327c11354d068a`. In `Film/V4` I hash-checked the 14 unchanged shots plus the clean project, capture and recipe. The three rebuilt scenes still failed inspection. Across 477 pictures the baked markers followed vertex 6691 within 0.00000027 units. The hand itself shifted, leaving a target error of 0.222523 on all three presses. The 09/126 close-up shows the finger penetrating the keyboard. Reject those replacements. See `Film/V4/compare.log` and the 30 diagnostic pictures under `Film/V4/Check`.

The [animatic plan](RENDERING.md) in both `Film/V3/plan.log` and `Film/V4/plan.log` counted 17 cameras, 2,640 pictures at 1280 × 536 and six samples, all pending. This is the original 110-second MapV1 selection. The plan checks inventory independently of pose validity. No full sequence was started.

## Verified pose reference

At clean revision `a43faf731c90c22a26db98673d987b06e352e8b6` I created `Film/V5` for pose diagnosis only. I hash-checked the 14 unchanged V3 projects and all three capture files, then rebuilt `Shots/08.blend`, `Shots/09.blend` and `Shots/10d.blend`. Build and inspection times were 4.3 / 5.6, 5.6 / 6.5 and 3.5 / 3.7 seconds respectively. All three passed full inspection and nonsequential seeks. Active display margins were at least 5.98%, 6.81% and 8.32% respectively. All six cue midpoint probes were unobstructed.

I compared world-space coordinates for every evaluated hand vertex at every integer frame of each project. Across all 477 pictures the three SHA-256 digests matched their V3 counterparts exactly. The maximum distance from vertex 6691 to the new marker was 0.000000267 scene units. The actual vertex and marker both met the targets with zero measured gap at 08/120, 09/126 and 10d/24. See `Film/V5/compare.log` and the three `inspect<id>.log` files. No native rerender was needed for identical geometry.

Use these V5 poses as the contact reference when building the next timing map. Keep V3 as the source for the sampled pictures. The MapV1 animatic remains on hold.
