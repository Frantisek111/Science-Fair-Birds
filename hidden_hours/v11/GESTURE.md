# From the alert to the saved visit

The first indoor print needs a believable hand on the glass. The second needs a readable record of the same visit. Use the four camera setups below to carry attention between them. The original [W02 cameras](ROOM-W02.md) remain available for the skin, lighting and glass comparisons.

## Watch the contact

[Photographs by Lilly Rum, Towfiqu barbhuiya and Vitaly Gariev](DESIGN.md) guided the approach. In [the hand and phone](https://unsplash.com/photos/person-holding-smartphone-and-laptop-15YTRXKuJ14) the bright rim separates the screen from the thumb. In [the second phone view](https://unsplash.com/photos/a-person-using-a-cell-phone-on-a-table-hBHojjitY8M) a staggered row of bent fingers lets the index reach the glass. In [the low keyboard view](https://unsplash.com/photos/hands-typing-on-a-laptop-computer-keyboard-AnB0zwEeuYU) a small gap above the keys separates the fingertip from its neighbours. Compare those features with the actual prints. None of the photographs enter the scene.

| Pictures at 24 fps | Lens | Action and first checks |
|---|---|---|
| 1094–1255 | 85 mm f/14 | Handset. Start high with the phone to the left. Descend as the hand raises it. Let the moving glass settle in the composition. At 1211–1218 focus on the tap point. At 1232 return to the centre of the photograph. |
| 1256–1341 | 62 mm f/15 | Set down. Follow the phone to the wood at 1281. Cross to the right index at N 1316 and T 1339. Check both wrists through release. |
| 1342–1430 | 100 mm f/18 | Keystroke. Travel from T to Enter and hold through the press at 1382. Focus on the resting key plane. The cap itself travels 1.5 mm. |
| 1431–1552 | 82 mm f/14 | Saved row. Slide towards the display, with a slight change of angle and space for words on the left. Inspect the saved A017 entry, its association with the phone and the demonstration label. |

The cut timings are part of the verified MapV2 edit. The main picture owns its lens, including the adjacent shutter samples. The focus positions follow the same [physical action](HUMAN.md) as the key mechanism and the glass.

## Print a study

Use the [Windows room procedure](ROOM-W02.md#commands) in a fresh Tests folder. The clean V11 1068 photograph and the original MapV2 edit must verify. For example, set HOME to the absolute private project directory and run the following in a fresh checkout. Quote paths containing spaces.

```text
blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python hidden_hours/v11/stage.py -- --home "HOME" --kind phone --frame 1214 --room-route gesture --width 1920 --samples 20 --light day --component all --out Tests/Gesture01/TapBuild --capture "HOME/Film/V11/Tests/Garden05/View2048/001068.png" --build-only
blender --background --factory-startup --disable-autoexec --python-exit-code 1 -t 3 --python hidden_hours/v11/develop.py -- --home "HOME" --input Tests/Gesture01/TapBuild --out Tests/Gesture01/Tap2048 --maps 2048
```

Use phone for the first setup and desk for the remaining three. Start with the soft window and corner return. Evaluate the [sash light](WINDOW.md) separately. Keep the unlettered prints as references. To see the integrated words, build fresh projects with `--words` and keep those projects and images private. The route requires the full daylit desk with its own optics. Omit `--room-route` for the W02 and W03 controls.

Read `gesture_survey` after reopening. The placement check compares the tap and three real key origins with their moving reference positions to 0.003 mm. The reported coordinates use a lower-left origin, fractions of the full gate and positive depths behind focus. Cap rectangles project the skirt footprint at top height. The first object on a centre ray and its distance ahead of the target can reveal a hidden key or a mistimed approach.

The pad guide is an animation target. At full approach, `contact.skin` projects the centroid of the lowest 0.32 mm of the actual subdivided index pad onto its lowest plane. Check its normal and tangential error against the guide, then inspect skin compression, intersections and release in the [hand measurements](HAND-CHECKS.md) and images. A correctly seated finger obscures the actual contact point when seen from above.

Check `display_survey.example_labels` for both devices using the 15 rays per visible label. Read the actual text at normal speed and full scale. A close crop can exclude the display completely. If values are legible, the demonstration disclosure must also be clear. Reject any face, including reflections, bright strip over the bird, apparent click before contact or a finger passing through its neighbour.

### Enter without a stray result

The 19° approach in the initial camera plan could leave a readable count in the upper part of the frame just as **Demonstration data** moves to the heading. The new camera looks down about 36° at the press and 38° on release. The lens, focus on the unpressed key, horizontal bearing and dolly distance stay the same. The aim moves a little lower on the deck. This leaves space around the fingertip and places the lower right of the screen above the image. No sheet contents, disclosure positions or key pressures change.

Inspect 1342, 1377, 1382 and 1395 with the normal gesture lens. `gesture_survey.count.top_px` is the distance from the top of the image to the lowest projected corner of the current count on the reopened camera. Positive means above the top. Compare it with the lower Y of `display_survey.labels["Sheet size"].bounds`, subtracting one and multiplying by image height. Check that the rays agree and that the count stays out of the picture. The 56 mm control can show the count together with its disclosure.

`min_top_px` uses that same visible label at all 89 analytic camera positions, assuming the fixed laptop lid. Check one example from either side of Enter, since the text width can change. Inspect the nearest approach at the reported `closest` picture. A corner outside the gate says nothing about reflections, defocus or the projected finger, so still examine the photographs. Inspect the key legend before and after the index covers it. The saved row and disclosure must be readable at 1431 and again at 1495.

## Inspect the moving words

Use [paired prints](PLATES.md) at the active lyric pages before approving the layout. Page 13.1 crosses from the detection hold to the high phone shot. Its position on the right leaves the new subject clear. The glass sits low at first, so inspect the actual obstruction by the desk at the foot of the letters. As the phone rises the left side opens. A short change of weight carries the viewer across the keyboard. Leave the saved row and the phone notification readable.

The steeper 100 mm shot places the lettering 8 mm beyond the key plane in optical depth. Its lower edge starts at 59.4% of the image from the bottom. Inspect the lower strokes against the neighbouring raised caps throughout the move. Keep the fingertip, nail and moving key separate from the letter shapes.

Compare the last and first frames at each cut. Pages 15.2 and 16.2 retain their age and use adjacent camera references across 1341/1342 and 1430/1431. The curve stores its reference frame, which is independently recalculated at reopen. Review edge spacing, motion, front-face visibility and the printed glyphs. A clear ray can still fall on a washed-out stroke. No word should appear during an instrumental gap.
