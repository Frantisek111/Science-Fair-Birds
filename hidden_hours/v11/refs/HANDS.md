# The observer’s hands

## First comparison on Windows

Start with Blender Studio’s **Hand - Realistic** as the deforming mesh for both hands. Compare its silhouette and surface to Artec’s **Hand** scan before borrowing detail. Keep an unmodified CC0 copy. Only add scan detail if the licence credit can travel with the film. The first decision belongs to the lit phone and keyboard stills at delivery size.

This survey checked public listings, source records and figure descriptions. It did not retrieve or inspect binaries. Mark coordinates approved downloads and comparisons with Zoe on the owner’s Windows PC. Record the resolved URL, revision, licence, author, size, hash and actual contents of each file privately in `Film/V11/Library`. Keep source assets, captures, maps and identifiable material out of Git. Stop at a login, payment, missing licence or conflicting file notice.

### Editable hand mesh

[Blender Studio and contributors, Human Base Meshes 1.4.1 ZIP, about 50 MB](https://mirror.blender.org/demo/asset-bundles/human-base-meshes/human-base-meshes-bundle-v1.4.1.zip). [Blender’s source record](https://github.com/blender/blender/commit/4c4293010c2e21122b54681cd22556b727efbb11) identifies `human_base_meshes_bundle.blend`, [CC0](https://creativecommons.org/publicdomain/zero/1.0/), and the extraction of **Hand - Realistic** at multiresolution level 1. The [small starter file](https://github.com/blender/blender/blob/4c4293010c2e21122b54681cd22556b727efbb11/release/ios/starter_assets/sources/human_base_meshes.blend) is a Git LFS pointer in source. Its resolved version contains simplified meshes with multires applied.

Use the original bundle with its lower levels intact. Append only the hand, with automatic script execution disabled. Check knuckle loops, webs, nail beds, wrist extent and UVs. Budget for rigging and skin. No metric length, fitted rig or photographic maps verified.

### Real surface

[Hand by Artec 3D](https://www.artec3d.com/3d-models/hand) lists public PLY (6.04 MB) and WRL (10.26 MB) downloads. The person held fingers tense with the wrist through cardboard during the Space Spider scan. Compare nail folds, skin breaks and thickness. Relax the pose for the shot. [Artec Studio defaults to millimetres](https://docs.artec3d.com/as/27/en/settings.html) but export units vary. Check the actual span.

Inspect PLY vertex colours and WRL image references separately. [Both plain and coloured PLY exist](https://docs.artec3d.com/as/15/en/projects.html). No separate albedo, normal or displacement file is promised here. Use only material covered by the model licence. Exclude site previews. Retain supplied notices and credit the actual changes even when baking relief onto a new mesh. An example credit follows.

> Hand by [Artec 3D](https://www.artec3d.com/), [source](https://www.artec3d.com/3d-models/hand), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Surface detail reprojected, scaled and animated.

### MakeHuman alternative

* **Geometry.** The project’s [base.obj](https://github.com/makehumancommunity/makehuman/blob/master/makehuman/data/3dobjs/base.obj) has a public **Download raw file** control (1.67 MB). The [asset terms, section C](https://github.com/makehumancommunity/makehuman/blob/master/LICENSE.md?plain=1) and [CC0 dedication](https://github.com/makehumancommunity/makehuman/blob/master/LICENSE.ASSETS.md) cover the bundled mesh. [Native scale](https://static.makehumancommunity.org/makehuman/docs/exports_and_file_formats.html) is 0.1 m per unit, with a 16.8-unit full base. Preserve original vertex IDs and UVs while fitting assets. Isolate both hands through mid-forearm before any scene use. Exclude helpers, body and head entirely.
* **Rig.** The [default skeleton](https://github.com/makehumancommunity/makehuman/blob/master/makehuman/data/rigs/default.mhskel) lists left and right finger chains. [Weights](https://github.com/makehumancommunity/makehuman/blob/master/makehuman/data/rigs/default_weights.mhw) are separate. Check notices and index correspondence before reusing either. The OBJ alone has no animation.
* **Skin and nails.** [Skins 02](https://static.makehumancommunity.org/assets/assetpacks/skins02.html) lists Mindfront’s `mindfront_aksel_skin` under CC0 (72 MB pack). [Bodyparts 04](https://static.makehumancommunity.org/assets/assetpacks/bodyparts04.html) lists `mindfront_nails_01_short` separately under CC0 (4 MB pack, fitted clothing asset). Both offer public mirrors. Individual legacy asset pages were inaccessible. Read each material descriptor and check its actual images and notices. Thumbnail names do not establish which maps ship. Measure texels across a nail before using a body atlas in close-up. Reproject via the fitted hand if changing UVs.

### Other candidates

* [WillItBlender’s free right hand](https://willitblender.dev/assets/1fda09d0-bcdd-4696-a555-aff3022443ea) lists a public 14.6 MB GLB, CC0, 37 bones, separate nails, three corrective shapes and 222 mm wrist to fingertip. Compare this rig if needed. Origin of the skin detail and file contents remain unverified. The advertised two-hand 4K set is separate and subject to [paid product terms](https://willitblender.dev/terms).
* Set aside [deep3dstudio’s retopologised scan](https://sketchfab.com/3d-models/female-hand-3e9b8ad1942048e3a267d92fb1124d46) with colour, normal and displacement maps and [Lieker’s articulated GLB](https://github.com/emmalieker/anatomical-hand-model) with baked textures. Both specify noncommercial use. [Sketchfab’s API requires authentication](https://sketchfab.com/developers/download-api/guidelines). [3D Scan Store](https://www.3dscanstore.com/hand-3d-model/all-model-hands-section) sells its mapped hands. [Human Scan Repository](https://humanscanrepository.com/free-3d-human-models/) requires email and an account for samples and does not guarantee a free hand.

## What the camera should see

Use the photographs for comparison only. Keep the same adult proportions, skin, nail trimming and cuff in both shots. Set a straight wrist crease to middle fingertip length of **0.180 m** and a breadth across metacarpal heads near **0.080 m** as a starting pair from the [hand length](https://personal.cityu.edu.hk/meachan/Online%20Anthropometry/Chapter2/Ch2-28.htm) and [breadth](https://personal.cityu.edu.hk/meachan/Online%20Anthropometry/Chapter2/Ch2-29.htm) tables. Scale uniformly once. Exclude the forearm and spread thumb from those measurements.

* [JonRichfield’s wrist photograph, CC BY-SA 4.0](https://commons.wikimedia.org/wiki/File:Anatomical_snuffbox_IMG_6853_a.jpg) shows two tendons sharing one visible edge of a triangular hollow. Bring out the hollow during [thumb extension](https://teachmeanatomy.info/upper-limb/areas/anatomical-snuffbox/) and soften it as the thumb rolls across the palm. Preserve the [two muscular pads](https://teachmeanatomy.info/upper-limb/muscles/hand/) that frame the palm.
* [Lehmann and Kipp, figure 2, right](https://michaelkipp.de/publication/LehmannKipp18.pdf#page=4) separates the portrait phone’s supporting hand from the index reaching into the screen. [Finger-pad contact, figures 4 and 6](https://eprints.whiterose.ac.uk/id/eprint/116164/1/SRT%202017%20Measuring%20Finger-Pad%20Contact%20Area%20ARC.pdf) shows the ridged index pad and a pale oval under a loaded middle finger. Use that shape as a guide for slight flattening and local blanching on glass. The experimental speckles are markers.
* [Keyboard photographs, figure 6 and section 4.3](https://stacks.cdc.gov/view/cdc/185811/cdc_185811_DS1.pdf#page=9) show a lifted little finger at rest and a thumb held apart during typing. Give each idle finger a different arc. Let the wrist translate on the longer reach to Enter. Keep the exaggerated poses in the paper as limits.

Rig four offset knuckles with three phalanges each, a mobile thumb metacarpal low in the palm plus two phalanges, and a cupping outer palm. Rotate the thumb through opposition before flexing its tip. Sculpt volume corrections for the thumb web, bent knuckles and loaded pads. Seat each curved nail under the proximal fold, expose a thin free edge and attach it rigidly to its distal bone. Mirror rest topology once, apply transforms, correct normals and change creases and nail lengths subtly between hands.

Match landmarks digit by digit before projecting scan relief. Mask adjacent fingers and both sides of each web to prevent cross-projection. Separate colour from baked light. Use sRGB for colour, non-colour data for roughness, height and tangent normals. Keep tendon relief in the mesh and fine ridges in stable UVs. Close the forearm under the cuff. Compare [Cycles Random Walk (Skin)](https://docs.blender.org/manual/en/4.5/render/shader_nodes/shader/principled.html) with scattering off at the same exposure. Start with a millimetre-scale radius, deepest in red. Preserve creases, short nail highlights and soft transmitted light at thin edges.

## Contact and edit

Follow the [V11 contract](../CONTRACT.md). In `hand.build(ctx)`, key each absolute [MapV2](../../SCORE.md) picture in `ctx.frames` directly at 24 fps. Sample the same pose from a still or a range. Take events from `ctx.event` and the rail, glass, desk and moving key surfaces from `ctx.room`. Desk Z is zero, the operator sits at −Y and right is +X. [Earlier motion](../../gesture.py) and [hardware](../../hardware.py) give timing and scale references only. The previous case was about 75 × 159 × 8.9 mm with 1.47 mm key travel. Measure the new geometry in metres.

| Shot and absolute picture | Action and inspection |
|---|---|
| 08 · 1105, 1127, 1137–1142 | Notice, approach, then seat the left thumb and opposing pads on clear side bands. Leave the underside on the desk. |
| 08 · 1150, 1158, 1184 | Lift clear before tilting. Curl the lower fingers beneath the case only when there is room. Maintain opposing contacts in case coordinates. |
| 08 · **1212** | Phone study. Show the compressed left thumb and a sliver of air below the approaching right index. Keep the notification thumbnail from capture 1068 visible. |
| 08 · 1213–1217 | Load the oblique index pad on the actual alert target at **1214**, nail clear. Release diagonally to uncover the captured great tit. |
| 08 · 1255 → 09 · 1256 | Match the handset, wrist, curled fingers, cuff and screen exactly. Lower over 1258–1281, unwind support before desk contact, release sides at 1281–1285 and clear by 1298. |
| 09 · around 1316 and 1339 | Time the quiet strokes to the displayed fields. Finish Great tit on T. The prototype’s second N is obsolete. |
| 09 · 1382 and 10d · 1761 | Depress Enter with the pad and commit the row at bottom travel. Follow the key back up before separating. In 10b the phone only vibrates. |
| 09 · **1396** | Desk study. The key has returned. Show curved, relaxed fingers and a legible accepted row labelled **Demonstration data**. |

Hold the planted pads in case coordinates. Solve the wrist and palm first, then adjust thumb opposition and individual finger flexion while keeping the other contacts fixed. For the tap, seat the pad against the moving glass normal and let its soft tissue spread. Keep the nail and bone lengths stable. Drive the key and its contacting pad from the same press curve.

On Windows evaluate the final subdivided skin after all controls. Transform each pad patch into the moving surface’s coordinates. Check signed gap, overlap with the finite face, tangential drift during holds and clearance of neighbours, buttons, desk and cuffs every frame. Aim for under 0.2 mm absolute gap on loaded patches and under 0.5 mm unintended slip per hold. These are inspection targets. Inspect a side view and the delivery lens at approach, first touch, maximum compression, fastest travel and release. A floating marker cannot certify the skin.

Compare **1212** and **1396** first, including unlettered crops. Check actual contact at **1214** and **1382** separately. Inspect nail beds, web folds, thumb pressure, key shadows, screen legibility and specular reflections. Include only hands, covered forearms and the set in all ray paths. Reject any face, seam, sliding grip, hover during contact, clipped neighbour, waxy skin or repeated ridge pattern. Record the actual Windows revision, still paths and failed frames before any asset decision.
