# From the sunflower heart to the lens

The [six W06 controls](PRODUCT-W06.md) show how the tips meet the heart and where the dark mandibles disappear among the wires. Keep those controls. The new feeding camera follows a different path under the same sky and reflector setup as the garden. It uses the original seed, the measured grip and the private MapV2 cut positions. It leaves the landing take and the 1068 sensor photograph alone.

## Evidence for composition

In [Baresi franco’s two views](https://commons.wikimedia.org/wiki/File:Great_tit_feeding.JPG), the pale food stands out against the dark jaw, and a narrow highlight along the upper edge separates the beak from its surroundings. The second view shows the food held at the foot. In [stanze’s photograph](https://commons.wikimedia.org/wiki/File:This_great_tit_likes_sunflower_seeds_(16589667526).jpg), the bill and the outer edge of the seed are clear against a lighter field. Both feet still grip the support. I used the 960 × 420 and 500 × 536 previews as visual references only. The original photographs use [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) and [CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0/) respectively. Neither picture is used as a surface map. The original CGI action uses a shelled heart. The handling after it is lifted is an animation choice.

## Camera and subject

| Pictures inclusive | View | Focus |
|---|---|---|
| 755–801 | 122 mm at f/15. Arc in towards the side of the head. | The near iris. Lead the beak into the right opening. |
| 802–880 | 100 mm at f/12.5. Follow the dip from above the near cheek. | The grip point approaches the resting seed, rises with it and hands focus to the eye. |
| 881–942 | 126 mm at f/14. Move with the gaze towards the product. | The eye gives way to the front of the fixed lens between 907 and 938. |

The camera for each photograph retains its own lens through both motion handles. The lowering and rising motion is smoothed over nine pictures for the aim. Focus uses the unsmoothed landmarks. The shoulder and wing, real piercings, wire mesh and separate upper and lower mandibles remain in place. The visible curve groups of lines 9–11 have their own physical placements in [lettering.py](lettering.py). Two groups bridge cuts. Look for an uninterrupted reveal and a steady centre through 801–802 and 880–881.

## The key interval changes the lift

Windows measured the same whole picture at 836 with the long and short actions. At 835.5 the short action raised the kernel by 0.046793 mm and the long one by 0.085282 mm. The left handle at 836 on the head rotation changed even though the key values matched. For any study with both camera handles inside the original [feeding check](BIRD-CHECK.md), the body, head, bill, legs and transfer now get every native key from 792 through 878. The view and exposed picture interval stay short. Use [the clearance checks](CLEARANCE.md) with the long keys for the corresponding quarter-picture motion and retain the shorter action as a separate comparison.

## Windows proof

Use the [Windows stage flags and memory guard](STAGE.md) and a separate fresh directory per build and exposure. Start with `--kind feeding --component grip --frame 834 --light neutral --width 1920 --samples 20 --build-only`. Develop at 2048 in a fresh Blender instance. Keep the 100 mm photographic aperture. Compare W06 Bite834, the matched grip, a rake light control and the complete daylight assembly with `--component all --light day --weather veil`. Recheck 836 and 842. Inspect the contact silhouette, the lift, the nearest wire, the near eye, shoulder clearance and blown highlights. If the beak still disappears, adjust the light or viewpoint only after the actual comparisons.

The reopened `feeding_survey` gives the anatomical key range, gate coordinates from the lower left and distance behind the actual focus plane in millimetres. A centre can fall outside the frame in a close shot. These measurements do not show whether an object obscures the point. Review the clean photographs before comparing the [private vocal exposures](PLATES.md). Look at both sides of each cut, 834 and 836 for the contact, 851 for the return to the eye, and 938 for the objective. Confirm that important edges survive an ordinary shutter at 24 fps. These are single-frame checks.
