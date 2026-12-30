# The observer’s hands

## What goes into the file

[The Windows intake](HAND-INTAKE.md) identifies the original right hand. The only appended object is `Hand  - Realistic`, with **two spaces** before the hyphen, from `Library/human_base_meshes/human_base_meshes_bundle.blend`. The Creative Commons Zero dedication covers this Blender Studio and community mesh. The scan with conflicting licence notices is excluded. No body, face, third-party skin image or rig is imported.

[hand.build(ctx)](hand.py) makes both hands from the same source. The 831-vertex cage with its original multiresolution modifier remains hidden in the study. A copy of the evaluated level-one surface supplies 3,300 vertices and UVs for deformation. A change to this input stops the build. The working surface adds sculpted relief, skin weights and shape keys, then evaluates the armature and a further one or two subdivision levels for draft or hero.

The [Windows cross sections and nail normals](WORKSPACE-INTAKE.md) supply the estimated pivots and roll directions. [human_rig.py](human_rig.py) centres the measured wrist and converts the original (X, Y, Z) to (−X, −Z, −Y) on the right, (+X, −Z, −Y) on the left. Both face palm down with fingers along local +Y. The reflected mesh reverses its faces. Neither rig uses negative scale. A uniform 0.90 fit gives approximately 0.185 m wrist to middle tip and 0.0775 m palm breadth. Inspect this against the 0.075 m wide case before changing individual joints.

## Editing a pose

The two **Wrist** empties carry position and orientation. Each native armature contains Palm, Forearm and three articulated segments per digit. The thumb chain starts at the saddle and includes its mobile metacarpal. Rotate the finger bones in pose mode. Keep segment lengths fixed. The forearm bends independently and carries the turned cuff. Shape keys named for each pressing finger flatten the pad and expand its edge. The material’s **Pad compression** value keys a small change of colour. Recheck contact whenever a control changes.

[human_pose.py](human_pose.py) measures the outer patch of each intended contact twice on the subdivided skin, once relaxed and once compressed. It uses that measured offset from the distal hinge. For the left hand it chooses one wrist position within reach of the opposed targets, then solves the two remaining links of each digit in its own bend plane. The middle finger moves under the lifted case as clearance opens. For the right hand, the target and finger rotations determine the wrist. The writing index stays with a moving key during the return. The other fingers keep different levels of curl. All motion is keyed directly on the absolute pictures from [interaction.py](interaction.py). Reopening the file needs no Python drivers or callbacks.

## Detail at the lens

[skin.py](skin.py) fits curved nail plates to the actual neutral surface with ray casts. A cuticle, darker fold, pale free edge and thin wall travel with each distal bone. The skin uses anatomical colour and pore coordinates fixed in the undeformed mesh. The flexion phase bends the main crease and a softer companion line with each joint. Inspect the response of the knuckle pads, dorsal tendons and fingertip ridges at the native crop. The initial Random Walk Skin scale is 0.0012 m with red scattering farthest. This is a lighting trial.

The sleeve turns inward over the forearm. Its rolled edge, ribs and longer folds have real geometry. The yarn coordinates follow the rest length over the folds. Inspect the cuff at its shortest wrist angle for an exposed cut end, excessive compression or contact with the worktop.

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

The measurement samples vertices on the evaluated hand, nails and sleeve against shared analytical surfaces. It cannot catch every triangle crossing, inter-finger collision, tiny bevel or failure of a device builder to place a mesh on its advertised plane. Compare the same frames in profile and through the final lens after reopening. The licensed neutral mesh was inspected on Windows. The posed skin, material response and numerical contact remain pending Windows evaluation.
