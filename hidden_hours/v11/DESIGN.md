# Light under glass

The two displays share one photographed event. The notification arrives on the left of the keyboard. A tap opens the clean feeder image, then the observer enters its local time in a spreadsheet. The displays are ordinary emissive surfaces below the glass. They stay attached to their own moving device. Both use a dark neutral background, quiet rules and cool off-white ink. Green marks one current action. [Birdfy's app guide](https://www.birdfy.com/blogs/blogs/birdfy-app-guide) informs the transition between notification, captured image and event. This is a designed reconstruction for the film.

## Display tokens

| Role | sRGB | Use |
| --- | --- | --- |
| Glass off | 030407 | Display in standby |
| Ground | 101316 | Screen |
| Group | 1B2024 | System bar or the single notification |
| Rule | 384047 | Hairline between cells |
| Muted | B0BEC6 | Labels and context |
| Ink | F0F4F3 | Recorded values and time |
| Active | 72E7BD | Focus and action |
| Selection | 163831 | Selected row |
| Visit | 1D2529 | Notification and opened moment |
| Accent | 42DCD0 | Birdfy name, back arrow and event marker |

Local X runs right. Y points to the top edge of each device. In [displays.py](displays.py) the flat drawing coordinates are millimetres. Actual mesh and curve positions are metres. The plane of the outer glass is zero. The black matrix and drawing planes sit at −0.77 to −0.53 mm. All silhouettes, including the screen background, clear the edge seals. The key light is allowed to reflect off the outer layer. The screen has its own luminance. Adjust the emitted strength inside the display before changing the room exposure.

Segoe UI Regular and Semibold are external Windows fonts. Use their native outlines and preserve the original aspect ratio. Measure the outlines once, sharing type size within each style. The film type sits in the room separately from either screen.

## Interaction

The [contact surfaces](INTERACTION.md) define the notification bounds. A central crop of the actual sensor shot sits left of the fingertip. Time, date, sender and action sit on solid backings. After the tap, show the full 2.39 image without text or controls obscuring the subject. Place the demonstration label outside the image. During the second notification suppress the thumbnail since there is just one captured event on file.

The notebook shows consecutive observations, four fields, a current cell and a small active sheet tab. Its 15 mm row pitch favours legibility at an oblique angle. In a keystroke close-up the N and T finish the date and species. The first Enter commits the row. The second accepts the later visit. The [example table](logbook.py) is explicitly fictional and is visible only with the **Demonstration data** label. It has no winning hour.

## From the first room photographs

The [first phone and laptop studies](ROOM-W01.md) show a sharp band across both displays. The median background jumps from 23 to 77 on two regions of the handset even after the right hand leaves. On the laptop, the corresponding values are 20 and 76. These are different display regions. A paired test isolates the effect of the large return on the far wall.

[Lilly Rum’s phone photograph](https://unsplash.com/photos/person-holding-smartphone-and-laptop-15YTRXKuJ14) has a readable plane of glass at an oblique angle. Look at the bright rim against the darker hand and sleeve. [Towfiqu barbhuiya’s desk view](https://unsplash.com/photos/a-person-using-a-cell-phone-on-a-table-hBHojjitY8M) shows how the finger approaches from one side with the other fingers loosely curled back. [Vitaly Gariev’s low keyboard angle](https://unsplash.com/photos/hands-typing-on-a-laptop-computer-keyboard-AnB0zwEeuYU) separates the first fingertip from the other digits. Compare [Daniel Thomas’s overhead view](https://unsplash.com/photos/person-using-macbook-pro-on-black-table-gWlBxOAgXgQ) for the falloff from the window and the small changes in finger posture. These photographs were viewed as references only. The project embeds none of them.

The 75 mm camera in [desk_lens.py](desk_lens.py) starts above the resting handset. It follows the lift from a little to the observer's left, leaving the incoming fingers to screen right. A short weighted average keeps the vibration visible. With the phone still in the same grip, the cut at 1256 changes to 56 mm. Follow it down, travel across the keys, then pull focus from Enter to the saved observation. The older 75 and 60 mm fixtures remain available for the isolated anatomical comparisons.

The [Birdfy event reference](https://cdn.shopify.com/s/files/1/0782/9346/7416/files/page-app-section3-1-pc.png?v=1761104329&width=720) groups recorded visits under the camera in Moments. The illustrated dark screen opens one visit and uses only the clean great tit capture. A clock, signal and battery mark complete the top edge. The alert title and sender sit above the incoming index. The app places date and time together below the photograph. On the spreadsheet, follow the same visit to the highlighted row and the empty selection beneath it. Keep the two disclosure labels.

## Checks on Windows

Use the [study procedure](STAGE.md) with the verified V11 1068 capture. Inspect the alert at 1212, open image at 1214, date, species and Enter contacts, and committed row at 1396. Check that the tap lands in the notice with its thumbnail visible. Look for wrong displays in reflections, text clipped at phone corners, double images, white haloes under the glass, a floating cursor and illegible field values. Read the label, ID, date, time and species at the intended delivery size. Compare both screens with the light in the room before accepting either still.

Repeat the two-process [room setup](ROOM-W01.md) with new folders and an agreed clean sensor image for every member of the comparison. Use the same light, depth of field, exposure, shutter, poses and map limit on both sides. At 1212 and 1396 compare the new default `--room-return corner` with `--room-return wide`. A third `--room-return none` study can isolate residual glare if the pair is inconclusive. The window, practical and glass stay in place.

In the reopened receipt, `display_survey.glare` reflects 117 nominal rays from the active area into each emitter's actual local plane. **inside** counts the hits. **nearest** measures distance in half-widths and half-heights. A rectangle uses the greater axis while an ellipse uses radial distance. Intervening fingers, bevels, indirect light and surface roughness affect the actual image. Each visible label in `display_survey.labels` gets fifteen test rays to the outside of the glass. **in_frame** counts those reaching the gate and **covered** counts those that meet an object in front. These small patches can miss an individual glyph or partial fingertip.

Check 1105 on the desk, 1158 in the lift, 1194 with the index approaching, 1212 and 1214 in contact range and 1235 after withdrawal. At 1256 and 1281 follow the return. Check 1382 from the desk lens and in the side profile, then inspect the complete demonstration row at 1396. Compare the private vocal version with its [clean pair](PLATES.md) before approving the layout.

## Keeping the example label in view

The [W02 Windows comparison](ROOM-W02.md) used the corner return at −0.36 EV.
The [lift](review/room-w02-lift.jpg) lost 10 of 15 samples of the old phone
label. During [setdown](review/room-w02-down.jpg) the hand covered that label
and the top of the laptop left the frame. The [alert](review/room-w02-alert.jpg)
also shows the index against the last letter of the station name even though
all fifteen samples were clear. These photographs precede the following changes.

On the phone, keep one **Phone | Disclosure** centred at (0, 41.75) mm on every
lit page. Its maximum 54 × 4.2 mm outline leaves 1.65 mm to the clock above
and the notification below. The photo view puts Birdfy and Moments together
at Y 55, leaving the same line clear. Beside the thumbnail the date ends by
X 9 and the station name tops out at Y 4.15. Compare these with the tap
centre (16, 13). The 2.9 mm gutter to the thumbnail, the input photograph
and the pad target stay independent of the animated hand.

On the laptop, the footer beside the tabs remains in the frame in both
[Cut](review/room-w02-cut.jpg) and Down. Until the first Enter, fit the
right-aligned **Notebook | Disclosure** within X −50 to 49 mm at Y −82.
Allow 4 mm after By hour, 14 mm before the count and 8.6 mm above the
bottom of the active glass. With 7.3 mm of ink the top edge stays 6.35 mm
below the selection handle. On confirmation, the same object steps to the
[W02 heading](review/room-w02-log.jpg) at (139, 78). The [chart](BY-HOUR.md)
still uses (139, 48) throughout chapter 11, including the cut.

At 1381 the [56 mm camera](desk_lens.py) puts the corners of that footer
region at roughly x 705–936 and y 478–527 in the 1920 × 804 image, measured
from the upper left. This is a geometric estimate at the ink plane.
Compare its right edge with the reflection in [Enter](review/room-w02-enter.jpg).
Keep the label in the footer through 1381 and in the heading from 1382.

### Windows repeat

Use the [matched W02 setup](ROOM-W02.md#commands) in fresh folders with
the same clean 1068 image and corner return. Keep both camera and hand
motion for the contact comparisons. Use the chapter 11 settings below
for the chart. Check the original PNGs at 1920 × 804 and at viewing size.

| Study | Absolute pictures | Read through the glass |
|---|---|---|
| Phone | 1105, 1158, 1194, 1212–1213 | Read the entire example label and the end of the station name as the index approaches. |
| Phone | 1214, 1235, 1255 | The label holds still through the tap. Look for an unobstructed bird, date, time and species. |
| Desk | 1256, 1264, 1277, 1281–1282 | Read both labels as the wrist turns. Inspect the streak near x 746–757, y 462–578 in Down separately. |
| Desk | 1316, 1339, 1381–1383, 1396 | Watch the footer through typing. On Enter the heading takes over once. Read A017 and 17 visits. |
| Phone | 1618–1666, then 1667 | Check the actual reminder cue and both ends of the insert. The label appears only on a lit display. Keep the second notice free of the first bird image. |
| Desk | 1759, 1761, 1784 | Inspect the second entry, its confirmation and the heading. |
| Desk | 1953, 2025–2026, 2372 | Check page steps on handles 1952 and 2373. Both lenses should show the same four rows and chapter 11 label across the cut. |

Compare the measured `ink_mm` on each named curve with the limits above.
Seek across the tap and both sides of Enter in either direction. Look for
one visible disclosure per active display, with no duplicate or sliding
type. Check `display_survey.labels` against the actual frame. The survey
samples the primary display, so inspect the other device directly in the
picture. The dimensions above describe the drawing. Finger clearance,
readability and the reflection on the phone still need Windows review.

## From the sheet to hours of the day

The 67 mm view approaches the laptop at an angle from the left. At the [original cut](../FINAL-REVIEW.md) the sheet stays fixed and the view switches to a straight 81 mm. Both place the right edge of the lid about two thirds of the way across the frame. The words occupy the space just beyond it. Their plane changes between 72 and 122 mm behind the focal plane, with the last group of line 23 registered at 2025. All seven groups on lines 23–25 use the exact private page clock.

| Picture | Intended composition | Inspection |
|---|---|---|
| 1968 | Oblique view of the same sheet | Both edges, disclosure, first group beside screen |
| 2025 and 2026 | Last oblique and first frontal view | Match the right margin, letter positions and exact row values |
| 2030 | End of the phrase | No active group during the move inward |
| 2064 and 2119 | 326 × 136.5 mm gate at the ink plane, centred 7 mm high | Five dates and the individual marks leaving their columns |
| 2170 | Reopen the right side before the voice returns | Moving marks stay clear of lettering |
| 2260 and 2372 | Hold the completed chart over the final slow approach | Both axes, counts, all 24 hour labels and the demonstration label |

Use the [Windows still procedure](STAGE.md) with `--kind desk --component desk --light day --frame 2260` and the same approved clean 1068 capture as the phone. For pictures 1953–2372 the room alone supports `--words` and a matched clean exposure. Keep each picture in a separate build. A picture centred at 2025 keeps the oblique camera for its trailing shutter handle. At 2026 it keeps the frontal camera for its leading handle.

In the reopened `display_survey`, **chart_area** measures the projection of the 278 × 104 mm rectangle at the top surface of the screen. **labels** measures each live text object's actual bounding rectangle at the layer under the glass. **bounds** contains left, bottom, right and top fractions of the gate. **min_height_px** measures the shorter of the two upright edges in pixels, including any perspective. Check the real type for edge definition and reflections. For the finished graph inspect 00, 07, 08, 12, 16 and 23 individually, then every other hour. This is a demonstration of counting. An empty column cannot establish an hour of observation or an absence of birds.
