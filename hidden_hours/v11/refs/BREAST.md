# Reading the male great tit at the feeder

**Keep the broad black throat. Look for an early pinch below it, two expanses of yellow and a second widening between the legs.** The [old sensor picture at 1068](../review/garden-w03-view1.jpg) loses that pinch. Its hood painted over the narrowing stripe. [The current pigment map](../anatomy.py) limits the hood below the cheeks and tapers the throat with height.

## Photographs for comparison

I viewed these Commons previews for study only. The first three file titles identify males. The white cheek and glossy hood fit adult plumage. Ageing requires other feathers too, as the [Blasco-Zumeta and Heinze ringing guide, pp. 1–4](https://www.blascozumeta.com/specie_files/14640_ENG_Parus_major_aranzadi.pdf) explains.

| Photographer and source | What the angle reveals |
|---|---|
| [Artūras Rožė, February 2012](https://commons.wikimedia.org/wiki/File:Great_Tit_(Parus_major)_male.jpg) · CC BY-SA 3.0 | The cocked head carries a broad black wedge. Its edge turns sharply inwards. A thin, uneven stripe curves to one side as the trunk leans. One honey-coloured thigh ends in a loose point. |
| [Charles J. Sharp, Otmoor](https://commons.wikimedia.org/wiki/File:Great_tit_(Parus_major)_male.jpg) · CC BY-SA 4.0 | An oblique breast under a turned head. Fine blue reflections cross the collar. Yellow tips interrupt the stripe before it spreads under the belly between staggered feet. |
| [Kora27, St Petersburg](https://commons.wikimedia.org/wiki/File:M%C3%A4nnchen_der_Kohlmeise_(Parus_major)_in_Russland_2H1A7512WI.jpg) · CC BY-SA 4.0 | At a shallower side angle the black band follows the far edge. Two unequal pale tufts overlap the tops of the sloping shanks. |
| [Rhododendrites, Djurgården](https://commons.wikimedia.org/wiki/File:Great_tit_on_Djurgarden_(52307).jpg) · CC BY-SA 4.0 | Frontal posture control, sex unspecified. The lowered bill crosses a wide collar. Both yellow fields remain visible around a ragged central stripe. |

## Where to judge width

Compare black to the visible black and yellow breast across the same row, excluding wings. By eye in the Rožė and Djurgården views, roughly half to two thirds just below the cheeks narrows to around a sixth to a fifth at mid-breast. Lean, fluff and foreshortening make these loose comparisons. The thighs obscure the lower boundary.

In [W03](../GARDEN-W03.md) nearly the whole upper breast looks black, about three quarters at row 430 and two thirds at 480. The lower edge runs almost level between bare-looking shanks. Both exposures give a central bib median of 1. At 411 the [daylight head](../review/garden-w03-head1.jpg) shows cheek shadow. Even [W04 Front](../review/bird-w04-front.jpg) and [W05 Front](../review/bird-w05-front.jpg) see mostly flank, like Kora27. The [W04](../review/bird-w04-profile.jpg) and [W05](../review/bird-w05-profile.jpg) profiles superimpose the shanks. Use these for the short thigh fringe only.

## Matched Windows check

1. Hold [1068](../motion.py) with the chest facing +X and the head cocked independently. Close perspective favours the head and foreshortens the belly. Repeat [13 mm capture](../LIGHT.md) at 0.465 m bounce drop, changing only `--low-fill 0` to `--low-fill 1`. If detail returns within the same outline, address light first. Reframe the isolated bird from farther back on the same axis with a longer lens to check perspective.
2. If black still dominates mid-breast from both distances, retain the hood limit in `_pigment`. Try raising the lower end of the upper flare from −9.45 mm by 1–2 mm. Preserve the widening near X −8 mm. For an overly smooth edge, inspect [groom.py](../groom.py) where clusters blend root and mid-feather colours before changing pigment.
3. If the hem stays level, stagger a few outer [thigh tips](../feet.py) over the upper shanks. Preserve the dark centre, leg pivots and planted toes.
