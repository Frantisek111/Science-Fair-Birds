# The observer’s desk

[interaction.py](interaction.py) owns the contact geometry and clock. The device and hand builders sample it independently. It creates no Blender objects. Use the [V11 study](CONTRACT.md) convention of metres, radians and absolute MapV2 pictures. The desk top is Z = 0. The viewer sits at −Y with +X to the right.

## Shared transforms

```python
from . import interaction as desk

for frame in ctx.frames:
    state = desk.sample(ctx, frame)
    phone.location = state.phone.location
    phone.rotation_euler = state.phone.rotation
    enter.location = state.key_top("Enter")
    # Key these channels at frame. Sample state.left and state.right in hand.build.
```

These are world poses for objects at the scene root or under identity parents. `Pose.rotation` is XYZ Euler. `point(local)` includes translation, `vector(local)` rotates a direction, and `normal` points out of the display. Children of the handset and hinge use their local offsets once. Both displays have +X right and +Y up. Keep text and pixels just inside the glass. The visible outer glass is the contact plane.

## Handset

The [Pixel 9 size and 20∶9 display](https://store.google.com/gb/magazine/compare_pixel?hl=en-GB&toggler0=Pixel+9) informed this unbranded phone in a flat protective case. The case measures 0.075 × 0.157 × 0.010 with plan radius 0.0115. Keep camera lenses within the rear footprint so its back sits flat. Place switches above local Y = 0. Preserve flat side walls up to local Z = 0.0035.

| Anchor | Coordinates in metres |
|---|---|
| Rest and held case centres in world space | (−0.208, −0.052, 0.005) and (−0.200, −0.103, 0.185) |
| Glass centre in the case | (0, 0, 0.005), active area 0.0657 × 0.146 |
| Alert on the glass | Centre (0, 0.016, 0), size 0.061 × 0.044. Put the 1068 thumbnail on the left. |
| Tap on the glass | (0.016, 0.013, 0). `state.tap` gives the world point even after the alert opens. |
| Left thumb and index in the case | (+0.0375, −0.056, 0.0027) and (−0.0375, −0.031, 0.0027) |
| Middle pad on the back | (−0.027, −0.052, −0.005) |

`state.left` gives world wrist and pad guides. Lock the thumb and index on the side planes at full pinch, with outward normals along case ±X respectively. Their height at pickup is 0.0077. The middle pad lowers beside the case once the low rear edge clears 0.021 above the desk. It moves inward at 0.051 and seats against −Z by 0.103. On descent the sequence reverses before set-down. Use the staged `approach`, `pinch` and `support` weights to guide the other knuckles. The wrist guides allow anatomical adjustment around the planted pads.

## Laptop

The [14-inch panel, chassis and key travel](https://psref.lenovo.com/Product/ThinkPad_T14s_Gen_6_AMD) and [full-size pitch](https://www.asus.com/us/laptops/for-students/zenbook/asus-zenbook-14-oled-um3406/) are scale references. The following dimensions define our prop.

* Centre the 0.314 × 0.220 base at (0.035, 0.015, 0). Its left edge at −0.122 leaves over 0.040 beside the resting case. The palm rest and trackpad top are at 0.0115. The 0.119 × 0.062 trackpad centres at (0.035, −0.046).
* Centre the hinge at (0.035, 0.120, 0.012). The 0.314 × 0.213 × 0.005 lid extends from local Y = 0 toward +Y at 73.74° above horizontal. The 0.3016 × 0.1885 active area centres at `SCREEN_LOCAL` in the hinge. In world space `SCREEN` centres at (0.035, 0.147, 0.1135) and faces (0, −0.96, 0.28).
* Use all 78 labels and plan sizes in `KEYS`. Key centres are absolute. Keep the centre of each cap flat with bevels confined to the perimeter. The six rows use 0.01905 pitch across the board and 0.0026 gaps, with a shallower function row and split vertical arrows. Use `WELL_CENTER` and `WELL_SIZE` for the recessed bed. At full travel the top moves from 0.0128 to 0.0113. The 0.00235 skirt ends at 0.00895, leaving 0.00115 above the bed for the compressed switch.
* N centres at (0.0397625, 0.03095), T at (0.006425, 0.06905) and Enter at (0.15644375, 0.050). `state.key_top(label)` includes travel. Use the same coordinates for the pad and moving key. Leave the Enter mark visible to the right of centre.

## Synchronisation and inspection

Use `desk.cues(ctx)` to time the fields. `state.display` progresses from `asleep` to `alert` to `photo`. The later `reminder` vibrates without another pickup. Finish the date on N and Great tit on T. Commit the demonstration row on Enter. `state.press` drives cap travel. `state.right.pressure` keeps the pad seated through the return spring. Its `pad`, `normal` and `wrist` are world guides.

| Picture | Delivery check with the [36 mm camera gate](cinema.py) |
|---|---|
| 1212 | 75 mm, about 37° down at (−0.186, −0.104, 0.185). Focus on the glass near (−0.1996, −0.107, 0.188). Left pads loaded, right index about 0.0021 above glass. |
| 1214 | Right pad coincides with `state.tap` through the small recoil. |
| 1255 and 1256 | Identical grip, screen state, wrist and case. Set down at 1281. |
| 1382 and 1761 | Enter bottoms under the pad. Check one picture before and two after each stroke, including N and T. |
| 1396 | 60 mm, about 25° down from (0.120, −0.962, 0.602) at (0.054, 0.093, 0.103). Focus on the accepted row. Enter is up and the fingers are relaxing. |

Use the [verified Blender Studio hand](HAND-INTAKE.md) only. The conflicting Artec archive terms exclude the scan. The [three Windows views](review/hand-base.jpg) show separate webs and very subtle nail contours. A starting uniform scale near 0.90 gives roughly 0.185 from wrist to middle tip and 0.0775 across the palm. Adjust the wrist guide for the fitted rig while preserving the contact points.

On Windows compare single-picture and range results, then measure the actual deformed pads and adjacent fingers against the finite surfaces. Inspect the nails, desk clearance, screen and reflections from the side and through the lens. [The study guide](refs/HANDS.md) gives the anatomical checks. Guide coordinates alone cannot establish contact.
