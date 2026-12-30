# Silver fir sprays behind the feeder

## What the camera picked up

In [Cross](review/ridge-w01-cross.jpg) look above the feeder roof, especially x1300–1500, y30–240. Repeated solid points close up against the sky. Each former group in [forest.py](forest.py) used a folded surface spanning the outermost needles, so light could pass only between groups. That silhouette is useful for positioning a real shoot. The new **bank-needles** study replaces every such crown surface, retaining the woody scaffold, snow and placement of each tree.

Compare the branches and the upper and lower leaf surfaces in the [Oregon State silver fir gallery](https://landscapeplants.oregonstate.edu/plants/abies-alba). Several boughs rise at different angles. A dark woody line separates two green ranks. The light underside shows pale bands. [Cornell Botanic Gardens](https://cornell.gardenexplorer.org/taxon-3243.aspx) describes a shorter rank directed towards the shoot tip. The images are visual references only.

## Editing the shoots

Open a **Bank • Fir** crown in the **Wooded banks** collection. Its mesh stores one point at each original twig joint. The three point attributes **Needle form**, **Needle rotation** and **Needle scale** describe which shoot sits there and how it follows the stem. The node group **Silver fir | Opposing ranks** selects one of 18 meshes from **Silver fir | Terminal shoots**. Each source combines a brown stem, a terminal bud, staggered needles and up to four side shoots. The library stays outside the scene hierarchy. To inspect an original, use the Blender File view of the Outliner before linking it into a separate study.

Widths start at 1.54–1.96 mm on the full blade. Needles on the lower side are typically 19–31 mm long before the bend and instance scale. The opposite rank is shorter. Individual edges curve into a shallow notch. The shared material has a darker front and paler reverse. Broad colour on the underside approximates the light bands for this distance. Individual stomatal rows are unresolved. Do not use a bank shoot for an extreme close-up.

The original seven positions describe the woody origin, half-width, crest and tips. In [fir_bank.py](fir_bank.py) the difference between the two side points supplies a lateral axis. The first tip gives the forward length after correcting for its lateral offset. The recovered crest must match within 0.01 mm. The graph uses [Collection Info](https://github.com/blender/blender/blob/v5.1.2/source/blender/nodes/geometry/nodes/node_geo_collection_info.cc) with zero-padded names. Their alphabetical order matches the variant indices. [Instance on Points](https://github.com/blender/blender/blob/v5.1.2/source/blender/nodes/geometry/nodes/node_geo_instance_on_points.cc) turns each branch with the local basis. No realization step expands those meshes.

## Matched Windows comparison

Use the [Windows still procedure](STAGE.md) and the [Ridge W01](RIDGE-W01.md) machine guard. Work serially with scripts disabled, a new destination per study and the exact same checkout. Both stage.py and develop.py count every evaluated instance of each named shoot against the point attributes on every placed crown. Inspect `fir_bank` in the private study.json. It reports the new bank separately from the source mesh inventory logged before replacement.

* Start with `--kind garden --frame 100 --component all --light day --weather ridge --sun-bearing 86 --mist 0.006 --width 1920 --samples 20 --build-only`. Develop at `--maps 2048` with `-t 3` before `--python`. Compare this numbered print against the [original](review/ridge-w01-cross.jpg) which rotated the same sky in memory.
* Make a fresh matched build with **--bank-needles** and develop with the same settings. Compare light through the high right boughs against the tree trunks, snowy bank, feeder and rail. Keep an eye on changes to cast shadows and glazing through the side of the tree.
* Pair two additional builds with `--camera -2.62 -.87 .11 16.72 3.17 3.114 16.72 3.17 3.114 145 11 --sharp`. This diagnostic looks into the upper right firs from the original entrance pupil. Inspect the contact between snow and twig, dark clumps, disconnected tips and the amount of visible sky. Return to the 35 mm before deciding.
* Record free RAM and commit, GPU memory, load and render time. Any missing instances, exposed former fan, ungrounded snow or memory interruption needs review. The separately inspected [low branch](SPRAY.md) is independent.

## Following the same tree between shots

The [first comparison](FIR-BANK-W01.md) found a more open silhouette with the new shoots. At 35 mm the extra cost was 64 MiB of peak GPU memory between paired views. The diagnostic 145 mm view also exposed angular snow edges and wood junctions. Inspect those two views together after changes to the crown.

Keep the original comparison under Tests. Use **--bank-needles** for every new candidate there. A landing take or an exterior with the full garden under Stills enables the new shoots automatically. The reopened study records the evaluated number of instances for each original. The **layout_sha256** field also compares the positions of the original shoot vertices, the crown points, variant assignments, angles, scales and the evaluated world matrix of each placed tree. The first comparison predates that field. Use two new camera studies on the same checkout to verify the layout.

This catches movement of a placed crown even when the instance count remains unchanged. It does not evaluate mesh contacts, occlusion, snow shape or every material. Compare the full image and the enlarged branch detail separately. The [landing edit](TAKES.md) requires the same layout for all five cameras.
