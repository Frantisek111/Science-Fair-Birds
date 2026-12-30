# Great tit anatomy and the landing

The [wildlife survey](refs/WILDLIFE.md) gives the physical reference and the photographs to compare against. This is an original adult male study in metres. The details below describe the source. Review the actual Windows images before accepting the anatomy, colour, motion or contact.

## Building and fitting

The [stage](STAGE.md) assigns `ctx.bird = anatomy.build(ctx)` before fitting the [plumage](PLUMAGE.md). The bird faces +X on the Y rail. Pairs begin with the anatomical side facing −Y in this pose. The last shot sees him facing −X after a cut. Both feet then exchange world sides.

| Handle | Space and use |
|---|---|
| `body`, `head` | Native empties. The world thorax carries an atlas at (12, 0, 9) mm. Its local rotation drives the neck hook, eyes, bill and bristles. |
| `skin` | Identity child of the thorax. Its unmodified vertices and normals stay in body rest space. Point attributes **Pigment**, **Rest** and **Neck** hold linear colour, rest position and head weight. |
| `rings`, `sides`, `x_range` | 221 rings from −36 to +34.6 mm with closer spacing at the ends. Vertex `i*176+j` lies at fraction `(1−cos(πi/220))/2` and angle `2πj/176` from the back toward −Y. |
| `surface(x, a)`, `weight(p)` | Rest surface at X in metres and angle in radians, and head influence at a body point. `colors` and `weights` follow vertex order. `bind(obj, weights)` gives an identity mesh under `body` the same weighted neck rotation. Bind each tuft once. |
| `eyes`, `bill`, `shoulders`, `tail` | Rest landmarks in mm are (25, ±9.55, 16), (32, 0, 13), (5, ±12, 10) and (−32, 0, −8). The upper bill reaches (42.1, 0, 12.45). |
| `eye_targets`, `tip`, `feet` | Animated empties. Use `eye_world(frame, side=0)` and `foot_world(frame, side=0)` for camera focus before evaluating the scene. The focal target is the centre of the eye. |

The single skin carries the olive back, pale nape, blue-black cap, white cheek, yellow flank and broad male bib through a neck turn. The eye points slightly forward. Its open edges project to approximately X 23.3–27.4 and Z 14.2–17.8 mm in body rest space. Leave an XZ ellipse centred at (25.50, 15.98) mm with radii (2.26, 2.02) mm clear of the groom on either side. The short brow feathers can cover the outer fold. The upper chalk boundary runs through (17, 16.3), (20, 15.9), (23.5, 14.15), (26, 13.7) and (29, 13.28) to meet the lower edge at (32.6, 12.45) mm. The nasal fans grow forward from X 30.87–32.66 mm.

## What changed after the first Windows portraits

I compared the [head at 411](review/bird-w01-head.jpg), [profile at 411](review/bird-w01-profile.jpg) and [flight at 574](review/bird-w01-flight.jpg) from [W01](BIRD-W01.md) with three photographs. The measurements below are modelling choices. The photographs supplied visual references only.

| What the comparison showed | Change in the second study source |
|---|---|
| At 411 the raised bare ring and orange iris dominated the eye. [Hobbyfotowiki's higher view](https://commons.wikimedia.org/wiki/File:Great_tit_(Parus_major),_North_Rhine-Westphalia.jpg) shows a dark eye with a fine interrupted border. | The pigment transition to brown now begins at 72% of the radial scale, up from 57%. The corneal apex sits 2.27 mm along the eye axis, down from 2.58. Lid and cornea share a curved opening. A narrow, uneven ridge overlaps the cornea and the outer fold turns under the brow. The reflection still comes from the actual light. The neutral lamp can leave a rectangle. |
| The bright smooth bill met a steep forehead. [Franklin's side view](https://commons.wikimedia.org/wiki/File:Parus_major_poised.jpg) shows fine nasal cover, a narrow pale edge and a lower crown. | The crown station drops from 27.5 to 25.34 mm. Tapered fans shorten over both nostrils. Blue-black horn has lengthwise relief up to 18 µm, fine directional grain and an ivory cutting edge. The jaw hinge, tip and pickup target stay fixed. |
| The chalk edge stepped sharply above the cheek. The mantle looked yellow and the throat flat beside [Sharp's male](https://commons.wikimedia.org/wiki/File:Great_tit_(Parus_major)_male.jpg). | Reduced the boundary displacement and widened the colour transition. The mantle blends from olive to slate. A restrained blue gradient passes through the near-black throat and cap. |
| The level belly ended abruptly above a tubular leg in profile. The 574 view leaves the tucked hocks small and the 411 gate crops the toes. | The vent rises into the tail and the thigh cover spreads over a rounder keel. The shank tapers to 0.715 by 0.701 mm radii before relief. Sloped front scales, a rear tendon groove and short down break up the surface. The down follows the tarsal hinge independently of the stretching thigh cuff. |

### Second Windows comparison

Use the [stage controls](STAGE.md) at 411 with the 148 mm portrait, 1920 pixels across and 20 samples. Compare the bare body and dressed bird under neutral light. Check both eyelids at 393 and 447 for corneal breakthrough. Compare the dressed head against the integrated winter sky and day at the same camera. Inspect the gleam, dark iris, lower rim, nasal openings and overlaid cheek filaments at full image size. Use the [wider profile](PLUMAGE.md) to include both feet. Check the hock roots at 574 from above, then at 682–689 through the 100 mm grip view and again with the real [frost](IMPACT.md).

The [first native measurements](MOTION-W01.md) cover the previous anatomy at `2e53b1a`. They establish a baseline of 358 whole poses and 228 quarter-picture samples with zero measured locked drift.

## What the first grip close-ups changed

I inspected the [six W02 views](BIRD-W02.md) from Windows checkout `6d77ca0` at their published sizes. The wider [411 profile](review/bird-w02-profile.jpg) now includes the claws, but the shanks overlap almost exactly. A pale fringe stands out in a clump at the thigh. The near shank emerges behind the belly at [574](review/bird-w02-flight.jpg). Only the far claw tips project below it. Both shanks reappear in the [701 fold](review/bird-w02-fold.jpg). Check the hidden hock from below before moving either leg. The new fringe is shorter and sweeps back against the leg.

At [683](review/bird-w02-683.jpg) the near pad has a fine contact shadow and the other foot appears higher. At [689](review/bird-w02-689.jpg) the hallux curls down against the dowel. Both show evenly spaced transverse bands, a round central pad and a straight line where the dark claw begins. Defocus and the dowel hide the far toe surfaces. The pictures cannot measure the far gap.

In [Franklin's view](https://commons.wikimedia.org/wiki/File:Parus_major_poised.jpg) a long, bright shield breaks into shorter plates above the toes. Small irregular scales continue around the sides of the rear toe and the dark tip grows out of a paler curved root. [Sharp's view](https://commons.wikimedia.org/wiki/File:Great_tit_(Parus_major)_male.jpg) separates the three forward toes. The paired [feeder views](https://commons.wikimedia.org/wiki/File:Great_tit_(Parus_major)_on_bird_feeder_09.jpg) in the [survey](refs/WILDLIFE.md) show the short feather line but lack enough foot detail for a scale count. The [foot diagrams](https://santacruzbirdclub.org/wp-content/uploads/2019/09/External_Anatomy.pdf#page=5) help distinguish large shields from small side scales. Spacing, relief and tissue response are artistic estimates.

* Each existing digit carries 40 samples around a section. Unequal rows turn back under the free edge of a shield. Smaller offset scales continue into the sides. The lower pad spreads into two lobes. Paired creases relax as the four existing unroll keys straighten the toe.
* The outer shield, softer nail bed and curved horn share one mesh and one material. The **Keratin** point vector carries roughness, subsurface weight and specular level. A sloping transition replaces the old material boundary at row 104. The living base scatters more light than the hard tip.
* The [411 head](review/bird-w02-head.jpg) retains the improved dark eye, cheek and bright rectangular lamp reflection. The upper bill had a broad blue stripe. [Hobbyfotowiki's higher view](https://commons.wikimedia.org/wiki/File:Great_tit_(Parus_major),_North_Rhine-Westphalia.jpg) shows much quieter charcoal horn than Franklin's brighter angle. The new bill uses a darker base, variable roughness, a low central ridge and short strands over the rear nostril edge. The jaw hinge, mouth target and tip stay fixed.

### W03 checks on Windows

Use the [W02 setup](BIRD-W02.md) in fresh output folders. Keep neutral light, zero shutter, 1920 pixels across, 20 samples and the same exposure for the matched close-ups. The proposed offsets below are in metres with a 36 mm horizontal gate. Use the sharp passes to inspect geometry.

| Study | Settings and question |
|---|---|
| Loaded foot | Repeat `--kind feet --component grip` at 683 and 689 with the W02 camera. Check the near heel shadow, lifting scales, ankle crease and transition into the dark point. Seek from 689 back through 684, 683 and 682 after reopening. |
| Front claws | At 689 use `--kind feet --component grip --sharp --camera .057 -.184 .100 .001 -.003 .0015 .005 -.011 -.002 100 19`. Look over the lip for all three forward digits, the cuticle and the gap beside each chip of [frost](IMPACT.md). Inspect the same grip under rake and integrated daylight. |
| Hocks | At 574 use `--kind flight --component bird --sharp --camera -.490 -.212 .028 -.391 .016 .138 -.391 .005 .134 100 19` to look up at the tucked feet. At 411 use `--kind portrait --component bird --camera -1.35 -.575 .149 -1.546 .12 .112 -1.52 .105 .124 105 16` to separate the shanks. Check loose roots and the cuff at 701. |
| Bill | Repeat the W02 411 head under neutral light, then compare the winter reflections. Inspect the nostril edge, worn mouth line and tip at 834–836 as the original kernel moves. |

Repeat the [reopened motion checks](BIRD-CHECK.md) on the actual revision. Keep both pads at Y ±10 mm with at least 7 mm of bare rail on either side. The underside retains the 4 µm analytic floor. A fold adds 63 µm times its profile and can relax by at most 42 µm times that profile. Interpolated triangles can cut across a curved support. Check the 683 pad pair at 0 and 0.925 mm, both seated at 684, all eight digit gaps, forward lip clearance and the reversed release. Compare the denoised image with a sharp crop if short edges disappear.

## What the W03 angles revealed

I inspected all [nine W03 images](BIRD-W03.md) from Windows checkout `63c0357` and compared the 411 head and 689 grip with the [matched W02 views](BIRD-W02.md). The reference comparisons use the [team's photograph observations](refs/FEATHERS.md) and the [ringing guide](https://www.blascozumeta.com/specie_files/14640_ENG_Parus_major_aranzadi.pdf), especially the adult head and breast on pages 3 and 4. The forms and material values below are modelling choices. The photos supply no measurements of individual scales.

| What the camera shows | W04 source change |
|---|---|
| At [683](review/bird-w03-683.jpg) the heel reads as a single block. At [689](review/bird-w03-689.jpg) the rear claw curls back toward the rail, but the pale toe ends in dark, straight grooves. In the [sharp forward view](review/bird-w03-toes.jpg) those grooves form square steps on all three toes. | Keep the three forward courses and opposing hallux. The raised edge now follows a shallow arc across each toe and fades into small staggered oval scales at the sides. The base relief runs from −6 to +33 µm before local variation, formerly −24 to +79. Narrower outer digits overlap the lobes of the warmer cushion. Colour shows through the nail bed before its cross-section narrows into a ridged, worn point. |
| The [411 side view](review/bird-w03-profile.jpg) hides one leg. The [oblique view](review/bird-w03-front.jpg) separates both. At [574](review/bird-w03-flight.jpg) the far thigh hides the tarsus. The [underside](review/bird-w03-under.jpg) shows both sets of claws and a bare cut where the nearer leg enters the belly. Both shanks are visible again at [701](review/bird-w03-fold.jpg). | Preserve both joints and pad positions. A slight bow follows the tendon between them. Short loose strands ride the tarsal hinge. A second group grows from the actual body rings and sweeps back over the leg as it tucks. These feathers inherit the neighbouring breast colours. The long-lens profile can still superimpose the shanks. |
| The [411 head](review/bird-w03-head.jpg) has a darker, less blue bill than W02. The nostril is clear but the pale edge, smooth upper reflection and dark round lid still draw the eye. | The pale edge is thinner and the upper horn drier. Fine grain varies roughness in rest coordinates. The upper lid flattens toward the bill. Its narrower inner rim follows the same aperture as the cornea. During closure the outer fold sinks later. The lamp or sky supplies the actual reflection. |

The [daylight pairs](GARDEN-W03.md) at `726316e` change the reading of the eye. At 411 **Head1** has a small clear point above a broad milky reflection. **Head0** loses the point. Keep the outer coat sharp enough to pick up that opening and soften the second reflection on the tissue below. Check **View1** at 1068 for a bright near eye and a very thin far crescent. The white cheek and bill separate better there, yet the middle of the bib has a median brightness of 1 in both captures. A brighter eye alone gives little evidence of light reaching the chest.

The [1068 front view](review/garden-w03-view1.jpg) shows how far the eye stands out from the cheek. The W04 cornea and lids move together from 2.27 to 1.90 mm at the apex along the eye axis. The lateral component above the eye target falls from about 2.09 to 1.75 mm. These distances describe the mesh relative to its pivot. The visible rim also depends on the surrounding down. The recess is shallower and the brow a little fuller. The glint still comes from the same curvature and the small opening in the sky.

In the same view the black hood spreads onto most of the breast. It covered the narrower stripe even where the latter had already tapered. The new hood follows the stripe below the throat. [Pöysä's field study, Table 2](https://ornisfennica.journal.fi/article/download/133259/81805/292425#page=4) reports mean widths of 8.5 mm at the wishbone and 5.6 mm at the narrowest point for eleven first-year males. Use this change in width as a guide. Our adult has a broad throat, about 8–9 mm across the upper stripe, roughly 6–7 mm across the lower breast and a wider patch between the legs. The thigh covers previously reached almost as low as the central keel across much of the silhouette. They now recede either side of the keel without moving the mantle landmarks.

The [native W02 report](MOTION-W02.md) covers the W03 anatomy at `54ca8b1`. Its 358 whole poses and 228 quarter-picture samples had zero locked drift. At 710 the eight nominal toe gaps were only 0.003849–0.003903 mm. W04 preserves the anchors, `_roll`, four unroll keys, toe order, 40 columns, station counts and 44 terminal rings. The [clearance check](CLEARANCE.md) still measures the same terminal faces. These earlier results cannot certify the revised surfaces.

### W04 inspection on Windows

Run one authorised still at a time with the [W03 commands](BIRD-W03.md) under a fresh `Tests/Bird04` directory. Retain the same neutral light, shutter, camera overrides and exposure. Use the actual merged revision for both the images and contact checks.

1. Start with **689, Toes, 683**. Check the distal edges at full size, the gradual transition from grey skin to darker horn, the soft heel and the thin wood shadow. Compare the far gap before and after the second load. Repeat the [native sweeps](BIRD-CHECK.md) in `Tests/BirdMotion03` and the [integrated measurements](CLEARANCE.md) at 681–684, 689, 701 and 710. Keep the 5 µm penetration tolerance. Review both ice intervals and the actual dowel pairs.
2. Compare **Under** at 574 and **Front**, **Profile** at 411. Check for an exposed seam, loose ends or a pale ring around the leg. Repeat **Flight** and **Fold** with the [wing checks](PLUMAGE.md). The underside camera sees the claws and cuts off the shoulder.
3. Match **Head** at 411. Inspect closure with the same portrait command plus `--sharp --frame 393` and fresh folders for 392, 394 and 447. Look for an uncovered crescent, a detached ridge or a broken highlight. Check the two jaw surfaces against the same kernel at 833–836 using `--only pickup`.
4. Repeat [Head0, Head1, View0 and View1](GARDEN-W03.md) with the same settings. At 411 check the small highlight above the broad reflection and the lid against the white cheek. At 1068 check both eye profiles and the curve between the shanks. Look for uninterrupted black from throat to vent with yellow visible on both sides as in the [male reference](https://commons.wikimedia.org/wiki/File:Great_tit_(Parus_major)_male.jpg). The oblique 411 view shows only one eye and gives a poor measure of that width. Keep the anatomy fixed through the lighting comparison.

## W04 observations and the W05 eye and leg study

I inspected all [nine W04 images](BIRD-W04.md) from Windows checkout `6d653ec`. The [411 portrait](review/bird-w04-head.jpg) has a narrower mouth line, a subdued bill highlight and a cleaner cheek than [W03](review/bird-w03-head.jpg). A dark, even rim still follows nearly the whole pupil. The reflection is rectangular under the neutral lamp. Check the smaller daylight glint separately. The [oblique portrait](review/bird-w04-front.jpg) separates both legs but shows a short pale fringe just where the near hock enters the belly.

In the [low 683 view](review/bird-w04-683.jpg) the heel has smaller rounded scales and a thin shadow. At [689](review/bird-w04-689.jpg) the hallux curls down without the deep notches in [W03](review/bird-w03-689.jpg). The [sharp reverse](review/bird-w04-toes.jpg) separates the three forward toes on each foot. Some points cross in projection, and a few broad plates remain very evenly spaced above the near cushion.

### What changes in W05

* The rear of the open upper lid covers a little more of the globe. A separate mesh of short, dark tips follows the head, so the lid can slide beneath it. The 57 × 144 iris, eye target, dome, bill and closed seam retain their original coordinates. The arc key follows the shorter trip from open to closed. Look for an irregular feather line above the eye with the pupil and catchlight still visible.
* The broad shields move along the existing tarsus by at most 0.221 mm in rest space. The shift and relief variation fade to zero at 3.38 and 11.46 mm. The plantar shape through the 3.18 mm hinge blend stays fixed. Only the local contrast changes at the smaller scales just above the heel. The same down at the outer hock sweeps farther back and a few tufts from the abdomen reach lower over it. The leg anchors, four unroll keys and all eight nail surfaces stay in place.

### Matched Windows comparisons

Use the [W04 commands](BIRD-W04.md#windows-evidence) in fresh `Tests/Bird05` folders one at a time. Keep a clean revision, 1920 × 804, twenty samples, exposure −0.36, denoising and zero shutter for the matched views. Record any change of camera or focus. Keep the memory guard active. Reopen with scripts disabled.

| Picture | First check | Comparison |
|---|---|---|
| 393 | Add `--frame 393 --sharp` to the neutral Head setup. Look for a single closed join from corner to corner. | Inspect 392 and 394 for the sliding arc, exposed cornea, stray points or a dark raised strip. Check the join again at the second head angle at 447. |
| 411 | Repeat Head and Front at their original lenses. Inspect the rear eye rim at full width and the hock against the belly. | Compare the matched [daylight portrait](LIGHT.md) for a visible pupil and one small glint. Check both cheeks in the oblique and feeder views. |
| 683 | Repeat the low grip and then [grasp in daylight](LIGHT.md). | The near shadow should hold. Measure the far pad at +0.925 mm with the [native sweep](BIRD-CHECK.md), then both seated at 684. |
| 689 | Repeat the low view and the sharp Toes override. | Check for a smooth change from oval cells to larger shields, both rear hooks and all six front tips. Confirm the [actual rail and ice gaps](CLEARANCE.md) and review any obstructed tips with the new grasp camera. |
| 1068 | Run the [two-process daylight pair](LIGHT.md) with `--kind capture`, drop 0.465 m and `--low-fill 0` then `--low-fill 1`. | Inspect the eye against the cap, the lower bill against the throat, black feather texture and yellow on both sides. Check for an extra reflection or a glowing far rim. |

The [earlier 1068 pair](GARDEN-W03.md#feeder-camera-at-1068) predates the tapered stripe and lower fill. In [View1](review/garden-w03-view1.jpg), black appears to span roughly three quarters of the visible breast near row 430 and two thirds near row 480. Those are visual estimates from the top of the 1920 × 804 image. The recorded median in the central bib patch is 1 in both exposures. Keep the W04 breast fixed through this comparison. Check the same rows against the yellow flanks, then compare the way the stripe narrows and widens between the legs with [Charles J. Sharp’s adult male](https://commons.wikimedia.org/wiki/File:Great_tit_(Parus_major)_male.jpg) and its [960 px preview](https://thumb.wikimedia.org/wikipedia/commons/thumb/3/3c/Great_tit_%28Parus_major%29_male.jpg/960px-Great_tit_%28Parus_major%29_male.jpg). The [team’s observation](refs/FEATHERS.md) describes the continuous black bib and stripe. The front-quarter photograph and close 13 mm feeder view give different projections. The Sharp image still needs direct visual comparison on Windows.

## Hock, breast and blink after the paired W06 views

I inspected the [nine daylight views](GARDEN-W04.md) from Windows revision `0cc1b3b` and the [18 neutral views](BIRD-W06.md) from `eab7343`. These are the controls for the following changes. The new surfaces still need Windows photographs.

* **Hock.** [Grasp 683](review/garden-w04-grasp.jpg) shows a ledge at x 790–848, y 90–128. The blue closing face stood wider than the brown cuff above it. The shank now rolls inward to terminal radii of 0.138 and 0.128 mm before relief. A gentle inward bend begins above the pad blend. On each side 88 groups of five tapered strands start inside the tibial surface. The **Hock overlap** hook transfers the ends to the unscaled tarsus. In the aligned cuff frame its pivot is 17.65 mm below the hock. The moving leg keeps its original length, both controls and the five contact meshes in their original order.
* **Contour.** [Side719](review/bird-w06-side719.jpg) shows a few pale hairs behind the bare shaft. Both [Sensor](review/bird-w06-sensor.jpg) and [Axis](review/bird-w06-axis.jpg) end the breast almost horizontally. Two unequal fans now sweep from the actual abdominal rings towards the outside of the joint. The longest groups centre near X −6.8 and Y ±9.2 mm. Keep a recess between them. The [photograph comparisons](refs/BREAST.md) describe unequal tufts on Kora27's male and the narrowing below the throat in Rožė's view.
* **Stripe.** At row 470 the old dark gap occupied 32% of the visible breast at 13 mm and 28% at 105 mm. The new throat flare ends at Z −7.65 mm. Below it the band narrows to about 5.5 mm before local variation. Its centre wanders by at most 0.46 mm. The widening at X −8 mm, pigment palette and body shape remain fixed. [Feather reflections](PLUMAGE.md#light-along-the-dark-barbs) are a separate control.
* **Lid.** [Eye393](review/bird-w06-eye393.jpg) covers the glint but shows repeated vertical bands and a broken join. The upper fold now rolls over the lower one along a shallow curve. **Palpebral grain** samples the closed surface and travels with the skin. The short upper barbs emerge at different heights, narrow at both ends. The 57 × 144 iris, gaze, blink cues and quarter-picture arc keys retain their original sampling.

### Required Windows holds

Use the integrated revision, fresh private folders, guard and one process at a time. Reopen with scripts disabled. Record the revision, lenses, settings, images and reports. Use the [Garden W04 setup](GARDEN-W04.md#windows-receipts) for daylight with 1920 × 804, 20 samples, exposure −0.36, zero shutter, `--weather cloud --bounce-drop 0.465 --low-fill 1` and `--maps 2048` on development.

| Picture | Inspect before approval |
|---|---|
| 683 and 689 | Repeat `--kind feet --angle grasp --frame 683` and then change the frame to 689. Check the near joint through maximum compression, both heels, six forward tips, two rear hooks, wood shadows and frost. Inspect the reopened [flight study](BIRD-CHECK.md) at 574 and 683–689 in both directions for floating roots, a stretching fringe or an exposed cap. |
| 682–689 | Check the first pad at zero, the far one at +0.925 mm at 683 and both seated at 684. Run the [integrated checks](CLEARANCE.md) with `--only landing --frames 682 683 684 689` and the gate with `--angle grasp --window 683 689 --shutter 0`. Preserve the 5 µm penetration limit, 2 µm anchor drift limit and 3.18 mm pad mask. |
| 1068 | Match the neutral [Sensor and Axis pair](VIEWS.md). Repeat the [yellow-edge measurement](BIRD-W06.md#breast-at-1068) at rows 410, 430, 450, 470 and 480. Look for an early pinch to roughly one fifth at mid-breast, a broad throat, distinct yellow fields and staggered feather tips. Check the real `--kind capture --frame 1068` with [the matched gloss control](LIGHT.md). Only the clean integrated view can supply the screen. |
| 393 and 411 | Repeat [the inspection lenses](VIEWS.md) including Open and Eye392–394. Check the fine roots between x 815 and 1005, a continuous curved seam, no exposed iris at 393 and a clear pupil as the lids reopen. At 394 the motion is still about 57% closed. Compare the 148 mm portrait with [daylight](review/garden-w04-head.jpg) for a single small glint at 411. |
| 411 and 719 | Inspect Front and Side719. Follow the down from the yellow belly to each blue-grey shaft. Reject a doubled edge or a row of equally long tips. |

## Cushion and scale finish after Garden W05

I inspected [Grasp at 683](review/garden-w05-grasp.jpg) and [Hold at 689](review/garden-w05-hold.jpg) from Windows checkout `8b4e4bf`. The fringe covers the old hock ledge. Lower down, the cushion still looks round and separate from the toe roots near (960,465). The [low view](review/bird-w04-689.jpg) shows pink ovals up its side. The [sharp reverse](review/bird-w04-toes.jpg) shows adjacent shields with much the same finish. Compare the small side scales and broken bright edges in [Franklin and Sharp](refs/GRIP.md).

In [feet.py](feet.py) the shaded cell value retains 28% of its range at the fullest part of the unplated wall. Relief still uses the original value. The warm sole tint fades out by 0.92 mm in rest height, including the uneven edge. Scattering keeps its separate softness profile. Short parts of each turned shield and dorsal horn ridge now have a smoother finish. The additional polish disappears across the small side scales, at course boundaries and at the claw point. The existing **Pigment** and **Keratin** attributes carry the change through all four unroll keys. The pad, 3.18 mm hinge blend, contours, clock and shared material stay fixed.

### Matched daylight check on Windows

Repeat the [W05 build and develop pair](GARDEN-W05.md#commands-and-controls) in fresh private folders, one process at a time. Use `--kind feet --angle grasp --frame 683 --light day --weather veil --bounce-drop 0.465 --low-fill 1 --tray-return 0` and change only the frame to 689 for Hold. Keep the 100 mm lens at f/22, shutter zero, −0.36 EV, 1920 × 804, twenty samples and `--maps 2048`. Compare each frame to its own control as focus travels from 0.2505 to 0.2364 m.

| Picture | Near cushion window and W05 L p10/50/90 | Inspect in the matched print |
|---|---|---|
| 683 | (938,441) to (976,474) · 57/71/87 | Softer oval markings with two lobes and a thin contact shadow. Look for short reflections on the front plates, the six forward tips and the raised far pad. |
| 689 | (942,448) to (978,479) · 56/72/86 | Warmth under the cushion. Follow the rear hook near (820,525) and the near front pair around (1090,665). Reject a continuous white rim, new dark cuts or points that flash during the curl. |

These are control readings. Check the [neutral Toes and low 689 views](BIRD-W04.md#windows-evidence) for a softened side pattern with the same silhouette. Use the [reopened action](BIRD-CHECK.md) and [rail checks](CLEARANCE.md) at 682, 683, 684 and 689 to confirm contact. The far pad should be 0.925 mm clear at 683 and seated at 684. Retain the 2 µm drift and 5 µm penetration limits. Projected claw overlap alone cannot establish contact.

## Foot scales after Garden W06

I compared [Grasp](review/garden-w06-grasp.jpg) and [Hold](review/garden-w06-hold.jpg) from Windows checkout `39b894a` with the matching W05 veil views. The pink ovals have receded. The near cushion still has a round edge at (960,465) and each toe seems to start abruptly. [IceGrasp](review/garden-w06-icegrasp.jpg) leaves that edge intact. In [Franklin's side view and Sharp's front quarter](refs/GRIP.md) small overlapping scales catch separate short reflections as the shaft widens into the toes. Hobbyfotowiki's shaded foot shows the taper even with very little reflection. The different perches give no exact width for this joint.

The new [foot finish](feet.py) divides the wear on each long shank plate into two unequal patches. Smaller patches follow the front of the joint towards digits II–IV. Their centres use the same signed root offsets on each foot. Colour contrast at the first fold returns gradually at a different distance on each toe, including the hallux. Only **Pigment** and the roughness and specular channels of **Keratin** change. The round outline remains. If the junction still looks like a separate bead in sharp side and reverse views, the next trial should examine the taper of the upper pad into each root above the planted sole. That would require a separate geometry and clearance review.

### Garden W07 comparison on Windows

Repeat the [W06 receipt](GARDEN-W06.md#windows-receipt) in fresh folders with `--kind feet --angle grasp`, veil, tray return zero and the [same daylight settings](#matched-daylight-check-on-windows). Compare each near foot with its own W06 control at native size. The L values below are the recorded W06 p10/50/90.

| Picture and focus | Joint and bamboo controls | Look for |
|---|---|---|
| 683 · 0.2505 m | 53/68/85 and 127/134/141 | Follow the near shank from (855,210) into the scales at (960,465). Check both feet for a continuous transition, short uneven reflections, all six forward tips and the separate far shadow. Reject long bright stripes. |
| 689 · 0.2364 m | 54/68/84 and 124/131/139 | Check the loaded bases against the wood, the thin rear hook rim near (820,525) and the overlap at (1090,665). Use the [sharp reverse](#w03-checks-on-windows) to resolve hidden tips. Check for flashing through the curl. |

Reopen the [flight sweep](BIRD-CHECK.md#reading-the-evidence) with `--only flight`. Check the quarter-picture extrema and compare all ten pad and digit gaps at 682, 683, 684 and 689. Expect unchanged Y ±10 mm anchors, ≤2 µm drift and ≤5 µm penetration.

Independently repeat the [rail study](CLEARANCE.md) with `--only landing --frames 682 683 684 689 701`. In [W02](CLEARANCE-W02.md#landing) the near pad was seated from 682 and the far pad cleared the cylinder by 1.850, 0.925 and 0 mm at 682–684. Check the same seated vertices 14 and 42, zero finite pad spans, and the 0.003849 mm minimum whole-digit cylinder gap across those pictures. The near central claw at 689 still has an unresolved zero lower bound against the mesh. Garden W07 measurements and photographs are pending.

## Outer eye feathers after Bird W07

I compared the six [W07 eye views](BIRD-W07.md#eyelid) from Windows checkout `0efcdb3` with three 960 px Commons previews. In [Hobbyfotowiki’s view](https://commons.wikimedia.org/wiki/File:Great_tit_(Parus_major),_North_Rhine-Westphalia.jpg) the upper edge nearly disappears into the cap. A few pale marks sit between the dark opening and the cheek. [Franklin’s tilted head](https://commons.wikimedia.org/wiki/File:Parus_major_poised.jpg) has a narrow broken lower edge around a clear reflection. [Sharp’s front quarter](https://commons.wikimedia.org/wiki/File:Great_tit_(Parus_major)_male.jpg) retains a dark interval above the white cheek. These open eyes guide spacing and colour only. [Reference credits](refs/FEATHERS.md) apply to the photographs. All feather geometry is original.

In [Open](review/bird-w07-open.jpg) the short dark ends follow the aperture. At [392](review/bird-w07-eye392.jpg), [393](review/bird-w07-eye393.jpg) and [394](review/bird-w07-eye394.jpg) they leave a stationary row near x 760–1040, y 225–345. A smooth pale strip shows near x 895–1050, y 610–640 below the lid. In [Blink](review/bird-w07-blink.jpg) the bare outer edge makes the closed eye look round even though the seam is continuous.

The [W08 fringe](BIRD-W08.md#eyelid-and-glints) had 16 small fans above each eye and 11 below. Each eye had 108 ribbons, 3,240 vertices and 3,888 triangles. The lid had uniform roughness 0.71 and an 18 µm bump distance in the closed-surface coordinates.

### W08 Windows comparison

Repeat the [W07 receipt](BIRD-W07.md#windows-receipt) at 411 and 393 in fresh private folders. Use the same neutral bird, 1920 × 804, twenty samples, −0.36 EV, shutter zero. Reopen with scripts disabled. Use the normal 148 mm f/14 portraits and the sharp 165 mm f/16 [inspection views](VIEWS.md).

* **Open and [Head](review/bird-w07-head.jpg), 411.** Preserve the brown iris and the whole near catch. Check both corners and the lower cheek for a floating tip, a continuous light ring or any strand across the pupil. Confirm the smaller daylight catch against [Garden W05](GARDEN-W05.md#head-at-411) under veil.
* **Blink and Eye392–394.** Check the same upper and lower strips through closure. Only the moving lid should cut the reflection at 392. Expect a single dark join at 393 and a narrow opening at 394. W07 counted 4,183 / 886 / 0 / 0 pixels above Pillow L 125 in Open / Eye392 / Eye393 / Eye394, using x [820,1080) and y [240,540). Compare the original prints and inspect the iris directly. A zero count alone cannot show closure.
* **Motion.** Inspect the quarter-picture handles around 393 and the next blink at 447 for sliding, exposed roots or light leaks. Compare Front at 411 with the sharp Sensor and Axis views at 1068 for overlap at the near and far eyes after the head turn.

## Skin and down after Bird W08

I compared the [W08 prints](BIRD-W08.md#eyelid-and-glints) from Windows checkout `c133a73` with W07. The row across the closed lid has gone. In [Open](review/bird-w08-open.jpg) the dark ends still stand apart over bare arcs near x 900–940 and 1000–1040. In [Eye393](review/bird-w08-eye393.jpg) a broad, smooth dome catches the light above the seam. A strip between the lower shadow and white cheek remains visible near x 875–1050, y 605–635.

The [three open eyes above](#outer-eye-feathers-after-bird-w07) and [Artūras Rožė’s front quarter](https://commons.wikimedia.org/wiki/File:Great_Tit_(Parus_major)_male.jpg) suggest a few light points at the cheek with a narrow dark interval below the eye. See the [credits](refs/BREAST.md). These previews cannot resolve a closed lid, strand dimensions or skin relief. [A comparative study of bird blinks](https://www.mdpi.com/2076-2615/13/23/3656) describes different mechanisms even among passerines. This rig retains its authored two-lid action. It has no separate nictitating membrane.

The [W09 source](face.py) places 72 small fans above and 64 below each eye. They emerge near the base, overlap towards the nape and taper at unequal lengths. Pale cheek bases mingle with dark tips. Each eye has 680 ribbons of ten three-point rows, giving 20,400 vertices and 24,480 triangles in **Orbital down**. In the local fold coordinate the open edge is `w = 0`, roots are at 0.90–0.97 and fixed tips stay within 0.35–0.694. Check projected clearance from both sides.

The **Palpebral folds** mesh keeps the two 29 × 145 surfaces. Subtle variations in pigment, roughness and reflection move with the skin. The broad folds fade out before the turned lip. Fine grain runs mainly across the closed lid with an estimated 26 µm shader bump distance. The W08 lid vertex positions, 33 µm upper overlap term, blink and arc keys, 57 × 144 iris, cornea and light are unchanged.

### W09 Windows comparison

Repeat the [W08 poses](BIRD-W08.md#windows-receipt) in fresh folders using the [same lenses](VIEWS.md), neutral square softbox, 1920 × 804, twenty samples, −0.36 EV and zero shutter. Reopen with scripts disabled. Compare the 165 mm sharp views at 88.9 mm focus before the 148 mm portraits.

| Print | Check against W08 |
|---|---|
| [Open](review/bird-w08-open.jpg) and [Head](review/bird-w08-head.jpg), 411 | Follow both corners. Look for an irregular transition into the cap, short pale ends at the cheek and a thin bare lip. Reject a continuous halo, separated strokes across the iris or any cut into the catch. |
| [Eye392](review/bird-w08-eye392.jpg) | Only the upper lid should interrupt the square reflection. Look for a stationary stripe across the moving skin. |
| [Eye393](review/bird-w08-eye393.jpg) and [Blink](review/bird-w08-blink.jpg) | Follow the single dark seam end to end. Reject any glint, tip across the join, evenly spaced wrinkles or return of the W06 vertical bands. Check the dome at portrait size. |
| [Eye394](review/bird-w08-eye394.jpg) | Confirm the dark opening directly. The W08 count above Pillow L 125 in x [820,1080), y [240,540) was 4,193 / 886 / 0 / 0 for Open / 392 / 393 / 394. Both the closed seam and the reopened slit give zero. |

Use Front at 411 and Sensor and Axis at 1068 for the far silhouette. The [W09 neutral stills](BIRD-W09.md#front-and-sensor-controls) retain the near catch and far crescent at 1068. The fractional poses and daylight remain open.

## Upper fringe after Bird W09

I compared the [W09 prints](BIRD-W09.md#lid-and-reflection) from Windows checkout `a7cc87b` with wild great tits in three 960 px previews. In Estormiz’s [Oulu view](https://commons.wikimedia.org/wiki/File:Parus_Major_Oulu_20110320.jpg) (CC0) the crown glints above a much darker, broken upper margin. In [Kittilä](https://commons.wikimedia.org/wiki/File:Parus_Major_Kittila_20100312.jpg) (Estormiz, public domain) that margin blends into the cap in shadow. [TRinaud’s male in Bielefeld](https://commons.wikimedia.org/wiki/File:Great_tit_(Parus_major)_2020.jpg) (CC BY 4.0) has a cool blue crown, a dark brow and a distinct catch. These guide contrast and direction. The exact fan spacing and closed skin finish remain estimates.

In [Open](review/bird-w09-open.jpg) the short blue ends make an even comb across x 790–1050. In [Eye393](review/bird-w09-eye393.jpg) the bright patches around (875,310) also show at portrait scale in [Blink](review/bird-w09-blink.jpg). The [revised upper fringe](face.py) groups the same 72 fans into patches of three to seven. Varying root spacing lets neighbouring patches overlap. Each shares a lean, charcoal tint and degree of cover. The cheek keeps its W09 random sequence. On the upper skin the broad fold variation drops to 34% of W09. The crests now share a broader reflection with the rest of the exposed tissue. Fine grain, inner lip, closed seam, optics and keys stay fixed.

### W10 checks on Windows

1. Repeat [W09](BIRD-W09.md#windows-receipt) at 411 and 393. Compare Open and Eye392–394 at 165 mm and Head and Blink at 148 mm. Check the comb and upper patch at the coordinates above. Look for a continuous bare lip, partial catch at 392, one sealed seam at 393 and a dark opening at 394. W09 had 4,195 / 882 / 0 / 0 pixels above Pillow L 125 in x [820,1080), y [240,540). Inspect the iris directly in both zero-count images.
2. With the [W10 camera probes](VIEWS.md), include `--trace` on **both** 411 and 393. Each 165 mm print gets 1,694 pixel-centre rays at x 740, 790, 835, 850, 875, 900, 920, 960, 1005, 1020, 1050, 1080, 1100 and 1150, y 130–610 every four pixels. Record first surfaces, face indices and projection error under 0.1 px. Compare down coverage above the lip, identify the surface at (875,310) and verify that (960,410) changes from cornea to lid and back. W09 supplies the comparison prints.
3. Check quarter pictures around 393 and 447 for floating tips or a flash through the seam. Repeat [Garden W06 Eye](GARDEN-W06.md) under veil at 411, 159 mm f/18, focus 0.4583 m. Compare the compact glint near (1151,292), cheek and dark upper edge against the original. W10 comparisons are pending.

## Action time

`bird.pose(frame)` accepts fractional absolute MapV2 pictures. It returns world `position`, XYZ `rotation`, head-local `look`, `feet`, `seconds`, `phase` in radians, `spread`, `fan`, `brake`, `load`, `blink` and `gape`. Phase zero is high and π is low. Zero spread is folded. Each foot stores its world position, rotation and reach for I through IV, where zero is wrapped. The stage keys only the requested inclusive interval. Build the whole proof range for playback.

`motion.seconds(frame)` integrates the speed transitions and is zero at 489. The expected 489–682 interval is about 0.40203 seconds of animal action over 193 frame intervals, with 7.07 wing cycles. Carry this through the 608–609 cut. Use `motion.seconds(frame, ctx.event("12", "depart"))` to include the final departure ramp. These are authored timing choices.

| Picture | Inspect on Windows |
|---|---|
| 411 | From −Y and slightly +X, compare the exposed iris, cheek edge, nostril break and crown with the matched side views. Start with the body in neutral light, then the dressed bird at the same camera. |
| 480–489 | The hallux and forward toes release independently. The pads stay on the branch at (−1.52, 0.12 ± 0.010, 0.085) through launch. |
| 574, 608–609 | Track from −Y. Compare wing height, leg tuck and silhouette, then check extension during braking. |
| 682–684 | Use the oblique macro from −X and −Y near rail height. The near pad seats at 682. At 683 the far pad should still be 0.925 mm above the rail. It seats at 684. |
| 687–689, 709–710 | The hips descend, the digits curl and the tibial cuffs move into the thighs. Check the hocks and the return to a folded pose with the feet fixed. |
| Bite −12 through +26 | Use the **grip** component with the real [product](PRODUCT.md). Watch the lower bill open above the original kernel at (50, 0, 5.2) mm. During the three-picture hold a world-space constraint transfers that one mesh to the mouth. Inspect the edges and the pull into the throat. |
| 1068, departure | Check the clean sensor picture with the near eye turned toward the lens. During the later reverse release check the rear claw against the tray lip. |

### Three daylight visits

The [MapV2 cuts](../PRODUCTION.md) retain the earlier tray check, sideways look and afternoon eye reveal. In W07 [Profile](review/bird-w07-profile.jpg) the legs almost coincide. [Front](review/bird-w07-front.jpg) separates them, and [Side719](review/bird-w07-side719.jpg) keeps the near eye visible during a downward turn. Use the short turns and still looks in the [great tit orientation study](https://doi.org/10.1111/2041-210X.70051) and the [feeder observations](https://behavecol.es/es/downloads/publications/great-tits-parus-major-increase-vigilance-time-and-reduce-feedin-105.pdf#page=2) as movement references. The following timings are authored for this cut.

| MapV2 pictures | Check in the Windows study |
|---|---|
| 10a · 1553–1617 | Check the tray sideways at 1562. Expose **1575** with the closed bill dipped and the chest settling by up to 0.68 mm. Inspect 1581–1586 at quarter pictures. Expect a single closed join at **1583**, then a clear eye at 1586 and 1599. |
| 10c · 1668–1736 | Compare the far look at 1688 with the turn at 1696–1700. Expose **1703**, then 1710 to see the slight delayed tilt. Keep the two holds distinct. |
| 10e · 1785–1871 | Start at the housing at 1796, lift at 1812–1817 and follow a little higher. Expose **1825** with the near eye open. Check 1840 in the same light and let the bill settle by 1863. |

For the planned `--kind visits` camera, look from −Y slightly towards +X to separate the shanks and keep the housing on the right. Try 82–105 mm with a matched rail position and focus on the near eye. Compare daylight at −0.36 EV, shutter zero, 1920 × 804 and twenty samples. Check each cut and its handles on reopening. Breathing continues between gestures. Both pads stay at (0, ±10, 0) mm with zero unroll, the wings folded and the bill closed. Confirm ≤2 µm pad drift, ≤5 µm rail penetration and visible clearance to the [lip, seeds and lens](PRODUCT.md) throughout the dip.

## Fitting the kernel between the two bill tips

**The grip held in [W06](PRODUCT-W06.md#transfer). The revised approach
awaits Windows measurements and pictures.** Before the grip adjustment
the Windows inspection at 833–836 found 105 culmen triangle pairs on
each picture. All 105 crossed both supporting planes. The first pair
was (28556, 104). The nearest vertex record was
14424 against kernel triangle 105. The mandible had no hits and a coarse
0–0.05109 mm interval. Counts alone give no penetration depth.

The kernel stays at (50, 0, 5.2) mm through 835. On 833–835 body pitch
0.65 and head pitch 0.60 give a combined 1.25 rad. Only the mandible takes
the additional 0.395 rad. In [motion.py](motion.py) the body solve brings
`MOUTH` to `KERNEL`. In [face.py](face.py) the same head-space point carries
the original mesh through the world-space constraint. Its inverse rotation
preserves the orientation at attachment. At 836 the head lifts with the
same relative grip. The foot targets, bill shape and transfer timing stay fixed.

### Section estimate in millimetres

Take the original head-space grip (41.7, 0, 10.55) and subtract the bill
hinge (32, 0, 13). For each XZ point on the central ring of [the whole
kernel](seeds.py), rotate by −1.25 rad about Y and add (9.7, −2.45).
Use the actual 32-sided ring with its shoulder folds. Culmen vertex 14424
is sample 88 of the final 112-point row. The centre section uses sample 84
on each final row, with the mandible rotated about its hinge. Indices start
at zero.

| Jaw | Central ring edge | Tip XZ | Edge slope | Old signed projection | Revised estimate |
|---|---|---|---:|---:|---:|
| Culmen | 7 to 8 | (10.10000, −0.54863) | +0.17074 | −0.00195 | +0.00508 |
| Mandible | 25 to 24 | (8.83032, −4.23494) | −1.05192 | +0.05125 | +0.00506 |

These are perpendicular projections on lines in the central section.
The old lower projection falls just beyond the end of its segment. Neither
row measures the closest pair of full surfaces. For a grip shift (dx, dz)
and edge slope m the upper projection changes by (m dx − dz) / √(1 + m²).
The lower takes the opposite sign with its own slope. Moving the grip back
0.049 mm and down 0.0155 mm gives **(41.651, 0, 10.5345) mm** and aims
near the middle of the 0.002–0.008 mm seating band on each side.

### Opening above the shoulder

The [W02 clearance study](CLEARANCE-W02.md#jaw-evidence) found 231,
238, 228, 232, 246 and 220 finite lower-jaw crossings at successive
half pictures from 830 to 832.5.
At 832.5 triangles 28840 and 343 shared a 0.068850 mm intersection line.
Its length gives no penetration depth. At 832 the descent was 99.82%
complete but the jaw still had 0.04108 rad to open, about 0.40 mm at the
tip. The upper jaw cleared throughout. Changing the dive would also move
the upper edge and the grip.

The mandible now opens from rest at 822 to 0.415 rad at 827. It takes up
the extra 0.020 rad smoothly by 833. Both turns use a cubic with zero end
speeds. The angle is 0.405 rad at 830 and about 0.39648 at 832. From
833 the original 0.395 rad hold, lift, second opening and swallow
retain their keys.

At 833 the W02 closest lower point in bill space was (8.83072, 0,
−4.23400) mm. Increasing the gape by one milliradian moves it about
9.7 µm toward world −X and 1.2 µm up. Project the local motion
(−4.234, 0, −8.831) µm against the measured direction to the kernel
(0.72477, 0.00048, 0.68899). It adds about 9.15 µm of separation per
milliradian near the seat. The extra angle at 832 therefore allows
roughly 14 µm for the last part of the closing movement. This local
estimate excludes the moving head and changes in the closest triangles.

The seated hinge height is 5.2 + 9.651 sin(1.25) + 2.4655 cos(1.25)
≈ 15.136 mm. The central lower tip is at Z ≈ 5.421 mm. Every point
of the lower horn lies within 9.85 mm of the hinge. In the closed
bill frame up to X = 9 mm, the absolute Y and Z bounds are 2.068
and 2.279 mm. Beyond that point they shrink to 0.498 and 0.979 mm at
most, with X ≤ 9.78 mm. This leaves over 1.28 mm above the 4 mm wire
crest even with the whole reach pointing down at the seat.

At 827 the descent still has 5.80% to go. The body origin is at least
33.13 mm high, body pitch about 0.60246 and combined pitch 1.17573 rad.
Rotate the neck offset (12, 0, 9) and the hinge offset (20, 0, 4) by
those respective pitches. Ignoring the small yaw gives a conservative
hinge height above 16.82 mm. Even the full 9.85 mm reach then clears
the 6.4 mm top of the kernel by over 0.57 mm. This is why the jaw
finishes opening here. Check the actual interpolated surfaces.

### Windows holds

1. Use the [guarded Windows setup](CLEARANCE.md#pickup-surface-distance)
   with the extended pickup diagnostic and fresh private output. Key the
   full feeding interval 792–878. Request
   `--only pickup --frames 822 823 824 825 826 827 828 829 830 831 832 833 834 835 836 --quarter-frames --full-keys`.
   Expect 57 reopened samples including the closed start, widest opening,
   832.75 and the full transfer. For a first pass starting at 826 expect 41.
2. Inspect both jaws' hit counts, `surface` intervals, triangle IDs,
   `jaw_bill_mm`, `kernel_bill_mm` and `wire_plane.height_mm`. Require
   positive separation on approach, each interval inside 0.002–0.008 mm
   at 833–836 and positive height above the wire throughout. Investigate
   any crossing, unresolved zero, downward overshoot or abrupt change of
   direction. Quarter pictures can miss shorter events.
3. Repeat [the native feeding study](BIRD-CHECK.md) with `--only feeding`.
   Reopen with scripts disabled. Inspect the Y = 0 upper wire of
   `Removable wire floor` at X = 50 mm. The wire axis is at Z = 3.78 mm
   and radius 0.22 mm. Kernel vertex 113 should meet its crest at Z = 4 mm
   through 835. Check the actual wire triangles and the ±0.005 mm plane
   tolerance. Confirm zero attachment at 833 and full at 834. At 833.5
   the weight can be fractional. Both transforms should coincide, keeping
   the kernel still through 835. Check both feet and seek backwards for
   any sliding or rotation jump. At 835.5 compare lift to **0.085282 mm**
   on full keys. The W02 control with 829–837 keys
   (`--frames 830 831 832 833 834 835 836 --half-frames` without
   `--full-keys`) gave 0.046793 mm. Blender's automatic handles differ
   with the keyed span. Both gave 0.336679 mm at 836.
4. Repeat the [100 mm pickup view](PRODUCT-W06.md#transfer) at 827, 830,
   832, 834 and 836 with the same lens and lighting. Inspect the lip,
   seam and both jaw edges. At 834 the left tip meets the pale rim near
   pixel (900, 402) in the 1920-wide image. Dark wires obscure its edge.
   Record the revision, reports, image paths and memory peaks. The pictures
   show continuity while the surface intervals resolve the small gaps.

## Native motion checks

For the authorised Windows diagnostic, use a fresh scene, the existing library directory, and the private MapV2 dictionary returned by `edit.read`. With `hidden_hours` on the module path the isolated check is

```python
from v11 import anatomy
from v11.contract import Study

ctx = Study(scene, library, "feet", 683, 480, 719, timeline)
ctx.bird = anatomy.build(ctx)
print(anatomy.verify(ctx, subdivisions=4))
```

The optional verifier needs Blender's NumPy. It restores the original time. It checks integrated flight timing and seeks backwards through available landmarks to compare the native hook, eye and tip with the pose. It projects evaluated pad and digit triangles onto XZ, includes their interiors and edges, then measures clearance from the ideal 6 mm radius. It rejects penetration beyond 5 µm, planted anchor drift beyond 2 µm, premature contact and low toe vertices beyond X 16 mm below Z 13 mm. Look for both entries in `gaps_at_683_m`.

The report lists the actual sampled windows. A three-picture study covers only its handles. Use separate fresh ranges for the feeding and final release checks, including at least bite −3 through +2 and departure −8 through +3. Assign `ctx.product = product.build(ctx)` before the bird for feeding. Quarter-frame samples can miss a shorter event. They compare with the nominal supports and do not establish contact with every rendered surface. Inspect shadows, cuff joins, the real fitted rail, jaw clearance, toe separation and full-speed playback after reopening with script execution disabled.
