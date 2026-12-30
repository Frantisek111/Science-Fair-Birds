# V11 lettering through the cut

The 574 pass and 609 reach need layout changes. The grasp at 683 clears the subject with both placements. Retain the planted version there. These are isolated still measurements, with no sequence, listening test or approval implied.

## Receipt

Windows Win32NT, isolated Science-Fair-Birds on indy/video/frantisek111, clean at ed73c144bab1e8e00ce7ec3dc8a9bea41a1b8fbc. Blender 5.1.2, OptiX, RTX 4060 Laptop GPU, driver 617.14. Initial free/total MiB were GPU 5910/8188, RAM 7996/32454 and commit 8589/58433. Disk free was 82,741,379,072 bytes. One job at a time with a 4096 MiB start floor and guards at 1024 MiB free RAM or commit and 8100 MiB GPU use.

Under Film, Private/MapV2/edit.json matched the prior clock and its line source digest matched Private/OwnerV1/Timing.lrc. Checked Private/MapV2/words.json (62 pages, 194 words) against the reopened numeric intervals. Rechecked script and project hashes, RGB16 picture hashes and the developed plates against their parent projects, clocks and cameras. No source or original media changes.

## Measurements

Bounds are left, bottom, right, top in gate fractions from lower left. Release and Rest occupy two rows each. Other active pages occupy one. World −1 denotes the tracked control. Blocked counts are out of 72 cap sites. L values are minimum / p10 / median of 3×3 Pillow L medians on clear sites, in 8-bit display units. They measure brightness only. The matched 683 pair below measures contrast.

| Folder | Frame | Line/part | World | Bounds | Blocked | L |
|---|---:|---|---:|---|---:|---|
| Pass | 574 | 7/2 | .76465 | .11366 .64426 .57063 .80717 | 20 | 220 / 232.1 / 236 |
| Track | 574 | 7/2 | −1 | .11625 .64936 .56108 .81260 | 17 | 221 / 230.8 / 236 |
| Exit | 608 | 8/2 | 1 | .05264 .54101 .45013 .73817 | 0 | 223 / 232 / 232 |
| Entry | 609 | 8/2 | .19922 | .10639 .51204 .46211 .68979 | 14 | 204 / 223.4 / 228 |
| Gap | 640 | none | — | — | — | — |
| Lettered | 683 | 9/1 | .62793 | .05224 .61694 .40663 .77931 | 0 | 214 / 223.2 / 231 |
| Tracked | 683 | 9/1 | −1 | .05850 .61219 .40049 .77072 | 0 | 213 / 225.1 / 231 |
| Release | 489 | 6/2 | .18555 | .14290 .49792 .52724 .88161 | 7 | 216 / 232 / 234 |
| Rest | 701 | 9/2 | .20215 | .12441 .56547 .41811 .89201 | 0 | 220 / 232.1 / 235 |

## Reading the pictures

All bounds fit. Minimum left margin was 5.224% (100 px) and minimum top margin 10.799% (87 px). The issue is the subject crossing strokes inside the gate. From the reopened camera I projected front cap triangles, separated rows and disjoint horizontal groups, checked group counts against position counts, eroded one pixel and measured the fraction brighter than L 180. This estimates retained interiors. Bright foreground can inflate the result. It does not measure optical resolution or prove legibility in motion.

- Release 489, age 22 in [467,518). Upper row clear. Lower row final word positions 4–7 retain 91%, 12%, 24%, 17%. Seven blocked sites in the right third span x .448–.523, y .500–.572. Move the lower row left to finish before .43 or raise it and resurvey.
- Pass 574, age 7 in [567,590). All 20 losses fall in the rightmost 27 probes. The first word survives. Second word positions 5–7 retain 36%, 6%, 20%. Tracking improves those to 51%, 9%, 27% but still loses 17 sites. Hidden medians 71.5 and 101 versus 236 clear implicate overlap. Aim for right edge .44 instead of .571 and recheck the full interval.
- Exit 608 to Entry 609, ages 7 and 8 in [601,621). The same page continues. Its centre jumps 63 px right and 31 down while width shrinks from 763 to 683 px. The last two positions retain 78% and 50% on entry. One middle and 13 right sites disappear, hidden median 102.5. Match centre and width across both lenses and try moving above the obstruction, or reflow both to end before x .31. Simply translating the current width left would breach the gate.
- Gap 640 lies inside [621,668). Zero pages. Grasp 683 is 15 frames into [668,693), with 10 to the exclusive stop. All ten groups including punctuation retain bright interiors in both treatments. Rest 701 is eight frames into [693,734). All 14 groups including both punctuation marks clear. These are holds after the entry ramps. No onset exposure or intervening motion was sampled.

## Paired check

At 683 the reader measured signed differences of +115.5 minimum, +124.4 p10 and +132.2 median over 72 visible sites. Left/middle/right medians were +129.6/+133.1/+133.3 on 26/20/26 sites. Clean background median 98.3, off-letter absolute p90 0.1, zero clipped or hidden. The stroke signal holds with depth of field enabled. There is no paired contrast measurement for the other angles.

GapClean refused a page-free build. MapReject refused a different texture limit. Neither produced a destination or exposed a picture. Clean against itself also returned nonzero without a measurement, but plate_read.py line 52 accesses the missing lettering field before testing equal folders. Check folder equality first to give the intended validation message. No source fix applied.

## Reproduction

All outputs below are relative to Film/V11/Tests/Type01. Use the private film home and a fresh output root for any repeat. Run Blender with --background --factory-startup --disable-autoexec --python-exit-code 1 --python hidden_hours/v11/stage.py -- --home <Film> --out Tests/Type01/<folder> --width 1920 --samples 20 --light neutral --words. Add the options below. Use --kind flight --component bird for pass, release and rest, and --kind feet --component grip for reach and grasp. Each project is named for its kind. Pictures are six-digit frame PNGs. Each successful folder has study.json.

| Folder | --angle | --frame | Additional options | Lens mm / f-stop / focus m | Build and reopen s | Render s |
|---|---|---:|---|---|---:|---:|
| Pass | pass | 574 | | 128 / 11 / 2.2154 | 51.220 | 3.164 |
| Track | pass | 574 | --tracked-words | same | 51.304 | 2.832 |
| Exit | pass | 608 | | 128 / 11 / 2.1146 | 49.745 | 2.779 |
| Entry | reach | 609 | | 100 / 18 / .3166 | 58.471 | 5.271 |
| GapBuild | reach | 640 | --build-only | 100 / 18 / .2655 | 57.480 | — |
| GripBuild | grasp | 683 | --build-only | 100 / 22 / .2505 | 58.905 | — |
| TrackBuild | grasp | 683 | --tracked-words --build-only | same | 58.956 | — |
| Release | release | 489 | | 98 / 12 / 1.4068 | 50.691 | 3.017 |
| Rest | rest | 701 | | 132 / 14 / 2.0564 | 49.279 | 3.007 |

For split exposures substitute develop.py, keep --home and --out, and supply --input Tests/Type01/<build> --maps 2048. GapBuild → Gap, GripBuild → Lettered, GripBuild → Clean with --clean-of Tests/Type01/Lettered, TrackBuild → Tracked. Fresh load/render seconds respectively 4.040/6.300, 5.427/6.618, 6.357/6.221 and 5.449/6.298. GapClean used GapBuild with --clean-of Tests/Type01/Gap. MapReject repeated Clean with --maps 1024.

Run py -3.11 -B hidden_hours/v11/plate_read.py --home <Film> --lettered Tests/Type01/Lettered --clean Tests/Type01/Clean and substitute Clean for Lettered for the negative test. ReaderLettered.log and ReaderClean.log stay private.

All ten pictures used 1920 × 804 RGB16, exposure −0.36 and shutter zero. Sampled minimum free RAM 5683 MiB and commit 4432 MiB, peak GPU use 3714 MiB. No guard fired. No animation or final render.
