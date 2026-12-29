# Daybreak

A visitor at the science fair should be able to pick the busiest hour for one Birdfy feeder, understand the counting rule and compare their prediction with evidence. The interactive field journal runs as local HTML, CSS and JavaScript. The same files serve English and Czech on GitHub Pages.

## Following one visit

The first page now belongs to the student’s Birdfy Feeder Bamboo. The question a visitor should be able to answer after scrolling is how a landing becomes a number. The previous clock remains the place to predict the busiest hour. A new Feeder link brings visitors back to the opening, and Clock bypasses the story.

### Composition

Use the same [web design tokens](https://github.com/dickwu/apple-design-skill/blob/1a49b2289d23e34be196334786c8d176827586a5/references/tokens.md) and forest colours as the journal. Keep the shot centred on the physical rail and lens, even on a phone. Keep the action on the page. The presentation, language switch and all six section links remain available. Our choice is a desktop toolbar with visible destinations and an iOS-like compact bottom bar with text and original line icons. See [tab-bars.md › Best practices](https://github.com/dickwu/apple-design-skill/blob/1a49b2289d23e34be196334786c8d176827586a5/references/hig/tab-bars.md#best-practices).

~~~text
Regular width                                     Compact width
Daybreak    Feeder   Clock …     Present EN CS    Daybreak   Present EN CS
                Question                                Question
           Camera and two bins                       Bamboo feeder
            Bird on the rail                       Bird on the rail
              Back   Next          1 ─── 5              Back   Next
                                                          1 ─── 5
Phone on left, time moves into the table           Phone gives way to table
                                                  Six section links
~~~

Centre the first action under the feeder. Put progress at the right on a wide screen and underneath the controls on a phone. The question “What if a blue tit lands now?” introduces the hypothetical visit. Keep the artwork sources in [the credits](docs/assets/credits.md) and the bird names in the image descriptions.

### The shot that explains the study

One clip starts at 08:59. An articulated Eurasian blue tit extends its feet, lands and looks into the camera. The frame from that angle travels to the phone. The clip time then travels to its place in the 08:00–09:00 row. Use the same timestamp throughout and calculate the example with the same function as the study. A table with labelled columns is easier to read here than a second chart. See [lists-and-tables.md › Content](https://github.com/dickwu/apple-design-skill/blob/1a49b2289d23e34be196334786c8d176827586a5/references/hig/lists-and-tables.md#content).

The composition is specific to this instrument. The shutter originates at the lens, the feet touch the dowel and the one minute before 09:00 connects to the counting exercise. We left out simulated operating system controls, decorative scroll effects on the rest of the journal and an auto-playing introduction. People can stop, reverse or skip at any point. Buttons, a text summary and still poses preserve the story without motion. This follows [motion.md › Best practices](https://github.com/dickwu/apple-design-skill/blob/1a49b2289d23e34be196334786c8d176827586a5/references/hig/motion.md#best-practices). Neither a notification request nor a call to Birdfy is part of the demonstration.

## Clock design review

### Summary

The earlier journal at [9f2c536](https://github.com/Frantisek111/Science-Fair-Birds/tree/9f2c536911f126ad3a3eb81960e3a7187c898000) was good at explaining the study. A flying blue tit inside a working clock made the time comparison memorable. The phone cover hid all the sections in a menu and the gallery introduced a blank photo area before visitors reached anything they could explore.

### Improvements

- **Navigation, high priority.** The header left the screen as soon as the visitor compared predictions. Keep all six destinations in reach and indicate the current one. These are links to sections in a single document, so use real anchors with history, an active state and a skip link. This is a web adaptation of [layout.md › Visual hierarchy](https://github.com/dickwu/apple-design-skill/blob/1a49b2289d23e34be196334786c8d176827586a5/references/hig/layout.md#visual-hierarchy), which recommends “Order content by relative importance.”
- **Reading, high priority.** The earlier pages forced a light appearance and used a second dark surface for every chart. Follow the device appearance for the paper, chart, grouped rows and forms. Keep a dark foreground behind light text on the illustrated cover. See [dark-mode.md › Best practices](https://github.com/dickwu/apple-design-skill/blob/1a49b2289d23e34be196334786c8d176827586a5/references/hig/dark-mode.md#best-practices) and [color.md › Inclusive color](https://github.com/dickwu/apple-design-skill/blob/1a49b2289d23e34be196334786c8d176827586a5/references/hig/color.md#inclusive-color).
- **Field guide, medium priority.** A student may know what an eye stripe is without knowing where to look for one. Let them reveal a marker on the illustration. The identifying clue always stays available in words. Keep the three examples clearly separated from actual camera files.

### What works

The sky belongs to the hour a visitor chooses. Let that light reach the woodland at the edge of the screen. The illustrated sun and moon have no relationship to measured sunrise, weather or the feeder location. Keep the visitor's choice, the student's 07:00 prediction and the actual hourly counts separate. Noon is a neutral starting position.

## Layout and signature

The prediction screen pairs a large question and a time choice with a blue tit about to land over an engraved valley. On a phone held upright the bird and clock sit between the question and the controls. Turn the phone sideways and the question and controls sit to the left of the bird.

```text
Regular width                                   Compact width
Daybreak  Six links  Present  EN CS            Daybreak  Present  EN CS
                                                Question
Question                Clock and bird          Clock and bird
Study in one sentence   Woodland and sky        Bird name and guide link
Time · Compare          Bird name and guide link  Time · Compare
                                                Six chapter links
```

The desktop toolbar keeps both columns available for the artwork and question. A permanent sidebar would reduce the space needed by the 24-hour scale. On compact widths a labelled bottom bar brings the six destinations within reach. Its links remain keyboard accessible. A single segmented language control replaces the slash separator. The controls use the site's own line icons and standard browser buttons, links, ranges, disclosure elements and dialogs. No SF Symbols or embedded system fonts are needed.

## Colour and typography

The palette is a project choice drawn from the green valley, the yellow bird and cool morning light. These are web colours, independent of Apple's native system colours. The [Apple Design Skill](DESIGN-TOOLS.md) supplied the naming convention, web spacing and radius suggestions. The site uses a 4 px rhythm with 10, 14 and 22 px radii and circular controls.

| Role | Light | Dark |
| --- | --- | --- |
| Page | `#f5f6f5` | `#0b1514` |
| Grouped content | `#ffffff` | `#14211f` |
| Inset fill | `#e6ece9` | `#223632` |
| Text | `#122c28` | `#f5f8f6` |
| Supporting text | `#455f59` | `#b6c8c3` |
| Action | `#12644c` | `#82e1be` |

Use local DM Sans for display and aligned numbers, a system stack for controls and a restrained Newsreader accent in the field guide. The web scale uses 1.0625rem for body text, 0.9375rem for subheads and 0.8125rem for small labels. These use the skill’s conversion of the mobile defaults in [typography.md › Specifications](https://github.com/dickwu/apple-design-skill/blob/1a49b2289d23e34be196334786c8d176827586a5/references/hig/typography.md#specifications). Larger headings are a journal design choice. Keep line heights relative to text size and reflow at larger sizes.

### Measured contrast

The Windows reviewer computed the following WCAG ratios to 1 from the final solid pairs using relative luminance. Each row lists the foreground, then the ratios over the three backgrounds in the order shown. The project's 4.5:1 target for every text size follows [web-build.md › Verify](https://github.com/dickwu/apple-design-skill/blob/1a49b2289d23e34be196334786c8d176827586a5/references/web-build.md#verify). It is stricter for large text than the minimum in [accessibility.md › Vision](https://github.com/dickwu/apple-design-skill/blob/1a49b2289d23e34be196334786c8d176827586a5/references/hig/accessibility.md#vision).

| Foreground | Page | Grouped content | Inset |
| --- | ---: | ---: | ---: |
| Light text colour #122c28 | 13.68 | 14.82 | 12.38 |
| Light secondary #455f59 | 6.39 | 6.92 | 5.78 |
| Light action #12644c | 6.56 | 7.11 | 5.94 |
| Light error #aa2e20 | 6.21 | 6.73 | 5.62 |
| Dark text colour #f5f8f6 | 17.36 | 15.50 | 11.96 |
| Dark secondary #b6c8c3 | 10.64 | 9.50 | 7.33 |
| Dark action #82e1be | 11.90 | 10.63 | 8.20 |
| Dark error #ff9d8e | 9.25 | 8.26 | 6.37 |

| Cover foreground | #061916 | #324844 | #112e29 |
| --- | ---: | ---: | ---: |
| #fbfcf8 | 17.59 | 9.50 | 14.09 |
| #dee9e2 | 14.55 | 7.86 | 11.65 |
| #ffd45e | 12.80 | 6.91 | 10.25 |

On the primary buttons #102520 reads at 11.34 on #ffd45e and 12.82 on #ffe492. White on #12644c and #122c28 reads at 7.11 and 14.82 respectively. The solid swatches cover 37 combinations. Text crossing variable artwork also needs a rendered check.

### What the phone check caught

At 320 × 640, the first layout put the comparison action behind the bottom navigation. At 320 × 568, the extra Czech line left even less room. On short phones the full interval and the compact **Compare** button share a row. Its longer accessible name still distinguishes a prediction from actual results. The touch area of the SVG rim extends inward as the available diameter shrinks.

At 844 × 390 the portrait layout left most of the bird below the navigation. The landscape layout reserves space for the heading, navigation and species link before sizing the dial. Each chapter icon sits beside its label to leave more room for the bird. At 568 × 320 check the interval between the arrows as well as the small dial numbers. All six destinations and the two hour buttons keep at least 44 px of height.

On small screens, follow a prediction all the way to the example. Choose 23:00 and compare it with 07:00. Before following the exercise link, the visitor should see whether any full days have been recorded and see both intervals. Open the example and look for the three clips and 09:01 switch above the navigation. Putting the longer explanation first used to hide the very thing the visitor asked to see.

Each bar occupies one of 24 equal hours. Centre each clock label on the boundary where that hour begins. The tick at 24 marks the right edge of the final interval, so a 23:00 pick falls just before it. Use the same boundaries in the journal and the class presentation.

Inspect the picture behind individual clock numbers. A long tick crossed the edge of 04 in the Czech view even though all solid pairs passed. Shorter ticks leave room for enlarged numbers. The bright morning landscape also reached 4.48 to 1 under part of 08. The compact dial now extends the shaded area beneath the inner edge of the numerals. Check again if the artwork, type, SVG radius or phone crop changes.

The Feeder link adds a sixth destination. On a 480 × 320 screen, the upright clock was 24 pixels taller than the gap between the bars. The wide arrangement now starts at 448 pixels on short screens. A caption link with a negative margin took taps intended for noon, so the link begins below the entire dial. Check both the marker and the background at this size. Also inspect widths of 545 and 559 pixels, where the original portrait and landscape rules left a gap. With the new dial size, check the woodland behind the caption at 568 × 320 and the inside edge of 04 at 844 × 390.

## Interaction

- Use a 44 by 44 CSS pixel target for each action at the default size, adapting [buttons.md › Best practices](https://github.com/dickwu/apple-design-skill/blob/1a49b2289d23e34be196334786c8d176827586a5/references/hig/buttons.md#best-practices) to the web. Keep an alternative to dragging and a visible focus indication. The clock accepts taps on the rim while the centre permits normal scrolling. The previous and next hour buttons and the keyboard operate the same range.
- On the clock, the coordinated change in the sky and woodland follows the selected hour. With reduced motion it is immediate. Navigation is the only layer that can use backdrop blur. Use solid material with reduced transparency or increased contrast. See [motion.md › Best practices](https://github.com/dickwu/apple-design-skill/blob/1a49b2289d23e34be196334786c8d176827586a5/references/hig/motion.md#best-practices) and [materials.md › Liquid Glass](https://github.com/dickwu/apple-design-skill/blob/1a49b2289d23e34be196334786c8d176827586a5/references/hig/materials.md#liquid-glass).
- The two time scales become an hourly chart when a complete day is available. The readout, actual table headings and tied peaks need to be understandable without colour. The visitor can inspect a different hour without changing any record. See [charting-data.md › Designing effective charts](https://github.com/dickwu/apple-design-skill/blob/1a49b2289d23e34be196334786c8d176827586a5/references/hig/charting-data.md#designing-effective-charts).
- The extra clip at 09:01 is an isolated example. The report always prints the three-clip baseline. Keep raw times and private media in the local tab. The [study guide](STUDY.md) gives the full rules. See the [artwork and type credits](docs/assets/credits.md) for illustration provenance.

## Presenting to a room

The website serves two situations. A visitor can take their time with the clock, method and tables. A student at the front of a classroom needs one question at a time and control over when to reveal the answer. **Present** opens a full-window browser dialog with four scenes. The cover and report stay in place behind it. The top close button, Escape and the final checkmark end the presentation. If the class has voted, the student can cancel the request to clear the votes. This adapts [modality.md › Best practices](https://github.com/dickwu/apple-design-skill/blob/1a49b2289d23e34be196334786c8d176827586a5/references/hig/modality.md#best-practices).

On a projector, keep the question on the left. The robin, woodpecker and blue tit face the text. On a phone held upright, place the portrait above the question. Use the existing locally stored pictures with a translated description for each bird. Each reveal waits for a tap or keypress and remains readable with motion turned off.

The bottom control shows four labelled stops at regular widths. Short screens and compact widths use the same four targets with accessible names and a mark for the current stop. The hour picker pairs a native range with a large interval and two buttons. Each tick samples the existing cover palette. See [page-controls.md › Best practices](https://github.com/dickwu/apple-design-skill/blob/1a49b2289d23e34be196334786c8d176827586a5/references/hig/page-controls.md#best-practices) and [sliders.md › Best practices](https://github.com/dickwu/apple-design-skill/blob/1a49b2289d23e34be196334786c8d176827586a5/references/hig/sliders.md#best-practices).

The counting example uses one gold line per visit. Answering reveals a line from 08:59 through 09:00 and another at 09:02. The empty minute in between gets a label. In the journal, adding the missing clip extends the first line through all four minutes. The labels and explanation update immediately. Reduced motion keeps the same endpoints, and printing returns to the original three clips.

Show predictions and observations in different scenes. Give each chart its unit and let the presenter read each of the 24 hours. An empty poll has no favourite. A missing study has no result. A verified quiet day still contributes to the denominator. Selecting a measured hour reveals how often it led on individual days, including ties. The chart for a private log requires an explicit reveal each time the presentation opens. The [presentation script](STUDY.md#presentation) gives the student a short version to practise.

An edit can change the answer. For example, moving a clip from 00:02 to 00:01 can join two visits across midnight. Keep the corrected times in the editor and withdraw the previous numbers from the dial, report, downloads, printout and last scene. Tell the student how to confirm the days and calculate again. The private text file remains available throughout.
