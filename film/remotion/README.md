# Daybreak screening room

Open **Compare-Phone** for four vertical films or **Compare-Wide** for four widescreen films. Impact and Matchcut occupy the top row, with Ink and Capture below. Scrub to frame **56** to compare the first three landings against the instant the camera catches the fourth bird in midair. That is frame **57** in Blender. Capture slows to 16% speed before contact at offset **84**. Only Impact supplies sound during a comparison. All eight individual compositions play their own mixes.

Try a first pass muted, then listen at normal speed. Open a single cut to inspect the wings and the edges of the frame. For feedback, give the study, format, frame and what you want to keep or change. For example, “Matchcut, phone, frame 56. Keep the wing angle and let the seeds hang in the air a moment longer.”

## Local setup for the editor

Use the isolated [EveryInc project](https://github.com/EveryInc/product-launch-video/tree/68660ae0cbbeb2b942addff4c9b2ca6bbefc5721) with its lockfile and installed npm dependencies on the Windows PC. Its original entry stays available. This separate entry uses the bundled Remotion video component. The Blender renders already contain all camera movement. Studio plays the finished previews on the same timeline.

Use a media directory containing just the eight local preview movies. Keep the original song, project files and any private data elsewhere.

| Study | Widescreen | Portrait |
|---|---|---|
| A | `impact.mp4` | `impact-portrait.mp4` |
| B | `matchcut.mp4` | `matchcut-portrait.mp4` |
| C | `ink.mp4` | `ink-portrait.mp4` |
| D | `capture.mp4` | `capture-portrait.mp4` |

Start PowerShell in the EveryInc clone. Point `$source` to this directory in the film checkout and `$movies` to the eight-file directory. Copy the separate entry once. Preserve any edits to a previous copy.

```powershell
$source = Read-Host 'Directory containing Daybreak.tsx and loopback.cjs'
$movies = Read-Host 'Directory containing the eight local previews'
if (-not (Test-Path -LiteralPath 'src/Daybreak.tsx')) {
    Copy-Item -LiteralPath (Join-Path $source 'Daybreak.tsx') -Destination 'src/Daybreak.tsx'
}
node --require (Join-Path $source 'loopback.cjs') node_modules/@remotion/cli/remotion-cli.js studio src/Daybreak.tsx --ipv4 --disable-git-source --public-dir="$movies" --no-open
```

Open the printed port at `127.0.0.1` on the same PC. Stop Studio with Ctrl+C after review. The preload limits this process to the loopback interface. The [pinned renderer](https://github.com/remotion-dev/remotion/blob/v4.0.448/packages/renderer/src/port-config.ts) otherwise selects a wildcard interface with `--ipv4`. Check the bind again after upgrading. The [Studio CLI](https://www.remotion.dev/docs/cli/studio) accepts a separate public directory so the preview files can stay outside the source checkout.
