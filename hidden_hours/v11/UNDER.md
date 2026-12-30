# What crosses the raised wing at 574?

In the [W07 Under print](review/bird-w07-under.jpg), two pale marks interrupt the dark secondaries. Both centres at x 550, y 142 and 187 reach **Near | Greater 02**. The first is on face 326 and the second on 335. At x 540 and 562 the upper line reaches S 02, the lower S 03. The [registered ray study](FLIGHT-W07.md#under) counts 5, 12 and 3 first hits on Greater 01, 02 and 03 across the sliver grid. This establishes visibility. A covert could also show through a real gap between two remiges.

## Reopen the two saved studies

Use the isolated Windows checkout and the absolute local film home from [STAGE.md](STAGE.md). Leave the approved Bird07, Bird07Trace and Bird08 directories together under the private Film/V11/Tests. W07 needs only the first two. Each command reserves its own fresh direct child of Tests and writes only **contact.json**. Choose a new suffix for any repeat, including after a failed launch.

```powershell
$scriptPath = (Resolve-Path 'hidden_hours\v11\wing_contact.py').Path
$studyArgs = @('--background','--factory-startup','--disable-autoexec',
               '--python-exit-code','1','--python',$scriptPath,'--','--home',$homeFilm)
& $blender @studyArgs --study W07 --out Tests/Under07
```

Check the process exit and memory guard. Require the registered 394 pixel centres and 20 of 140 greater covert hits before comparison. The script checks the full [Bird07Trace/Check574/trace.json digest](FLIGHT-W07.md#read-only-receipt). That record binds the W07 camera receipt, both projects, edit and Under PNG. Its source is the historical build at `0efcdb3`.

The [W08 control](BIRD-W08.md) ran on `c133a73`. Its original commands below describe a completed run. Keep Bird08 and Under08 intact. For a new W09 or later comparison first complete the ordinary [Pose574 and Check574](VIEWS.md#compare-a-fresh-w08-study) on one checkout including this script, replacing the study number throughout. Keep the checkout unchanged through measurement. The normal build receipt must pass the current source check. The same 36 mm gate, 100 mm inspection camera, f/19, sharp 1600 × 670 image, neutral isolated rig and frame must survive reopening. The grid is recalculated in both modes and checked against any stored first faces.

```powershell
& $blender @studyArgs --study W08 --out Tests/Under08
```

Only the selected Check574/Views.blend opens, with scripts disabled. The probe never requests a render or saves a scene. Keep the private JSON on the workstation. Record the actual Windows revision, input and report digests, sampled resource limits and any failures with the comparison.

## Follow a visible tip

1. Compare `slivers` by pixel. The fixed 10 × 14 grid runs from x 526 to 590 and y 115 to 215. `sliver_ratio` counts near greater first hits divided by 140. This is a sample fraction. The grid has uneven spacing. For each former greater hit with a current surface, `original_vane` follows that same named feather on the current rig. A positive `behind_mm` places it farther along the camera ray, while null means its continuous sheet misses.
2. Read `first_hits` for current Greater and Palm lining samples across all 394 rays. `first` gives the evaluated triangle, polygon, part and interpolated shaft station on that exact first polygon. The two W07 centres have local X about 19.76 mm. Barbs lean towards the tip, so use the **Barb field** station divided by 11.7 for distance from the root, and `ratio` for its fraction of the labelled shaft length.
3. `closest` and `s02` give unsigned point-to-surface distances in thorax millimetres. `layers` gives the first ray hit per remex in depth order. Both use the continuous web, outer rim and shaft with loose strips removed. The ray runs from the saved eye through the scene hit rounded to 0.0001 mm. Depth differences within ±0.002 mm are uncertain. A result marked ahead warrants review of the edge, ray and rounding. An empty list can indicate an opening in this set of remiges.

## Rank the crossings

The study tests 304 possible feather pairs at one pose. Each wing contributes Greater 01–04 and Palm lining 01–04 against all nine secondaries and ten primaries on that side. A box gap over 0.001 mm in any axis skips the detailed test. `totals` separates the two wings and each tract combination. `external_pair_ratio` is the fraction of those possible pairs with at least one finite crossing between solid webs or stems beyond their common roots.

The [finite section routine](check_clearance.py) works in batches of at most 1,024 triangle pairs. Each triangle must reach more than 0.0001 mm to both sides of the other's plane. Their clipped sections must then share more than 0.0001 mm of line. `plane_only` is the subset of `unresolved` that passed the plane test alone. Grazing, coplanar and sub-tolerance contacts remain unresolved. Absence of a crossing gives no measured positive clearance.

| Finite class | Interpretation |
|---|---|
| `shared_root` | Both endpoints on both shafts fall within the first 31%, where the web grows from its insertion. |
| `external_loose` | Outside the shared root, at least one strip is a constant-station barb or a tapering fringe with paired station and width labels. |
| `external_rim` | Only continuous surfaces meet, with at least one triangle entirely in the outer 4% of the labelled half-web. |
| `external_core` | Web or shaft against web or shaft, outside the shared root. |

`overlaps` lists only pairs returned by the triangle trees. Review external core crossings first. `same_face` counts segments on a photographed short-feather polygon with the partner behind on a sampled ray. `closest_external` measures distance from a sampled point to the nearest such pair's external core segment. Compare its witness with the section endpoints, especially for Greater 02 against S 02 and S 03. A crossing elsewhere on that face can be invisible at the sampled centre.

Each section gives both shaft ranges, part names and its longest segment. The tip class begins when the short feather reaches 75% along its shaft. The 31% and 75% boundaries are review aids. Segment length measures the shared line. Penetration depth remains unknown. Compare both [flight cameras](PLUMAGE.md#covering-the-open-wrist) before accepting a correction. The study leaves other feathers and between-frame motion open.

## Measure the turn over the first primary

The W08 rig reduced broad crossings from 28 pairs to three. None of the 140 sliver probes still sees the wrong side of a greater covert. However the first primary crosses both outermost greater shafts and the near second web. The far outer rim also touches P02. [The next trial](PLUMAGE.md#turning-the-outer-bar-over-the-hand) changes the two deployed coverts.

For the first new study use **Tests/Bird09/Pose574** and **Tests/Bird09/Check574** with `--trace` on the views command. The new comparison still reads the original W07 trace. It also checks the build, camera and the current 394 probe results. Use the same Windows arguments defined above.

```powershell
& $blender @studyArgs --study W09 --out Tests/Under09
if ($LASTEXITCODE) {throw 'Inspect the W09 wing measurement'}
```

W09 and later reports add eight entries under `wrist`. Compare the first two greater coverts with the first two primaries on each side, even if the sheets no longer intersect. Each sample starts from a vertex or a triangle centre at or beyond 60% along the short shaft. Include the web, rolled rim and rachis. Leave loose strips to the original triangle search. At each sample cast from 8 mm above to 8 mm below along the actual local Z axis of the short feather transformed into thorax space. Measure the first primary surface on that line.

* Positive `gap_mm` places the short feather above the primary. A value inside ±0.002 mm counts as grazing. A more negative gap counts as below. The minimum records the station, position, primary face and amount of the trial rise at that point. The amount takes account of the fold key and interpolates the three vertex displacements at a triangle centre.
* A miss can be an edge or a separation outside the sampled range. A null minimum means no comparable surfaces were hit. Always report the hit count with the minimum. The directional gap is local to a moving axis. A single number cannot establish the clearance of the rest of the web.
* Read the eight entries alongside the original 304 pairs and the sliver sightings. Preserve counts and endpoints for any surviving crossings, including shaft, rim or loose barbs. Inspect the band on the opposite wing, any dark slit at the half-fold and the complete wrist through motion before acceptance.
