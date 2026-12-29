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
