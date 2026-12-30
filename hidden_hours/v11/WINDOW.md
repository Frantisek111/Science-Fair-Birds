# A winter window over the desk

The [corner return](ROOM-W02.md) keeps both displays clear at the alert and the saved record. Two issues remain in those studies. The low hand is hard to distinguish from the desk, and a narrow bright streak appears across the photograph in Down 1281. Trace that second feature separately from the work on the light. The physical glass stays in the scene.

## Compare the same camera

Follow the [room commands](ROOM-W02.md#commands) in a new private Tests folder. In a single pinned checkout, build the full desk or phone with day lighting and the verified clean 1068 capture. Use the same capture on both sides. Retain the corner return, −0.36 EV, no shutter, 1920 × 804 and twenty samples. Develop at the same 2048 map ceiling and three threads.

- The control uses `--room-window soft`, the original diffuse window and the hand and display changes on the current revision.
- Change only to `--room-window sash` for the other print. This stands the cooler 48 W diffuse emitter vertically between the glazing and the joinery. The direct source comes through the opening at 17.58° above the horizon, matching the elevation of the [garden sky](LIGHT.md). The horizontal direction is composed for this room. The existing ceiling, wall, timber rails, sill and rebate all cast shadows. Only the luminous glazing lets the direct light through. The warm linen lamp and corner return stay in the same places.

Repeat Notice 1105, Lift 1158, Alert 1212, Touch 1214, Photo 1235, Down 1281, Enter 1382 and Log 1396. Compare the natural colour across the nail, fine skin creases and the rolled sleeve, the apparent height of the palm, subdued reflections on the wood, and the cast pattern across the rear edge. Check the right half of the keys and the dark lettering against the same physical aperture. A stripe cutting through a fingertip or a notification, a bright rectangular glare or a new abrupt edge on the wall warrants another lighting pass. Preserve the camera and settings for the next comparison.

## Read the reflected surface

The Down exposure in [W02](review/room-w02-down.jpg) has a near-vertical streak from x 746–757, y 462–578. A wider speckled patch is near (800,532). On a clean 56 mm desk study at 1281, read `display_survey.reflection_paths` in the reopened build's study.json. Pixel centres reference the 1920 × 804 gate from the upper left.

Each of the seven rows has 36 rays. A ray first tests the actual glass cover against any surface in front. From the flat front face, the mirror path follows the surface normal in air. If this path hits the laptop lid, a second query uses the evaluated mesh including the 0.78 mm bevel. Compare the hit with the first query to within ten micrometres before recording its local coordinates and material. A generated face can lack an original polygon ID. This is why the study uses the evaluated polygons. Inspect any unresolved samples.

The path is a centre ray. The lens aperture, surface roughness, internal reflections, indirect lighting, blurred motion and emitter sampling can spread or replace that reflection. A test ray alone cannot prove the source of a bright pixel. If neighbouring bright samples consistently hit the polished metal, compare a separate lid-only finish under the same light before committing to a change.

## Keep the record honest

In both studies inspect `display_survey.example_labels` for the active phone and the laptop where visible. The 15 samples per label check coverage and framing. Inspect the printed letters at native size as well. See the [display limits](DESIGN.md) at the cut, across the support hand and as Enter saves the example. Daylight studies with the sash also retain the verified source transform, energy, size and angles under `sash`.

The new setup is an experiment pending review of the printed comparisons. These instructions produce individual studies.
