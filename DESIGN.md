# Daybreak

## Field journal

- A visitor to the science fair picks an hour and compares it with a student's prediction for one Birdfy feeder.
- The journal should feel curious, precise and personal.
- A dark pine cover opens onto warm paper with ink rules, like a naturalist's illustrated notes.
- A blue tit flies above a changing woodland sky inside the 24-hour dial. The next spread compares the selected hour with a prediction or real recorded counts.
- A gold mark on the time scale follows the visitor's choice. It never writes to the study.

## Reading order and composition

The visitor should be able to answer one question on the first screen. Which hour will be busiest at this feeder? Place the bird, the scale and the changing light in a single instrument. Make it clear that the rim can be tapped or dragged. The neighbouring arrows must support the same choices.

```text
Wide cover                              Phone cover
Daybreak      study links    EN CS      Daybreak       EN CS menu
                                        Question
Title           clock face              Illustrated clock
Question        illustrated woodland    Choose an hour
Choose an hour  and blue tit            Compare predictions
Compare         species and credit
```

The previous dial was easy to mistake for decoration and all times looked much the same. The new clock uses a whole interval on its rim and a different sky for each hour. The colours describe an illustrated day. Never imply a weather reading or a calculated sunrise. Keep estimates separate from evidence even when a visitor's choice matches a recorded peak.

Use a dark pine cover (#102b26), warm ivory type (#fbf7e9), a golden hour marker (#f4c656), paper (#f6f3e8) and ink (#183931). Let the sky and plumage bring their own colours. Give the main question room in Newsreader and set numeric labels in DM Sans with aligned figures. The outer ring, two parallel time scales and the minute example share a measuring scale, with a specific unit in each case.

## Teaching through the controls

A visitor can compare two predicted hours on the same pair of 24-hour scales, then change the time and try again. Once the student adds a verified day, the comparison opens the hourly chart. Stated units and the detailed tables remain necessary even when the picture is clear.

The counting exercise demonstrates how changing one minute changes the number of visits. The worked example has its own local input to the same counting function used by the log. It cannot append to the log, change a reported number or become a public record. The paper report always shows the original three-clip example. The field guide names a visual feature to look for on each illustrated bird, apart from the real camera gallery.

## Exhibit details

The original opening photograph, tracked labels and wide pill took up a screen before anyone could interact with the study. A second question repeated the first. The clock below it used a separate slider and gave visitors no feedback about their guess. The portraits looked like camera stills, so the cover and the real gallery needed a clearer boundary.

1. **Spacing**. One shared inset aligns the masthead, title, pages and footer. Controls and plate captions use a four-pixel spacing scale. Interactive targets start at 44 pixels.
2. **Colour**. The dark cover and ink use pine green. Paper and type lean warm. One gold accent links the selected time to the printed scale. Data bars retain the accent for peak hours.
3. **Icons**. The existing bird mark stays. Small arrows and tools share the same 18-pixel line style. Language buttons get a clear text selection.
4. **Copy**. A short title and the student's question lead straight to a prediction. The result area distinguishes a guess, an empty study, a verified quiet day and an actual peak.
5. **Type**. Local Newsreader carries the titles. DM Sans supports Czech diacritics and lines up times with tabular figures. Ordinary sentence case keeps the page close to a notebook.
6. **Layout**. On a wide screen the prediction sits to the left of the illustrated dial. On a phone the dial sits between the question and its controls. The paper spread explains the study and doubles as its printable report.
7. **Details**. Visitors can drag the dial, tap an hour or use keyboard controls. An interactive three-clip example shows how one empty minute separates two visits. The example stays out of the results.
8. **Visuals**. A hand-coloured engraving style connects the bird and the clock. The three earlier portraits are now a labelled field guide. Real files have their own captions, previews and clearing controls. See [the prompts and type credits](docs/assets/credits.md).
9. **Motion**. The clock tracks a pointer directly. Only deliberate actions change a time, illustration or section. Reduced motion disables smooth scrolling and transitions. A film control appears when an approved film and its caption tracks exist.

Use native controls and local assets. The exhibit must work from disk without scripts from a third party, a network connection or uploaded visitor data. The example diagram, visitor's selected time and illustrations have no role in calculating a single visit.

## Design references

[Anthropic’s frontend-design skill](https://github.com/anthropics/skills/tree/719bc4d770751e89b8937629f83a2f87bcdef070/skills/frontend-design) informed the visual hierarchy and the choice to lead with one bird and a research question. [Vercel’s web-design-guidelines skill](https://github.com/vercel-labs/agent-skills/tree/18e8440f8e9eebe072fe1617bf19af957e942a97/skills/web-design-guidelines) informed the keyboard, focus, form, responsive and reduced-motion review. Both are authoring references. The exhibit loads neither tool.

The [author guide](DESIGN-TOOLS.md) identifies four Codex skills used to refine the journal. They add no runtime scripts or tracking to the site.

| Skill | Use in this project |
| --- | --- |
| [Taste Skill](https://github.com/Leonxlnx/taste-skill/tree/033b4aa63209158a6a8dd90c8a20bc2e782efbca/skills/taste-skill) | Keep the illustrated instrument central, put the action where it can be seen and recompose the screen for a phone. |
| [Unslop by Damir Sokolovsky](https://github.com/heydamir/unslop/tree/86c7e48a902b3ebab404a79489efdf16ae068773/skills/unslop) | Audit the opening composition, copy, rhythm and use of illustrations. |
| [Impeccable](https://github.com/pbakaus/impeccable/tree/5b8a57f563a217cdae9328ffe7adaae972be7b5c/.agents/skills/impeccable) | Check what a visitor notices first, what they can do and which elements compete for attention. |
| [UI UX Pro Max](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/tree/336a501bafa5d34c3d91f39b45d35636d410252b/.claude/skills/ui-ux-pro-max) | Review time-series graphics, touch targets, type and colour accessibility. |
