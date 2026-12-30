# Landing pilot comparison

I favour V9 for shot 05. It softens the hard join behind the near pad, keeps the contact shadow and improves the weakest snow contrast. The fold still has a visible edge. A brighter glint follows each ankle, particularly the out-of-focus far one. At native size it looks like a wet scale catching light. I saw no continuous white seam, detached foot or abrupt colour change among the samples. If the glint draws attention in motion, try softening the response around shank rings 2–4. Hold for selection. V8 remains the delivered film.

## Source and receipt

Windows, clean isolated Science-Fair-Birds on `indy/video/frantisek111` at `8227ac36a3a51ec45c43e3ba5cf9aaf94abcd2ee`. Used indy-team-rules, indy-vault, cinematic-film and verify-and-stop. Review 76 preceded execution. Ran the REFINE.md procedure serially in Blender 5.1.2 with factory startup and auto-execution disabled. Paths below are relative to the private film root.

- `Film/V8/Shots/05.blend` SHA-256 `f2b35b97461f0c9a78315da3a1ddee8157464113041c1db6ad04a4a42d4dbba6` matched `Film/V8/Review/Animatic/audit.json`. Used `Private/MapV2/edit.json`. Rechecked these three hashes and the aggregate of the 14 baseline PNG hashes after the trial. All unchanged.
- Fresh `Film/V9/Shots/05.blend` saved and reopened in 6.564 s, 44,865,488 bytes, SHA-256 `6a5e61e2d179c5b6cbb70b7e5898790232da085084ee64fdef72e03062bf80c2`. Maximum control difference 0.0 across 146 pictures including camera, focus, page placement, visibility, fades, joints and shape keys. The finish receipt names Toe.003, Toe.007, Tarsus and Tarsus.001. Both saved shank modifiers project along negative local Z onto their own cushions, ABOVE_SURFACE offset −0.00062, enabled in viewport and render.
- Existing destination rejected with exit 1. Substituting `Film/V8/Delivery/Viewing/audit.json` at a fresh destination also exited 1 for missing animatic receipt for camera 01. No probe blend created. Saved V9 size, timestamp and hash unchanged.

## Contact and movement

Offsets are zero-based. Add 609 for global picture and one more for the edit frame. Inspection took 3.225 s at offsets 0, 11, 50, 59, 60, 62, 64, 65, 72–76, 79, 82, 90, 100, 101 and 145. All 1,152 rays clear across 18 active samples at 64 each. Across 99 active pictures minimum margin 0.0807 and minimum native line height 133.6 px. Maximum socket error 0.0000001 scene units. Near grip at 73, far at 75. Far gap fell from 0.026 through 0.013 to zero at 73–75.

Evaluated both files at every offset 72–100 in 3.201 s. Minimum vertex distance to the rail cylinder was +0.00003516 for both pads, +0.0142041 near and +0.0166425 far for the first eight shank rings, and −0.000000003 at worst for the rear digits, within numerical tolerance. This tests sampled mesh vertices against the analytic rail. Pads stayed fixed after 75. Largest post-grip shank steps were 0.0070788 near and 0.0070055 far into 95 in both versions. Largest frame-to-frame change in the V9 minus V8 displacement was 0.0023676 near and 0.0024418 far at 95. No new jump in peak motion. Seeking 100, 79, 75, 73, 72, 100 reproduced vertex positions exactly.

## Native comparison

Compared `Film/V9/Frames/Pilot64/05` against `Film/V8/Frames/Final/05`. Master recipes matched except source hash. RTX 4060 Laptop GPU, OptiX, 64 samples, 3840 × 1608 RGB16 at offsets 59–65, 72–76, 79 and 100. All 14 PNGs totalled 346,865,983 bytes. Render loop 247.272 s, mean 17.662 s, process 250.149 s.

Native 760 × 380 crops centred at (2330,765) near and (1960,480) far, origin top left. At 73, 79 and 100 the near pad stayed at (2323,772), (2332,757) and (2361,756). The rear toe now flows into the cushion with a shallower crease. The lower shank flares slightly. Far detail is limited by depth of field.

Glint values below use full-range 8-bit Rec.709 luma from the top bytes of the crops. Each centre tracks the strongest 15 × 15 mean increase around the fold. Surround is the V9 median at radius 25–40 px. Area counts pixels gaining at least 50 codes within radius 25.

| Offset | Foot | Centre | V8 → V9 mean | Surround | Area px |
|---|---|---|---|---|---|
|73|Near|2256,736|57 → 104|57|120|
|73|Far|1879,373|66 → 139|51|518|
|79|Near|2274,706|74 → 161|68|464|
|79|Far|1895,447|64 → 129|45|426|
|100|Near|2285,714|76 → 142|65|186|
|100|Far|1953,448|76 → 145|64|597|

Of 225 pinhole rays per patch at 79, near/far hits on zero-based rings 2–3 were 127/121 and on 3–4 were 98/103. One far ray hit Toe.007. Rings 2–3 dominated at all seven contact samples. These identify the visible surface approximately because the lens also blurs neighbouring surfaces.

## Snow exposure

The page spans 668–692. Shot Blender frames 59, 60 and 74 key strength 1, 1.569168 (+0.65 stop) and 1. Reused the 256 projected stroke points per picture from the earlier test, mapping preview coordinates to (3x+1, 3(535−y)+1). Rounded RGB16 Rec.709 luma to studio codes 16–235. Contrast subtracts the local minimum within ±15 native pixels at 3 px intervals. Each pair is V8 → V9.

| Global | Median stroke | Median contrast | 10th percentile contrast |
|---|---|---|---|
|668|186 → 196|31 → 41|21 → 30.5|
|669|194 → 205|41 → 52|28 → 38|
|670|200 → 210|47 → 57|31 → 41|
|671|203 → 213|42 → 52|30 → 40|
|672|204 → 213|43 → 52|30 → 39|
|673|204 → 213|44 → 53|29.5 → 38.5|
|682|204 → 204|63 → 63|38.5 → 38.5|

No sampled channel clipped. Mean signed shifts in bands 6–30 px above and below the box stayed within 0.004 code over the snow, with no evidence of broad glow. Contrast still bottoms out at the entrance. The gain tapers to one extra median code at 681 and none at grip. Lettering was masked in visual comparisons for privacy. These are native PNG measurements and geometry checks. They do not establish encoded readability, exclude a narrow halo or verify continuous playback between samples. No whole shot, encode or replacement performed.
