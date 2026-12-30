# Camera studies for the landing

Keep one direction of travel. The beak moves right across the screen. The viewer first sees the takeoff in three-quarter view and the next stroke in profile. The low camera finds the opening toes. The higher angle looks down the rail and separates the three forward claws on each foot. Return to the side of the bird as the shoulder settles and the eye takes focus.

## Contact sheet

The ranges below include both endpoints. All cameras use a 36 mm horizontal gate at 2.39∶1. The focal lengths stay fixed. Width changes by moving the camera. The move is evaluated on the same absolute picture numbers as the [actor](BIRD.md), [snow](IMPACT.md), [sound](SOUND-W01.md) and [words](LETTERING.md).

| Pictures | Kind | Angle | Lens | Focus | First still | Inspect |
|---|---|---|---|---|---|---|
| 480–537 | flight | release | 98 mm ƒ/12 | Near eye | 489 | Enough height for the wings as the feet clear the stem. The twig should fall behind the fan. |
| 538–608 | flight | pass | 128 mm ƒ/11 | Near eye | 574 | Flight proceeds from left to right with clear air in front of the beak. Check both wing extremes. |
| 609–667 | feet | reach | 100 mm ƒ/18 | Front of near pad | 640 | Distinguish real claw tips from their shadows and watch the rail enter. |
| 668–692 | feet | grasp | 100 mm ƒ/22 | Pad to forward digits | 683 | Confirm both contacts, contact shadow, small grains lifting, all talon tips in frame and the direction of the bamboo grain. Compare 689 with the [W03 toes](BIRD-W03.md). |
| 693–719 | flight | rest | 132 mm ƒ/14 | Foot to cheek | 701 | The narrowing field follows the collapsing span. Check the edge of each feather group against the wood, with room for the last eye turn at 719. |

Pictures 480–719 provide 240 frames at 24 fps. Each camera keeps its own handles to either side. A shutter centred on the last picture of a shot must see the continuation of that action from the same lens. Never interpolate all five camera transforms as a single track across the cuts. The independently keyed views use one copy of the action clock. Seven approach sound accents follow the [actual wrist](SOUND.md). The contact response affects only the lens aim and the moving frost. It leaves the bird and rail coordinates untouched.

## One picture at a time

Use the Windows variables from [STAGE.md](STAGE.md) in a clean checkout. Each invocation needs a fresh output directory. With no `--angle`, the established controls for comparison stay available. With an angle set, the default frame is the first inspection still in the table. The `--frame` override must be within its interval. Keep the integrated environment on the separate build and development processes described in the stage guide.

```powershell
& $blender @base --kind feet --angle grasp --component grip --light neutral --out Tests/Grasp01 --width 1920 --samples 20
if ($LASTEXITCODE) {throw 'Inspect the first grip before continuing'}
& $blender @base --kind flight --angle pass --frame 574 --component bird --light neutral --words --out Tests/Pass01 --width 1920 --samples 20
```

The second command is a private title study. Keep the Blender file, PNG, words and any local sheet on the owner's computer. A separate clean exposure with the same optics can be used to compare the wing or toe detail.

## Read the negative space

The Windows timing map gives the first two changes of phrase in this excerpt at 538 and 567. The first page in the sequence has already begun before 480. Pictures 518–537 have no words. The short page from 601 through 620 crosses the cut at 609. Look for an uninterrupted reveal and similar weight on either side. The rail appears in the second quiet interval at 621–667. Keep the next two entrances at 668 and 693. The second page continues after the end of the proposed excerpt.

The layout is three-dimensional. The plane sits 12 mm behind focus for the diagonal grip, 16 mm for the lower view and 80–216 mm in the wide shots. Aperture, angle and the measured foreground determine readability. Check the actual projected bounds and the cap hits saved to the private study receipt. Look at the image as well. A small crossing on a stroke can work while the same area hidden at a word boundary may lose the line.

These are unvalidated camera proposals. A technical pass on the stills does not establish a successful cut. Inspect the six required photographic subjects before producing any moving proof.
