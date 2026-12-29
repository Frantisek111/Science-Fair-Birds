# Daybreak screening room

Start with **Robin** or **Robin-Phone**. At frame **56** the feeder lens glints as the bird flies past. Watch the wing open at **66–76**, the toes touch at **84** and the eye stay in place as the shot cuts to the phone at **112**. Add one to each frame in Blender.

| View | What you see | Sound |
|---|---|---|
| **Birds-Wide** | Eurasian robin above the earlier blue tit | Robin |
| **Birds-Phone** | Eurasian robin on the left and blue tit on the right | Robin |
| **Compare-Wide** or **Compare-Phone** | Impact and Matchcut above Ink and Capture | Impact |

Each pairing uses the same eight-second edit and keeps the full camera frame. In the four-film grids the first three birds land during the glint in Capture. The ten individual views play their own mixes.

Try a first pass muted, then listen at normal speed. Open a single cut to inspect the wings and the edges of the frame. For feedback, give the study, format, frame and what you want to keep or change. For example, “Matchcut, phone, frame 56. Keep the wing angle and let the seeds hang in the air a moment longer.”

## Local setup for the editor

Use the isolated [EveryInc project](https://github.com/EveryInc/product-launch-video/tree/68660ae0cbbeb2b942addff4c9b2ca6bbefc5721) with its lockfile and installed npm dependencies on the Windows PC. Its original entry stays available. This separate entry uses the bundled Remotion video component. The Blender renders already contain all camera movement. Studio plays the finished previews on the same timeline.

Use a media directory containing just the ten local preview movies. Keep the original song, captions, model, textures, project files and any other private data elsewhere.

| Study | Widescreen | Portrait |
|---|---|---|
| A | `impact.mp4` | `impact-portrait.mp4` |
| B | `matchcut.mp4` | `matchcut-portrait.mp4` |
| C | `ink.mp4` | `ink-portrait.mp4` |
| D | `capture.mp4` | `capture-portrait.mp4` |
| Robin | `robin.mp4` | `robin-portrait.mp4` |

Stop the earlier Studio process with Ctrl+C. Start PowerShell in the EveryInc clone. Point `$source` to this directory in the film checkout and `$movies` to the ten-file directory. Keep the original starter and the earlier `Daybreak.tsx` entry for the blue tit studies.

```powershell
$source = Read-Host 'Directory containing Daybreak.tsx and loopback.cjs'
$movies = Read-Host 'Directory containing the ten local previews'
$entry = 'src/DaybreakRobin.tsx'
$template = Join-Path $source 'Daybreak.tsx'
if (-not (Test-Path -LiteralPath $entry)) {
    Copy-Item -LiteralPath $template -Destination $entry -ErrorAction Stop
} elseif ((Get-FileHash -LiteralPath $entry).Hash -ne (Get-FileHash -LiteralPath $template).Hash) {
    throw 'Keep the edited entry and choose a new file name for this version'
}
node node_modules/typescript/bin/tsc --noEmit
if ($LASTEXITCODE) { throw 'Check the TypeScript output before launching the viewer' }
node --require (Join-Path $source 'loopback.cjs') node_modules/@remotion/cli/remotion-cli.js studio $entry --ipv4 --disable-git-source --public-dir="$movies" --no-open
```

Open the printed port at `127.0.0.1` on the same PC. Stop Studio with Ctrl+C after review. The preload limits this process to the loopback interface. The [pinned renderer](https://github.com/remotion-dev/remotion/blob/v4.0.448/packages/renderer/src/port-config.ts) otherwise selects a wildcard interface with `--ipv4`. Check the bind again after upgrading. The [Studio CLI](https://www.remotion.dev/docs/cli/studio) accepts a separate public directory so the preview files can stay outside the source checkout.
