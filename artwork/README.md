# The blue tit landing

[blue_tit.py](blue_tit.py) builds an original Eurasian blue tit in Blender. It makes the head, little eye reflections, bill, body, wings, tail, legs and toes as separate meshes. The proportions and colours illustrate a blue tit. The movement is an animation for the science fair, independent of the study’s camera observations.

## Render a proof

The website's frames were rendered on the project’s Windows machine with Blender 4.4.3, Cycles, CPU, four threads and 14 samples. In a Windows PowerShell session at the project root, choose a **new output folder**. The script writes `frame-00.png` through `frame-63.png` with transparent backgrounds. Use a background session with factory settings. The script refuses to run inside an open project.

```powershell
$proof = Join-Path $env:TEMP ("daybreak-" + [guid]::NewGuid())
blender --background --factory-startup --python-exit-code 1 -t 4 --python artwork/blue_tit.py -- --output $proof --size 512 --samples 14 --frames 2,8,24,33,43,48,51,63
```

Replace the comma-separated list with `all` for the whole sequence. Each square shows a field 196 mm across. The bird approaches from the right, brakes, reaches forward and grips the dowel at frame 42. The wings fold and the head turns. The final five frames hold the same pose.

## Keep the feet on the rail

Keep every frame at full size. The origin between the feet is 45% of the way from the left and 66% down from the top of the frame. Trimming transparent margins would make the feet move between poses.

The feeder is a separate 1254 × 1254 illustration. Its lens sits at approximately (624, 882). The upper edge of the dowel is at y = 1110. On the [page](../docs/visit.css), the bird is 73% as wide as the feeder square. The toe origin meets the rail 65.2% from the left and 88.5% down. The moving frame starts at the lens, then [the page](../docs/visit.js) aligns the picture and timestamp with their destinations in the phone and example table.

## Prepare the WebP files

Pack four sheets of 2048 × 2048 pixels in ascending order, four frames across by four down. Use the unscaled RGBA data. The original conversion used Sharp 0.35.6 with quality 92, alpha quality 100, effort 5 and smart subsampling.

| File in `docs/assets/` | Frames |
| --- | --- |
| `wing-0.webp` | 0–15 |
| `wing-1.webp` | 16–31 |
| `wing-2.webp` | 32–47 |
| `wing-3.webp` | 48–63 |
| `perched.webp` | Frame 63 alone at 512 × 512 |

For example, the top left of frame 43 is at (1536, 1024) in the third sheet. Verify all transparent margins and compare the decoded alpha planes against the source PNGs before replacing the published assets. The standalone file lets the still version show the landing without requesting any sheets.

The separate woodland, feeder and lens view come from the [artwork credits](../docs/assets/credits.md). The phone illustrates checking a Moment. It cannot deliver an actual notification.
