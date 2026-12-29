# The Hidden Hours · selected timing

Use **Private/MapV1** under the film's local video folder. Load `edit.json`
for the clock, `words.json` for global edit times and `markers.csv` for
review. The recording offset is already applied to the words. Keep the
original [source timings](VOICE.md) unchanged.

The private timing step in [PROOF.md](PROOF.md) ran on Windows at
`2ea15186dd687248f4d2239066cfbdb2d66b4ced` using Python 3.11 and
the approved local input. The first automatic fit was retained. To
reproduce the same map in a fresh directory, use the reviewed rows and
`--start 1.4333333333333333`. The fitted map matched the saved one.

## Clock

The 48 kHz stereo decode contains 5,792,358 sample frames (120.674125 s).
Use the half-open interval **[68,800, 5,348,800)** at 48 kHz. This yields
5,280,000 sample frames, exactly 110 seconds at normal speed. The edit
has 2,640 pictures at 24 fps and 2,000 sample frames per picture.

All 17 shots are contiguous. Their zero-based starts, in board order from
01 through 12 including 10a–10f, are
`0, 174, 314, 434, 575, 721, 909, 1060, 1222, 1489, 1548, 1598, 1668, 1716, 1786, 1848, 2182`.
All 38 marker rows match the scene starts, internal cuts and events,
including the conversion to one-based Blender frames.

| Shot | Global pictures inclusive | Length | Local event offset | Blender frame in shot | Global event offset | Edit seconds |
|---|---|---:|---|---:|---:|---:|
| 04 | 434–574 | 141 | Launch 21 | 22 | 455 | 18.958333 |
| 05 | 575–720 | 146 | Contact 73 | 74 | 648 | 27.000000 |

The recovery cut in 05 is local offset 101, global 676. The joined proof
has 287 frames. Contact is offset 214 from the start of that proof.

## Transient check

The fit uses spectral change in a 12 kHz mono decode at 120 analysis
ticks per second. Launch and contact each land on the local maximum
within ±50 ms, with a measured difference of 0 ms on that grid. The
resolution is 8.33 ms. The two onset scores are 0.40571 and 1.74242.
At contact, source sample 1,364,800, the stereo RMS level rises from
−16.36 to −8.67 dBFS across adjacent 20 ms windows.

The check compared 1,200 starts from 0 up to 10 seconds in steps of
1/120 second with the same onset array and `fit()`. Twenty had an exact
contact peak, words starting in both chapters, a timed word at contact
and neither edit edge inside a confirmed word. The selected map tied for
the strongest contact and kept the planned 27-second grip. Its launch
also hit a local peak. The launch picture itself falls in a text gap.

## Word coverage

The edit retained 76 of 79 corroborated rows. Grouping preserved their
order across 41 phrases. Of these, 37 meet the 0.20-second display rule.
Shot 04 has five word starts and 05 has two. The usable local ranges
below include their first frame and exclude their stop.

| Shot | Local phrase ranges | Active frames |
|---|---|---:|
| 04 | [0,16), [35,46), [67,76), [133,141) | 44 |
| 05 | [0,12), [69,80) | 23 |

One phrase continues across the shot boundary. The isolated four-frame
fragment at [83,87) in 04 is skipped. The grip falls inside the second
section of 05. The type boxes stayed within the specified gate throughout
both shots. The source remains sparsely corroborated. The reviewed flag
does not establish human verification.

No Blender scene was built or rendered for this pass. Private listening,
actual type visibility, camera continuity, toe clearance and the visible
snow response remain checks for the proof.
