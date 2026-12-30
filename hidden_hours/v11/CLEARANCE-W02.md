# Clearance W02 | Approach, support and lift

**The lower jaw crosses the kernel at every half step from 830 through 832.5.** The longest common segment is 0.068850 mm at 832.5. Both jaw intervals lie wholly within 0.002–0.008 mm at all seven samples from 833 through 836. Preserve the hold and revise the approach. The planted pads have zero finite crossings. All three native motion studies passed their own checks.

## Transfer

The continuous clearance action uses keys 829–837. At 833, 834, 835 and 836 its complete pickup records equal the retained Product06Jaw records from [W06](PRODUCT-W06.md). The earlier [W01](CLEARANCE-W01.md) upper intersection of 105 pairs per picture has disappeared. The earlier lower interval of 0–0.05109 mm could not resolve the actual separation. The new lower witness changes from triangle 28614 to 28616 at 836 while its bill position stays within 0.00001 mm at displayed precision.

Attachment is 0 at 833, 0.5 at 833.5 and 1 from 834. Rest error through 835 and grip error from 833 stay under 0.000005 mm with basis error under 0.000001. The wire-plane gap stays within 0.000003 mm through 835. At 835.5 it reaches 0.046793 mm in the short action and **0.085282 mm in the full feeding action**. Both reach 0.336679 mm at 836. The earlier W02 motion reading was 0.336641 mm.

The saved actions have identical poses at 835 and 836 but different auto-clamped Bézier handles. For Atlas Y rotation the 836 left handle reads 0.599774778 rad with 829–837 keys and 0.598199189 with 792–878 keys. At 835.5 the evaluated rotations are 0.599268436 and 0.598677516 respectively. Thorax Y rotation also differs. Use the full key range for production comparisons and sample only the required pictures. The approach table measures the shorter action. Do not extrapolate its fractional values to a differently keyed shot.

### Wire and seek

I reopened BirdMotion03/feeding/bird.blend with scripts disabled, stepped 830–836 by halves then backwards, and compared the evaluated matrix and every kernel vertex. Maximum forward/reverse difference was zero. Maximum coordinate change through 835 was 0.00000746 mm. The low vertex was 113 throughout. At rest it lies at (50.000001, 0, 4.000000) mm over the Y = 0 wire, centre Z 3.78 and radius 0.22 mm. Nearest floor loop triangle 3439 remained the same. Five BVH pairs register through 833 at a vertex distance of about 0.0000002 mm. No point lies more than 0.000001 mm below the crest. This is support within the 0.005 mm tolerance. No BVH pairs remain from 833.5. Vertex-to-mesh distance at 835.5 and 836 is 0.085498 and 0.337518 mm. These distances differ from vertical height above the nominal plane.

### Jaw evidence

Each jaw has 28,892 triangles against 448 on the kernel. Box exclusion retained 44,367 detailed tests across 26 searches of 12,943,616 potential pairs each. Bounds include 0.0001 mm allowance per side. First table counts lower BVH pairs, two-plane flags and common segments longer than 0.0001 mm. The upper jaw has no hit pairs. A segment length measures the intersection line, not penetration depth. The coarse review labels persist during the hold because their lower bounds reach zero. The tighter surface intervals separate the jaws from the kernel.

| Frame | Upper mm | Lower mm | Lower pairs / plane / finite | Longest mm | Triangle pair | Midpoint in bill mm |
|---|---|---|---|---|---|---|
| 830 | 0.422354–0.422554 | 0.000000–0.000100 | 232/232/231 | 0.016573 | 27572/21 | 9.21687, 0.29755, -1.92060 |
| 830.5 | 0.277761–0.277961 | 0.000000–0.000100 | 238/238/238 | 0.026344 | 26700/442 | 8.68430, 0.14335, -2.62254 |
| 831 | 0.186248–0.186448 | 0.000000–0.000100 | 232/230/228 | 0.027791 | 26730/412 | 8.54076, -0.24041, -3.05881 |
| 831.5 | 0.105737–0.105937 | 0.000000–0.000100 | 234/234/232 | 0.026129 | 26820/412 | 8.45910, -0.03940, -3.21718 |
| 832 | 0.046894–0.047094 | 0.000000–0.000100 | 246/246/246 | 0.030013 | 27861/370 | 8.60946, -0.25323, -3.88411 |
| 832.5 | 0.014870–0.015070 | 0.000000–0.000100 | 223/221/220 | 0.068850 | 28840/343 | 8.84666, 0.10304, -4.21092 |
| 833 | 0.004957–0.005157 | 0.004018–0.004218 | 0/0/0 | — | — | — |
| 833.5 | 0.004960–0.005160 | 0.004014–0.004214 | 0/0/0 | — | — | — |
| 834 | 0.004959–0.005159 | 0.004014–0.004214 | 0/0/0 | — | — | — |
| 834.5 | 0.004959–0.005159 | 0.004014–0.004214 | 0/0/0 | — | — | — |
| 835 | 0.004959–0.005159 | 0.004014–0.004214 | 0/0/0 | — | — | — |
| 835.5 | 0.004961–0.005161 | 0.004014–0.004214 | 0/0/0 | — | — | — |
| 836 | 0.004955–0.005155 | 0.004020–0.004220 | 0/0/0 | — | — | — |

U denotes culmen and L mandible. Both points and the unit direction use the current culmen axes. A dash indicates unresolved direction at contact. Indices are zero-based.

| Frame | Jaw | Jaw / kernel triangles | Tested | Jaw point in bill mm | Kernel point in bill mm | Unit direction to kernel |
|---|---|---|---|---|---|---|
| 830 | U | 28449/90 | 7268 | 10.10000, 0.04200, -0.55000 | 10.25129, 0.03316, -0.94434 | 0.35811, -0.02093, -0.93344 |
| 830 | L | 27556/21 | 1423 | 9.24155, 0.35328, -1.80588 | 9.24155, 0.35328, -1.80588 | — |
| 830.5 | U | 28449/90 | 4054 | 10.10000, 0.04200, -0.55000 | 10.20098, 0.02204, -0.80809 | 0.36340, -0.07184, -0.92886 |
| 830.5 | L | 26718/440 | 1761 | 8.66725, -0.10626, -2.63301 | 8.66725, -0.10626, -2.63301 | — |
| 831 | U | 28631/90 | 3439 | 10.10000, 0.01751, -0.54876 | 10.16860, 0.01499, -0.72200 | 0.36813, -0.01354, -0.92967 |
| 831 | L | 26745/411 | 1535 | 8.54890, -0.37099, -2.94952 | 8.54890, -0.37099, -2.94952 | — |
| 831.5 | U | 28625/90 | 2753 | 10.10000, 0.00964, -0.54867 | 10.13932, 0.00881, -0.64693 | 0.37154, -0.00782, -0.92838 |
| 831.5 | L | 26884/399 | 1849 | 8.52364, 0.43525, -3.26820 | 8.52364, 0.43525, -3.26820 | — |
| 832 | U | 28619/104 | 1998 | 10.10000, 0.00394, -0.54864 | 10.10780, 0.00381, -0.59498 | 0.16608, -0.00271, -0.98611 |
| 832 | L | 27230/383 | 2512 | 8.46768, -0.38585, -3.64790 | 8.46768, -0.38585, -3.64790 | — |
| 832.5 | U | 28558/104 | 1062 | 10.10000, -0.04200, -0.55000 | 10.10251, -0.04153, -0.56475 | 0.16769, 0.03155, -0.98533 |
| 832.5 | L | 28374/356 | 1417 | 8.74627, -0.11837, -4.07666 | 8.74627, -0.11837, -4.07666 | — |
| 833 | U | 28558/104 | 952 | 10.10000, -0.04200, -0.55000 | 10.10085, -0.04184, -0.55498 | 0.16822, 0.03157, -0.98524 |
| 833 | L | 28614/342 | 946 | 8.83072, -0.00000, -4.23400 | 8.83370, 0.00000, -4.23116 | 0.72477, 0.00048, 0.68899 |
| 833.5 | U | 28558/104 | 952 | 10.10000, -0.04200, -0.55000 | 10.10085, -0.04184, -0.55499 | 0.16822, 0.03157, -0.98524 |
| 833.5 | L | 28614/342 | 946 | 8.83072, -0.00000, -4.23400 | 8.83370, 0.00000, -4.23116 | 0.72477, 0.00048, 0.68899 |
| 834 | U | 28558/104 | 952 | 10.10000, -0.04200, -0.55000 | 10.10085, -0.04184, -0.55498 | 0.16822, 0.03157, -0.98524 |
| 834 | L | 28614/342 | 946 | 8.83072, -0.00000, -4.23400 | 8.83370, 0.00000, -4.23116 | 0.72477, 0.00048, 0.68899 |
| 834.5 | U | 28558/104 | 952 | 10.10000, -0.04200, -0.55000 | 10.10085, -0.04184, -0.55498 | 0.16822, 0.03157, -0.98524 |
| 834.5 | L | 28614/342 | 946 | 8.83072, -0.00000, -4.23400 | 8.83370, 0.00000, -4.23116 | 0.72477, 0.00048, 0.68899 |
| 835 | U | 28558/104 | 952 | 10.10000, -0.04200, -0.55000 | 10.10085, -0.04184, -0.55498 | 0.16822, 0.03157, -0.98524 |
| 835 | L | 28614/342 | 946 | 8.83072, -0.00000, -4.23400 | 8.83370, 0.00000, -4.23116 | 0.72477, 0.00048, 0.68899 |
| 835.5 | U | 28558/104 | 944 | 10.10000, -0.04200, -0.55000 | 10.10085, -0.04184, -0.55499 | 0.16822, 0.03157, -0.98524 |
| 835.5 | L | 28614/342 | 946 | 8.83072, -0.00000, -4.23400 | 8.83370, -0.00000, -4.23116 | 0.72477, 0.00048, 0.68899 |
| 836 | U | 28558/104 | 974 | 10.10000, -0.04200, -0.55000 | 10.10085, -0.04184, -0.55498 | 0.16822, 0.03157, -0.98524 |
| 836 | L | 28616/342 | 942 | 8.83072, 0.00000, -4.23400 | 8.83370, 0.00000, -4.23116 | 0.72477, -0.00048, 0.68899 |

## Landing

The W01 grip labels and lower bounds match on all five pictures. At 682 the near pad is planted and the far pad has 1.850 mm clearance to the cylinder. At 683 the far pad has 0.925 mm. Both are planted at 684, 689 and 701. Each seated pad returns 16 mesh pairs and three extended-plane straddles but **zero finite spans**. The near example is pad triangle 26 against rail 3072 and the far example 28 against 3075. There is no finite midpoint to report. Nearest sampled vertices are 14 and 42 respectively, both against 3072. The seated mesh interval is 0–0.000503 mm. The crown explains the flags within contact tolerance.

Whole digits include the raised scutes and skin with the nail. The separate claw range begins at the last scute transition and includes 44 terminal rings and the cap. No digit triangle hits the rail. The minimum whole-digit cylinder gap is 0.003849 mm. The near central claw at 689 and all eight claws at 701 retain unresolved zero lower bounds against the mesh. Fixed and moving frost lower bounds are at least 6.496610 and 7.035510 mm. No ice hits. The wings and tail have 17 detailed obstacle checks at 701 and none at the other four poses, all clear.

N and F denote near and far. I is the hallux. v/t identify the sampled source vertex and target triangle. Bounds below are in millimetres. Each fixed or moving triangle index is local to the target in its private trace.

| Frame | Part | Cylinder mm | Rail mm | Claw only mm | Fixed frost mm | Moving frost mm |
|---|---|---|---|---|---|---|
| 682 | N pad | 0.000000 | 0.000000–0.000503 v14/t3072 | - | 6.956687–7.162910 v860/t2690 | 7.685034–7.890949 v860/t15 |
| 682 | N I | 0.163926 | 0.028600–0.165112 v910/t3628 | 3.346445–3.414264 v6229/t3566 | 6.914594–7.037275 v3021/t2690 | 7.419957–7.523381 v3462/t15 |
| 682 | N II | 0.132546 | 0.004329–0.133049 v910/t3278 | 2.558024–2.613328 v6150/t3332 | 7.311807–7.868231 v36/t2690 | 8.043130–8.603146 v36/t15 |
| 682 | N III | 0.186533 | 0.000000–0.187623 v870/t3280 | 3.752765–3.802849 v6630/t3346 | 8.040528–8.849235 v38/t2690 | 9.188723–9.578189 v38/t15 |
| 682 | N IV | 0.147274 | 0.017809–0.148579 v910/t3281 | 2.910303–2.956209 v6469/t3338 | 7.623540–7.969044 v21/t673 | 9.577421–10.064016 v25/t37 |
| 682 | F pad | 1.850000 | 1.245629–1.850500 v14/t3072 | - | 7.905756–8.120518 v803/t3951 | 9.165627–9.380389 v804/t1 |
| 682 | F I | 1.948903 | 1.819308–1.949642 v910/t3632 | 4.001635–4.065839 v6231/t3578 | 7.215521–7.341928 v4397/t3281 | 7.789339–7.910703 v4917/t30 |
| 682 | F II | 1.934020 | 1.814840–1.934823 v910/t3274 | 3.452471–3.504055 v6150/t3322 | 8.654844–9.156205 v24/t3267 | 9.871945–10.368866 v24/t7 |
| 682 | F III | 1.971868 | 1.844739–1.972569 v910/t3279 | 4.285849–4.348370 v6630/t3334 | 9.027633–9.678769 v37/t3951 | 10.324331–10.965040 v36/t1 |
| 682 | F IV | 1.943201 | 1.816971–1.944535 v910/t3276 | 3.693904–3.760809 v6471/t3326 | 8.120173–8.703096 v36/t3951 | 9.412579–10.016770 v36/t1 |
| 683 | N pad | 0.000000 | 0.000000–0.000503 v14/t3072 | - | 6.956687–7.162910 v860/t2690 | 7.727807–7.935541 v860/t14 |
| 683 | N I | 0.156770 | 0.028289–0.157870 v910/t3628 | 3.195253–3.263738 v6229/t3566 | 6.906636–7.029222 v3021/t2690 | 7.358138–7.463236 v3501/t14 |
| 683 | N II | 0.132546 | 0.004329–0.133049 v910/t3278 | 2.558024–2.613328 v6150/t3332 | 7.311807–7.868231 v36/t2690 | 8.114881–8.672013 v38/t14 |
| 683 | N III | 0.168035 | 0.000000–0.170329 v870/t3280 | 3.308537–3.362099 v6630/t3348 | 8.041844–8.849638 v38/t2690 | 9.252722–9.640080 v38/t14 |
| 683 | N IV | 0.147274 | 0.017809–0.148579 v910/t3281 | 2.910303–2.956209 v6469/t3338 | 7.623540–7.969044 v21/t673 | 9.673469–10.162340 v25/t34 |
| 683 | F pad | 0.925000 | 0.320648–0.925500 v14/t3072 | - | 7.541458–7.746998 v804/t3825 | 8.822225–9.036988 v804/t1 |
| 683 | F I | 1.052259 | 0.922511–1.052845 v910/t3633 | 3.643584–3.700956 v6231/t3575 | 7.020153–7.126135 v4238/t3281 | 7.519722–7.643689 v4397/t21 |
| 683 | F II | 1.030133 | 0.910363–1.030677 v910/t3279 | 2.969886–3.015693 v6150/t3326 | 8.212304–8.730825 v24/t3267 | 9.401898–9.911000 v24/t7 |
| 683 | F III | 1.075122 | 0.947839–1.075669 v910/t3278 | 3.983792–4.039695 v6630/t3343 | 8.684033–9.387965 v37/t3951 | 9.963298–10.652196 v37/t1 |
| 683 | F IV | 1.041739 | 0.915700–1.043263 v910/t3279 | 3.266768–3.327898 v6471/t3332 | 7.842404–8.389138 v38/t3951 | 9.107552–9.679755 v36/t1 |
| 684 | N pad | 0.000000 | 0.000000–0.000503 v14/t3072 | - | 6.956687–7.162910 v860/t2690 | 7.778709–7.989460 v860/t3 |
| 684 | N I | 0.137150 | 0.009520–0.138211 v910/t3628 | 2.790895–2.864265 v6229/t3564 | 6.887247–7.010346 v3021/t2690 | 7.296406–7.401783 v3501/t15 |
| 684 | N II | 0.122025 | 0.000000–0.122576 v910/t3278 | 2.330674–2.389770 v6150/t3334 | 7.311884–7.868568 v36/t2690 | 8.195139–8.749314 v38/t3 |
| 684 | N III | 0.121384 | 0.000000–0.126138 v910/t3280 | 2.273409–2.339100 v6630/t3356 | 8.045137–8.850648 v38/t2690 | 9.323984–9.710866 v38/t3 |
| 684 | N IV | 0.147274 | 0.017809–0.148579 v910/t3281 | 2.910303–2.956209 v6469/t3338 | 7.623540–7.969044 v21/t673 | 9.778338–10.269437 v24/t34 |
| 684 | F pad | 0.000000 | 0.000000–0.000503 v42/t3072 | - | 7.221565–7.425978 v804/t3825 | 8.474844–8.662722 v821/t7 |
| 684 | F I | 0.163926 | 0.034778–0.165112 v910/t3628 | 3.362879–3.414266 v6231/t3566 | 6.893164–6.990924 v3558/t3269 | 7.339856–7.449776 v4278/t18 |
| 684 | F II | 0.132546 | 0.012458–0.133049 v910/t3278 | 2.559001–2.598475 v6150/t3332 | 7.844748–8.381294 v24/t3267 | 8.991321–9.516727 v24/t7 |
| 684 | F III | 0.186533 | 0.028941–0.187623 v870/t3280 | 3.759915–3.810280 v6630/t3346 | 8.417450–9.134795 v37/t3825 | 9.669776–10.402520 v23/t7 |
| 684 | F IV | 0.147274 | 0.017311–0.150237 v910/t3280 | 2.913930–2.968789 v6471/t3336 | 7.613641–8.146974 v38/t3951 | 8.878936–9.410772 v38/t1 |
| 689 | N pad | 0.000000 | 0.000000–0.000503 v14/t3072 | - | 6.956687–7.162910 v860/t2690 | 8.173034–8.391443 v860/t2 |
| 689 | N I | 0.022498 | 0.000000–0.023675 v950/t3628 | 0.317462–0.411162 v6229/t3552 | 6.854348–6.979262 v3021/t2690 | 7.361975–7.478699 v3299/t0 |
| 689 | N II | 0.008053 | 0.000000–0.009022 v1350/t3284 | 0.075188–0.142963 v7910/t3374 | 7.314232–7.875319 v36/t2690 | 8.704599–9.262345 v38/t2 |
| 689 | N III | 0.003849 | 0.000000–0.004680 v3310/t3318 | 0.000000–0.043988 v8350/t3400 | 8.059530–8.856017 v38/t2693 | 9.782906–10.177299 v38/t2 |
| 689 | N IV | 0.020230 | 0.000000–0.021593 v1270/t3287 | 0.257581–0.335061 v6469/t3348 | 7.634038–7.980688 v21/t673 | 10.294439–10.939749 v24/t57 |
| 689 | F pad | 0.000000 | 0.000000–0.000503 v42/t3072 | - | 7.221565–7.425978 v804/t3825 | 8.795857–8.988125 v821/t7 |
| 689 | F I | 0.054800 | 0.000000–0.056096 v950/t3628 | 1.072043–1.149395 v6231/t3557 | 6.505594–6.603707 v4798/t3090 | 7.035510–7.136346 v4399/t20 |
| 689 | F II | 0.038375 | 0.000000–0.039665 v1270/t3284 | 0.507529–0.572147 v6150/t3342 | 7.852574–8.384820 v24/t3267 | 9.389900–9.918751 v24/t7 |
| 689 | F III | 0.011442 | 0.000000–0.013025 v1390/t3288 | 0.150149–0.236946 v6630/t3364 | 8.434314–9.139026 v37/t3825 | 10.026777–10.773379 v23/t7 |
| 689 | F IV | 0.072043 | 0.000000–0.081449 v950/t3280 | 1.270896–1.343641 v6471/t3346 | 7.613974–8.151723 v38/t3951 | 9.294329–9.828321 v38/t0 |
| 701 | N pad | 0.000000 | 0.000000–0.000503 v14/t3072 | - | 6.956687–7.162910 v860/t2690 | 9.978551–10.173600 v764/t33 |
| 701 | N I | 0.003868 | 0.000000–0.004552 v2270/t3604 | 0.000000–0.027256 v7990/t3512 | 6.870415–6.989657 v3021/t2690 | 8.020482–8.119836 v4097/t24 |
| 701 | N II | 0.003903 | 0.000000–0.004507 v3750/t3316 | 0.000000–0.042117 v7910/t3374 | 7.314438–7.875816 v36/t2690 | 10.952103–11.562329 v38/t0 |
| 701 | N III | 0.003849 | 0.000000–0.004680 v3310/t3318 | 0.000000–0.043988 v8350/t3400 | 8.059530–8.856017 v38/t2693 | 11.324961–11.762440 v26/t33 |
| 701 | N IV | 0.003896 | 0.000000–0.004613 v2230/t3296 | 0.000000–0.033967 v8230/t3382 | 7.636899–7.983853 v21/t673 | 10.429653–10.993935 v25/t33 |
| 701 | F pad | 0.000000 | 0.000000–0.000503 v42/t3072 | - | 7.221565–7.425978 v804/t3825 | 9.701318–9.916929 v748/t10 |
| 701 | F I | 0.003868 | 0.000000–0.004552 v2270/t3604 | 0.000000–0.027256 v7990/t3512 | 6.496610–6.596029 v4799/t3092 | 7.504174–7.606199 v4642/t6 |
| 701 | F II | 0.003903 | 0.000000–0.004507 v3750/t3316 | 0.000000–0.042117 v7910/t3374 | 7.858646–8.388076 v24/t3267 | 11.483851–12.003748 v24/t7 |
| 701 | F III | 0.003849 | 0.000000–0.004680 v3310/t3318 | 0.000000–0.043988 v8350/t3400 | 8.435677–9.139471 v37/t3825 | 10.912018–11.542540 v36/t10 |
| 701 | F IV | 0.003896 | 0.000000–0.004613 v2230/t3296 | 0.000000–0.033967 v8230/t3382 | 7.615611–8.159913 v38/t3951 | 10.119634–10.795058 v35/t10 |

## Wing and native controls

The complete 411 wing-tail record equals WingTail411A. Of 456 pairs, 320 profile boxes meet, 179 separate along Y and 141 reach triangle testing. Zero overlaps, core crossings or distal crossings. No intersection witnesses exist for the new labels. This control cannot bound a positive wing-tip gap.

All 358 native whole pictures reopened and traced in order. The 228 quarter-step sweep samples include both endpoints in each range. All locked-foot drift maxima were zero. Minimum signed gaps were zero to precision on both feet. The 683 anchor pair was 0 and 0.925 mm. No clearance-envelope, skin or neck failures occurred. These native checks alone do not catch the early jaw crossing.

| Study | Whole pictures | Sweep ranges and counts | Max control / verification error mm | Seconds |
|---|---|---|---|---:|
| Flight | 480–719 | 481–492 (45), 666–695 (117) | .0001204 / .0002387 | 38.958 |
| Feeding | 792–878 | 831–836 (21) | .0000053 / .0000101 | 19.637 |
| Departure | 2567–2597 | 2574–2585 (45) | .0000334 / .0000619 | 16.606 |

## Windows receipt

Clean isolated Science-Fair-Birds on Win32NT, indy/video/frantisek111 at a39e613f1a39d5f6a54a2e25658ba05e39fa423e. Blender 5.1.2. Existing Film/V11/Library and preserved MapV2 edit checked against the prior clock. Initial free/total KiB were 8643868/33233400 RAM and 9226260/59835492 commit. RTX 4060 Laptop GPU 617.14 had 5908/8188 MiB free. Disk free 87,638,093,824 bytes. Serial fresh processes with 1024 MiB RAM and commit floors and 8100 MiB GPU ceiling. No guard fired. No renders. Sampling can miss transient peaks and between-sample collisions.

Under Film/V11/Tests each output has a matching log and memory CSV alongside. Use fresh folders for any new comparison. Blender options were --background --factory-startup --disable-autoexec --python-exit-code 1 --python hidden_hours/v11/check_clearance.py -- --home <home> followed by each row. Substitute check_bird.py on the last row.

| Arguments | Internal / wall s | Minimum RAM / commit and peak GPU MiB |
|---|---:|---|
| --only pickup --frames 830 831 832 833 834 835 836 --half-frames --out Tests/ClearanceFeedB | 67.906 / 73.02 | 7217 / 7810 / 2049 |
| --only landing --frames 682 683 684 689 701 --out Tests/ClearanceLandB | 74.235 / 78.86 | 7157 / 7472 / 2049 |
| --wing-tail --only portrait --frames 411 --out Tests/WingTail411B | 58.105 / 62.83 | 7236 / 7826 / 2049 |
| --out Tests/BirdMotion03 | 75.201 / 78.84 | 7853 / 7911 / 2049 |

All four commands exited zero. Additional private read-only probes were Seek257 (6.30 s) and Slope257 (7.34 s). The first curve inspection Handle257 stopped after 5.16 s at helper line 12 with AttributeError on Object.parent_recursive. Following each parent explicitly resolved it. No original project was saved again.

Rechecked source, edit, project and trace hashes. Rows below identify summary.json, clearance.blend and poses.jsonl for each clearance run. For each BirdMotion03 subfolder they identify result.json, bird.blend and poses.jsonl.

| Study | Summary or result SHA-256 | Project SHA-256 | Trace SHA-256 |
|---|---|---|---|
| ClearanceFeedB | 69c7fafa1d7259fd45da021d64792f24305cc77403ea3e488c0bd8613623c8be | 334eb50ab37b8a7469676315f82d2b6688986c2020ae023e8a2f699327473f78 | d38d6fa8fa31325573b2d8c9b9c9b26ec438b116cab798a88ac1681651d8ac64 |
| ClearanceLandB | d64ba17297ab7047739083f9618c153bd24f09a0cf87476be153307a26829535 | 380bc1d16ba54870b4be0cda7edc1e2dc939f98adf6f1eaeb9fdab0e745cf35d | 7e0e8ca459a12439b702b30d147e4f986e2baf0ed3d4992962408ab761c98219 |
| WingTail411B | 14c0cc99c64a1fe2f371b717e5be2617d85345c8cf9d217bcdc024e875ca935e | 2dc91f4e499e73a99a406d86683002bec453f96316c98fb8f83f32e3a05ef1cb | 99937d616305485c8aed7dfb7154274d3b986f4b72b9c44f9d30a52762ed9cf5 |
| flight | 658fb1718fbd903cf09cab7833f5f6225173040c67bf6779dff1e1e85bfa4b6e | b5ff18103671efbd2358f4a98475ce5f03441f0eec946250258ebfff5fb99e97 | d844270ac725a6320cb2b841f1fae83e36ab5265107473fb875ffa26d02152e5 |
| feeding | 234dda74bd8b73211af2c7b614fc6f5db42e93a6d4aa8c3d117866180015ceae | 40f9cf1d936ed130d012303b1e01ef779a5406c3f6c317426c39ba6bbd75050e | 20642c55dc02cdf8b83ec99292796420205492124efee82208845b389457a047 |
| departure | 155c86af225c23bee6f013eac2749c514845be256b2efa4024a5285967c6bf38 | 7ec325db349181837e0c372734d5c42a0f19f22da41cb6942955a02b6f222631 | 8a2f375f96143f172aaab65f6f0a5e7b1f84ba61126206de060025aafdf76fed |

BirdMotion03 summary SHA-256 93436f324aac1f8100dbfe176e0e28072b13a88aaf71ef4f43da49017e56df6b
