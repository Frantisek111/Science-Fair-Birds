# Turned bamboo through the 100 mm lens

The [installed feeder](https://cdn.shopify.com/s/files/1/0782/9346/7416/files/Feeder_Bamboo5.6_480x480.jpg?v=1697612277)
has one pale round perch. Its diameter spans about 17 pixels in the
[oblique view](https://www.birdfy.com/cdn/shop/files/nest_3.png?v=1753254737&width=720).
Use those views for colour and proportions. They cannot resolve individual fibres.
In [W03 at 683](review/bird-w03-683.jpg) the near pad casts a thin shadow on a
wide creamy band. [The sharp reverse at 689](review/bird-w03-toes.jpg) resolves
the frost, yet the exposed wood between the feet still looks smooth.

## What stays registered

The [intake](WINTER-INTAKE.md) found the long grain along U on the one-metre
[Bamboo Veneer](https://polyhaven.com/a/bamboo_veneer) sheet. On **Landing rail**
that follows local Y. The 8K colour image supplies about 98 samples over a
12 mm strip, the 4K roughness and OpenGL normal about 49 each. At a 2048
ceiling all three give about 25. For comparison the side camera near 183 mm
from its aim resolves about 29 pixels per millimetre at that plane and 1920
pixels across. The sharp reverse resolves about 25. Foreshortening and focus
reduce usable resolution on the curved surface.

In [bamboo.py](bamboo.py) **Bamboo | Turned grip** keeps those three linked
images. A second sample of each crosses the bottom UV cut. It keeps U and
measures V as arc length from the underside. Its own cut lies at the top
where its weight is zero. Only the underside blends the two readings.

The fine structure uses a solid field in local metres. The fibre direction
drifts with the bundles. Long, narrow vessel sections concentrate in the
darker bands. A central section at half strength is about 0.15 × 0.99 mm
before bending. The [measured vessel width in moso bamboo](https://www.nature.com/articles/s41598-024-72741-0)
of about 0.165 mm gives an order of magnitude. Species, section length and
the amount of wear on this actual perch are unknown. Polish varies along
the crown, reducing the local colour contrast, relief and roughness. The
normal combines the scan and fine bump. The [6 mm radius](contract.py),
the UV layer, the [ice](IMPACT.md), end cuts and tray stay unchanged.
After reopening, check **Vessel profile**, **Surviving relief** and **Polish**
in the material. The six image nodes should reference just three linked files.

## Matched Windows stills

Use the [stage setup](STAGE.md#first-use) in a clean checkout on the owner's
Windows PC with the existing memory guard. Mark schedules each study with
Zoe. Use a fresh directory per result. Keep the [W03 originals](BIRD-W03.md)
at source `63c0357` for comparison. Match neutral light, 1920 × 804,
20 samples, AgX, −0.36 EV, zero shutter and default denoising.

```powershell
$grip = @('--kind','feet','--component','grip','--light','neutral',
          '--width','1920','--samples','20')
& $blender @base @grip --frame 683 --out Tests/Rail04/Side683
if ($LASTEXITCODE) {throw 'Inspect the side study'}
& $blender @base @grip --frame 689 --out Tests/Rail04/Side689
if ($LASTEXITCODE) {throw 'Inspect the settled grip'}
$toes = @('--sharp','--camera','.057','-.184','.100','.001','-.003','.0015',
          '.005','-.011','-.002','100','19')
& $blender @base @grip @toes --frame 689 --build-only --out Tests/Rail04/ToesBuild
if ($LASTEXITCODE) {throw 'Check the reopened diagonal project'}
$develop = @('--background','--factory-startup','--disable-autoexec',
             '--python-exit-code','1','--python','hidden_hours/v11/develop.py',
             '--','--home',$homeFilm,'--input','Tests/Rail04/ToesBuild')
& $blender @develop --out Tests/Rail04/Toes2048 --maps 2048
if ($LASTEXITCODE) {throw 'Inspect the capped study and memory log'}
```

With measured headroom, use `& $blender @develop --out Tests/Rail04/ToesNative --maps 0`
on the same saved project. This pair isolates the map ceiling. Changes to
the bird between revisions can also change the shadow in a W03 comparison.
For the [new diagonal](ANGLES.md) add `--angle grasp` to the two side
commands in separate directories. Leave focus active. To expose the join,
use the neutral grip at 689 in a fresh directory with
`--sharp --camera -.080 -.078 -.185 0 0 -.012 0 -.010 -.012 100 19`.

Inspect the clean PNGs at native size. Follow one streak past a frost
cluster. Look for short tapered openings, space between bundles and a
broken sheen over the crown. Reject continuous grooves, a straight line
underneath, sparkling dots, plastic gloss or loss of the toe shadow.
Compare the tray lip as an unchanged surface. If detail disappears, repeat
the sharp view with only `--no-denoise` changed. Use `--light rake` in a
separate comparison to distinguish relief from pigment. Check the wider
[243 view](PRODUCT.md) for a pale, quiet silhouette. Still images cannot
establish temporal stability. Return the actual revision, receipts, paths,
memory peaks and observations to Mark for review before any moving proof.
