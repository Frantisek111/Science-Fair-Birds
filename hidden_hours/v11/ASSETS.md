# The Hidden Hours · V11 asset and licence register

František Bajgar’s film follows an adult male great tit (*Parus major*) in a winter garden. Use this register with the [V11 production guide](CONTRACT.md). The [earlier register](../CREDITS.md) belongs with the archived robin prototype.

## Imported resources

The working library is `Film/V11/Library` under the private film root on the Windows workstation. The [winter intake](WINTER-INTAKE.md) and [desk intake](WORKSPACE-INTAKE.md) record the actual files inspected. Keep the private `WinterChecks/verified.json` and `WinterChecks/wood-verified.json` with the sources for dimensions, checksums and URLs. The Windows builds append specific meshes and keep their maps linked. The source on disk stays at its original resolution even during [memory-limited inspections](STAGE.md).

| Library source and creator | Terms | Use in V11 |
|---|---|---|
| [Bamboo veneer](https://polyhaven.com/a/bamboo_veneer) · Jenelle van Heerden | [Poly Haven CC0](https://polyhaven.com/license) | Feeder stock. Orient U along the cut strip. Add seams, end-grain structure and wear in [bamboo.py](bamboo.py). |
| [Snow field pure sky](https://polyhaven.com/a/snow_field_puresky) · Sergej Majboroda, sky edit by Jarod Guest | [Poly Haven CC0](https://polyhaven.com/license) | 4K linear environment for winter light and lens reflections. The added sun follows the bright sky position. |
| [Rocky Ridge pure sky](https://polyhaven.com/a/rocky_ridge_puresky) · Greg Zaal, sky edit by Jarod Guest | [Poly Haven CC0](https://polyhaven.com/license) | Optional 4K linear dawn study. [Windows intake and digests](RIDGE-W01.md#intake) match the [publisher's EXR record](https://api.polyhaven.com/files/rocky_ridge_puresky). No preview image enters the set. |
| [Willow bark](https://polyhaven.com/a/bark_willow) · Dimitrios Savva and Dario Barresi | [Poly Haven CC0](https://polyhaven.com/license) | Axial material on original swept branches and trees. |
| [Dry branches](https://polyhaven.com/a/dry_branches_medium_01) and [grass tufts](https://polyhaven.com/a/grass_medium_02) · Rico Cilliers | [Poly Haven CC0](https://polyhaven.com/license) | Three branch meshes and five static grass tufts embedded in irregular terrain. |
| [Fir sapling](https://polyhaven.com/a/fir_sapling) · Rico Cilliers and Rob Tuytel | [Poly Haven CC0](https://polyhaven.com/license) | Three rooted variants with linked maps. The foreground needles and distant stands include original additional geometry. |
| [Silver fir on the wooded banks](FIR-BANK.md) | Original geometry and shaders | Editable stem, bud and individual needle meshes. Oregon State and Cornell photographs and descriptions serve as references only. No reference images enter the scene or distribution. |
| [Snow014](https://ambientcg.com/view?id=Snow014) and [Snow015](https://ambientcg.com/view?id=Snow015) · ambientCG | [ambientCG CC0](https://docs.ambientcg.com/license/) | Ground and thaw layers from the 2K PNG packs. The 2 m repeat is a scene estimate. |
| [Wood Table 001](https://polyhaven.com/a/wood_table_001) · Dimitrios Savva and Rico Cilliers | [Poly Haven CC0](https://polyhaven.com/license) | Desk. Orient V along its length with a 1.5 m repeat. |
| [Human Base Meshes 1.4.1](https://download.blender.org/demo/asset-bundles/human-base-meshes/human-base-meshes-bundle-v1.4.1.zip) · Blender Studio | [Blender source record](https://github.com/blender/blender/commit/4c4293010c2e21122b54681cd22556b727efbb11) and embedded CC0 notice | Append only `Hand  - Realistic` with two spaces before the hyphen. The [hand inspection](HAND-INTAKE.md) identifies the mesh. Mirror, sculpt, rig and articulate it for the observer. The Rain Rig is excluded. |
| [Skin macro](https://commons.wikimedia.org/wiki/File:Image_skin_texture.jpg) · anonymous via Pixnio | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | [Verified original](SKIN-INTAKE.md). The material uses local fine contrast for relief and roughness. The 90 × 60 mm full field is estimated. |

The old Artec candidate remains isolated. The website and the downloaded archives named different attribution licences. No Artec mesh or image enters the set. The hands represent a CGI observer. No photograph, scan or facial likeness of the author is used.

## Original scene construction and reference-only material

The [great tit](BIRD.md), its [plumage](PLUMAGE.md), rig, digits, gaze and [contact dynamics](motion.py) are original. For the bird on both displays, use the new, clean, clock-checked feeder camera at picture 1068. Keep its source project, PNG and matching receipt together. The [wildlife study](refs/WILDLIFE.md) and [feather survey](refs/FEATHERS.md) credit the photographers, specimen and field references used to judge proportions, anatomy and behaviour. Their images are excluded from the artwork, textures and screen graphics.

The [Birdfy Bamboo model](PRODUCT.md) follows [official specifications](https://support.birdfy.com/product/birdfy-feeder-bamboo/specifications/) and [multiple product views](refs/BAMBOO.md). The cabinet, physical identifier, camera housing, fasteners, bracket, wire deck, seeds and [moving rail ice](IMPACT.md) are built in Blender. Dimensions inferred from pictures are modelling estimates. The phone and laptop are [original props](INTERIOR.md). Their [display graphics](displays.py) illustrate the observation workflow. The Birdfy name identifies the featured product. No official marketing artwork or app screenshot is embedded. The remaining planting, snow deposits, lighting, cloth and set dressing are original. See the [garden references](refs/GARDEN.md) and [anatomy references](refs/HANDS.md).

## Local media and type

The music source is the owner's private recording of *Waterfalls* featuring Sam Harper and Bobby Harvey. Preserve it and the supplied 30 lines locally. The [clock](../SCORE.md) controls the edit. The [vocal pages](LETTERING.md) use the supplied wording. The [effects track](../ASSEMBLY.md) is original. Keep any permission for public exhibition or distribution of the music separate from the asset licences above. No outside recording, reconstructed section or replacement words are part of the production.

Windows supplies Segoe UI Regular, Semilight and Semibold. Keep them installed externally and use [Microsoft’s guidance on rendered video text](https://learn.microsoft.com/en-us/typography/fonts/font-faq). The editable files reference local faces. Include no font binaries in a handoff. The key markings and product inscription also use Blender's built-in curves.

The spreadsheet, alert and phone image refer to a single fictional record within an [example schedule](logbook.py). Keep **Demonstration data** visible. The 20 illustrative visits represent no measured result. The study answers no research question until actual observations can replace them.
