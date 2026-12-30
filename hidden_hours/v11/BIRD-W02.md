# Great tit W02 | Unapproved Windows studies

**Six successful renders. The shoulder and ice still need work.** Compared at native size with [W01](BIRD-W01.md) and the reference photographs. The revised cameras change scale, angle and focus. This is a visual comparison across two revisions. It cannot isolate the effect of geometry alone.

## Head and profile

![411 head](review/bird-w02-head.jpg)

The iris is darker, the lower rim narrower and short feathers now approach the lid without covering the pupil. The cheek tapers into the bill. The nostril is distinct. The rectangular catchlight remains bright and the bill has a broad blue highlight. The eye is still more circular and evenly outlined than in [Hobbyfotowiki's photograph](https://commons.wikimedia.org/wiki/File:Great_tit_(Parus_major),_North_Rhine-Westphalia.jpg). This open eye gives no evidence about corneal clearance during a blink.

The exposed rounded shoulder pieces from W01 have given way to overlapping surfaces. A triangular grey patch breaks the olive area. Long parallel tips end like comb teeth over a black notch toward the neck. The slate coverts still read as rigid plates. Blend these rows into the mantle and vary the white tips to recover a single narrow wing bar.

![411 profile](review/bird-w02-profile.jpg)

The long primary now lies above the tail and the wider gate includes the claws. The belly rises toward the vent and a small down fringe covers the leg root. Unlike [Franklin's side view](https://commons.wikimedia.org/wiki/File:Parus_major_poised.jpg), a slot of background remains between the folded wing and tail. The pale upper borders of the long feathers form a heavy outline with repeated white wedges. Both legs overlap almost exactly in projection. The silhouette looks one-legged. The isolated bird has no branch here.

## Wing travel

![574 flight](review/bird-w02-flight.jpg)

The fans separate more clearly than W01 and the pale wrist cylinder is less conspicuous. Both tips fit the gate. The near joint is still a narrow dark strip with a hook-shaped projection and an abrupt junction at the shoulder. The underwing ends in steps. Several leftmost tips lose contrast against grey. The opposite foot is mostly hidden by the belly. [Misiuji100's braking photograph](https://commons.wikimedia.org/wiki/File:Great_tit_landing.jpg) shows unequal fan angles and separated tips. At this earlier phase the visible tail remains narrow. A single projection cannot establish bilateral clearance.

![701 fold](review/bird-w02-fold.jpg)

The near wing still hangs below the tail at this intermediate pose. Separate primary tips remain visible. A pale angular patch crosses the shoulder above a dark stripe. Both shanks and curving claws fit inside the gate but overlap. This bird-only camera omits the feeder. Check the join through the fold in motion before judging continuity.

## First grip and settling

![683 first grip](review/bird-w02-683.jpg)

A narrow contact shadow sits under the near pad. There appears to be air beneath the far pad, which is out of focus. The two rear claws are clear. The rail hides much of the opposing toes and the front clearance. The upper crop cuts the shanks. The paired white slivers between the feet and large outer deposits are conspicuously bright and flat.

![689 settling](review/bird-w02-689.jpg)

The far foot has lowered. Both visible rear digits wrap farther around the dowel and their shadows tighten. The nearer digit has regular transverse bands and an abrupt change into the dark claw. Belly feathers enter from above. Small white flecks separate near the central slivers, but defocus obscures the fracture edges. No obvious ice covers either pad centre. The images cannot certify the nominal 0.925 mm far gap at 683 or exclude hidden intersections. [W01 motion measurements](MOTION-W01.md) apply to an older revision.

Both grip logs recorded 17 frost objects, 81,528 triangles and a minimum dry half-width of 7.519 mm along the rail. Reopened each saved grip project read-only with auto-execution disabled. Subtracted each Outer 1 object's saved start from its rail-local location in millimetres. The near chip at 683 agrees with the [impact prediction](IMPACT.md). The second chip stays seated through its own cue. These displacements confirm keyed movement even where the highlights are hard to see.

| Picture | 682 Outer 1 XYZ | 684 Outer 1 XYZ |
|---:|---|---|
| 682 | 0, 0, 0 | 0, 0, 0 |
| 683 | -0.19936, -0.03054, 0.11691 | 0, 0, 0 |
| 684 | -0.40233, -0.06163, 0.22854 | 0, 0, 0 |
| 689 | -1.47015, -0.22521, 0.68623 | -0.85022, 0.12014, 0.33887 |

## Windows evidence

Clean isolated Science-Fair-Birds checkout `indy/video/frantisek111` at `6d77ca043ce116a9e891822706598e3d057b0502`. V11 Library present. Blender 5.1.2 used Cycles OptiX on NVIDIA GeForce RTX 4060 Laptop GPU, driver 617.14. Initial free resources were 8.67 GiB of 31.7 GiB RAM, 5566 of 8188 MiB GPU memory and 87.1 GiB disk. HIP discovery warned at startup. OptiX ran after reopening and all six processes exited zero. Used indy-team-rules, indy-vault, cinematic-film and verify-and-stop.

| Folder | Picture | Lens | Build and reopen s | Render s | Min available RAM MiB | Max used VRAM MiB |
|---|---:|---|---:|---:|---:|---:|
| Head | 411 | 148 mm f/14 | 9.576 | 1.428 | 7598 | 3826 |
| Profile | 411 | 105 mm f/16 | 9.609 | 1.062 | 7393 | 3726 |
| Flight | 574 | 108 mm sharp | 10.581 | 0.978 | 7385 | 3676 |
| Fold | 701 | 108 mm sharp | 9.640 | 0.959 | 7458 | 2714 |
| 683 | 683 | 100 mm f/19 | 12.837 | 2.980 | 6970 | 3800 |
| 689 | 689 | 100 mm f/19 | 13.597 | 3.124 | 7042 | 4242 |

Machine-wide readings roughly 0.75 seconds apart may miss brief peaks. Each private folder under `Film/V11/Tests/Bird02/` holds `study.json`, the kind named project (`portrait.blend`, `flight.blend` or `feet.blend`) and a six-digit PNG such as `000683.png`. Logs and memory CSVs sit alongside the folders. Verified 36 source hashes per receipt, MapV2 identity, project and RGB16 picture digests, dimensions and disabled words. The four isolated birds each had 248 objects and 228 meshes. Each grip had 462 objects, 387 meshes and three maps.

Only the report and six native-width JPEGs enter Git. Quality 97, 4:4:4 sampling, no EXIF, comments, profile or source metadata. Shared the head and 683 as technical inspections. No sequence ran.

Use [STAGE.md](STAGE.md) for the private root and Blender executable. Recorded commands follow in run order. Use fresh folders for any future comparison.

```powershell
$base = @('--background','--factory-startup','--disable-autoexec',
          '--python-exit-code','1','--python','hidden_hours/v11/stage.py',
          '--','--home',$homeFilm)
& $blender @base --out Tests/Bird02/Head --light neutral --kind portrait --component bird --width 1920 --samples 20
& $blender @base --out Tests/Bird02/Profile --light neutral --kind portrait --component bird --width 1920 --samples 16 --camera -1.546 -.602 .142 -1.546 .12 .112 -1.52 .105 .124 105 16
& $blender @base --out Tests/Bird02/Flight --light neutral --kind flight --frame 574 --component bird --width 1600 --samples 16 --sharp
& $blender @base --out Tests/Bird02/Fold --light neutral --kind flight --frame 701 --component bird --width 1600 --samples 16 --sharp
& $blender @base --out Tests/Bird02/683 --light neutral --kind feet --component grip --frame 683 --width 1920 --samples 20
& $blender @base --out Tests/Bird02/689 --light neutral --kind feet --component grip --frame 689 --width 1920 --samples 20
```
