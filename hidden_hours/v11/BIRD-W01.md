# Great tit W01 | Unapproved technical inspection

**Revise the wing before approval.** All three Windows studies built, reopened and rendered successfully. The shoulder and wrist remain conspicuous through the plumage. The neutral background isolates the bird. It supplies no branch, contact shadow or garden lighting.

Clean isolated Science-Fair-Birds checkout `indy/video/frantisek111` at `2bf9a7a8205ed45d54c6ffbf8e2cf9ce56afc2bd`. Verified the private V11 Library and MapV2 before use. Blender 5.1.2, Cycles OptiX, NVIDIA GeForce RTX 4060 Laptop GPU, driver 617.14. A HIP library discovery warning appeared at startup. OptiX was detected and selected again after reopening each project. No render failed. Used indy-team-rules, indy-vault, cinematic-film and verify-and-stop.

## Visual review at full width

![Head at picture 411](review/bird-w01-head.jpg)

**Head, 411.** The pupil and catchlight are clear of barbs. The broad brown iris, rectangular reflection and continuous bare rim make the eye stand out much more than in [Hobbyfotowiki's photograph](https://commons.wikimedia.org/wiki/File:Great_tit_(Parus_major),_North_Rhine-Westphalia.jpg). Break up the rim and soften the light reflected in the cornea. The cheek narrows toward the bill and retains fine strands. Its nearly parallel streaks and sawtooth upper edge need more variation. The crown is tall and round. The bill has a very smooth bright ridge. At lower left the pale olive and slate shoulder forms protrude through angular feather ends. The close framing cuts the body by design.

![Resting profile at picture 411](review/bird-w01-profile.jpg)

**Profile, 411.** Compare [Francis Franklin's side view](https://commons.wikimedia.org/wiki/File:Parus_major_poised.jpg) and the higher rear view above. Both show a compact arm with a single narrow pale bar. Here the white covert ends look like separate blocks underneath a smooth blue roll. A long pale diagonal competes with the bar. The lowest broad primary projects down past the rump, leaving a large wedge between wingtip and tail. Seat the leading forms inside the feather layers, overlap the tertials and bring the long tips alongside the tail. The yellow breast and dark bib read clearly, but the lower belly has a hard straight underside and an abrupt leg junction. The two legs overlap in projection and the specified gate clips the toes. Foot symmetry and grip remain unverified.

![Flight at picture 574](review/bird-w01-flight.jpg)

**Flight, 574.** The bird occupies approximately x 457–743 and y 94–356 from the top left. Neither wingtip nor the tail clips the gate. The two raised fans overlap above the head with slightly different heights and spacing. A pale upright wrist and dark rounded shoulder show between the fans. The underwing ends in abrupt steps and several primary tips merge into the grey background. The tail appears as a thin edge. [Misiuji100's landing photograph](https://commons.wikimedia.org/wiki/File:Great_tit_landing.jpg) shows unequal wing angles, separated outer tips and a lowered tail fan under braking. This is an earlier flight phase. Check the fan and left/right clearance from another angle in a later motion test. One projected frame cannot resolve hidden intersections or stroke symmetry.

## Reproduction and measurements

Follow [STAGE.md](STAGE.md) with the private film root. Run one command at a time with a fresh output directory for every future study. Preserve the three originals under `Film/V11/Tests/Bird01/`.

```powershell
$base = @('--background','--factory-startup','--disable-autoexec',
          '--python-exit-code','1','--python','hidden_hours/v11/stage.py',
          '--','--home',$homeFilm,'--component','bird','--light','neutral')
& $blender @base --out Tests/Bird01/Head --kind portrait --width 1920 --samples 20
& $blender @base --out Tests/Bird01/Profile --kind portrait --width 1920 --samples 16 --camera -1.546 -.511 .148 -1.546 .12 .123 -1.52 .105 .124 110 16
& $blender @base --out Tests/Bird01/Flight --kind flight --frame 574 --sharp --width 1280 --samples 12
```

Hero detail, denoising on, shutter zero, exposure -0.36 EV and threshold 0.023. Each scene contained 240 objects and 220 meshes. Each folder retains its own `study.json`. The two portraits use `portrait.blend` and `000411.png`. Flight uses `flight.blend` and `000574.png`. Verified each project and RGB16 PNG against its receipt, the MapV2 digest and all 19 source hashes. Checked that words were disabled. The review copies are full-size JPEGs at quality 97 with 4:4:4 sampling, no EXIF, comments, colour profile or source metadata. Only these three copies and this report enter Git.

| Folder | Pixels | Samples | Lens | Build and reopen s | Render s | Min available RAM MiB | Max used VRAM MiB |
|---|---|---:|---|---:|---:|---:|---:|
| Head | 1920 x 804 | 20 | 148 mm f/13 | 7.173 | 1.934 | 8126 | 3317 |
| Profile | 1920 x 804 | 16 | 110 mm f/16 | 6.657 | 1.210 | 8214 | 2803 |
| Flight | 1280 x 536 | 12 | 94 mm, defocus off | 6.570 | 0.990 | 8154 | 2679 |

Before launch, Windows reported 31.7 GiB physical memory with 8.96 GiB available, 87.7 GiB disk free and 5565 of 8188 MiB GPU memory free. Each study has a sibling console log and CSV named after its folder. Columns record elapsed seconds, available physical MiB and total device MiB in use. These are machine-wide samples about one second apart. Short peaks may be missed. No sequence or final-quality render ran.
