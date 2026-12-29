# Checking how Daybreak counts

Run `node verify/visits.mjs` from the repository root with Node 22 or later. No packages, network access or camera records are needed. To check a single claim, append its name, for example `node verify/visits.mjs transition`. A failure prints the claim and the input mask and returns exit code 1. The ordinary regression tests remain available with `node --test tests/analysis.test.js`.

## What the model covers

Imagine a paper strip with eight places to mark a clip. They are 08:59, 09:00, 09:01 and 09:02 on 29 February 2028, then 23:59 on the same day and 00:00, 00:01 and 00:02 on 1 March. The third day is always quiet. A blank date in this model represents a **confirmed** quiet day.

Every subset of the eight places gives one of 256 possible logs. Bit zero represents 08:59. Mask 11 marks the first, second and fourth places. That makes two starts. Mask 15 fills the gap and makes one. Changing each bit in every pattern gives 2,048 directed changes. The model recognises a start by looking for the preceding minute in the set. Daybreak sorts the observations and measures the time between records. The checks compare those independent answers.

The model calls the same functions as the website in [analysis.js](../docs/analysis.js). It checks the report shape, changes to visits, validation, summary arithmetic, duplicate and reordered records and whether every pattern can be saved and reopened. A final check follows the data into both CSV and the anonymous public snapshot. The ledger describes the precise claim on each row.

The finite model covers all 256 patterns. Its progress claim assumes normal synchronous execution with enough memory. It does not model the camera, incomplete coverage, the browser, daylight saving changes or arbitrary input lengths. Invalid inputs and upper limits are sampled separately. No test can tell whether a real day was fully monitored.

## Checking the checks

With the pinned 100x 0.2.0 tool, `100x verify run` updates the ledger. The [defects](defects.json) contain one change per property. To test a row, save the array under that row’s name to a temporary JSON file, then pass the file to `100x verify mutate`. For example, in a clean disposable checkout run the following.

```sh
node -e "const fs=require('node:fs'); fs.mkdirSync('.100x',{recursive:true}); fs.writeFileSync('.100x/transition.json',JSON.stringify(require('./verify/defects.json').transition))"
100x verify mutate transition --edits .100x/transition.json --min 100
100x verify status
```

The seeded error exists only in a temporary copy. Check that the ordinary run succeeds and that the changed copy fails for the expected reason. The ledger hashes the source and checker bytes. Preserve Git line endings when moving between computers. Keep all personal feeder files outside the checkout.

## Replaying the classroom and journal

The browser rows in the ledger use [controls.mjs](controls.mjs). On the approved Windows checkout, use an existing Playwright installation and Chromium build. Node must be able to resolve `require('playwright')`. If they are outside the project, point the process variables `NODE_PATH` at the directory containing the Playwright package and `CHROME_PATH` at the installed Chrome executable. Keep those machine-specific paths out of Git.

Run `node verify/controls.mjs` to exercise the seven offline journeys, or append one name such as `transition` to check a single one. The browser opens the local site with artificial records and closes each isolated context afterwards. The checks include touch cancellation, keyboard focus, rejected entries, vote ties, consent, a private file reopened in another tab, corrected exports and the effect of clearing a media preview. They sample Chromium and do not predict every browser or physical device.

For a fault rehearsal use the corresponding array from [control-defects.json](control-defects.json). Each browser ledger name starts with `ui-`. For example, `100x verify run ui-transition` checks the dial and the section links in the unmodified copy. Two faults affect touch cancellation and keyboard focus after a click. Two more affect the current link when the log closes or when the reader scrolls. A correct check detects each change separately.

The system check dispatches a cancelable `beforeunload` event to check when the site requests a warning. A browser decides whether to display one. In a separate temporary Chrome context, deny downloads, enter a short invented log, request a save, then cancel a reload. Check that the input survives. After **Clear private data** and confirmation, an ordinary reload should proceed without a warning. Never use a real feeder log for this rehearsal.

The same check corrects a calculated two-visit log by adding 09:01, then closes the editor with Escape. The old tables, dial average and classroom results must disappear. Both report downloads stay disabled. When you reopen the form, the correction is still there and the coverage box is unchecked. Confirm coverage and calculate again. The corrected report and both exports should contain one visit.

## Following one visit through the opening

On the same Windows checkout, run `node verify/arrival.mjs`. In a wide offline Chromium window the check follows the moving bird and measures contact with the rail. It follows the camera frame to its slot in the phone and the time into the middle row of the example table. It switches motion preferences on the phone view and the clock, resizes the window, rewinds and replays the visit. The expected rows contain zero, one and zero visits.

The second pass uses Czech, touch, dark mode and reduced motion at 320 × 568. The visitor can move through the stills with Enter, Space or taps. The test switches to English, uses the shortcut to the clock and enters a two-visit fixture. Playing the story again must leave the input and hourly results untouched. Print mode hides the example. The public file is expected to start with zero days. Update this fixture check before adding real, approved results.

On a phone, check the clock after rotating both ways. Try both **Pick an hour** and a direct link to `#home`. The clock should stay in view. At 480 × 320 check the five scenes in Czech, follow the last button and press the right arrow. Then tap the noon marker on the bottom edge of the dial. The hour should change from 13 to 12 and the gallery should stay closed. A negative margin on the bird caption used to put the gallery link over that spot.

Use `100x verify run arrival` to check the property, and `100x verify mutate arrival --edits verify/arrival-defects.json --jobs 1 --min 100` on a disposable checkout to exercise the [nine planted faults](arrival-defects.json). In a visual review also check that the bird faces the lens, the timestamp stays readable in flight, the caption fits on a short phone, and the check mark lands beside the visit count. Rectangle measurements alone cannot tell you these things.

## Checking the public file before sharing it

Run `node verify/exhibit.mjs` after editing [observations.js](../docs/observations.js). A field the page never displays can still give away a date in the public source. The checker reads the assignment as data without running the script. Keep the optional header on its own line. Use JSON values with double-quoted strings. Field names may also be bare, as in the original file. Extra keys, duplicate fields and additional statements fail the check.

A version 1 snapshot with no rows means the study is pending. A verified quiet day has 24 zeros. Each of up to 366 rows has exactly 24 whole numbers from 0 to 30. A missing minute must separate two starts, so at most 30 visits can start in one hour. The examples include a quiet day and an hour at that limit.

Each photo needs a local JPG, JPEG, PNG or WebP path under `assets/` and English and Czech descriptions. The public film needs a local MP4 and separate English and Czech WebVTT paths. Only private previews accept WebM. Use simple filenames without dates. The check samples bad dates, counts and paths. Before sharing, inspect each image and video for people, overlays and location clues. Remove embedded metadata, read every filename, description and caption for private details, and check both languages against the actual media. A path alone cannot show that a file exists, that the captions match, or that you have permission to publish it.

Use `100x verify run exhibit` for this row. In a disposable checkout, `100x verify mutate exhibit --edits verify/exhibit-defects.json --jobs 1 --min 100` tries the [seven changes](exhibit-defects.json) separately. These examples target the initial empty exhibit. Update their search strings when the reviewed public data changes.
