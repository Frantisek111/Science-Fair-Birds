# Great tit W03 | Windows technical inspection

**Nine clean studies.** The shoulder covers more of the folded wing and the frost now breaks into separate grains. The wing joint in flight and the repeated feather and scale edges still warrant work. These are isolated diagnostics.

## Portrait at 411

![Head](review/bird-w03-head.jpg)

The [W02](BIRD-W02.md) comb ends and exposed shafts are much less apparent. Olive feathers now run into a patch of slate blue. A smooth olive patch remains high on the back. A dark shelf runs below the blue with a stepped end toward the neck. The white bar still forms a chain of similar scallops. Compare the flatter transition in [Franklin's side view](https://commons.wikimedia.org/wiki/File:Parus_major_poised.jpg).

The bill has a narrow pale edge, readable nostril and fine longitudinal shading. A broad highlight persists. The cheek breaks into fine strands against the hood. The round lid and rectangular lamp reflection remain prominent compared with [Hobbyfotowiki's eye detail](https://commons.wikimedia.org/wiki/File:Great_tit_(Parus_major),_North_Rhine-Westphalia.jpg). No blink was tested.

![Profile](review/bird-w03-profile.jpg)

The profile shows a smooth belly taper and an uninterrupted tail silhouette. The near foot largely hides the far one. The long shank and hooked tips read clearly. The parallel layers of the closed wing are unusually even, with pale seams near the tail.

![Oblique front](review/bird-w03-front.jpg)

The additional angle separates both shanks and rear talons. It remains largely side-on and shows only one eye. A dark gap persists beneath the forward shoulder edge.

## Flight and fold

![Flight at 574](review/bird-w03-flight.jpg)
![Underside at 574](review/bird-w03-under.jpg)
![Folding at 701](review/bird-w03-fold.jpg)

The fans fit the frame and separate at unequal angles, a feature also visible in [Misiuji100's landing photograph](https://commons.wikimedia.org/wiki/File:Great_tit_landing.jpg). At this earlier phase the tail remains narrow. The near wing has a thin dark support and hook-shaped projection as in W02. The far wrist has a small projecting tip. Several pale primaries nearly disappear against grey. No obvious blue shoulder patch remains on the uncovered olive flank.

Under shows three forward digits and one opposing digit on each foot. Both sets of points curve, with the far foot largely in shadow. The near shank meets the yellow feathers abruptly. This crop excludes the axilla and wrist. At 701 the near fan still hangs below the tail. A raised olive strip and an angular pale shoulder corner stand apart from the darker feathers. A still cannot settle continuity through the fold.

## Rail at 683 and 689

![First contact](review/bird-w03-683.jpg)
![Settling](review/bird-w03-689.jpg)

At 683 the near pad casts a thin dark contact shadow and the far pad appears raised. The far foot is soft. At 689 both rear digits wrap down with tighter shadows. The near tip curves back toward the rail. The lifted scale edges vary in width, but the repeated dark bands and abrupt switch to smooth horn remain conspicuous. The rail hides most forward toes in this pair. W02's parallel white strokes have broken into small clusters with wood visible between grains, closer to the [wooden rail reference](https://all-creatures.org/pica/frost-05a.html). Defocus still merges the smaller chips.

![Sharp forward claws at 689](review/bird-w03-toes.jpg)

The sharp angle shows three forward digits per foot, partly superimposed tips, raised scale edges and fine airborne fragments on the outside of the rail. The forward claws clear the lip in projection. The rear claws are obscured here. The scale plates still look rather square. The images cannot certify the nominal 0.925 mm far gap at 683 or exclude concealed intersections between digits, ice and wood.

## Reopened frost

Read all three saved grip projects with automatic execution disabled. Each has 17 frost objects, 814 fixed roots, 19,457 vertices and 35,062 triangles (W02 had 81,528 triangles). The stored minimum dry half-width is 7.74976 mm against the required 7 mm and W02's 7.519 mm. Near, central and far fixed peaks are 0.74392, 0.33124 and 0.51058 mm above the rail. All 15 moving objects have seated spans crossing zero, with bottoms −0.11187 to −0.04105 mm and tops +0.08611 to +0.26068 mm. These [rail measurements](IMPACT.md) describe the seats and reserved lanes, not minimum distances to individual toes.

Sought backwards across the available handles. Rail-local displacement in mm equals 1000 times location minus starting position in metres, with subtraction before scaling. The Outer 1 fragments repeat the W02 offsets at 682, 683, 684 and 689 to five decimals despite the new seats. The two 689 cameras agree at all three sampled pictures.

| Picture | 682 Outer 1 XYZ | 684 Outer 1 XYZ |
|---:|---|---|
| 682 | 0, 0, 0 | 0, 0, 0 |
| 683 | −0.19936, −0.03054, 0.11691 | 0, 0, 0 |
| 684 | −0.40233, −0.06163, 0.22854 | 0, 0, 0 |
| 688 | −1.25090, −0.19163, 0.61069 | −0.67619, 0.09555, 0.28793 |
| 689 | −1.47015, −0.22521, 0.68623 | −0.85022, 0.12014, 0.33887 |
| 690 | −1.69065, −0.25899, 0.75214 | −1.02493, 0.14483, 0.37996 |

## Windows record

Clean isolated Science-Fair-Birds checkout `63c0357ad00cb19926a8b5554be4146d2250e56c`, Windows, V11 Library present. Blender 5.1.2 Cycles OptiX, RTX 4060 Laptop GPU, driver 617.14. Free / total MiB at start were 9249 / 32454 RAM, 9141 / 58433 commit, 5974 / 8188 GPU. Free disk 92403888128 bytes. All nine commands and the read-only inspection exited zero. No split or texture cap required. Guards retained at 1024 MiB available RAM or free commit and 8100 MiB GPU use. System-wide sampled extremes may miss short spikes.

| Folder | Wall s | Render s | Min RAM free MiB | Min commit free MiB | Peak GPU MiB |
|---|---:|---:|---:|---:|---:|
| Head | 41.25 | 2.797 | 7674 | 6224 | 3056 |
| Profile | 41.55 | 2.273 | 7791 | 7166 | 2472 |
| Flight | 42.22 | 2.204 | 7838 | 6320 | 3022 |
| Fold | 40.97 | 1.783 | 7668 | 5521 | 2822 |
| 683 | 53.42 | 6.135 | 7255 | 5152 | 3456 |
| 689 | 53.91 | 6.234 | 7215 | 4709 | 3862 |
| Front | 41.45 | 2.528 | 7703 | 5688 | 3462 |
| Under | 41.28 | 2.103 | 7597 | 6040 | 3024 |
| Toes | 52.83 | 5.690 | 7180 | 5150 | 3456 |

Each private folder under `Film/V11/Tests/Bird03/` contains the kind's blend, six-digit RGB16 PNG and study.json. Logs and memory CSVs sit alongside the folders. The read-only check took 9.33 s and wrote inspect.log. Verified each project, picture, source and MapV2 digest. The six repeated cameras match W02 in frame, lens and position, exposure, light, sharp flag and image settings. Shutter zero. Review copies are native 1920 × 804 or 1600 × 670 JPEGs, quality 97, 4:4:4, descriptive metadata removed.

```powershell
$base = @('--background','--factory-startup','--disable-autoexec',
          '--python-exit-code','1','--python','hidden_hours/v11/stage.py',
          '--','--home',$homeFilm)
& $blender @base --out Tests/Bird03/Head --light neutral --kind portrait --component bird --width 1920 --samples 20
& $blender @base --out Tests/Bird03/Profile --light neutral --kind portrait --component bird --width 1920 --samples 16 --camera -1.546 -.602 .142 -1.546 .12 .112 -1.52 .105 .124 105 16
& $blender @base --out Tests/Bird03/Flight --light neutral --kind flight --frame 574 --component bird --width 1600 --samples 16 --sharp
& $blender @base --out Tests/Bird03/Fold --light neutral --kind flight --frame 701 --component bird --width 1600 --samples 16 --sharp
& $blender @base --out Tests/Bird03/683 --light neutral --kind feet --component grip --frame 683 --width 1920 --samples 20
& $blender @base --out Tests/Bird03/689 --light neutral --kind feet --component grip --frame 689 --width 1920 --samples 20
& $blender @base --out Tests/Bird03/Front --light neutral --kind portrait --component bird --width 1920 --samples 20 --camera -1.35 -.575 .149 -1.546 .12 .112 -1.52 .105 .124 105 16
& $blender @base --out Tests/Bird03/Under --light neutral --kind flight --frame 574 --component bird --width 1600 --samples 16 --sharp --camera -.490 -.212 .028 -.391 .016 .138 -.391 .005 .134 100 19
& $blender @base --out Tests/Bird03/Toes --light neutral --kind feet --frame 689 --component grip --width 1920 --samples 20 --sharp --camera .057 -.184 .100 .001 -.003 .0015 .005 -.011 -.002 100 19
```
