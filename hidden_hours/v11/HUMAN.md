# The observer’s hands

## What goes into the file

[The Windows intake](HAND-INTAKE.md) identifies the original right hand. The only appended object is `Hand  - Realistic`, with **two spaces** before the hyphen, from `Library/human_base_meshes/human_base_meshes_bundle.blend`. The Creative Commons Zero dedication covers this Blender Studio and community mesh. The scan with conflicting licence notices is excluded. No body, face or rig is imported. Both hands now share one linked photograph for fine surface detail.

[hand.build(ctx)](hand.py) makes both hands from the same source. The 831-vertex cage with its original multiresolution modifier remains hidden in the study. A copy of the evaluated level-one surface supplies 3,300 vertices and UVs for deformation. A change to this input stops the build. The working surface adds sculpted relief, skin weights and shape keys, then evaluates the armature and a further one or two subdivision levels for draft or hero.

The [Windows cross sections and nail normals](WORKSPACE-INTAKE.md) supply the estimated pivots and roll directions. [human_rig.py](human_rig.py) centres the measured wrist and converts the original (X, Y, Z) to (−X, −Z, −Y) on the right, (+X, −Z, −Y) on the left. Both face palm down with fingers along local +Y. The reflected mesh reverses its faces. Neither rig uses negative scale. A uniform 0.90 fit gives approximately 0.185 m wrist to middle tip and 0.0775 m palm breadth. Inspect this against the 0.075 m wide case before changing individual joints.

## Editing a pose

The two **Wrist** empties carry position and orientation. Each native armature contains Palm, Forearm and three articulated segments per digit. The thumb chain starts at the saddle and includes its mobile metacarpal. Rotate the finger bones in pose mode. Keep segment lengths fixed. The forearm bends independently and carries the turned cuff. Shape keys named for each pressing finger flatten the pad and expand its edge. The material’s **Pad compression** value keys a small change of colour. Recheck contact whenever a control changes.

[human_pose.py](human_pose.py) measures the outer patch of each intended contact twice on the subdivided skin, once relaxed and once compressed. It uses that measured offset from the distal hinge. For the left hand it chooses one wrist position within reach of the opposed targets, then solves the two remaining links of each digit in its own bend plane. The middle finger moves under the lifted case as clearance opens. For the right hand, the target and finger rotations determine the wrist. The writing index stays with a moving key during the return. The other fingers keep different levels of curl. All motion is keyed directly on the absolute pictures from [interaction.py](interaction.py). Reopening the file needs no Python drivers or callbacks.

## Detail at the lens

[skin.py](skin.py) fits curved nail plates to the actual neutral surface with ray casts. A cuticle, darker fold, pale free edge and thin wall travel with each distal bone. The skin uses anatomical colour and pore coordinates fixed in the undeformed mesh. The flexion phase bends the main crease and a softer companion line with each joint. Inspect the response of the knuckle pads, dorsal tendons and fingertip ridges at the native crop. The revised Random Walk Skin scale is 0.00105 m with red scattering farthest. This is a lighting trial.

The sleeve turns inward over the forearm. Its rolled edge, ribs and longer folds have real geometry. The yarn coordinates follow the rest length over the folds. Inspect the cuff at its shortest wrist angle for an exposed cut end, excessive compression or contact with the worktop.

## Private skin photograph

Credit the anonymous photographer via [Pixnio](https://pixnio.com/textures-and-patterns/human-skin) and [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Image_skin_texture.jpg). The [CC0 1.0 dedication](https://creativecommons.org/publicdomain/zero/1.0/) allows modification without requiring attribution. Keep the credit and the [Windows intake record](SKIN-INTAKE.md) for provenance. The source and its derivatives stay on the private workstation.

Every hand study requires `Film/V11/Library/skin/Image_skin_texture.jpg`. The loader checks 1,040,257 bytes, SHA-256 `03947d566743beed2fe2357be32a1c3d195ab293d000c910d351e436daa17733`, 3693 × 2462 pixels and the metre scale. The JPEG remains external. Interpret it as sRGB and take luminance after conversion to linear light. Its colour never drives skin pigment.

The source has no ruler. **90 × 60 mm is an estimated full field** at the original 3:2 aspect, about 24.4 micrometres per source pixel. This gives roughly ten source pixels per 0.24 mm sampling radius and about three screen pixels per radius in the 1920-wide 100 mm profile. The EXIF print resolution does not establish a physical scale.

Mark’s 960-pixel preview inspection located hairs toward the left and softer lower corners. Sample the cleaner region between 49 and 77.5 percent across and 24.5 and 63.5 percent down from the top left. The central patch spans an estimated 25.65 × 23.40 mm. Four neighbouring samples stay inside the inspected margin. The **Skin | Local contrast in metres** group subtracts their mean, divides by local brightness with a shadow floor and attenuates extreme contrast. The signed result perturbs the bump and adjusts roughness by at most 0.05 in either direction. This is a relief estimate from a photograph.

The original wrist-space position and the fourth powers of the rest normal components control three projections. They follow the surface through joint bends. A small variation of the coordinates breaks up straight mirror boundaries. Local variation now modulates relief strength, and a lighter procedural grain sits over the photograph. The ridge mask fades across the edge of a finger pad while the nominal spacing stays at 0.48 mm.

Compare against the [W02 commands](HAND-W02.md#reproduction-and-integrity) in fresh folders. Match 1600 × 670, 16 samples, sharp neutral light, 1212 and 1214 at 75 mm, 1382 and 1396 at 60 mm, the open pair and both 100 mm profiles. Reopen with scripts disabled and confirm one linked JPEG of the expected size. For a closer check use the [profile setups](STAGE.md#inspecting-the-hands-alone) at 1920 with neutral and raking light, then inspect an undenoised crop. Track the same knuckle at 1212–1215 for texture drift. Look for stray hair marks, a repeated fold, a mirrored join or a flat pore pattern.

## Windows inspection

The builder has no room or camera dependency. In a fresh study from the approved Windows driver, `hand.build(ctx, neutral=True)` places an open pair at rest for an isolated comparison with the [intake image](review/hand-base.jpg). Use `ctx.hands = hand.build(ctx)` for the moving study. The surrounding driver owns the room, lighting, camera, save and reopen. Keep automatic execution disabled.

Each animated build prints **Hand surfaces** and stores the same per-picture JSON in the scene property **Hand surface measurements**. Values are in millimetres. A positive signed gap means air and a negative gap means penetration. The pad error compares the nearest vertex to the intended gap, including a deliberate hover. The lateral error compares the centre of the nearest skin patch to that target. Check the named part nearest the desk, deck, case, active key and neighbouring caps. Review flags begin at 0.20 mm normal error, 0.70 mm lateral error or 0.15 mm penetration into the checked solids. They flag work for inspection and leave the scene available to diagnose it.

| Absolute pictures | What to compare |
|---|---|
| 1137–1143 and 1150–1188 | Left side pinch, free middle pad, edge clearance, then the third supporting contact. |
| 1212 and 1213–1216 | Read the saved thumbnail at 75 mm. Pressure belongs on the left first. The right index approaches, meets the moving glass at 1214 and leaves without its nail touching. |
| 1255–1256 and 1270–1298 | Match both sides of the cut. Uncurl from underneath before the back sits on the desk. |
| N, T, 1382 and 1761 | Compare each moving top and the returned pad over the stroke. Check that the neighbouring fingers stay clear. |
| 1396 | At 60 mm inspect the accepted row, released Enter, wrist, nail beds and sleeve. Check the display and all reflections for faces. |

The device check samples vertices on the evaluated hand, nails and sleeve against analytical surfaces. `deck_site` gives the region, evaluated vertex, dominant bone and XYZ of the minimum. The deck model includes the rounded well, lower bed, trackpad and its recess, grille and hinge opening. Individual key checks use the full cap footprint as a conservative bound. Small bevels, relief on the hinge, switch parts within the well and openings in the speaker mesh need the real device. Compare the same frames in profile and through the final lens after reopening.

## What changed after the first Windows study

I inspected [all five W01 views and the measurements](HAND-W01.md). At 1382 the right index was seated. Vertex 16912 belonged entirely to **Thumb 3** at (126.4475, −19.4511, 9.1283) mm. This is on the solid palm rest, 31.95 mm to the right of the trackpad and 21.45 mm below the key well. The 11.5 mm deck top explains the 2.372 mm penetration. The revised thumb lifts from its saddle independently of the index. Compare the silhouette at 1396 with the [independent thumb and little finger postures in figure 6](https://stacks.cdc.gov/view/cdc/185811/cdc_185811_DS1.pdf#page=9). The existing 60 mm crop hides the wrist and the loaded index, so also use the [profile and open pair](STAGE.md#inspecting-the-hands-alone).

At 1212 and 1214 the two thumbs intersected even though the device measurements passed. Keep the two jobs separate as in the [two-handed index grip](https://michaelkipp.de/publication/LehmannKipp18.pdf#page=3). Compare the actual extent of the flattened pad to [the contact measurements in figure 6](https://eprints.whiterose.ac.uk/id/eprint/116164/1/SRT%202017%20Measuring%20Finger-Pad%20Contact%20Area%20ARC.pdf#page=9). The study markers have no place in the shot.

W01 also showed sharp ridges in the right webs, an abrupt left fold and very smooth knuckles. The joint weights now blend through connected edges around the four measured webs, leaving the distal patches fixed. The same 0.90 fit retains the hand breadth and wrist lengths. Look for an uninterrupted wrist into the cuff, unequal sleeve folds, a soft proximal crescent under the nail, narrow pigmented edges and local warmth around the knuckles.

## What the seven W02 views revealed

I compared [all seven W02 studies](HAND-W02.md) with the five W01 views. The open control, right hand and space between the hands had zero reported crossings. The right webs softened and the opposed thumbs separated. At 1214 the right index met the glass with 3.061 mm nail clearance. Enter at 1382 was seated and the free thumb cleared the deck by 2.805 mm. The 60 mm crop hides the loaded pad and most of the wrist. The Enter profile shows the flattened skin, but its receipt gives no independent nail-to-key distance.

**The left grip still failed.** At 1211–1215 the skin entered the case by 0.192 mm despite three seated pads. Each pose had 308 left self-crossing triangle pairs, including 137 between the proximal index and middle fingers and 77 within the first two index links. At 1381–1383 and 1395–1397 the unseen hand was still trying to fit the phone after release. It had 2,030 crossing pairs and a peak middle/ring web ratio of 4.026.

The new pose turns the left knuckles diagonally across the near corner and rolls the outer palm down on lift. The middle finger first points down outside the wall, then comes under the back. Its bend plane sets the roll of the second link. The joint weights now share the bend over a measured distance on each side of the hinge. Once released, the fingers return to the splay of the Studio hand with a small staggered curl. On the right, the free thumb bends more at the tip over the phone. The fingers gather separately while the index follows the original contact.

The [open pair](review/hand-w02-open.jpg) showed a red line across both sets of knuckles. Each finger used the same crease at phase zero. The revision reserves paired folds for the finger joints and sculpts individual knuckle heads with offset warmth and tapered extensor ridges. Compare the thumb-side hollow with the [wrist photograph and tendon labels](https://commons.wikimedia.org/wiki/File:Anatomical_snuffbox_IMG_6853_a.jpg). The [tap profile](review/hand-w02-tap.jpg) showed a broad polished highlight, a square pale tip and uniform grain. The nail beds now vary in length and curvature with a softer cuticle, finer exposed edge, 0.36 mm wall and less coating.

## Reading the crossing check

[collision.py](collision.py) triangulates the evaluated skin and nail surfaces in world space. A bounding volume hierarchy finds intersecting pairs. The check drops triangles sharing vertices, tangencies, coplanar touches and the designed junction between each nail and its own distal skin. It counts crossings with other fingers and the other hand. The scene property **Hand neutral crossings** holds the open control before animation. Each animated row in `hand_surfaces` includes the control and the posed `crossings`. Check `left_self`, `right_self` and `between` independently. Any positive count warrants inspection, including in the control. These are triangle pairs, so compare with W01 by location and contact type. W01 used polygon pairs.

Up to four examples give the dominant bones or nail names, counts and an approximate location in millimetres. `max_web_ratio` compares the most stretched sampled edge on each hand with its neutral length. Inspect the named region for folds even with zero crossings. This check covers the skin and nails. It does not measure overlap depth, completely enclosed geometry, sleeves against skin or motion between samples.

## What changed after motion W01

[Zoe’s first native replay](HAND-MOTION-W01.md) measured 16 pictures on Windows at `acb7cab`. The two left self-crossing problems from [the W02 stills](HAND-W02.md) cleared. Left case clearance at the tap reached zero. Enter and Relax had no flags and both hands had zero vertex travel at the 1255–1256 cut. The replay produced no new pictures.

The thumbs still crossed from 1212 through 1216. Every pair involved Left Thumb 2 against Right Thumb 3 or its nail. At 1213 the nail accounted for 12 of 196 pairs. At 1214 all 138 were skin, near (−134.44, −167.21, 131.62) mm. Left thumb/index stretch reached 3.3975 times neutral and middle/ring reached 2.1799. Ring/little compressed to 0.4891. The same strains persisted at the cut after the right hand had withdrawn.

The correction is asymmetric. The right hand turns around the planted index by up to 0.24 radians about the glass normal. At an estimated radius of 100 mm this moves the free thumb along an arc of about 24 mm. That estimate describes the turn and gives no measured clearance. The wrist follows from the loaded patch. Level keys receive zero extra rotation.

The support thumb stays at the same side contact. Its knuckle follows the resting saddle direction with a lift over the near corner. Only the supporting hand receives a second weight blend along connected skin near the thumb web. Calibrated distal vertices remain pinned. The ring and little fingers spread less at their bases while the outer joints finish the curl. Device targets, edit, compression curves and diagnostic thresholds are unchanged.

## Paired follow-up on Windows

Use the [isolated motion command](HAND-CHECKS.md) with `--only tap --out Tests/HandsTap02` in a fresh process. Compare all six rows against `HandsTap01` at 1211–1216. The baseline glass gaps are 5.8765, 2.1395, 0.3229, 0, 0 and 1.6218 mm. Inspect both nails, all four loaded pads, each crossing count and all four `web_ratios` per hand. Check the individual ranges even when only the highest stretch appears in the summary.

Repeat with `cut`, `enter` and `relax` in separate unused folders. Require the exact held cut and preserve the seated Enter return with positive deck clearance. Then check `pickup`, `lift`, `hold`, `setdown`, `release`, `date`, `species` and `repeat` for roll, slide or a passing collision. Compare the 75 mm hover and touch and 100 mm profile with W02, including the wrist framing and space beside the left knuckle. Review all seven matched views before accepting the hands.

W02 on the Windows laptop sampled 3,188 MiB peak GPU use and about 17–32 seconds per isolated view. Those numbers belong to W02. Record W03 memory and wall time separately, including the cost of the new node and skin weights. Real device shadows, wrist framing, nail clearance at the key bevel and crease stability in motion still require native Windows inspection.
