# Working notes of the reviewer (findings as found; review.md is written from these)

F01 (02:51) v3 lines 58-62 (preamble) and not_taken.md item 11: "Neither the experiment nor its check could read the preprint ...
    the lateral scale ... is taken from the record alone". STALE: design/NOTE_instrument_amendment_1905.md, addition of 22:00 UTC
    (later additions hold): the preprint WAS read (owner supplied PDF): 9.2 x 9.2 deg, 512 A-lines, 240 places, 4 repeats 5.12 ms
    apart, spot 13 um e^-2 (FWHM 7.7), -> 5.24 um / A-line, 11.2 um / place: the assumed 5.35 / 11.4 hold to 2 %; paper's own
    "5.5 x 5.5 mm" contradicts its angle and is not followed; 11 bins of bandwidth 0.28 = the "eleven overlapping bands".
    rawlaw/NOTE_FROM_THE_COORDINATOR_2200.md says the same. Remedy: replace the sentence.

F02 (02:57) [A] v3 4.3 "Check parts, named now" (lines 2137-2154), D18 (c), changes row 39: the named check parts are NOT unread by
    the text's own definition ("no rendering of a layout of the picture exists, and no fit has held a rendering against it").
    RAN (identifiers only, nothing else read): a search of every *.jsonl under octa/forms and octa/restricted/forms for the ids.
    ROSE-1 check part train_02,05,08,11,14,17,20,23,26,29: rendered by the forms experiment are
      train_02, 05, 08  (stage 1 first look: forms/out/first_look__rose1__{hand,hand_w14,self,self_w}.jsonl, six scans 01,02,04,05,07,08)
      train_08, 23      (restricted/forms/fit/check__rose1__self_w__kind.jsonl, check__rose1__hand__kind.jsonl: labels fit8:W-D17, fit8:W-I1, +1um)
      train_05, 20      (restricted/forms/fit/floor__rose1__self_w.jsonl: variants 3.9, vl, black point, cut, real)
      -> 5 of 10 rendered; never rendered: train_11, 14, 17, 26, 29.
    OCTAGON check part (14 eyes): rendered are 10-19_1_L, 10-19_2_L, 20-29_1_L, 20-29_2_R (forms/out/first_look__octagon__*.jsonl),
      10-19_1_L, 10-19_2_L, 20-29_1_L (forms/out/planted__octagon__*.jsonl), 30-39_1_R, 60-69_1_R (forms/fit/out/floor__octagon__self_w.jsonl)
      -> 6 of 14 rendered; never rendered: 30-39_2_R, 30-39_2_L, 40-49_1_L, 40-49_2_L, 50-59_1_L, 50-59_2_R, 60-69_2_R, 60-69_2_L.
    AROMA: the 30 others of the check list: no row file holds them (consistent).
    Source of the error: forms check fault 6 remedy ("10 of the 20 ROSE-1 fit scans and 14 of the 24 OCTAGON fit eyes were never
    rendered") counts the design files only; the writer's log 02:04 says the parts were named "from splits.json and the design files".
    Also: first look shaped the tool (tool_answer.md: lumens from the picture "built after the first look"; smooth_px +0.2 "added after
    the first look"), the kind probe (wide vessel as strokes) and the floor probe shaped 4.3 step 5 and D11.
F03 [B] 4.3 step 0 / procedure: the grain of wide vessels (the statistic that carries the law) differs between the halves:
    0.097 on the forms fit's 20 fit scans (01,02,04,05,...) and 0.116 on its 10 check scans (03,06,...). v3's new fit part =
    10 of the first group + all 10 of the grainy group; new check part = 10 of the first group. So fit and check part differ in the
    statistic that decides the law; forms check: "the half of the scans that is asked decides the answer". The text "0.097 on one
    part ... 0.116 on the other" reads as if they were v3's parts. And the binding item 4 of the forms check (all 30 scans, wide
    vessels as strokes, renderings at fitted points) is narrowed to the 20 scans of the fit part, with the strokes read as a
    measure on real pictures; the layout of wide vessels in the renderings (pieces of one lumen vs strokes) is not prescribed.
F04 [B] 4.3 procedure: the choice between plus_one and at_least_one is confounded with the lumen given to a traced line (1 um moves
    ridge brightness by 0.025 = twice what parts the rules; "regions lean to I1 does not survive +1 um"); planted truths share the
    lumen and cannot see it; with overlap_b held the fit cannot absorb it. Procedure has no lumen variant in fit or check.

F05 (03:01) [B] 3.8 tail by calibre (lines 1463-1476): formula has min(1, ...) so the weight is capped at tail_weight from 35 um on; the
    text then quotes weights 0.41, 0.54, 0.64, 0.72 at 19.4, 28.9, 37.5, 47.0 um. RAN: with the cap 0.406, 0.540, 0.610, 0.610;
    without it 0.406, 0.540, 0.635, 0.718 (0.160 at 6.5 um either way). The cap contradicts the evidence the option is for
    (raw check: 0.47, 0.48, 0.61, 0.71: still rising at 47 um). T-A11 to be checked for which numbers it holds.
F06 [B] 4.3 step 5 "not decided ... stays at the preset's value, whatever the minimum says" + step 6 freeze: re-creates the forms
    fit's fault 2 (a number entered beside a value it was not fitted with) unless the fit is run again with the undecided number
    held. Not said. (forms fit: looks_max and depth were exactly such numbers: interval = box.)
F07 [B] 4.3 step 8 (a): each candidate is compared with K0 only (nothing free vs three free): a form may replace the preset's
    though the check part does not separate it from K1 (the preset's own forms refitted). Unequal freedom, the check's fault 1,
    in the entry rule. Also 8 candidates (two variants x four) against one check part at 90 % each: no word on the chance that
    one passes by chance. And A3 has one small check part (10 named, 5 unread): after one reading none is left.
F08 [C] 4.3: lumens of real layouts come from a width curve made with the model (forms/tool_answer.md lines 144-155:
    out/width_curve.json; "the lumen that the model gives that excess"): the procedure does not say with which form the curve is
    made, nor that it is one curve for all candidates. With F04.
F09 [C] 4.3 step 4: forms check fault 13 remedy has two halves; v3 has "say which ridges" and not "hold two measures against a
    planted picture with dim lines beside bright ones"; "capillary ridges over V" is in the cost.
F10 [C] 3.9 lines 1613-1615 (kept from v2): "the fit of step 5 gets the ring round the zone and the whole picture as explicit
    statistics ... if core and ring cannot be met together" contradicts the new text 1656-1662 and 4.3 step 5 (ring reported,
    not in the cost; core and slope).
F11 [C] 4.6 plex_3mm: "nothing fits the six check scans" is not the check's; forms check table 3.4: on the six AROMA check scans
    the preset as it stands costs 39.08, the fitted forms 3.14 to 19.66, vl 25.84: the preset is the farthest. Left out.
F12 [C] 4.6 angiovue_3mm "closed share 0.39 for 0.08: the last is the network's": stronger than continuity check (three causes:
    display, an instrument that breaks and dims a capillary more than the specified chain, a slab that holds less).
F13 [C] 6.8 "What they found of the graders" (thick by brightness, half at 1.03 SD; capillary lines cannot be told, 40 %, AUC 0.67;
    deep 0.2 mm) and 6.5 policy_deep's 0.89 / 0.46 / 0.06: stage 1's measurements; grader check section 7 "Not checked: his
    measurements of what graders mark (the curves by brightness and width, line ends, offsets, the border reading)". Not named
    as unchecked. Same for AUC 0.976 / 0.828 (set maker; transfer check made only the two numbers again).
F14 [C] 6.5/6.10: grader check binding item 3 "keep the old labels on ROSE-1 superficial until a label is ahead": start values of
    POLICIES are version 2's never-run rules, not the labels before; said in not_taken 22, and 6.10 quotes the item without
    saying that the start values are not those labels; Policy record cannot express the round 2 rules (quota; union) though
    6.10 wants a training "against the round 2 rule on the same pictures".

(03:10) RAN and reproduced (positive): overlap_b at 6 mm 0.4145/0.51575/0.3335, 28 fields, 74/78 evidence entries, 36/35 OCTAGON,
    14 UT-FSOCTA, 23/4/1/1 all-39 (built core at 7315828); reach 17,21,16,23,17,19 with s_fast (filter ends 15,11,16,9,15,13;
    A3 at 15.995 before int: a hair from 16); surface shifts seed 11 (z_rpe -0.5,-1.15,-0.5,+0.69,+0.75; z_elm -2.0,-4.59,..,+3.0);
    unit V with depth correlation by the text's construction (code/unit_v_depth.py): weibull 0.60 plus_one 1.961 / 1.717 / 1.548
    at 0 / 11 / 18 um (raw check 1.96 / 1.72 / 1.56); lognormal 0.45: 1.741 / 1.544 / 1.410. 6.5 and 6.7 numbers found in
    round2/judging/sets/README.md. Journal samples found (8.2 %, 11 of 16, 17.61, 0.919/0.876, 44 and 45, 2.307).
F03+ RAN (part means only, restricted/forms/fit/real__rose1.jsonl, wide_grain_cv): all 30 0.1031 (SD 0.0246); forms fit list (20)
    0.0966; forms check (10) 0.1161 (SD 0.0375); v3 FIT part (20) 0.1067 (SD 0.0287); v3 CHECK part (10) 0.0959 (SD 0.0097);
    the five never rendered 0.0984. So v3's check part has the grain of the forms fit's fit scans, on which the Weibull forms
    (render 0.093) are right and the log-normal (0.114 to 0.121) too grainy: the split decides the law.
F02+ OCTAGON exact: 28 of 36 eyes rendered in some file; never: 30-39_2_L, 30-39_2_R, 40-49_1_L, 40-49_2_L, 50-59_1_L, 50-59_2_R,
    60-69_2_L, 60-69_2_R.
F15 [A] D5 (line 139) and 3.4 (lines 991-994): "0.14 ... is what a capillary with 1.3 looks needs ..., not a constant of the device";
    "a fit then pays the difference back through the constant". Source: renderer update (unchecked; "probably"; on a probe).
    Against it as a general statement: forms fit section 3.1 point 3 (numbers are the files', by its check): "By its point values
    I1 does not ask for a lower constant than D17 on real layouts (0.18 to 0.27 against 0.20 to 0.23), where the planted twins
    differ by a factor of 1.6"; log-normal with D17 asks 0.11 to 0.17.
F16 [A] 8.6 item 19 ("because a network has less beading of its own"), 4.3 last rule ("a network has less of it"), not_taken 28:
    the forms check calls this "a hypothesis as to the cause, a finding as to the fact" (3.5 Reading); 58 to 85 % is stage 1's
    number, quoted and not made again; what a network keeps with the speckle off was not measured.
F17 [C] question 1: 22.3 mm/mm2 for the Edinburgh regions without its part; by 8.4 (lines 3271, 3405) over all 55 regions, 25 of
    them the test part; asks what the capillary model is set against. Step 0 re-measures only the ROSE-1 numbers.
F18 [D] 8.9: "196 trainings are planned": addendum: 180 trainings and 16 readings = 196 jobs. At 03:02 UTC results.md: 53 of 196
    jobs have a record (unchecked; still no evidence).
F19 [D] section 0 D4, D5, D6 (kept text) quote real 0.556, 0.407, 0.177, 0.098, 13.8 without their part (all 39 scans); the
    preamble line 98 says every real number names its part; the blanket sentence is in 4.3 only.
F20 [D] 4.3 second variant: box of overlap_b 0.08 to 0.80: forms check fault 14 (Triton interval ended at the edge 0.80; remedy a
    wider box or say so).
F21 [D] 6.5: label start values and spread targets (expected_level 0.7 for a stroke of 1.6 px; ring percentiles 25/47/63 px;
    quartiles 7.65 and 12.3; 225 to 1,582 px) are from all pictures of each set, test parts among them; POLICY_EVIDENCE should
    mark them as D18 (a) marks the presets'.
F22 [D] 8.10: two validation numbers of ROSE-1 / Giarratano for simulated sets (0.688 vs 0.719; 0.832 to 0.843 vs 0.848) without
    the note that those validation parts are not clean for pictures (grader check asks: beside every such number).
F23 [D] speckle_pairs: "repeats less one" = three neighbouring pairs = 2.0 to 2.3 independent pairs (P 2); P 3 is all six pairs
    (2.7 to 3.4). Raw check item 6: state which pairs the preset stands for. Held at the preset's in the joint fit.
F24 [D] 3.7: "the law of a complex-difference estimator ... is as well a gamma or a log-normal law" is the answer's for three pairs
    (gamma 0.015, log-normal 0.020), not derived again; for one pair the check has log-normal 0.059 vs 0.007 to 0.011.
F25 [C] 4.3 "What would decide" (3.7 count of looks): raw check fault 1 remedy (a synthetic through an instrument: lumens of 5 to 8
    um that do not fill the beam, the device's split, its static floor, blood as bright as the device sees it; vq5.py a first
    step) is not named as a route.
