# Reuse the garden, feeder, robin and observation desk

These optional Blender collections stay on the owner's Windows PC. Use the approved [camera files](CAMERAS.md) and their matching render receipts. A shot can contain private lettering. The exporter selects only its named model collections and checks the dependencies before writing. It leaves the cameras, source projects and Blender preferences alone.

## Export one group

In PowerShell from the approved checkout, set `$blender` to Blender 5.1.2's executable, `$shots` to the chosen Shots directory, and `$receipts` to the render directory with one `recipe.json` per shot. Choose a fresh private destination outside Git. Run one command at a time and wait for **Verified local collection** before continuing.

```powershell
$library = Join-Path $env:USERPROFILE 'Videos\The Hidden Hours\Library\V1'
$common = @('--blender', $blender, '--out', $library)
py -3.11 hidden_hours/library.py @common --source "$shots\04.blend" --recipe "$receipts\04\recipe.json"
py -3.11 hidden_hours/library.py @common --source "$shots\02.blend" --recipe "$receipts\02\recipe.json"
py -3.11 hidden_hours/library.py @common --source "$shots\01.blend" --recipe "$receipts\01\recipe.json"
py -3.11 hidden_hours/library.py @common --source "$shots\09.blend" --recipe "$receipts\09\recipe.json"
```

For the pickup and tap, change both occurrences of `09` to `08` in the last command. Use the [selected 04](WING-CHECK.md) and a desk with the approved contact markers. Receipts may come from different versions. For an unrendered selection, replace `--recipe …` with `--sha256 $approvedHash` using the independently verified camera digest. A changed camera needs a new selection.

[library.py](library.py) checks the source hash, then starts two successive factory Blender processes with automatic scripts disabled. The first [writes the collection and its dependencies](https://docs.blender.org/api/5.1/bpy.types.BlendDataLibraries.html#bpy.types.BlendDataLibraries.write). The second appends just the parent collection into an empty scene. It checks the [asset mark](https://docs.blender.org/api/5.1/bpy.types.ID.html#bpy.types.ID.asset_mark), object hierarchy, mesh counts, packed image bytes, text, external references and the controls below. A failure stops that export. Only a successful check moves the new file into place. Existing files are never replaced.

## Append and edit

In a new local project choose **File → Append**, open the asset's `.blend`, then **Collection** and the name below. Turn off **Instance Collections** to edit the children. Keep the parent and its custom properties. Use 24 fps, a first frame of 1, the parent's `Frames` value for the end, and metric unit scale 0.0666667. For either lit set, choose its accompanying world in World Properties. Appending leaves the destination scene's world unchanged.

| Parent collection | What to edit or inspect |
|---|---|
| Eurasian robin in flight | Move **Flight path** for travel. **Bird** has 609 bones and three timed NLA strips. Its 15 original 30 fps clips remain available in the Action Editor. Check the editable ankle and toe controls at frames 1, 22 and 141. Use Cycles with at least 64 transparent bounces for the five packed maps. |
| Birdfy Bamboo | Keep the three child collections together when moving the tray, loose seed and snow. The top of the rail is the origin. Check the front glass, maker's mark and clear grip. |
| Winter orchard | Select **Winter \| Clear air above the orchard**. Scrub the snowfall and loose crystals. The branch crosses the launch point at (−10, 0.2, 1.30). |
| Observation desk - entry or Observation desk - pickup | Select **Study \| Blue shadow**. Scrub to the parent’s `Contact` frame for the Enter stroke or glass tap. Keep the two hand shapes, packed 07 picture and **Demonstration data** label together. Use the installed Windows fonts and leave automatic packing off. |

Retain the **Credit** text with both the robin and the phone photograph. It contains the artist, model and licence links, and adaptation notice from the [asset register](CREDITS.md). Keep the files, derived images and edits private. No Asset Library preference or installation is required.
