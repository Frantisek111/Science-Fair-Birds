# Silver fir bank | Windows W01

**Use Change for the next 35 mm comparison.** The individual shoots open the silhouette above the roof and retain the brightness of the rail and seed bins. At 145 mm the replacement exposes several angular woody joins and chunky snow patches. Check those before relying on the bank in a close shot or motion.

## At the entrance

[Gate](review/fir-bank-w01-gate.jpg) repeats the original [Ridge Cross](RIDGE-W01.md) view. The camera, sky record, fill panels, mist, scene clock and exposure agree. Cross rotated the light in development. Gate built it at 86°. After checking the original Bearing.png digest, the mean absolute difference per RGB8 channel is 0.0190 over the frame and 0.0187 in the upper bough crop. These are close controls with different file digests.

In [Change](review/fir-bank-w01-change.jpg) the flat points against the sky give way to fine irregular tips. More of both trunks and the air between tiers show through. Foreground focus keeps the distant needles soft. Some upper shoots look sparse compared with the dense ends in the [Oregon State silver fir gallery](https://landscapeplants.oregonstate.edu/plants/abies-alba). The rail lip, window edges and small lens reflection remain legible. No obvious additional glare or broken strip along the snow bank. The new openings are visible beside the right wall of the feeder, with little change inside the bins.

## Long lens

[High](review/fir-bank-w01-high.jpg) exposes wide polygon fans and pointed ends. [ChangeHigh](review/fir-bank-w01-changehigh.jpg) shows individual ranks on a woody axis, especially on the left around x390–620 y410–550. The OSU branches vary in inclination and crowd into denser green tips. The model captures the comb outline more clearly than the pale underside bands. Backlighting and distance limit colour judgement. Dark groups still merge around the central trunk. No exposed original fan is apparent.

The upper right of the central opening has a long bare angular junction near (1120,135). Around (884,56) and (1550,575) the snow pockets have hard, faceted margins. They overlap twigs or needles in projection, with no definite isolated patch in the inspected regions. The wider shot softens these edges. A single projection cannot verify actual contact, hidden tips or attachment through animation. Check snow against the woody scaffold in a second direction if these patches enter a closer shot.

## Matched picture measurements

The wide crop is x [1300,1500), y [30,240). Long views use the whole image. L uses Pillow brightness from RGB8. The three brightness bins are percentages. Transitions count mean crossings of L160 per horizontal row. This is a proxy for bright openings and includes bright snow. Rail and bin medians repeat the Ridge cells. No channel reaches 255.

| View | Mean L | L10/50/90 | L below 80 | L 80 to 159 | L 160+ | Sky transitions | Rail | Bins | Max RGB |
|---|---|---|---|---|---|---|---|---|---|
| Gate | 86.37 | 45/58/187 | 65.71 | 17.5 | 16.8 | 6.7 | 160 | 68 / 85 | 234 |
| Change | 116.58 | 54/110/189 | 32.05 | 41.12 | 26.83 | 10.6 | 161 | 68 / 86 | 234 |
| High | 110.97 | 44/73/199 | 52.99 | 9.0 | 38.01 | 22.17 | - | - / - | 211 |
| ChangeHigh | 126.95 | 49/123/200 | 38.16 | 17.38 | 44.46 | 76.68 | - | - / - | 212 |

## Evaluated shoots and Windows cost

Both replacement builds and fresh development receipts agree. The graph compared actual dependency graph instances with the expected point attributes for 38 crowns using three forms. All 18 variants occur. The sum is 149,184 shoot instances representing 50,669,934 needles, with 87,152 unique source triangles. The variant counts below apply to each changed view. Needles are counted from each source mesh’s recorded needle count times its evaluated instances. No realization or individual visibility count was attempted.

| View | Build/develop s sampled | Load/render s | Min free RAM | Min commit | Peak GPU | Peak working set | Project / PNG |
|---|---|---|---|---|---|---|---|
| [Gate](review/fir-bank-w01-gate.jpg) | 30.69 / 20.14 | 1.785 / 13.714 | 6240 / 6197 | 6162 / 3936 | 2038 / 3947 | 2074.8 / 2221.7 | d8450153cd43 / 4c64d2c4781b |
| [Change](review/fir-bank-w01-change.jpg) | 30.48 / 22.41 | 2.844 / 15.019 | 6141 / 5888 | 5856 / 3558 | 2038 / 4011 | 2092.0 / 2354.1 | e6a14df60de8 / 60964b9832a1 |
| [High](review/fir-bank-w01-high.jpg) | 29.25 / 19.41 | 2.041 / 13.49 | 6197 / 6074 | 5985 / 3837 | 2038 / 3947 | 2072.7 / 2223.4 | d8b252769dfc / 71256c144273 |
| [ChangeHigh](review/fir-bank-w01-changehigh.jpg) | 31.09 / 22.34 | 2.672 / 15.21 | 6175 / 6026 | 5788 / 3368 | 2038 / 4011 | 2089.7 / 2439.0 | f24530173f26 / b8483a4d2c9f |

| Variant | 00 | 01 | 02 | 03 | 04 | 05 | 06 | 07 | 08 | 09 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Instances | 294 | 214 | 206 | 1725 | 1927 | 1904 | 8692 | 8101 | 8626 | 18093 | 18213 | 18160 | 15557 | 15440 | 16088 | 5478 | 5190 | 5276 |

Times in seconds, memory in MiB. Paired values are build then development. The working set peak uses Windows process counters. RAM and commit minima and GPU peaks are machine samples. Project and PNG hashes are SHA-256 prefixes. Wall times including exit polling in the same row order were 31.34/20.81, 31.14/23.05, 29.91/20.05 and 31.74/23.00 s. Compared with Ridge Cross at 3949 MiB GPU, 3835 MiB free commit minimum and 13.311 s rendering, Change used 62 MiB more GPU, left 277 MiB less commit headroom and took 1.708 s longer to render. Change versus Gate added 1.305 s of render time. At 145 mm the increment was 1.720 s. These single samples do not predict sequence cost.

## Reproduction and limits

Clean isolated Science-Fair-Birds on indy/video/frantisek111 at `8ad7722b657e0e46019b2ff1a5f1ac631cfef539`. Windows 10.0.26300, free RAM 8255936 of 33233400 KiB, free commit 7967860 KiB, disk free 77501493248 bytes. Private V11 Library present. Blender 5.1.2 Cycles OptiX, RTX 4060 Laptop GPU 5919/8188 MiB free, driver 617.14. Serial factory-startup background processes with autoexec disabled, Python exit code 1 on error. All eight exited zero. RAM and commit launch threshold 4096 MiB, floor 1024 MiB. GPU launch and running limits 5500 and 8100 MiB.

Use the private film home for both scripts. Under Film/V11 each Tests/FirBank01/NAMEBuild contains garden.blend and study.json. Each NAME2048 contains the fresh receipt and 000100.png. Names in order are Gate, Change, High, ChangeHigh. Logs, CSV samples and peak records remain alongside.

```
stage.py --kind garden --frame 100 --component all --light day --weather ridge --sun-bearing 86 --mist 0.006 --width 1920 --samples 20 --build-only --out Tests/FirBank01/NAMEBuild
develop.py --input Tests/FirBank01/NAMEBuild --out Tests/FirBank01/NAME2048 --maps 2048
```

Add --bank-needles only on the two Change builds. For both High builds append `--sharp --camera -2.62 -.87 .11 16.72 3.17 3.114 16.72 3.17 3.114 145 11`. Use -t 3 before --python in development. No bearing override in development, no eave or separate lower spray. Both 35 mm f/6.3 views focus at 2.817216 m. Both 145 mm f/11 diagnostics use sharp focus with a recorded 19.984526 m distance. Fixed exposure −0.36 EV, no shutter or words. Reopened direction (0.069407, 0.992562, 0.100021), elevation 5.74038°. All build fields matched after development. Verified source, clock, project and RGB16 PNG digests and decoded 1920 × 804 images. Only native 4:4:4 quality 97 stripped JPEGs and this report enter Git.

[Rocky Ridge](https://polyhaven.com/a/rocky_ridge_puresky) by Greg Zaal with sky edits by Jarod Guest uses [CC0](https://polyhaven.com/license). Existing garden materials follow [Winter intake](WINTER-INTAKE.md). The procedural shoots are generated by [fir_bank.py](fir_bank.py). OSU branch and needle photographs were visual references only. No photographs or private projects included. Skills used were indy-team-rules, indy-vault, cinematic-film and verify-and-stop.
