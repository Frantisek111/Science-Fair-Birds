# Design tools for Daybreak authors

Start with the [field journal brief](DESIGN.md) and the [desktop](preview.jpg) and [mobile](mobile-preview.jpg) covers. Choose the Codex skill that fits the question you want to answer. Each skill name links to the exact Git revision used for this project.

| Skill and source | What to ask |
| --- | --- |
| [Apple Design Skill · `apple-design`](https://github.com/dickwu/apple-design-skill/tree/1a49b2289d23e34be196334786c8d176827586a5) | How can the clock tell a story across screen sizes? Check contrast, press states, touch and keyboard use, dark appearance and the clarity of each action. |
| [Taste Skill 2.6 · `design-taste-frontend`](https://github.com/Leonxlnx/taste-skill/tree/033b4aa63209158a6a8dd90c8a20bc2e782efbca/skills/taste-skill) | How can the blue tit and 24-hour dial invite a visitor to pick an hour on both a phone and a wide screen? |
| [Impeccable 4.13.22 · `impeccable`](https://github.com/pbakaus/impeccable/tree/5b8a57f563a217cdae9328ffe7adaae972be7b5c/.agents/skills/impeccable) | Can a visitor find the next action and distinguish their prediction from the recorded results? |
| [Unslop · `unslop`](https://github.com/heydamir/unslop/tree/86c7e48a902b3ebab404a79489efdf16ae068773/skills/unslop) | Which repeated labels, decorations or gaps distract from the study? |
| [UI UX Pro Max · `ui-ux-pro-max`](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/tree/336a501bafa5d34c3d91f39b45d35636d410252b/.claude/skills/ui-ux-pro-max) | Are the hour controls usable by touch and keyboard? Do chart labels and units fit in English and Czech? |

## Review a change

Give Codex one specific question and the relevant screenshots. For example, ask it to check whether the dial looks interactive before a visitor touches it. Keep the four study sections, the student's 07:00 prediction and the distinction between illustrations and feeder evidence.

The Apple Design Skill was read directly at the linked Git revision for the redesign. Its web and accessibility guidance informed the review, tokens and checks in [DESIGN.md](DESIGN.md). The other four skills are installed locally in Codex on Windows.

Use the written guidance locally. Keep the skills outside the repository and leave package installers, optional launchers and hooks disabled. The exhibit runs offline without these tools. Use the [practice example](STUDY.md#collect-evidence-from-birdfy) for reviews and keep original logs and camera files private.
