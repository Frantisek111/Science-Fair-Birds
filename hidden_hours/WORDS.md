# Check the saved vocal lettering

Use the [two-minute map](SCORE.md) and its 17 fresh [camera projects](CAMERAS.md). This check compares the actual editable text in each saved scene with the owner's local timing file. It works independently of the movie, player, timeline markers for the lines and any previous inspection report.

## Private Windows run

Run once in the isolated checkout after the last camera is saved. Set `$blender` to Blender 5.1.2 and `$shots` to the absolute path of this version's private Shots folder. Keep the console private. Blender may print local filenames as it opens projects. The checker prints only fixed labels, counts and positions. It does not save projects, create a report, render pictures or read the audio.

```powershell
$private = Join-Path $env:USERPROFILE 'Videos\The Hidden Hours\Private'
$map = Join-Path $private 'MapV2\edit.json'
$lines = Join-Path $private 'OwnerV1\Timing.lrc'
$flags = @('--background','--factory-startup','--disable-autoexec','--python-exit-code','1')
& $blender @flags --python hidden_hours/check_words.py -- --map $map --lines $lines --shots $shots
if ($LASTEXITCODE) {throw 'Inspect the last HH_WORDS check and numeric positions'}
```

## What should agree

The checker matches the raw source hash, 30 ordered lines and 194 tokens. It preserves Unicode spelling, punctuation and case. A wrap inside a 3D text object may replace a space. For each supplied onset it compares the first global picture times 2,000 plus the 800-sample trim with the original milliseconds times 48. A half-picture permits at most 1,000 samples of error. The companion `words.json` already uses edit time. Applying the trim to it again would move the lettering.

Every page must end on the planned boundary or give way to the next page of its line. The line holds include the six MapV2 exceptions in [score.py](score.py). An internal cut or a change of project can split one page into several objects. For example, the last frame of 04 and first frame of 05 can carry the same page. Each piece must have the complete expected tokens and keep the original global fade. The source count includes the page only once.

The checker visits all 2,880 integer pictures, including every rest. It checks both hide flags, the camera and collection visibility, the active material, the external font and the projected ink behind the focal plane. Review foreground crossings, contrast, blur and readability in the actual pictures using [the inspection guide](CAMERAS.md). The source fixes line starts. Changes inside a line and vocal ends remain editorial estimates.

## Reading the console

Require exit code zero **and** the final `HH_WORDS verified 17` line. The final active and rest counts must add to 2,880. Camera numbers are one-based in [board order](PRODUCTION.md). The six parts of 10 are cameras 10 through 15. Camera starts and global picture positions count from zero.

On failure, the last camera line identifies the project. A page check gives a line and page number, a window or body check gives local inclusive Blender frames, and a frame check ends with the local Blender frame and global picture position. A `structure` number identifies the line of [check_words.py](check_words.py) where an unexpected error surfaced. Keep any repair in a new private revision. Share only the numeric diagnosis.
