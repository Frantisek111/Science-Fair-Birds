# Great tit plumage

The references, authors and published measurements are in [the feather survey](refs/FEATHERS.md) and [the wildlife survey](refs/WILDLIFE.md). The geometry and material fields are original. No image cutout, previous robin mesh or third-party feather texture is used here.

## Coat

The character builder supplies the world thorax, its head pivot and the undeformed surface rings. [groom.py](groom.py) interpolates positions and pigmentation on those rings, derives a normal and tangent from each patch and samples the original neck weights at three different points along the tuft. The resulting mesh shares the same head hook as the skin. Edit its atlas weight group together with the underlying skin when making a large change to the head.

Six layers cover mantle, breast, head, two ear patches and thighs. At hero density the code attempts 28,150 tuft locations and another 620 per eye at the lid margin. It excludes the aperture and tips that leave the intended range. Each large tuft includes a ridged central taper and four to eight finer curved barbs. The exposed tips follow the local surface, while irregular strands stand a little above their neighbours. Lift and reach vary between crown, breast, belly and thigh. The **Fibre tint** attribute stores linear colour with roughness in its fourth channel. The mixed translucent lobe is restrained so the crown remains dark. The random seeds stay fixed on a given detail setting across all cameras.

## Wing and tail

The authored landmark tables in [wing.py](wing.py) use millimetres. They are converted to metres for geometry and scene transforms. The 16.65 mm shoulder segment, 19.42 mm forearm and 15.88 mm hand are working rig dimensions. They are not measurements of a skeleton. The three controls on each side form an editable chain. At each pose the forearm and hand reverse a little later than the shoulder. The forearm turns the inner group, the hand carries the primaries and the small leading feathers lift during braking.

The two wings each contain ten numbered primaries, nine secondaries including tertials, eight carpal coverts, nine greater coverts, eleven median and fourteen lesser coverts, twelve underwing coverts, nine axillaries, three alula feathers and twelve scapulars. The shorter rows are modelling choices. The long shafts start from the specimen lengths less a buried portion. A single light bar is formed by the greater-covert tips. The six pairs of rectrices spread from the tail root and carry lighter outer webs. Upper and lower surfaces have distinct pigmentation, with geometric shafts, asymmetric webs, narrow breaks, separated barbs and a rest-space field that follows the sweep. The long feathers have an editable **Load at tip** shape driven by the stroke.

The bird clock supplies continuous elapsed seconds, phase, extension, fan, braking and load at every absolute frame. The rig bakes native transform and shape keys during construction. All hooks, shapes and animation remain available with automatic project scripts disabled. The driver keys the selected study and its adjacent pictures. A longer motion pass requires the full requested range. Never stretch a three-frame study to generate the landing.

## Where to inspect

Use the [Windows study procedure](STAGE.md) and the original MapV2. Compare `--kind portrait --component body --light neutral` with `--kind portrait --component bird --light neutral`. The latter should show the eye aperture clear of stray barbs, a shallow directional change under the cheek and a softer edge around its white border. For a profile including the entire folded wing, use the bird component and `--camera -1.546 -.511 .148 -1.546 .12 .123 -1.52 .105 .124 110 16`. Keep settings and camera fixed while varying just the light. Check both shoulders, tail roots, elbow silhouette and feet against the fitted branch in the integrated study.

Inspect 489 during release, 574 in flight, 608 and 609 on either side of the edit, 682 through 684 at contact, and 710 during the return to a wider camera. For a side-on view of the fan choose a framing that shows both tips in their highest and lowest positions. Scrub forwards and backwards across the same keys after reopening the file. Check for holes at the wrist, a second bright bar, vane intersections, bright edges at the throat, a bare ring around the eye, inconsistent shaft lengths, kinked down near the hocks and detached tips on the near wing. Compare the same face and plumage on the clean photograph at 1068 before allowing that photograph onto either indoor display.

The geometry counts and anatomical targets above describe construction. Acceptance requires actual Windows Cycles inspections and an owner-reviewed moving test.

## What changed after Bird01

The [first Windows profile](BIRD-W01.md) exposed two rounded limb segments, several squared white tips, a bare ring around the eye and a folded primary well below the tail. Compare with the [Franklin side photograph](https://commons.wikimedia.org/wiki/File:Parus_major_poised.jpg). Follow the continuous olive shoulder through the slate upper arm and narrow chalk tips. The long feathers overlap in steps that run into the upper surface of the tail. The lower eye rim is dark among the short facial filaments.

The new [leading edge](leading.py) puts 4,560 groups of short marginal barbs on each wing and tapers the soft core. **Flank camber** turns the web of each feather around the same layered body contour as its neighbours when folded. Each attachment moves in the local coordinates of its joint throughout the fold. The tips flatten and splay into their individual camber on opening. Inspect both intermediate poses, especially 491–492 and 701–702. The closed form and stroke load are separate shape keys. The brow field now uses the projected eye aperture shifted 0.5 mm toward the bill, with 2.26 and 2.02 mm radii and a fringe of much shorter tufts.

For the second 411 profile use `--camera -1.546 -.602 .142 -1.546 .12 .112 -1.52 .105 .124 105 16` to include the perch and toe tips. Compare against both the first profile and a matched neutral close-up. The later view still needs a real sky catchlight and the branch at its working scale. Check the folded geometry and eye at full resolution before considering a landing sequence.


## The third shoulder study

The [second profile and head](BIRD-W02.md) show how the short blue shafts poked through the leading edge and the olive scapular roots left a black notch toward the head. The [side portrait by Francis Franklin](https://commons.wikimedia.org/wiki/File:Parus_major_poised.jpg) shows contour feathers between those tracts. Follow their sweep from the dark hood to the olive scapulars and through the steel blue marginal coverts above the elbow. The pale bar is confined to the greater covert tips nearer the tail.

The revised [mantle](mantle.py) uses a field on each shoulder. Each tuft has a short cambered core and fine projecting edges. The roots follow the same local coat profile as the cheek and breast. The tip envelope rises over the folded wing. As the upper arm clears the shoulder, **Arm clears mantle** settles the field into the undercoat and exposes the running edge of the articulated wing. The separate flight shafts remain on their joints. Their folded envelopes turn back toward the body at the front and along the shoulder. The inner remiges are shingled so the fine leading trim sits just outside the preceding web. The revised narrow wing bar is carried on the moving greater coverts. Open a single feather in Edit Mode to inspect its separate tapered distal filaments.

In the next Windows study keep the W02 head and profile as matched controls. At 411 also inspect from the bill end with `--camera -1.35 -.575 .149 -1.546 .12 .112 -1.52 .105 .124 105 16`. At 574 inspect the near axilla and the far wrist, then the feet from beneath with `--camera -.490 -.212 .028 -.391 .016 .138 -.391 .005 .134 100 19`. At 701 check for a loose corner above the closed shafts. Watch for scallops, through-holes, repeating terminal tips or any blue remnant on the uncovered body in flight. These are geometry changes for evaluation. The W02 images still show the previous build.


## Fourth study of the contour and flight feathers

The [garden portrait](GARDEN-W02.md) has a nearly straight brush of cheek feathers. The lower edge of the blue patch casts an abrupt dark ledge, while the greater coverts end in a row of white scallops. The [earlier entire bird](BIRD-W02.md) also has daylight between the long primaries and the tail. Compare the next pictures with both of those angles and with [Franklin's low profile photograph](https://commons.wikimedia.org/wiki/File:Parus_major_poised.jpg).

* The primary tips follow a lower arc over the tail. The last three secondaries turn over the rump, reducing the area of their upper webs seen edge on. The white trim narrows around their tips.
* The greater coverts overlap on a diagonal and carry a broader terminal fringe. The fine detail of each web and the larger groups of barbs share the same local coordinates. Part the wing and the detail stays with the filament.
* The olive and slate filaments cover a wider section of the shoulder and turn around the alula. On the outer upper slope the opening key moves both lateral depth and height so the filaments lie against the body when the arm uncovers it. A short set of nine feathers lies under each upper arm. These remain children of the shoulder joints for the [clearance check](CLEARANCE.md).
* The ear patch parts into groups above and below the shaft of the bill. Adjacent tufts vary in curvature, hue and lift. Check both cheeks in profile and at the feeder. The eye opening stays protected by the same projection check.

Compare against the [W03 views](BIRD-W03.md). Inspect 411 from the 148 and both 105 mm positions. At 574 the alula should follow the leading edge and part slightly as the bird brakes. The last underside view showed the feet. Aim a second lens directly at the near shoulder to see what the elbow exposes, then follow it through 701 in the fold. Look for an empty notch, an overtly pale armpit, blue brush showing through the breast, any abrupt bend or stripe and a visible slot between primary tips and fan. Test the actual geometry and contact at 683 and 710 before any motion screening. All of these adjustments remain provisional until photographed on the Windows computer.

## Folding the olive saddle over the upper web

The [daylight close-up](GARDEN-W03.md) still showed a smooth patch on the upper shoulder. The inner end of the blue patch reached the greater coverts as a step. Compare the direction and thickness of pale margins in [Franklin's low profile](https://commons.wikimedia.org/wiki/File:Parus_major_poised.jpg) with the more upright [North Rhine-Westphalia portrait](https://commons.wikimedia.org/wiki/File:Great_tit_(Parus_major),_North_Rhine-Westphalia.jpg). The narrow lines of the outer secondaries continue towards the rump under the broader, pale-edged inner feathers.

The dorsal contour is now measured along the actual back. A soft bend rolls the upper scapular and covert webs just under the surface supporting the short olive filaments. A second row of shorter tufts runs across the place where those large feathers used to stand above the back. When the arm lifts, the same native key still unfolds the web and exposes the underlying groom. The long feathers use two extra samples across the outer web. This makes the pale edge narrow enough to fade before the end of the tip. On the folded secondaries the last part of the vane turns under the next feather.

Compare 411 in daylight and in the two neutral whole-bird angles. Look for uninterrupted lines with a slight fan, a naturally frayed white band, fine strokes running over the upper back and a rounded transition into the dark hood. Check 574 from a lower angle and 701 during the fold as well. If a white stripe disappears, inspect the angle of that web and the overlap first. The moving proof must also rule out a pop as the arm passes the mantle.

## Bringing the elbow under the leading edge

The [W04 underside](review/bird-w04-under.jpg) at 574 exposes an angular elbow. Short dark points project above the forearm, while several pale shafts cross underneath. Look at the rounded surface from shoulder to wrist in the photographs by [Misiuji100](https://commons.wikimedia.org/wiki/File:Great_tit_landing.jpg) and [Kuźniar](https://commons.wikimedia.org/wiki/File:Parus_major_in_flight_01.jpg). An [anatomical description of the leading fold in an owl](https://pubmed.ncbi.nlm.nih.gov/29865371/) informed the way this surface moves. All dimensions here belong to the reconstructed great tit.

The feathered fold in [leading.py](leading.py) spans the moving triangle of shoulder, elbow and wrist. **Wrist reach**, **Elbow station** and **Trailing edge** drive the skin and its short feathers together. The upper and lower coverts now grow from inside the forearm and curve around its contour. The axillaries start closer to the humerus. In the closed pose the olive scapular ends turn behind the white bar. Fine breaks occur at different positions along neighbouring long feathers. The tail keeps its previous silhouette and wear.

For comparison repeat the [W04 controls](BIRD-W04.md). At 411 inspect the small olive projection over the white bar and diagonal line of notches visible in the previous head and front pictures. At 574 look along the underside of both wings. Check the nose of the fold in the flight view and watch the space above the feet clear as the bird brakes at 683 and 689. In the 701 view there should be no triangular bulge, gap above the shoulder or stripe under the wing. Reopen the study, check the toe paths again and check for abrupt motion or a reversal in the leading fold before shooting the sequence.

## Sweeping the long feathers over the tail

The [fifth side view](review/bird-w05-profile.jpg) shows several broad, even shelves on the folded wing. In [Francis Franklin’s low profile](https://commons.wikimedia.org/wiki/File:Parus_major_poised.jpg) the narrow margins come together as they cross the rump. In [Hobbyfotowiki’s higher angle](https://commons.wikimedia.org/wiki/File:Great_tit_(Parus_major),_North_Rhine-Westphalia.jpg) broader and rounder inner feathers curve over that fan. [A third oblique view](https://commons.wikimedia.org/wiki/File:Great_tit_(Parus_major)_2020.jpg) shows how the long pale lines turn away from the observer.

The old folded pose wrapped the feathers around the lateral flank but kept a similar spacing in height most of the way along the shaft. `wing._over_rump` now rolls part of the visible width onto the dorsal surface. Each neighbouring edge follows the same distance from the breast. The secondaries start the turn near the wing bar, the primaries further back. Their shafts and lateral margins converge separately. The three broad tertials keep more of their height. The shaft roots, specimen lengths, tail fan and spread clock are unchanged. Compare the narrow, less regular pale margins in [vane.py](vane.py) under the original neutral source before judging a sunlight change.

At 574 check the [wrist and underwing](review/bird-w05-under.jpg). Both tapered arm sections used to narrow at the same place. The front fold now keeps a little more of its cross section there. Short feathers on the underside have independent sweep, duller tips and a fringe facing the underside. At 701 the feathers over the elbow have a little longer to slide across the folding wing.

Repeat the matching [Windows controls](BIRD-W05.md) at 411, 574 and 701. Also inspect the settled fan at 719, and look down onto the folded wings to catch hidden crossings. In the native file compare the long webs with the tail at several points of its independent pitch. Resolve intersections and check the shutter interval before approving a transition. A photograph of the profile alone cannot establish tail clearance.

## Alternatives if the groom falls short

No paid asset has been bought or downloaded. [Triduza's animated rig](https://www.turbosquid.com/3d-models/great-tit-animated-1385915) lists FBX and Maya versions. If considering it, ask the artist for a Cycles close-up showing the eye, toes and unfolding wing and confirm the licence permits the intended project handoff. [Yuriy Dulich's groom](https://www.artstation.com/marketplace/p/63qK/great-tit) specifies Maya, Yeti and Arnold. A Blender production would need an artist-supplied export of the groom with its animation and new shaders. These are possible references for a buying decision. Neither listing establishes a working replacement for this production.
