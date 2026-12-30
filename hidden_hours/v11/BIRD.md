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

The single skin carries the olive back, pale nape, blue-black cap, white cheek, yellow flank and broad male bib through a neck turn. Keep a minimum 2.8 mm margin around each eye and leave the nasal fans forward of X 31 mm clear. A second lid shape lifts the moving seam over the convex cornea. Check reflections in the winter light and in the neutral comparison. Inspect 393 and 447 for occlusion at full blink.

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
| Bite −1 through +26 | Use the **grip** component with the real [product](PRODUCT.md). At the bite cue the bill straddles the original kernel at (50, 0, 5.2) mm. During the three-picture hold a world-space constraint transfers that one mesh to the mouth. Inspect the edges and the pull into the throat. |
| 1068, departure | Check the clean sensor picture with the near eye turned toward the lens. During the later reverse release check the rear claw against the tray lip. |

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
