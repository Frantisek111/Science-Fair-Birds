# Great tit plumage

The references, authors and published measurements are in [the feather survey](refs/FEATHERS.md) and [the wildlife survey](refs/WILDLIFE.md). The geometry and material fields are original. No image cutout, previous robin mesh or third-party feather texture is used here.

## Coat

The character builder supplies the world thorax, its head pivot and the undeformed surface rings. [groom.py](groom.py) interpolates positions and pigmentation on those rings, derives a normal and tangent from each patch and samples the original neck weights at three different points along the tuft. The resulting mesh shares the same head hook as the skin. Edit its atlas weight group together with the underlying skin when making a large change to the head.

Six layers cover mantle, breast, head, two ear patches and thighs. At hero density the code attempts 28,150 tuft locations and another 620 per eye at the lid margin. It excludes the aperture and tips that leave the intended range. Each large tuft includes a ridged central taper and four to eight finer curved barbs. The exposed tips follow the local surface, while irregular strands stand a little above their neighbours. Lift and reach vary between crown, breast, belly and thigh. The **Fibre tint** attribute stores linear colour with roughness in its fourth channel. The mixed translucent lobe is restrained so the crown remains dark. The random seeds stay fixed on a given detail setting across all cameras.

## Wing and tail

The authored landmark tables in [wing.py](wing.py) use millimetres. They are converted to metres for geometry and scene transforms. The 16.65 mm shoulder segment, 19.42 mm forearm and 15.88 mm hand are working rig dimensions. They are not measurements of a skeleton. The three controls on each side form an editable chain. At each pose the forearm and hand reverse a little later than the shoulder. The forearm turns the inner group, the hand carries the primaries and the small leading feathers lift during braking.

The two wings each contain ten numbered primaries, nine secondaries including tertials, eight carpal coverts, nine greater coverts, eleven median and fourteen lesser coverts, twelve underwing feathers, three alula feathers and twelve scapulars. The shorter rows are modelling choices. The long shafts start from the specimen lengths less a buried portion. A single light bar is formed by the greater-covert tips. The six pairs of rectrices spread from the tail root and carry lighter outer webs. Upper and lower surfaces have distinct pigmentation, with geometric shafts, asymmetric webs, narrow breaks, separated barbs and a rest-space field that follows the sweep. The long feathers have an editable **Load at tip** shape driven by the stroke.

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
