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

For W08 first complete the ordinary [Bird08 Pose574 and Check574](VIEWS.md#compare-a-fresh-w08-study) on the same checkout including this script. Keep the checkout unchanged through measurement. The normal build receipt must pass the current source check. The same 36 mm gate, 100 mm inspection camera, f/19, sharp 1600 × 670 image, neutral isolated rig and frame must survive reopening. The grid is recalculated in both modes and checked against any stored first faces.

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
