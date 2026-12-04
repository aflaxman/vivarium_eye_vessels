## 6. What is left of the tell, and how much of it could be the instrument

### 6.1 How the experiment's chain draws a single straight lumen

`code/instrument.py synth`, `out/instrument_synth.json`, pictures `work/synth/`. The scenes are the thin-twigs
verification's (`twigs/verify/code/synth_lumens.network`, called unchanged: a Voronoi bed of capillaries of 6.5
um, 22.8 mm/mm2, round a zone; four wide trunks in the corners; fourteen straight vessels within 12 degrees of the
radius, each lumen once as an artery with a free zone and once as a vein), with the lumens 10 to 40 um; drawn by
the chain as the harness draws a network (form VL), four scenes per device, 32 crossings per lumen, read by
`spokes.measure` at the place of each vessel. Beside it what that verification found for the judging renderer
(`twigs/verify/work/synth_tables_a160.json`).

| lumen (um) | AngioVue: brightness over the plateau | apparent width (um) | width less lumen | stands out | Triton: brightness | apparent width | width less lumen | stands out | judging renderer, AngioVue / Triton: brightness; width |
|---|---|---|---|---|---|---|---|---|---|
| 10 | 0.42 | 18.3 | +8.3 | 0.28 | 0.46 | 17.3 | +7.3 | 0.34 | not rendered |
| 12 | 0.50 | 20.1 | +8.1 | 0.78 | 0.53 | 18.7 | +6.7 | 0.81 | 0.56 / 0.57; 19.6 / 19.5 |
| 15 | 0.58 | 20.9 | +5.9 | 0.97 | 0.61 | 19.6 | +4.6 | 1.00 | 0.63 / 0.65; 20.9 / 19.9 |
| 20 | 0.70 | 23.7 | +3.7 | 1.00 | 0.74 | 22.4 | +2.4 | 1.00 | 0.76 / 0.77; 24.9 / 22.4 |
| 25 | 0.78 | 26.8 | +1.8 | 1.00 | 0.82 | 26.2 | +1.2 | 1.00 | 0.83 / 0.84; 27.4 / 26.4 |
| 30 | 0.87 | 30.5 | +0.5 | 1.00 | 0.89 | 29.6 | -0.4 | 1.00 | 0.92 / 0.91; 31.5 / 29.7 |
| 40 | 0.96 | 39.5 | -0.5 | 1.00 | 0.97 | 38.4 | -1.6 | 1.00 | 0.99 / 0.97; 40.2 / 39.4 |

The bed of these scenes reads 0.33 V and 17.4 um (AngioVue) and 0.34 V and 17.0 um (Triton) by the same counter;
every vessel from 12 um up is followed as a straight spoke (0.88 to 1.00), one of 10 um in 0.72 to 0.78 of the
cases. So: **the chain draws a thin vessel 0.02 to 0.06 of the plateau dimmer than the judging renderer did and as
wide (within 1.2 um); it widens a thin lumen by 6 to 8 um and a wide one not at all** (published for the AngioVue: +5.7 +- 3.2 um
at every calibre, Mo et al. 2016, as the verification cites it; I did not read the paper). A vessel of 12 um
stands out from a clean bed in four cases of five, one of 15 um always.

### 6.2 What real pictures show for the same classes, beside the rendered networks

`code/instrument.py real` and `rendered`: the same counter's records of the real pictures
(`twigs/work/real_spokes.json`: ROSE-1 training folders, 30; OCTAGON, 36; no picture opened here) and my own run
of `spokes.measure` on the first acquisition of the 36 rendered pictures. The 1.2 mm circle, per picture: all
crossings / those that stand out / brightness of those that stand out (over the plateau).

| apparent width (um) | AngioVue: real | as specified | dissolve | branches | Triton: real | as specified | dissolve | branches |
|---|---|---|---|---|---|---|---|---|
| under 18 | 11.8 / 0.1 / 0.70 | 14.2 / 0.0 / - | 19.7 / 0.5 / 0.61 | 18.0 / 0.2 / 0.67 | 17.9 / 0.1 / 0.73 | 19.5 / 0.0 / - | 23.7 / 0.3 / 0.68 | 26.8 / 0.0 / - |
| 18 to 22 | 25.9 / 0.8 / 0.77 | 22.5 / 1.8 / 0.70 | 18.2 / 1.7 / 0.69 | 21.8 / 2.7 / 0.67 | 24.0 / 1.4 / 0.67 | 24.7 / 5.0 / 0.73 | 18.2 / 4.2 / 0.68 | 18.3 / 3.3 / 0.69 |
| 22 to 26 | 12.1 / **3.2** / 0.82 | 16.5 / **10.0** / 0.76 | 13.0 / **9.0** / 0.72 | 13.3 / **7.7** / 0.76 | 11.9 / **4.2** / 0.75 | 13.8 / **9.0** / 0.81 | 11.3 / **7.8** / 0.81 | 12.7 / **9.0** / 0.80 |
| 26 to 30 | 6.5 / 5.0 / 0.87 | 8.8 / 8.2 / 0.81 | 7.0 / 6.7 / 0.81 | 7.2 / 6.5 / 0.81 | 6.1 / 4.5 / 0.85 | 7.3 / 6.5 / 0.87 | 7.3 / 7.3 / 0.86 | 7.5 / 7.2 / 0.87 |
| 30 to 36 | 3.6 / 3.6 / 0.92 | 3.0 / 3.0 / 0.84 | 3.2 / 3.2 / 0.85 | 2.7 / 2.7 / 0.85 | 3.4 / 3.4 / 0.87 | 2.3 / 2.3 / 0.92 | 1.8 / 1.8 / 0.90 | 1.7 / 1.7 / 0.92 |
| 36 and more | 1.1 / 1.1 / 0.90 | 0.5 / 0.5 / 0.97 | 0.3 / 0.3 / 0.98 | 0.3 / 0.3 / 0.97 | 1.9 / 1.9 / 0.94 | 0.2 / 0.2 / 0.96 | 0.5 / 0.5 / 0.94 | 0.3 / 0.3 / 0.96 |
| the bed there: brightness; width (um) | 0.41; 19.6 | 0.40; 18.5 | 0.37; 17.7 | 0.38; 18.3 | 0.39; 18.7 | 0.40; 18.0 | 0.37; 17.4 | 0.40; 17.7 |

- **The excess sits in one class.** Vessels that stand out and look 22 to 26 um wide: 7.7 to 10.0 per rendered
  picture against 3.2 (AngioVue), 7.8 to 9.0 against 4.2 (Triton), in all three networks. From 30 um up the
  rendered pictures have fewer than real ones (3.0 to 3.5 against 4.7; 2.0 to 2.5 against 5.3).
- **By the chain's own map (6.1) a line of 22 to 26 um is a lumen of about 18 to 24 um.** The networks hold, across
  the 1.2 mm circle (six eyes): 7.3 drawn pieces of 25 um and more in every column (a real picture: 9.6 that look
  26 um or wider), 8.9 / 6.9 / 6.4 of 20 to 25 um (as specified / dissolve / branches), 8.8 / 3.0 / 6.8 of 15 to
  20 um and 22.5 / 4.6 / 13.2 under 15 um. **The node table holds 16.2 rows of 20 um and more on that circle, and the candidates keep 14.2 (dissolve) and
  13.7 (branches) of them: by themselves as many as all the vessels that stand out in a real picture (13.7 and
  15.5).** Everything a design draws below 20 um and the instrument shows comes on top: 7.6 pieces in dissolve,
  20.0 in branches.
- **At equal apparent width the chain's vessels are not too bright.** On the AngioVue those that stand out are
  0.06 to 0.10 of the plateau dimmer than real ones of the same width (0.72 to 0.76 against 0.82 at 22 to 26 um,
  0.81 against 0.87 at 26 to 30 um); on Triton they are 0 to 0.06 brighter (0.80 against 0.75; 0.86 against 0.85).
  The thin-twigs verification found the same two signs for the judging renderer.

### 6.3 How much of what is left could be the instrument

Counterfactuals on the records of the rendered pictures (`code/counterfactual.py`, `out/counterfactual.json`; the
rule of `spokes.py` applied again, the SDs of the beds left as they are; no new picture). Vessels that stand out
on the 1.2 mm circle, per picture, six eyes:

| | AngioVue: as specified | dissolve | branches | real | Triton: as specified | dissolve | branches | real |
|---|---|---|---|---|---|---|---|---|
| as rendered | 23.5 | 21.3 | 20.0 | 13.7 | 23.0 | 22.0 | 21.5 | 15.5 |
| the bed as bright and as wide as the real bed (0.41 V and 19.6 um; 0.39 V and 18.7 um) | 22.3 | 18.5 | 18.0 | | 22.8 | 19.8 | 19.7 | |
| the thin ones that stand out (under 26 um of apparent width) 0.07 V dimmer | 21.0 | 19.3 | 17.3 | | 20.0 | 20.7 | 19.3 | |
| both | 19.3 | 17.3 | 15.5 | | 20.0 | 18.3 | 17.8 | |

- **The count of vessels that stand out on the outer circle: about half (dissolve: 53 and 57 % of the excess) to
  two thirds (branches: 71 and 62 %) could be the instrument's**, in two parts. One is measured and has a sign:
  the chain's bed reads dimmer and narrower than a real bed by the same counter (0.37 to 0.38 V and 17.7 to 18.3
  um against 0.41 V and 19.6 um on the AngioVue), which by itself makes a third of the excess. Whether that is the
  instrument (how bright and how wide it draws a capillary) or the bed (its capillary lumen, its density) this
  study cannot say. The other is the uncertainty of 0.07 V in how bright a thin vessel is drawn (the thin-twigs
  verification's figure; the coordinator's note 2 expects a change of 10 to 20 %): another fifth to two fifths,
  **but on the AngioVue the evidence points the other way** (the chain's thin vessels are dimmer than real ones of
  their width, 6.2), so there this part is more likely to add vessels than to take them. On the 1.0 mm circle the
  whole excess of dissolve is inside these two (15.8 -> 12.2 against 12.4).
- **What cannot be the instrument**: 2 to 4 vessels per outer circle (dissolve 3.6 and 2.8, branches 1.8 and 2.3);
  the spokes and straight radial lines, which count courses and not brightness (6.2 and 7.7 against 2.7 and 4.0 in
  dissolve, 5.2 and 6.9 in branches; they did not move with the overlap constant, section 3.1); the links, the
  largest piece and the alignment at equal length of line.
- **The width**: the chain adds nothing to a lumen of 30 um where 2.7 to 6 um are published. With Mo's 5.7 um
  the rows of 20 to 25 um would read 26 to 31 um: the classes of the table above would shift by one, the count of
  those that stand out would not change. The shortage of lines of 30 um and more of apparent width (3.0 to 3.5
  against 4.7) is inside that: the node tables hold 7.3 rows of 25 um and more on the circle.
- **The closed share**: by the harness's own sensitivity runs it does not move with the AngioVue's overlap
  constant (confirmed for both candidates in section 3.1) and falls to the real value on Triton for any network
  if the coefficient of variation of a look is 0.86 and not 0.35. So on Triton the whole of what is left (0.219
  against 0.158 in dissolve) could be the instrument's open number; on the AngioVue, whose number stands on real
  data, it is not the instrument but the bed (section 3.1: the nerve fibre bed and the bed itself).

### 6.4 What would settle it

1. **Brightness over the plateau and apparent width of vessels of known lumen between 10 and 30 um on each
   device**: paired adaptive-optics and OCTA pictures of the same vessels (Mo et al. 2016 had 273 matched segments
   and published only the difference of widths), or a flow phantom with channels of 10 to 30 um. It fixes the
   0.07 V and the widening on which the count on a circle and the classes of width hang.
2. **Counts by lumen on circles about the fovea in real eyes**: how many vessels of 15, 20 and 25 um and more cross
   circles of 0.6 to 1.2 mm, and how long and how branched those of 15 to 20 um are (adaptive-optics montages; the
   confocal flat mounts behind Yu 2010 and An 2020). The node tables hold 14 to 16 of 20 um and more on the 1.2 mm
   circle; whether a real eye holds 10 or 15 decides whether the trees or the instrument are at fault there.
3. **Inside the project**: (a) the fit of the overlap constant and of the law of a look on real layouts (E23),
   then this section again; in particular the brightness and the width of the *bed* by `spokes.py`, which is off
   by 0.03 to 0.04 V and 1.3 to 1.9 um; (b) the same tables on the refined generator with a nerve fibre bed by the
   specification's rule; (c) one measure, by one code on real and rendered pictures, of the side branches of the
   vessels that stand out (over what length a line that leaves a wide vessel stays above the bed): it would say
   whether real pictures have the stubs of dissolve, the branches of branches, or neither.

## 7. The look

`sheets/look_eye6001_triton_both.png` (the 3 x 3 mm field above, the middle 1.2 mm below; also
`look_eye6001_triton.png`, `look_eye6001_triton_middle.png`, and three panels enlarged in `look_big_*.png`): two
real OCTAGON pictures (the eye whose zone is nearest in area to the simulated eye's, 60-69_3_L, and the eye whose
closed share is nearest the real median, 60-69_1_L; Topcon Triton, superficial slab; VARPA group, CC BY-NC 4.0)
beside eye 6001 as specified, dissolve and branches under the chain's Triton preset, form VL, first acquisition.
No ROSE picture. **What follows is my reading, an AI vision model's; no clinician, grader or panel has looked.**

- **The real pictures**: few wide vessels, wavy, many of them running across the field and past the zone, not at
  it; they thin gradually and carry side branches that leave at wide angles and are faint from where they leave.
  The bed is a grainy, patchy mesh of broken lines. The rim of the zone is ragged, a ring of beaded capillaries.
- **As specified** would be given away first by the fans of long, thin, straight, bright lines that run at the
  fovea from every side: the tell this study is about, plain at a glance.
- **Dissolve** no longer has the fans. It would be given away first by its trunks: smooth arcs aimed at the
  fovea that carry almost nothing and stop bluntly well short of the zone, with a few stubs on them; the
  picture between the trunks is bed alone, and the bed is combed towards a round, sharp-rimmed zone. Against the
  real pictures it has too few middling vessels that run across.
- **Branches** has the middling vessels, and at a glance its field is the nearer of the two to a real one. It would
  be given away first by their sameness: wavy side branches of one brightness and one length, evenly spread over
  the whole field, each trunk hairy with them, and a star of them at the end of a trunk (right of the zone). The
  bed between is as dense and as combed as in the two others.
- **The middle 1.2 mm** is the same picture in all three (inside 0.8 mm dissolve keeps the node table from 15 um
  up, and branches reach it thinly): continuous, smooth strands combed round a smooth rim, and one wide vessel at
  the upper left rim, where the real pictures show beaded, broken capillaries and no wide vessel. That is the
  generator's bed, the instrument's capillary and the node table's vessel, not either design.
