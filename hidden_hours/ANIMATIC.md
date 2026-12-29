# V8 Windows animatic

## Private preview ready for screening

Open `Videos/The Hidden Hours/Preview.mp4` on the owner's Windows PC. This new file matched `Film/V8/Review/Animatic/The Hidden Hours.mp4` byte for byte by SHA-256. No existing delivery file was overwritten.

| Property | Verified result |
|---|---|
| Size | 71,655,957 bytes |
| SHA-256 | `36746dce9080e9ab7aebb05b11650dd42ed85d6238966886b7aa2db8bc0898ef` |
| Picture | H.264, yuv420p, 1280 × 536, 2,880 pictures at 24 fps |
| Sound | AAC, stereo, 48 kHz, authorized recording |
| Duration | 120.000 seconds on both streams |

The plan selected all 17 cameras. The RTX 4060 Laptop GPU ran one OptiX job at a time at six samples per picture. Rendering took about 17 minutes 39 seconds. The 17 completion records accounted for 2,232,831,483 bytes in `Film/V8/Frames/Review/`. All filenames matched the expected ranges from 000000 through 002879. No frames were reused. Assembly and audit took another 25 seconds. Both commands exited successfully.

The decoder checked the full sequence. Mean luma ranged from 10.39 to 103.58 with no near-black pictures or indistinguishable adjacent frames at the audit resolution. Sound offsets were zero samples at 15.6, 46.8, 75.6 and 102 seconds. Minimum correlation was 0.999352. The embedded model credit passed. FFprobe independently confirmed both stream durations. Keep `Film/V8/Review/Animatic/audit.json` with the selected projects for the review gate.

Before production, review the complete preview and representative frames. See [the screening record](ANIMATIC-REVIEW.md) for what was checked and what remains open. No separate owner approval card is required for this review. No final-quality sequence was produced.

## Selection

Paths start at the private `Videos/The Hidden Hours/` folder. The clean Science-Fair-Birds worktree on `indy/video/frantisek111` was at `936117992b701bbbc1cd52f556ebf1219ed55840`. I used indy-team-rules, indy-vault, cinematic-film and MotionMaxxing for coordination, continuity, composition and motion checks.

The selection in `Film/V8/Shots/` uses 15 projects copied from V7. All 15 plus `Clean/07.blend`, `Assets/07/001068.png` and `Assets/07/recipe.json` in V8 matched their V7 counterparts by SHA-256. Blender 5.1.2 rebuilt only 04 and 06 from `Private/MapV2/` in factory mode with auto-execution disabled. The new projects measured 44,974,625 and 44,878,432 bytes. Build and reopen times were about 14.9 and 4.4 seconds for 04, 17.8 and 5.5 seconds for 06.

All five packed captures in 08, 09, 10b, 10d and 11 matched the approved PNG. The unchanged projects retain the zero-gap tap at 08/120 and Enter at 09/126 from [the V7 checks](PREVIEW-CHECK.md), and the labelled 20-mark example chart with endpoints 00 and 23 from [the chart checks](SONG-CHECK.md). These contact and label checks carry forward by file identity.

## Picture checks

Offsets start at zero within each shot. The timing check took about 24 seconds. All 17 projects matched the 30 supplied lines and 194 tokens across 62 pages and 78 shot sections. There were 2,274 active pictures and 606 rests. The largest timing adjustment was 960 samples. A separate comparison matched every section's text. The 107 PNG checks under `Film/V8/Check/` passed file verification at 1280 × 536. Stroke measurements use 256 points on the projected letter faces and luma on a 0–255 scale.

* **04** — All 121 active pictures were probed at 64 rays each. The only intersections were on 133–140. The opacity-weighted feather test measured 0, 0, 0.78, 1.55, 2.14, 3.31, 3.11 and 3.59 percent coverage. No other object intervened. Median stroke luma stayed between 203 and 231.
* **05** — The same page continues through 0–11. The projected centre moves about 129 pixels left and 22 up at the cut. Keeping the original landing placement protects the toes. Median stroke luma was 207–231. The feet seat at 73 and 75.
* **06** — All 176 active pictures returned zero blocked rays out of 64 each. Between 98 and 106 the left edge moves from 75.22% to 63.18% of the gate. The eye and bill remain clear. Across 69–116, the smallest difference between median stroke and nearby background luma was 86. At 116 the median reached 180 against 88, up from 96 on the V7 strokes. Across 117–125 the smallest difference was 110. These measurements cover the complete pullback.
