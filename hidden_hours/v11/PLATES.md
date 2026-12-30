# One camera, two private photographs

Use the [Windows still setup](STAGE.md) for `$blender`, `$homeFilm` and `@base`. Run each approved step separately under the memory guard with an unchanged checkout and three fresh folders. This example uses the grasp camera at absolute picture 683. Use the same procedure with the approved settings for each study. A [take](TAKES.md), sensor capture or silent picture such as 640 cannot supply the lettered photograph.

```powershell
$v = 'Tests/Pair01'
& $blender @base --kind feet --angle grasp --frame 683 --bank-needles --words --build-only --width 1920 --samples 20 --shutter 0.22 --out "$v/Build"
if ($LASTEXITCODE) {throw 'Inspect the build'}

$print = @('--background','--factory-startup','--disable-autoexec',
           '--python-exit-code','1','--python','hidden_hours/v11/develop.py',
           '--','--home',$homeFilm,'--input',"$v/Build",'--maps','2048')
& $blender @print --out "$v/Lettered"
if ($LASTEXITCODE) {throw 'Inspect the private exposure'}

& $blender @print --clean-of "$v/Lettered" --out "$v/Clean"
if ($LASTEXITCODE) {throw 'Inspect the pairing checks'}
```

Inspect the lettered RGB16 PNG privately before the last command. Confirm a single visible page. Both exposures reopen the original build. The second removes **Voice | In the scene** from the [view layer](https://docs.blender.org/manual/en/5.0/scene_layout/collections/collections.html) throughout the shutter, including any neighbouring cue on a handle. It checks the remaining objects and leaves the saved project untouched. Keep the product lettering, key legends and **Demonstration data** on active displays.

## Choosing a presentation photograph

The original lettered print stays in Tests. Use a new folder under Stills for the selected clean photograph. Build any outdoor scene with the garden using **--bank-needles**. Check **fir_bank.layout_sha256** on the reopened build. A full outdoor presentation built directly in Stills also selects these [shoots](FIR-BANK.md). Printing a Tests garden into Stills, alone or with **--clean-of**, requires the same detail. The earlier control remains available under Tests.

For the phone, use a matching clean **001068.png** from the new sensor study. A display that actually links the photograph records its digest and original layout in **display_capture**. Both processes compare it with the sensor receipt and the checked clock. A sleeping display with no image link needs no layout comparison. The demonstration log keeps its labels.

On Windows, try a current checkout with a Tests garden control without the shoots and with a Tests phone showing the original Garden05 capture. For each, change only the destination to a fresh Stills folder when developing. Expect an explanation mentioning **--bank-needles** before that directory exists. A private paired source has the same check. Compare the selected new sensor and the live phone photo using the two digest fields. Keep the clean and lettered originals in their registered locations.

## Read the evidence

Compare the two `study.json` receipts. Each `picture` is the SHA256 of its own PNG. Clean `clean_of.picture` and `clean_of.receipt` must match the lettered PNG and lettered receipt bytes. Its `page` gives line, part, first and exclusive stop. Its `build`, `linked`, `exposure` and `folder` copy the lettered `pair` digests for the build receipt, linked inputs, exact recipe and named folder.

Confirm the same project and clock, gate, camera, shutter, sample settings and texture limit. Check `vocals_excluded` and zero visible pages. A different folder, changed PNG, changed recipe or mismatched map limit must stop before exposure. Use new folders for corrections. A standalone print without a `pair` record remains usable on its own.

## Look at the strokes

Give [the plate reader](LETTERING.md) the two developed folders in order. With the original paired images, `--lettered "$v/Lettered" --clean "$v/Clean"` should return a numeric report. Repeat with `Clean` in both slots and then with the two folders reversed. Each mistake should exit with code 2 and a short explanation before FFmpeg runs. The first message asks for different folders. The second asks for the original lettered still. A build folder or an ordinary unlettered study cannot serve as the matching clean print.

Toggle the two originals at native size with identical colour management and framing. First confirm alignment on the eye, rail or screen corners. Use the [projected bounds](LETTERING.md) to find strokes. Check several visible stroke interiors, thin ends and the palest crossing over snow or glass. Compare each to the **same coordinates** in the clean picture and to nearby clear background. On 16-bit display codes, record the median and weakest signed difference in `(0.2126 R + 0.7152 G + 0.0722 B) / 257` for each patch. Take a matching off-letter patch to estimate noise and denoising changes. Keep covered strokes separate.

Inspect actual readability at delivery size, including reveal edges, clipping, defocus and reflections. A ray count alone cannot show contrast. Report positions and numbers privately. Keep all projects, receipts and vocal images on the PC. Only a visually checked clean photograph can go forward for review.
