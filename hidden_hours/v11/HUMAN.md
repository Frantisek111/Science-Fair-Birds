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
| 1105–1143 and 1150–1188 | Reach over the case, left side pinch, free middle pad, edge clearance, then the third supporting contact. |
| 1212 and 1213–1216 | Read the saved thumbnail at 75 mm. Pressure belongs on the left first. The right index approaches, meets the moving glass at 1214 and leaves without its nail touching. |
| 1255–1256 and 1262–1314 | Match both sides of the cut. Uncurl from underneath before the back sits on the desk. Lift the left hand clear as the right approaches N. |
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

## What the integrated room revealed

The [W02 replay](HAND-MOTION-W02.md) at `170b5d5` cleared all self and between-hand crossings in 16 sampled pictures. The left thumb/index web still reached **2.2161 times rest** throughout Tap and Cut, including when the right hand had withdrawn. In the [seven room views](ROOM-W01.md) the skin forms a taut strip across the bottom of the phone in Alert, Touch and Photo. Touch shows only a faint index nail seam and the middle finger covers the time. The 100 mm Tap profile shows a uniform pink bed, while Key shows a projecting lip. The typing fingers keep much the same hooked outline through Log.

In the [phone gesture reference](https://images.unsplash.com/photo-1634043319642-68e6d6288800?w=800&fit=max&fm=jpg&q=78) the index leads alone. Three fingers curl underneath and leave a small opening opposite the thumb. In the [keyboard reference](https://images.unsplash.com/photo-1758874573138-f3dd1ed25c7e?w=644&h=640&fit=max&fm=jpg&q=79) the fingers make low unequal arches, with pale nail margins and light breaking at the joints. Both previews inform posture and light only. Neither supplies texture or geometry.

## The first cupped grip in motion W03

**First web cup** is an editable left-hand shape key. Calibration uses the full tap cue in every study so that the same shape serves a single picture and an entire range. The palm rolls and lowers slightly as the third pad takes weight. The fit draws the first web toward the wrist and away from the glass, then shares strain along connected edges. The contact patches stay pinned. Three 1 mm probes measure how the actual armature rotates a local displacement. Their inverse maps the adjustment back into the undeformed skin. Subdivision, neutral pose and zero compression are restored before the collision baseline. The key fades with support and pinch.

The pointing pad is measured again at a shallower angle. Its two longer links relax separately after the spring returns. Each free finger follows its own bend through the phone tuck and keyboard release. The finger backs follow the bend through vertical. The skin has shallower wrist tendons and broken creases at the joints. The nail sides curl into the fold and the pale margin narrows toward the corners. The central margins range from roughly 0.53 to 0.77 mm with a 0.29 mm wall. The cuff turns back on a 3.5 mm radius with short folds on the inside of the wrist. Its knit coordinates remain attached to the cloth.

## Paired Windows comparison for W03

Use the [motion check](HAND-CHECKS.md) in separate fresh processes with `--only tap --out Tests/HandsTap03`, then `cut`, `enter` and `relax` with matching new folders. Preserve the W02 measurements for comparison. Check the saved controls, all four web ranges on each hand, nail and skin crossings, patch offsets and deck clearances. Keep the 0.5–1.8 review band. A clean triangle count cannot clear a stretched web.

| Pictures | What to compare after reopening |
|---|---|
| 1194, 1212, 1214, 1235 | Compare the revised phone camera with the [W01 alert](review/room-w01-alert.jpg), [touch](review/room-w01-touch.jpg) and [photo](review/room-w01-photo.jpg). Look for a cupped base without folds through the case, a clear alert before touch, and independent free fingers. Check the cuff along the inside bend. |
| 1211–1216 | W02 glass gaps were 5.8765, 2.1395, 0.3229, 0, 0 and 1.6218 mm. Check all three support patches, both thumbs and the [100 mm tap](review/room-w01-tap.jpg) for a flattened pad, distinct cuticle and no projecting lip. |
| 1255–1257 | Match both hands across the cut. W02 showed zero corresponding skin and nail travel from 1255 to 1256. Check the first web again with the other hand clear. |
| 1382, 1396 | Compare [Enter](review/room-w01-enter.jpg), [Log](review/room-w01-log.jpg) and [the key profile](review/room-w01-key.jpg). Keep Enter seated through the return, with positive clearance to the nail, other keys and deck. W02 deck gaps were 2.805 and 9.065 mm. Look for an opening hand at release. |

Use the remaining windows in [HAND-CHECKS.md](HAND-CHECKS.md) for pickup, the bend through vertical, setdown, N, T, travel between keys and repeated Enter. Inspect the case bevels and cuff against the modeled devices. The probes cover whole pictures and omit sleeve-to-skin contact.

## Editing the flat pinch and supported grip

[Motion W03](HAND-MOTION-W03.md) kept all three left contacts at Tap and recorded zero crossings between the hands. In [the five follow-up measurements](HAND-WEB-W01.md), the full cup reduced the neutral area touching long edges at 1214 from 268.045 to 112.515 mm². Even so, 146 edges stayed over 1.8 times rest throughout the control range. A separate patch under Thumb 3 reached 7.148 mm below the desk at 1281 with the cup at zero.

[The W04 fit](saddle.py) uses the same connected cage for two loaded poses. **First web cup** takes the loaded Tap pose at 1214. **Flat pinch** takes the seated phone at 1281. Each begins with a pull toward the near end of the phone. The fit shares the load across the palm and first thumb joint, limits shear along both diagonals of each quad and corrects its projected area. The other webs and the distal patches stay pinned. The two fits run once during calibration. Their native key values sum to the pinch amount, with support determining the share of the cup.

**Thumb pad roll** works independently of the web. The phone wall is the pivot plane. A small turn about its normal raises the tip. The loaded skin and thick nail decide how far the bone needs to rise. The soft side of the pad moves relative to the nail bed and the final rim is measured again to place the joint. On the left skin object inspect **Flat thumb roll in radians** and **Seated thumb shift in mm**. The latter is a vector in the rest mesh frame. The roll stays full below 11 mm of low-edge clearance during the pinch and releases by 72 mm. The last middle joint curls relative to the second link as clearance rises. The right thumb opens at the base on key release. No phone, desk, key or edit control changes.

## Held comparisons for motion W04

Use the [native replay](HAND-CHECKS.md) in fresh Windows folders such as `Tests/HandsTap04`. Keep the W03 projects and the W01 web measurements intact. The saved `build.Left.first_web` and `build.Right.first_web` rows include the shortest and longest relative edges, the original witness ratios in `watched`, face area extrema and the neutral area touching long edges. The hero reference covered 1,739 edges and 935 faces per hand. The reopened replay independently measures the web edge ranges, patches and crossings on its sampled pictures. The new face statistics are build measurements.

| Window | Held comparison |
|---|---|
| Tap and Cut | At 1214 check left 35419–35422 against 2.31979 and 17306–35418 against 2.28386. Inspect the full patch for compression as well as stretch. Match the W03 glass gaps above, the three seated support pads, nail clearances and zero corresponding vertex travel at 1255–1256. |
| Lift and Setdown | Compare 1150 with 1277. Follow Middle 3 through 1160–1162 and 1271–1273, then the thumb at 1278–1281. Require positive desk clearance and an empty `skin_below_desk`. Use `desk_site` for the nearest vertex, bone and phone coordinates. W03 bottomed at left vertex 34252. |
| Enter and Relax | At 1382 compare deck and Right Shift clearances with 1.128 and 1.541 mm. At 1395–1397 inspect right 35404–35405, formerly 0.46298 times rest, and the 23 faces below half area. Check the key return and all free fingers. |

Review either edge extreme outside 0.5–1.8 times rest, any face below half area, any crossings, a wrist step above 15 mm or a joint step above 25°. Keep the 0.20 mm normal and 0.70 mm lateral pad limits. [W04](HAND-MOTION-W04.md) cleared the desk by 0.914 mm at 1281. The left web still exceeded 1.8 during the hold and [the next build sample at 1282](ROOM-W02.md#contact-evidence) reached 1.906722. Motion remains under review.

## Opening the hand above the case

[The opening study](HAND-OPEN-W01.md) caught the proximal left index crossing the middle finger at 1137–1138 and 1284–1290. At 1285 pad pressure had reached zero, but the fingers still reached around the case. Both fitted shapes were off and 494 long edges touched 358.309 mm² of neutral tissue. The wrist warnings came later.

**Open pinch** adds a third editable fit at 1285. It takes over from **Flat pinch** as the pads unload, then fades with the advancing or retreating knuckle line. The thumb unwinds a little ahead of the outside fingers. Each free hinge turns relative to its parent. The fit uses 32 additional relaxation passes on all three poses. During the first 24 the attraction to the initial hollow fades, leaving the edge, shear and area constraints to redistribute the load. The calibration pictures are the same in a single still and in a range.

The following distances are guides in [interaction.py](interaction.py). The long reaches accelerate for the first 22% of travel time and slow over the last 22%. This leaves a steady middle speed of about 8.8 mm per picture for the left horizontal guide. Measure the actual wrist and skin after the pose solve.

| Pictures | Motion to inspect |
|---|---|
| 1106–1134 | The supporting hand covers 100 mm across and 164 mm along the desk in the phone frame. The guide rises up to 20 mm above its 56 mm clearance offset. It starts to lower at 1129. |
| 1136–1142 and 1281–1285 | The unweighted thumb and index guides open by 2.2 and 1.4 mm respectively, formerly 14 mm each. Pinch stays full from 1142 through 1281. The palm starts to rise as the case comes to rest. |
| 1286–1314 | The guiding wrist gains 56 mm of vertical clearance by 1293, plus the travel arc. The lateral return begins above the case. Watch the stagger at the free tips and the cuff as the wrist turns. |
| 1262–1304 | The right hand has 42 frame intervals to approach N. The cut stays parked. The first key still bottoms at 1316. All phone, glass, cap, display and edit paths stay on the original clock. |

Use the [W05 Windows comparisons](HAND-CHECKS.md#opening-the-grip-in-w05) before judging the motion. In the [W02 Lift](review/room-w02-lift.jpg) the index hooks tightly around the case. [Photo](review/room-w02-photo.jpg) shows a smooth arc of skin below the bezel. [Down](review/room-w02-down.jpg) hides part of the species and the disclosure, with a bright line across the glass. Check these silhouettes under the same corner lighting, then inspect the opening from 1282 through 1290. W02 supplies a measurement at 1282 and no photograph of the open grip. Check the right hand entering the desk view, the cuff and physical key return too.

## Residual stretch in Open pinch

The Windows opening runs at `46d6830` found zero crossings through Approach, Pickup, Release and Type. Edge 6877–36625 still stretched in the left thumb web. At 1136 the case already cleared the hand by 11.691 mm. Nine long edges touched 5.50301 mm² of neutral tissue on approach at 1136 and on release at 1288. The two peaks differed by 0.000009. The loaded poses at 1142 and 1281 both measured 1.724370, down from 1.754257 with the earlier fit.

At those two seated pictures the phone centre is (−208, −52, 5) mm in world space with zero pitch and 0.085 rad yaw. Its back rests at desk height. The table gives guide positions in **phone-local mm**. The first pressure value applies to both side pads and the second to the middle pad. Roll is 1 and support is 0 throughout these four controls.

| Pictures | Thumb guide | Index guide | Side / middle pressure | Flat / Open pinch | Measured peak at `46d6830` |
|---|---|---|---|---|---|
| 1142 and 1281 | (37.5, −56, 2.7) | (−37.5, −31, 2.7) | 1 / 0 | 1 / 0 | 1.724370 |
| 1139 and 1283 | (38.6, −56, 4.687654) | (−38.2, −31, 4.687654) | 0.5 / 0 | 0.5 / 0.5 | 1.781107 |

The half-pressure guides have risen 161/81 mm from the seated height. Check those guides and weights again when comparing the new skin. The half-pressure peak can move because the free shape contributes half of the displacement there. The seated shape has zero free contribution.

With pressure gone, the opposed fingers still span the case. The [calibration](human_pose.py) gives **Open pinch** alone 96 extra sweeps to spread the remaining strain along connected skin. The [solver](saddle.py) keeps full attraction to the initial hollow for steps 0–80, reduces it over 81–103 and reaches zero at 104. The two loaded fits still end at 111. Steps 112–207 continue the same edge, diagonal and area constraints in 48 alternating pairs with the contact pins unchanged. This costs one longer calibration per hand pair. It adds no per-frame solve or key. Use the [07 Windows comparison](HAND-CHECKS.md#unloaded-web-comparison-07) to measure the effect before accepting it.

## Skin at the bend and contact patch

I inspected the [W02 room images](ROOM-W02.md) from Windows source `0e39a8f`. The two 100 mm profiles focus at about 400 mm for Tap and 376 mm for Key. With the 36 mm horizontal gate at 1920 pixels this gives roughly 13.3 and 14.2 pixels per mm. The estimated 0.24 mm sampling radius therefore covers about 3.2 and 3.4 pixels respectively on a plane facing the camera. The turned finger sides foreshorten this detail. The 0.48 mm ridge pitch stays fixed.

| W02 view and approximate pixels from top left | What to compare on Windows |
|---|---|
| [Key 1382](review/room-w02-key.jpg), x 1060–1410, y 160–330 | Regular stipple continues over the bend. Look for a quieter crest with short diffuse furrows, fine irregular grain on either side and the same flattened contour at x 900–1040, y 400. Reject a dark ring across the joint. |
| [Tap 1214](review/room-w02-tap.jpg), x 920–1110, y 290–450 | The pad meets its reflection below a straight pale nail edge. Check for a gradual reduction in relief toward the glass and clear texture at the sides. Hold the pink bed, edge, contact line and 5.347 mm nail gap for a separate plate comparison. |
| [Touch 1214](review/room-w02-touch.jpg), x 1100–1350, y 290–335 | The straight index looks uniformly smooth between the joints and the broader hand at x 1450–1600. Look for a broken highlight along the finger at 75 mm without coarse pores on the hand. Keep the left web silhouette under the bezel unchanged. |

[Skin shading](skin.py) follows the rest position and existing Flexion phase. The response fades in from wrist Y 62 to 94 mm. Between joints the photograph gains up to 24% more relief and the broader mottling varies roughness. At the bend the procedural pore coefficient falls from 0.19 toward 0.06. The narrow creases retain their original height and pigment. The two bump distances, scattering, linked photograph and anatomical proportions stay fixed.

**Pad compression** remains fractional. Only the spatial mask is squared. At its centre full pressure reduces fine relief by 36% and roughness by 0.035. The right signal drives the index. The left signal takes the maximum of three pads, so apply it only to the thumb and index that pinch together. The [measured tip sections](WORKSPACE-INTAKE.md#tip-sections) at 0.90 scale leave space for a smooth mask from X 26 to 36 mm in the left rest frame. The middle pad retains its unpressurised finish even when supporting the back. Its contact geometry still compresses independently.

Repeat the [W02 commands](ROOM-W02.md#commands) in fresh folders under the same corner light, 1920 × 804, twenty samples, zero shutter, −0.36 EV and 2048 map ceiling. Keep the 100 mm f/18 overrides and Touch at 75 mm f/12.5. Compare this skin revision before changing nails. Check the right pressure control at 1213–1215 for 0, 1 and 0.5 after reopening. The longer [tap replay](HAND-CHECKS.md) also covers 1216 at zero load. Match the Key contact and deck clearance of 1.128 mm. Later display or pose changes require a matched control to isolate shading. Visual and production approval remain open.

## Unpainted nail plates

I compared two public photographs by Kommissar on Wikimedia Commons. In [Fingernails2](https://commons.wikimedia.org/wiki/File:Fingernails2.jpg) the 960 × 720 preview shows thin lengthwise highlights on the middle nail near (492, 100). The pale area at its base is broader than on the little finger near (180, 346). In [Thumbnail1](https://commons.wikimedia.org/wiki/File:Thumbnail1.jpg) the 500 × 612 preview shows a soft crescent near (240, 407), a warm narrow side fold around (410, 320) and a translucent-looking band below the outline near (238, 80). Compare the human dorsal and lateral photographs in [Fleckman and colleagues, figure 3a–b](https://anatomypubs.onlinelibrary.wiley.com/doi/full/10.1002/ar.22660) for the fold around the plate and the change from pink bed to pale free edge.

These are appearance references. Neither preview supplies calibrated colour or a scale for the observer. The longer free ends and bright direct reflections in those photographs would exaggerate this closely trimmed hand in diffuse light. No photograph is applied to the nails.

[The nail finish](skin.py) keeps the existing three material slots. All three read the same point attributes across their boundaries. **Nail bed** carries the uneven pale base, warmer band just inside the free end, darker side groove and softened ivory rim. **Nail finish** carries roughness, subsurface weight and the amount of visible grain in the colour. **Nail grain** follows the distal finger at nominal scales of 0.40 mm across and 3.8 mm along it. Each hand and digit offsets the pattern. At the W02 Tap focus the transverse interval projects to about five pixels on a facing plane and fewer on the curved sides.

The centre starts near 0.39 roughness and 0.34 subsurface weight. The exposed end is rougher and scatters less. The 0.32 mm scatter scale and 0.014 mm bump distance are shading choices. There is no separate clear coat. The nominal margin widths of 0.53–0.77 mm, 0.29 mm wall, projection, subdivision and rigid fingertip weights stay fixed. Pressure still acts on the skin independently.

### Matched Windows comparison

Use the [Room W02 commands and two camera overrides](ROOM-W02.md#commands) on the control `d06d0a0` and the approved nail revision. The control includes the revised skin and open grip. W02 supplies framing and historical images. Keep the same clean 1068 capture, daylight, `--room-window soft --room-return corner`, 1920 × 804, twenty samples, zero shutter, −0.36 EV, three development threads and `--maps 2048`. Omit the gesture route and lettering. Use fresh `Tests/Nail01/BeforeNAMEBuild` and `BeforeNAME2048` directories, then `AfterNAMEBuild` and `AfterNAME2048` under the same parent. A Room03 print with matching revision and settings can supply that view.

Reopen with automatic scripts disabled. Inspect all ten nail meshes before modifiers. Each should retain 350 points, 312 quads, the three material slots and the same distal bone. Confirm that all three named attributes are present on the revised plates. Compare the projected boundary in the two prints before judging changes inside the nail.

| NAME, setup and W02 crop in pixels from top left | What to compare |
|---|---|
| [Tap](review/room-w02-tap.jpg), phone 1214, 100 mm f/18, x 980–1115 y 284–396 | The pale edge runs from about (984, 314) to (1041, 385) across an even pink plate. Look for a soft transition, a lighter base on the right, a narrow lower fold and a short broken reflection. Reject an opaque stripe or a dark outline. |
| [Key](review/room-w02-key.jpg), desk 1382, 100 mm f/18, x 882–1024 y 224–331 | The grazing view turns the bed into a thin pink wedge. Keep the contour and small pale tip. Compare the raised nail at x 728–846 y 0–126 for a different root and highlight. |
| [Touch](review/room-w02-touch.jpg), phone 1214, 75 mm f/12.5, x 1014–1069 y 294–340 | Check the same right index against the bird image. Keep the subdued rim legible without a bright dot. The shadowed thumb at x 1330–1399 y 490–532 should retain a warmer side fold. |
| [Lift](review/room-w02-lift.jpg), phone 1158, 75 mm f/12.5, x 618–663 y 739–789 | The lower left plate looks nearly solid pink. Check the short pale margin on its own finger and the gentle transition at the root. The hooked index above hides its nail. |

Run [the hand checker](HAND-CHECKS.md) as scheduled in new `Tests/HandsNailTap01`, `Tests/HandsNailEnter01` and `Tests/HandsNailLift01` folders with `--only tap`, `enter` and `lift` respectively. Compare with [the Windows measurements](HAND-OPEN-W02.md). At 1214 require zero right pad gap and 5.347 mm nail clearance. At 1382 keep the pad seated, the index nail 5.3469 mm clear, the deck gap 1.128 mm and Right Shift gap 1.541 mm. At 1158 check the two side contacts and 5.358 mm left nail clearance. Keep zero crossings, the same compression keys and the existing motion and web limits. Check adjacent pictures for grain sliding, colour flicker and a visible seam between slots. Contact measurements alone cannot establish the appearance of the finish.
