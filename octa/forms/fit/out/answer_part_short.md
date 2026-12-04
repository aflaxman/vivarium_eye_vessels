# Real layouts through the instrument: the candidate forms fitted, and what the pictures decide (stage 2 of 3)

3 December 2026, 21:29 to 23:48 UTC. Written by the agent that did the work (an AI model). Every run with its
numbers is in `log.md`; paths are under
`/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/forms/fit/`
unless they begin with `octa/`. No test part was opened (Giarratano 31 to 55, the ROSE-1 test folder, OCTA-500). No
note from the coordinator lay in `octa/forms/` at the start, before the fits, or before this text was written.
Names: **W-D17** = the law of I2 (mean of P Weibull variates) with the looks of D17; **W-I1** = the same law with
the looks of I1; **W-light** = the same law with the form that follows the light; **LN-D17** = the specification
as it stands (log-normal law, D17).

## 0. In short

1. **The pictures do not decide between D17 and I1.** Not by the cost: on planted pictures the wrong count of
   looks reaches the truth as well as the right one (cost 0.00 against 0.01; 0.02 against 0.11) and pays with the
   constant (a factor of 1.6). Not by the statistics kept out of the cost: on check regions and on check scans
   a planted form does not come back, because a fitted smoothing that is 0.05 px off moves the width of ridges
   as much as the count of looks does. On real check parts: Giarratano's regions lean to I1 (the renderer
   update's `vl` as it stands and I1 fitted with the limit held are the only two labels within 3 SE in every
   statistic of the table of 4.1), ROSE-1's scans are mixed, OCTAGON's show nothing. The form that follows the light is
   not better and runs to the edges of its boxes.
2. **The law of I2 stands on pictures where they can speak**: on the AngioVue the log-normal form has the
   highest cost in every fit (9.3 against 3.0 to 5.0) and is told from a Weibull truth; P = 1 is the pictures' own
   there (P 2 or 3 cost 1.2 to 4.9 more; the one exception is I1 with the smoothing free, where P 3 costs 0.1 to
   1.0 less). On the Triton (P = 3) the two laws cannot be told apart.
3. **What the fit returns, and with what**: the overlap constant to a factor of 2 (its interval; the point value is softer), the CV
   to +-0.1 to 0.2, the smoothing to 0.05 to 0.1 px. **What it does not return**: the correlation along depth and the limit of looks
   (planted 8 um and 8 came back as 1 to 14 um and 10 to 13; on real pictures their intervals are their boxes).
4. **The numbers** (95 % intervals; section 8): AngioVue CV 0.52 [0.32, 0.60] with D17, 0.50 [0.30, 0.55] with I1, in
   the middle of the raw range; constant 0.23 [0.12, 0.43] and 0.19 [0.11, 0.40]. Triton CV 0.30 [0.23, 0.36] and 0.28
   [0.20, 0.35], inside the raw range; constant 0.59 [0.40, 0.80] and 0.48 [0.29, 0.77]. **The published constants
   (0.32, 0.50) lie inside every interval and stay.** On the AngioVue's real layouts D17's point value is as
   low as I1's (0.20 to 0.23 against 0.18 to 0.27), so the renderer update's fall to 0.14 cannot be read as "I1
   paid back" there (point values only: both intervals are a factor of 2 either way).
5. **These CVs hold with the smoothing at the preset's.** With the smoothing free, as the fit was declared,
   the fit buys the soft edge of wide vessels with smoothing and pays the beading back with the CV, which
   then leaves the raw range (Triton 0.42 to 0.55; AngioVue up to the edge of the box) and breaks other
   statistics on the check eyes. The edge of wide vessels is no handle on the smoothing: every form leaves
   it 2 to 4 um too sharp, and ROSE-1's hand strokes alone soften it by 1.6 to 2.0 um.
6. **Hand layouts and tracer layouts do not agree** (the same 21 regions, the same numbers): the tracer's
   render ridges 1.3 um narrower and 0.035 to 0.04 W dimmer. So a tracer-layout fit (ROSE-1's scans, the Triton,
   the PLEX Elite) asks for +0.07 px of smoothing that is the tracer's and reads the constant low by a factor
   of 1.3 to 2. The constant also moves by a factor of 1.3 to 1.7 per um of the lumen given to a traced line.
7. **What every form misses alike is larger than what sets the forms apart**: on the AngioVue capillaries
   too dim and wide vessels with too sharp an edge (no form reaches the real pictures: cost 3 to 9 where
   planted truths gave 0 to 0.3); on the Triton, at equal length of line, beds too open with 2 to 4 SD too many
   free ends. One miss of the AngioVue's fit scans did NOT repeat on its check scans: capillaries too smooth
   for wide vessels that are too grainy. The wide vessels of ROSE-1's check scans are grainier (0.116 against
   0.097), and there the renderings bead as much or more for their grain than the real pictures do.
8. **The floor**: between the lines of a real layout the lines themselves leave nothing, so the whole real
   floor is the noise model's or vessels no layout holds. In the specification's family a mask on weak
   signal and a black point are the same operation and neither makes the growth of grain (SD of the ring 1.1
   to 1.9 times the pit's; real 2.1 and 2.5); a scale that grows (`scale_per_um`) makes it and overshoots (2.9, 3.4).
   On the Triton the family is right where there is tissue and no vessel: the growth there belongs to the
   vessels, not to the noise.
9. **PLEX Elite**: six scans; constant and CV run to the lower edges of their boxes under every form. Not
   numbers for a preset.
