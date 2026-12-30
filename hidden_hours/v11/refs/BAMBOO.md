# Birdfy Feeder Bamboo · V11 construction survey

Use the **standard black and natural Bamboo with one round rail**, as mounted in
[Birdfy's pole sequence][pole]. The great tit faces +X into the tray. Look from
−X and +Y is picture left. The Y rail has its **top midpoint at (0, 0, 0)**.
All model coordinates below are metres. Follow the [V11 production guide](../CONTRACT.md)
and use [the shared constants](../contract.py) for the grip, lens, post,
terrain and absolute MapV2 pictures. Preserve the earlier film as reference.

[Birdfy specifies][spec] **0.283 L × 0.280 W × 0.320 H**, 4.7 kg, bamboo
and PC, two bins totalling 3.5 L per the [product page][product], PIR detection
and a separate 3 W solar panel. Use the battery configuration in frame. Omit
the optional guard and extension per [assembly and care][care]. The extension
changes the envelope to 0.381 × 0.305 × 0.320. The [dark green Bamboo A][a]
is 0.268 × 0.242 × 0.300 with 2.37 L. Keep both out of the landing geometry.

## What the pictures resolve

These are viewing references only. Build independent editable parts. Keep the
photos, drawings, website renders and branding files out of the project.

| Official view | Landmarks to match |
| --- | --- |
| [F · installed, nearly head-on][front] | Black left upright, pale right edge and interior back, lid flush on the left with a long right overhang. Empty bins reveal a suspended centre compartment, black floor and two pale guides. One pale dowel spans the projecting cheeks. |
| [O · catalogue oblique, filled][oblique] | Flat dark roof, dark left return, narrow bright edges, vertical fibres on the centre door. Mixed grains sit at unequal heights. A silver border catches light around the black camera. The loose panel beside the unit is an accessory. |
| [H · open lid and groove][hinge] and [door][door] | A dark hinge runs down the left side in depth. The lid [swings sideways][setup]. A clear sheet lifts from a narrow groove. The centre has its own moving cover, a small warm metal hinge and a visible screw. |
| [T · mesh lifted][tray] | A thin dark perforated floor behind the bamboo lip lifts out when pushed from below. There is a pivot near the bottom of the camera cover, a circular recess and a separate dark fastener on the near cheek. |
| [R · bracket][hanger] and [rear engagement][rear] | Pale rear board. Dark folded hanger with round holes, vertical slot and return. A screw-fixed upper receiver hooks over it. A silver perforated band wraps the upright and turns through a barrel with a flattened wing. |
| [W · installed in daylight][full] | Confirms asymmetric roof, clear reflections of branches over seed, small uppercase BIRDFY above the camera and a blue point at picture left. This view has **extra rails**. Use only its upper body and surface detail. |

[Birdfy's manual][manual] and its [illustrated retailer edition][plates]
(printed pp. 7–10, product and camera diagrams) distinguish rear cable opening,
receiver, removable mesh, acrylic, metal guard, PIR, mic, status lamp, white lamp
and lens. The [cleaning sequence][clean] confirms the removable layers.
Use acrylic for the clear sheets per those specific instructions. The general
PC listing does not identify every polymer. F and W agree on a plain uppercase
mark. O shows mixed-case lettering with a small house symbol. For this installed
version use only small dark editable lettering as in F, with no imported logo.

## Scale reconstruction

Only the envelope and capacity above are manufacturer dimensions. These are
manual pixel readings in the linked views, origin top left. They constrain a
first model, with perspective and lens distortion still present.

* **Across.** In F at 480 × 270 the roof spans roughly columns 142–337.
  At 0.280 / 195 m per pixel, the 53 px centre board is about 0.076 wide,
  the 155–160 px body about 0.223–0.230. In O at 720 × 720, the roof spans
  188–548, body 188–456 and door 254–361. Their width ratios give 0.208
  and 0.083. Split the difference while retaining the offset overhang.
* **Up.** O spans rows 173–624 at the near upright, about 0.00071 m/px.
  Rail edges at roughly 590 and 607 imply Ø0.012. Lens row 518 gives
  (590 − 518) × 0.00071 ≈ 0.051 above contact. Fascia rows 435–550 give
  0.082 high. Allow ±0.002 on diameter, ±0.006 on camera height and
  ±0.010 on panel widths. Use F for proportions, since its downward view
  separates the rail and lens in projection.
* **Depth.** O's near edge runs from column 97 at the back to 238 at the
  cheek tip, with the dark side ending near 188. As a first parallel-line
  approximation the cheek takes 50/141 of 0.283, about 0.100. The centres of
  the rail (≈373) and board (≈308) suggest about 0.13 of setback on that
  same scale. The planes differ. Allow ±0.020 and constrain the bay with
  volume as below. Rear hardware beyond the wood is provisionally extra.

## Model landmarks

These are **proposed** contact and construction values. Hardware sizes,
lip height, clearances and internal depths are estimates, adjustable together.

| Part | First placement and relationship |
| --- | --- |
| Body | X −0.014…0.269, Y ±0.110 at cheeks, Z −0.024…0.296. Walls run from X 0.084 to the rear. Start with 0.011 thickness, black left wall and natural back inside face at X 0.258. The pale right edge is visible. Its external face finish remains an inference. |
| Lid | X 0.084…0.269, Y −0.170…+0.110, Z 0.284…0.296. Hinge along X at the +Y edge. Preserve a thin shadow joint and the 0.060 overhang at −Y. |
| Grip | Ø0.012, axis (0, Y, −0.006). Visible span Y ±0.099, ends seated into cheeks. Leave ±0.095 usable. Cheeks extend from X −0.014 to 0.084. Put the small side bore and screw behind contact, matching T. |
| Lip and tray | Nearest lip face X 0.022 (plausible 0.018–0.028), thickness 0.010, top Z 0.011. Seat mesh on narrow ledges from X 0.032 back, top Z 0.004. Leave real air underneath and the forward rail clear. |
| Feed | Door width 0.080 at X 0.115, Z 0.013…0.284. Clear sheets X 0.116…0.119, visible Y distance 0.043…0.096 either side of centre in grooves, bottom Z ≈0.020. Keep the 0.016 outlet gap to the mesh and the central box separate. |
| Support | Mount at centre back X 0.269, start with a 0.100 × 0.100 hanger centred at Z 0.145. Ø0.032 pole axis at X 0.300, Y 0. Fit the folded plates into the intervening 0.015. Reserve a separate upper cable opening clear of the receiver. |

Two clear volumes of 0.053 wide × 0.137 deep (X 0.119…0.256) × 0.241
effective fill give **3.50 L combined**. This checks plausibility, with room
for headspace, guides and discharge. It cannot determine hidden dimensions.
Do not mirror two cuboids of grain. Offset irregular fill crests near Z
0.250–0.265 as in O, then spill smaller irregular fans through the openings.

## What survives a close shot

* **Camera.** Aim along −X. Recess a removable dark cassette into the centre
  door with space behind for the screwed antenna. From O, start with a
  0.052 × 0.082 rounded bezel centred at Z 0.069, 0.002 silver lip,
  thin shadow line and glossy black inset. Place the smoked rounded
  rectangular PIR at Z 0.088, about 0.036 × 0.024. Leave a small microphone
  opening just below. At Z 0.066 separate the tiny +Y blue indicator and
  −Y white diffuser. [Steady blue indicates operation][status]. Keep the
  white lamp off by day. Centre the engraving near Z 0.121.
* **Lens.** Set the front vertex at **(0.105, 0, 0.050)**. O's roughly
  34 px circular surround suggests Ø0.024. Step down through a dark retaining
  ring, narrow specular rim, shaded bore, convex clear element (≈0.013
  diameter) and recessed pupil. These are visible forms and an optical
  approximation. Avoid invented internal lens prescriptions or a glowing iris.
* **Mount.** Recess screw heads into the rear receiver. Cut the hanger slots
  and four wall holes. Use a dark painted finish with folded edges, bright
  steel on the perforated band, screw barrel and tab. [The kit][plates]
  includes two clips. R resolves one, so keep the second independently
  placeable pending a wider rear check. Leave the wall anchors and tree strap
  off this pole setup. [Birdfy's placement guide][setup] suggests ≥1.5 m
  above ground. Seat the post at the shared SUPPORT point. The set height
  follows GROUND, which may include snow.
* **Feed detail.** Use two distinct [sunflower and millet mixes][mix].
  Start whole hulls at 0.0095 × 0.0051 × 0.0033 and exposed kernels at
  0.0083 × 0.0041 × 0.0024 per [Gupta and Das][seed]. Use tapered husks,
  occasional pale seams, cream fragments and oval [proso millet][millet]
  around 0.003 × 0.002. Build loose foreground pieces and several uneven
  layers against the glazing over an opaque core. Give the long axis, depth,
  colour and fill surface independent variation. Start the free sunflower
  slope near 35° per the same study. Seat a separate pickup on the mesh
  around X 0.045…0.055 and tune its centre height to the actual shape.

## Material intake for Windows

**First choice** is Jenelle van Heerden's [Bamboo Veneer][veneer].
The public listing offers a 1 m tile at 1–8K. [No signup or fee][access].
The [CC0 licence][lic] covers the asset, including modification and commercial
use without required attribution. Website previews and logos have separate
terms. After lead approval, Zoe can use the individual map links on the
asset page. Keep the publisher filenames in private
`Film/V11/Library/bamboo_veneer/` with creator, source, licence, date,
file sizes, checksums and verified pixel dimensions. Only the listing
and licence have been checked. File access and the rendered match remain open.

* Start with 8K diffuse (sRGB), 4K Normal GL and 4K roughness (Non-Color).
  Budget ≈384 MiB at RGBA8 before mipmaps or higher precision. If needed,
  compare 4K diffuse at the same scale. The full 8K tile yields ≈655 texels
  across a 0.080 door but only ≈98 per 0.012 of rail surface. For the macro add
  fine axial fibres and pore variation in object space. Never stretch the
  sheet to fit the rod. Keep the contact radius free of displacement.
* Share UV transforms across channels, offset each board. Run fibres up
  the door, along X on cheeks and Y on apron and rail. Carry lamination
  seams over small eased edges. Show short end fibres on cuts. Match the
  [treated and sealed housing][product] with a restrained dielectric sheen.
  Leave the black surface grain subdued. Use thin real acrylic with polished
  edges. Verify a branch reflection travels over visible grain in the bins.
* [Bamboo Wall][wall] by Amal Kumar is also available in CC0 up to 8K over
  2 m. Its round culms disqualify the full tile as a flat laminate. At most
  consider a clean longitudinal patch as a fibre source after inspection.
  [Poliigon's slip-match veneer][paid] has licence and sharing conditions.
  Exclude it from intake. No second flat CC0 PBR set was confirmed.

## Prototype audit and Windows review

[The earlier cabinet](../../../film/feeder.py) used 15 stage units per metre.
Keep its contact convention, twin openings, low objective and the idea of a
visible seed layer. Rebuild the following in V11.

| Earlier construction | Check on the actual Windows render |
| --- | --- |
| Centred lid, two dark sides, dark back, underside pole socket | Match F and O at comparable angles and scale using roof width and upright height. Check the cantilever, pale return and cabinet silhouette. In rear view confirm the loaded hooks, bands and fastener contact against R. |
| Solid tray at −0.00183, rail Ø0.01533, apron starts at X 0.0091 | Compare T with the mesh edge, screw recesses and underside gap. At contacts 682 and 684 and either side, keep toes below Z 0.013 within X ≤0.016 as they curl. Inspect the near and far pads and claws for daylight, intersections and slip. |
| Lens at (0.1227, 0, 0.0607), twin light ports and mixed-case type | Compare the blue dot, asymmetric lamp, lettering, smoked window, reflections and lens stack with W and O. Verify bill clearance through the entire reach from front and side. |
| Metallic 6% alpha sheets, repeating seed strips and [old loose grain](../../../film/world.py) | Inspect both bins at normal and grazing angles. Check reflections, transmitted light, seed scale, support and absence of repeating rows. Verify no wood texture swims or breaks at edges in the moving proof. |

Review the clean product 243 and feet 683 stills at full size in final
daylight. Snow should follow the lid edge and leave contact clear. Inspect
the bird from the objective at 1068, then review the approved motion interval
480–719 for clearance and continuity. Record actual revision, image paths,
memory and any remaining fixes with Mark. **No model or material is accepted
from this survey alone.**

[spec]: https://support.birdfy.com/product/birdfy-feeder-bamboo/specifications/
[product]: https://www.birdfy.com/products/birdfy-feeder-bamboo
[a]: https://support.birdfy.com/product/birdfy-feeder-bamboo-a/specifications/
[manual]: https://support.birdfy.com/img/products/product-manual/birdfy-feeder-bamboo-manual.pdf
[plates]: https://files.bbystatic.com/UIxuD%2FLBmfp%2BIYaiz%2FCDSA%3D%3D/b1b5bb99-3d28-4b42-920f-2e2ac39f1861.pdf#page=9
[care]: https://support.birdfy.com/product/birdfy-feeder-bamboo/assembly-and-device-care/
[setup]: https://support.birdfy.com/product/birdfy-feeder-bamboo/getting-started/
[status]: https://support.birdfy.com/product/birdfy-feeder-bamboo/status-light/
[clean]: https://www.birdfy.com/blogs/tutorial/how-to-disassemble-and-clean-your-birdfy-feeder-bamboo-tutorial
[pole]: https://www.birdfy.com/blogs/tutorial/how-to-mount-your-birdfy-feeder-bamboo-on-a-pole-birdfy-feeder-bamboo-tutorial
[front]: https://cdn.shopify.com/s/files/1/0782/9346/7416/files/Feeder_Bamboo5.6_480x480.jpg?v=1697612277
[oblique]: https://www.birdfy.com/cdn/shop/files/nest_3.png?v=1753254737&width=720
[hinge]: https://cdn.shopify.com/s/files/1/0782/9346/7416/files/Feeder_Bamboo2.6_480x480.jpg?v=1697610509
[door]: https://cdn.shopify.com/s/files/1/0782/9346/7416/files/Feeder_Bamboo2.4_480x480.jpg?v=1697603399
[tray]: https://cdn.shopify.com/s/files/1/0782/9346/7416/files/Feeder_Bamboo2.7_480x480.jpg?v=1697610509
[hanger]: https://cdn.shopify.com/s/files/1/0782/9346/7416/files/Feeder_Bamboo5.3_480x480.jpg?v=1697612276
[rear]: https://cdn.shopify.com/s/files/1/0782/9346/7416/files/Feeder_Bamboo5.5_480x480.jpg?v=1697612277
[full]: https://cdn.shopify.com/s/files/1/0868/7173/6598/files/birdfy-feeder-bamboo-store-seeds_600x600.webp?v=1764226926
[mix]: https://www.birdfy.com/blogs/blogs/how-to-choose-bird-seed-for-beginner
[seed]: https://www.sciencedirect.com/science/article/abs/pii/S0021863496901110
[millet]: https://www.fao.org/4/y5831e/y5831e06.htm
[veneer]: https://polyhaven.com/a/bamboo_veneer
[access]: https://polyhaven.com/
[lic]: https://polyhaven.com/license
[wall]: https://polyhaven.com/a/bamboo_wall
[paid]: https://www.poliigon.com/texture/slip-match-bamboo-wood-veneer-texture/7742
