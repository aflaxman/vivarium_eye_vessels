# Instrument specification version 3: every change against its evidence

4 December 2026, 02:50 to 03:20 UTC. Written by the reviewing agent (an AI model), who did not write the text.
Reviewed: `design/instrument_v3/instrument_spec_v3.md` (4,701 lines), `changes.md` (62 rows), `not_taken.md`
(30 entries). Nothing of the colleague's files was changed; everything of mine is under
`design/instrument_v3/review_evidence/` (`review.md`, `log.md`, `findings_notes.md`, `code/unit_v_depth.py`).
All paths below are under
`/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/`
unless they begin with `/`. Coordinator notes read: `NOTE_FROM_THE_COORDINATOR_0220.md`, `_0245.md`,
`LAST_CHECK_RESULT.md`; none newer lay in the folder at 03:14 UTC.

Severity as the task has it: **A** wrong or stronger than its evidence; **B** cannot be built as written, or
contradicts itself, the built code or the other specification; **C** unclear or incomplete; **D** small.

ROSE-1 (Ma et al. 2021; Hao et al. 2022; doi:10.5281/zenodo.12775880): this review quotes means over parts of
its training folder and nothing else of it. Raw volume (Jie, Ruiz Lopera, Bouma, Uribe-Patarroyo, figshare
2026, doi:10.6084/m9.figshare.30334420.v1; bioRxiv 2026, doi:10.64898/2026.09.30.755749): numbers only.

## 0. The verdict in brief

**Can be built from after the findings are worked in.** The text follows its checks closely: the numbers of
the new parts that I held against the file each cites (3.4, 3.7, 3.8, 3.9, 3.15, 4.6, 4.7, 6.5, 6.7 to 6.10,
8.8, 8.10) are there, in the check's wording where a check exists, but for the ones named below; the six
presets of the built core hold the numbers of the tables; nothing unchecked is entered as a number; no
gendered pronoun, no composite score, no ROSE picture. What does not hold:

1. **The check parts that 4.3 names as unread are not** (R1). Five of the ten ROSE-1 scans and six of the
   fourteen OCTAGON eyes were rendered by the forms experiment (its first look, its probe of the kind of
   layout, its probe of the floor) and held against their real pictures. What is truly unread is five scans
   and eight eyes.
2. **The split of the ROSE-1 folder decides the law of a look before a rendering is made** (R2). The real
   grain of wide vessels, the statistic that carries the law, is 0.107 on the fit part and 0.096 on the check
   part as named; the Weibull forms rendered 0.093 and the log-normal forms 0.114 to 0.121. The forms check
   said that the half of the scans that is asked decides the answer; the procedure asks the smooth half.
3. **The joint fit can still enter numbers that were not fitted or checked together** (R9), by two of its own
   steps, and **a form can replace the preset's without being separated from the preset's form at equal
   freedom** (R11). The count of looks is confounded with the lumen given to a traced line, which the planted
   truths cannot see (R12).
4. Three statements are stronger than their evidence or stale: the preprint "could not be read" (it was; the
   text itself quotes it in 3.4) (R3); "0.14 is the looks of I1 being paid back, not a constant of the device"
   (an unchecked reading; the checked fit's point values speak against it) (R4); the cause of the low beading
   and of the closed beds on networks written as the network's, where the checks call it a hypothesis or
   name three causes (R5). Two more leave something out (R6, R7).
5. Two things cannot be built as written: the tail by calibre (its formula caps the weight at 35 um, the
   weights quoted beside it are those without the cap) (R8), and step 5 of the fit, which two paragraphs of
   3.9 describe differently (R10).

Packages C, 6, 7a, 8a and 10 can start once R8 and R10 are settled (two sentences each). The code of package
9 can start; its procedure must not be **run** before R1, R2, R9, R11 and R12 are worked in.

What came out again when I ran it (section 7): the unit V with a correlation along depth by the text's own
construction (1.961, 1.717, 1.548 for the raw check's 1.96, 1.72, 1.56), the reach of a displacement (17, 21,
16, 23, 17, 19), the shifts of the surfaces for seed 11, the counts of the built core (28 fields; 74 and 78
entries; 23, 4, 1, 1 numbers on all 39 scans; 36 and 35 entries that name OCTAGON, 14 UT-FSOCTA), the
constants at 6 mm, every number of 6.5 and 6.7 in the sets README, every real and rendered number of 8.8.

## 1. Findings

| # | Sev. | Where | Finding | Evidence | Remedy, in words for the text |
|---|---|---|---|---|---|
| R1 | A | 4.3 "Check parts, named now" (lines 2137 to 2154); D18 (c) (line 152); R25 (line 4544); `changes.md` row 39 | The text defines unread ("no rendering of a layout of the picture exists, and no fit has held a rendering against it") and names ten ROSE-1 scans and fourteen OCTAGON eyes. Five and six of them were rendered and held against their real pictures. | Search of the identifiers in every `*.jsonl` under `forms/` and `restricted/forms/` (identifiers only). ROSE-1: `train_02`, `05`, `08` in `forms/out/first_look__rose1__{hand,hand_w14,self,self_w}.jsonl` (six scans 01, 02, 04, 05, 07, 08); `train_08`, `23` in `restricted/forms/fit/check__rose1__self_w__kind.jsonl` and `check__rose1__hand__kind.jsonl` (labels `fit8:W-D17`, `fit8:W-I1`, each also `+1um`); `train_05`, `20` in `restricted/forms/fit/floor__rose1__self_w.jsonl` (variants `3.9 (version 1)`, `vl`, `black point`, `cut 0.25`). OCTAGON: `10-19_1_L`, `10-19_2_L`, `20-29_1_L`, `20-29_2_R` in `forms/out/first_look__octagon__*.jsonl`; the first three also in `forms/out/planted__octagon__*.jsonl`; `30-39_1_R`, `60-69_1_R` in `forms/fit/out/floor__octagon__self_w.jsonl`. 28 of 36 OCTAGON eyes are in some row file. The forms check's "10 of the 20 ROSE-1 fit scans and 14 of the 24 OCTAGON fit eyes were never rendered" counts the design files only, and the writer's log (02:04) names the parts "from splits.json and the design files". AROMA: no row file holds any of the 30. | "Check part of A3: `train_11`, `14`, `17`, `26`, `29`. Check part of T3: `30-39_2_R`, `30-39_2_L`, `40-49_1_L`, `40-49_2_L`, `50-59_1_L`, `50-59_2_R`, `60-69_2_R`, `60-69_2_L` (both eyes of two subjects that were never rendered and four fellow eyes of fit eyes). The forms experiment rendered more than its design files hold: its first look (ROSE-1 `train_02`, `05`, `08`; OCTAGON `10-19_1_L`, `10-19_2_L`, `20-29_1_L`, `20-29_2_R`), its probe of the kind of layout (`train_08`, `23`, under two fitted forms) and its probe of the floor (`train_05`, `20`; `30-39_1_R`, `60-69_1_R`); those eleven go to the fit parts. A list of a check part is made by a search of every row file of every experiment, and the report of a fit carries that search." And say what five scans and eight eyes can carry: with them condition (a) can refuse and can hardly pass; if that is the case for A3, the preset stays and question 10 says so. |
| R2 | A | 4.3: table of the parts, step 0, steps 7 and 8; 8.1 (line 3306); 4.7 (line 2325) | The statistic that carries the law differs between the parts as named, in the direction that favours one law. Step 0 writes "0.097 on one part of the training folder and 0.116 on the other", which a reader takes for the two parts of this procedure; they are the forms experiment's. And the binding item 4 of the forms check (all 30 scans, wide vessels as strokes, renderings at the fitted points) is narrowed to the 20 scans of the fit part. | Part means of `wide_grain_cv` in `restricted/forms/fit/real__rose1.jsonl` (the forms experiment's rows of the real pictures; means only): all 30 scans 0.103 (SD 0.025); forms fit list 0.097; forms check list 0.116 (SD 0.038); **fit part of 4.3 0.107 (SD 0.029); check part of 4.3 0.096 (SD 0.010)**; the five scans of R1 0.098. `forms/verify/verify_answer.md` 3.4: the Weibull forms render 0.093 on the check layouts, the log-normal forms 0.114 to 0.121; "the half of the scans that is asked decides the answer". The check part of 4.3 is ten scans of the half on which the Weibull forms won in sample. Reading the real grain of all 30 scans renders nothing, so it does not break "unread" as the text defines it. | In step 0: "the grain of wide vessels is read on all 30 scans of the training folder (a reading of real pictures; no layout is rendered), and the report gives it for the fit part and for the check part: by the forms experiment's rows it is 0.107 (SD 0.029) and 0.096 (SD 0.010), where the Weibull forms rendered 0.093 and the log-normal forms 0.114 to 0.121." In rule 8: "The law of a look is chosen by this check only if the real grain of wide vessels of the fit part and of the check part agree within two standard errors of their difference; if they do not, the law is 'not decided', and only a candidate with the preset's law may enter." |
| R3 | A | Preamble (lines 58 to 62); `not_taken.md` entry 11 | "Neither the experiment nor its check could read the preprint ...: the lateral scale ... is taken from the record alone." The preprint was read, and 3.4 of the same text quotes it. | `design/NOTE_instrument_amendment_1905.md`, addition of 22:00 UTC (the task: later additions hold): the owner supplied the PDF; 9.2 x 9.2 degrees, 512 A-lines, 240 places, four repeats 5.12 ms apart, spot 13 um at e^-2 (FWHM 7.7 um): 5.24 um per A-line and 11.2 um per place, so the 5.35 and 11.4 um that the experiment assumed hold to 2 %; the paper's own "5.5 x 5.5 mm" contradicts its angle and is not followed. `rawlaw/NOTE_FROM_THE_COORDINATOR_2200.md` says the same. Line 979 of the text: "the authors state a spot of 13 um at e^-2, 7.7 um FWHM". | "The experiment and its check could not open the preprint; it was read afterwards (the owner supplied it). By the authors' scan geometry the volume has 5.24 um per A-line and 11.2 um per place: the 5.35 and 11.4 um that every calibre, the beam and the tail by calibre were measured with hold to 2 %. One sentence of the paper (a field of 5.5 x 5.5 mm) contradicts its own angle and is not followed. Its split-spectrum comparison uses 11 bins of a normalised bandwidth of 0.28: the 'eleven overlapping bands' of this text." In `not_taken.md` 11 strike "and the lateral scale ... could not be read from its preprint". |
| R4 | A | D5 (line 139): "The 0.14 that the renderer update fitted for the AngioVue is what a capillary with 1.3 looks needs to be as bright as a real one, not a constant of the device"; 3.4 (lines 991 to 994): "a fit then pays the difference back through the constant" | A reading of an unchecked experiment, on a probe network, written as settled; the fit that was checked gives point values that speak against it as a rule. | `round2/judging/render/update.md` lines 32, 155 to 156, 812 to 815: "probably I1 being paid back", "nobody has checked it". `forms/fit/fit_answer.md` 3.1, point 3 (its numbers are those of its files, by the check): "By its point values I1 does not ask for a lower constant than D17 on real layouts (0.18 to 0.27 against 0.20 to 0.23), where the planted twins differ by a factor of 1.6"; the log-normal form with D17 asks for 0.11 to 0.17. `forms/verify/verify_answer.md` 3.3: "the other half of the reason is the lumen, which nobody knows". | "The 0.14 that the renderer update fitted for the AngioVue under I1 is no constant of the device. The update reads it as the looks of I1 being paid back: on its probe network the published constant gave the real ridge brightness with the looks of D17 (unchecked). On real layouts the fit did not show that: its point values under I1 are not lower than under D17 (0.18 to 0.27 against 0.20 to 0.23), though its planted twins differ by a factor of 1.6, and the log-normal form with D17 asks for 0.11 to 0.17. Why every fit returns less than 0.32 is open: the constant, the lumen given to a traced line, or the count of looks." |
| R5 | A | 8.6 item 19 (line 3532: "because a network has less beading of its own"); 4.3, last rule (line 2253: "and a network has less of it"); 4.6, row `angiovue_3mm` ("closed share 0.39 for 0.08: the last is the network's"); `not_taken.md` 28 | A cause that the checks call a hypothesis, or one of three causes, is written as the fact. 3.7 (line 1407) and 8.8 (lines 3628 to 3632) have it right; these four places do not. | `forms/verify/verify_answer.md` 3.5: "Reading (a hypothesis as to the cause, a finding as to the fact)"; the 58 % and 85 % are stage 1's and were not made again; what a rendering of a network keeps of its beading with the speckle off was measured by nobody. `continuity/verify/verify_answer.md` section 0: the open look of a real bed "needs the display of the export, an instrument that breaks and dims a capillary more than the specified chain does, and a superficial slab that holds less than the networks hold". 8.8 of the text itself: "The share ... which is the network's and the share which is the instrument's is not separated by any experiment that was checked." | Item 19: "... (four eyes, one seed). The forms check's reading, a hypothesis as to the cause: a real layout carries most of its beading without speckle (58 % on regions, 85 % on Triton scans, stage 1's numbers), and a network has less. What a network's rendering keeps with the speckle off has not been measured; package 11 measures it." 4.6: "... the bed far too closed (0.39 for 0.08); how much of that is the network's and how much the chain's is not separated (8.8)." 4.3: "... and a network is thought to have less of it (a hypothesis, 3.7)". |
| R6 | A | 4.6, row `plex_3mm`: "nothing fits the six check scans" | Not the check's wording, and it leaves out what the check's table says of the preset itself. | `forms/verify/verify_answer.md` 3.4, column "AROMA, 6 check scans": the preset as it stands 39.08; the fitted forms 3.14 (`fit:W-I1`) to 19.66; `vl` 25.84. 3.6: at constants of 0.21 to 0.35 the ridges are too dim in 16 of 18 cases, in six eyes of six; "'the log-normal law has the highest cost there too' is not carried by the check scans". | "On tracer layouts of six fit scans the constant runs to the lower edge of its box under every form, in six eyes of six (ridges too dim even at 0.21 to 0.35, where the preset has 0.55), and the fitted CVs (0.15 to 0.23) lie under what raw data allow for the estimator. On the six check scans the preset as it stands costs 39.1 by the fit's cost, the fitted forms 3.1 to 19.7: of all labels the preset is the farthest from real pictures of its device. No entry all the same (one depth for every line of a slab with three beds: a hypothesis; six scans, one seed)." Question 4 should carry the 39.1. |
| R7 | A | 6.8, "What they found of the graders" (lines 2893 to 2904); 6.5, row `policy_deep` (0.89, 0.46, 0.06); 6.7 (areas under the curve 0.976 and 0.828) | Measurements of what graders mark that the check lists as not checked are given as findings "which the policies of 6.5 are to follow". | `grader/verify/verify_answer.md` section 7: "Not checked: his measurements of what graders mark (the curves by brightness and width, line ends, offsets, the border reading)". `round2/judging/transfer/verify.md` section 8: "The second rule's two numbers were made again from the set maker's stored profiles, not from the real pictures"; its 4.3: the form of the rule "was also chosen on those labels". The border numbers (0.181, 0.206, 0.226) are the check's own (its 2.5). | Head the list: "By stage 1 of the grader experiment, not made again by its check, so hypotheses for a policy until package 9 has measured them with the package's code:". In 6.7 after 0.828: "(the set maker's; the transfer check made the two numbers again from the stored profiles and nothing else)". |
| R8 | B | 3.8, the weight by calibre (lines 1463 to 1476); T-A11 | The formula has `min(1, ...)`, which holds the weight at `tail_weight` from 35 um on; the weights quoted beside it are those without the cap. A builder cannot know which is meant, and T-A11 ("the weight of 3.8 for its calibre within 5 %") passes neither or both. | Computed: with the cap 0.406, 0.540, 0.610, 0.610 at 19.4, 28.9, 37.5, 47.0 um; without it 0.406, 0.540, 0.635, 0.718 (the text: 0.41, 0.54, 0.64, 0.72); 0.160 at 6.5 um either way. The evidence that the option is for rises to 47 um (`rawlaw/verify/raw_verify.md` 2.3: 0.47, 0.48, 0.61, 0.71). | Strike `min(1, ...)`: "w = `tail_weight` x (1 - exp(-d / h0)) / (1 - exp(-35 / h0)): 0.41, 0.54, 0.64, 0.72 at the four calibres, 0.16 under a capillary of 6.5 um, and it tends to `tail_weight` / (1 - exp(-35 / h0)) = 1.005 for the widest vessel." T-A11 then names 0.635 at 37.5 um and 0.718 at 47 um. |
| R9 | B | 4.3, rule of a fit ("a number is never entered beside a value of another number that it was not fitted with") against step 5 ("it stays at the preset's value, whatever the minimum says") and step 9 (steps 3 to 7 "are run again under it") | Two steps re-create the forms fit's fault 2. (i) A number that is "not decided" is put back to the preset's value while the other numbers keep the values they were fitted beside the minimum's: `looks_max` and `speckle_depth_um` were exactly such numbers (interval = box; planted 8 um and 8 came back as 1 to 14 um and 10 to 13). (ii) After the one check the display, the noise and the tails are fitted again: the preset that enters is not the one that was checked, and the check part may be read only once. | `forms/verify/verify_answer.md` fault 2 and section 6, item 3; `rawlaw/verify/raw_verify.md` section 3 ("the unit V and the capillary's brightness both move with `speckle_depth_um`"); `forms/fit/fit_answer.md` line 28. | Step 5: "... is 'not decided': the fit is run again with that number held at the preset's value, and the frozen numbers of a candidate are those of that last fit; nothing is frozen beside a value it was not fitted with." Step 9: "After steps 3 to 7 the four statistics of step 2 and those kept out are measured again on the fit part. If one has moved by more than 0.5 SD between real pictures from the frozen candidate's, the preset is not entered: the set that enters is the set that was checked, within that tolerance." |
| R10 | B | 3.9, lines 1613 to 1615 (kept from version 2) against lines 1656 to 1662 and 4.3 step 5 | "the fit of step 5 gets the ring round the zone and the whole picture as explicit statistics ... if core and ring cannot be met together" stands eight lines above "the places between the lines of the ring ... are reported beside them and are not in the cost" and "if core and slope cannot be met together". | The two paragraphs; `forms/verify/verify_answer.md` section 4, line 10. | In the kept sentence: "So the straight line is kept. Version 2 gave the fit of step 5 the ring and the whole picture as statistics; version 3 fits on vessel-free tissue and reports the ring (below)." |
| R11 | C | 4.3, rule 8 (a) and the last sentence of rule 8 | Each candidate is held against K0 alone: nothing free against three free numbers. A candidate of another form can enter while the check part does not separate it from K1, the preset's own forms with the same numbers fitted again: the gain may be the fitting, not the form. That is the forms check's fault 1 (forms of unequal freedom) in the entry rule. And eight candidates (two variants of four) are held against one small part at 90 % each, with no word on the chance that one passes by chance; "the one with the lower cost" then picks a form on a difference that nobody tested. | `forms/verify/verify_answer.md` fault 1 and 3.4 (log-normal lower in 75 to 100 % of draws on one half, higher in sample on the other); 3.2 ("on regions the Weibull form reaches a log-normal truth as well as a Weibull one and pays with the CV"). | "(a') A candidate whose law or whose rule of the looks is not the preset's enters only if its cost on the check part is also below that of K1 (K2 for a change of the law under `at_least_one`) in at least 90 % of the draws; otherwise K1 enters if it passes, and the form is 'not decided'. The report gives, beside every verdict, the number of candidates that were held against the part." |
| R12 | C | 4.3, "Real layouts" (lines 2167 to 2174) and the procedure | The lumen of a thin line of a layout comes from a curve that the model made ("the lumen that the model gives that excess"); the text does not say under which form the curve is made, nor that it is one curve for every candidate. One micrometre of that lumen moves the brightness of ridges by 0.025, twice what parts the two rules of the looks, and "the regions lean to I1" did not survive + 1 um. Planted truths share the layout's lumens and cannot see this; with `overlap_b` held the fit cannot absorb it. | `forms/tool_answer.md` lines 144 to 155 (`out/width_curve.json`); `forms/verify/verify_answer.md` 3.1 and section 6, item 6. | "The curve from ridge width to lumen is made once, with K0, before the fit, and is the same for every candidate. The check is run three times: on the layouts as built and with every thin lumen 1 um smaller and 1 um larger. A rule of the looks other than the preset's enters only if it passes on all three; otherwise the count of looks is 'not decided'." |
| R13 | C | 4.3, "Real layouts" and step 0 | How a wide vessel of a real layout is laid out is not said. The forms fit laid it as pieces of one lumen ("too sharp an edge", the text says), and the forms check asks for strokes before the grain decides anything; step 0 turns "strokes" into a way of reading real pictures. The grain of wide vessels is in the cost of step 2. | `forms/verify/verify_answer.md` fault 9 ("pieces of one lumen stand for wide vessels") and section 6, item 4; `forms/fit/fit_answer.md` 5.1 and 5.3 (strokes of changing width against pieces of one lumen: 1.6 to 2.0 um of edge). | "A wide vessel of a layout is a stroke whose width follows the vessel along its course (from the wide mask of the picture), not pieces of one lumen; the planted truths of step 5 say what the grain of such a stroke returns." |
| R14 | C | 4.3 step 4, last sentence | Of the forms check's remedy for its fault 13 the text has the first half (say which ridges a measure takes) and not the second (hold two measures against a planted picture with dim lines beside bright ones), while "capillary ridges over V" is one of four statistics of the cost. | `forms/verify/verify_answer.md` fault 13 and 2.2 (opposite signs on the same twelve eyes). | Add to T-F2: "the measure of ridge brightness of the cost is held against a planted picture with dim lines beside bright ones, and the report says which share of the planted lines it took." |
| R15 | C | 6.10, row `policy_thick`, `policy_thin`; 6.5 "What has run"; `not_taken.md` 22 | The row quotes the grader check ("keep the labels before ... until a label is ahead of them") and does not say that the start values of `POLICIES` are not those labels: they are version 2's rules, which no training has used. And the `Policy` record cannot draw the round 2 rules (a quota; a stroke joined with a footprint), though the same row wants a training "against the round 2 rule on the same pictures". The coordinator's summary allows version 2's labels as start values; the text has to say what follows. | `grader/verify/verify_answer.md` section 6, item 3; 2.4 (the label before is ahead of every label read from the picture at a real threshold: 0.699 against 0.695 and less). | "The start values of `policy_thick` and `policy_thin` are not the labels that the grader check says to keep: those are the round 2 set maker's, which `labels.py` does not draw (a quota, 6.5). Until the planned experiment has run, a `rose1_svc` folder of this chain carries labels that no training has used, and its rows are not rows of the label before. The comparison 'against the round 2 rule' is made with the set maker's code outside the package." |
| R16 | C | 11, question 1; 4.3 step 0 | "the Edinburgh regions (22.3)" has no part. By 8.4 (lines 3271 and 3405) it is over all 55 regions, 25 of which are the test part, and the question asks which number the capillary model is set against. Step 0 measures again only what was quoted "from all 39 scans". | Lines 3271, 3405, 4566; the rule of the task (every real number with its part; test parts shape nothing). | "... or the Edinburgh regions (22.3 over all 55 regions, 25 of them a test part; to be measured on regions 1 to 30 before anything is set against it)?" Step 0: "... from all 39 scans and from all 55 regions, measured again on the fit part of the folder and on regions 1 to 30". |
| R17 | C | 3.7, "The count of looks", last sentence ("What would decide") | The raw check's own route to a decision is left out: a synthetic through an instrument. | `rawlaw/verify/raw_verify.md` fault 1, remedy: "a synthetic through an instrument (lumens of 5 to 8 um that do not fill the beam, the device's split, its static floor, blood as bright against tissue as the device sees it) read as brightness against a wide vessel; `code/vq5.py` is a first step". | Add it as a third thing that would decide, named as the raw check's and as not run. |
| R18 | D | (a) 8.9 (line 3646); (b) section 0, D4, D5, D6; (c) 4.3 second variant; (d) 6.5 and 7.4; (e) 8.10 (lines 3688 to 3691); (f) 3.7, row `speckle_pairs`; (g) 3.7 (line 1166); (h) T-A21; (i) T-A23; (j) `changes.md`, `not_taken.md` | (a) "196 trainings are planned": 180 trainings and 16 readings of saved networks; and at 03:02 UTC its table held 53 of 196 jobs (unchecked; still no evidence). (b) Real 0.556, 0.407, 0.177, 0.098 and 13.8 mm/mm2 stand without their part (all 39 scans), while line 98 says that every real number names it. (c) The box of `overlap_b` ends at 0.80, where the Triton's interval ended in the forms fit (its check's fault 14: "a wider box, or say so"). (d) The start values and spread targets of the labels (`expected_level` 0.7 for a stroke of 1.6 px; the ring's 25, 47, 63 px; quartiles 7.65 and 12.3; 225 to 1,582 px) are from all pictures of each set, test parts among them, and are marked nowhere as D18 (a) marks the presets'; the README sentence on test data names the ROSE-1 test folder and not regions 31 to 55. (e) Two validation numbers of simulated sets on ROSE-1 and Giarratano stand without the note that those parts are not clean for pictures. (f) "Repeats less one" is three neighbouring pairs, worth 2.0 to 2.3 independent ones (P 2); P 3 stands for all six pairs (2.7 to 3.4): the raw check asks that a preset say which. (g) "as well a gamma or a log-normal law" is the answer's for three pairs (0.015, 0.020), not derived again; for one pair the check has the log-normal at 0.059 against 0.007 to 0.011. (h) T-A21 holds the construction against nothing outside itself. (i) For `angiovue_3mm` 4 s + 0.5 is 15.995: a hair from another reach. (j) Both companion files quote numbers of ROSE-1 and of the raw volume without either citation. | (a) `eval/few_dev/addendum.md` line 73; `results.md` (03:02). (c), (f), (g) the checks named. (h) `code/unit_v_depth.py`: 1.961, 1.717, 1.548 (Weibull 0.60, `plus_one`, 0, 11, 18 um); 1.741, 1.544, 1.410 (log-normal 0.45). (i) computed from the built presets. | (a) "180 trainings and 16 readings of saved networks (196 jobs)". (b) "(all 39 scans)" after each. (c) 0.08 to 1.2, or "an interval that ends at an edge of its box is 'not decided'". (d) `POLICY_EVIDENCE` marks them, a test lists them, the README names regions 31 to 55. (e) add "(a validation part that is not clean for pictures, D18)". (f) say it in the row. (g) "(the answer's, for three pairs; not derived again)". (h) "and is 1.72 and 1.55 within 0.02 for the Weibull law at 0.60, `plus_one`, 8 looks, at 11 and 18 um (the raw check's model volumes and a second implementation)". (i) T-A23 takes the end of the filter from the code that filters. (j) one line with both citations at the head of each file. |

## 2. The joint fit of the look (4.3): can it return a wrong answer by its design?

The faults that the check of the first fit found, and whether the procedure rules each out.

| Fault of the first fit (`forms/verify/verify_answer.md`, section 5) | Ruled out? | Where, and what is left |
|---|---|---|
| 1. The law chosen by the cost on the pictures the numbers were fitted on, between forms of unequal freedom, no log-normal truth planted | **In part** | K1 to K4 have the same three free numbers; all four forms are planted (step 5); the choice is made on a check part. Left: the entry rule compares with K0 alone, which has no freedom (R11); and the check part as named has the grain of the half on which one law won (R2). |
| 2. A CV entered beside a constant, and a correlation along depth, that it was not fitted with | **In part** | The rule of a fit and the two declared variants (constant held; constant free) are what the check asked. Left: step 5 puts an undecided number back to the preset's value without a second fit, and step 9 changes display, noise and tails after the one check (R9). |
| 5. Nothing shows that the fitted numbers are better than the preset | Yes | K0 is rendered on the check part with the same seeds; conditions (a) and (b). |
| 6. The variant defined after the check part had been read | **No, as the parts are named** | The candidates and the second variant are declared in the text, and the code refuses a check file before the freeze. But five of ten scans and six of fourteen eyes of the named parts were rendered and read by the experiment whose findings shaped this procedure (R1). And a part can be read once: for A3 nothing is left for a second fit, which the text should say where it says "needs a new check part". |
| 7. A correction of a tracer-fitted constant by a factor | Yes | Not made; "Real layouts" has the check's numbers (CV 0.04 to 0.1 low; 0.55 um). |
| 8. Seeds missing from the errors | Yes | Three seeds a layout; bootstrap over pictures and seeds. Small: pictures of one seed share the floor's field; take the seed from the picture's identifier. |
| 9. The grain of wide vessels carries the law, P, the limit and the correlation along depth, and is not known | **No** | It is in the cost; it is 0.107 on the fit part and 0.096 on the check part (R2); the fitted point is rendered (good); the layout of wide vessels is not prescribed (R13); the reading on all 30 scans that the check asked for is narrowed to 20. |
| 10. Planted truths with the smoothing held at its true value | Yes | Step 5: one of the two points with a smoothing that is not the held one; bias reported. |
| 12. `vl` and the displays not out of sample | Said | The bracket under "Check parts, named now". K0 has seen the check part through medians; that makes the test harder for a candidate, not easier. |
| 13. The sign of "capillaries too dim" depends on the measure of the ridges | **In part** | Step 4 has "say which ridges"; the planted picture with dim lines beside bright ones is missing (R14). |
| 14. An interval that ends at the edge of its box | **No** | The same edge, 0.80 (R18 c). |
| Not a fault of the fit: the lumen of a traced line (3.1; section 6, item 6) | **No** | Named as a known fault of layouts; not in the procedure (R12). |
| Not a fault of the fit: networks (3.5; section 6, item 5) | Yes | Rule 8 (c), with a place for numbers that pass (a) and (b) and fail (c). |

Three further things by the design itself. (i) For the PLEX Elite K0 has no fit behind it and costs 39.1 on the
six check scans of the first fit: nearly any candidate passes (a); add "a point value at an edge of its box,
or outside what raw data allow for the estimator with the planted bias carried, is not entered". (ii)
`speckle_pairs` is held at an assumed 3 for the four-repeat presets (R18 f); say that the CV of a Weibull
candidate is conditional on it. (iii) The cost is a sum over four statistics; it decides an entry and must
never be printed as a measure of how real a preset is: one sentence in 4.3, since section 8 forbids a
composite score.

## 3. The checks' lists, item by item

**Forms check, "before the specification is changed"** (binding).

| Item | Where version 3 deals with it | State |
|---|---|---|
| 1. D4 on the raw volume alone; "pictures agree" out | D4 (line 138), 3.15, 4.7 | done, in the check's narrower wording |
| 2. No number of the AngioVue or Triton preset; Triton CV stays 0.30 (pictures allow 0.30 to about 0.45); a CV does not carry between laws | 3.7 (lines 1392 to 1409), 3.15, 4.6 | done; a preset switched to `weibull` by hand keeps `speckle_cv` 0.45, a picture that nobody rendered: 3.15 says so, `preset()` and the README should too |
| 3. A pair that is entered has been fitted and checked as a pair | D20; 4.3, rule and two variants | done as a rule; two holes (R9) |
| 4. The grain of wide vessels: all 30 scans, strokes, renderings at the fitted points | step 0; step 3 | **narrowed** (R2, R13) |
| 5. Networks before presets | rule 8 (c); 8.8 | done |
| 6. The lumen of a traced line; the kind of layout | 4.7 (lines 2320 to 2321) | the sentences are there; the procedure does not use them (R12) |
| 7. Seeds in the errors; two acquisitions of one eye | steps 3 and 7 | seeds done; pairs of acquisitions are named in 8.6 item 21 only |
| 8. The floor of network pictures before `scale_per_um` enters a preset | 3.9 (lines 1643 to 1656) | done |

Its five points of "what does not stand" are respected: none is claimed (with R6 on the wording for the PLEX
Elite). Its eighteen lines: 1, 4 and 5 in the narrower wording (D4; 3.7; 4.6); 2, 3, 6, 8, 9 as "stands" (D17,
D5 with R4, 4.6, D11, D8); 7, 10, 13, 14 narrower (3.4, 3.9, 4.7); 11, 12, 15 to 18 in 4.7.

**Raw check, section 6, and the coordinator's digest.**

| Item | Where | State |
|---|---|---|
| 1. The Weibull form may go in; CV, looks seen and constant fitted again in the same step | D4, 3.7, 3.15; 4.3 step 2 | done as a declared form |
| 2. "Keep D17" not as decided; find the brightness of blood and the bands, or fit on en face targets | D17, 3.7 | done; pictures did not decide (forms check); the synthetic route is missing (R17) |
| 3. `speckle_depth_um` real, a fitted number, fitted with item 1 | 3.7, 3.15; free in step 2 | done; the unit V for it came out again when I ran it |
| 4. `scale_per_um`: do not drop; a cut produces it; try the model's own mask and black point | 3.9; `not_taken.md` 9, 17 | done (the forms fit tried it: in this family neither makes the growth) |
| 5. Tail weight by calibre; start values; fit on pictures again | D8, 3.8, step 6 | done as an option; R8 |
| 6. Four-repeat presets: say which pairs | 3.7 (lines 1158 to 1162) | both ranges given; which pairs P 3 stands for is not said (R18 f) |
| 7. Read the preprint; the licence | preamble | **stale** (R3); the licence is right |
| 8. One eye, one system: forms carry, numbers do not | preamble (line 58) | done |
| Digest, 20:33 and 22:00 | preamble, 4.4 | citation and "numbers only" done; the reading of the preprint not (R3) |

Its faults 3 to 7 and 9 to 13 concern wordings of the raw answer; I searched the text for each ("0.88 to
0.92", "0.3 to 0.4", "0.69 of", "0.44 to 0.63", "1.76", "7 %", "2.1", "0.044", "32 um") and found none
carried over.

**Continuity check.** Its seven points of "what does not stand": the PLEX Elite left as it is (4.6); the
probe's verdict column not quoted (8.8 uses the forms check's rows); 0.35 without derivation not entered; the
dimmer lone capillary in 3.15; shares only at equal length of line (8.8); the judge's references corrected
(8.1: 0.563, 0.099, 14.0, 0.239, which I found with their SDs in `continuity/verify/out/holdout_table.md`);
"not a loss of capillaries" not claimed. Its section 6: item 1 (apply I1 and I2 to two presets) is not
followed, on the coordinator's direction and the later forms check, and `not_taken.md` 1 says why; the pairs
as a required argument are T-P6; the limit of the looks under `at_least_one` is in 3.2; items 2 to 4 are 4.3,
4.6 and question 18.

**Transfer check, sections 6 and 7.** The three sizes not handed on together (8.10; `not_taken.md` 24); the
form "in sign only" with the label changing on two tests (8.10 table); the shortfall of a third (8.10); the
validation parts not clean (D18 b; 8.9; missing beside two numbers, R18 e); "above the best filter" with its
two riders (8.10); the label rule read off 140 real labels (D22, 6.5). Done. D23 generalises one test and one
pair of slabs to "a training set has the slab of its test's pictures"; its evidence cell says which test.

**Grader check.** "Does not stand" 1 to 5: the hypothesis not judged (D21; `not_taken.md` 19); the code is the
rule (6.8); three parameters and every amount depend on the renderer (6.9, its section 5 complete); the deep
cells (6.10: + 0.6, - 3.5 to + 4.6; a ceiling); "in every kind" not claimed. Section 6: item 1 done (D22, 6.7);
item 2 (the grey cut may go in) not taken as a label, on the coordinator's direction, with the check of the
grey scale and the sentence on standardised pictures kept (6.9, 6.10); item 3 **in part** (R15); item 4 done
(6.10); item 5 done (6.8); item 6 done (6.8, 6.10); item 7: the wrong cells are quoted nowhere.

## 4. `changes.md`, row by row

Held against the file cited and found as written: rows 2, 4, 6, 7, 8, 10, 12, 13, 14, 21, 23, 24, 25, 26, 27,
28, 29, 30, 31, 37, 38, 40, 43, 49, 52, 54, 62. For 21, 26, 27, 29 and 38 I computed the numbers again
(section 7); for 12, 44 and 45 every number is in `round2/judging/sets/README.md` (sections 3 and 4); for 52
every real and rendered number is in the tables of `forms/verify/verify_answer.md` 3.5; for 23, 24, 43 I
found the journal's numbers (44 and 45 cells; 2.307; `lee`, 8.2 %, 11 of 16).

With a finding: row 1 (R3); 3 (R4); 5 (R8); 9 and 39 (R1, R2, R9, R11 to R14); 11, 44, 45 (R7, R15); 32
(R10); 41 (R5, R6); 51 (R5); 53 (R18 a); 60 (R16). Row 39's "Checked" cell, "the procedure follows three
checks", is too strong while R1, R2 and R9 stand: "follows three checks but for the items named in the
review".

Not held against their evidence beyond a sample (the build's side, which the last check covers): rows 15 to
20, 22, 33 to 36, 42, 46 to 48, 50, 55 to 59, 61.

## 5. `not_taken.md`, entry by entry

Sound as written: 1 to 10, 12 to 16, 18 to 21, 23 to 27, 29, 30. Entry 11: its second reason is stale (R3);
the first (nobody has rendered a deep slab with the weight) stands. Entry 17: sound, and worth one more
sentence: on the raw volume a cut does make the grain grow (1.3 to 1.9 times), so what the family of 3.9
lacks is not a mask but a law of a cell in which a cut does that; 3.9 names it as the third thing to try.
Entry 22: sound as a decision; the text of 6.10 has to say what it means (R15). Entry 28: gives a hypothesis
as the reason (R5).

Settled by the evidence and left out of the text: the cost of `plex_3mm` as it stands on its check scans
(R6); the raw check's route to a decision on the looks (R17); that the fit on real layouts did not show the
pay-back between looks and constant (R4). I found nothing else that a check settled and version 3 left as it
was.

## 6. The rules

- **Test parts.** No number of the new parts is from a test part. Numbers of version 2 over all 39 scans and
  all 55 regions are still quoted; 4.3 and 8.1 say so, section 0 and question 1 do not (R16, R18 b), and the
  label start values are unmarked (R18 d).
- **Every real number with its part.** Kept in the new parts, but for question 1 and the sentence of step 0
  on the two halves (R2).
- **ROSE.** Numbers only, with the citation in the preamble and in 4.4; no picture, label or array. The two
  companion files lack the citation (R18 j).
- **The raw volume.** Numbers with its citation; statistics by class, no series of values, no array, no
  picture. Question 17 asks the owner whether the package's documents may quote them.
- **No composite score.** None. The cost of the fit is the one sum of statistics; see the end of section 2.
- **Judgements of pictures.** Line 100 and 8.7 name the AI models; I found no judgement of a picture quoted
  without that.
- **The owner.** No "he" or "she" in any of the three files (searched); the questions of section 11 are one
  sentence each with what depends on the answer.

## 7. What I ran, and what I did not check

Ran (one process at a time, `nice -n 15`, no PyTorch; `/opt/vev/bin/python`):

- A search of the identifiers of the named check parts in the 54 row files (`*.jsonl`) of the forms experiment,
  its check and the content experiment (R1); identifiers only.
- Part means of four statistics of the real ROSE-1 training scans from the forms experiment's own rows (R2):
  grain of wide vessels as in R2; ridges over V 0.545 (fit part) and 0.560 (check part); beading 0.176 and
  0.175; V over W 0.954 and 0.956.
- `code/unit_v_depth.py`: the reference column of 3.7 with a fixed seed, 200,000 columns.
- The tail weights of 3.8 with and without the cap (R8).
- On the built core at 7315828 (`PYTHONPATH` of the branch): fields, constants at 6 mm, evidence entries, the
  reach of a displacement from the presets' patterns (the filter ends 15, 11, 16, 9, 15, 13 fine pixels out
  at 20 um of defocus, along the fast axis).
- `Layers.of_seed(11)` with the default and with `elm_to_bm` (80, 9, 0.5): `z_rpe` - 0.50, - 1.15, - 0.50,
  + 0.69, + 0.75 um and `z_elm` - 2.0, - 4.6, - 2.0, + 2.7, + 3.0 um at 0, 0.5, 1, 2, 3 mm temporal: the text's
  numbers. The same eye and the same package as the writer's, so a repetition, not a second eye.

Not checked: sections 1, 2.1, 2.3, 3.1, 3.5 beyond the reach, 3.6, 3.10 to 3.14, 5, 6.1 to 6.4, 6.6, 7.1, 7.2,
8.2 to 8.4, 9.1, 9.2, 10 and 12 against the built code (I read parts of them and sampled the journal); the
gains of the Weibull law for P 2 and 3 (I made P 1 and the log-normal law again); the forms fit's floor
numbers beyond their check's word that they agree with its files; the content experiment (unchecked, and
used by the text as a question only: I confirm that it is used so). The few-label test is not evidence and I
read only its count. What I hold against the text is a check's file almost everywhere, not a paper and not a picture; I looked
at no picture.

## 8. Files

`review_evidence/review.md` (this), `log.md` (the running log), `findings_notes.md` (the findings as found,
with the lines), `code/unit_v_depth.py`.
