# From Visits to By hour

The laptop carries one illustration from the [observation sheet](DESIGN.md)
to a count of visits by local hour. It asks the [research question](../edit.py)
throughout chapter 11. **Demonstration data** stays visible above it.
The date range describes the twenty fictional rows. It gives no information
about observation effort or hours monitored.

## Picture plan

Use the [V11 clock](CONTRACT.md) and the original private MapV2. These are
absolute pictures at 24 fps. Each row describes a pose to inspect.

| Picture | Display action | Camera check |
|---|---|---|
| 1396 and 1784 | Enter has stored the first and later observations. | The original Visits sheet and phone stay unchanged. |
| 1953 and 1968 | The sheet shows the four illustrated 12 Jan records. | Read their identifiers and times in the oblique view. |
| 2025–2026 | The sheet stands still. | Cut to the face of the glass without moving any drawing. |
| 2031–2037 | The table recedes. Four times remain with their marks. | Follow the time column to the right. |
| 2064 | All five date columns are in place. | Read each time and check the number of marks beside it. |
| 2112–2119 | The timestamps and dates fade away. | Each mark stays where its time was. |
| 2119–2213 | The marks travel in record order, then grow into individual units. | Keep the zero baseline and both outside hours in view. |
| 2227–2372 | All 24 totals hold over their bins. | At 2260 and 2372 check both equal columns, the zeros and the disclosure. |

## What to count

[logbook.example()](logbook.py) supplies the same validated dates, times and
IDs as the notification and Visits sheet. All twenty example rows identify
the great tit. At the sheet cut follow A017–A020. The first, 08:59 on
12 Jan, belongs in hour 08. In the date view the five columns contain
3, 5, 4, 4 and 4 entries. Each mark keeps its ID. Its local hour sets X.
The number of earlier records in that bin gives its zero-based level.

| Local hour | 00–06 | 07 | 08 | 09 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17–23 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Illustrative visits | 0 each | 1 | 4 | 2 | 2 | 1 | 4 | 1 | 2 | 2 | 1 | 0 each |

All fourteen empty bins have a printed zero and no unit. Both four-unit
stacks share their height, colour and type treatment. The illustration
counts entries only. An empty bin establishes nothing about actual visits.

## Glass and framing

[displays.py](displays.py) fits the native Segoe UI outlines once per
style. Keep the two installed faces external with automatic packing off.
The black matrix and drawing planes sit 0.77 to 0.53 mm behind the face
of **Laptop | Outer glass**. Each chart object has this same direct parent.
The active rectangle measures 301.6 × 188.5 mm. Keep all required drawing
inside local X ±139 and Y ±52 mm. This leaves 11.8 mm at the sides and
42.25 mm above and below. The moving marks have separate depths at 3.8 µm
intervals. Each uses one 52-point mesh with a round shape and a second
shape for the unit. Text itself stays editable. The material fades act on
copies of the display emission. Keep the single **Notebook | Disclosure**
opaque at Y 48 mm in chapter 11. In Visits it moves from Y −82 to Y 78 mm on the first Enter.

The [desk lens](desk_lens.py) holds its lens through both shutter handles.
The [camera plan](DESIGN.md#from-the-sheet-to-hours-of-the-day) leaves a
right margin at the cut and opens it again at 2170. At 2064 and 2119 a
face-on field of
326 × 136.5 mm centred at (0, 7) gives roughly 5.89 px/mm at 1920 × 804.
The nominal side margins are 141 px, with 138 px above and 54 px below.
The oblique and wider views need their own projections. Allow for the
real glass and reflection. Keep the room lettering clear of the whole
heading, graph, hours and axis captions.

On the chart the left edge is −125 mm and the baseline is −27 mm.
The hourly centres are **−119.5 + 11 × hour** mm. The level centres are
**−22 + 10 × level** mm. The 8.14 × 9.70 mm units have a narrow gap.
Read the Y ticks from 0 to 4, the two-digit hours from 00 to 23 and the
individual totals above their stacks. Look for merged digits and check
that zeros remain distinct from the hour labels.

## Windows spot checks

Mark schedules the selected stills with Zoe on the verified checkout.
Use fresh private folders, the [stage base](STAGE.md), the [development
arguments and clean 1068 capture](ROOM-W01.md) and the agreed memory limits.
The following is a single clean hold study. Stop on failure. Reuse an
identical scheduled study when possible.

```powershell
$chart = @('--kind','desk','--component','desk','--capture',$picture,
           '--light','day','--room-return','corner','--width','1920',
           '--samples','20','--build-only')
& $blender @base @chart --frame 2260 --out Tests/Hours01/HoldBuild
if ($LASTEXITCODE) {throw 'Inspect the display assembly'}
& $blender @develop --input Tests/Hours01/HoldBuild --out Tests/Hours01/Hold2048 --maps 2048
if ($LASTEXITCODE) {throw 'Inspect the reopened desk and linked assets'}
```

Inspect the saved project with automatic execution disabled. Compare the
receipt, actual frame, code revision, font paths, capture digest and PNG.
Verify `code["records.py"]` against the demonstration source.
Record timings and peak memory. On **Laptop | Outer glass**, read
`HH counts`, `HH demonstration`, `HH chart hold`, `HH measured picture`,
`HH minimum ink mm` and `HH marks`. The last three describe the build
picture. The mark count includes objects on the first frame of a fade.
Inspect `display_survey.chart_area` and every entry of `labels`. Check
`bounds` against the gate and `min_height_px` against the original PNG.
Aim for at least 18 px of ink at 720 px picture height. Look for 15 rays
in frame and zero covered per label. A patch can miss part of a glyph.
Compare the top line against the [W01 glare boundary](ROOM-W01.md).

Seek the **drawing** out of order, for example 2260, 2064, 2170, 2026,
2025, 2227, 2372 and 2260. Only use the study camera within its own handles.
Compare each selected isolated picture with the same pose in the chapter.
Inspect the native `visit_id`, `hour`, `level`, `depart` and `settle` properties
on the twenty meshes. Allow 17 pictures to travel and five to grow.
The first settles at 2141. At 2170 expect eight settled, six moving and
six waiting. Compare the last hold twice, including alpha and transforms.
For handles crossing 1952–1953 or 2372–2373, check a single disclosure,
the correct page and no residual marks outside the chapter. Keep private
lettering and plate comparisons under the [existing safeguards](PLATES.md).
