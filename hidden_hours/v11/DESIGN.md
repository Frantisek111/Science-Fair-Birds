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

Local X runs right. Y points to the top edge of each device. In [displays.py](displays.py) the flat drawing coordinates are millimetres. Actual mesh and curve positions are metres. The plane of the outer glass is zero. The black matrix and drawing planes sit at −0.77 to −0.53 mm. All silhouettes, including the screen background, clear the edge seals. The key light is allowed to reflect off the outer layer. The screen has its own luminance. Adjust the emitted strength inside the display before changing the room exposure.

Segoe UI Regular and Semibold are external Windows fonts. Use their native outlines and preserve the original aspect ratio. Measure the outlines once, sharing type size within each style. The film type sits in the room separately from either screen.

## Interaction

The [contact surfaces](INTERACTION.md) define the notification bounds. A central crop of the actual sensor shot sits left of the fingertip. Time, date, sender and action sit on solid backings. After the tap, show the full 2.39 image without text or controls obscuring the subject. Place the demonstration label outside the image. During the second notification suppress the thumbnail since there is just one captured event on file.

The notebook shows consecutive observations, four fields, a current cell and a small active sheet tab. Its 15 mm row pitch favours legibility at an oblique angle. In a keystroke close-up the N and T finish the date and species. The first Enter commits the row. The second accepts the later visit. The [example table](logbook.py) is explicitly fictional and is visible only with the **Demonstration data** label. It has no winning hour.

## Checks on Windows

Use the [study procedure](STAGE.md) with the verified V11 1068 capture. Inspect the alert at 1212, open image at 1214, date, species and Enter contacts, and committed row at 1396. Check that the tap lands in the notice with its thumbnail visible. Look for wrong displays in reflections, text clipped at phone corners, double images, white haloes under the glass, a floating cursor and illegible field values. Read the label, ID, date, time and species at the intended delivery size. Compare both screens with the light in the room before accepting either still.
