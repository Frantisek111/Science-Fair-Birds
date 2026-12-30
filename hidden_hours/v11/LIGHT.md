# From the clearing to the feeder lens

The [six W03 studies](GARDEN-W03.md) show how the same physical set looks from a 35 mm approach, a 64 mm cabinet view, a 148 mm portrait and a 13 mm camera inside the housing. The second composition removed the hard cut across the right reservoir. The wider view now has an overly bright patch across the lower left reservoir. The portrait has a small clear point in the eye. The reverse view still loses the black feathers under the bill.

Keep the world rotation, exposure, mist, sun and material profiles fixed for this comparison. Make both members of each pair from a single clean Windows revision. A prior image with a different tree layout, bird or surface treatment is only a visual reference.

## Reflected light in the acrylic

The broad snow return sits below and across the tray. Its old centre was 314 mm below its aim. Moving that centre to 465 mm below the aim should carry its reflection below the lowest visible seeds. Its wattage, colour, taper and dimensions stay constant.

The reopened study records `window_reflections` at garden and product views. For each visible side of a light, the report samples a 13 × 18 grid on each slide, spanning the lowest 35 mm at about two millimetres vertically. From each point it reflects the incoming view direction about the front normal and intersects the actual emitter plane. The closest hit uses the ellipse radii as units. A radius smaller than one reaches the luminous disk. The peak fraction uses the same radial taper as the material. The count inside describes the number of grid samples. None of these fields includes obscuring trim, acrylic roughness, refraction or a brightness calibration. Compare the estimate with actual seed colour and highlight shape.

## Light under the bill

A small, high opening already lights the face and near iris. A second broad return sits on the other side, outside the tray at approximately the height of the breast. It aims under the head and across the rail. The sources keep the same world pose on all angles. The smaller front camera must see natural detail under the beak without an apparent flash or an extra white dot on the eye. Keep the centre of the breast black. The transition to yellow should show the true feather margins.

## Windows comparisons

Use the [two-process procedure](STAGE.md) at 1920 × 804, twenty samples, maps capped at 2048, the default AgX look, `--component all --light day --build-only`, zero shutter and no words in separate new directories.

| Frame | Pair | Inspect |
|---|---|---|
| 100 | `--bounce-drop 0.314` and `--bounce-drop 0.465`, both with default low fill | Compare the left lower band at x 1132–1153, y 460–488 with seeds directly above it. Check the right pane too. |
| 243 | 0.465 m with the new fill | Compare both seed piles, the small mark, window density, the top rail and light on the side. If the pane reflects a new lower stripe, return to a paired test here. |
| 1068 | `--low-fill 0` and `--low-fill 1` at the new drop | Compare the throat, bib, near and far eyes, bill, boundaries of the yellow breast and unchanged snow. Watch for unusual light on the tray or a second visible source. |
| 411 | Both new defaults | Retain a believable eye glint. Inspect pale feather margins beside the crown, cheek and folded shoulder. |
| 683 | Both new defaults with `--kind feet --angle grasp` | Check the contact shadow under the near pad. Preserve the small grains and look for a bright rectangle in the dowel or a lost claw tip. |

The old W03 lighting controls are `--bounce-drop 0.314 --low-fill 0` with openings enabled. For a test with no small openings use `--openings 0` alone. The extra lateral return varies with the other openings. A take receipt records the measured lamp centres, rotations, extents and powers. Identical world lighting across views is checked before resuming the same exposure series.

These are planned comparisons. A new light position must earn its place in the photographs.

## An opening below the willow

The [garden wide](review/garden-w04-sunday.jpg) puts a pale sky straight above a dark tree and the brightest snow at the left edge. The [portrait](review/garden-w04-sunhead.jpg) shows a thin crown highlight against an even grey field. Compare the pools of light between the dark stems in [Stanley Lake Creek](https://commons.wikimedia.org/wiki/File:Stanley_Lake_Creek_in_winter_with_sunrays_streaking_through_forest_-_Flickr_-_Knowles_Gallery.jpg) and the edge contrast of [the bird in North Rhine-Westphalia](https://commons.wikimedia.org/wiki/File:Great_tit_(Parus_major),_North_Rhine-Westphalia.jpg). The new positions change the background through the lens. The sun and sky stay at their measured orientation.

Use the [two Windows processes](STAGE.md#when-the-garden-leaves-too-little-committed-memory). Add `--opening-route dawn` to **stage.py** in a new build folder. Leave it out to photograph the previous control. Start with `--component all --light day --weather veil --width 1920 --samples 20 --exposure -.36 --shutter 0 --build-only`, then use `develop.py --maps 2048`. Match build revision, lighting, focus state, maps, sampling and output controls within each pair. The route is stored in the scene as **Opening route** and in the receipt as `opening_route`. The stage rejects simultaneous angle and camera overrides.

| Kind and frame | Lens and stop | Photographic question |
|---|---|---|
| Garden 100 | 32 mm, f/7.1 | From 30 cm below the rail, look for the actual bright opening above the snow. Does the young willow still frame the more distant feeder? |
| Product 243 | 76 mm, f/16 | Start above the roof and arc from the dark side panel towards the bamboo side. Examine the edge of snow, side seams, grain, diagonal reflections in the two bins and the space to the right of the cabinet. |
| Portrait 411 | 159 mm, f/18 | Move up towards the near eye from just below it. Compare iris reflection, white cheek, throat shadow, background branches and highlights along the crown. |

If these improve the composition, inspect 0 and 202, 203 and 347, 348 and 467 for clipping, foreground interference, motion across the cut and gaze. Compare the vocal curves in each new camera, particularly against bright sky and the changing cabinet outline. They follow the same route as the lens, including the complete timing interval for a page that crosses a cut. These are candidates for the photographic review. The original feeder capture and five landing cameras remain independent.

## A break in the cloud

The W03 clearing has a soft grey horizon. Most of the snow reads at a similar brightness, even where individual branches and rough areas of ground catch the sun. Compare the long, tapering shadows in [Luke's morning photograph](https://commons.wikimedia.org/wiki/File:Sun_rays_on_the_snow_in_the_morning.jpg) with the fine pits in the brighter snow. [Charles Knowles at Stanley Lake Creek](https://commons.wikimedia.org/wiki/File:Stanley_Lake_Creek_in_winter_with_sunrays_streaking_through_forest_-_Flickr_-_Knowles_Gallery.jpg) shows light passing between the trunks into the air over the bank. In [Betongfejset's pine trees at sunrise](https://commons.wikimedia.org/wiki/File:Snowy_pine_trees_in_sunrise.jpg) only the high, loaded branches receive the strongest light. Use these as visual references only. The project keeps the existing licensed [snow field sky](WINTER-INTAKE.md).

Keep the sun aimed along the brightest region of that EXR. Compare two balances in [cinema.py](cinema.py) with the original colour of the key, tilt of the branches, sky rotation, fill, fog, film response, optical depth and exposure all held fixed.

| Exterior day setting | Sky contribution on a horizontal white surface | Sun diameter | Normalized key | Approximate contribution of direct light on that surface |
|---|---:|---:|---:|---:|
| `--weather cloud` (original default) | 0.700 | 3.20° | 1.56 | 0.15 |
| `--weather veil` | 0.475 | 1.18° | 4.55 | 0.44 |
| `--weather frost` | 0.406 | 0.96° | 5.53 | 0.53 |
| `--weather break` | 0.345 | 0.84° | 7.65 | 0.74 |

These are relative scene values. For a rough comparison use the [normalized sun strength](https://docs.blender.org/manual/en/latest/render/lights/light_object.html?highlight=lumens#sun-light) times 0.30201, divided by π. The factor is the vertical component of the sky opening measured in [W04](GARDEN-W04.md). The [sky reader](weather.py) averages a 16 × 16 patch. That gives an elevation near 17.58°. The single brightest pixel in the [intake survey](WINTER-INTAKE.md) sits lower at 16.655°. This estimate assumes a neutral white diffuse surface and open sky. It omits spectral differences, volumetric attenuation, orchard shadow and indirect bounces. The brightest parts of the sky also contribute to the first column. All four settings keep the supplemental openings fixed.

Make matching studies at 100 and 411 using **veil** and **frost** on the **same revision**. Compare the local shadow on the ridge, visibility of the branches, boundary of the snow around the pole, contrast on the dark crown and the edge of the white cheek. Inspect the 243 feeder, 683 feet and 1068 sensor before choosing a common setting. Reject a washed-out sky, a bright rim detached from the hood, lost acrylic detail, a new broad glare band or any loss of texture in the yellow and black feathers. Repeat with the actual environmental lettering when the clean plate works.

Each exterior day study records `winter_sky` with the actual panorama, its rotation and strength, the diffuse level, world-space direction, colour, power and angular size of the sun. The saved scene must return the same values. The landing [exposure](TAKES.md) and [review edit](SCREENING.md) also compare the lighting across all five angles.

### Separating snow from cloud

The [daytime garden](review/garden-w05-day.jpg) keeps the left bank just below the grey sky. [Luke's low light](https://commons.wikimedia.org/wiki/File:Sun_rays_on_the_snow_in_the_morning.jpg) and [Charles Knowles' wide photograph](https://commons.wikimedia.org/wiki/File:Stanley_Lake_Creek_in_winter_with_sunrays_streaking_through_forest_-_Flickr_-_Knowles_Gallery.jpg) show a cooler colour in the shaded snow, even where the illuminated surfaces are almost white. Those photographs are visual references only.

The optional **frost** state changes the light reaching the subjects. It multiplies the linear sky RGB by (0.776, 0.938, 1.122) before the background shader. The sky reader measures three hemispheric averages, weighted by the sine and cosine of elevation. Multiply these three averages by the same gains, then take the Rec.709 luminance. The shader strength is 0.406 divided by that measured value. The separate key has colour (1, 0.858, 0.731). Accounting for both source colours, an unobstructed horizontal white surface would read about 0.87 before camera exposure in either thin cloud or frost. No overall tint is added to the picture.

The air has the same density. The [volume scattering](https://pbr-book.org/4ed/Volume_Scattering/Phase_Functions) anisotropy increases from 0.23 to 0.61, concentrating scattered light nearer the direction of the bright sky. The values are artistic choices. Evaluate the broad daylight camera first, then the lower 32 mm morning option. Use 1920 × 804 at 20 samples, −0.36 EV, no shutter, the usual 0.014 per metre density and 2048 map ceiling in both tests. Reopen each project before printing and retain the sky RGB, gain, direction and air readings in its receipt. Check for over-bright air around the left trunks, grey snow edges or uneven noise. A lifted patch of mist should follow the actual illuminated part of the clearing. Keep the existing thin cloud if the new response loses more separation than it gains.

## What the camera records in shade

The [W04 pair](GARDEN-W04.md) keeps the left reservoir clear in either weather. At 100 the bright left bank reaches 238/247 for the median and 90th percentile under the break. The long shadows give the ground welcome depth but the sunlit bank competes with the feeder. At 411 the same sun picks out individual feather margins on the upper crown. The thin-cloud setting tests whether those shadows and bright tips survive a reduction in direct light. Compare all three at 100 on the same revision, then inspect the feeder, portrait, feet and capture. Check the right upright and cheek edges against the [bamboo studies](PRODUCT.md).

Use the [two-process workflow](STAGE.md) on Windows. The following optional **develop.py** switches apply only to unlettered exterior daylight tests with all components.

* `--compare-agx` prints **AgX.png** from the original linear Render Result with AgX still active and its extra contrast look disabled. This uses the same rays and denoising as the ordinary numbered print. The original look is restored in memory. Compare the black and yellow textures in the two photographs. Check snow, glass and the white cheek for a flat midtone range.
* `--plain-barbs` reloads the same saved build for 411 or 1068 in a fresh process. It sets only the additional [directional feather response](PLUMAGE.md#light-along-the-dark-barbs) to zero. The normal contrast print is called **Plain.png** so it cannot become the phone photograph. Include `--compare-agx` on this run too for a four-way comparison.

For example, after building the unlettered 1068 capture in a fresh directory, use the same maps and memory guard for both commands. Stop after any technical error. Inspect the first receipt and available memory before continuing.

```powershell
$dev = (Resolve-Path 'hidden_hours\v11\develop.py').Path
$print = @('--background','--factory-startup','--disable-autoexec','--python-exit-code','1',
           '--python',$dev,'--','--home',$homeFilm,'--maps','2048','--compare-agx',
           '--input','Tests/Garden05/ViewBuild')
& $blender @print --out Tests/Garden05/View2048
if ($LASTEXITCODE) {throw 'Inspect the capture before comparing'}
# After checking the original, in a separate Blender process
& $blender @print --out Tests/Garden05/ViewPlain --plain-barbs
if ($LASTEXITCODE) {throw 'Inspect the feather comparison'}
```

Keep the original project signature, lens, shutter, map limit and sky identical across both receipts. Compare the W04 breast, throat and upper crown windows. A brighter entire bird with no change in visible texture warrants another lighting or material pass. Retain the numbered 001068.png with its original receipt for the indoor display. The alternatives have no role in the delivery edit until a look has been selected and rebuilt in the source.

### Lower exposures of the same view

The tree trunks in [W06 Day](review/garden-w06-day.jpg) give the feeder a clear outline. In [IceDay](review/garden-w06-iceday.jpg) the farther hill brightens and the smaller trunks merge. Compare the lit clearing with [the Stanley Lake Creek photograph](https://commons.wikimedia.org/wiki/File:Stanley_Lake_Creek_in_winter_with_sunrays_streaking_through_forest_-_Flickr_-_Knowles_Gallery.jpg). Look at the light across the snow, the difference between adjacent tree planes and the shadow on the closest trunk.

On Windows, add `--bracket` to an unlettered exterior daylight **develop.py** run with both folders under Tests. Use a fresh project for any changes to the light or air. This example uses the standard V11 private paths.

```powershell
& $blender --background --factory-startup --disable-autoexec --python-exit-code 1 -t 3 --python $dev -- --home $homeFilm --input Tests/Garden07/DayBuild --out Tests/Garden07/Day2048 --maps 2048 --bracket
if ($LASTEXITCODE) {throw 'Inspect the photograph and the exposure controls'}
```

Keep the original PNG and both additional RGB16 files. **Minus05.png** lowers exposure by half a stop and **Minus10.png** by a full stop. An original at −0.36 EV gives −0.86 and −1.36 EV. All three share the same linear result, lens and AgX Medium High Contrast look. The optional **AgX.png** comparison changes only the look at the original exposure. Neither comparison samples the scene again. Read the actual settings and signatures in `study.json` under `bracket`. Check the image dimensions, that the samples over the snow fall in the intended order, and that no halo or clipping has appeared. Compare linear shadow detail visually through the display transform. The file hashes alone cannot tell whether an exposure worked.

Follow the direction of the light across the grain, check the edge of the lid against the snow and look at the eye, cheek and throat. A darker print can preserve a bright bank while losing the bird. If the light falls in the wrong place, change its path through the scene. When a combination works, rebuild with the chosen `stage.py --exposure` so the value lives in the editable project. The darker controls never replace a numbered frame.

## One sun over the ridge

The [Snow Field](https://polyhaven.com/a/snow_field_puresky) environment contains a broad break in the overcast. Its brightest coarse patch sits 17.58° above the horizon. For a lower source compare [Rocky Ridge](https://polyhaven.com/a/rocky_ridge_puresky) by Greg Zaal and Jarod Guest. The sky has streaks of cloud around a very small bright disk. Its colour and direction should carry into the shaded trunks, rail and optical reflections. Both panoramas have [CC0 terms](https://polyhaven.com/license).

Use the [publisher’s file record](https://api.polyhaven.com/files/rocky_ridge_puresky) for the private Windows intake. Keep the project user agent from [WINTER-INTAKE](WINTER-INTAKE.md) and follow [Poly Haven's API guidance](https://polyhaven.com/our-api). The file listed for 4K EXR is **rocky_ridge_puresky_4k.exr**, 73,881,929 bytes, publisher MD5 `e15d83e43300a0a0b5e77d4f02622522`. Retain the verified original in its own **Film/V11/Library/rocky_ridge_puresky** directory. Preserve the metadata and a local SHA-256 with the private Windows checks. If the file or metadata differs, investigate before use.

### Reading the light

In [weather.py](weather.py) the upper half of the 4096 × 2048 image gives the linear incident light. Find the brightest pixel, then sample the surrounding cloud from about 1.2° to 1.9° away. Set the ceiling to twice the 95th percentile of each sample's brightest channel. The world shader takes the minimum of each channel and that ceiling. The excess over this level supplies the direction and colour of the native sun. The weighted mean direction includes each pixel's solid angle. At least 99% of the separated luminance must lie within 2° of this direction. The EXR stays intact. The broad sky and sun turn together about Z.

For level snow, multiply the solid-angle weights by the sine of the elevation. Measure the contributions of the clipped sky and the excess using exactly these weights. Scale both by the same factor to give an unobstructed horizontal white diffuse surface a nominal scene-linear luminance of 0.83. Divide the excess contribution by the sine of the measured elevation and multiply by π to estimate the direct normal energy. [cinema.py](cinema.py) assigns the resulting RGB to a single 0.535° normalized sun. This approximates the bright source by one narrow cone. The angular diameter and overall target are photographic choices. Filtering a lower resolution texture can slightly change the result. The reflectors, branches, air and actual snow further alter the photographed brightness.

### Windows comparison

Build the first unlettered exterior with `stage.py --kind garden --frame 100 --component all --width 1920 --samples 20 --light day --weather ridge --mist 0.006 --build-only`. Use the default 35 mm approach. Use the [fresh process](STAGE.md) at 2048 with `--bracket`. Use a matching veil build at the same mist level. In both runs keep the camera, snow return, exposure and sky bearing fixed. Inspect `winter_sky` for the elevation in radians, `disk_rgb`, `sky_rgb`, pixel count, local fraction, ceiling, direction, colour, background strength and direct energy. Confirm that the sum of the horizontal contributions has the intended luminance before and after the save. The RGB values for the separated sky and disk are unscaled. Compare the original and both darker prints. Recheck the strongest highlights at the larger map limit if necessary.

Use a separate fresh development of the same low sun build with `--sun-bearing 86` to see how light passes along the rail. Inspect the 32 mm morning approach and 76 mm orbit, the 159 mm eye angle, 100 mm grip and the camera in the feeder before choosing a direction. Watch especially for an artificial halo, streaks in the fog, a second glint, an orange cast across the entire snowfield or a hard line in the sky. A low source can also be blocked by the ridge. Keep all earlier views intact until the controlled Windows comparison is complete.

## Casting light across the feeder

The left bank in [W04 SunDay](review/garden-w04-sunday.jpg) was already close to white while the cabinet remained in shade. Compare the board and its rail with the [installed Birdfy](https://cdn.shopify.com/s/files/1/0782/9346/7416/files/Feeder_Bamboo5.6_480x480.jpg?v=1697612277) and the layered edge of the snow with [Luke's low morning sun](https://commons.wikimedia.org/wiki/File:Sun_rays_on_the_snow_in_the_morning.jpg). Look for a narrow edge on the lid, relief on the rail and a falloff across the bamboo. Preserve the seed colours, detail in the white cheek and separation between the toes.

The cabinet faces −X. Angles start on +X and increase toward +Y. The default sun is about 40.5° behind the cabinet. A 128° opening reaches the front from the +Y side, across the bird's far shoulder. A −137° opening travels across the near leg. The same [sky measurement](weather.py) supplies the elevation for all three. The native Z rotation is the measured EXR azimuth minus the chosen world angle. The sun and environment turn as one. Aperture, exposure, mist, daytime energy, soft patches of light and camera position remain fixed.

Use the [Windows process and memory checks](STAGE.md) and a single unlettered full garden build for each angle of view. Start from the thin cloud. In this example `$study` names a fresh V11 Tests folder, with `ArcBuild` an existing build-only product orbit from the same checkout.

```powershell
$common = @('--background','--factory-startup','--disable-autoexec',
            '--python-exit-code','1','--python','hidden_hours/v11/develop.py',
            '--','--home',$homeFilm,'--maps','2048','--input',"$study/ArcBuild")
& $blender @common --sun-bearing 128 --out "$study/ArcFar"
if ($LASTEXITCODE) {throw 'Inspect the far light'}
& $blender @common --sun-bearing -137 --out "$study/ArcNear"
if ($LASTEXITCODE) {throw 'Inspect the near light'}
```

Each control produces `Bearing.png` and a receipt describing both skies. It leaves the original study and all source files untouched. Do the same at garden 100, portrait 411, grasp 683 and capture 1068. Compare each exposure with the original from that build. Check the original and new sun vectors, rotation, contrast on the snow, reflections inside the glazing, iris and bill shadows. Keep the trial shots separate from paired lettering and the clean sensor capture.

When a direction is convincing across the cut, pass the same `--sun-bearing` to **stage.py** on all the selected builds. The saved project then carries the rotated sky and matching sun. Develop those builds with no bearing override. Check the numbered PNG against its isolated comparison before adopting it. The take receipts include the actual direction and rotation, so mixing skies in the landing proof fails validation.

## Can light reach the throat through the tray?

In the [W04 feeder view](GARDEN-W04.md#feeder-camera-at-1068) the lateral lamp increased the far yellow median from 50 to 89, yet the centre below the bill stayed at 1 on an eight-bit display scale. The [real birds](refs/BREAST.md) have a deep black collar with directional glints and a narrower band down the chest. The sloping surface under the head faces the wire deck. Light from a higher opening can miss this part of the neck.

The proposed soft return is an off-axis studio bounce representing the snow below the feeder. Its world centre in millimetres is (234, −125, −171). A 214 × 136 mm ellipse clears the support and sits below the tray. Its central ray passes through Z 4 mm at X 46.13, Y −17.77 mm and over X 32 mm at Z 17.16 mm, above the 11 mm lip. The actual wires and seeds can block individual rays. The patch stays in one place through all camera and body movements. It is independent of the product and has no flash or animation.

Use the [Windows process and memory checks](STAGE.md) with a fresh `--kind capture --frame 1068 --light day --weather veil --component all --width 1920 --samples 20 --build-only` and the selected winter bearing. Leave the new lamp off in this build. With the same `$common` array as above, replace `ArcBuild` with that capture build, then develop in separate empty Tests folders.

```powershell
& $blender @common --out "$study/Original" --compare-agx
if ($LASTEXITCODE) {throw 'Inspect the original view'}
& $blender @common --out "$study/Soft" --tray-return 0.6 --compare-agx
if ($LASTEXITCODE) {throw 'Inspect the soft return'}
& $blender @common --out "$study/Strong" --tray-return 1.5 --compare-agx
if ($LASTEXITCODE) {throw 'Inspect the stronger return'}
```

In **develop.py**, a positive strength up to 2 adds exactly one light to the reopened unlettered exterior in memory. A value of 1 corresponds to 0.36 W. Compare `Tray.png` against the numbered original. Use the same contrast on each side and repeat the comparison with the two `AgX.png` prints. The saved assembly remains untouched. The receipt includes the new light, the original set and both object counts. Trial pictures cannot become the phone source.

Measure the W04 windows over the throat, bib, cheek, catchlight, snow and lip again. Read the actual filaments. Reject a grey throat, a second eye dot, a glaring lower edge or a change that lights only the yellow. Compare a promising setting on the product windows at 243, leg and claw shadows at 683, and the light under each wing at 574. An extra lamp may be visible on a window or generate an unwanted second shadow. If it helps across these views, use `--tray-return` in **stage.py** with the selected strength and develop without adjustments. The strength defaults to zero. A numbered capture for the app must come from the rebuilt scene.

## The cabinet side and the glass above the seeds

[Birdfy's installed picture](https://cdn.shopify.com/s/files/1/0868/7173/6598/files/birdfy-feeder-bamboo-store-seeds_600x600.webp?v=1764226926) shows fine branches across a bright opening at the top of the left bin. Individual seeds stay legible through the lower reflection. Only compare the upper body in that photograph, which shows additional perches. See [the configuration notes](refs/BAMBOO.md) for the other angles. In [W06 Arc](review/garden-w06-arc.jpg) the grain is easy to read, but the upper bins look open. Two separate controls help distinguish a lighting problem from a missing reflection.

Use the [Garden 06 commands](GARDEN-W06.md) on one clean Windows revision with fresh output folders. Retain the veil sky, full set, default bearing, mist and soft returns. Leave out words, shutter, alternate grades and camera overrides. Apply these options to stage.py only. Each trial is a separate build followed by a fresh development process. Omit both options to retain the original set and lighting.

| Study | Set | What changes |
|---|---|---|
| Current | `--eave current` | Measure the original soft return from the snow alongside the cabinet. |
| Clear | `--eave clear` | Translate the return 28 mm along −X, preserving energy, colour, orientation, taper and size. |
| Fir | `--eave clear --fir-spray` | Add a [lower silver fir branch](SPRAY.md) to the same light. No light, pane, seed or camera adjustment. |

Compare Current to Clear on Arc 243, Eye 411, Grasp 683 and View 1068. Use the dawn route for Arc and Eye, the grasp angle for Grasp and the original sensor for View. Read the two slides, grain and rim of the lens. Check the eye reflection, cheek, bib, claw shadows and a second edge on the rail. Test any candidate across the entire landing before choosing a light.

In the reopened project `eave` reports the maximum X of the true rotated ellipse and the minimum X of the evaluated bevelled right wall. The difference is a conservative separation along X. Overlapping ranges need a second check. Intersect each wall triangle with the source plane and express the nearest point of each resulting segment in units of ellipse radii. A `side_radius` of one touches the edge. A null value means no wall segment was found in the plane. The Clear trial requires at least 4 mm of axial separation and rejects any intersection. The second process repeats this measurement before rendering. These tests cover the right return only.

Compare Clear to Fir on Arc 243 and 257, Pane 243 with the original 64 mm lens, Day 0 and 100 with the 35 mm approach, and View 1068. The goal is slight movement across the empty part of the window as the lens passes the feeder. A dark patch over the seeds, a stripe through the optical lens, a second distracting branch across Day or a new outline touching the bird rules out that placement. Inspect the new `fir_spray` samples and the actual pictures together. The original `window_reflections` values test a different region and only the lights. A centre ray through a flat interface cannot predict how a rough, refractive panel and a finite lens will photograph.
