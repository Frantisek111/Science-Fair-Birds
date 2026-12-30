# Lower shank finish comparison

**V10 selected for the next preview.** The ankle keeps its rounded crease and mottled skin. The glint on the defocused far leg draws less attention, and the near pad stays seated with a consistent contact shadow. A faint edge remains along the fold. No complete sequence or delivery change.

## What changed

I reviewed 47d48fe and ran the final REFINE.md procedure on Windows in the clean isolated Science-Fair-Birds checkout at `2de7d13ec34f0b03302cfa1c81dfedf875b4aa29` on `indy/video/frantisek111`. Used indy-team-rules, indy-vault, cinematic-film and verify-and-stop. Blender 5.1.2 ran serially with factory startup and scripts in the projects disabled. Paths are relative to the private film root.

Ran `refine.py --soften-folds` from the original `Film/V8/Shots/05.blend`, `Film/V8/Review/Animatic/audit.json` and `Private/MapV2/edit.json` into a fresh `Film/V10/Shots/05.blend`. The logged save and reopen took about 6.84 s. V10 is 44,869,346 bytes. Maximum control difference over 146 frames was 0.0. The receipt matches V9 except for the 0.13 roughness rise. Global 668–692 keeps the original V9 +0.65 stop peak and returns to unity at 682.

The independent reopen and comparison took about 2.28 s. Only Tarsus and Tarsus.001 switched slots to the shared two-user **Robin | Lower shank**. The first seven rows read X = 0 through 6 on both legs. Three nodes separate X, apply a smooth step from +0.13 through 3.4 to zero by 6.1 and add that to the existing roughness. The only removed link was the old direct roughness connection. Existing node types, input defaults and pigment and pore connections matched. At all eight test offsets the hashes of evaluated foot child mesh coordinates, scene object transforms and light colours and energies matched V9.

Inspection took about 3.28 s. The documented offsets plus 78 and 80 gave 20 active pictures, 1,280 rays and zero blocked. The 99 active pictures retained minimum margin 0.0807 and minimum line height 133.6 px. Maximum socket error was 0.0000001 scene units.

## Native test

Compared `Film/V10/Frames/Pilot64/05` against `Film/V9/Frames/Pilot64/05` at 59, 64, 73, 75, 79 and 100. V9 has no 78 or 80 pilots. As agreed, used `Film/V8/Frames/Final/05` as the earlier contact reference through 78–80. Only eight new exposures, 3840 × 1608 RGB16 master at 64 samples on RTX 4060 Laptop GPU with OptiX. The recipes matched except for the project hash. The eight new PNGs total 197,879,729 bytes. The render loop took 139.77 s, averaging 17.47 s.

Inspected native 760 × 380 crops centred at (2330,765) and (1960,480). Each pair below gives V9 → V10 full-range Rec.709 luma from the top eight bits. As in [the first comparison](REFINE-CHECK.md), measures use a fixed 15 × 15 mean and the 25–40 px surrounding median. Core counts pixels gaining at least 50 codes over V8 within radius 25. Broader sheen counts gains of at least 20 within radius 40.

| Offset | Foot and centre | Mean | Surround | Core px | Broader sheen px |
|---|---|---|---|---|---|
|73|Near 2256,736|103.7 → 97.0|56.8 → 56.5|120 → 101|547 → 541|
|73|Far 1879,373|138.9 → 109.0|50.5 → 51.1|518 → 2|1195 → 930|
|75|Near 2259,725|135.6 → 114.3|60.2 → 60.2|238 → 164|751 → 736|
|75|Far 1887,450|139.4 → 110.3|50.8 → 51.4|487 → 0|1190 → 881|
|79|Near 2274,706|161.2 → 127.9|67.6 → 68.4|464 → 204|943 → 993|
|79|Far 1895,447|128.6 → 103.4|45.5 → 45.6|426 → 0|1097 → 851|
|100|Near 2285,714|142.1 → 120.1|64.7 → 65.9|186 → 92|570 → 541|
|100|Far 1953,448|144.7 → 116.9|63.9 → 63.1|597 → 0|1556 → 1120|

At 79 the near sheen widens about 5% at the lower threshold while the bright core shrinks 56%. In fixed 61 × 61 areas around the two offset 79 centres, the brightest V10 15 × 15 mean through 78–80 was 130.3, 128.1, 128.4 near and 112.2, 108.0, 102.9 far. The near patch spreads gently as the toes wrap. No flash, lifted pad or abrupt shadow shift was visible across these three pictures. Far detail is limited by focus.

The same 256 projected points per global picture and ±15 px neighbourhood method as before gave identical V9 and V10 studio-range median stroke / median contrast / tenth percentile contrast. At 668 these were 196 / 41 / 30.5, at 673 they were 213 / 53 / 38.5 and at 682 they were 204 / 63 / 38.5. No sampled RGB channel clipped. Lettering was masked for visual inspection. These samples cover neither continuous playback nor encoded output.

## SHA-256 checks

V8 and V9 projects, V8 audit, MapV2 and both sets of 14 previous test pictures retained their pre-test hashes. The V10 project hash still matched its recipe after rendering.

| File | SHA-256 |
|---|---|
| V8 05.blend | `f2b35b97461f0c9a78315da3a1ddee8157464113041c1db6ad04a4a42d4dbba6` |
| V9 05.blend | `6a5e61e2d179c5b6cbb70b7e5898790232da085084ee64fdef72e03062bf80c2` |
| V10 05.blend | `a363e48aa4a69da84c568ba992b04e0bffc9c291f57fb268ff476c2c1c44fd2d` |
| V8 audit | `37f687f65b46bd51897e361c3f6bf9ada5d991406f396539441d36a84338b828` |
| MapV2 edit.json | `069eaec998af055800aa009fdccdf756a9bd85e87686df45e08ac009b47fa3d3` |
| V10 eight PNGs, hash of concatenated lowercase hex digests in filename order | `645d4cf51dfda59c222dd2bd2192670f6e4fc6fd592f5b41d0bb1c0a8db0dbeb` |
