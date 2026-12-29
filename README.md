# Daybreak

**Birds by the hour** is an English and Czech science fair project about the busiest hour at one Birdfy feeder. The study is ready for its first verified observation. Scroll from the bamboo perch to a phone and see exactly where the clip belongs in the hourly table. Turn the clock to change the light across the woodland. The report follows your device’s light or dark appearance.

[Open Daybreak in English](https://frantisek111.github.io/Science-Fair-Birds/) · [Otevřít česky](https://frantisek111.github.io/Science-Fair-Birds/?lang=cs) · [Study guide](STUDY.md)

![Daybreak opens on a bamboo feeder in a woodland clearing](preview.jpg)

[View the mobile layout](mobile-preview.jpg) · [See the classroom vote](presentation-preview.jpg)

## Follow the blue tit

Scroll or use the yellow button to follow a visit. A blue tit lands at **08:59**. The camera records a clip and the student checks it in the Birdfy app. Watch the time move into the **08:00–09:00** row. Scroll back or use the up arrow to see it again. With reduced motion enabled, the buttons switch between five still scenes.

The story uses illustrations and an invented time. It sends nothing, asks for no camera permission and adds nothing to the report. The [real study](STUDY.md#collect-evidence-from-birdfy) uses verified clips from the official app. Select [Clock](https://frantisek111.github.io/Science-Fair-Birds/#home) to go straight to the prediction or **Feeder** to start over.

## Present at the fair

[Start the presentation](https://frantisek111.github.io/Science-Fair-Birds/?present=1) · [Spustit prezentaci](https://frantisek111.github.io/Science-Fair-Birds/?lang=cs&present=1)

Select **Present** next to the language switch or use a link above. The four scenes work on a projector or a phone. Choose an hour on the clock first to start the vote at that hour.

1. **Vote.** Take turns on one device or enter a show of hands. Cast one vote per prediction. **Undo** removes the most recent vote.
2. **Count.** Ask the room how many visits three practice clips represent. Choose an answer to reveal where the full minute without a clip falls.
3. **Compare.** Reveal the original 07:00 prediction and the audience vote. Move the slider to read any hour, including tied favourites.
4. **Evidence.** Discuss what a single unusual day could do to the average. After recording full days, compare the actual hourly means. Select **Show summary** to let people see the results from a private log.

Use the arrows at the bottom, select a scene, or press the left and right arrow keys. When a slider has focus, those keys adjust the hour. **Finish**, the close button and Escape end the presentation. Votes disappear when you close it and never enter the study. Only the device running the presentation collects votes. A second phone opens its own round.

## Use the exhibit

Open `docs/index.html` in a current desktop browser. Keep the whole `docs` folder together. There is no build, dependency install, account, analytics service or external font request. The page also works at a GitHub Pages project subpath.

- Use **Observations** and **Try counting** in the top bar. On phones and smaller screens the same links read **Data** and **Count**.
- Choose **EN** or **CS**. Add `?lang=cs` to an HTTP link to open in Czech.
- Turn the 24-hour dial, tap the hour marks or use the arrow keys to make a prediction. Noon is the starting position. The changing sky is artwork and uses no location, weather or actual sunrise data. Select **Compare predictions** to see how this compares with the student’s guess. Once records exist, the clock shows the mean visits for the selected hour. **Compare with results** highlights that hour in the chart. The dial never changes the counts.
- Open **Try counting**. The first three practice clips make two visits. Switch on **Include a clip at 09:01** to close the gap and watch the count fall to one. The same calculation runs on a separate practice input that never reaches the study.
- In **Observations**, select **Add observations** to enter real records. Check that the days are complete and select **Calculate visits**. The report shows the hourly averages, ties and daily counts. Select an hour on the chart to see how often it led on individual days.
- If you change a time, Daybreak keeps your edits and removes the old results from the journal, downloads and presentation. Reopen **Add observations**, confirm full days and choose **Calculate visits** again.
- Choose **Method → Print the study** to expand the method and print the available findings.
- Select the blue tit’s name under the clock to find it in the [illustrated field guide](https://frantisek111.github.io/Science-Fair-Birds/#gallery). Choose **Highlight marking** to find its eye stripe. Use the arrows to see each of the three birds, or tap the illustration to enlarge it.
- Below the guide, select **From the feeder → Preview my files** to look at your own photos and clips without sending them anywhere.
- Before sharing the device, save any private notes and use **Clear private data** to remove the open log, local results and media previews from the tab.

### Continue on another day

1. Select **Add observations → Save private log**. Open the downloaded `daybreak-private.txt` and check the last entry. If the file is missing, keep the tab open and copy your entries to a private text file. The browser may warn you about leaving even after a download. Refreshing or closing clears local entries.
2. Open Daybreak in a fresh tab. Choose **Observations** on desktop or **Data** on a phone, then **Add observations → Append TXT or CSV**. Select the saved text file.
3. Add the next complete day on a new line. Check the times against Birdfy Moments, confirm coverage and choose **Calculate visits**. Save the updated private log again.

The site counts repeat visits. Neither a video count nor an AI species label gives the number of unique birds. The [study guide](STUDY.md) explains full-day coverage, quiet days, duplicate clips, hypotheses and an independent camera check.

## Official Birdfy sources

The [Birdfy app guide](https://support.birdfy.com/birdfy-app/introduction-birdfyapp/) documents Moments, AI labels, a collection and summary statistics. The [FAQ](https://support.birdfy.com/faq-troubleshooting/) explains how to download videos. I could not verify a documented public API, event webhook or automatic photo feed.

Daybreak reads the records you choose from the official app. It does not sign in to Birdfy. If you use filenames to suggest times, check each one against Moments. Keep passwords, access codes and device sharing links private.

## Publishing on GitHub Pages

In [Settings → Pages](https://github.com/Frantisek111/Science-Fair-Birds/settings/pages), choose **Deploy from a branch**, select the reviewed branch that contains this site, choose **/docs** and click **Save**. While the Indy session is open, use `indy/start/session` after the reviewed files arrive. For long-term hosting, select `main` after the project owner finishes the session and merges the pull request. Confirm the green deployment status and use **Visit site**. The expected address is [frantisek111.github.io/Science-Fair-Birds/](https://frantisek111.github.io/Science-Fair-Birds/).

Treat this repository and the website as public. A folder outside `docs` can still be visible on GitHub. Keep all personal notes and camera files outside the repository. [GitHub’s plan requirements](https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages) apply if the repository becomes private. The offline version does not require Pages.

## Updating the reviewed public results

1. After checking the private log, click **Save anonymous summary**. Open the downloaded JSON in a text editor. It contains only a version and one array of 24 hourly counts per day, in date order. Confirm that there are no dates, file names, locations or personal details.
2. In [docs/observations.js](docs/observations.js), replace the object after `snapshot:` with the reviewed JSON object. Preserve the comma that follows it. Empty `days: []` means observations are pending. A confirmed quiet day has 24 zeros.
3. Keep private source files outside the repository. For a public gallery, use only approved, cropped and metadata-free copies that do not show addresses, faces, reflections, device names, identifying landmarks or camera overlays. Save the edited files in `docs/assets/`. An entry in `photos` uses the shape `{ src: "assets/visit.jpg", en: "English description", cs: "Český popis" }`. Give each real image an accurate description.
4. Review the offline copy before updating the selected Pages branch. An entry in the private browser form changes only the current tab. The public page never accepts visitor uploads.

## Later Blender trailer

The film and music are reserved for a later brief. When the original film, music rights and captions are ready, put a web-ready MP4 and two WebVTT tracks in `docs/assets/`. Use simple filenames and replace `film: null` with `film: { src: "assets/trailer.mp4", en: "assets/en.vtt", cs: "assets/cs.vtt" }`. The trailer button appears only with the three paths configured. Playback requires a click. Check the real file and both subtitle tracks on the presentation device before publishing.

## Implementation and verification

- [visit.js](docs/visit.js) and [visit.css](docs/visit.css) animate the [original Blender bird](artwork/README.md) and move the example time into a separate table.
- [analysis.js](docs/analysis.js) groups minutes with bird clips and validates daily summaries.
- [app.js](docs/app.js) displays the bilingual journal and manages local previews and downloads.
- [presentation.js](docs/presentation.js) keeps classroom votes separate from the study.
- [styles.css](docs/styles.css) and [presentation.css](docs/presentation.css) handle the layouts, printing and reduced motion.
- On the approved Windows checkout run `node --test tests/analysis.test.js`. The tests use artificial inputs separate from the exhibit. The [minute grid](verify/README.md) checks all 256 combinations of eight clip minutes and compares both exports. Verify keyboard interaction, both languages, narrow screens, offline use, print expansion, image previews, CSV and day summaries in a browser.
- [Design direction](DESIGN.md), [design tools](DESIGN-TOOLS.md) and [artwork and font credits](docs/assets/credits.md) document the visual decisions and asset sources. Typography is local Newsreader and DM Sans under their included SIL Open Font Licenses. This is a student project independent of Birdfy.
