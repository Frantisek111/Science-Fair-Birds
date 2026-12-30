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

The single skin carries the olive back, pale nape, blue-black cap, white cheek, yellow flank and broad male bib through a neck turn. The eye points slightly forward. Its open edges project to approximately X 23.45–27.55 and Z 14.2–17.8 mm in body rest space. Leave an XZ ellipse centred at (25.50, 15.98) mm with radii (2.26, 2.02) mm clear of the groom on either side. The short brow feathers can cover the outer fold. The upper chalk boundary runs through (17, 16.3), (20, 15.9), (23.5, 14.15), (26, 13.7) and (29, 13.28) to meet the lower edge at (32.6, 12.45) mm. The nasal fans grow forward from X 30.87–32.66 mm.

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

The [first native measurements](MOTION-W01.md) cover the previous anatomy at `2e53b1a`. They establish a baseline of 358 whole poses and 228 quarter-picture samples with zero measured locked drift. Repeat the [reopened checks](BIRD-CHECK.md) on the integrated revision. The visual comparison must also cover the feather joins, bill at pickup and both toe shadows on the real dowel. The revised appearance and numerical checks await Windows verification.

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
