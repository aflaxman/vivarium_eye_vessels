
## 5. The faults

Severity: **A** the conclusion does not follow; **B** a wrong number or statement; **C** weak evidence; **D** minor.

| # | sev. | fault | evidence | remedy |
|---|---|---|---|---|
| 1 | A | "The law of I2 stands on pictures where they can speak": the law was chosen by the cost on the pictures the numbers were fitted on, between forms of unequal freedom (3 free numbers against 6; 2 against 4 in the variant), with no log-normal truth planted. On the check parts the order turns round | `out/check_cost.md`: AngioVue check parts, fit:LN-D17 5.52, fit:W-I1 9.29, fit:W-D17 10.67, ne:W-D17 12.80, ne:W-I1 14.81, fit8:W-D17 17.68; lower in 75 to 100 % of bootstrap draws; the variant's own log-normal fit, not rendered by the fit on ROSE-1's check scans, 5.97; regions alone 0.17 to 0.20 against 0.49 to 3.70. The fit's own table 4.2 holds the ROSE-1 numbers. My statistics on the check regions: no difference of the laws under any layout variant. PLEX Elite check scans: log-normal 9.4, ne:W-D17 18.5 | Strike "fitted here on the AngioVue" from D4's evidence, and "the pictures agree with the raw volume" from `presets_fitted.json`; the law rests on the raw volume. If a test on pictures is wanted: equal freedom, a log-normal truth planted beside the Weibull ones, the choice made on a check part named beforehand |
| 2 | A | The entries of section 8.2 and of `presets_fitted.json` ("entry_for_the_specification") pair a CV with a constant, and on the Triton with a correlation along depth, that it was not fitted with. The pair was never rendered. The task's own premise is that these numbers can only be fitted together | `out/prop_cost__giarratano.md`: prop:W-D17 cost 1.14, ridges - 1.35 um (- 6.5 SE); prop:W-I1 2.19, - 0.91 um (- 4.4 SE); the fitted pairs 0.83 and 0.49; spec 1.95 and - 1.36 um. `out/prop_cost__octagon.md`: prop 6.01 and 5.07, the fitted triples 4.63 and 3.64, spec 5.76; judge's beading - 1.37 and - 1.13 SD. @P_ROSE@ | Enter only what was fitted and checked together. If the published constant is to stay: fit the CV (and the correlation along depth) with the constant HELD at it, and hold that one entry against the preset as it stands on a check part |
| 3 | B | Section 8.2, smooth_px of the AngioVue: "on hand layouts the ridges are right at the preset's under I1 (+ 0.2 um as `vl` stands, - 0.25 um fitted)". True at constants of 0.14 and 0.19; at the 0.32 that the same table enters the ridges are 0.9 um too narrow under I1 and 1.35 um under D17 | as fault 2 (the fit's own width statistic on the nine check regions, three seeds) | say at which constant |
| 4 | B | Section 8.2, Triton: "speckle_depth_um 0 to 4 um: no effect". No effect on the cost at the fitted point (1.33 for 1.29 at 4.2 um), but the CVs entered were fitted with 5.8 and 9.2 um; without them the judge's beading on the check eyes falls from - 0.70 to - 1.37 SD (D17, with the constant) and from + 0.08 to - 1.13 SD (I1, constant 0.48 to 0.50) | `out/prop_cost__octagon.md`, `fit/out/fit__triton_3mm__real_noedge.json` | "not decided; the CV is conditional on it" |
| 5 | C | On the AngioVue nothing shows that the fitted numbers are better than the preset as it stands: on the check parts they cost more | `out/check_cost.md`: ne:W-D17 12.80, ne:W-I1 14.81, spec 10.89 (spec the lower in 0.58 and 0.72 of the draws); without the edge 9.28, 12.13, 7.54 | no number of the AngioVue preset on this fit; first resolve fault 9 |
| 6 | C | The variant whose CVs are proposed was defined after the Giarratano check regions had been rendered and read, and with their ridge widths as a reason; on the Triton the variant is preferred to the declared fit with the check eyes as a reason. The answer says "after seeing the declared fit" | fit's `log.md` 22:28 and 22:31; file times: `check__giarratano__hand_w` choose files 22:26 to 22:28, `fit__angiovue_3mm__real_noedge.json` 22:42; `fit__triton_3mm__real_noedge.json` 22:46, `check__octagon__self_w.jsonl` 22:53 | say it as it was; for the next fit name the variant beforehand and keep one part unread (10 of the 20 ROSE-1 fit scans and 14 of the 24 OCTAGON fit eyes were never rendered: they can serve) |
| 7 | B | "A tracer-layout fit reads the constant low by a factor of 1.3 to 2 and asks for + 0.07 px that is the tracer's; a CV lower by a few hundredths": measured as tracer minus hand on real regions, with the hand layout taken for the truth. On two planted truths the constant comes back 1.06 and 1.18 times HIGH (inside its intervals), the tracer's share of the width is 0.5 um (+ 0.03 px), and the CV comes back 0.04 (D17 truth) and 0.07 (I1 truth) lower than on the true layout, under I1 with the planted value outside the interval | `out/circular__d17.md`: CV 0.54, B 0.19 (true layout 0.58, 0.18; planted 0.52, 0.23); `out/circular__i1.md`: CV 0.39 [0.32, 0.46], B 0.25 (true layout 0.46, 0.21; planted 0.50, 0.19); traced minus true - 0.52 to - 0.55 um (3.9 and 4.2 SE) | do not correct a fitted constant by a factor for the tracer; say that the CV of a tracer-layout fit may be 0.04 to 0.1 low; + 0.03 to + 0.07 px for the layout's share of the smoothing |
| 8 | C | An "SE of the pairs" understates the noise of the free ends and of the closed share: the pictures of one seed share something (the floor's field is the same array in every region of 91 px), and scans were rendered with one seed | the fit's own rows: the nine-region mean of one label moves from seed to seed by 0.36 free ends per mm and 0.018 of closed share (ne:W-D17 0.128, 0.133, 0.093; every label lowest at seed 3); mine: 0.59 per mm and 0.033 | three seeds and more on scans too; the seed in the error; the 2 to 4 SE statements about these two statistics are not to be leaned on |
| 9 | C | The grain of wide vessels carries the difference of the laws, P, the limit of looks and the correlation along depth, and it is not known: 0.097 on ROSE-1's fit scans, 0.116 on its check scans; the fit's surface of it reads 1.1 to 1.5 SD high at four planted points of four; pieces of one lumen stand for wide vessels | fit's `log.md` 22:48 and 23:46; `out/check_cost.md`; @GRAIN2@ | measure it on all 30 training scans with wide vessels laid out as strokes; render at the fitted points instead of reading the surface |
| 10 | C | The planted truths went through the variant with the smoothing held at its TRUE value; the real fit holds it at the preset's. Even so the Triton's planted CVs came back 0.04 and 0.10 low and its constants a factor of 1.45 to 1.5 high, two of two | fit's `log.md` 23:36 | plant a truth whose smoothing is not the held one; carry the bias into "inside the raw range" |
| 11 | D | "What carries over [to the PLEX Elite]: the log-normal law has the highest cost there too": on the six fit scans; not on the six check scans | `out/check_cost.md`, AROMA | strike |
| 12 | D | `vl` as it stands is called one of "the only two labels within 3 SE" on check regions and scans; `vl` and every display were fitted by the renderer update on statistics that pool the fit and the check parts | `octa/round2/judging/render/real_reference.py`, `update/fit_core.py` | say that `vl` is not out of sample there |
| 13 | C | The sign of "capillaries too dim or too bright" depends on the measure of the ridges (the fit's + 0.75 SD on a brighter set of ridges, mine - 0.02 to - 0.03 over every crest above 0.15 W on the same twelve eyes; the cut at equal length, which both measure, agrees: 0.006 to 0.013 W lower in the renderings); half resolved by me. It decides what the Triton's shared miss is: by my measure 1 um more of thin lumen (or a constant lower by a factor of 1.35) meets the brightness AND takes the excess of free ends from 3.1 to 4.5 per mm down to 0.2 to 2.2 (four eyes, one seed) | 2.2, 3.1; `out/mine__octagon__self_w__variants.md` | before a constant, or a verdict on continuity, is read from the brightness of ridges: say which ridges a measure takes, and hold two measures against a planted picture with dim lines beside bright ones |
| 14 | D | The Triton's interval of the constant under D17 ends at the edge of its box (0.80) | `fit__triton_3mm__real_noedge.json` | a wider box, or say so |

Not a fault of the fit, but not looked at by it: what the proposed numbers do to pictures of networks (3.5).

## 6. Before the specification is changed

1. **D4 may change on the raw volume's evidence, and has to say that this is its only evidence.** The sentence
   that pictures agree goes out (fault 1).
2. **No number of the AngioVue or Triton preset changes on this fit.** The Triton's CV stays where it is (0.30):
   the fit returns it, with two planted biases toward low values (the variant's own, 0.04 and 0.10; the tracer
   layout's, 0.04 to 0.1), so that the pictures allow 0.30 to about 0.45. The AngioVue's CV under the new law has to be written so that the picture stays the one the preset
   made: on the check regions Weibull at 0.52 with the published 0.32 is the same picture, to my statistics of
   thin vessels, as the log-normal preset at 0.45 with 0.32 (2.1); its wide vessels are less grainy (on the ROSE-1
   check scans 2.6 SD too smooth by the judge's grain where the preset has 0.2), and whether that is right
   waits for point 4. A CV does not carry from one law to the other: at the same CV and constant the Weibull
   look beads 15 % less and is 0.03 W brighter (3.2).
3. **A pair of numbers that is entered has been fitted and checked as a pair** (fault 2): for each device one
   fit with the constant held at the published value, CV and correlation along depth free, the variant and the
   check part named beforehand, the result held against the preset as it stands on that part.
4. **The grain of wide vessels on the AngioVue** (fault 9) before anything is decided by it: all 30 training
   scans, wide vessels as strokes, renderings at the fitted points.
5. **Networks before presets** (3.5): the proposal's numbers on round 3's networks @E_SIX@ The CV of the forms
   that render networks must not be moved to the real-layout fit's until the networks hold what makes most
   of the beading of a real layout (the fit of stage 1: 58 to 85 % of the judge's beading of a real layout is not
   speckle), or the pre-training pictures lose beading and close.
6. **The lumen of a traced line** stays a nuisance in every interval of a constant (a factor of 1.35 per um), and
   the kind of layout at most a factor of 2 (on planted truths none); the specification should carry both sentences of 8.3 in the narrower
   wording of section 4.
7. Seeds in the errors (fault 8), and two acquisitions of one eye where a data set has them: the fit names this
   itself.
8. **The floor of network pictures** before `scale_per_um` goes into a preset for networks: with `vl`'s display the
   floor of round 3's networks is @FLOOR@ SD too high, with version 1's @FLOOR1@
   (3.5); line 10 of section 4 says why that is to be expected.

## 7. The limits of this check

- Ninety minutes. Small parts: 9 regions, 12 eyes, 10 scans; one seed on scans, three or four on regions.
- My statistics are other definitions than the judge's and the continuity measures', so my numbers are not
  theirs; they hold no edge of wide vessels; the grain of wide vessels was added late and planted on straight
  bars only. My brightness of ridges and the fit's have opposite signs on the OCTAGON check eyes; I found that
  they take other ridges and that the cut at equal length agrees, not which is the better measure (fault 13).
- I did not run the fit again: its surfaces, minima and intervals are read from its files, which agree with
  its text. Its cost on the check parts is computed from its rows, with one seed a scan; the bootstrap draws
  pictures and not seeds.
- The circular test was run on regions only, with two truths, by a grid of 5 x 5 and two statistics of mine;
  not on a scan, not on the Triton, not with the fit's own cost.
- The log-normal truth (3.2) was planted on regions only and fitted with my statistics of thin vessels; the
  fit's statistics of wide vessels on scans, where it sees the law, were not planted by me.
- Networks: @E_LIMIT@ one seed, the display of `vl` for the proposal, the fit's rows of the real pictures as the
  reference (not the measuring judge's whole panel of statistics, not a panel of people).
- The layout variants on the Triton ran on four check eyes with one seed.
- Stage 1's tool was used and not tested again; what I can say of it is that my renderings return the fit's
  check rows (0.83, 0.49, 0.17, 1.95).
- Not done: the deep slab; the PLEX Elite beyond counting eyes and reading rows; a second device with hand
  layouts; the wide-vessel statistics of the fit (grain, edge) on planted pictures of my own; a second seed on
  any scan.

## 8. Files

All under `octa/forms/verify/`: `verify_answer.md` (this), `log.md`, `code/` (`mystats.py`, `test_mystats.py`: my statistics and
their planted answers; `run_mine.py`, `analyse_mine.py`, `analyse_variants_octagon.py`: real pictures and renderings of a check
part; `check_cost.py`, `prop_cost.py`: the fit's cost on the check parts; `circular.py`, `analyse_circular.py`: the planted fits;
`net_forms.py`, `analyse_net.py`, `make_e.py`: the networks; `marks.py`, `make_marks_e.py`, `assemble.py`: this text from its parts;
`run.sh`, `spool.sh`, `jobs.txt`: the queue, one job at a time), `out/` (`planted_mystats.json`; `mine__giarratano__hand_w*`,
`mine__octagon__self_w*`: rows (`.jsonl`) and tables (`.md`, `.json`); `check_cost.md / .json`; `prop_cost__*.md`; `circular__*.jsonl /
.md / .json`; `net__*.jsonl / .md / .json`, `net_table.md`; `extra_forms__*.json`: the labels `prop:`; `job_N.log`, and the parts of this
text).
**ROSE-1.** @ROSE_FILES@ Outside that folder ROSE-1 appears as means over scans and costs only (`out/check_cost.md`,
`out/net__angiovue_3mm.md`, @ROSE_OUT@ this text, the log). No image, label or per-pixel array of ROSE-1 was written
anywhere by me; the test folder was not opened.
