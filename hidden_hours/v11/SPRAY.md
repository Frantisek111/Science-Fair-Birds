# A fir reflected in the feeder

[Arc at 243](review/garden-w06-arc.jpg) shows two dark pockets above the grain.
The [installed feeder photographs](refs/BAMBOO.md) show how reflections can
describe the glazing. Look for a small broken edge moving through those pockets
as the camera crosses the cabinet. Keep the two crests, the objective and the
dark tray easy to read. A bright line pinned to the glass would fail the study.

## Physical set

The optional `--fir-spray` study adds one limb at the fork of the existing
silver fir. Its five editable meshes sit in **04b  •  Drooping silver fir**.
Move **Silver fir  •  Low arm** about the buried joint to carry the shoots,
needles, rime and crystals together. The same sweep carries the bark into the
young wood. The branch draws on the garden's materials, including its woodland
bark treatment, and uses an independent seed of 746193. The original fir and
the falling snow have already been built when [spray.py](spray.py) runs.

Compare the two ranks and the lighter undersides with [Oregon State's silver
fir](https://landscapeplants.oregonstate.edu/plants/abies-alba). The shared
garden builder shapes folded needles 15–30 mm long and 1.5–2 mm wide. Judge
the size and support of the broken caps against the [winter references](refs/GARDEN.md).

## Matched Windows pairs

Use the [two-process procedure](STAGE.md#when-the-garden-leaves-too-little-committed-memory)
on one integrated Windows revision. Start with Arc 243. For each pair make a
fresh control with the additional limb absent and a fresh build with only
`--fir-spray` added. Keep [eave placement](LIGHT.md), sky, returns, focus and
exposure identical. Compare any eave change separately with the limb held fixed.
Use distinct private build and print folders, with the same development options.

```text
stage.py   --component all --light day --weather veil --width 1920 --samples 20 --exposure -.36 --shutter 0 --build-only
develop.py --maps 2048
```

These are geometric estimates from the camera and two wood centres. Check
the reopened measurements before inspecting the native 1920 × 804 pairs.

| Study | Additional stage arguments | Where to look |
|---|---|---|
| Arc 243 | `--kind product --frame 243 --opening-route dawn` | On the left slide the heel and tip should span Y/Z 53/275 to 76/268 mm, around (741,167) to (702,180) px. Inspect the dark recess, bead shadows and grain directly below. |
| Arc 257 | `--kind product --frame 257 --opening-route dawn` | Look across the upper right slide around −85/265 to −60/259 mm. Check that the diagonal clears the irregular crest. |
| Pane | `--kind product --frame 243` | This lower 64 mm angle places the same reflection across left grain at Z 147–151 mm. Reject a milky veil or loss of individual hulls. |
| Day | `--kind garden --frame 100` | Keep the left edge, the approach past the fir and the lower windows clear. Check the nearer end of the move at 0 before retaining the branch in motion. |
| View | `--kind capture --frame 1068` | Check the direct tip near (796,320) px against the shoulder, the clear eye outline and the existing trunk. Keep the current phone photograph intact. |

Compare the [W06 crop coordinates](GARDEN-W06.md) for lower grain, the door,
roof and snow bank within each new pair. Record the revision, first hits, matched
crop differences, peak memory, timings and private paths. Inspect the full picture
at viewing size too. The reflection may disappear under defocus or roughness.
Keep the option off if the comparison shows no gain or if the fir crowds a cut.

## Reading the reopened survey

* The triangle counts cover only the five new meshes. Check that the fork centre
  is inside the existing trunk, deeper than the 21 mm guard around the first ring.
  The eight probes use actual ring averages and one vertex on the central rime.
* For eye C, mark B and outer plane X = 116 mm, the fraction along the line to
  the mirrored mark is `(X − Cx) / (2X − Bx − Cx)`. Interpolate Y and Z by
  that fraction. `yz_mm` is recorded even if the ray misses both slides.
  `direct_px` and `pane_px` use the saved gate with (0,0) at the upper left
  pixel centre. Off-screen coordinates are retained. Null pixels lie outside
  the lens depth range.
* `direct_first` identifies the first mesh towards an on-screen branch point.
  `to_slide` records the first hit towards an on-screen flat-pane point. Only
  a matching slide face within 20 µm continues to `from_slide`. Look for a
  fir surface there. `before_mark_mm` gives the lead of that hit over the wood
  centre or rime vertex. Needles can legitimately hide their own stem.
* `lower_box_candidates` tests each mesh box against the direct and reflected
  paths for both slide bottoms, Z 20–55 mm. A listed mesh needs inspection.
  Empty lists rule out a geometric crossing in this flat model. The conservative
  `reflection_floor_mm` includes off-screen corners. These pinhole tests omit
  scattering, surface relief, refraction, the rear interface and aperture blur.
  Only the Windows images establish visibility and brightness.
