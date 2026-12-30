# Observation desk W01 | Windows inspection

**Revise screen reflections and finger occlusion before approval.** Bright, speckled reflections cover much of both displays. The clear event and accepted row agree, but the notification is partly covered and the supporting hand still looks strained. These are isolated CGI development views with fictional demonstration records.

## Phone at 75 mm

![Alert 1212](review/room-w01-alert.jpg)

At 1212 the 08:59 clock, sender, thumbnail, date and Demonstration data are legible. The right middle finger hides most of the recency indicator. The index covers the end of the detection notice and part of the location. The bird silhouette survives in the small square but the throat is difficult to separate from the body. Gray glare begins near y 160 and extends almost to the bottom. The corners and bezel are in frame.

![Touch 1214](review/room-w01-touch.jpg)

At the tap the app has switched to Moments. The index covers the right edge of the picture, clear of the bird. The middle finger obscures most of the time. The header, date, species and disclosure remain legible. The right cuff encloses the wrist, but the widely spread thumb and uniformly soft fingertips look posed. The exposed left index takes a sharp bend. The web spans the lower rim in a broad smooth arc with little visible folding. The thin pinch shadow at the thumb is more convincing than the broad contact along the base. The lower crop hides the left cuff.

![Photo 1235](review/room-w01-photo.jpg)

With the tapping hand withdrawn, the landscape capture, 12 Jan, 08:59, Great tit and Garden feeder are clear. The bird sits centrally against the snowy trees. Fine throat detail is lost at this scale. The broad gray rectangle and mottling persist even without the right hand. The off-axis laptop in the background is darker. Its partial records are examples, and the foreground phone shows the disclosure. No reflected face or obvious duplicate display was visible.

![Tap profile](review/room-w01-tap.jpg)

The 100 mm profile shows a short flattened contact and its reflection, a clear nail edge and fine skin relief. The nail has a very even pink surface and pale rim. The nail wall looks less blown out than in [the isolated hand views](HAND-W02.md). The pad shape is consistent with the flattening described in the [hand reference survey](refs/HANDS.md). Lighting and reflection prevent reading a distinct pale oval or inferring pressure. The adjacent digit is clear of the glass. This profile crops out the supporting web.

## Desk at 60 mm

![Enter 1382](review/room-w01-enter.jpg)
![Log 1396](review/room-w01-log.jpg)

The accepted line at bottom travel and after release reads **A017 · 12 Jan · 08:59 · Great tit**. Both show Demonstration data, 17 visits, the active Visits tab and a selection outline on the next empty ID cell. The highlight is below the horizontal glare boundary near y 380. The upper rows are harder to read. A faint hand reflection at lower right changes with the pose. No face, clipped main screen corners, floating cursor or missing glyph in the featured row is apparent. The secondary phone is cut by the bottom edge.

The dark desktop shows directional grain and a broad sheen. The notebook binding, pencil and charging lead cast local shadows. The keyboard has distinct gaps and subdued legends. The striking finger hides the Enter legend at 1382. The idle digits have different arcs and the thumb stays apart as in the [keyboard references](refs/HANDS.md), but the raised fingers retain a rigid, hooked silhouette after release. The back of the hand looks too smooth. The lower edge hides the wrist join.

![Key profile](review/room-w01-key.jpg)

The 100 mm profile shows a flat pad with a compact shadow on the depressed cap. The free digits hover separately. The nail clears the cap but its thin leading edge looks pasted on. The distal joint has a very smooth fold and the same fine relief extends along most of the finger. Adjacent key edges read clearly near the contact. Foreground legends fall out of focus.

## Contact and reflection checks

- The integrated build logs contain the target and both adjacent pictures per camera. Across 21 records, including repeated poses, the review arrays were empty and all left self, right self and between counts were zero. The [independent replay](HAND-MOTION-W02.md) applies a stricter web check. At 1212, 1214 and 1235 the integrated left thumb/index peak was 2.216 times rest, above the 1.8 review threshold. The absence of a build warning does not clear the web.
- At 1212 and 1214 the supporting index and middle gaps were zero. Thumb gaps were +0.0047 and +0.0046 mm. Right index gaps at 1212–1215 were 2.1395, 0.3229, 0 and 0 mm. Nail to case fell from 6.318 to 3.078 mm at contact. Lateral error at contact was 0.0001 mm, rising to 0.0353 mm at 1215.
- At 1381–1383 the right index stayed on Enter, zero gap and 0.0001 mm lateral error. At 1382 the deck and nearest other key cleared by 2.805 and 7.134 mm. At 1396 the deck cleared by 9.065 mm and the index hovered 12.9739 mm above right Shift. The paired 100 mm builds gave the same contact readings as the wider lenses. Whole-picture samples and analytical surfaces cannot establish continuous motion or every bevel clearance.
- To compare future glare fixes, Pillow L medians on the upper eight bits of the original PNGs were 23 in the Photo header and 77 below the image, at x 790–849 and y 90–119 / 415–439. Log measured 76 above and 20 below the boundary at x 810–854 and y 275–354 / 469–487. These compare different display regions. They do not isolate reflected light or predict noise at higher samples.

## Windows evidence

Clean isolated Science-Fair-Birds checkout on Windows Win32NT, branch `indy/video/frantisek111`, revision `210b0ca6dbb1c3a6aab1d359d94b5cb42c058cf1`. The requested early commit `d90001a` added only the inspected Alert, Photo and Log JPEGs. The revision guard halted before Touch development. Verified that three-file diff and continued with the original Touch build and identical source. No Blender retries or overwrites.

Private V11 Library present. Blender 5.1.2 Cycles OptiX, RTX 4060 Laptop GPU on driver 617.14. Free / total MiB at preflight were 8802 / 32454 RAM, 8406 / 58433 commit and 5974 / 8188 GPU. Free disk 89,054,715,904 bytes. Each view used one build and one fresh development process, serially, with 1024 MiB RAM and commit floors and an 8100 MiB GPU limit. The HIP initialization warning did not prevent OptiX selection. All 14 Blender processes exited zero. Memory figures are sampled system values and may miss transient peaks.

| View | Build wall s | Develop wall s | Render s | Min RAM free MiB | Min commit free MiB | Peak GPU MiB |
|---|---:|---:|---:|---:|---:|---:|
| Alert | 35.98 | 12.30 | 7.406 | 7693 | 6765 | 2968 |
| Photo | 35.42 | 11.97 | 7.052 | 7773 | 6771 | 2966 |
| Log | 33.61 | 11.17 | 6.072 | 7589 | 6176 | 3408 |
| Touch | 35.41 | 12.67 | 7.554 | 7214 | 5489 | 3046 |
| Enter | 32.73 | 11.95 | 7.066 | 7269 | 6224 | 3027 |
| Tap | 35.91 | 12.67 | 7.651 | 7062 | 6106 | 3449 |
| Key | 32.00 | 12.75 | 7.593 | 7150 | 5662 | 3048 |

Under `Film/V11/Tests/Room01/`, each name plus `Build` holds phone.blend or desk.blend and study.json. Each name plus `2048` holds the six-digit PNG and development receipt. Logs and memory CSVs are siblings. Checked the clean 1068 capture against its receipt, project and image digests, code and MapV2 hashes, camera settings and 2048 texture ceiling. All seven are 1920 × 804 RGB16, day light, shutter zero, 20 samples, no song text. Inspected native JPEGs at quality 97, 4:4:4 without source metadata. Only fictional records and procedural device artwork appear.

Use the [stage and development setup](STAGE.md) with factory startup and automatic execution disabled. The recorded paths are occupied. Use new paths for any repeat.

```powershell
$develop = @('--background','--factory-startup','--disable-autoexec',
             '--python-exit-code','1','--python','hidden_hours/v11/develop.py',
             '--','--home',$homeFilm)
$picture = Join-Path $homeFilm 'Film/V11/Tests/Garden03/View12048/001068.png'
$room = @('--component','all','--width','1920','--samples','20','--light','day','--capture',$picture,'--build-only')
& $blender @base @room --out Tests/Room01/AlertBuild --kind phone --frame 1212
& $blender @develop --input Tests/Room01/AlertBuild --out Tests/Room01/Alert2048 --maps 2048
& $blender @base @room --out Tests/Room01/PhotoBuild --kind phone --frame 1235
& $blender @develop --input Tests/Room01/PhotoBuild --out Tests/Room01/Photo2048 --maps 2048
& $blender @base @room --out Tests/Room01/LogBuild --kind desk --frame 1396
& $blender @develop --input Tests/Room01/LogBuild --out Tests/Room01/Log2048 --maps 2048
& $blender @base @room --out Tests/Room01/TouchBuild --kind phone --frame 1214
& $blender @develop --input Tests/Room01/TouchBuild --out Tests/Room01/Touch2048 --maps 2048
& $blender @base @room --out Tests/Room01/EnterBuild --kind desk --frame 1382
& $blender @develop --input Tests/Room01/EnterBuild --out Tests/Room01/Enter2048 --maps 2048
& $blender @base @room --out Tests/Room01/TapBuild --kind phone --frame 1214 --camera -0.580 -0.157 0.217 -0.1845 -0.0975 0.198 -0.1845 -0.0975 0.198 100 18
& $blender @develop --input Tests/Room01/TapBuild --out Tests/Room01/Tap2048 --maps 2048
& $blender @base @room --out Tests/Room01/KeyBuild --kind desk --frame 1382 --camera -0.215 0.010 0.052 0.1564 0.050 0.0113 0.1564 0.050 0.0113 100 18
& $blender @develop --input Tests/Room01/KeyBuild --out Tests/Room01/Key2048 --maps 2048
```
