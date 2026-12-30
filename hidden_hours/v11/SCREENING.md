# The private landing cut

The ten-second study follows a great tit from the branch to the feeder. It uses [five independent cameras](ANGLES.md), [the checked song and effects](SOUND-W01.md) and the [supplied vocal timings](LETTERING.md). The editor and MP4 both use the same rendered pictures. Review all six representative stills before making the [moving exposures](TAKES.md). A successful technical check still requires a viewing.

## Reading the timeline

A file number is an absolute picture in the 120-second edit. The short Blender timeline starts at 1. Its frame number equals the file number minus 479.

| Camera | Files | Editor frames | Watch |
|---|---|---|---|
| Release | 480–537 | 1–58 | Both feet leave the willow at frame 10. |
| Pass | 538–608 | 59–129 | The wing covers portions of the letters while the eye stays clear. |
| Reach | 609–667 | 130–188 | The previous phrase continues across the cut, then clears. The toes stretch toward the rail. |
| Grasp | 668–692 | 189–213 | Near pad at 203, far pad at 205. Check the frost and two contact sounds together. |
| Rest | 693–719 | 214–240 | The feather edges settle. The eye comes into focus. |

## Assemble on Windows

Use the original film root and Blender variables from [the still guide](STAGE.md) in the same clean checkout. Use a fresh output name under the private Tests folder. Run this as the only job on the workstation, with the same resource guard as the exposures.

```powershell
$cut = (Resolve-Path 'hidden_hours\v11\screening.py').Path
$version = 'Tests/Landing01'
$options = @('--background','--factory-startup','--disable-autoexec',
             '--python-exit-code','1','--python',$cut,'--','--home',$homeFilm,
             '--audio','GreatTit01','--input',"$version/Exposure",'--out',"$version/Review")
& $blender @options
if ($LASTEXITCODE) {throw 'Inspect the private assembly log'}
$folder = Join-Path $homeFilm "Film/V11/$version/Review"
Get-Content (Join-Path $folder 'screening.json') -Raw | ConvertFrom-Json
```

Open **The Hidden Hours - Landing.mp4** for playback and **The Hidden Hours - Landing.blend** for editing. Keep the sequence beside the original Exposure and Build directories. The two audio strips are packed. The image strips point to the 240 RGB16 plates by relative path. The source index in Blender’s Text Editor links each strip to its camera project. Change the lettering and character animation in the camera files. Save any changes as a new version and keep the original receipts with their original pictures.

## What to check

* The editor marks each camera, vocal page, pause, lift and footfall. A page already in motion at the start keeps its original age. Check both sides of the cut from 608 to 609.
* The two stems cover stereo samples 960,000 through 1,439,999 of the verified 48 kHz edit. The first and last 480 samples have a 10 ms taper to avoid clicks. Both contacts remain at the recorded gain, 404,000 and 408,000 samples into the excerpt. The MP4 uses the corresponding screening mix once. Keep the two separate editor tracks at unity.
* The display transform is already in the plates. The editor uses Standard over sRGB. The MP4 keeps the sRGB transfer and uses a limited-range BT.709 matrix, H.264 CRF 14, 24 fps and 320 kb/s AAC. There is no second contrast pass or added grain in this comparison.
* A finished `screening.json` records output hashes and the reopened editor and movie checks. The editor must retain all relative paths, strip boundaries, packed WAV bytes and markers. The script compares a fresh stereo mixdown and a picture on each side of every cut, plus lift and the two contacts. The MP4 check decodes all 240 pictures, verifies every timestamp and compares reduced RGB versions with the sources. The seven audio measurements include both ends and the contact interval. The reported AAC peak is a decoded sample peak.
* View the entire cut at normal speed and step through the frames with the largest differences. Check wing direction, the claws, clipping, snow, flicker, lyric placement, depth cues and the sound at both feet. Check `dark` and `repeated` in context. A reduction can miss a tiny feather or letter edge. Keep the files on the private PC.

If a run stops, keep the partial folder for diagnosis. A folder without a successful receipt is unverified. Resume missing plates with the exposure guide. For a fresh assembly use a different Review directory. No part of this script starts a full-film render.
