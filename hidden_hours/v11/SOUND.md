# Wing sound against the moving great tit

The local [landing comparison](CONTACT.md) already contains the owner's song, two pad contacts and rail resonance at the requested stronger setting. Keep its three original PCM files together in the private `Film/V11/Audio/Impact06/Plus06` folder. This study changes only the original wing air, which previously followed the archived bird. It never requests music from a service and never starts a video render.

## Windows comparison

Use the verified private desktop project and the [Blender setup](STAGE.md) with the same FFmpeg executable on the process path as for the original audio. Run from the checkout using a fresh name.

```powershell
& $blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python hidden_hours/v11/wing_audio.py -- --home $homeFilm --name GreatTit01
if ($LASTEXITCODE) {throw 'Inspect the timing or source guard before using the study'}
```

Look in `Film/V11/Audio/GreatTit01` for the unchanged recording stem, adjusted effects, adjusted screening mix and `timing.json`. Check the peaks after encoding and listen to the transition twice, first with just the effects and then in the mix. In the editable sequence either play both individual stems or the combined mix. All three are private. Keep personal paths, the recording and any mix out of source control.

## The physical cue

[Motion](motion.py) advances the body clock continuously during the slowdown. For each downstroke [wing_audio.py](wing_audio.py) evaluates the two [outer hand joints](wing.py) relative to their shoulders and locates peak downward speed to a fraction of a picture. The average of both sides keeps the slight wing asymmetry. The audible crest of each original filtered air pulse follows that point. The last approach stroke continues behind the macro shot, after the camera cut at 609. The departing bird's air dies away as it recedes.

The renderer subtracts the old procedural wing effect and adds the new one at the measured common gain. It checks all differences against the union of the old and new air windows. It checks that neither set of wings overlaps the two-foot contact interval. The input effects in those windows must match the earlier nonmusical sound design to within three PCM24 quantization steps. Any other change to the original files, camera clock, mix ceiling, unchanged samples or strong contact fails the study.

Absolute time is zero-based throughout. The ten-second interval 480 through 719 would use 48 kHz edit samples [960000, 1440000). The first pad at 682 is at local picture 202, sample 404000. The far pad follows 4000 samples later. The source trim of 800 samples is already part of the private stems. Keep those stems at normal speed and apply any new fade only at the two exposed edges of a screening excerpt.
