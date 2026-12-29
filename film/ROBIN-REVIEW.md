# Robin camera review

The reviewed cameras use session `abed69ffff4c8564b206cdb700869e868d0c3a85`
on Windows 11 with Blender 5.1.2 and OptiX on an RTX 4060 Laptop GPU.
The first pass at `8c3e95b` hid the face behind the near wing at offset 56
in both formats. The curved approach in `8922b4f` brings the eye and bill
into view beside the lens glint. Use **RobinV2** for review. RobinV1 is
the earlier comparison. All offsets here start at zero.

## What to inspect

- At 0 the bamboo feeder stands in front of the forest. The flight begins
  at 22. Compare 45 and 46 across the switch to the landing action.
- At 56 the glint, bill and eye are visible together. At 60 the wings lift.
  At 66 both fans separate and the near primaries clear the dark tree.
  At 71 the near tips approach the trunk. The portrait view keeps more
  of the seed tray and a corner of the roof. The 1920 × 1080 still at 66
  resolves the eye highlight and fine feather edges without black streaks
  across the breast. The toes have less contrast against the trees.
- At 84 the first foot meets the rail. The bird compresses and folds its
  wings. The eye stays in place through the cut from 111 to 112. Check
  the live bird and Moments thumbnails at 139, the released phone at 171
  and the completed check beside Eurasian robin at 221.

## Camera and rig measurements

Both cameras reopened with 609 bones, three skinned meshes, 33,252
evaluated triangles at Blender frame 57, five packed maps and 64 transparent
bounces. The 21 slow-flight samples advanced at distinct positions with a
wing height range of 0.9891 scene units. The air, landing and idle strips
meet at Blender frames 46.48 and 106. Sampling 0.001 frame on either side
gave maximum mesh-local vertex changes of 0.130 and 0.001 mm respectively
before scene scaling.

For each project the check stepped through all 240 frames and projected
the deformed vertices of all three meshes at every bird offset, 22–184.
The values are minimum distances from the image edges divided by the
corresponding image dimension. They measure framing, not occlusion.

| Camera | Flight 22–111 | Live view 112–184 | Eye displacement across cut |
| --- | --- | --- | --- |
| Wide | 5.40% at 70 | 10.21% at 125 | 0.000000894 frame widths or heights |
| Portrait | 5.40% at 22 | 11.80% at 163 | 0.000000715 frame widths or heights |

The closest body vertex above the round rail moved from a gap of 0.182278
scene units at 83 to zero at 84, staying there through 111 to six decimals.
The other side was still 0.117993 above the rail at first contact.
Splitting the body by native X shows a staggered landing. At 88 the two
gaps are 0.00034 and zero. During the weight shift one foot lifts 0.25540
at 96 and the other 0.08256 at 101. At 105 the gaps are zero and 0.00322,
falling to zero and 0.00160 at 111. The check measures vertical clearance
to the upper semicircle under each foot, not grip force.

The [source rig](ROBIN-ASSET.md) also contains a demonstration cylinder
and plane. Counting loop triangles in the original import gives 11,350
for body, 6,812 for wings, 15,090 for plumage, 44 for the cylinder and
2 for the plane. The last two explain the difference between 33,298 in
the source and 33,252 in the cameras.

## Private caption check

The two projects in RobinV2/Private reopened with the same local caption
input as the earlier Capture edit. Across all 240 frames the keyed
visibility matched the expected windows. Wide has seven phrases visible
to the camera for 160 frames before occlusion, with a 5.98% minimum text
box margin. Portrait has nine over 195 frames with a 5.90% margin.

Comparing like-for-like stills shows lettering at 0, 56 and 139 in both
formats. At 112 the close phone covers the desktop type in wide. Portrait
still shows type above the handset. At 221 both frames show the completed
entry without overlay text. These are depth-occluded titles. A visibility
key alone does not guarantee that a whole phrase is readable.

## Reproduce on the review PC

Use the [inspected FBX and adjacent maps](ROBIN-ASSET.md) in a private
directory. Choose fresh output folders. Run one job at a time with
`--background --factory-startup --disable-autoexec --python-exit-code 1`.

1. Run `--python film/build.py -- --study robin --model <fbx> --out <clean>`.
   Repeat with `--portrait`. The two clean cameras live in RobinV2.
2. Open each saved project with the same flags and run
   `--python film/preview.py -- --measure-bird --width 960 --samples 5 --frames 0 22 35 45 46 56 60 66 71 76 80 84 89 105 111 112 139 171 221`.
   Use a separate sibling copy for `--width 1920 --samples 24 --frames 66`
   to preserve the original proof. That wide still lives in RobinV2Hero.
3. Repeat the two builds with `--lyrics <approved-local-input>` and a
   separate private destination. Keep the projects, text and all proofs
   on the review PC. These checks cover stills and timeline evaluation.
   No movie or audio was produced.
