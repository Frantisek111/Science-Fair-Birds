# Does the white wing bar clear the moving hand?

I compared the Windows [W08 Under](review/bird-w08-under.jpg) and [W09 Under](review/bird-w09-under.jpg) prints at 574. The dark secondary row is continuous in both. The upper white tip rises from its neighbours in W09 with a darker slit below. At x970 and x980 the first pixel above L140 in the measured strip moves up by 16 and 18 pixels. The hook is also visible at the far end of the bar in [Flight](review/bird-w09-flight.jpg). At [701](review/bird-w09-side701.jpg) a dark line remains below the stepped blue feathers above the thumb. Its depth is unclear from that angle.

[W09](BIRD-W09.md#raised-wrist-at-574) on `a7cc87b` found zero triangle overlaps in 304 pairs and zero greater sightings in 140 silhouette probes at 574. The smallest measured directional gap was 0.317786 mm on Near Greater 02 against P01, with 90 hits. Both G02/P02 comparisons missed all 615 samples. The [new turn](vane.py) spreads the lift over five feathers. Use fresh results to see what happens as the hand rotates relative to the forearm.

## Windows controls

Use the isolated Windows checkout, guard and private film home from [STAGE.md](STAGE.md). Run each job separately under the lead’s supervision. Use a fresh direct child of Film/V11/Tests on each attempt. Keep the edit, projects and reports private. This script makes no pictures and needs no previous bird study.

```powershell
$scriptPath = (Resolve-Path 'hidden_hours\v11\wing_sweep.py').Path
$sweepArgs = @('--background','--factory-startup','--disable-autoexec',
               '--python-exit-code','1','--python',$scriptPath,'--','--home',$homeFilm)
& $blender @sweepArgs --frames 574 --out Tests/Wrist574
if ($LASTEXITCODE) {throw 'Inspect the static wrist control'}
```

Compare this control to [wing_contact.py](UNDER.md#measure-the-turn-over-the-first-primary) on the **same checkout** with the corresponding fresh [Pose574 and Check574](VIEWS.md) and sealed W07 trace. For W10 use the existing Under10 receipt from that job, or run the camera measurement once if pending.

```powershell
$underPath = (Resolve-Path 'hidden_hours\v11\wing_contact.py').Path
& $blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python $underPath -- --home $homeFilm --study W10 --out Tests/Under10
if ($LASTEXITCODE) {throw 'Inspect the Under comparison'}
```

Sum the eight tract totals in `contact.json` for comparison with `control`. Match candidate, finite, unresolved, shared root, loose, rim, core and affected pair counts. Compare all eight `wrist` entries by both names, including hits (vertices plus centres minus misses), misses, below, grazing, minimum face, station and gap. Investigate different hits or a change beyond ±0.002 mm before interpreting motion. W09 values describe the earlier geometry. Only the camera study measures the 140 sliver probes and the rest of the 394 rays.

## Motion selections

The [motion clock](motion.py) integrates animal time at changing rates. These absolute pictures sample the opening after launch at 489, rise into the high wrist, reversal and loaded primaries around 579, braking across the 608/609 cut, first and second contact, body compression and settling. Inspect the reported phase and actual hand rotations on both sides. Start with the integer selection and check timing and free memory before the narrower shutter run.

```powershell
& $blender @sweepArgs --out Tests/WristBeat --frames 489 492 501 564 570 573 574 575 579 587 608 609 640 682 684 689 701 710 719
if ($LASTEXITCODE) {throw 'Inspect the selected poses'}
```

```powershell
& $blender @sweepArgs --out Tests/WristPass --frames 573 574 575 --shutter .22 --steps 2
if ($LASTEXITCODE) {throw 'Inspect the shutter samples'}
```

Choose one or more distinct integers from 480 through 719. Zero shutter builds native keys from one picture before the first selection through one after the last. A nonzero shutter up to one picture builds each touched [take](ANGLES.md) separately with both handles, even for one selected picture. The pass runs from 537 through 609 including handles. Two steps measure −0.11, 0 and +0.11 for a 0.22 shutter. Four steps add the two half offsets. A shared shutter edge belongs to each requested picture. Repeat 574 at offset zero across these three runs to check agreement.

## Reading the evidence

The study builds [anatomy](anatomy.py) and the hero [wing and tail actions](wing.py) directly. It omits the body groom, extra rump coverts, set, lighting and cameras. Every selected slot records all evaluated world vertices of 56 feathers before saving. The temporary numerical stream spills to the private folder above 48 MiB. After a scripts-disabled reopen, a maximum displacement over 0.0005 mm stops the run. Review any drift near the 0.0001 mm transverse threshold. All triangle and ray evidence comes from the reopened geometry.

| Per slot | Short feathers on each wing | Partners on that wing | Pairs |
|---|---|---|---|
| `control` | Greater 01–04 and Palm lining 01–04 | S01–09 and P01–10 | 304 |
| `g05` | Greater 05 | S01–09 and P01–10 | 38 |

* **summary.json** records source, clock, project and trace hashes, build, snapshot and save/reopen times, elapsed seconds per slot and overall. Record the Windows revision, exit, paths, memory and timing with the comparison. `complete` means the requested samples were measured. Totals sum observations across slots. Within each set, `longest` gives the longest finite section and longest external core section when present. `least_signed` retains the lowest measured directional hit. An empty minimum leaves that comparison open.
* **poses.jsonl** keeps one record per slot. The analytic clock labels the action, while the evaluated elbow and wrist positions, hand basis in the forearm and P01 load describe native motion. Inspect the eight signed comparisons before interpreting a low minimum. Each uses the short feather’s local Z over the primary sheet within ±8 mm. Negative beyond the grazing band means below. A miss can lie beyond the web or the ray interval.
* Reuse the [finite section classes](UNDER.md#rank-the-crossings). A box gap over 0.001 mm skips a pair. The remaining triangle trees feed finite clips in batches of at most 1,024. `overlap_pairs` counts tree hits and `external_pairs` counts pairs with a core crossing beyond the shared root. For a correction give the side, both names, slot, web or shaft, both station ranges and the longest segment’s faces and endpoints in thorax mm. Its length measures a shared line. Penetration depth, visibility, unsampled instants and contacts with other tracts remain open.
