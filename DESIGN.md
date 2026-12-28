# Daybreak

## Field journal

- A visitor to the science fair picks an hour and compares it with a student's prediction for one Birdfy feeder.
- The journal should feel curious, precise and personal.
- A dark pine cover opens onto warm paper with ink rules, like a naturalist's illustrated notes.
- A blue tit spreads its wings inside a working 24-hour dial. The next spread compares two predictions, or a prediction and recorded counts.
- A gold mark on the time scale follows the visitor's choice. It never writes to the study.

## What changed in the exhibit

The original opening photograph, tracked labels and wide pill took up a screen before anyone could interact with the study. A second question repeated the first. The clock below it used a separate slider and gave visitors no feedback about their guess. The portraits looked like camera stills, so the cover and the real gallery needed a clearer boundary.

1. **Spacing**. One shared inset aligns the masthead, title, pages and footer. Controls and plate captions use a four-pixel spacing scale. Interactive targets start at 44 pixels.
2. **Colour**. The dark cover and ink use pine green. Paper and type lean warm. One gold accent links the selected time to the printed scale. Data bars retain the accent for peak hours.
3. **Icons**. The existing bird mark stays. Small arrows and tools share the same 18-pixel line style. Language buttons get a clear text selection.
4. **Copy**. A short title and the student's question lead straight to a prediction. The result area distinguishes a guess, an empty study, a verified quiet day and an actual peak.
5. **Type**. Local Newsreader carries the titles. DM Sans supports Czech diacritics and lines up times with tabular figures. Ordinary sentence case keeps the page close to a notebook.
6. **Layout**. On a wide screen the prediction sits to the left of the illustrated dial. On a phone the dial sits between the question and its controls. The paper spread explains the study and doubles as its printable report.
7. **Details**. Visitors can drag the dial, tap an hour or use keyboard controls. A three-clip example shows how an empty minute separates two visits. The example stays out of the results.
8. **Visuals**. A hand-coloured engraving style connects the bird and the clock. The three earlier portraits are now a labelled field guide. Real files have their own captions, previews and clearing controls. See [the prompts and type credits](docs/assets/credits.md).
9. **Motion**. The clock tracks a pointer directly. Only deliberate actions change a time, illustration or section. Reduced motion disables smooth scrolling and transitions. A film control appears when an approved film and its caption tracks exist.

Use native controls and local assets. The exhibit must work from disk without scripts from a third party, a network connection or uploaded visitor data. The example diagram, visitor's selected time and illustrations have no role in calculating a single visit.

## Design references

[Anthropic’s frontend-design skill](https://github.com/anthropics/skills/tree/719bc4d770751e89b8937629f83a2f87bcdef070/skills/frontend-design) informed the visual hierarchy and the choice to lead with one bird and a research question. [Vercel’s web-design-guidelines skill](https://github.com/vercel-labs/agent-skills/tree/18e8440f8e9eebe072fe1617bf19af957e942a97/skills/web-design-guidelines) informed the keyboard, focus, form, responsive and reduced-motion review. Both are authoring references. The exhibit loads neither tool.

The second design review draws on three additional tools. These skills live in the author's Codex installation. They add no runtime scripts or tracking to the site.

| Skill | Use in this project |
| --- | --- |
| [Unslop by Damir Sokolovsky](https://github.com/heydamir/unslop/tree/86c7e48a902b3ebab404a79489efdf16ae068773/skills/unslop) | Audit the opening composition, copy, rhythm and use of illustrations. |
| [Impeccable](https://github.com/pbakaus/impeccable/tree/5b8a57f563a217cdae9328ffe7adaae972be7b5c/.agents/skills/impeccable) | Check what a visitor notices first, what they can do and which elements compete for attention. |
| [UI UX Pro Max](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/tree/336a501bafa5d34c3d91f39b45d35636d410252b/.claude/skills/ui-ux-pro-max) | Review time-series graphics, touch targets, type and colour accessibility. |
