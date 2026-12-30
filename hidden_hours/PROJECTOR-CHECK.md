# Projector copy and clean lens photograph

I verified the clean Windows Science-Fair-Birds checkout at `4f03eb9af3e6089ce5ccd4a116e7063798ce87ff` on `indy/video/frantisek111`. Paths below are relative to the private `Videos/The Hidden Hours/Film/V8` folder. I used the Indy team and vault, cinematic-film and verify-and-stop skills. Heavy work ran serially.

## Projection

The file `Delivery/Projector/The Hidden Hours - 1920.mp4` is 80,420,930 bytes. The last write was 30 December 2026 at 07:55:57 UTC and the adjacent `projection.json` completed at 07:56:55 UTC. Python and PowerShell read-back matched the recorded SHA-256 `3150997a6419b14046e71d4920f15cfa0218cb892e8f834037ea99c6d6981779`.

Before encoding I called the projection entry point with staging disabled for negative tests. The existing Delivery folder and a new path inside Viewing were rejected. MapV1 failed the two-minute edit check. A simulated incorrect map digest with MapV2 failed the viewing assembly check. Neither probe path was created.

I ran [projection.py](PROJECTION.md) with Python 3.11 and `--map ../../Private/MapV2/edit.json --viewing Delivery/Viewing --master Delivery/Master --out Delivery/Projector`. The two native movies matched [MASTER-CHECK.md](MASTER-CHECK.md) by size and SHA-256 before and after the run. Both source movie digests in the report matched, and I checked both audit digests on disk.

| Source in Delivery | Bytes | SHA-256 |
| --- | ---: | --- |
| Viewing/The Hidden Hours.mp4 | 542,351,040 | `a0658013f1a8e3c03912b2f7c928f0979046c66ffb125e388b1625f549a0e0bc` |
| Master/The Hidden Hours.mov | 8,071,344,666 | `fa8cbc5c5395401c766980c931fe40b9d53aad434dd6e4d63ebb802e094ef410` |

The master picture was scaled with Lanczos, keeping its grade and grain. The H.264 High level 4.0 picture is 1920 × 804, square pixels, yuv420p TV range, BT.709 matrix and primaries, IEC 61966-2-1 transfer. Measured video bitrate was 5,096,834 bits/s. The robin credit matched the expected metadata. Both tracks start at zero and run 120.000 seconds. All 2,880 picture timestamps and durations passed at 24 fps.

The AAC LC track is stereo at 48 kHz and 258,851 bits/s. All 5,626 compressed packets matched the viewing MP4 by ordered payload hash, signed sample time and duration. Both had 1,024 samples of priming and zero tail. The combined packet SHA-256 was `7dd027e6e1595e66f4ebcec1de947086c3c385f80b9beb977970ffba1dd1bd89`. All 5,760,000 decoded stereo sample frames matched the viewing copy exactly. Against the screening mix, offsets were zero at 748800, 2246400, 3628800 and 4896000 with correlations 0.999352, 0.999861, 0.999825 and 0.999582.

## Picture checks

At 320 × 134 across all pictures, mean absolute differences from the master were 0.37047 Y, 0.37991 Cb and 0.39777 Cr. Signed means were +0.08250, +0.07904 and +0.13310. Mean maximum local Y difference was 0.56015. Decoded brightness ranged from 9.93 to 103.76. No near-black pictures, repeated neighbours or flagged sides of the 25 cuts appeared.

I inspected 28 masked selections including the six largest whole-frame and local luma changes. The worst reduced whole-picture Y difference was 0.44286 at 1735. At output size the wing feathers and bamboo retained detail. The worst local Y difference of 0.82721 occurred at 1586. The pale eye matches the original rendered blink between open eyes at 1583 and 1589. The first snowy twig and the last title, question and František Bajgar credit remain intact. The phone at 1247 clearly shows the robin photo, species, 08:59, 12 Jan, A017 and the demonstration label. The chart at 2227 identifies 20 demonstration visits on five dates, hours 00–23 and peaks of four at 08 and 12.

The copy is ready for a real-time test in Fit mode. This file check did not establish smooth playback or audible sync on the classroom equipment. Check all 30 line changes at normal speed with audio on that system, especially contrast against snow near 668. Picture numbers start at zero.

## Clean glass photograph

I ran Blender 5.1.2 in background factory mode with auto-execution disabled, opening `Shots/07.blend` with `stills.py -- --audit Review/Animatic/audit.json --samples 384 --out "Delivery/Stills/Fine glass"`. The default offset 44 is Blender frame 45 and global picture 987. OptiX used the RTX 4060 Laptop GPU. A HIP library warning did not interrupt OptiX. The exposure took 44.16 seconds with threshold 0.025, shutter 0.34 and lens 98.8 mm.

- `Delivery/Stills/Fine glass/07 - Inside the lens.png` is a clean 3840 × 1608 RGB16 PNG of 24,121,387 bytes. SHA-256 `ea6da897fdee2d5fe2fa4768bf2c0186a1349f2446c0c12ab9a721b1053dedaf` matched the adjacent Index receipt. Credit.txt matched the original credit byte for byte.
- Camera SHA-256 `2c215bcc64e0a9a51850f84568ec66f47fa3576adc17c52b8e7be41b67d62148` matched the V8 audit before and after exposure.
- The original 48-sample file in `Delivery/Stills` retained SHA-256 `8c774d223f71d7523c75b5459f46e68c5338a0211b6d708d7320c7b28df73611`.

I repeated the [glass patch comparison](CODEC-CHECK.md) on 240 × 150 native crops. Each value is the standard deviation after subtracting a Gaussian blur of sigma 1.25 pixels from 8-bit grey.

| Centre | 48 clean | 96 clean | 384 clean |
| --- | ---: | ---: | ---: |
| 2064, 936 | 5.799 | 4.005 | 1.868 |
| 2328, 732 | 4.671 | 3.235 | 1.587 |
| 2130, 630 | 2.356 | 1.629 | 1.132 |

The clean image has no lettering. At actual size the dark glass is smoother in all three patches. Fine stippling remains at the reflection boundary. This metric includes texture as well as noise. The single exposure cannot establish motion quality.
