# The OCTA instrument model: the specification, version 3

4 December 2026. Version 2 (`design/instrument_spec.md`, 3 December, md5
230a7a93dd1b101d18b1fe9fb2019558) was written from two designs ("physics": a thin volume; "export": layers
in the plane of the exported picture), the reports of two judges, a blind panel, an attack and the
experiments made to answer it. Since then two things have happened. Work packages 0 to 5 of version 2 were
built as package code with tests (branch `wip/octa-instrument`, built and checked at f929a9f; forked from
the development branch at 19c8f28; its tip has been 7315828 since 02:45 UTC on 4 December, which renames
one key of the measures and changes nothing else), and two reviews of that code were worked in. And seven experiments were made on what
version 2 had left open or had assumed; five of them were checked by a second agent. This version is the
whole specification again, not a list of differences: a builder who has this file, the built core and the
capillary specification can build from it. Version 2 and version 1 are kept beside it
(`design/instrument_spec.md`, `design/instrument_spec_v1.md`); `design/instrument_v3/changes.md` lists
every change against version 2 with its evidence, and `design/instrument_v3/not_taken.md` what an
experiment proposed and this text does not take.

**Section numbers.** A section keeps its number wherever its content stays, so that the journal of the
build, the reviews and `changes.md`, which cite sections of version 2, still find them (the code, the tests
and the documents of the built core cite no section number). What is new has a
new number at the end of its chapter (3.15, 4.6, 4.7, 6.7 to 6.10, 8.8 to 8.10, 9.2, 9.3; the list of tests
of version 2 is now 9.1) and new decisions the numbers D20 to D25. Work package numbers stay (0 to 11); the
one new package has the key C, and package 11 is now two (11a, 11b).

**Reviewed.** Two reviewers who did not write this text read it on 4 December, one against the evidence
of every change and one as a builder against the built code and the capillary specification
(`design/instrument_v3/review_evidence/review.md`, `review_builder/review.md`). Their findings are worked
in; the last part of `design/instrument_v3/changes.md` has every finding, whether it held and what
changed, and `design/instrument_v3/before_reviews/` the text as they read it.

Text that is kept from version 2 is kept word for word, but for three things: where it said "this
version" or "this session" it now says "version 2"; no author, rater or grader is named by a gendered
pronoun; and where the build found a number or a rule of version 2 wrong, the place says "as built" and
gives the right one.

**Evidence of version 2**, all under
`/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/judging_instrument/`:
`measure.md` (both prototypes against real exports, one code, twelve networks), `engineering.md` (both
prototypes on fifteen unseen networks), `panel.md` (the panel, scored), `spec_work/LOG.md` (the experiments
E1, E3, E4, E5 and E6 of version 1), `spec_attack.md` with `attack_work/LOG.md` (the attack and its
experiments X0 to X16), `spec_answers.md` with `answer_work/LOG.md` (the experiments A1 to A10 of version
2; scripts in `answer_work/scripts/`, numbers in `answer_work/out/`). Those experiments are small: a chain
of a few hundred lines on networks of the designs. They decide between alternatives; they are not a
validation of the instrument.

**Evidence of version 3**, all under
`/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/`
(written `octa/` below). Where a check exists, **the check's wording is what this text holds**, not the
builder's; a result without a check is named "unchecked" wherever it is used and enters as a question or a
hypothesis.

| Short name | What | Answer | Independent check |
|---|---|---|---|
| raw volume | the laws of the chain held against one raw complex OCT volume of one research system | `rawlaw/raw_answer.md` | `rawlaw/verify/raw_verify.md`; the coordinator's digest `design/NOTE_instrument_amendment_1905.md` |
| continuity | why real beds look open and rendered ones closed; the candidates I1 (count of looks) and I2 (law of a look) | `continuity/model/model_answer.md` | `continuity/verify/verify_answer.md` |
| renderer update | the round 2 renderer with the forms `all`, `loss`, `vl`, `vlb`; fits of its numbers; the number `scale_per_um` | `round2/judging/render/update.md`, `README.md` (the files `update/update_final.md` and `update/README_final.md` are their templates with unfilled tokens) | none ("nobody has checked my fit"); parts of it were held again by the checks of the forms and of the transfer |
| forms | the instrument's forms and numbers on pictures of real layouts | `forms/fit/fit_answer.md` | `forms/verify/verify_answer.md`, whose section 4 and whose list "before the specification is changed" bind this text |
| content | what a real superficial slab holds | `forms/content/content_answer.md` | **none: unchecked** |
| transfer | trainings on simulated data alone: slab, label rule, form, renderer | `round2/judging/transfer/results.md` | `round2/judging/transfer/verify.md` |
| grader | rules of the picture fitted on real label sets, simulated pictures relabelled, 30 trainings | `grader/rules_answer.md`, `grader/runs/runs_answer.md` (written from 14 trainings; `grader/runs/out/tables.md` holds all 30) | `grader/verify/verify_answer.md`, whose list "before the label rules go into the specification" binds this text |
| build | work packages 0 to 5, two reviews, the fix | the journal of the build (thirteen reports); the branch itself (`git diff 19c8f28`) | the two reviews; and a last independent check of the head, which returned at 02:23 UTC on 4 December with the verdict "ready with small fixes" (`design/instrument_v3/LAST_CHECK_RESULT.md`): its seven small findings are part of package C (10.2), its eighth is for the merge |

The raw volume: Jie T, Ruiz Lopera S, Bouma BE, Uribe-Patarroyo N, figshare 2026,
doi:10.6084/m9.figshare.30334420.v1, with the preprint bioRxiv 2026, doi:10.64898/2026.09.30.755749. Its
record states no licence: this text quotes numbers measured on it, with this citation, and nothing else
of it (no series of values, no array, no picture), and the same holds for the package and its documents.
It is one eye on one custom system (1040 nm swept source, 8 to 13 dB in the inner retina): **forms carry
over, numbers do not**, and no number measured on it is the number of a preset. The experiment and its
check could not open the preprint (the server refused them); it was read afterwards (the owner supplied
it; the coordinator's digest, addition of 22:00 UTC on 3 December). By the authors' scan geometry (9.2 x
9.2 degrees, 512 A-lines in a B-scan, 240 places, four repeats 5.12 ms apart) the volume has 5.24 um per
A-line and 11.2 um per place: the 5.35 and 11.4 um with which every calibre in it, its beam and the tail
by calibre were measured hold to 2 %. One sentence of the paper (a field of 5.5 x 5.5 mm) contradicts its
own angle and is not followed. Its split-spectrum comparison uses 11 bins of a normalised bandwidth of
0.28: the "eleven overlapping bands" of this text.

The network that the instrument is given is specified in `design/v3/capillaries_spec_v3.md` (version 3,
written 00:20 on 4 December, 441,310 bytes, md5 52e1cf80ac63e94f77e5d593c27b095d). Its section 1.3 has
the exchange format as the package will write it; its section 9 is the port into the package, which has
started and will take some days. Until the port has written its first network the instrument is built
and tested on the stand-in networks of 10.1.

Words used throughout. **Thin volume**: the prototype in `design/physics`. **Export prototype**: the one in
`design/export`. **Network**: nodes and segments of one field of one eye in exchange format version 1.
**Surfaces**: the layer boundaries of that eye as functions of place. **Preset**: one device, scan pattern
and export software, as numbers. **Scene**: one network and its surfaces seen by one preset; everything that
does not depend on a single scan. **Acquisition**: one scan of a scene. **Shot**: what an acquisition
returns. **Slab**: the part of the retina between two surfaces that a device projects into one picture.
**Cell**: one of the depth cells of 5 um into which the instrument divides every A-scan. **Look**: one
independent reading of the fluctuating signal of moving blood (3.2, 3.7). **V**: the grey level of the
plateau of wide vessels in a picture, as the measures read it (8.1); brightness "over V" is relative to it.
**W**: the 99th percentile of the grey of a picture (the unit of the continuity measures, 8.8).
**Development part**: of a real data set that the evaluation harness also tests on, the part it does not
test on (4.3). **Form**: a declared choice between two rules of the chain, held by a preset as a word
(3.15); **the built core**: the code of work packages 0 to 5 as it stands at f929a9f. **D17** and **I1**: the
two rules for the count of looks of a lumen (3.2); **I2**: the Weibull law of a look (3.7); these are the
names of the continuity experiment, and they are not the row numbers I1 to I23 of the tables of 8.3, which
are used in 8.3 to 8.6 only. **Not run**
marks whatever no experiment has run; for each such item the text says what, if anything, an experiment
showed instead.

Lengths are um unless mm is written; depths are below the inner limiting membrane (ILM) of the layer model at
the same (x, y); the frame is the engine's (fovea at the origin, disc at positive x, +y superior). A picture
has +y at the top and positive x at the right.

Real pictures are named by their data set: ROSE-1 (Optovue AngioVue 3 mm; restricted: Ma et al. 2021,
Hao et al. 2022, doi:10.5281/zenodo.12775880), OCTAGON (Topcon Triton, CC BY-NC 4.0), AROMA (Zeiss PLEX
Elite 9000, CC BY 4.0), the Edmond controls (taken to be AngioVue HD 6 mm; CC0), the Edinburgh regions of
Giarratano et al. (AngioVue 3 mm, CC BY 4.0), OCTA-500 (3 mm, projections of the whole inner retina; its
labels are of large vessels). **Test parts shape nothing**: Giarratano regions 31 to 55, the ROSE-1 test
folder, OCTA-500 eyes 10451 to 10500. Every real number of this text says which part it is from. No
ROSE picture, label or array is in this text, and none goes into the package or into a data set (4.4).
Every judgement of a picture "by eye" that this text quotes is that of an AI vision model; no
ophthalmologist, trained grader or panel of people has seen a picture of this chain.

### What changed from version 2

In one table; `changes.md` has a row for every change, with the evidence and the built module that it
touches. The table of version 2 ("what changed from version 1", the attack's 27 faults) is in version 2
and is not repeated; where this text says "the attack's fault n" it means that table.

| What | Version 2 | Version 3 | Where |
|---|---|---|---|
| the law of one look | log-normal, by assumption | a declared form of the preset: `lognormal` (what every preset holds, because every number of every preset was set with it) or `weibull` (what the raw volume shows; its only evidence). No preset moves before the joint fit of 4.3 | D4, 3.7, 3.15, 4.3 |
| the count of looks of a thin lumen | D17, decided by A1 | a declared form: `plus_one` (D17, as built) or `at_least_one` (I1). Neither the raw volume nor pictures decide | D17, 3.2, 3.15 |
| `looks_max` | "the reflectance falls under blood" | a model of the device's output, not of the light; kept at 8 and 12, not decided by pictures | D17, 3.7 |
| correlation of the looks along depth | an option that E3 had found no better | real for split-spectrum devices (raw volume); the preset's 0 stays until the joint fit; the unit V follows it | 3.7 |
| overlap constants, `smooth_px` | start values, to be fitted in steps 1 and 2 | they stay; the fits on real layouts neither confirm nor replace them; `smooth_px` is not fitted on the edge of wide vessels | D5, D11, 3.4, 3.8, 4.3 |
| the fit of a preset | seven steps, one number after the other | the numbers of the look are fitted together, with the form declared and a check part named beforehand; nothing enters that was not fitted and checked as it is entered | D20, 4.3 |
| tail under a vessel | one weight | the same, and as a declared option a weight that rises with the calibre (raw volume) | D8, 3.8 |
| floor | K cells of noise by zones | the same, and a declared option `scale_per_um` that is no law of the instrument; floor and density of the bed as an open question | D7, 3.9 |
| presets | start values | the same numbers, each with its evidence as it now stands; what a preset must not claim | 4.6, 4.7 |
| labels | rules with fitted numbers per public set | a label is drawn from the truth; a rule that reads the picture may choose among true vessels and never draws; rules of the picture alone are measuring instruments of the validation code; the large-vessel label is cut by lumen through a calibration that is run after every change of the renderer | D12, D21, D22, section 6 |
| slabs for training | not said | a training set for a test has the slab of the test's pictures | D23, 3.9, 7.3 |
| network | exchange format of capillary specification 2, thirteen roles | that of capillary specification 3: twelve roles, read by kind and by the format's own tables, never by a number or a name | D24, 2.1, 12 |
| names of the code | as designed | as built: where the two differ the built layout stands | D25, 1.1, 1.3 |
| work packages | 0 to 11 | 0 to 5 built; C (the core amended); 6, 7, 8, 10 and 11a (the measures at equal length of line) for builders who start now; 9 and 11b wait for networks of the port | 10 |
| the last check of the built core | - | "ready with small fixes": the fixes are part of package C; the list of forbidden words leaves the repository; a key of the measures has lost its pronoun on the branch (`as_mo_2016_with_mo_lumens`), and this text names no author, rater or grader by a gendered pronoun | 10.2 |
| [Left out of this copy: a passage written for the owner of the project.] | | | |

## 0. The decisions, each with its source and its evidence

D1 to D19 are the decisions of version 2, in its words; where version 3 adds to one, the
addition stands at the end of its evidence and begins "Version 3.". D20 to D25 are new.

| # | Decision | Taken from | Evidence that decided |
|---|---|---|---|
| D1 | A thin volume: every A-scan is a stack of depth cells of 5 um; a slab is cut from the cells between two surfaces; all slabs of an acquisition come from the same cells | thin volume | Engineering judge: it took the layer descriptions of all three capillary designs unchanged, each device cuts its own slabs, slabs share their background (correlation 0.99 against 0.002), a volume exists. The export prototype sorts a segment into one slab by the depth of its axis against two flat depths: up to 40 % of the wide-vessel length leaves the superficial slab 6 mm from the fovea. What came with it in version 1, "a wide vessel shows in every slab its lumen reaches", was a fault once the export prototype's removal rule was laid on it (attack 2: grey 201 on the trunks of the Triton 6 mm deep slab against 73 beside them; real 70 against 78); D17 closes it |
| D2 | Organisation: a scene once per eye and preset, a cheap acquisition per scan, a shot that records what acted where | export | Engineering judge: 2.2 against 19.3 CPU s per 3 mm acquisition; three quarters of the thin volume's time is geometry computed again for every scan. E3: the chain of this specification costs 5 s per acquisition and 0.4 GB at 3 mm in a first, unoptimised form |
| D3 | The overlap law sits in the plane of each cell: s = m / (B (1 - o) + o), o the share of the beam that lies over lumen in that cell and m the same share weighted by flow. No axial dilution of a lumen by a gate | export (its law), in the cells of D1 | Measuring judge: the thin volume is dark because a capillary fills a third of its 18 um gate (a lone 6 um capillary reads 0.23 of the plateau; real ridges need about 0.45); the export prototype's law agrees with Su, comes within 0.5 um of Mo's mean and gives the real ridge brightness for lumens of 4.5 to 6.5 um. E1: with Su's B the thin volume's law needs a gate of 5 to 6.5 um, the size of the lumen, which is this law |
| D4 | Speckle is drawn per cell and A-scan and multiplies the flow signal before the maximum over the cells of a slab; a cell has the looks of D17 | thin volume (speckle per voxel); the export prototype has the same idea as an option that every one of its presets switches off | E3, on three networks: the law of D3 without it gives ridges at 0.68 to 0.69 V (real 0.556: ROSE-1, all 39 scans, as the three real numbers in brackets that follow; the training folder has 0.563, 0.410, 0.176, 0.099: 8.1); with a speckle of CV 0.45 per cell 0.52, with the real dim tail of ridges, beading and grain of wide vessels near at once. A2 and A7, the same networks in the final chain: ridges 0.543 to 0.548 V, dimmest tenth 0.415 to 0.443 (0.407), beading 0.154 to 0.161 (0.177), grain 0.113 to 0.117 (0.098). The thin volume has the beading and not the grain (0.144), the export prototype the grain and not the beading (0.116). E4: Mo's widening inside the rendered eye falls from +8.6 to +6.0 um in the superficial slab (published +5.7). Version 1 held that one speckle of 0.45 serves three devices; that rested on a display ceiling that Triton does not have (attack 7). The start values are 0.45 on AngioVue and 0.30 on the one-volume devices, where no value gives the real grain and the real beading together (A4; risk R6). **Version 3.** The law of one look is a declared form of the preset (3.7, 3.15): `lognormal`, which every preset holds, or `weibull` (the mean of P Weibull variates, I2). Raw volume, checked: "per A-scan, multiplying the flow signal, before the maximum over the cells of a slab" all stand, at the voxel and at the model's cell; the log-normal form does not (the farthest law in every layout of bands, by 0.046 to 0.135 in the Kolmogorov distance), and a Weibull variate or the mean of two or three is the nearest. That volume is the only evidence of the Weibull form. En face pictures do not decide it (forms check: on the AngioVue's fit parts the log-normal form had the higher cost, with half the free numbers, on its check parts the lower one; on the Triton and the PLEX Elite nothing is told) |
| D5 | Constants of the law: beam 8.6 um FWHM on every device; the overlap constant B is a number of the preset: Su's table on AngioVue (0.32 at 3 mm) and, as a start, at the pitch of every 6 mm preset; start values of 0.50 and 0.55 on Triton and PLEX Elite at 3 mm, which fit step 2 may move | export (its AngioVue numbers, which are Su's); the export prototype fits 0.60 for Triton, the thin volume 0.26, 0.75 and 0.60 | Su 2016 Table 2. A2, A4: with B 0.32 capillary ridges stand at 0.54 to 0.55 V on AngioVue 3 mm (real 0.556, all 39 ROSE-1 scans; 0.563 on the training folder). Version 1 wrote "no device has a fitted B" on E6's Triton and PLEX numbers, which had the ceiling and the designs' slow speeds. In the final chain with saturated flow T3 at speckle 0.45 and B 0.32 has ridges at 0.578 V and a grain of 0.118 (real 0.513 and 0.062); at 0.30 and 0.50: 0.525 and 0.079, with dimmest tenth, median and skeleton near (A4; table in 3.7). Measuring judge: Triton capillary ridges are 1.4 um too narrow with the export prototype's beam and 1.4 um too wide with the thin volume's 11.8 um; the blur that is left goes into one fitted number after the law (D11). **Version 3.** The constants stay: 0.32 as a published number, 0.50 and 0.55 as the start values of version 2. Forms check: fits on real layouts can neither confirm nor replace them (AngioVue: every point value lies under 0.32 under every form, 0.11 to 0.27, and 0.32 lies inside the intervals of two forms only; Triton: 0.59 [0.40, 0.80] and 0.48 [0.29, 0.77] round the preset's 0.50), and a constant fitted on a traced layout moves by a factor of 1.35 per um of the lumen given to a traced line. The 0.14 that the renderer update fitted for the AngioVue under I1 is no constant of the device. The update reads it as the looks of I1 being paid back: on its probe network the published constant gave the real ridge brightness with the looks of D17 (unchecked). On real layouts the fit did not show that: its point values under I1 are not lower than under D17 (0.18 to 0.27 against 0.20 to 0.23; point values only, both intervals are a factor of 2 either way), though its planted twins differ by a factor of 1.6, and the log-normal form with D17 asks for 0.11 to 0.17. Why every fit returns less than 0.32 is open: the constant, the lumen given to a traced line, or the count of looks. The beam of 8.6 um is kept; for the Triton it is open (a probe on five fit eyes: the real ridge width at about 10 to 11 um of beam once the layout's share is taken off) |
| D6 | Flow response switched on: weight 1 - exp(-alpha tau v / v_ref) per segment with the speed of the red cells; a segment without a speed is saturated, one with speed 0 gives no signal | thin volume | Both judges: the export prototype reads no speeds and draws an unperfused capillary at full brightness; disease then cannot be rendered. E3: with it and the designs' own speeds the superficial skeleton falls from 17.8 to 20.9 to 16.2 to 16.7 mm/mm2 (ROSE-1: 13.8 over all 39 scans; 14.0 on the training folder) |
| D7 | Static noise: the export prototype's families and fitted numbers (the largest of K values with Laplace or normal tails, cut at zero), drawn once per acquisition for two depth zones that the slabs share; K grows as a straight line with the thickness of the zone at each place, read from the surfaces; the mean follows the reflectance by Gao's line with its floor | numbers and family: export; noise that slabs share and a thickness from the layer model: thin volume; the way the two are joined: new | Measuring judge: share of black pixels in the zone 0.32 (export) against 0.83 (thin volume), real 0.40; mean and SD of the zone near in both. Engineering judge: the core of the zone is black in every thin-volume picture; the export prototype's slabs do not share their background. A4, first run of the law in this chain, A3 on two eyes with real surfaces: zone mean 0.036 and 0.034 V, SD 0.041 and 0.042, black share 0.31 and 0.36 (training folder: 0.025, 0.034, 0.37); near on A6, T3 and T6 too, not on P3. The straight line was attacked (9) and kept after a run against the proposed saturating law, which fills the zone with noise (black share 0.13 to 0.26). **Version 3.** The family is kept (raw volume, checked: the level of the largest value over a slab of static tissue rises with its thickness, 0.19 to 0.38 from 20 to 150 um, as a largest of more values does). As a declared option a zone has `scale_per_um` (3.9), 0 in every preset: it is no law of the instrument. What the floor of a real picture holds between its vessels, and whether floor and density of the bed have to be set together, is open (3.9; question 13) |
| D8 | Replicas: the tail of the vessels above a slab is a share w of a second speckled projection of the cells above it; removal by the "resolved" rule with a residue | export; version 1's own formula for the grain of the tail is dropped | Measuring judge: without removal the export prototype has the real correlation between slabs (0.35 against 0.32; thin volume 0.62) and both have the copy within 1.4 SD. Attack 5: version 1's formula made the copy of a capillary 0.82 to 0.91 of the capillary and the slabs correlate at 0.57 to 0.71 without removal. A4: without removal 0.25 to 0.28 at 3 mm and 0.44 on A6 (real 0.32), grey on wide vessels 116 of V 184 (real 120 of 189); with removal the copy of wide superficial vessels is -0.08 to 0.00 on A3, T3, T6 (real -0.06 to -0.005). Panel: both prototypes draw the trunks as smooth grey bands in the deep slab; here the tail has the grain of the vessel that casts it, which no panel has seen. **Version 3.** Raw volume, checked: the tail has a grain of its own (kept), and its weight rises with the calibre of the vessel: 0.47, 0.48, 0.61, 0.71 over the whole vessel at 19, 29, 37.5 and 47 um, 150 um and more under it; the tail is as wide as the vessel, so under a narrow vessel it is weak and not spread sideways. One weight for every vessel stays the form of every preset (0.61 is what vessels of 30 to 40 um do); a weight by calibre is a declared option (`tail_by_calibre_um`, 3.8) whose number no picture has fitted: nobody has rendered a deep slab with it |
| D9 | Motion: residual events per volume, each a short run of B-scans with an offset that is held for a few lines, and on its first line a bright line, a dark line or nothing; on a device that merges two volumes also strips of the merged picture, displaced in both volumes alike; the picture is sampled line by line at the displaced places and the labels with it | events, held offsets and two volumes: thin volume; sampling, the formula of a bright line and labels: export; strips: new | Measuring judge: thin volume within two standard errors of the real rate in 9 of 12 cases, export in 8; the export prototype has no event along columns (real AngioVue: 0.33 per picture); neither has the real mix of bright lines, dark lines and breaks. Attack 13 (X6): a held offset in one of two merged volumes is a ghost at half weight, not a break: 8 of 222 planted ends found, 0.03 breaks per picture along rows against the real 0.20 (training folder; 0.23 on all scans). A6: with strips 69 % of the ends of 2 px or more are found, 0.44 and 0.315 breaks per picture at rates of 0.4 and 0.3. Engineering judge: labels follow displaced B-scans to 0.14 px in the export prototype and are 3.9 px off in the thin volume |
| D10 | Display: the export prototype's chain (black, white, grey levels, JPEG), with three additions: a factor per slab on its in situ flow, set in the composition; a white per picture where the device has one (Triton); for PLEX Elite a local background subtraction | chain: export; local background: thin volume, at about half its amount; flow factor and white per picture: new, from measurements of the judges, the attack and the experiments of version 2 | Measuring judge: a real deep export is shown about 1.25 times brighter than the same structures in the combined slab (39 ROSE-1 scans), while the zones of the two have the same level (0.114 V): a factor on the flow, not on the slab (attack 8; A4: deep zone 0.12 V against 0.137 with the factor on the whole slab). Attack 7 (X13): real OCTAGON pictures run evenly to grey 255 and clip there, with V and the 99th percentile at 239 in each: a white per picture, not version 1's ceiling at 240, which left a hump of 0.91 % of the pixels at 238 to 241 (real 0.26 %). E6: PLEX Elite with a local background of 0.35 times a Gaussian of 60 um has the real share of black pixels without the zone noise (0.21 against 0.20); with it 0.09 (A4): to be fitted together. A4: the same subtraction gives the fall of the plateau with width that real PLEX pictures have |
| D11 | One Gaussian of sigma `smooth_px` after the merge stands for all blur beyond the bench beam | export | Measuring judge: edges of wide vessels near in both prototypes on five of six devices; whole-picture autocorrelation nearer in the export prototype on every device. **Version 3.** Forms check: the presets' values stay, and `smooth_px` is not to be fitted on the edge of wide vessels (the edge is 0.5 to 1.9 SD too sharp under every form on the three check parts, and the check regions reject the smoothing that buys it: ridges 1.0 um too wide), nor on the width of ridges on a tracer's layout |
| D12 | Labels are made in the geometry that was acquired, on the grid of the exported picture and on the fine grid; a lumen label in every slab the lumen reaches; "visible" where the picture is expected to show the vessel: the noise-free signal times the gain of the looks seen, against the noise level of the slab at that place | label module: export; slab membership by lumen: thin volume; the gain of the looks in the rule: new | Engineering judge: offset 0.14 px against 3.9 px under displaced B-scans; the export prototype's "visible" against a threshold detector Dice 0.94 in both slabs, the thin volume's 0.86 and 0.49; in the thin volume 51 % of bright wide-vessel pixels have no lumen label 6 mm from the fovea. Attack 3: version 1's rule 0.81 to 0.86 in the deep slab. A5: the rule of 6.4 0.931 to 0.946 there and 0.946 to 0.949 in the superficial slab. **Version 3.** The principle behind this row is made explicit as D21 and the large-vessel label as D22: a label that is a function of the picture is a filter, and a network taught it learns the filter (grader check) |
| D13 | Randomiser returns the settings of one acquisition and leaves the preset alone; `amount`, `population`, `only` | export | Engineering judge: one scene serves every acquisition and labels need nothing new; AngioVue spread about right in 7 of 9 statistics. Its faults (a seed is not the same scan at every setting; PLEX brightness six times too wide; no events along columns) are repaired in section 5 |
| D14 | Presets are one frozen dataclass in the code with the evidence beside each number; pictures and labels on the export grid; new devices by replacing fields | thin volume | Engineering judge: the export prototype's presets exist twice (a JSON file silently replaces 23 to 35 of 84 values) |
| D15 | No reflectance per layer anywhere in the chain | export | Engineering judge: the thin volume's ten layer reflectances are assumed, and its fitted B, noise exponent (3, 0.5 and 0 for three devices) and mask levels cannot be told apart from them. Measuring judge: on a common display scale deep and superficial capillaries are equally bright (0.53 and 0.556 V), so no bed needs another law |
| D16 | Slab rules are data of the preset, cut from surfaces. AngioVue: the published default (Lavia 2019). PLEX Elite: the published Zeiss rule. Triton: the cut of AngioVue, not the published offsets | rules as data and the first two rules: thin volume; Triton's cut: export (which cuts every device as AngioVue) | Measuring judge: with the published Triton rule the thin volume's deep slab is nearly empty (density 0.02 against 0.40 in OCTAGON), the export prototype's, which holds the intermediate bed, is near (0.46); the real PLEX Elite deep slab is nearly empty (0.07), which the Zeiss rule gives and AngioVue's cut does not. E6 on three networks: Triton with AngioVue's cut has both slabs near (deep density 0.39 to 0.45, skeleton 20.7 to 22.9 against 20.7 mm/mm2); with the published offsets (one network) the deep slab has density 0.20 and skeleton 12.4 at the display gain that fits its ridges. PLEX Elite with the Zeiss rule has the real deep slab (density 0.07 to 0.11, 99th percentile 124 to 138 against 0.068 and 125); with AngioVue's cut (one network) 0.27 and 170. The Triton decision goes against a published number: question 2 to the owner |
| D17 | Looks: a lumen has one look and one more for every 5 um of its height, shared out over the cells it touches; an A-scan sees the first `looks_max` looks of blood, counted from the top (8; 12 on A6), and nothing deeper in blood | new in version 2, in the cells of D1 and under the speckle of D4; it takes the place of "every touched cell is a look" (E3) and of the shadow that both designs assumed | Attack 11: the brightness of a capillary stepped by 12 to 25 % with its depth modulo 5 um; A1: 3 % with looks by height, the mean unchanged within 1 %. Attack 6: the plateau rose with calibre (0.94 to 1.21 of the plateau gain from 30 to 100 um); A1: 0.95, then 1.00 from 40 um on. Attack 2: trunks at full brightness in deeper slabs; A1: a slab that begins 50 um under the ILM reads 0 over a wide vessel where version 1 read 0.84 to 1.08; A4 at 6 mm: A6 deep without removal 0.63 V on wide vessels (real 0.63; version 1 0.96), T6 deep with removal grey 67 on them and 67 beside (real 70 and 78; version 1 201 and 73). A rival, an exponential fall with the blood above, undoes the calibration of D4 (capillary over plateau 0.42 to 0.57 or 0.62) and was rejected. **Version 3.** The count of looks is a declared form (3.2, 3.15): `plus_one` (this row, as built) or `at_least_one` (I1: one look for every 5 um of height and at least one). Which is right is open. Raw volume check: the measure that had been read as "keep D17" is a function of the stretch of depth alone, the same in a vessel of 19 and of 47 um, in the tail and in static tissue, and on volumes built by the model's own laws it returns the same under both rules; a capillary's count is I1's at the height of its lumen and D17's at the 9 to 16 um over which its signal stands. Forms check: pictures of real layouts do not decide either, on the AngioVue or on the Triton. The limit: there is no limit of eight looks in the light (under a vessel of 19 um or more a normalised estimate stays at the lumen's level down to the pigment epithelium); `looks_max` models the device's output, and stays at 8 and 12 as a number that pictures do not decide |
| D18 | Every fit of a preset and every target a fit aims at uses the development parts of the sets that the harness tests on: the ROSE-1 training folder, the Edinburgh regions 1 to 30, OCTA-500 not at all; label rules the training parts proper | the coordinator's note of 3 December and the attack (19), independently | A network trained on pictures from a preset that was fitted on statistics of the test pictures has seen the test part. Version 1 named all 39 ROSE-1 scans and all 55 regions. The medians of the training folder differ little from those of all scans (ridges 0.563 against 0.556), so nothing decided so far moves. **Version 3.** Three things were found. (a) The start values of `angiovue_3mm` that rest on all 39 scans are marked in the code and listed by a test; until they are measured again, no result on the ROSE-1 test folder is one on unseen data for a method that saw pictures of that preset or of a preset that carries its numbers. (b) Transfer check: the round 2 renderer's AngioVue numbers were fitted on all 30 scans of the training folder, which is the training and the validation part of the harness's split, so that validation part is not clean for pictures (the same for the Giarratano regions 1 to 30 and the stroke of an `all` label). (c) A check part has to be named before a fit and left unread until the fit is frozen: 4.3 names them, from a search of every row file of the experiments and not of their design files alone (the forms experiment rendered more pictures than its design files hold: of ROSE-1's training folder five scans are left that no layout was rendered of, of OCTAGON eight eyes, of AROMA's check list thirty scans, of the Edinburgh regions none) |
| D19 | A data set is written eye by eye: a row per scan written last, any number of processes with disjoint eyes, a closing step that writes the tables, the harness folders with whole eyes on either side of the harness's cut, and a README from the run; the package's Dataset Rules hold | organisation: new (attack 15, 23); rules: `retina/dataset.py` (attack 18) | 100 to 160 CPU hours per 10,000 scans at 3 mm and 325 to 555 at 6 mm (A4 timings), which one process with a table "written last" cannot carry; `eval/code/simset.py` takes the last tenth of the sorted identifiers as its validation part |
| D20 | A preset holds forms as words and numbers as numbers, and no number of a preset changes without a fit that returned it together with the numbers it depends on and a check on a part that the fit did not use. Where the evidence says that a form is right and its numbers are not fitted, the form enters as a declared option and the preset keeps what was fitted (3.15, 4.3) | new: the coordinator's direction of 4 December, held against the checks, which bear it | Raw volume check: the Weibull law, the looks and a correlation along depth had each been weighed alone; together, for 8 looks seen, the plateau gain is 1.74 (specification), 1.96 (Weibull at 0.60), 1.72 (and 11 um along depth), 1.56 (18 um), and capillary over plateau 0.74, 0.71, 0.73, 0.79 with D17 and 0.63, 0.58, 0.58, 0.62 with I1: `speckle_cv`, `looks_max`, `overlap_b` and `speckle_depth_um` have to be fitted together. Forms check: the entries that the fit proposed paired a CV with a constant that it was not fitted with; that pair, rendered on the AngioVue's check parts, cost 16.3 and 24.0 where the preset as it stands costs 10.9, and on networks the proposed numbers undid what the renderer update's form had gained (judge's beading -4.0 to -3.6 SD on the Triton where that form has -1.3). Continuity check: the patch at its start values made 10 of 17 superficial quantities worse on the held-out device |
| D21 | A label of a data set is drawn from the truth of the simulation: the geometry that was acquired. A rule that reads the picture (the expected picture value, the noise level) may choose among true vessels and never draws. Rules that read the picture alone are measuring instruments for what graders do: they are kept with the validation code and label no data set. A policy rule is data, so that its numbers can change without a change of the code that draws (section 6) | new: the coordinator's direction, on the grader check | Grader check: on ROSE-1 superficial no label read from the picture beats the label before once a real number sets the threshold (stricter -0.3, wandering -0.8, fitted -1.1 and -1.9, looser -2.3 points of Dice); a network taught such a label does the rule on real pictures (Dice with the rule's own marks 0.82 to 0.83 on ROSE-1 superficial and 0.95 to 0.96 on Giarratano; with the graders 0.68 and 0.86, where the rule itself has 0.66 and 0.87). Shown: these rules do not close the gap. Not shown: that a label which marks what a grader marks would not; the one label of that kind is D22 |
| D22 | The large-vessel label is cut by lumen: the arteries and veins of the slab of both complexes from one lumen on, each drawn as wide as a vessel of its lumen looks, less a margin. Cut and width curve are properties of the renderer's pictures and are set by a calibration that is run again after every change of the renderer; the two numbers of the graders stay (6.7) | the set maker of round 2 (`round2/judging/sets/README.md`, section 4); held by the transfer check and the grader check | Transfer check: this rule minus the pilot's on the same picture files +9.6 (+9.0 to +10.2) points of Dice in the rows of OCTA-500 and +3.7 (+3.3 to +4.1) at the graders' fraction, the same on the ten eyes that the rule was not set on. Grader check: Dice 0.878 and 0.879 / 0.878 and 0.880 (two trainings each on two patterns) on the development part of OCTA-500 with no real label in a training; +4.1 / +3.6 over the form read from the picture with the threshold set by a real number, in 150 of 150 eyes. It is a gain of knowing how these graders label and says nothing about another data set's graders |
| D23 | A training set for a test has the slab of the test's pictures: for a test whose pictures are projections of the whole inner retina (OCTA-500) the slab of both complexes, `all` (3.9, 7.3) | version 2 had the folder; the evidence is new | Transfer check: inner minus superficial +11.8 (+8.6 to +16.0) points in the rows and +3.5 (+2.5 to +4.9) at the graders' fraction, in every one of 16 pairings and in all four patterns; +0.9 with both marking equally much |
| D24 | The network is read as capillary specification 3 writes it: twelve roles, `kind` from the role, `pathway`, a description of fourteen keys and `drawn`, a layer file whose inner surface is 0 everywhere. The instrument reads a kind, a bed and the drawn roles (`interchange.TREE_ROLES`), and never a role by its number or by its name (2.1, 12) | capillary specification 3, section 1.3; the built core, whose sources find one role by its name and whose test helpers find two | `interchange.ROLES` of the base has thirteen roles, the port's twelve. The sources of the built core read a network of twelve roles as they are (run by the builder's review and again for this text, with the port's tables swapped in): the drawn role is `interchange.TREE_ROLES[0]`, the one role that `scene.legacy_network` and the phantoms of the measures find by name is `ROLES.index("capillary of a bed")`, which the port keeps as a name and renumbers, and `check_network` takes the range of `role` from `meta["roles"]`. What the port breaks is the tests: `tests/octa_helpers.py` calls `ROLES.index("kept vessel of the node table")`, a name that the port changes, and fails at import, and eleven test lines hold role numbers |
| D25 | Where the built core and version 2 differ in names and layout, the built layout stands: `Acquisition`, `QUIET`, `STREAMS`, `generator` and `checked_seed` are the randomiser's; `draw` takes `params`; the steps of the chain and the records of a scene are public; `acquire` is the door and the steps trust their caller; the depth axis ends by a floor, not a ceil (1.1, 1.3, 3.1) | the build, both reviews and the fix | the journal of the build (thirteen reports); the public names are pinned by `PUBLIC` in `tests/test_octa_package.py` |

Where a row names two designs, the parts are separate things and each is taken whole; nothing is an average
of two designs.

## 1. What is built

### 1.1 Modules and public functions

All under `src/vivarium_eye_vessels/octa/`; a name that begins with `vnv/` is under
`src/vivarium_eye_vessels/vnv/`. Type hints on everything, black at 94. Dependencies, all of them declared
requirements of the package already (`setup.py`): numpy, scipy, pandas with pyarrow, Pillow (PNG and JPEG
files only; no drawing with it), scikit-image (`skeletonize`: thinning of line labels, and the measures).
"Built" means: in the branch `wip/octa-instrument` at f929a9f, with tests (9.2). Where this section and
version 2 differ in a name of a built module, this section is the built code (D25).

| Module | Holds | State |
|---|---|---|
| `presets.py` | `Preset` and its parts, the six presets, the evidence of every number, `preset()`, `overlap_b`, `looks_gain`, `plateau_gain` | built; amended by package C (the forms of 3.15) |
| `surfaces.py` | the surfaces of an eye as the instrument reads them; slab bounds | built |
| `raster.py` | occupancy and looks of the cells, coverage, lines and strokes on a grid (numpy only) | built; C adds the rule of the looks |
| `scene.py` | `Scene`, `Grid`, `build_scene`, `check_network`, `legacy_network`, `flow_weight`, `border_um` | built; C amends how a role is found |
| `randomise.py` | `Acquisition`, `QUIET`, `draw`, the streams of random numbers of the whole instrument | built |
| `acquire.py` | `Shot`, `acquire` and the steps of the chain from the beam to the export (3.4, 3.6, 3.7, the merge of 3.8, 3.11, 3.12) | built as the core; C, 6 and 7 amend it |
| `compose.py` | reflectance, static noise, tails, composition and removal (3.8, 3.9, 5.2) | package 6 |
| `motion.py` | the scan plan, strips, displacements, bright and dark lines, blinks (3.5, 3.10) | package 7 |
| `labels.py` | `labels`, `LABELS`, `Policy`, `POLICIES`, `POLICY_EVIDENCE` (section 6) | package 8 |
| `dataset.py` | `write_dataset`, `finish_dataset`, the data dictionary of a data set and its check, the command `octa_dataset` | package 10 |
| `vnv/octa_measures.py` | the targets of section 8 as functions of a picture (a port of the measuring judge's `measures.py` with its self-tests), the bench, the rule of "near" | built |
| `vnv/octa_graders.py` | the rules of the picture alone: what graders of the public sets mark, as measuring instruments (6.8), and the calibration of 6.7 | package 9 |
| `vnv/octa_continuity.py` | the measures at equal length of line (8.8) | package 11a (it does not wait: the fit of package 9 guards with it) |
| `vnv/octa_fit.py` | the fits of section 4; reads real exports from the cache directory, refuses the test parts of the harness and the check parts of a fit that is not frozen (4.3), and is skipped where the sets are absent | package 9 |
| `vnv/octa_report.py` | the command `vnv_octa_report`: targets, bench and spread, real against rendered | package 11b |

Public names. The built modules have more than version 2 listed, because every step of the chain is a
function that another can take the place of; `PUBLIC` in `tests/test_octa_package.py` pins them (a name
more or less is a decision that is made there). What a later package adds is marked with its key.

```
# presets.py (built; the lines marked C are package C's)
@dataclass(frozen=True)
class SlabRule:
    top: tuple[str, float]          # surface name, offset in um (positive is deeper)
    bottom: tuple[str, float]
    removal: bool                   # the device removes projections from this slab
    gain: float                     # factor on the in situ flow of this slab; not on its noise or tails (3.9)

@dataclass(frozen=True)
class Noise:                        # static noise of one depth zone (3.9); levels in units of V
    top: tuple[str, float]
    bottom: tuple[str, float]
    family: str                     # "laplace" or "normal"
    scale: float
    offset: float
    cells_min: float                # K where the zone has no thickness
    cells_per_um: float             # growth of K with the thickness of the zone
    corr_fast_px: float             # along a picture row (along a B-scan of volume 0)
    corr_slow_px: float             # along a picture column (across the B-scans of volume 0)
    scale_per_um: float = 0.0       # C: growth of the scale with the thickness of the zone (3.9); 0: none

@dataclass(frozen=True)
class Motion: ...                   # as version 2: event_rate, strip_rate, bright_share, dark_share,
                                    # bright_strength, dark_gain, offset_um, hold_lines, raise_share,
                                    # raise_mean, blink_lines (3.5, 3.10)
@dataclass(frozen=True)
class Display: ...                  # as version 2: black, white, white_percentile, white_grey, gamma, levels,
                                    # jpeg_quality, local_background, row_offset_removal (3.11)
@dataclass(frozen=True)
class Preset: ...                   # the fields of section 4.1; every record checks itself when it is made

PRESETS: dict[str, Preset]          # angiovue_3mm, angiovue_6mm_hd, triton_3mm, triton_6mm, plex_3mm, plex_6mm
EVIDENCE: dict[str, dict[str, str]] # preset name -> place -> "<kind>: ..." (P, D, F, E, A; source, data set,
                                    # statistic); a place is a field or the way to a number inside one:
                                    # "display.white", "motion.event_rate", "noise.0.scale", "slabs.deep.gain"
def preset(name: str | None = None, /, **changes: Any) -> Preset
def overlap_b(pitch_um: float) -> float                     # Su 2016, Table 2, against the sampling step (3.4)
def looks_gain(speckle_cv: float, looks: float,
               law: str = "lognormal", pairs: int = 1) -> float     # C: law and pairs (3.7)
def plateau_gain(preset: Preset, speckle: float = 1.0) -> float     # the unit V of an acquisition (3.7)
LOOK_LAWS: tuple[str, ...]          # C: ("lognormal", "weibull")
LOOKS_RULES: tuple[str, ...]        # C: ("plus_one", "at_least_one")
def digest(preset: Preset) -> str   # C: SHA-256 of the fields of a preset as JSON with sorted keys: the state
                                    # of a preset with its forms, by which a calibration knows its pictures (6.7)
def rests_on_all_scans(name: str) -> tuple[str, ...]        # C: the places of a preset whose evidence says that
                                    # the number rests on all 39 scans of ROSE-1 (4.3); the README prints them
NOT_CLAIMED: tuple[tuple[str, tuple[str, ...]], ...]        # C: the lines of 4.7, each with the presets it holds for

# surfaces.py (built)
SURFACES: tuple[str, ...]           # "ILM", "NFL_GCL", "GCL_IPL", "IPL_INL", "INL_OPL", "OPL_ONL", "HFL_ONL",
                                    # "ELM", "EZ", "RPE", "BM", and the derived "ZEISS_OPL", "ZEISS_IPL"
class Surfaces:
    def boundary(self, name: str, x_mm: np.ndarray, y_mm: np.ndarray) -> np.ndarray   # um below the ILM
    def describe(self) -> dict[str, Any]      # kind, surfaces, depths_um, grid, digest: plain values
def from_layer_grid(grid: Mapping[str, np.ndarray]) -> Surfaces    # the PREFIX_layers.npz of the exchange format
def flat(depths_um: Mapping[str, float]) -> Surfaces               # constant surfaces
def slab_bounds(surfaces: Surfaces, rule: SlabRule | Noise, x_mm: np.ndarray,
                y_mm: np.ndarray) -> tuple[np.ndarray, np.ndarray]                   # top, bottom in um; bottom >= top

# raster.py (built): places in pixels of the grid given, radii and depths in um
DZ_UM = 5.0; COVER_FULL = 255; LOOKS_ONE = 100; THINNEST_UM = 0.2; LINE_STEP_PX = 0.25
class Occupancy(NamedTuple): cover; moving; looks; counts
def occupancy(start, end, depth_um, radius_um, shape, fine_um, k_top, cells, weight=None,
              looks_rule: str = "plus_one") -> Occupancy                             # C: looks_rule (3.2)
def coverage(start, end, radius_um, shape, fine_um, group, groups) -> np.ndarray     # cover without depth, by kind or bed
def lines(start, end, shape, rank=None) -> np.ndarray       # the number of the piece on each pixel, -1 for none
def strokes(start, end, width_px, shape, rank=None) -> np.ndarray
def values_of(holder: np.ndarray, value: np.ndarray, elsewhere: float = 0) -> np.ndarray

# scene.py (built)
FINE_PER_A_SCAN = 4; A_SCANS_BEYOND = 8; MOST_CELLS = 200; CELL_FREE_LAYER_UM = 0.9
LEAST_LUMEN_FRACTION = 0.02; BEAMS_KEPT = 2; FLAT_DEPTHS_UM: Mapping[str, float]
class Grid: ...                     # 3.1; at_a_scans(fine_map), blocks(fine_map), pitch_um, fine_um, a_scans,
                                    # k_top, k_bottom
class Pieces: ...                   # the pieces that can reach the fine grid: ends, depths, radii, kind, bed,
                                    # role, strand, tree_segment, speed, weight, row in the segment table
class Slab: ...                     # top, bottom at every A-scan; first, end, holds(k); lumen on the fine grid
class Zone: ...                     # top, bottom at every A-scan; thickness_um
class Cell(NamedTuple): cover; moving; looks
class Scene: ...                    # 1.2
def border_um(preset: Preset) -> float
def flow_weight(speed_mm_s, radius_mm, preset: Preset, cell_free_layer_um: float) -> np.ndarray
def check_network(nodes: pd.DataFrame, segments: pd.DataFrame, meta: dict[str, Any]) -> None
def legacy_network(nodes: pd.DataFrame, segments: pd.DataFrame, meta: dict[str, Any],
                   depths_um: Mapping[str, float] | None = None,
                   layer_grid: Mapping[str, np.ndarray] | None = None
                   ) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any], Surfaces]   # 2.3
def build_scene(nodes: pd.DataFrame, segments: pd.DataFrame, meta: dict[str, Any], surfaces: Surfaces,
                preset: Preset, centre: tuple[float, float] | None = None) -> Scene

# randomise.py (built)
STREAMS: dict[str, int]             # the streams of random numbers of the whole instrument (1.3)
def checked_seed(seed: Any) -> int
def generator(seed: Any, stream: str, *key: int) -> np.random.Generator
@dataclass(frozen=True)
class Acquisition: ...              # the settings of one scan (section 5.1); Acquisition() is the nominal scan
QUIET: Acquisition                  # no noise, speckle, motion, tails or processing
POPULATIONS = ("healthy", "clinic")
PARAMS: dict[str, Any]; EVIDENCE: dict[str, str]
def parameters(params: Mapping[str, Any] | None = None) -> dict[str, Any]
def draw(preset: Preset, seed: int, amount: float = 1.0, population: str = "healthy",
         only: Sequence[str] | None = None, params: Mapping[str, Any] | None = None) -> Acquisition

# acquire.py (built; `Acquisition` and `QUIET` can be imported from here too)
CELL_KEY = 1000; FAST_AXES = ("x", "y")
@dataclass(frozen=True)
class Shot:
    images: dict[str, np.ndarray]   # slab -> uint8 picture on the export grid
    linear: dict[str, np.ndarray]   # slab -> float32 on the export grid, in units of V, before the display curve
    clean: dict[str, np.ndarray]    # slab -> float32 on the export grid: the noise-free signal C_S of 3.7
                                    # (1 = free flow), in the acquired geometry, merged and smoothed as the picture
    raw: dict[str, np.ndarray]      # slab with removal -> the same slab before removal, uint8
    record: dict[str, Any]          # 3.12
class Sampled(NamedTuple): cells; signal; lumen; looks          # the cells as the A-scans of one volume read them
class Projection(NamedTuple): flow; clean; looks; lumen; unseen # one volume, slab by slab
def beam_um(preset: Preset, acquisition: Acquisition) -> float
def beam_sigmas_px(preset: Preset, beam_fwhm_um: float) -> tuple[float, float]
def cell_under_beam(cell: Cell, sigma_px: tuple[float, float], overlap_b: float
                    ) -> tuple[np.ndarray, np.ndarray, np.ndarray]                   # s, o, l of 3.4
def cells_at_a_scans(scene: Scene, beam_fwhm_um: float, volume: int,
                     shifts: np.ndarray | None = None) -> Sampled                    # 7: shifts, the array of
                                                                                     # 3.5 (rows, columns, 2)
def looks_seen(lumen, looks, above, looks_max: float) -> np.ndarray
def speckle_normals(seed: int, stream: str, volume: int, cell: int, shape: tuple[int, int], corr: float,
                    depth_um: float = 0.0) -> np.ndarray
def largest_look(normals, looks, speckle_cv: float, law: str = "lognormal", pairs: int = 1) -> np.ndarray   # C
def project(scene: Scene, sampled: Sampled, seed: int, volume: int, speckle_cv: float, slabs: Sequence[str],
            looks_max: float | None = None, stream: str = "speckle", above: bool = False) -> Projection      # 6: above
def merged(volumes: Sequence[np.ndarray], smooth_px: float) -> np.ndarray
def processed(picture_v, display: Display, processing: float, pitch_um: float) -> np.ndarray
def white_of_shot(display: Display, black: float, superficial_v: np.ndarray | None = None) -> float
def grey_levels(picture_v, black: float, white: float, gamma: float = 1.0, levels: int = 256) -> np.ndarray
def exported(grey: np.ndarray, export_pixels: int, jpeg_quality: int | None) -> np.ndarray
def acquire(scene: Scene, seed: int, acquisition: Acquisition | None = None,
            slabs: Sequence[str] | None = None) -> Shot
def settings_without_a_step() -> dict[str, float | int]          # C, and taken out again by 7b: the settings
                                                                 # that `acquire` still refuses, each with the
                                                                 # value at which its step does nothing (7.1)

# compose.py (package 6; signatures in 10.2)        motion.py (package 7; signatures in 10.2)

# labels.py (package 8)
LABELS: dict[str, dict[str, str]]           # name -> dtype, unit, definition, slabs
@dataclass(frozen=True)
class Policy: ...                           # one rule of a public label set, as data (6.5)
POLICIES: dict[str, Policy]                 # policy_all, policy_large, policy_thick, policy_thin, policy_deep
POLICY_EVIDENCE: dict[str, dict[str, str]]  # policy -> number -> kind, value, data set and part, citation, count, tag
CALIBRATIONS: tuple[dict[str, Any], ...]    # the calibrations of the large-vessel label that have run (6.7): digest
                                            # of the preset, slab, pixel size, digest of the parameters of the
                                            # capillary model, eyes, cut, width curve, version of the package
def labels(scene: Scene, shot: Shot, slabs: Sequence[str] | None = None, fine: bool = False,
           policies: Mapping[str, Policy] | bool = True) -> dict[str, np.ndarray]

# dataset.py (package 10)
FORMAT_VERSION: int                         # 1: file names, columns, units, pixel values of a data set (section 7)
TABLES: dict[str, ...]                      # scans.parquet and eyes.parquet: column, type, unit, meaning
PICTURES: dict[str, ...]                    # every kind of picture file: folder, type, what a value means
KNOWN_MISSES: tuple[str, ...]               # the list of 8.6 as sentences, which the README prints (7.4)
def other_files(...) -> dict[str, str]      # every other file of a data set, by pattern, with one line each
def check_dictionary(out: Path) -> None     # raises if the tree and the dictionary do not describe each other
def scene_of(eye: int, field: str | tuple[float, float], preset: Preset, seed: int = 0,
             networks: Path | None = None, flow: bool = False, fixation: bool = True,
             params: dict[str, Any] | None = None) -> tuple[Scene, dict[str, Any]]
                                            # the scene of one eye, field and preset in memory, with the description
                                            # of its network: what a run of write_dataset builds for a scene (7.1),
                                            # and what the fit, the calibration and the report call (4.3, 6.7, 8)
def write_dataset(out: Path, eyes: Sequence[int], presets: Sequence[str],
                  fields: Sequence[str | tuple[float, float]],   # "fovea", "disc", "temporal" or (x, y) in mm
                  scans_per_scene: int = 1, amount: float = 1.0, population: str = "healthy",
                  seed: int = 0, slabs: Sequence[str] | None = None,       # None: every slab of each preset
                  networks: Path | None = None, legacy_networks: bool = False, keep_networks: bool = False,
                  flow: bool = False, harness: bool = True, fine_labels: bool = False,
                  png_labels: bool = False, fixation: bool = True, mirror: bool = True,
                  eye_digits: int | None = None, params: dict[str, Any] | None = None,
                  finish: bool = True) -> None
def finish_dataset(out: Path) -> None       # the closing step: tables, harness folders, README, check
```

`preset(name, **changes)` returns the named preset with the given fields replaced and raises `ValueError`,
naming the entry, for a name that `PRESETS` does not have, for a second name among the changes (a preset
keeps the name of the one it was made from; `dataclasses.replace(made, name=...)` gives it another), for a
field that `Preset` does not have, for a value of another kind than the field holds, for a form that is
not one of its words and for a pair of another length. A record field takes its record, not a dict: one
number of a record is changed with `display=dataclasses.replace(PRESETS[name].display, white=1.2)`; the
data set command translates the nested dicts of a params file itself (7.1). `Acquisition` is a frozen
dataclass that checks its values, so a misspelt setting cannot pass (`TypeError`) and a value of another
kind raises `ValueError` by the name of the setting.

**Doors.** What comes from outside is checked where it comes in, with a `ValueError` that names the entry:
`presets.preset` and the records of a preset, `surfaces.from_layer_grid` and `flat`, the functions of the
raster that draw, `check_network` and `build_scene`, `randomise.draw` and `parameters`, `acquire`, and in
the measures `valid_mask`, `measure_picture`, `measure_scan` and the phantoms. A function behind a door
trusts its caller: the steps of the chain, `border_um`, `plateau_gain` and `slab_bounds`. Such a function
checks by itself only what would otherwise give a wrong array without a word (`flow_weight`: a speed
below 0, a radius not above 0; `beam_sigmas_px`: a width below 0; `cell_under_beam`: a constant below 0;
`project`: a slab that the preset lacks). Every new function that takes something from outside the
package (`labels`, `write_dataset`, the commands, the fit's readers) is a door.

### 1.2 Scene, acquisition, preset

A **preset** is numbers and names only (section 4): the scan pattern, the constants of the law, speckle and
looks, noise, tails and removal, motion rates, the slab rules, the display. It holds no array and reads no
file.

A **scene** is built once for a network, its surfaces, a preset and a field centre, and is never changed:

- the grids: the A-scan grid (`a_scans` x `b_scans` over `field_mm`), the fine grid (four fine pixels per
  A-scan in each axis and a margin of 8 A-scans on every side), the depth axis (cells of 5 um from
  `z_top` to `z_bottom`, 3.1);
- per cell, on the fine grid and as uint8: the occupancy, the moving occupancy and the looks (3.2);
- per slab of the preset the top and bottom on the A-scan grid, and per noise zone its thickness (3.9);
- the tables of the segments in the field with their flow weights, read only;
- what the labels need of the network (section 6), made on first use;
- counts: segments in the field, segments outside the depth axis (always 0, see 3.1), segments without a
  speed, segments with speed 0, and per slab the lumen area fraction, with a warning in `scene.notes` when a
  slab holds less than 0.02 (both prototypes render a nearly empty Zeiss deep slab without a word).

A scene may keep two things per fast axis and beam width, for at most two beam widths, the older one
dropped: (a) the cells of the undisplaced scan at the A-scans (signal, lumen share and looks: S, O and Phi
of 3.6), and (b) per slab the two fine maps that the labels need (6.4: the largest noise-free signal that
is seen in the slab, and the looks that are seen in it), and for a slab that does not begin at the ILM the
same two maps of the cells above its top (in every preset of this text those are the maps of its
superficial slab, which ends where the deep slab begins). A displaced B-scan reads (b) shifted by its
offset, so `labels` does not repeat the beam step. Nothing else is cached, and no result may depend on
whether a cache was used (tested). The nominal beam is always one of the two. Sizes of (a) and (b)
together for one beam width, as float32: 0.18 GB (A3), 0.34 GB (A6), 0.11 GB (T6), 0.30 GB (P6). Nothing
is written beside the code.

An **acquisition** is one scan: `acquire(scene, seed, acquisition)` runs the chain of section 3 and returns a
`Shot`. `Acquisition()` is the nominal scan of the device (median signal strength, the preset's own motion
rates, no blink, no defocus, no shadow); `QUIET` gives the display of the noise-free signal.

**As built** (the scene of work package 4, the acquisition of work package 5):

- The three arrays of a scene are kept sparse always: of each cell the fine pixels on which the raster
  wrote. `Scene.cell(k)` gives one cell as dense arrays that cannot be written to (`Cell`: `cover`,
  `moving`, `looks`); no attribute holds all cells as one array, and a cell is the same whichever cells are
  drawn with it and however deep the depth axis reaches. Where no piece of a cell has a flow weight below 1,
  `moving` is `cover`.
- `Scene.cached(beam_um, name, make)` keeps what was computed for the width of a beam, under a name that
  carries the fast axis, for at most two widths (`BEAMS_KEPT`), of which the beam of the preset is always
  one; `Scene.kept(name, make)` keeps what depends on the scene alone, made on first use; what is kept
  cannot be written to, and `Scene.without_cache()` is the same scene keeping nothing (for the test that no
  result depends on a cache). Of the two things above, (a) is built; (b) is made by `labels` (package 8).
- Nothing of a scene can be written to: its arrays, its slabs and counts, and the description of the
  network that it keeps (`scene.meta`: a copy whose dicts and lists refuse a change at every depth;
  `copy.deepcopy` of it gives plain dicts and lists). A scene is built where it is used: it cannot be
  pickled or copied, and 7.2 has every process build its own.
- `scene.counts`: `segments_in_field` (the pieces that can reach the fine grid: the field and eight A-scans
  beyond it, so more than the field alone), `segments_too_thin`, `segments_outside_depth_axis` (always 0),
  `segments_without_speed`, `segments_with_speed_0` and the `lumen_fraction` of each slab.
- **The built core takes two kinds of scan**: `Acquisition(background=0, tails=0, motion=0)` with any
  `speckle`, `display_gain`, `black_shift`, `defocus_um` and `processing`, and `QUIET`. A scan that asks
  for a step that is not built is refused with `NotImplementedError` naming the setting (`signal`,
  `background`, `tilt`, `vignette`, `floaters`, `blinks`, `motion`, `tails`: the table `_WITHOUT_A_STEP` of
  `acquire.py`), not rendered without it. So `acquire(scene, seed)`, `Acquisition()` and every scan that
  `randomise.draw` gives are refused until packages 6 and 7 are in; each of them takes its entries out of
  that table together with the step that acts on them.

### 1.3 What is deterministic, and what a seed fixes

1. `build_scene` is a function of its arguments. The network tables and the surfaces are the same before and
   after (tested by a hash of the tables).
2. `acquire(scene, seed, acquisition, slabs)` is a function of its arguments: the same call gives the same
   arrays, byte for byte, in the same numerical environment, in a fresh process and after other work in the
   same process (both prototypes hold this: 101 and 82 arrays). JPEG bytes (Triton) are compared on one
   environment only; `shot.linear` and the picture before the JPEG step carry the test elsewhere.
3. **A seed is a whole number from 0 up**, checked as `retina.dataset` checks it: what `operator.index`
   accepts and is not a `bool`, of any size. `acquire`, `draw` and `write_dataset` raise `ValueError` for a
   negative seed and for anything else (1.5; also 3.0: a float cannot say which whole number was meant
   from 2^53 on). 2^64 + 5 is accepted and is a seed of its own, not the seed 5 (`SeedSequence` takes the
   whole number).
4. Every random field has a generator of its own, `randomise.generator(seed, stream, *key)`, which is
   `numpy.random.default_rng(numpy.random.SeedSequence([seed, STREAMS[stream], *key]))`. `STREAMS` is a
   table of stream numbers in `randomise.py` that are never reused: `plan` 7001, `strips` 7002, `speckle`
   7003, `tail` 7004, `noise` 7005, `texture` 7006, `floaters` 7007, `randomise` 7008 (built), and new in
   this version `plateau` 7009 (3.7). The data set command has a table of its own, `DATASET_STREAMS` in
   `dataset.py`: `scan` 7101, `fixation` 7102, `side` 7103 (7.1). **A stream number is never 0 and lies
   above everything that a volume or an index can be**, because numpy takes a seed in words of 32 bits:
   `SeedSequence([2^64 + 5, n])` is `SeedSequence([5, 0, 1, n])`, so after a long seed a small stream number
   would spell the stream, volume and index of another seed. The key of a field of an acquisition is its
   volume and an index: for the field of a depth cell the absolute number of the cell plus
   `acquire.CELL_KEY` = 1000 (cell 0 begins at the ILM of the layer model; a cell above it has a number
   below 0, and a key holds none), else 0. The keys of every stream, so that no builder has to choose one
   (`speckle` is built and `noise` is held by a built test; the others are of packages C, 6 and 7):
   `speckle` (volume, cell + 1000); `tail` (volume, cell + 1000); `plateau` (0, cell + 1000) (3.7); `noise`
   (0, zone), the zones numbered as the preset holds them; `plan` (volume, 0) for the events of a volume,
   (volume, 1) for its raises and (0, 2) for the blinks; `strips` (0, axis); `texture` (volume, 0);
   `floaters` (0, 0), for each floater in turn its centre u, its centre v, its length, its width, its angle
   and its depth (5.2: u grows with x, towards the right of a picture, and v with y, towards its top);
   `randomise` has no key. Every variate of these streams is made from uniform or standard normal numbers
   that are taken by calls of a fixed size (a whole number from one uniform number u as low + floor(u x
   count), a Poisson or an exponential number from one uniform by the inverse of its distribution
   function, as the built randomiser does), so that what one part of a scan draws never moves what
   another draws. Generators are made for the cells that hold lumen (and, where
   `speckle_depth_um` is above 0, for the cells about them that their series reaches), not for every cell
   of the depth axis: a scene without lumen under surfaces far above the layer model has cells whose number
   plus 1000 is below 0, and none of them needs a random field. No stream is named by a hash of text (the
   export prototype sums character codes), and no field is drawn for "the volume as a whole": the speckle
   of cell k does not depend on how many cells the scene has (in the thin volume a taller volume gives
   another picture for the same seed).
5. A seed fixes: the motion plan of every volume and the strips, the speckle of every cell, the noise of
   every zone, the texture of motion lines, the places of shadows. Switching one of them off, or asking for
   fewer slabs, leaves the others as they were. One slab alone gives the picture it gives together with
   the others; on a device with a white per picture (3.11) the superficial slab is then computed for the
   white and not returned.
6. Different seeds are independent: correlation of the background of two seeds below 0.02 in absolute value
   on a field without vessels, of the speckle on wide vessels below 0.08 (T-A4).
7. `randomise.draw(preset, seed, amount, population, only, params)` draws every number it could need, in a fixed
   order, before it uses any; so a seed means the same scan at every `amount` and for both populations, only
   weaker or with fewer of its events (tested; the export prototype promises this and fails it for 32 and 39
   of 200 seeds).
8. Neither `numpy.random`'s global generator nor the engine's is read or advanced.
9. **Between numerical environments nothing is promised to the last bit.** The same call gives the same
   arrays in one process and in a fresh one of the same environment (tested by digests). With other
   instruction sets of the processor (measured in the build on one machine, with the kernels of numpy
   switched) every picture, JPEG included, every linear and clean map, every cell, sampled map, normal
   number and draw was the same to the last bit; what differed in its last digits was the unit V (17 of
   32 values of `looks_gain`, up to 2.2e-15 of the value), 3 of 2,001 flow weights, the white of a Triton
   shot and 4 to 7 of the 112 measures of a picture (up to 3.4e-14). The float maps came out equal only
   because a difference in the last digit of V did not cross a rounding. So a test compares arrays within
   one environment and a stored number with a tolerance (1e-12 for `THE_SCAN_OF_THE_SEED` of the
   randomiser, 1e-6 for `REFERENCE_NUMBERS` of the measures). One stored digest spans machines:
   `REFERENCE_SCAN_SHA256`, of an 8-bit picture in the tests of the measures; if it moves on a new
   machine, the picture is compared by its numbers before the digest is replaced.

## 2. Input

### 2.1 The network

Exchange format version 1 as `capillaries_spec_v3.md`, section 1.3, has it and as `retina/interchange.py`
defines it: `nodes`, `segments`, `meta` and the layer grid, as `retina.interchange.load` and
`retina.capillaries.network` return them. The format is built in the base (`interchange.py`: `validate`,
`save`, `load`); the port changes its roles before it writes its first network (the base has thirteen,
the port twelve), and by the base's own rule that needs no new version number. Read, and only these:

| Table | Column or key | Use |
|---|---|---|
| nodes | `x`, `y` (mm) | place |
| nodes | `depth` (mm below the ILM of the layer model at (x, y), of the centre of the lumen; the format allows a negative value) | cells, slabs |
| segments | `a`, `b` | end nodes |
| segments | `radius` (mm, of the lumen) | occupancy, looks, labels |
| segments | `kind` (1 artery, 2 vein, 3 capillary; it follows from the role) | labels |
| segments | `bed` (0 to 3; 4 between beds) | labels |
| segments | `role` (a place in the roles of the format) | read through `interchange.TREE_ROLES` only: is the piece a drawn vessel (a kept segment or a stem of the node table) or not |
| segments | `speed` (mm/s, mean over the lumen; NaN if not solved) | flow response |
| segments | `strand` (the vessel between two junctions; -1 on a drawn piece) | policy labels that keep or drop a whole vessel |
| segments | `tree_segment` (for a drawn piece the row of the node table on whose segment it lies, a straight stretch of about 40 um; -1 else) | checked and kept with the pieces of a scene; **not used to group**: a whole drawn vessel is the chain of drawn pieces between two forks, which `labels` finds from `a`, `b` and the drawn roles (6.5) |
| meta | `format_version` (must be 1), `field` (`centre`, `side`, `margin`) | checks |
| meta | `roles` (the names of the roles; where it is absent, those of `interchange.ROLES`) | the range of `role` |
| meta | `avascular_zone["outline_mm"]` (a closed polygon, or null) | zone label |
| meta | `flow["cell_free_layer_um"]`; where it is absent, 0.9 um and a note in `scene.notes` (as built, for every network without the key; from package C only where a piece has a speed, so that a network without a solve gets one note and not two) | speed of the red cells (3.3) |
| meta | `flow["solved"]` (false for a network that was made without a solve: every speed is then NaN) | a note in `scene.notes` (package C) |
| meta | `seed`, `anat`, `traits` | copied into the record of a shot |

Columns and keys that the instrument does not know are ignored (`pressure`, `tree_node`, `flow` of a piece,
`pathway`, and of the description `pathways`, `collecting_venules`, `crossings`, `removed`, `parameters`,
`provenance`, `drawn`); a `kind`, `bed` or `role` outside its list is refused.

**Roles are read by what they are, never by a number or a name** (D24). The roles as the port writes them
(`interchange.ROLES`, `ROLE_KINDS`, `ROLE_BEDS` after its work package A):

| Role | Name | `kind` | `bed` |
|---|---|---|---|
| 0 | kept segment of the node table | 1 or 2 | 1 |
| 1 | stem | 1 or 2 | 1 |
| 2, 3 | arteriole, venule of a bed | 1, 2 | 0 to 3 |
| 4, 5 | arteriole, venule between beds | 1, 2 | 4 |
| 6 | collecting venule of the deep bed | 2 | 3 |
| 7 | capillary of a bed | 3 | 1 to 3 |
| 8 | terminal ring | 3 | 1 |
| 9 | innermost capillary of a deeper bed | 3 | 2, 3 |
| 10 | radial capillary of the nerve fibre layer | 3 | 0 |
| 11 | capillary between beds | 3 | 4 |

`TREE_ROLES` = (0, 1): the drawn vessels. A capillary is a piece of `kind` 3 (the roles 7 to 11 of the
port; 9 to 12 of the base as built). The instrument uses three things of this table and nothing else:
`kind` for what a vessel is, `bed` for where it lies, and `role in interchange.TREE_ROLES` for "a vessel
of the node table" (the drawn vessels, which a label keeps or drops as chains between forks, 6.5). Where the instrument
has to write a role (the adapter of 2.3, the phantoms of the bench, the networks of the tests), it writes
one of two, each read from the format's own tables: **a drawn vessel**, `interchange.TREE_ROLES[0]`, and
**a capillary of a bed**, the first role of the format whose only kind is the capillary and whose beds
hold the superficial bed (`ROLE_KINDS`, `ROLE_BEDS`: role 9 of the base, role 7 of the port). The same
code is then right under the thirteen roles of the base and under the twelve of the port, the stand-in
networks keep the roles that they have today, and no picture depends on it (the chain reads no role).
**What the built core does today** (read, and run with the port's twelve roles swapped into `interchange`
in memory: the builder's review, and again for this text). Its sources read a network of twelve roles
as they are: the drawn role is `interchange.TREE_ROLES[0]`; the one role that they find by name is
capillary of a bed, which the port keeps (`scene.legacy_network`, the phantoms of the measures: they
then write the roles 0 and 7, `check_network` accepts them and `interchange.validate` passes); and
`check_network` takes the range of `role` from `meta["roles"]`. What the port's work package A breaks is
the tests: `tests/octa_helpers.py` finds kept vessel of the node table by name and fails at import, and
with it every test file that imports it, and eleven test lines hold role numbers. Package C replaces
the lookup by name in the two sources by the rule above, so that a later renaming cannot break them,
and makes the helpers and those tests read the format's tables (10.2).

`check_network` raises `ValueError` with a message that names the entry and the first row that has it,
before any memory is taken, for: a description that is no dict; a missing key (`format_version`, `field`
with `centre`, `side` and `margin`, `avascular_zone` with `outline_mm`, `seed`, `anat`; `flow` and `traits`
may be absent) or a missing column (`x`, `y`, `depth`; `a`, `b`, `radius`, `kind`, `bed`, `role`, `speed`,
`strand`, `tree_segment`); a `format_version` other than 1; an outline that is neither null nor three or
more finite points; a `cell_free_layer_um` that is no number of 0 or more; tables that are no DataFrames,
a column that holds no numbers, a node index that does not number the rows from 0, an `a` or `b` that
names no node; an empty segment table; a coordinate, depth or radius that is not finite; a radius of 0 or
less, or above 0.2 mm (a table in um); a depth outside -0.3 to 1.5 mm (a table in um); a speed that is
negative (the format has none: `speed` is an absolute value) or infinite; a `kind`, `bed` or `role` that
it does not know. It is the instrument's own check and does not call `interchange.validate`: the stand-in
networks of 10.1 are read by it and would not pass the format's rules. `build_scene` calls it first, then
refuses a preset that cannot be laid out (by the name of the one field that is wrong), then raises when
the field with its border is not inside the square of `meta["field"]` (side + 2 margin about the centre;
1e-9 mm of slack), so a field outside the network cannot give a picture of noise without a word. The
**border** is 8 pitches plus 3 sigmas of the nominal beam (11 um): the fine grid reaches 8 A-scans beyond
the field (6 for the largest displacement of a B-scan, 3.5, and the rest for the beam with its travel,
whose filter ends at 4 sigmas), and a lumen that reaches into the grid from just outside has to be in the
tables. That is `scene.border_um(preset)`: 86 um (T3), 90 (A3), 91 (P3), 107 (P6), 131 (A6) and 161 um
(T6). The room is counted for the nominal beam; 3.5 says what a displaced B-scan of a defocused scan does.

The seventeen cases of the engineering judge's `design/judging_instrument/engineering/tools/edge_cases.py`,
and where each is decided:

| Case | What happens | Decided in |
|---|---|---|
| baseline | accepted. In the built core the baseline is the scan `Acquisition(background=0, tails=0, motion=0)`; from packages 6 and 7 on, `acquire(scene, seed)` | - |
| seed -1; seed 1.5 | `ValueError` | `acquire` (and `draw`, `write_dataset`): 1.3, point 3 |
| seed 2^64 + 5 | accepted; a seed of its own | the same |
| field outside the network (centre 30 mm away) | `ValueError` | `build_scene` |
| segment table without rows; one node with x = NaN; radius 0; negative radius; signed speed; kind 7; bed 9; no `speed` column; no `bed` column; depth in micrometres | `ValueError` naming the entry | `check_network` |
| an acquisition setting that does not exist | `TypeError` | the constructor of `Acquisition` (a frozen dataclass) |
| a slab that the preset does not have | `ValueError` naming the slab and the slabs of the preset | `acquire` and `labels` |

Accepted on purpose: unknown columns, a missing `flow` entry of the meta, NaN speeds, a piece longer than
15 um (below).

What is required of the network (the list with the state of each requirement is in section 12):

- complete to the border above (86 to 161 um) beyond the field on every side (the format gives 0.4 mm);
- straight pieces no longer than 15 um (the port gives 12 um for a drawn vessel and 12.5 um for any other), so that a piece lies in one or two
  cells and in one B-scan. A longer piece is drawn rightly by the raster and is neither refused nor
  split (every stand-in network has such pieces, up to 166 um); what a long piece spoils is a label
  line through displaced B-scans (6.3), so package C adds the count `segments_over_15um` to
  `scene.counts` (the pieces of the scene, those that can reach its fine grid, whose length in space,
  depth included, is above 15 um), and the data set command writes it into the row of a scan;
- `radius` is the lumen. Whether the instrument should draw the lumen or the column of red cells is the
  setting `scatter_inset_um` (3.2);
- `speed` for every segment, at the level that is measured in people (red cells in capillaries at 1.0 to 1.6
  mm/s); the instrument dims what is slow (3.3). A network without a solve (`capillaries.network` with
  `flow=False`, its default) has NaN everywhere and is rendered with saturated flow, which is how every
  start value of this text was run; the data set command says in its record which it was (7.1);
- `depth` consistent with the surfaces: the same ILM, everything that moves a bed in depth already in
  `depth`.

### 2.2 The surfaces

An object with `boundary(name, x_mm, y_mm)` in um below the ILM of the layer model (the thin volume's
interface, which took all three capillary designs). `from_layer_grid` reads the arrays of
`PREFIX_layers.npz` (`x`, `y` on a grid of 20 um over field and margin, and eleven surfaces in mm) and
interpolates bilinearly; `flat` gives constant surfaces for tests and for networks that have no layer
file. There is no maker from the layer model itself in the instrument: the layer grid that
`capillaries.network` returns has the surfaces of the eye (`Layers.boundaries` on the grid of the format,
at whole multiples of 0.02 mm so that two fields share their points). Names and what is read:

| Name | Array of the layer file | Read by |
|---|---|---|
| `ILM` | `z_ilm`: the inner surface. 0 everywhere in a network of the port (capillary specification 3, 3.4, rule 5: nothing in its rules takes the cover of a vessel away); the format allows a surface that is negative where a drawn vessel rises above the layer model, and the instrument reads it as it comes | top of every slab that begins at the ILM; top of the depth axis |
| `NFL_GCL`, `GCL_IPL` | `z_nfl_gcl`, `z_gcl_ipl` | nothing in the chain; reports |
| `IPL_INL` | `z_ipl_inl` | AngioVue and Triton slabs |
| `INL_OPL` | `z_inl_opl` | optional AngioVue slabs "intermediate" and "deep_plexus" |
| `OPL_ONL` | `z_opl_onl` | AngioVue and Triton slabs; bottom of the depth axis |
| `HFL_ONL`, `ELM`, `EZ` | `z_hfl_onl`, `z_elm`, `z_ez` | nothing in the chain |
| `RPE` | `z_rpe`: the surface that a device fits to the pigment epithelium | Zeiss rule; slab "retina" |
| `BM` | `z_bm`: Bruch's membrane | nothing in the chain |
| `ZEISS_OPL` | `RPE` - 110 um | Zeiss slabs |
| `ZEISS_IPL` | 0.7 x `ZEISS_OPL` | Zeiss slabs |

As built: `from_layer_grid` takes any mapping (a dict or the open file), copies the arrays, refuses by
name a grid without `z_ilm`, `z_ipl_inl`, `z_inl_opl`, `z_opl_onl`, `z_rpe` or `z_bm` (a file of version 1
of the capillary specification, whose `z_rpe` was Bruch's membrane), and lets the five surfaces that the
chain does not read be missing (asking for one then raises). **It has no depth outside the grid**
(`ValueError`, with 1e-6 mm of slack on the edge): a piece is in a network when its middle lies in field
and margin, so an end node can lie half a piece outside the layer grid, and the scene asks the surfaces
on its own grid (field and border, well inside the margin) and never at the nodes. `flat` takes any
non-empty subset of the eleven names and refuses the two Zeiss names, which follow from `RPE`. A name
that the surfaces do not have raises `ValueError`; a surface that is not finite somewhere in field and
margin raises. `slab_bounds` takes a `SlabRule` or a `Noise` (both have the two bounds). No reflectance is
read (D15).

**The surfaces after the base's changed defaults.** The instrument holds no number of the layer model:
a slab is cut from the surfaces of the layer file of its network, whatever model wrote it. The
development branch now has `retina/layers.py` with two defaults changed against the appendix of capillary
specification 2: the distance from the external limiting membrane to Bruch's membrane is 77 + 14
exp(-(r / 1.0)^2) um where it was 80 + 9 exp(-(r / 0.5)^2), and the blend between the sheets of the
nerve-fibre bed. The first moves the surfaces between the outer plexiform layer and Bruch's membrane and
none above them. Computed with the package for one eye (seed 11, along the horizontal meridian temporal
of the fovea; the new defaults against the old as an override): `z_rpe` lies 0.5 um higher at the fovea,
1.15 um at 0.5 mm, 0.5 um at 1 mm, and 0.7 to 0.75 um lower at 2 and 3 mm; `z_elm` 2.0 um higher at the fovea
(4.6 at 0.5 mm) and 3.0 lower at 3 mm; the cut of the Zeiss rule (`ZEISS_IPL`) 0.35 um higher at the
fovea, 0.8 at 0.5 mm, and 0.5 lower at 2 and 3 mm. So: no slab of an AngioVue or Triton preset moves;
the Zeiss slabs and the slab `retina` of a network of the port lie up to about 1 um from where the
numbers of version 2 put them (3.9, Q9), which is a fifth of a cell. Two places of the built core still
hold the older numbers, on purpose: the adapter of 2.3, which completes layer files that were written
under the older model, and its tests. They are not a mirror of the layer model and go with the adapter.
Nothing of this was rendered.

### 2.3 Networks from before the exchange format had a version

The designs' networks as the measuring judge cached them (`judging_instrument/work/nets/`: nodes `x`, `y`,
`depth`; segments `a`, `b`, `radius`, `kind`, `bed`, `flow`, `speed`; a JSON with `seed`, `field`, `anat`,
`avascular_zone_outline_deg_mm`, `bed_coding`, `source`; no layer file) are what the first checkpoint and
the work packages up to 8 and 10 run on (10.1). `check_network` refuses them as they are (no `role`,
`strand`, `tree_segment`, `format_version`, `avascular_zone`). `legacy_network(nodes, segments, meta,
depths_um, layer_grid)` (built) returns copies of the tables that it accepts, and surfaces:

- segments: `role` = the role of a drawn vessel where `kind` is 1 or 2 and that of a capillary of a bed
  where `kind` is 3, both found as 2.1 says (a `role` column that exists is of a design's own list and is
  kept as `role_legacy`); `strand` = -1 and `tree_segment` = -1 on every row. Other columns are left alone.
- meta: `format_version` = 1; `roles` = the names of `interchange.ROLES` (a list that the description
  had is kept as `roles_legacy`); `avascular_zone` = `{"outline_mm": polygon}` with the polygon of
  `avascular_zone_outline_mm` where the JSON has that key, else made from `avascular_zone_outline_deg_mm`
  (pairs of an angle in degrees, from +x towards +y, and a radius in mm about `anat["fovea"]`), or
  `{"outline_mm": None}` where both are absent; `legacy` = True. No `flow` entry is made (the cell-free
  layer is then 0.9 um, with the note of 2.1).
- surfaces without a layer grid: `flat(depths_um)`; the default is `scene.FLAT_DEPTHS_UM`, the measuring
  judge's cut, in um: ILM 0, NFL_GCL 30, GCL_IPL 62, IPL_INL 111, INL_OPL 130, OPL_ONL 181, HFL_ONL 230, ELM
  270, EZ 290, RPE 310, BM 330. With it the AngioVue and Triton slabs are cut at 102 and 190 um and the
  Zeiss slabs at 140 and 200 um, between the depth ranges of the bed-coded networks.
- surfaces with a layer grid of before version 2 of the capillary specification (the files of the units
  design: `x`, `y`, `z_nfl_gcl`, `z_gcl_ipl`, `z_ipl_inl`, `z_inl_opl`, `z_opl_onl`, and a `z_rpe` that is
  Bruch's membrane): `from_layer_grid` of the grid completed, only where it lacks something, with `z_ilm`
  = 0, `z_bm` = its `z_rpe`, and `z_rpe` = `z_bm` - 0.25 x (80 + 9 exp(-(r / 0.5)^2)) um, r the distance
  from `anat["fovea"]` in mm, computed on the points of the grid. These are the numbers of the layer model
  as it was when those files were written and as the runs of 3.7 and 3.9 had it; the layer model of the
  package has others since (2.2), and the adapter keeps its own so that the stand-in pictures stay what
  they were. A grid of the exchange format is taken as it is. `HFL_ONL`, `ELM` and `EZ` are not in an old
  file; nothing in the chain reads them, and asking for one raises.

The adapter ends by calling `check_network` on what it made, and raises when both `depths_um` and
`layer_grid` are given, or where an outline in degrees or an old layer file needs `anat["fovea"]` and
there is none. A scene built from such a network has `scene.legacy` true and says so in `scene.notes`.
`labels` makes every label for it but the policy labels of 6.5, which keep or drop a whole vessel and
need `strand`, the name of a whole vessel of a bed, which such a network does not have (every `strand`
is -1): with policies asked for it raises for a legacy scene, with a message that names the reason. The
data set command reads such networks only with `--legacy-networks` (section 7). The adapter is removed
from the package when the capillary model writes networks and the tests that read the cached files have
been measured again on networks of the port (package 11b). Those are five test functions of the built
core with 14 cases (`test_a_cached_network_is_read_through_the_adapter`, 6;
`test_the_scene_of_a_cached_network`, 2; `test_the_first_check_of_the_core_on_a_cached_network`, 3, which
is T-A18 (b); `test_a_piece_of_a_cached_network_gives_the_cells_of_the_rule`, 1;
`test_the_slabs_of_two_test_eyes_on_their_own_layer_files`, 2) and two that are not built yet, T-A19
(package 6) and T-L3 (package 8b).

## 3. The chain

Twelve steps. Steps 1 to 3 are done once per scene, the rest per acquisition. Each step names the design it
comes from. "E3 chain" means that the step is as it ran in the experiments E3, E5 and E6 of version 1
(`spec_work/scripts/e3_core_chain.py`, 220 lines). "Final chain" means the E3 chain with the changes that
the attack led to, as it ran in the experiments A1 to A7 of version 2
(`answer_work/scripts/chain2.py` on top of `chain_attack.py`, the attacker's copy of the E3 chain, which
gives E3's stored numbers to every digit; `a4_compose.py` is the whole composition). What is written in
this section has produced the numbers quoted for it, except where a paragraph says "not run". One formula
is not the one that produced them: the ramp at the edge of a lumen is capped at the width of the lumen
(3.2), which acts below half a fine pixel only and moved no number of the one run that had such lumens
(A10). Every Gaussian filter of this text is the separable filter of `scipy.ndimage.gaussian_filter`
with its default truncation at 4 sigmas (a kernel of int(4 sigma + 0.5) samples to either side), as the
reference scripts have it; what happens at the edge of an array is said at each place (zero outside the
grid in 3.4, the edge value repeated in 3.8, 3.11 and 6.4, wrapped in 3.9). Columns of
the parameter tables: A3 `angiovue_3mm`, A6 `angiovue_6mm_hd`, T3 `triton_3mm`, T6 `triton_6mm`, P3
`plex_3mm`, P6 `plex_6mm`. Kind of a number: P published, D derived from published numbers, F fitted on
real pictures (section 4.3 says on which and how), E start value from an experiment of version 1 or 2, to be
fitted, A assumed. **Every preset has run in the final chain (A4), each on one or two networks with two or
three noise seeds and saturated flow; none is fitted.** The start values of the six presets are not one
set of numbers any more: version 1 carried the speckle and the overlap constant of AngioVue to every
device, and that did not survive (3.7).

**Version 3.** Steps 1 to 4, step 6 without displacement, step 7, the merging and smoothing of step 8 and
steps 11 and 12 are package code now (the built core, 1.1); steps 5, 8 (tails, lines), 9 and 10 are work
packages 6 and 7. The text of each step is that of version 2 wherever the built code follows it; a
paragraph headed "As built" says where the code decided what version 2 had left open or had wrong, and a
paragraph headed "since version 2" what an experiment has found of the step. 3.15 lists the forms that a
preset now declares. **No picture of the built core changes by anything in this section**: every form
stands, in every preset, at the value with which the built code renders today (T-A20).

| # | Step | From |
|---|---|---|
| 1 | grids and depth axis | thin volume (depth cells), export (fine grid) |
| 2 | occupancy and looks of the cells | E3 chain; the idea of an exact lumen coverage on a fine grid is the export prototype's; the looks are new (final chain) |
| 3 | flow weight of a segment | thin volume |
| 4 | beam and overlap law, cell by cell | export (the law), in the cells of the thin volume |
| 5 | scan plan: events of each volume, strips of the merged picture | thin volume, with the export prototype's kinds of lines; strips new (A6) |
| 6 | sampling at the A-scans, B-scan by B-scan | export |
| 7 | the looks an A-scan sees, speckle, maximum over the cells of a slab | thin volume (speckle per voxel), E3 chain; looks seen new (final chain) |
| 8 | tails; lines and blinks of a volume; merging; smoothing | export |
| 9 | static noise; composition; removal of projections | export; zones and thickness new |
| 10 | bright lines of bulk motion | export |
| 11 | display and export | export, with a flow gain per slab, a white per picture where the device has one, local background |
| 12 | the record | export |

### 3.1 Grids and depth axis

- Pitch p = 1000 x `field_mm` / `a_scans` (um). All presets are square (`b_scans` = `a_scans`); another
  shape raises. Column j of a picture has x = cx - field/2 + (j + 0.5) p, row i has y = cy + field/2 -
  (i + 0.5) p, with (cx, cy) the `centre` given to `build_scene` or else `meta["field"]["centre"]`.
- Fine grid: fine pixel f = p / 4; side N = 4 (`a_scans` + 16) fine pixels; the field begins at fine pixel 32
  in both axes. A-scan (i, j) has its centre on the corner shared by the fine rows 32 + 4 i + 1 and
  32 + 4 i + 2 and the fine columns 32 + 4 j + 1 and 32 + 4 j + 2; **the value of a fine map at an A-scan is
  the mean of those four fine pixels**: that is how the picture reads every map of the chain. (A soft label
  is reduced otherwise, by the mean of all 16 fine pixels of the A-scan's block; both are centred on the
  A-scan: 6.1. The export prototype took the third fine pixel for the picture, which put its labels 1/8
  pixel off.) Fine rows and columns "of the field" are counted from the first fine pixel of the field:
  fine row R of the field is row 32 + R of the scene's grid, and it belongs to the A-scan row floor(R / 4).
- Volumes: volume 0 has its fast axis along x, its B-scans are the rows; volume 1, on the devices that merge
  two volumes, has its fast axis along y, its B-scans are the columns.
- Depth axis: cells of `DZ_UM` = 5 um; cell k covers the depths [5 k, 5 k + 5) um below the ILM of the layer
  model and has its centre at z_k = 5 k + 2.5; k may be negative. The scene holds the cells k_top to
  k_bottom - 1 with

      k_top    = min(floor((least `ILM` - 10) / 5),
                     floor((least depth - radius - 10^-6) / 5))
      k_bottom = max(ceil(max(greatest `OPL_ONL` + 20, deepest slab bottom) / 5),
                     floor((greatest depth + radius + 10^-6) / 5) + 1)

  (um), the surfaces over the A-scans of field and margin, depth and radius over the pieces that can
  reach the fine grid (those whose box, grown by the drawn radius and one fine pixel, meets it), with the
  radius of the network. So every lumen lies inside the axis and none is dropped (the thin volume
  keeps 45 um above and 205 um below the ILM and silently loses what lies deeper, 15 to 21 % of the deep bed
  of a disc field by the capillary specification; the export prototype loses segments below its deep slab).
  **As built**, and other than version 2 in two things (D25). Version 2 ended the axis at
  ceil(greatest depth + radius) / 5: a lumen that ends exactly on the border of two cells (a vessel at
  400 um with a radius of 10 um ends at 410 = 82 x 5) has its lowest point in cell 82 by the rule of 3.2,
  and the ceil leaves that cell out, against the sentence before; the axis ends by a floor, with 10^-6 um
  of room at both ends (`test_every_lumen_lies_inside_the_depth_axis`). And version 2 took the axis over
  the segments of the whole network; the scene of a field takes it over the pieces that can reach its
  grid, so that it does not depend on what the network holds elsewhere: 44 and 45 cells on the 6 mm
  network for which the table of 3.14 has 55. More than `MOST_CELLS` = 200 cells raise, with what puts
  each end of the axis where it is (a table in the wrong unit). 5 um is a constant of the model, not a
  setting: the speckle of step 7 is calibrated for it.

### 3.2 Occupancy and looks of the cells

Three arrays of uint8 per scene on the fine grid, `cover[k, r, c]`, `moving[k, r, c]` and `looks[k, r, c]`:
the share of the fine pixel (r, c), times 255, that lies over lumen in cell k; the same weighted by the flow
of the vessel; and the looks, times 100, that the lumen under the fine pixel has in cell k.

For every segment with end nodes a and b (plane positions A, B in fine pixels, depths z_a, z_b in um), drawn
radius r_um = 1000 x `radius` - `scatter_inset_um` (a segment with r_um <= 0.2 is not drawn and is counted)
and r = r_um / f, and for every fine pixel centre q in the bounding box of the segment grown by r + 1:

    t    = clip((q - A) . (B - A) / |B - A|^2, 0, 1)        (0 where A = B)
    d    = |q - A - t (B - A)|                              distance to the axis, fine pixels
    cov  = clip(r - d + 0.5, 0, min(1, 2 r))                the edge is a ramp one fine pixel wide; a lumen
                                                            narrower than a fine pixel covers at most its width
    z    = z_a + t (z_b - z_a)                              depth of the axis under q, um
    h    = sqrt(max(r_um^2 - (d f)^2, 0))                   half height of the lumen under q, um
    for the cells k = floor((z - h) / 5) ... floor((z + h) / 5), both included, where cov > 0:
        h_k  = length of the part of [z - h, z + h] that lies in [5 k, 5 k + 5)      height of lumen in the cell, um
        phi  = h_k (1 / 5 + 1 / (2 h))   if h > 10^-6,  else 1                       looks of the lumen in the cell
        cover[k, q]  = max(cover[k, q],  round(255 cov))
        moving[k, q] = max(moving[k, q], round(255 cov w))  w: flow weight of the segment (3.3)
        looks[k, q]  = max(looks[k, q],  min(255, round(100 phi)))

Vessels that overlap in a cell do not add: the larger value stands, in each array by itself. This is
plain numpy; no drawing library is used (the export prototype's lumens depended on a correction of 0.31 and
0.40 drawing pixels measured on one Pillow). `cover` and `moving` are as in the E3 chain, checked there
against the export prototype on the same network without speckle: capillary ridges 0.688 against 0.704 V,
median 0.397 against 0.406 V, density 0.554 against 0.563, wide vessels 45.1 um in both.

**Looks.** A look is one independent reading of the fluctuating decorrelation of moving blood (3.7). Under a
fine pixel a lumen of height 2 h has 1 + 2 h / 5 um looks, shared out over the cells it touches by the height
of lumen in each: the phi of its cells sum to 1 + 2 h / 5 whatever the place of the lumen in the raster of
cells (a cell that holds the whole lumen has all of them; phi is never above 2). A capillary of 6.5 um has
2.3 looks under its axis, a vessel of 35 um has 8. Version 1 gave every touched cell one whole look; the
brightness of a capillary then stepped with its depth modulo 5 um (the attack's fault 11). A1, parallel
capillaries at depths of 60 + u um, 8 seeds, ridge over the plateau of a 60 um vessel, least to greatest
over u:

| Lumen | One look per touched cell (version 1) | Looks by height |
|---|---|---|
| 5.0 um | 0.311 to 0.389 (ratio 1.25) | 0.364 to 0.374 (1.03) |
| 6.5 um | 0.403 to 0.452 (1.12) | 0.407 to 0.421 (1.03) |
| 8.0 um | 0.461 to 0.499 (1.08) | 0.457 to 0.478 (1.05) |

The means are the same within 1 % (0.373 and 0.369, 0.418 and 0.414, 0.473 and 0.469), so the calibration
of E3 is not moved; the step that is left, 3 to 5 %, comes from the two end cells of a lumen, whose signal
is a little lower.

**The two rules for the count of looks (new in version 3; D17).** The formula above is the rule
`plus_one`: a lumen of height 2 h has 1 + 2 h / 5 looks under a fine pixel. A preset names its rule in
`looks_rule`, and every preset holds `plus_one`, with which the built core renders and with which every
number of every preset was set. The other rule, `at_least_one` (the continuity experiment's I1), gives a
lumen one look for every 5 um of its height and one at the least:

    phi  = h_k x max(1 / 5, 1 / (2 h))    if h > 10^-6,  else 1

so that the phi of the cells of a lumen sum to max(1, 2 h / 5): 1.3 looks for a capillary of 6.5 um where
`plus_one` has 2.3, 2.4 for a vessel of 12 um (3.4), 4 for 20 um (5), and 8 from 40 um on, where
`plus_one` reaches 8 at 35 um. One consequence was found by the continuity check and belongs to the
rule: with a limit of 8 looks, vessels of 35 to 40 um no longer stop the beam under `at_least_one`, and
under the axis of a vessel of 40 um a deeper slab can hold up to 0.74 V of in situ signal; T-A10 and
T-A19 are measured again for a preset that takes this rule. Everything else of this section is the same under both rules; `raster.
occupancy` takes the rule as `looks_rule` (package C), the scene passes the preset's, and with `plus_one`
every array is what it is today. Which rule is right is open, and 3.7 and 3.15 say what is known; a
preset moves from one to the other only through the fit of 4.3, because its speckle, its limit of looks
and its overlap constant were set with the rule it has.

**As built: pieces.** A vessel is drawn piece by piece, and where two pieces of one vessel meet, each
writes the cells under its end: `looks` takes the larger value in each cell, so under the axis of a
vessel made of pieces of 10 um the looks of its cells sum to a little more than 1 + 2 h / 5: 2.307 for
6.5 um (2.30), 5.2 for 20 um (5), 13.6 for 60 um (13), 21.8 for 100 um (21). T-R2 is therefore held on
vessels of one piece, and T-A9, which reads plateaus, on vessels of pieces of 10 um as a network has
them. A piece that stands upright (both ends at one place of the plane) is drawn as a disc at the depth
of its start.

`scatter_inset_um` (preset, default 0 on every device): the lumen is drawn as the network gives it, as both
prototypes do. With 0.9 um (the red-cell column) E3 gives, on one network, capillary ridges at 0.452 V, a
median of 0.206 V and a skeleton of 13.7 mm/mm2 in the superficial slab against 0.518, 0.270 and 20.9 with
the lumen (ROSE-1: 0.556, 0.235, 13.8). The evidence does not decide which column scatters; the simpler
reading, the lumen, is the default, and the choice is question 3 to the owner.

**Accuracy of the ramp**, which a test has to allow for (A10, `a10_ramp.py`: a straight vessel moved
across itself to 16 places within a fine pixel, at angles from 0 to 45 degrees; sum of `cover` over the
true area 2 r L). Along an axis of the grid the rule is the exact share of every fine pixel, at every
radius. At other angles a single placement is off by up to the amount of the table, and the mean over
the 16 places by much less:

| Radius, fine pixels | One placement | Mean over the places of one angle |
|---|---|---|
| 0.2 to 0.3 | 0.71 to 1.23 | 0.97 to 1.00 |
| 0.3 to 1 | 0.90 to 1.12 | 0.993 to 1.012 |
| 1 to 2 | 0.964 to 1.048 | 0.996 to 1.005 |
| 2 to 4 | 0.975 to 1.020 | 0.998 to 1.002 |
| 4 to 12 | 0.989 to 1.011 | 0.999 to 1.001 |

A radius of half a fine pixel is a lumen of 2.3 to 2.5 um at 3 mm and of 3.0 (P6), 3.75 (A6) and 4.7 um
(T6) at 6 mm.
The cap `min(1, 2 r)` was new in version 2. The E3 chain and every run up to A9 had `clip(r - d + 0.5, 0,
1)`, which is the same from half a fine pixel on and below it covers too much: a vessel along an axis
whose axis lies on the centres of a row of fine pixels reads (r + 0.5) / 2 r of its area, 1.06 at 0.45
fine pixels, 1.33 at 0.3 and 1.75 at 0.2 (means over the places 1.005, 1.07, 1.23). The attacker's X15
did not see that (it moved the vessel along itself), and its numbers at 45 degrees hold a loss at the
corners of its window. In the runs of this text only T6 had lumens under half a fine pixel (20 % of the
segments of the 6 mm network, radius 2.12 to 2.34 um); rendered again with the cap, no statistic of its
tables moves by more than 0.001 V, 0.0004 in a CV or a density, or 0.01 mm/mm2 (A10). The cap matters
for the red-cell column (`scatter_inset_um` 0.9 leaves radii of 1.2 um: 0.26 fine pixels on T6).

### 3.3 Flow weight of a segment (thin volume)

    v_red = speed x (r / max(r - c, 0.0005))^2      r = radius (mm), c = meta["flow"]["cell_free_layer_um"] / 1000
    w     = 1 - exp(-`flow_alpha_per_ms` x `interscan_ms` x v_red / `flow_v_ref`)

`speed` is the network's mean over the lumen (mm/s), v_red the speed of the red-cell column by the rule of
the capillary specification. A segment whose speed is NaN has w = 1 and is counted in `scene.counts`; a
speed of exactly 0 gives w = 0, no signal, and the label `no_flow` (section 6). `flow_alpha_per_ms` = 0
switches the response off (w = 1 everywhere).

| Parameter | A3 | A6 | T3 | T6 | P3 | P6 | Kind, source |
|---|---|---|---|---|---|---|---|
| `flow_alpha_per_ms` | 2.0 | 2.0 | 2.0 | 2.0 | 2.0 | 2.0 | P: Hwang 2023, decay rate of the signal of the superficial and intermediate capillaries, about 2 per ms |
| `flow_v_ref` (mm/s) | 1.3 | 1.3 | 1.3 | 1.3 | 1.3 | 1.3 | A: the speed at which a capillary is taken to have that decay rate. 1.3 mm/s is an adaptive-optics speed of red cells from another study (depth and flow file, row 33) that the thin-volume designer paired with Hwang's rate; the research file finds no published link from decay rate to mm/s |
| `interscan_ms` | 5.0 | 5.0 | 3.7 | 3.7 | 3.5 | 3.5 | P for AngioVue (about 5 ms), D for the others (A-scan rate and pattern) |

A vessel whose red cells move at 0.1 mm/s reads 0.54 of its saturated signal on A3 and 0.42 on P3; at 1 mm/s
1.00. The measuring judge's bench gave 0.56 and 0.43 to 0.45 for the thin volume, which takes the speed as
the network gives it. The conversion matters: in a capillary of 6 um the red cells are twice as fast as the
mean over the lumen. The response acts on slow vessels only: with red-cell speeds at the published level
(1.0 to 1.6 mm/s) it is saturated in nearly every capillary.

**As built.** `flow_alpha_per_ms` = 0 gives w = 1 for every piece, also for one whose speed is exactly
0: the response is off, and nothing is dark for want of speed; such pieces are still counted in
`segments_with_speed_0`, and the label `no_flow` marks them. A speed below 0 and a radius that is not
above 0 are refused by `flow_weight`.

**Since version 2.** A network that is made without the solve of flow (capillary specification 3: `flow=
False`, its default, and the only kind until its work package K is in) has `speed` NaN on every piece:
the instrument renders it saturated, counts the pieces, and writes a note into `scene.notes` that names
`meta["flow"]["solved"]`; 7.1 has the option of the data set command. On the raw volume the response of
wide lumens is saturated at the interscan times of that system: the normalised estimate of a wide vessel
is 0.2073, 0.2073 and 0.2102 at 5, 10 and 15 ms (raw volume check); for capillaries nothing was derived
again, and the constants of the table stay what they were: one published rate and one assumed speed.

### 3.4 Beam and overlap law, cell by cell (export prototype's law, E3 chain)

For each volume and each cell that holds lumen:

    sigma  = hypot(`beam_fwhm_um`, defocus_um) / 2.3548 / f                  fine pixels
    s_fast = hypot(sigma, `scan_duty` x 4 / sqrt(12))                        along the fast axis of the volume
    o = G(cover[k] / 255),  m = G(moving[k] / 255),  l = G(cover[k] / 255 x looks[k] / 100)
                                                                             G: Gaussian, sigma across and s_fast
                                                                             along the fast axis, zero outside the grid
    s[k] = m / (B (1 - o) + o)                                               0 where o = 0

o is the share of the beam that lies over lumen in the cell, s the decorrelation signal of the cell relative
to free flow; with every flow weight 1 this is the law of Su 2016, s = o / (B (1 - o) + o). l / o is the
mean number of looks of the lumen that the beam covers in the cell (3.6 takes the quotient at the A-scan).
The travel of the beam during an A-scan is a box of `scan_duty` pitches, replaced by a Gaussian of the same
variance. **Nothing in this step depends on depth**: a lumen is not diluted by an axial gate, and there is
no reflectance of a layer. B = `overlap_b` of the preset.

| Parameter | A3 | A6 | T3 | T6 | P3 | P6 | Kind, source |
|---|---|---|---|---|---|---|---|
| `beam_fwhm_um` | 8.6 | 8.6 | 8.6 | 8.6 | 8.6 | 8.6 | P: Su 2016 (bench beam of an AngioVue); carried to the other devices, whose beams are not published (A) |
| `overlap_b` | 0.32 | 0.4145 | 0.50 | 0.51575 | 0.55 | 0.3335 | A3: P, Su 2016 Table 2. A6, T6, P6: D, the function `overlap_b(p)` = 0.32 + 0.027 max(0, p - 11.5), not above 0.63, at the pitch of the preset (Su: 0.32, 0.47, 0.63 at steps of 11.5, 17.4, 23.0 um); the presets hold the value of the function (pitches of 15, 18.75 and 12 um), which a test holds to 1e-12, where version 2 printed two decimals (0.41, 0.52, 0.33). T3, P3: E, start values from A4 (3.7); Su's table gives 0.32 for both |
| `scan_duty` | 0.85 | 0.85 | 0.85 | 0.85 | 0.85 | 0.85 | A (thin volume); the export prototype has 1.0; as run in E3, E6 and A1 to A7 |

Why here and with these constants (the question the task put). The two prototypes have one family of laws
and differ in what a capillary is diluted by. Bench and real brightness cannot both hold with a gate:

- Bench, E1, on the thin volume's code with Su's B and beam: Mo's widening weighted to the lumens of that study is +5.0 to
  +5.5 um for gates of 10 to 5 um (published +5.7, two standard errors 0.4); Su's ratios for channels of 8,
  12, 24, 32 um are 0.71, 0.79, 0.90, 0.93 (published 0.768, 0.837, 0.934, 0.945). The bench does not choose
  the gate. The brightness of a lone capillary does: 6.5 um reads 0.34 of the plateau behind a gate of 10 um,
  0.44 at 6.5 um, 0.49 at 5 um, and real ridges need about 0.45. So the gate would have to be as short as the
  lumen, which is the law without a gate; on cells of 5 um a gate of 6.5 um cannot even be represented (its
  weights give 0.80 or 0.53 of the signal depending on where the lumen lies in its cell).
- The law without a gate on phantoms, measured by the measuring judge on the export prototype: Mo +6.2 to
  +6.6 um with a slope of -0.15 to -0.17 um per um of lumen; Su 0.709, 0.809, 0.917, 0.948 before the
  smoothing of the export and 0.614, 0.721, 0.875, 0.924 after it.
- In a rendered eye, E4, read as Mo read (the judge's `insitu`): this chain +6.0 um in the superficial slab
  (slope -0.36; apparent width 20.0 um, SD 5.6, smallest 11.0; Mo: 19.9, 5.9, 11) and +7.8 um in that study's slab of
  both complexes; the thin volume +5.1 and +5.4, the export prototype +8.8 and +11.3, this chain without
  speckle +8.6 and +12.5.
- Real brightness: steps 4 and 7 together, E3 and E6 (tables in 3.7).

Not met by this step, as by neither prototype: Su's fall of the plateau with the sampling step (0.892 and
0.838 at 17.4 and 23.0 um; all variants 0.93 to 0.99); Mo's independence of the widening from the lumen;
Su's thin channels 4 to 8 % low after smoothing.

**What has been learned of the constants since version 2.** The beam: on the raw volume the lateral
speckle gives a beam of 8.4 um FWHM (the authors state a spot of 13 um at e^-2, 7.7 um FWHM), beside the
model's 8.6 um; it is another system, and the number of the presets stays Su's. For the Triton the beam
is open: on tracer layouts of five fit eyes the ridges take their real width at about 12.5 um of beam,
about 10 to 11 um once the layout's share (0.55 to 1.3 um) is taken off, and the wider beam also takes
the judge's beading from -0.9 to about -2 SD (a probe, not a fit; forms check). The overlap constant:
the fits on real layouts returned, for the AngioVue, point values under 0.32 under every form (0.11 to
0.27) and, for the Triton, 0.59 [0.40, 0.80] and 0.48 [0.29, 0.77]; they can neither confirm nor replace
the constants of the presets, which stay (D5). With 0.32 the ridges of the AngioVue's check regions come
out 0.9 to 1.35 um too narrow by the fit's width statistic and its capillaries 0.05 to 0.085 of the
plateau too dim on the check scans; whether that is the constant or the lumen given to a traced line
cannot be told (0.025 of ridge brightness per um of lumen is as much as a factor of 1.35 in the
constant), and whether capillaries are too dim at all depends on which ridges a measure takes (two
measures have opposite signs on the same twelve Triton eyes). Under the count of looks `at_least_one` a
capillary has 1.3 looks where `plus_one` gives 2.3. The renderer update reads its 0.14 for the AngioVue
as that difference paid back through the constant ("probably I1 being paid back"; on its probe network
the published constant gave the real ridge brightness with the looks of D17; unchecked, and "nobody has
checked it" are the update's own words). The fit on real layouts did not show it: its point values
under I1 are not lower than under D17 (0.18 to 0.27 against 0.20 to 0.23), where its planted twins
differ by a factor of 1.6, and the log-normal form with D17 asks for 0.11 to 0.17; point values only,
every interval is a factor of 2 either way. So why every fit returns less than 0.32 is open (the
constant, the lumen given to a traced line, or the count of looks), and what stands is the weaker
sentence: a constant belongs to the forms and to the layouts it was fitted with (3.15). The law itself
(D3) could not be tested on the raw volume (no lumen under 18 um could be sized); nothing speaks
against it.

### 3.5 Scan plan (thin volume's events, export prototype's kinds; strips new)

For each volume, from its own stream (`plan`), with L its number of B-scans and M the `motion` setting of the
acquisition (1 at nominal):

    n ~ Poisson(`event_rate` x M)
    for each event, always in this order:
        line   = uniform integer in [2, L - 2)
        u      = uniform(0, 1): bright if u < `bright_share`, dark if u < `bright_share` + `dark_share`, else neither
        s      = uniform(`bright_strength`);  g = uniform(`dark_gain`)
        width  = 2 with probability 1/6, else 1                      lines that the bright or dark line covers
        step   = (uniform(-1, 1), uniform(-1, 1)) x `offset_um` x M   displacement of the eye, um
        hold   = uniform integer in [`hold_lines`[0], `hold_lines`[1]]
        offset[line : line + hold] += step;  bright[line : line + width] = max(.., s);  gain[line : line + width] *= g
    raise[l] = Exponential(`raise_mean`) with probability `raise_share` x min(M, 1 / `raise_share`), else 0, for every line l
    blinks (acquisition setting `blinks`, volume 0 only): each a band of uniform integer [`blink_lines`] lines
        from a uniform start in [0, L - 4)

For the merged picture, from the stream `strips`, for the rows (axis 0) and for the columns (axis 1):

    n ~ Poisson(`strip_rate`[axis] x M)
    for each strip: line, step and hold as above (no line, no gain)
        strip[axis][line : line + hold] += step

Every variate of an event is drawn whether it is used or not. The A-scan (i, j) of volume v reads its
cells at the place shifted by the offset of its B-scan in that volume plus strip[0][i] plus strip[1][j];
the sum is rounded to whole fine pixels and limited to 24 fine pixels per axis.

**The order of the draws** (new in version 3: version 2 left it open, and the reference script's way
does not give what 10.2 asks of a plan). Each part of a plan has a generator of its own, with the keys
of 1.3, point 4, and every variate is made from uniform numbers that are taken by calls of a fixed size:

- *Events*, `generator(seed, "plan", volume, 0)`: first one uniform number, from which n is read by the
  upper tail of the Poisson law of mean `event_rate` x M (n is above k where the number is below the
  probability of more than k events; the built randomiser reads the count of floaters so). Then, event
  by event, eight uniform numbers in the order of the list above: line (2 + floor(u (L - 4))), u, s, g,
  width (2 where the number is below 1/6), the two of the step, hold. **So the events of a plan at a
  smaller M are the first events of the plan at a larger M**, on the same lines, with steps smaller by
  the ratio of the two settings.
- *Raises*, `generator(seed, "plan", volume, 1)`: for every line two uniform numbers, one for whether
  the line is raised (below `raise_share` x min(M, 1 / `raise_share`)) and one for the raise
  (-`raise_mean` x ln(1 - u)). The lines raised at a smaller M are among those raised at a larger one,
  with the same raises.
- *Blinks*, `generator(seed, "plan", 0, 2)`: for each blink two uniform numbers, its start and its
  length.
- *Strips*, `generator(seed, "strips", 0, axis)` for each axis: one uniform number for n, read as for
  the events, then for each strip four (line, the two of the step, hold).

The reference script (`a6_motion_strip.py`) drew n with the generator's own Poisson call and the raises
after the events from one generator. Rates, shares and sizes are the same laws, so the counts of this
section stand; the plan of a seed is not the reference's plan of that seed. And the reference limited
an event's offset and a strip's offset each by itself and let one take the place of the other at an
A-scan that has both, where this text adds them and limits the sum: the text is the rule, the numbers
of this section were made by the script, and the two differ only at A-scans that have both.

**One convention for a displacement** (new in version 3; packages 6, 7a, 7b and 8b all read it). A
step, an offset and a strip are displacements (dx, dy) in um in the frame of the eye: x towards the
right of a picture, y towards its top. The shift of the A-scan (i, j) of a volume is the sum, in um, of
the offset of its B-scan in that volume (B-scan i in volume 0, j in volume 1), strip[0][i] and
strip[1][j]; each of its two numbers is divided by the fine pixel f, rounded to a whole number with
`numpy.rint`, and then limited to the reach (below). The A-scan reads every fine map of 3.6 at the
fine column c + sx and the fine row r - sy, with (sx, sy) that shift and (r, c) its own place: a
positive dy reads towards the top of the picture, which is a smaller row. (The reference added dy to
the row; the steps are symmetric about 0, so no count of this section depends on the sign.)
`motion.shifts(grid, volume, offset_um, strips, reach)` returns the shifts of a volume as one integer
array of the shape (rows, columns, 2), along x and along y, and with it a boolean array of the A-scans
whose shift the reach cut. `acquire.cells_at_a_scans`, `compose.tail_weights` and `labels` take the
first array and nothing else of a plan, and the record of a shot holds it for every volume (`shift_px`,
3.12), so that the labels read the displacement that the picture was made with.

**The reach of a displacement in a scan out of focus** (new; the reviews of the built core found the
gap). The 8 A-scans of the fine grid beyond the field are counted for the beam of the preset, whose
filter ends 5 to 7 fine pixels from its centre: 24 fine pixels of displacement then stay inside the grid.
A defocus widens the beam: at the 20 um that the randomiser draws at most its filter ends 15 (A3), 11
(A6), 16 (T3), 9 (T6), 15 (P3) and 13 (P6) fine pixels out, and a B-scan displaced by 24 would read up
to 7 fine pixels beyond the grid, where everything is 0. So the limit of the sum above is not the
constant 24 but

    reach = min(24, 4 x `A_SCANS_BEYOND` - int(4 s + 0.5))      s: the sigma of the beam of the scan along its
                                                                wider axis, fine pixels (3.4); int(4 s + 0.5)
                                                                is where its filter ends

fine pixels per axis (`motion.reach_px(preset, beam_um)`): 24 for every scan in focus, and 17, 21, 16, 23,
17 and 19 (A3 to P6) at a defocus of 20 um, which is still more than the largest single step of an event
(`offset_um`: 12 fine pixels on A3 and P3, 8 on A6, 10 on P6, 5 on T3, 2.6 on T6). The grid and the border
of 2.1 stay as built. **The end of the filter is taken from the code that filters** (the radius of the
kernel that the beam step uses for that sigma), not from a second formula: for A3 at 20 um of defocus
4 s + 0.5 is 15.995, a hair from 16 and from another reach, and two ways of computing s may fall on
either side of it. Where the limit cuts a displacement the
record says so (`limited`: the number of A-scan lines whose offset was cut). T-A13 has a displaced,
defocused line at the edge of a field. The rule and its six numbers were computed for this text and
came out again in both reviews of it (17, 21, 16, 23, 17, 19 from the patterns of the built presets);
no displaced, defocused scan has been rendered.

An **event** is what tracking and re-scanning leave behind in one volume: a displacement that lasts a few
B-scans and, in some, a B-scan whose repeats were decorrelated by the movement (bright) or that lost signal
(dark). On a device with one volume its held offset leaves a break at its start and one at its end. On a
device that merges two volumes by their mean it does not: the displaced lines of one volume lie as a
ghost at half weight over the undisplaced lines of the other. A **strip** is a run of lines of the merged
picture that is displaced in both volumes alike, which is what a failed registration of the two volumes
leaves; it has a break at each end and no doubling. On a device with one volume a strip along rows would
be an event without a line, so there `strip_rate` is (0, 0).

Why strips (the attack's fault 13, X6, and A6 of version 2; the measuring judge's detector on nominal
pictures of `mesh_2001_3`): with the events of version 1 alone A3 had 0.03 and 0.01 breaks per picture
along rows and columns where real pictures have 0.20 and 0.23 (training folder; all 39 scans: 0.23 and
0.18); of the 222 ends of 111 planted held offsets the detector found 8, and reaching the real rate would
have taken four to five doublings of the vessels in every picture. With strips at rates of 0.4 and 0.3
per picture the detector finds 0.44 and 0.315 breaks per picture: 69 % of the ends of strips of 2 pixels
or more and 35 % of the smaller ones (one volume, P3: 38 % of the ends from 2 pixels on). The bright
lines are untouched (0.085 and 0.095 per picture; real 0.10 and 0.07).

| Parameter | A3 | A6 | T3 | T6 | P3 | P6 | Kind |
|---|---|---|---|---|---|---|---|
| `event_rate` (per volume) | 0.35 | 0.45 | 1.0 | 1.4 | 0.95 | 0.9 | E: A3 as run in X6 and A6 (bright lines 0.085 and 0.095 per picture, real 0.10 and 0.07); P3 and P6 from X6 (0.6 gave 0.365 breaks per picture against the real 0.58 and 0.54); T3, T6, A6 as version 1, not met (below) |
| `strip_rate` (rows, columns per picture) | 0.18, 0.22 | 0.11, 0.20 | 0, 0 | 0, 0 | 0, 0 | 0, 0 | E: A3 from A6 (the rates run, 0.4 and 0.3, scaled by the real break rates of the training folder over the 0.44 and 0.315 found); A6 the same scale on its real 0.12 and 0.21, not run |
| `bright_share` | 0.3 | 0.5 | 0.7 | 0.8 | 0 | 0 | E, as run in X6 at 3 mm |
| `dark_share` | 0 | 0.05 | 0.15 | 0.25 | 0 | 0 | E, as run in X6 at 3 mm |
| `bright_strength` | 0.3 to 0.9 | 0.3 to 0.9 | 0.15 to 1.0 | 0.15 to 0.85 | - | - | F by the export designer (OCTAGON) for Triton; A for AngioVue |
| `dark_gain` | 0.6 to 0.9 | 0.6 to 0.9 | 0.6 to 0.9 | 0.6 to 0.9 | - | - | A (the export prototype's band gain) |
| `offset_um` | 30 | 30 | 12 | 12 | 30 | 30 | A (thin volume 30; export 12 for Triton); a break is found by the detector from 2 pixels on |
| `hold_lines` | 2 to 11 | 2 to 11 | 2 to 11 | 2 to 11 | 2 to 11 | 2 to 11 | A (thin volume) |
| `raise_share`, `raise_mean` | 0, 0 | 0, 0 | 0.3, 0.02 | 0.8, 0.02 | 0, 0 | 0, 0 | F by the export designer (0.03; the rows of the export prototype vary twice too much, 0.021 against 0.010 of the variance, hence 0.02); not met (below) |
| `blink_lines` | 3 to 12 | 3 to 12 | 3 to 12 | 3 to 12 | 3 to 12 | 3 to 12 | A (export) |

Where a share is 0 its range is not read; the preset then holds the values of A3.

Targets of the fit (measuring judge's detector, events per picture, mean over the real pictures; A3 on the
training folder of ROSE-1):

| Set | Pictures | Rows: all; bright; dark; breaks | Columns: all; bright; dark; breaks |
|---|---|---|---|
| A3 (ROSE-1, training folder) | 30 | 0.30; 0.10; 0.00; 0.20 | 0.30; 0.07; 0.00; 0.23 |
| A6 (Edmond) | 80 | 0.34; 0.17; 0.05; 0.12 | 0.51; 0.30; 0.00; 0.21 |
| T3 (OCTAGON) | 36 | 0.97; 0.78; 0.17; 0.17 | 0.06; 0.03; 0.00; 0.03 |
| T6 (OCTAGON) | 36 | 1.31; 1.19; 0.42; 0.06 | 0.03; 0.00; 0.00; 0.03 |
| P3 (AROMA) | 109 | 0.58; 0.00; 0.00; 0.58 | 0.06; 0.01; 0.00; 0.06 |
| P6 (AROMA) | 95 | 0.54; 0.00; 0.00; 0.54 | 0.00; 0.00; 0.00; 0.00 |

**Not met on Triton**, and the reason the fit has an order (4.3, step 7): in X6 the T3 start values gave
1.40 bright lines per picture against the real 0.78, of which only 0.66 were events of the plan; the other
0.74 were rows of the small raises, which the detector counts as bright lines too. One count has two
sources, so the raises are fitted first, with events off, and the events on what the detector finds beyond
them. Dark lines 0.29 (real 0.17), breaks 0.19 (0.17). The T3 and T6 numbers of the table are version 1's
and are known to give too many bright lines.

Left out on purpose: events that begin inside a B-scan (lines of part of the width). The panel named
full-width hairlines as a fault, but the detector counts whole rows on real pictures too and nothing
measures how many real lines are partial. The simpler rule stands; see risk R9.

### 3.6 Sampling (export)

The A-scan (i, j) of a volume takes the three maps of each cell, s[k], o[k] and l[k] of 3.4, at its place
shifted as 3.5 says, by the rule of 3.1 (the mean of four fine pixels). This gives, in the geometry that
the volume acquired, the noise-free signal S_v[k, i, j], the lumen share O_v[k, i, j] and the looks
Phi_v[k, i, j] = (sampled l) / (sampled o) where the sampled o is above 10^-6, else 0. Reference
algorithm: compute the three maps on the whole fine grid, then sample. An implementation may keep the
sampled cells of the undisplaced scan per fast axis and beam width (1.2) and compute the maps again only in
the bands of fine rows or columns that displaced lines need; a test requires the same arrays.

### 3.7 The looks an A-scan sees, speckle, projection (thin volume's place for the speckle; final chain)

For each volume v and A-scan, from the top cell down (k rising):

    b[k]     = O_v[k] x Phi_v[k]                              looks of blood in cell k under the beam
    above[k] = sum of b over the cells above k
    n[k]     = Phi_v[k] x clip((`looks_max` - above[k]) / b[k], 0, 1)     where b[k] > 0, else 0

    xi_v[k]  = Q(N(z)^(1 / n[k]))      Q: the quantile function of one look, a number of mean 1 with the
               coefficient of variation c = `speckle_cv` x speckle setting, by the law of the preset (below);
               N: the standard normal distribution function; no value where n[k] = 0;
               in float64, with N(z)^(1 / n) kept inside [10^-300, 1 - 10^-16]
    z: standard normal, independent between cells and between volumes; along the fast axis an AR(1) series
       z_m = rho z_(m-1) + sqrt(1 - rho^2) e_m, z_0 = e_0, rho = `speckle_corr`; independent along the slow axis
    F_v,S = max over the cells k of slab S with n[k] > 0 of S_v[k] xi_v[k]           flow of the slab
    C_v,S = max over the same cells of S_v[k]                                        the same without speckle
    N_v,S = min(`looks_max`, sum over the same cells of n[k])                        looks seen in the slab (for 6.4)

A cell belongs to slab S at an A-scan if top_S <= z_k < bottom_S there (3.9 gives the bounds). A slab whose
top is counted from the ILM takes every cell above its top too, whatever the offset of its rule, so that
no lumen can lie above every slab (as built; a slab "that begins 50 um under the ILM" is therefore cut
from another surface in a test). Where a slab has no cell that is seen, F, C and N are 0. If
`speckle_depth_um` > 0, z is first smoothed along depth with a Gaussian of that FWHM, computed from the
normals of the absolute cell numbers (also of cells that the scene does not hold; the Gaussian ends four
sigmas from its centre) and divided by the root of the sum of the squared weights; more than 500 um is
refused. The default is 0 on every device. As built, the speckle has this form and not that of the
reference script (which started the series with z_0 = sqrt(1 - rho^2) e_0 and divided the field by its
standard deviation over the volume): the form here is stationary and does not let a cell depend on the
size of the volume, so the picture of a seed is not the reference's picture of that seed; with the
reference's normals put in it is, pixel for pixel. The projection goes cell by cell from the top with a
running sum of the blood above.

**The law of one look** (a form of the preset: `look_law`, 3.15).

    lognormal:  Q(u) = exp(sd N^-1(u) - sd^2 / 2),   sd^2 = ln(1 + c^2)                (q = z where n = 1)
    weibull:    Q is the quantile function of the mean of P independent Weibull variates, P = `speckle_pairs`
                (1, 2 or 3), scaled to mean 1 and to the coefficient of variation c: each variate has the
                coefficient of variation c sqrt(P), and its shape k solves
                Gamma(1 + 2 / k) / Gamma(1 + 1 / k)^2 - 1 = c^2 P.
                P = 1:  Q(u) = (-ln(1 - u))^(1 / k) / Gamma(1 + 1 / k)
                P = 2, 3: a table without a random generator. Nodes u_i = (1 - cos(pi (i + 0.5) / M)) / 2 with
                the weights w_i = pi sin(pi (i + 0.5) / M) / (2 M), i = 0 ... M - 1 (M = 1024 for P = 2, 128
                for P = 3); q_i the quantile of one variate at u_i (the line of P = 1 with its own k); the
                mean takes the values (q_i + q_j) / 2 with the weights w_i w_j, or (q_i + q_j + q_l) / 3 with
                w_i w_j w_l; sorted by value (a stable sort), with W the running sum of the weights over
                their total, the distribution function at a value is W less half its own weight, and Q is
                its inverse by linear interpolation. A table is made when a pair (c, P) is first asked for,
                and the tables of the last two pairs are kept: c follows the speckle setting, which is
                another number in every scan, and the table of P = 3 has 2,097,152 values and as many
                weights (about 34 MB; 0.6 s to make, by the builder's review).

`lognormal` is what the built core has and what every preset holds. `weibull` is the law I2 of the
continuity experiment; P = 1 stands for one pair of repeats, and the mean of two or three for the pairs of
more repeats. Which pairs P stands for has to be said, because a device with four repeats can use
three or six: by the raw volume the three neighbouring pairs of four repeats are worth 2.0 to 2.3
independent ones, which is P = 2, and all six pairs 2.7 to 3.4, which is P = 3. **The 3 that the
four-repeat presets hold therefore stands for all six pairs** (version 2's "repeats less one" counted
three pairs and gave them the worth of three independent ones); which pairs a device uses is not known
for any device here, so P is an assumption of 1 to 3, and the CV of a Weibull candidate of the joint fit
is conditional on it (4.3). The rule for P = 2 and 3 is new in
this text; held against 4,000,000 seeded draws it gives the expected largest of 1.3 to 12 looks to 0.0003
(for c 0.30 to 0.60), the reference of the experiment (`continuity/model/code/chainm.py`, `LookLaw`: a
table of the sorted means of 2,000,000 seeded draws) has the same numbers to three digits, and the
builder's review built the law from this paragraph alone and returned the table below (mean 1.00003 and
CV 0.35007 for P = 3 at 0.35). The law of a
complex-difference estimator that is not normalised is as well a gamma or a log-normal law at its CV
(the raw answer's reading, for three pairs; not derived again by its check, which for one pair has the
log-normal law the farther: 0.059 against 0.007 to 0.011); it has no form of its own here.

**What this says.** xi is the largest of n independent looks of mean 1: N(z)^(1 / n) is the distribution
function of the largest of n uniform numbers, for whole and for fractional n. The speckle stands for the
fluctuation of the decorrelation estimate of one resolution cell (few repeats, few red cells), and the
projection takes the largest cell. So a lumen reads, on average, `looks_gain(c, n, law, P)` times its
noise-free signal, where n is the number of its looks that the A-scan sees: under the log-normal law at
c = 0.45, 1.29 for a capillary of 6.5 um (2.3 looks by `plus_one`) and 1.74 for anything with 8 looks or
more when `looks_max` is 8. That, not the law of 3.4, sets a capillary against a wide vessel.

**An A-scan sees the first `looks_max` looks of blood**, counted from the top, each lumen by the share
of the beam it fills. Deeper in blood nothing is read: neither the lower part of a wide lumen nor a
vessel under it. **This is a model of the device's output, not of the light** (raw volume, checked: there
is no limit in blood; the structure rises inside a lumen, the moving power over the structure is 0.42 to
0.49 through it, and under a vessel of 19 um or more a normalised estimate stays at the lumen's level
down to the pigment epithelium; the number of independent values that a wide vessel gives a projection
is set by the depth of the slab under the vessel's top and by the band of the device, not by the lumen).
What the limit was built for is in the raw volume all the same: the plateau of a largest-value
projection does not rise with the calibre, and under a wide vessel there is tail and nothing else. The
form (a sharp limit, counted in looks) is the simplest that does what the evidence of version 2 asks:

- Version 1 had no limit, and the plateau of a wide vessel rose with its calibre (the attack's fault 6): the
  axis of a straight vessel over the plateau gain read 0.94, 1.01, 1.10, 1.17, 1.21 at 30, 40, 60, 80, 100
  um. With the limit at 8 looks it reads 0.95, 1.00, 1.00, 1.00, 1.00 (A1, 8 seeds). V is then one unit
  whatever calibres a field holds: on the 6 mm network AngioVue HD has V at grey 184 and its 99th
  percentile at 200 (12 looks seen; 183 and 206 with 8), against the real 189 and 202; version 1 had 209
  to 216 and 221 to 225.
- Version 1 showed the lower part of a trunk at full brightness in every deeper slab that its lumen
  reaches (the attack's fault 2). On a phantom, a slab that begins 50 um under the ILM read 0.84, 1.00,
  1.08 of the plateau over vessels of 60, 80, 100 um; with the limit it reads 0 (A1). On the 6 mm network
  with real surfaces (A4; version 1: the attacker's X10): AngioVue HD, deep slab without removal, on wide
  superficial vessels 0.63 V (real 0.63 V, which is the tail weight; version 1 0.96 V); Triton
  6 mm, deep slab with removal, grey 67 on wide vessels against 67 beside them (real 70 against 78;
  version 1 201 against 73).
- A rival form was run and rejected (A1): a signal that falls as exp(-blood above / 25 or 50 um) also
  stops the rise and dims the trunks below, but it takes from wide vessels the looks that set them
  against capillaries (a 6.5 um capillary over the plateau goes from 0.42 to 0.62 and 0.57).
- A form that follows the light (looks along lumen and tail down to the lower border of the slab, a
  length per look of the band) was held against this one on pictures of real layouts and is **not
  adopted** (forms check: of the fitted forms the worst in the check's own statistics on the regions and
  by the fit's cost on the check parts of the Triton and of the PLEX Elite; `not_taken.md` has what
  speaks for it).

**Plateau gain.** `looks_gain(c, n, law, P)` is the expected largest of n looks:

    looks_gain(c, n, law, P) = mean over m = 0 ... 200000 of Q(u_m^(1 / n)),   u_m = (m + 0.5) / 200001

| Law, c, P | n = 1 | 1.3 | 2 | 2.3 | 4 | 8 | 12 |
|---|---|---|---|---|---|---|---|
| lognormal, 0.45 | 1.000 | 1.089 | 1.239 | 1.288 | 1.487 | 1.741 | 1.893 |
| lognormal, 0.30 | 1.000 | 1.063 | 1.164 | 1.197 | 1.324 | 1.479 | 1.568 |
| weibull, 0.60, P 1 | 1.000 | 1.125 | 1.332 | 1.399 | 1.656 | 1.961 | 2.129 |
| weibull, 0.35, P 3 | 1.000 | 1.076 | 1.196 | 1.234 | 1.375 | 1.536 | 1.624 |

(Computed for this text by the rule above; the log-normal rows are those of version 2, which also has
2.003 for 16 looks at 0.45 and 1.000, 1.427, 1.479, 1.741, 2.005 at n = 8 for c = 0, 0.27, 0.30, 0.45,
0.60. The Weibull rows agree with the experiment's 1.960 and 1.125, 1.536 and 1.076.) The quotient of
the gains of a capillary of 6.5 um under its axis (2.3 or 1.3 looks) and of the plateau of 8 looks is
then 0.740 (`plus_one`) and 0.625 (`at_least_one`) under the log-normal law at 0.45, and 0.713 and 0.574
under the Weibull law at 0.60: the forms move the brightness of a capillary against a wide vessel by up
to 22 %, which is why none of them can be switched alone (3.15). **The chain renders a little less than
the quotient of the gains**: on the built core the speckle factor of a lone capillary of 6.5 um over
that of a vessel of 60 um is 0.697 where the gains give 0.740 (`angiovue_3mm` on a small pattern, 8
seeds, twenty depths; the builder's review, run again for this text: 0.698 and 0.695 in the two
volumes), because the beam averages the looks over the width of the lumen (the A-scan on the axis sees
2.11 looks, not 2.3) and the largest value is taken over two cells of unequal signal. The three other
quotients, as package C measured them on the same pattern once the forms were in the package (T-A20):
for the log-normal law at 0.45 with `at_least_one` 0.604 where the gains give 0.625 (0.606 and 0.603 in
the two volumes; the A-scan on the axis sees 1.30 looks), for the Weibull law at 0.60 with `plus_one`
0.666 where the gains give 0.713 (0.668 and 0.664; 2.11 looks) and with `at_least_one` 0.553 where
they give 0.574 (0.555 and 0.551; 1.30 looks). Each of the four is 0.02 to 0.05 below its quotient of
the gains, and less so under `at_least_one`, where the beam takes next to nothing from the looks on
the axis.

The **plateau gain of an acquisition** is `plateau_gain(preset, speckle setting)`. Where
`speckle_depth_um` is 0 it is `looks_gain`(`speckle_cv` x speckle setting, `looks_max`, `look_law`,
`speckle_pairs`), as built. It is the unit "V" in which the preset gives noise, black and white: every
vessel with at least `looks_max` looks reads one V on average after projection (A1: 0.995 to 1.005 from
40 um on). It follows the speckle setting of the acquisition, so that the setting changes the grain of a
picture and not the brightness of its wide vessels (5.3). `looks_max` may be infinite in a preset; such a
preset has no unit V and `acquire` refuses it for a scan with speckle (the part of T-A9 without a limit
is run through `project`).

**With a correlation along depth the unit is another number** (new in this text; not in the package
chain yet). Looks that are correlated from cell to cell give a projection fewer independent values, and the
largest of them is lower: by the model volumes of the raw-volume check 1.96, 1.72 and 1.56 for the
Weibull law at 0.60 with 8 looks seen and 0, 11 and 18 um along depth. So where `speckle_depth_um` is
above 0, `plateau_gain` is the mean, over 200,000 columns, of the largest xi over the cells of a
reference lumen: full cells from the top down, cell j holding p looks (p = 1 + 5 / 60, the looks of a full
cell of a 60 um lumen, under `plus_one`; p = 1 under `at_least_one`) of which the A-scan sees n_j = min(p,
max(0, `looks_max` - j p)); the column has the cells j = 0, 1, ... while `looks_max` - j p is above 0
(eight cells for 8 looks under either rule). The normals of cell j are `speckle_normals(0, "plateau", 0,
j, (1, 200000), 0.0, speckle_depth_um)`: the chain's own function with the key of a cell (1.3, point 4),
so that the cells about the column, those outside the lumen among them, have their numbers as in a
scan. The column is made cell by cell, or in blocks of columns, so that no more than 100 MB stand at
once (at the longest correlation that `acquire` takes, 500 um, a cell reaches 170 cells to either
side: 348 cells of 200,000 numbers would be 0.56 GB at once, and a built test runs such a scan). The
value is kept for each set of numbers it depends on (c, law, P, rule, `looks_max`, `speckle_depth_um`).
With `speckle_depth_um` = 0 this construction gives `looks_gain` within its sampling error, and the
closed form is used. T-A21 holds it. **It has been run twice outside the package**, by the two reviewers
of this text, each in code of their own: for the Weibull law at 0.60, `plus_one` and 8 looks 1.961,
1.717 and 1.548, and 1.961, 1.716 and 1.546, at 0, 11 and 18 um, beside the raw check's 1.96, 1.72 and
1.56; for the log-normal law at 0.45 1.741, 1.544 and 1.410, and 1.7414, 1.5428 and 1.4080, where the
built chain renders 1.729 to 1.734, 1.532 to 1.538 and 1.396 to 1.399 on vessels of 40, 60 and 100 um
(within 1 %).

| Parameter | A3 | A6 | T3 | T6 | P3 | P6 | Kind |
|---|---|---|---|---|---|---|---|
| `look_law` | lognormal | lognormal | lognormal | lognormal | lognormal | lognormal | the form with which every number of every preset was set (A2, A4). The raw volume shows the other form (3.15) |
| `speckle_pairs` | 1 | 1 | 3 | 3 | 3 | 1 | not read under `lognormal`. A3, A6, P6: D, one pair of two repeats. T3, T6, P3: A: 3 stands for all six pairs of four repeats, which the raw volume finds worth 2.7 to 3.4 independent ones; the three neighbouring pairs ("repeats less one") are worth 2.0 to 2.3, which would be 2. Which pairs a device uses is not known; the renderer update's fit took 1 for P3 on weak evidence (unchecked) |
| `speckle_cv` | 0.45 | 0.45 | 0.30 | 0.30 | 0.30 | 0.30 | E: A2 and A4, below; under the log-normal law. F in fit step 2 (4.3). A CV does not carry from one law to the other |
| `looks_rule` | plus_one | plus_one | plus_one | plus_one | plus_one | plus_one | the form of D17, as built; open (3.15) |
| `looks_max` | 8 | 12 | 8 | 8 | 8 | 8 | E: A1, A2, A4, below; a number of the device's output that pictures of real layouts do not decide (forms check: its interval is its box; planted 8 came back as 10 to 13) |
| `speckle_corr` | 0.15 | 0.15 | 0.15 | 0.15 | 0.5 | 0.1 | F by the export designer on the grain of wide vessels along rows (its autocorrelation at 1 px); as run in A4 on every preset. Raw volume: looks 5.35 um apart correlate with 0.16 (checked); the answer's reading, that at a pitch of 10 um the speckle of the beam gives about 0 under a largest-value projection and that what a preset needs is interpolation, merging or filtering of the device, was not derived again by the check. The first checkpoint does not see a wrong value (0.5 or 0 in place of 0.15 passes); T-A9 (c) tests it |
| `speckle_depth_um` | 0 | 0 | 0 | 0 | 0 | 0 | what the presets were fitted with. Raw volume, checked: the correlation is real for a split spectrum and follows the band (below); not decided by pictures (forms check) |

Evidence 1: the core alone, A3, three bed-coded networks (mesh / units / growth), no static noise, the
measuring judge's code. Version 1 is E3 run again (A2: 2 seeds, E3's display, which puts the 99th
percentile of each picture at grey 209); the final chain is the mean of 16 seeds behind the display of
3.11 (A7, the runs of the first checkpoint). Real: ROSE-1, all 39 scans (the judges' numbers; the
training folder alone gives 0.563, 0.410, 0.176, 0.099 and 0.239 for the first five rows).

| Quantity, superficial slab | Real | Version 1 (one look per cell, no limit) | Final chain (looks by height, 8 seen) |
|---|---|---|---|
| capillary ridges / V | 0.556 | 0.519 / 0.523 / 0.517 | 0.543 / 0.547 / 0.548 |
| dimmest tenth of the ridges | 0.407 | 0.412 / 0.390 / 0.421 | 0.434 / 0.415 / 0.443 |
| beading, CV along a ridge | 0.177 | 0.161 / 0.161 / 0.155 | 0.158 / 0.161 / 0.154 |
| grain of wide vessels, CV | 0.098 | 0.106 / 0.109 / 0.106 | 0.113 / 0.117 / 0.116 |
| median grey / V | 0.235 | 0.266 / 0.234 / 0.246 | 0.276 / 0.246 / 0.262 |
| wide vessels at half height, um | 42.2 | 43.1 / 42.0 / 42.5 | 43.7 / 42.7 / 43.1 |
| ridge at half height, um | 20.9 | 19.6 / 20.7 / 20.0 | 19.7 / 20.8 / 20.1 |

So on networks the two changes leave E3's calibration where it was: the ridges rise by 0.03 V, towards
the real number, because V is no longer lifted by the widest vessels; beading and widths do not move;
the grain of wide vessels is 0.007 higher.

Evidence 2: the whole composition (3.8 to 3.11) at the start values of every preset, on networks of the
units design with their own depths and layer files (3 mm presets: eyes 2001 / 57; 6 mm presets: eye 2001),
saturated flow, three noise seeds each (A4, `a4_compose.py ... start`). Real: median over the pictures of
the set, for A3 over the training folder of ROSE-1. A star marks a rendered value that is not near by the
rule of 8.1.

| Quantity | A3 real | A3 chain | A6 real | A6 chain | T3 real | T3 chain | T6 real | T6 chain | P3 real | P3 chain | P6 real | P6 chain |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| capillary ridges / V | 0.563 | 0.549 / 0.611 | 0.492 | 0.503 | 0.513 | 0.525 / 0.581* | 0.512 | 0.556 | 0.514 | 0.565 / 0.572 | 0.718 | 0.693 |
| dimmest tenth of the ridges / V | 0.410 | 0.420 / 0.455 | 0.361 | 0.343 | 0.390 | 0.395 / 0.423 | 0.384 | 0.377 | 0.385 | 0.399 / 0.411 | 0.586 | 0.544 |
| beading, CV along a ridge | 0.176 | 0.156* / 0.152* | 0.164 | 0.158 | 0.159 | 0.141* / 0.136* | 0.151 | 0.137 | 0.171 | 0.152* / 0.147* | 0.173 | 0.164 |
| grain of wide vessels, CV | 0.099 | 0.112 / 0.115 | 0.086 | 0.101 | 0.062 | 0.079 / 0.060 | 0.053 | 0.079* | 0.076 | 0.107* / 0.102 | 0.107 | 0.142* |
| gap beside a ridge / V | 0.135 | 0.126 / 0.143 | 0.139 | 0.142 | 0.159 | 0.147 / 0.162 | 0.189 | 0.188 | 0.073 | 0.129* / 0.135* | 0.264 | 0.313* |
| wide vessels at half height, um | 42.7 | 42.6 / 40.0 | 64.9 | 66.3 | 42.5 | 41.2 / 41.2 | 78.0 | 81.5 | 44.0 | 41.1 / 40.7 | 57.0 | 58.4 |
| ridge at half height, um | 20.9 | 20.0 / 20.7 | 30.1 | 27.6 | 20.0 | 19.4 / 19.9 | 33.0 | 35.0 | 22.4 | 22.2 / 22.8 | 22.7 | 22.7 |
| plateau V, grey | 197 | 189 / 185 | 189 | 184 | 239 | 224 / 235 | 238 | 226 | 206 | 185 / 190 | 171 | 158 |
| 99th percentile, grey | 210 | 209 / 196 | 202 | 200 | 239 | 240 / 239 | 236 | 240 | 215 | 200 / 186* | 195 | 191 |
| autocorrelation along rows at 1 px | 0.734 | 0.783 / 0.764 | 0.725 | 0.752 | 0.760 | 0.795 / 0.775 | 0.667 | 0.732 | 0.761 | 0.773 / 0.749 | 0.511 | 0.597* |

Read with the stars: the widths are near on every preset, and so are the ridges but for one eye of T3;
the beading is 0.02 low on every 3 mm preset; the grain of wide vessels is near on A3, A6 and T3 and 0.03
high on T6, P3 and P6; the gap beside a ridge is twice too bright on P3 (3.9 has its zone). Nothing here
is fitted, and the eye decides as much as the instrument: the two eyes of a 3 mm column differ by up to
0.06 V in the ridges.

**One speckle for every device did not survive.** Version 1 wrote `speckle_cv` 0.45 and Su's B into all six
presets, on the evidence of E6, where a ceiling of the display at grey 240 had made Triton's wide vessels
smooth. Real Triton pictures have no such ceiling (3.11). Without it, and with what else the attack found
repaired, the one-volume devices at 0.45 have wide vessels about twice as grainy as real ones at the
speckle that gives the real beading. T3 on `units_2001_3`, real in brackets (A4, 2 to 3 seeds):

| `speckle_cv`, `overlap_b`, `looks_max` | Ridges (0.513) | Dimmest tenth (0.390) | Beading (0.159) | Grain (0.062) | Median (0.262) | Skeleton (15.7) |
|---|---|---|---|---|---|---|
| 0.45, 0.32, 8 (version 1's numbers) | 0.578 | 0.422 | 0.164 | 0.118 | 0.272 | 18.4 |
| 0.30, 0.32, 8 | 0.589 | 0.453 | 0.132 | 0.087 | 0.299 | 21.3 |
| 0.35, 0.32, 16 | 0.571 | 0.435 | 0.142 | 0.094 | 0.286 | 19.9 |
| 0.30, 0.50, 8 (the start values) | 0.525 | 0.395 | 0.141 | 0.079 | 0.255 | 17.3 |

Less speckle (a device with four repeats averages more) lowers grain and beading together and makes
capillaries too bright; a larger overlap constant brings them down again. So the start values of the
one-volume devices are `speckle_cv` 0.30 with B 0.50 (T3) and 0.55 (P3), and 0.30 with Su's B at 6 mm (T6,
P6, as run). **No setting that was run has the real grain and the real beading of a one-volume device at
once**: at the start values the beading is 0.01 to 0.02 low on all four, and the grain is near on T3
alone and 0.03 high on T6, P3 and P6 (table above). The chain has one source for both, and real
capillaries bead more than the speckle of their device accounts for. This is open (risk R6); fit step 2
reports the three misses and does not pretend to close them. Three forms of an extra beading of
capillaries were tried and rejected: more speckle variance on capillary cells raises their brightness by
0.10 V, and random gaps do not change the beading (E5); a lumen that differs from piece to piece along a
capillary (SD of the logarithm 0.13 and 0.25) leaves the beading at 0.158 to 0.159 and brightens the
ridges (A8).

**The looks seen are a start value per preset too.** A3 is near at 8 looks; on the 6 mm network A6 at 8
looks has ridges at 0.54 V (real 0.492) and a grain of 0.112 (0.086), at 12 looks 0.50 and 0.100, so A6
starts at 12. That one instrument should see 8 looks in one scan pattern and 12 in another is not
explained and is a warning (R6).

What these runs do not show. (i) Flow is saturated in A4; with the designs' own speeds, which are four to
seven times below the published ones, the flow response dims capillaries by a further 0.03 V and empties
the slabs (E3, E6; R2). (ii) Speckle correlated over 18 um of depth fits ridges and beading of A3 better in
E3 (0.557 to 0.561 V, 0.177 to 0.182) and the grain of wide vessels worse (0.134 to 0.146); independent
cells are the simpler choice and are kept. (iii) In real exports the plateau of a wide vessel changes
with its width and the chain's does not; 3.11 has the numbers.

**What has been learned of this step since version 2**, each with its check; 3.15 says what follows.

*The law of one look.* On the raw volume the estimate of one voxel from one pair of repeats, in a wide
lumen, has the law of a Weibull variate where the spectrum is split (four bands: Kolmogorov distance 0.006
to a Weibull variate, 0.075 to a log-normal one; eleven overlapping bands: the mean of two Weibull variates
0.011, log-normal 0.047) and, without a split, the closed law of speckle; with four bands the mean of
the three neighbouring pairs of four repeats, and that of all six, has the law of the mean of two Weibull
variates (0.004 and 0.009; log-normal 0.046 and 0.047). The lower the CV, the less the form matters: at 0.31 the log-normal
is 0.02 further off than the best law, at 0.56 0.07, at 1.06 0.21. It holds at the model's cell as well
(a box of three depth samples at one A-line). The check derived all of this again with its own code and
classes. The CV of a look is a number of the estimator, to be fitted, with these ranges from that one
system: one pair with a split spectrum 0.37 to 0.77 by the number of bands that the split is worth (0.56
for four bands of a quarter, 0.455 for eleven overlapping); a ratio of intensities or amplitudes with
four repeats 0.25 to 0.39; a complex difference with four repeats 0.41 to 0.46. **Pictures do not show
the law** (forms check): the fit on real layouts chose it by the cost on the pictures the numbers were
fitted on, between forms of unequal freedom; on the check parts the order turned round (cost 5.5 for the
log-normal fit against 9.3 to 17.7 for the six fitted Weibull forms with D17 or I1), and on regions a
Weibull form reaches a planted log-normal truth to a cost of 0.000 by paying with the CV (0.66 for
0.50). Over all 30 scans of the ROSE-1 training folder the real grain of wide vessels (0.103) lies
between what the two laws render (0.093, and 0.114 to 0.121); which half of the scans is asked decides
the answer (0.097 on the 20 scans of the forms experiment's fit list, 0.116 on the 10 of its check list;
those are not the parts of 4.3, whose step 0 and rule 8 deal with this). And **a CV does not carry from one
law to the other**: at the same CV and constant the Weibull look beads 15 % less and is 0.03 W brighter.

*The count of looks.* 3.2 has the two rules. The raw volume does not decide between them: the largest
value over a stretch of depth depends on the length of the stretch alone ("under a wide vessel a stretch
of L holds 0.4 + L / 6.9 um draws of a four-band look, whatever the calibre"), and a capillary's count is
that of I1 at the height of its lumen (1.1 to 1.5 draws at 5 to 8 um) and that of D17 at the 9 to 16 um
over which its signal stands (1.6 to 2.5). By a synthetic of the check, which is a hypothesis and one
synthetic, a thin lumen reads 0.75 to 0.79 of the plateau when blood is five times as bright as the
tissue beside it and 0.57 to 0.67 when it is as bright: the answer may turn on the brightness of blood
against tissue and on the width of the bands, two things that the model does not hold and that a clinical
device may have otherwise. Pictures of real layouts do not decide either (forms check, with statistics
and planted answers of its own): at their fitted numbers the two rules differ by 0.38 um of ridge width
and 0.012 of ridge brightness on the regions of the AngioVue, less than what both miss alike and less
than what 1 um of the lumen given to a traced line does (0.025 of brightness); "the regions lean to I1"
does not survive 1 um more of lumen. What would decide: a width that is known beforehand (the point
response of the device, from its maker or from a line phantom), or a raw volume of a commercial band in
which the signal of a capillary can be followed through depth (unchecked: the fit's own list); and, as
the raw check proposes for its first fault and nobody has run, a synthetic through an instrument:
lumens of 5 to 8 um that do not fill the beam, the device's split of the spectrum, its static floor,
and blood as bright against tissue as the device sees it, read as brightness against a wide vessel
(`rawlaw/verify/code/vq5.py` is a first step of it).

*The correlation of the looks along depth.* On the raw volume a look of the full spectrum is a new value
every 4.2 um of depth, with four bands of a quarter every 18.8 um, with bands of a third 13.8 um and of a
half 9.4 um; the same under a vessel (17.1 um) and in static tissue (16.5 um): a property of the band,
not of blood (checked). A Gaussian `speckle_depth_um` of 11 um makes the 15.7 um of that system (the
answer's reading; the split of a commercial device is not public). E3 of version 1 had found that a
correlation over 18 um fits ridges and beading of A3 better and the grain of wide vessels worse (below,
ii). Pictures of real layouts do not pin it: its interval is its box on both devices, and a planted 8 um
came back as 1 to 14 um (forms fit and check). It is not without effect: the CVs that the Triton fit
returned were fitted with 6 and 9 um, and without them the judge's beading on the check eyes falls by 0.7
to 1.2 SD.

*Numbers that fits returned and that are not entered* (4.3 says why; they are quoted so that the next fit
knows where the last ones stood). On real layouts, with the smoothing held at the preset's and the edge
of wide vessels out of the cost (forms fit; the check's wording): `angiovue_3mm`, Weibull, P 1: CV 0.52
[0.32, 0.60] together with a constant of 0.23 [0.12, 0.43] under D17, and 0.50 [0.30, 0.55] with 0.19
[0.11, 0.40] under I1; on the check parts these pairs cost more than the preset as it stands (12.8 and
14.8 for 10.9). `triton_3mm`, Weibull, P 3: 0.30 [0.23, 0.36] and 0.28 [0.20, 0.35], each together with
its own constant (0.59, 0.48) and 6 and 9 um along depth; those triples hold on the check eyes (1.14 and
0.72 for the preset's 2.12, without the edge of wide vessels); a fit on a tracer's layout reads the CV
0.04 to 0.1 low and this fit returned its own planted CVs 0.04 and 0.10 low, so the pictures allow 0.30
to about 0.45. `plex_3mm`: nothing (six scans; constant and CV run to the lower edges of their boxes in
six eyes of six). On networks with the drawn vessels under 15 um and the nerve-fibre bed left out (the
renderer update; unchecked, and conditional on that probe): AngioVue Weibull P 1, CV 0.60 with a constant
of 0.14 under I1; Triton P 3, 0.41 with 0.40; PLEX Elite P 1, 0.30 with 0.44. The two kinds of fit do not
agree in the CV, and the forms check says what may lie between them: on a real layout most of the
beading is the layout's own (with the speckle off the judge's beading keeps 58 % on the regions and 85 %
on Triton scans), a network has less of it, and a fit on networks puts it into the CV; a hypothesis as to
the cause, a finding as to the fact (with the real-layout numbers today's networks render capillaries
3.6 to 5.6 SD too smooth and beds 3.8 to 9.7 SD too closed).

*Red cells in single file* (the continuity experiment's I3: trains along a capillary, new at every
repeat) are not part of the chain. The raw volume has nothing at the voxel that needs them, and along a
capillary nothing could be measured; on an unseen eye they add 2 to 3 free ends per mm to the tracer's
drawing and open the deep slab at a fixed share of white, for about twice the time of an acquisition
(continuity check). `not_taken.md` has the entry.

### 3.8 Tails, lines of a volume, merging, smoothing (export)

For a slab whose top is not defined from the ILM, per volume:

    T_v,S = `tail_weight` x tails setting x max over the cells k above top_S with n[k] > 0 of S_v[k] xi'_v[k]

xi' is a second speckle of the same law and the same looks n[k] as xi (3.7), from the stream `tail`; one
field per volume serves every slab. The tail under a vessel is therefore `tail_weight` times a picture
value that the vessel could have had: a copy of a capillary is `tail_weight` of a capillary, a copy of a
trunk `tail_weight` of a trunk, each with a grain of its own. `tail_weight` is the brightness of the copy
of a wide vessel as a share of the vessel's own plateau. (Version 1 had `tail_weight` x plateau gain x
noise-free signal above x a grain, which makes the copy of a capillary 0.82 to 0.91 of the capillary,
because a capillary's own picture value has the gain of 2.3 looks and not of 8: the attack's fault 5.)

No further shadow is drawn under a vessel: what an A-scan does not see under blood (3.7) is the shadow of
this model, and under a wide vessel the deeper slab holds the tail and nothing else.

Then, per volume: F and T of a line are multiplied by the gain of its dark line, and are 0 in a blink band.
Volumes are merged by their mean (F_S, T_S, C_S). Each merged map is smoothed with a Gaussian of
`smooth_px` pixels (edges repeated). `smooth_px` stands for all blur beyond the bench beam: the optics of a
living eye, registration and merging, the interpolation of the export.

| Parameter | A3 | A6 | T3 | T6 | P3 | P6 | Kind |
|---|---|---|---|---|---|---|---|
| `tail_weight` | 0.61 | 0.61 | 0.61 | 0.61 | 0.61 | 0.61 | F by the export designer on the Edmond controls (80 pairs without removal; quartiles 0.52 to 0.66), carried to the other devices; as run in A4 |
| `smooth_px` | 0.5 | 0.5 | 0.55 | 0.55 | 0.58 | 0.42 | F by the export designer on the edge of wide vessels and the width of ridges; as run in E3, E6 and A4 |
| `tail_by_calibre_um` | 0 | 0 | 0 | 0 | 0 | 0 | new in version 3 (package C adds the field, package 6 the step): 0 is one weight for every vessel; above 0, the weight by calibre below, whose number no picture has fitted |

Evidence (deep slab without removal; real: Edmond, AngioVue HD 6 mm): copy of wide vessels and correlation
with the superficial slab outside the zone are 0.48 and 0.32 in real pictures; the export prototype has
0.29 and 0.35, the thin volume 0.66 and 0.62 (measuring judge); version 1 of this chain 0.80 and 0.68 at
6 mm and 0.57 for the correlation at 3 mm (the attacker's X10 and X4); the final chain is in the table of
3.9. The panel found the trunks in the deep slabs of both prototypes smooth and grey (12 export tiles
and 4 thin-volume tiles of 24); here the tail has the grain of the vessel that casts it, which no panel
has seen.

**The weight by calibre** (a declared option; D8). On the raw volume the tail of a vessel on the bright
static band 150 um and more under it is, as a share of the lumen's excess, 0.47, 0.48, 0.61 and 0.71 over
the whole vessel for calibres of 19.4, 28.9, 37.5 and 47.0 um (0.43 to 0.89 on the axis), the tail is as
wide as the vessel and no wider, and it has a grain of its own (the change from one pair of repeats to
another in the lumen and the same change under it correlate with 0.03 or less); all three were derived
again by the check. Right under a wide lumen the tail is about as strong as the lumen, and under a
capillary at most a quarter of its excess: these two are the answer's and were not derived again. One
eye, one research system at 1040 nm; the present 0.61 is what its vessels of 30 to 40 um do, and it was
fitted on AngioVue pictures of wide vessels. So:

    w_v,S = `tail_weight`                                                    where `tail_by_calibre_um` = 0
          = `tail_weight` x (1 - exp(-d / h0)) / (1 - exp(-35 / h0))           otherwise, h0 = `tail_by_calibre_um`
    d: the lumen diameter (um) of the widest vessel that has lumen above top_S under the A-scan: the largest,
       over the four fine pixels round the centre of the A-scan, of the calibre map of the pieces with lumen
       above the top of the slab (`raster.strokes` with the lumen diameter as width and as rank, kept by the
       scene for each slab), read through the displacement of the B-scan as every map is. A piece counts
       when, at the A-scan that holds its middle, the upper end of its lumen (the lesser depth of its two
       ends less its drawn radius) lies above the top of the slab; its diameter is twice its drawn radius
       (the radius of the network less `scatter_inset_um`, 3.2)
    T_v,S = w_v,S x tails setting x max over the cells k above top_S with n[k] > 0 of S_v[k] xi'_v[k]

35 um is the calibre at which the function has `tail_weight`, the middle of the vessels on which 0.61
was fitted. **The weight is not capped there**: the evidence that the option is for still rises at 47
um, and a vessel wider than 35 um has more than `tail_weight` (the text as it was reviewed had a cap in
the formula and the numbers of the formula without it; both reviews found it). With h0 = 37.5 um (the
check: a weight that is laid on the whole footprint needs an h0 of about 35 to 40 um) and a
`tail_weight` of 0.61 the weights are 0.406, 0.540, 0.635 and 0.718 at the four calibres above and 0.160
under a capillary of 6.5 um; the function tends to `tail_weight` / (1 - exp(-35 / h0)) = 1.005 for the
widest vessel (0.99 at 150 um): a copy nearly as bright as its vessel, for calibres far beyond the 47
um up to which anything was measured. **Every preset holds 0**, one weight for every vessel, with which its tail weight and
its removal residue were set; 37.5 um is the start value of the option, an R number (raw volume) that no
picture has fitted: the forms fit did not render a deep slab, and fit step 6 (4.3) is where it is held
against one weight on real deep pictures.

### 3.9 Slabs, static noise, composition, removal

**Slabs** (D16). Bounds on the A-scan grid from `surfaces.slab_bounds`: top = surface + offset, bottom =
surface + offset, bottom raised to the top where it would lie above it. Offsets are um, positive downward;
`ILM` is `z_ilm`.

| Preset | Slab | Top | Bottom | Removal | Flow gain | Source |
|---|---|---|---|---|---|---|
| A3, A6 | `superficial` | ILM | IPL_INL - 9 | no | 1.0 | Lavia 2019, default of the AngioVue software |
| | `deep` | IPL_INL - 9 | OPL_ONL + 9 | yes (A6: no) | 1.25 | the same; gain: below |
| | `all` | ILM | OPL_ONL + 9 | no | 1.05 | both complexes; gain: below |
| T3, T6 | `superficial` | ILM | IPL_INL - 9 | no | 1.0 | AngioVue's cut (D16). Published and not used: ILM + 2.6 to IPL_INL + 15.6 |
| | `deep` | IPL_INL - 9 | OPL_ONL + 9 | yes | 1.25 | published and not used: IPL_INL + 15.6 to + 70.2; gain: E6 |
| | `all` | ILM | OPL_ONL + 9 | no | 1.05 | as AngioVue's; rendered in A4, and no real Triton picture of this slab was measured |
| P3, P6 | `superficial` | ILM | ZEISS_IPL | no | 1.0 | Zeiss rule (AROMA record) |
| | `deep` | ZEISS_IPL | ZEISS_OPL | yes | 1.0 | the same; gain: E6 |
| | `all` | ILM | ZEISS_OPL | no | 1.0 | both slabs; rendered in A4, and no real picture of this slab was measured (AROMA exports `retina`) |
| | `retina` | ILM | RPE | no | 1.0 | whole retina, as AROMA exports it; not run in any version |

A6 has `removal` off for `deep` because the only real pictures of that device and slab (Edmond) were
exported without it; `preset("angiovue_6mm_hd", ...)` with the rule replaced gives the other. Optional slabs
that any preset may be given by replacing `slabs`: `intermediate` (IPL_INL - 9 to INL_OPL + 6) and
`deep_plexus` (INL_OPL + 6 to OPL_ONL + 9), Lavia's custom split.

**Which slab for which use** (D23). A preset exports every slab of its table from one acquisition, and
they share their cells, their noise fields and their motion. What a slab is for:

| Slab | A picture of | A training set for | Why |
|---|---|---|---|
| `superficial` | the superficial complex as the device shows it | tests on superficial pictures: the Giarratano regions, ROSE-1 superficial | the slab of the test's pictures |
| `deep` | the deep complex, with the device's removal of projections (and `raw` before it) | ROSE-1 deep | the same; nothing is settled for its label (6.5) |
| `all` | both complexes | **tests whose pictures are projections of the whole inner retina: OCTA-500** | transfer check: trained on the slab of both instead of the superficial slab, the same eyes, seeds and label files, a network scores +11.8 (+8.6 to +16.0) points of Dice on the development part of OCTA-500 at its own threshold and +3.5 (+2.5 to +4.9) at the graders' fraction, in every one of 16 pairings and in all four patterns (the round 2 renderer on round 2's networks; two trainings a set) |
| `retina` (PLEX) | the whole retina, as AROMA exports it | none yet | not run |

A superficial set read on a test of the other slab is also unsteady (one of five such sets lay 5.8 points
apart between its two trainings; the inner sets 0.5 at the most). The data set command writes the
harness folder of each slab with the label folders of the tests that the slab is for, and no other (7.3).

**The flow gain of a slab** multiplies the in situ flow of the slab in the composition below, and nothing
else: not its noise, not its tails. Evidence that the real factor is of this kind (39 ROSE-1 scans,
measuring judge's files): the avascular zone of the deep picture and of the picture of both complexes have
the same level (mean 0.114 and 0.114 V, SD 0.078 and 0.075), which a gain of 1.25 on one whole slab and
1.05 on the other would not leave; and the export designer fitted the deep noise and the removal residue
on deep pictures as exported, so a gain on the whole slab counts it twice. Version 1 multiplied the whole
slab, in the display: the deep zone came out at 0.137 V (real 0.114) and wide superficial vessels at grey
95 in the deep slab (real 63) (the attack's fault 8, X4); with the gain on the flow alone the same run
gives 0.110 and 84, and A4 below 0.12 and 67. The values 1.25 and 1.05 are start values (E): the measuring
judge found (4.5 of `measure.md`) that where the deep slab is the brighter the combined picture shows grey
50, 90, 130, 170 as 39, 71, 105, 142, and where the superficial is, as 51, 93, 139, 183. That is a deep
slab 1.20 to 1.28 times the combined one, where 1.25 / 1.05 gives 1.19, and a superficial factor that runs
from 1.02 to 1.08 with the grey level, which no single gain can be (the attack's fault 20). Fit step 3 sets
both gains on capillary ridges alone and reports these pairs as a check that is not expected to close.

Evidence for the slab rules, deep slab, real against the version 1 chain (E6; mesh / units / growth; flat
cuts; flow response on the designs' slow speeds): T3 ridges 0.624 against 0.632 / 0.667 / 0.651 V, density
0.401 against 0.386 / 0.454 / 0.392, skeleton 20.7 against 22.1 / 22.9 / 20.7 mm/mm2. P3 ridges 0.382
against 0.395 / 0.414 / 0.413, density 0.068 against 0.068 / 0.106 / 0.090, skeleton 2.9 against 4.3 / 5.7 /
5.3, 99th percentile 125 against 124 / 138 / 132. With the published Triton offsets: density 0.196,
skeleton 12.4, median 0.067 at a gain of 1.65. With the slabs cut from real surfaces the Zeiss rule dips
under the deep bed inside 0.9 mm (at 0.5 mm the cut lies at 101 to 121 um and INL/OPL at 77 to 98 um), so
that 20 to 21 % of the deep bed of a 3 mm field is in the superficial slab only (the attacker's X9); this
helps the picture (P3 deep density 0.063 and skeleton 3.2 with real surfaces against 0.093 and 4.8 with
E6's flat cut; real 0.068 and 2.9). The final chain on real surfaces is in the table at the end of this
section.

**Static noise** (export prototype's law and numbers; the zones are new). Each preset has two zones,
`noise[0]` with the bounds of its superficial slab and `noise[1]` with those of its deep slab. For a zone
Z, once per acquisition, on the A-scan grid of the picture (array axis 0: rows, axis 1: columns):

    z   = standard normal field, Gaussian-filtered with sigma `corr_fast_px` along the rows of the picture (array
          axis 1: along a B-scan of volume 0) and `corr_slow_px` along its columns (array axis 0: across those
          B-scans), wrapped at the edges, divided by its standard deviation
    u_Z = clip(N(z), 1e-9, 1 - 1e-9)                    N: the standard normal distribution function
    K_Z = `cells_min` + `cells_per_um` x thickness of Z at the A-scan (um)

A slab S takes from every zone Z, with psi = 1 where S contains Z at the A-scan (also where Z has no
thickness there) and else the share of Z's thickness that lies in S:

    x     = Q(u_Z^(1 / (psi K_Z)))              Q: quantile of the family; nothing where psi K_Z = 0
            laplace: -ln(2 (1 - u)) for u >= 0.5, ln(2 u) below;  normal: N^-1(u)
    N_S,Z = max(0, (`offset` + `scale` x) x plateau gain of the acquisition x g x background setting)
    N_S   = largest N_S,Z over the zones;  0 in a blink band
    g     = max(0.55, 1 + 2.164 Lr)             Lr: log10 of the reflectance at the A-scan (section 5.2)

x is distributed as the largest of psi K independent values of the family: the projection over psi K
resolution cells of static tissue. Because a zone has one field, the slab of both complexes shows the noise
of the two single slabs where each is the larger, and a slab that holds part of a zone shows a weaker
version of the same field. g is the law of Gao 2016 for the mean (Da = 5.60e-5 S - 0.0391, S = 800 log10 R +
const; 0.0207 at the mean S of 1067), with the floor that the paper has below S of about 900 (research
file, row 8): g stays at its value at S = 900, 0.55. (Version 1 took the line to zero: the noise was then
exactly 0 at a reflectance 0.46 decades down while the flow was still at full strength, which tilt,
vignette and floaters reach.) The fall of the relative spread of the background with signal strength,
which the same paper gives (target B7), is not built: both prototypes miss it, a second gain for the
spread would be a new construction on a law that is cut at zero, and the simpler form, one gain, is kept.

| Zone | Field | A3 | A6 | T3 | T6 | P3 | P6 |
|---|---|---|---|---|---|---|---|
| inner | `family` | laplace | laplace | laplace | laplace | normal | normal |
| | `scale`, `offset` | 0.0381, 0 | 0.0422, 0 | 0.062, 0 | 0.0602, 0 | 0.0549, 0.1333 | 0.124, 0.2878 |
| | `cells_min` | 1.91 | 1.19 | 0.68 | 1.14 | 1 | 1 |
| | `cells_per_um` | 0.046 | 0.053 | 0.058 | 0.054 | 0 | 0 |
| | `corr_fast_px`, `corr_slow_px` | 0.6, 0.6 | 0.75, 0.75 | 0.55, 0.55 | 0.55, 0.55 | 0.85, 0.6 | 0.4, 0.3 |
| outer | `family` | laplace | laplace | laplace | laplace | normal | normal |
| | `scale`, `offset` | 0.0586, 0 | 0.0571, 0 | 0.0366, 0 | 0.0376, 0 | 0.0413, 0.0776 | 0.0902, 0.2016 |
| | `cells_min` | 5.94 | 4.32 | 14 | 14 | 1 | 1 |
| | `cells_per_um` | 0.036 | 0.038 | 0 | 0 | 0 | 0 |
| | `corr_fast_px`, `corr_slow_px` | 0.55, 0.55 | 0.7, 0.7 | 0.55, 0.55 | 0.55, 0.55 | 0.7, 0.5 | 0.4, 0.3 |

All F by the export designer, per slab of the export prototype, on the avascular zone of real pictures (mean, SD,
share of black pixels and its fall towards the edge of the zone, skewness, two autocorrelations): A3 on
ROSE-1 (all 39 scans) and UT-FSOCTA, A6 on the Edmond controls, T on OCTAGON, P on AROMA; P3 from the designer's
variant with an unsharp mask, which is the one that has a local background as this chain has.
`cells_per_um` is D: the prototype's cells in tissue less its cells in the pit, over the nominal thickness of the zone
outside the pit (102 um inner, 88 um outer). They are start values for fit step 5; the numbers of the
real zone and of the chain at these start values are in the table at the end of this section.

**K is a straight line in the thickness, and stays one.** The export designer fitted these numbers with a
profile of the prototype's own, which reaches the tissue value of K at 1.5 zone radii (0.34 to 0.46 mm); in the layer
model the inner zone is 15 to 29 um thick at 0.3 mm and reaches its 102 um only at 1.0 mm, so the straight
line gives K 2.6 to 3.3 at 0.3 mm where that profile has 5.5 to 6.3 (the attack's fault 9, X9). The attack
proposed a saturating law, K = `cells_min` + (cells in tissue - `cells_min`) (1 - exp(-thickness / h)).
Both were run against the two real statistics that exist (A4, A3 on two eyes with real surfaces, two
seeds; real, all 39 ROSE-1 scans: zone mean 0.024 V, SD 0.033, share of black pixels 0.40, and share of
black pixels of the whole picture 0.019; the training folder alone: 0.025, 0.034, 0.37 and 0.018):

| Law of K | Zone: mean; SD; black (eyes 2001 / 57) | Black share of the picture |
|---|---|---|
| straight line (this specification) | 0.037 / 0.036; 0.042 / 0.044; 0.30 / 0.35 | 0.016 / 0.025 |
| saturating, h = 12 um | 0.054 / 0.044; 0.046 / 0.047; 0.13 / 0.26 | 0.007 / 0.013 |
| saturating, h = 12 um, from a floor of 6 um (eye 2001) | 0.045; 0.044; 0.22 | 0.009 |
| saturating, h = 20 um, from a floor of 4 um (eye 2001) | 0.044; 0.044; 0.22 | 0.010 |

The saturating law fills the zone itself with noise, because in the layer model the slab is already 5 to
16 um thick inside the zone; and the export prototype, which has the fitted profile, has too few black
pixels in the whole picture (0.011 against 0.019, measuring judge). So the straight line is kept.
Version 2 gave the fit of step 5 the ring round the zone and the whole picture as explicit statistics
and named the saturating form (a third number per zone) as the next thing to try if core and ring
could not be met together; version 3 fits on vessel-free tissue, reports the ring and the whole picture
beside it, and tries the saturating form if core and slope cannot be met together (below, and 4.3,
step 5).

**The floor between the vessels, and `scale_per_um`.** In the family above a zone has one scale: more
tissue means more K, which raises the level of the noise and leaves its grain where it is. Three
experiments bear on whether that is enough, and they do not close.

- The renderer update (unchecked) could not meet the floor of real pictures in the ring between the
  capillaries with the family (cost 42.1 and 34.1 on AngioVue and Triton against 3.1 and 3.3) and added a
  number per zone, the scale of the noise growing with the tissue: scale x (1 + `scale_per_um` x
  thickness), with 0.016 and 0.008 per um. It was fitted on networks, with some of their vessels left out,
  to the measure of the whole ring.
- The raw volume, checked: in static tissue alone the grain of the largest value over a slab does not
  grow with its thickness (it falls by a fifth from 20 to 150 um); with a mask on weak signal it can
  (with the voxels under 10 dB set to zero 1.3 times from 20 to 80 um with four bands and 1.9 times from 20
  to 150 um with the full spectrum; a mask at 6 dB does not do it with four bands). The check's wording:
  "static tissue alone does not give it; a cut does, the device's mask on weak signal or the display's
  black point".
- Real layouts through the chain (forms fit, held by its check; six scans a device, one seed: a finding,
  not a fit): 25 um from every line of a real layout a rendering without noise is black, so all of the
  real level between the lines is the floor's model or vessels that no layout holds. **In the family of
  this section a mask on weak signal and a black point are the same operation and neither makes the
  growth of grain** (SD of the ring over that of the pit's core 1.1 to 1.2 on the AngioVue and 1.8 to 1.9
  on the Triton, whatever the cut and the number of cells; real 2.1 and 2.5); a scale that grows makes it
  and overshoots (2.9 and 3.4). On the AngioVue the family is too smooth already on vessel-free tissue
  (the slope inside the zone: SD over the core's 1.2 for a real 1.65): something does have to grow with
  the tissue there, and 0.016 does it too strongly. On the Triton the family with one scale is right on
  vessel-free tissue; what the ring holds more between the lines (0.144 +- 0.098 W for 0.129 +- 0.070) is
  not identified (vessels that no layout holds is a hypothesis; the tails of the blur and of deeper beds
  were not excluded). And on networks that do hold thin vessels between the lines the growth is counted
  twice: with the renderer update's floor the floor level of round 3's networks is +3.6 to +4.1 SD
  (Triton) and +3.1 to +4.3 SD (AngioVue) too high, where the renderer's first version, which has the
  family of this section, has +0.5 and +0.6.

So: **`scale_per_um` is no law of the instrument.** It is a declared option of a zone (`Noise.scale_per_um`,
package C), 0 in both zones of every preset, which is the family that the noise numbers were fitted in:

    N_S,Z = max(0, (`offset` + `scale` x (1 + `scale_per_um` x t) x x) x plateau gain x g x background setting)
            t: the thickness of Z that lies in S at the A-scan, um

It stands for whatever in an export makes the grain of the floor grow with the tissue, and it must not be
set from the floor of the ring of pictures of networks, where noise of the instrument and dim line that
the slab holds cannot be told apart. What the fit of the floor has to be done on (fit step 5, 4.3): the
places of real pictures where there is tissue and no vessel, which are the core of the pit and the slope
inside the avascular zone from 0.7 of its radius; the places between the lines of the ring (25 um and more
from every line) are reported beside them and are not in the cost. The saturating law of K (above) and a
`scale_per_um` above 0 are the two things to try, in that order, if core and slope cannot be met
together; a third, a law of a cell with a wider tail than the exponential one, is named by the fit and
was not tried.

**Floor and density of the bed** (unchecked: the content experiment; a question, 11). How much vessel a
real superficial slab holds is not decided by pictures: by that experiment the regions beside the fovea
allow 25 to about 40 mm/mm2 of projected length for everything in the slab, and which end is right hangs
on the floor (with a floor that grows with the tissue the pattern of the capillary model has to be
thinned to meet the pictures; with the family of this section it meets them as built). A denser network
asks for a weaker floor and the other way round. If that holds, the floor of a preset and the density of
the bed cannot be fitted one after the other on pictures of networks; a floor measured on vessel-free
tissue, as above, is what would break the circle.

**Composition and removal** (export prototype's "resolved" rule), with rho = `removal_residue` and gain_S
the flow gain of the slab:

    slab from the ILM:               L_S = max(gain_S F_S, N_S)
    slab below, removal off:         L_S = max(gain_S F_S, T_S, N_S)
    slab below, removal on:          kept = F_S where F_S > rho T_S, else 0
                                     L_S  = max(gain_S kept, rho T_S, N_S);  raw_S = max(gain_S F_S, T_S, N_S)

In situ flow survives where it stands out from the tail above it, and the tail is left at a share rho.
`shot.raw[S]` is the display of raw_S. Masks for the labels: `replica` = T_S > max(gain_S F_S, N_S) and
T_S > 0; `replica_left` = rho T_S > max(gain_S kept, N_S) and T_S > 0; `removed_flow` = gain_S F_S > N_S and
kept = 0 and F_S > 0.2 x the plateau gain of the acquisition.

| Parameter | A3 | A6 | T3 | T6 | P3 | P6 | Kind |
|---|---|---|---|---|---|---|---|
| `removal_residue` | 0.55 | 0.55 | 0.48 | 0.48 | 0.26 | 0.26 | F by the export designer on the grey level over wide superficial vessels in the deep slab; as run in A4 |

The rule and its numbers come from the export prototype, where a vessel lies in one slab only. They hold
here because of the limit on the looks (3.7): under a trunk the deeper slab has the tail and nothing in
situ, as in the export prototype's chain. Without the limit no residue mends the trunks (the attack's fault 2).

**The zone and the deep slab of the final chain** (A4, as the table of 3.7: start values, networks of the
units design with their own surfaces, saturated flow, three seeds; real medians, A3 on the training
folder; a star: not near by the rule of 8.1). The avascular zone and the black pixels of the superficial
picture:

| Quantity | A3 real | A3 chain | A6 real | A6 chain | T3 real | T3 chain | T6 real | T6 chain | P3 real | P3 chain | P6 real | P6 chain |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| zone: mean / V | 0.025 | 0.036 / 0.034 | 0.021 | 0.033 | 0.027 | 0.044 / 0.035 | 0.042 | 0.053 | 0.108 | 0.118 / 0.114 | 0.234 | 0.250 |
| zone: SD / V | 0.034 | 0.041 / 0.042 | 0.039 | 0.042 | 0.040 | 0.056 / 0.049 | 0.061 | 0.058 | 0.048 | 0.069* / 0.066* | 0.093 | 0.114 |
| zone: share of black pixels | 0.373 | 0.309 / 0.362 | 0.526 | 0.400 | 0.335 | 0.279 / 0.316 | 0.264 | 0.224 | 0.008 | 0.059* / 0.060* | 0.011 | 0.025 |
| share of black pixels of the picture | 0.018 | 0.016 / 0.025 | 0.021 | 0.008* | 0.018 | 0.023 / 0.029* | 0.010 | 0.009 | 0.201 | 0.089* / 0.082* | 0.035 | 0.003* |

The deep slab, with the device's removal of projections (A6: without, as its real pictures are):

| Quantity | A3 real | A3 chain | A6 real | A6 chain | T3 real | T3 chain | T6 real | T6 chain | P3 real | P3 chain | P6 real | P6 chain |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| capillary ridges / V | 0.677 | 0.681 / 0.711 | 0.563 | 0.536 | 0.624 | 0.630 / 0.670 | 0.568 | 0.507* | 0.382 | 0.419 / 0.409 | 0.482 | 0.493 |
| 99th percentile, grey | 206 | 194 / 196 | 193 | 154* | 215 | 215 / 233 | 203 | 178* | 125 | 125 / 126 | 127 | 122 |
| beading of the ridges, CV | 0.189 | 0.164* / 0.158* | 0.192 | 0.156* | 0.174 | 0.151* / 0.147* | 0.198 | 0.169* | 0.215 | 0.199 / 0.202 | 0.232 | 0.230 |
| zone: mean / V | 0.116 | 0.119 / 0.117 | 0.112 | 0.103 | 0.073 | 0.097* / 0.099* | 0.085 | 0.101 | 0.063 | 0.067 / 0.064 | 0.155 | 0.170 |
| zone: SD / V | 0.078 | 0.077 / 0.076 | 0.099 | 0.075 | 0.028 | 0.048* / 0.048* | 0.048 | 0.055 | 0.043 | 0.048 / 0.047 | 0.085 | 0.098 |
| correlation with the superficial slab | 0.175 | 0.047 / 0.073 | 0.320 | 0.437 | 0.269 | 0.034* / 0.061* | 0.241 | 0.027* | -0.017 | 0.064* / 0.062* | 0.009 | -0.021 |
| copy of wide superficial vessels | -0.062 | -0.072 / -0.017 | 0.482 | 0.420 | -0.005 | -0.084 / -0.062 | -0.048 | 0.004 | -0.018 | -0.016 / -0.070* | 0.089 | -0.103* |
| grey on wide superficial vessels | 60 | 67 / 75 | 120 | 116 | 85 | 70 / 80 | 70 | 67 | 27 | 24 / 22 | 55 | 30* |
| grey beside them | 71 | 77 / 77 | 55 | 59 | 86 | 83 / 89 | 78 | 67* | 31 | 26 / 32 | 47 | 39 |
| density, fixed rule | 0.420 | 0.518 / 0.532 | 0.346 | 0.458 | 0.401 | 0.459 / 0.485 | 0.409 | 0.327 | 0.068 | 0.088 / 0.086 | 0.229 | 0.157 |
| skeleton, mm/mm2 | 21.7 | 26.7 / 26.5 | 11.4 | 16.8 | 20.7 | 24.6 / 25.2 | 13.1 | 9.7 | 2.9 | 4.8 / 4.5 | 11.7 | 8.8 |

Read with the stars. Faults 2, 5 and 8 of the attack are closed in these numbers: the grey level on wide
superficial vessels in the deep slab is near on every preset but P6, the copy on every preset but P6 and
one eye of P3, and without removal A6 has the tail weight and no more (grey 116 of V 184 against 120 of
189). What is not near:

- the residue on P6: grey 30 on wide vessels against 55 and a copy of -0.10 against +0.09; its
  `removal_residue` of 0.26 is carried from P3 and is too small there, as the measuring judge found for the
  export prototype (-0.21): the residue is fitted per preset (step 6);
- the correlation of the two slabs after removal on Triton (0.03 to 0.06 against 0.24 to 0.27) and, less,
  on A3: the rule leaves less in common than the devices do;
- the beading of the deep ridges on AngioVue and Triton, 0.02 to 0.04 too smooth;
- the zone of T3's deep slab (0.10 V against 0.07, SD 0.05 against 0.03), the SD and the black share of
  P3's superficial zone, and the black share of the whole picture on A6, P3 and P6 (P3: 0.09 against 0.20):
  the noise numbers of these presets were fitted behind another display (the attack's fault 12), which
  is why the display is fitted before the noise (4.3, steps 4 and 5);
- the fullness of the deep slabs of AngioVue (density 0.46 to 0.53 against 0.35 to 0.42) and their
  skeleton, with saturated flow: R2, and never a number the instrument is fitted on.

### 3.10 Bright lines of bulk motion (export)

With G the plateau gain of the acquisition:

    rise  = mean over the volumes of clip((bright + raise of the B-scan) x texture_v, 0, 1)
            texture_v: log-normal, mean 1, CV 0.35, independent per A-scan
    tau_S = min(1, thickness of slab S at the A-scan / 50 um)
    L_S  <- L_S + rise x tau_S x (G - L_S)    where L_S < G, outside blink bands

Movement of the eye between the repeats of a B-scan decorrelates static tissue: every value below that of
free flow rises towards it by the share that the event drew. A line of one of two merged volumes shows at
half strength. The rise fades where the slab is thin (the pit). Applied after smoothing, so a line is one
pixel sharp. 50 um and the CV of the texture are assumed (the export prototype used a fixed profile of the
pit and a gamma law of the same CV).

### 3.11 Display and export (export prototype's chain; a white per picture where the device has one)

With d = L_S / G (the picture in units of V; G the plateau gain of the acquisition), in this order:

    d <- d x display_gain setting
    d <- max(d - `row_offset_removal` x processing x (m_i - trend_i), 0)     m_i: mean of row i; trend: m smoothed
                                                                             with a Gaussian of 15 rows
    d <- max(d - a x processing x Gauss(d, sigma_um / p), 0)                 (a, sigma_um) = `local_background`
    b  = `black` + black_shift setting
    w  = `white`                                                             where `white_percentile` is None
       = b + (q - b) x 255 / `white_grey`   otherwise; q: the `white_percentile` of d of the superficial
                                            slab of this shot, at this point of the chain (all its pixels)
    v  = clip((d - b) / (w - b), 0, 1)^`gamma`
    v  = round(v (`levels` - 1)) / (`levels` - 1)                            if `levels` < 256
    grey = round(255 v), uint8
    resize to `export_pixels` (bicubic) if it differs from `a_scans`; JPEG at `jpeg_quality` and back if set

Both Gaussians (the trend of the row means and the local background) repeat the edge value (mode
"nearest", as E6 ran). `shot.linear[S]` is d after the first line. The flow gain of a slab is not here
any more: it is in the composition (3.9). The white of a shot, w, is in its record. As run (A4, Triton,
where b is 0 and nothing is subtracted) w is the 99th percentile of the superficial picture x 255 / 240;
the form with b is the same rule for a black that is not 0, and is not run.

As built, three things that version 2 left open. (1) Where `export_pixels` differs from `a_scans`,
`shot.linear` and `shot.clean` are resized bicubically like the picture and then cut to their range
(`linear` at 0, `clean` at 0 and 1): uncut they had 10 to 31 % of their pixels below 0. None of the six
presets resizes. (2) The white per picture takes its percentile from the superficial picture after the
row offsets and the local background are taken away; the slab has to be named `superficial`, and a preset
with a `white_percentile` and no such slab is refused. Where the white is not above the black (an empty
superficial picture on such a device) what lies above the black is shown white and the rest black.
(3) A preset with a number that the chain cannot compute with is refused by `acquire` by the name of
its field (`volumes` other than 1 or 2, a negative gain, `gamma` not above 0, `levels` outside 2 to 256,
`white_grey` outside 1 to 255, `jpeg_quality` outside 1 to 100 and the like).

**A white per export, not per device** (renderer update; unchecked). The same instrument is shown with
other displays in different data sets, and a preset holds the display of the export it was set on (A3:
ROSE-1; the Giarratano regions are the same device). Two findings of the update, neither checked by
anyone: the curve of the length of line against the cut (8.8) cannot set a white, because its cuts are
shares of the picture's own 99th percentile (none of the development exports clips that percentile: W is
210 on ROSE-1, 212 on the Giarratano regions, 239 on OCTAGON, 215 on AROMA Good); and the Giarratano
regions are not a display 1.25 times brighter than ROSE-1 (top and bottom of their grey scales agree,
the middle is fuller). So the white of a preset stays set on the plateau of wide vessels at its real
grey level (fit step 2), and what makes the regions fuller in the middle is open.

| Parameter | A3 | A6 | T3 | T6 | P3 | P6 | Kind |
|---|---|---|---|---|---|---|---|
| `white` | 1.30 | 1.36 | - | - | 1.08 | 1.55 | E for A3, P3 (E3, E6: 99th percentile of the superficial slab at the real grey level); A6 and P6 F by the export designer in the export prototype's chain, as run in A4 |
| `white_percentile`, `white_grey` | - | - | 99, 240 | 99, 240 | - | - | F: in all 36 OCTAGON pictures of each field the plateau and the 99th percentile lie at grey 239 (238 to 241); E: the percentile that is scaled (X13b, A4) |
| `black` | 0 | 0 | 0 | 0 | 0 | 0.045 | F by the export designer (P6); P3: 0 with the local background |
| `gamma` | 1 | 1 | 1 | 1 | 1 | 1 | A: a straight display; nothing in the pictures settles a bend (measuring judge, limits) |
| `levels` | 84 | 84 | 256 | 256 | 256 | 256 | F: grey levels used by ROSE-1 and Edmond pictures (export designer) |
| `jpeg_quality` | - | - | 75 | 75 | - | - | F: read from OCTAGON's files (export designer) |
| `local_background` | 0, 0 | 0, 0 | 0, 0 | 0, 0 | 0.35, 60 | 0, 0 | E: E6 (P3). The thin volume has 0.6 and 0.3 with 60 um; real P6 pictures have 3.5 % black pixels against 20 % at 3 mm, so P6 starts without (but see the plateau against the width, below) |
| `row_offset_removal` | 0 | 0 | 0 | 0 | 0.65 | 0.9 | F by the export designer on the share of the variance in whole rows (AROMA: 0.0003 and 0.0000) |
| `export_pixels` | 304 | 400 | 320 | 320 | 300 | 500 | the real pictures of each set have the acquisition grid |

**Triton: a white per picture, no ceiling.** Version 1 read "plateau and 99th percentile at grey 239 in
every OCTAGON picture" as a ceiling of the display at grey 240. Real pictures run evenly up to 255 and
clip there: each picture is scaled to its own bright end (the attack's fault 7, X13 and X13b; OCTAGON 3 mm
superficial, 36 pictures, against the chain with the same signal and noise, JPEG 75):

| | Per mille of pixels at grey 226 / 236 / 240 / 246 / 255 | 238 to 241 | above 241 |
|---|---|---|---|
| real | 0.72 / 0.66 / 0.66 / 0.56 / 2.19 | 0.26 % | 0.89 % |
| ceiling at 240 (version 1) | 1.28 / 2.09 / 2.24 / 1.51 / 1.70 | 0.91 % | 1.81 % |
| white per picture (99th percentile at 240, clipping at 255) | 0.47 / 0.50 / 0.45 / 0.45 / 3.46 | 0.18 % | 0.88 % |

The ceiling was what had made Triton's wide vessels smooth in E5 and E6 (it clipped their grain); without
it their grain is the chain's own, and that is what 3.7 reports. One thing is still off behind the white
per picture: in real pictures V equals the 99th percentile; in the chain V lies below it by as much as
the wide vessels are too grainy (T3 in the table of 3.7).

**Local background on PLEX Elite**, E6, P3: share of black pixels 0.000 without, 0.21 with 0.35 x a Gaussian
of 60 um (real 0.20), 0.36 with 0.6; gap beside a ridge 0.120, 0.07 to 0.10, 0.036 V (real 0.073). That was
without the zone noise; with the noise numbers of the table the black share is half the real one (3.9),
which fit steps 4 and 5 have to mend together. Panel: real PLEX tiles are contrast-enhanced with 11 to
17 % black pixels.

**The plateau of a wide vessel against its width** (new target; the attack's fault 6). Read with the
measuring judge's wide-vessel measure per 100 um piece: plateau over V of the picture, regressed on the
width at half height, alone and with the distance of the piece from the centre of the picture held
(A3 of version 2; open sets whole, ROSE-1 training folder only):

| Real set | Pictures, pieces | Per 10 um of width | With the place held |
|---|---|---|---|
| Edmond (AngioVue HD 6 mm) | 80; 6,422 | -0.027 +- 0.001 | -0.028 +- 0.001 |
| ROSE-1, training folder (AngioVue 3 mm) | 30; 515 | -0.015 +- 0.002 | -0.010 +- 0.002 |
| AROMA 6 mm (PLEX Elite) | 95; 9,900 | -0.015 +- 0.0004 | -0.014 +- 0.0005 |
| AROMA 3 mm (PLEX Elite) | 109; 1,524 | -0.030 +- 0.003 | -0.031 +- 0.003 |
| OCTAGON 6 mm (Triton) | 36; 1,662 | +0.005 +- 0.001 | +0.005 +- 0.001 |
| OCTAGON 3 mm (Triton) | 36; 877 | +0.012 +- 0.001 | +0.012 +- 0.001 |

So in real exports a wider vessel is dimmer on AngioVue and PLEX Elite and a little brighter on Triton,
and the place in the picture does not explain it (only on ROSE-1 a third of the fall is a fall towards
the rim: 0.05 V per mm from the centre). The final chain, same reading on the rendered pictures of A4:

| Preset | Pieces | Plateau over V per 10 um of width |
|---|---|---|
| A3, `units_2001_3` | 138 | -0.0314 +- 0.0130 |
| A6, `units_2001_6` | 317 | +0.0010 +- 0.0006 |
| T3, `units_2001_3` | 116 | -0.0346 +- 0.0128 |
| T6, `units_2001_6` | 167 | +0.0019 +- 0.0007 |
| P3, `units_2001_3` | 69 | -0.0512 +- 0.0135 |
| P6, `units_2001_6` | 558 | -0.0007 +- 0.0005 |

At 6 mm the chain is flat (version 1: +0.009 to +0.013, which is Triton's sign and about its size, by a
mechanism that also put the trunks into the deep slab). At 3 mm the rendered slope is -0.03 to -0.05 with
a standard error of 0.013, on 69 to 138 pieces of the same few vessels behind all three presets: one
network cannot tell it from zero or from the real numbers, and the eight eyes of the report have to
(work package 11b). Two things follow. On PLEX Elite the fall is what a local background
subtraction does, since a Gaussian of 60 um takes more from the middle of a wide vessel than of a narrow
one: P6 with 0.2 x a Gaussian of 72 um reads -0.0088 +- 0.0011 against -0.0028 without (A4, at a speckle
of 0.45; the arithmetic gives -0.010 for that amount), and the black share of the picture becomes 0.028
(real 0.035; 0.003 without) while V falls behind the fixed white; so the slope is a statistic of fit step
4, and P6's `local_background` is expected to come out above 0. On AngioVue nothing in the chain gives
the fall, and on Triton nothing gives the rise: **not met**, risk R6.

Dropped from the designs: the thin volume's row noise for PLEX Elite (its rows carry 0.016 and 0.050 of the
variance against 0.0003 and 0.0004 real, and its detector finds 0.5 line events per picture without any
motion); the export prototype's `tissue` terms of the PLEX background (they "only reproduce the observation"
that gaps are darker than the pit, which the local background does); version 1's ceiling and its gain
per slab in the display.

### 3.12 The record of a shot

`shot.record` holds, under these keys (as built; the entries of the parts that are not built yet hold
what they hold when nothing of the kind happened, so that the labels can be written against the final
layout): `preset` (its name) and `preset_changes` (the fields in which it differs from the preset of that
name, in plain values; all fields for a preset of another name); `seed`; `acquisition` (the settings, as
a dict); `beam_um`; `plateau_gain` (the unit V of the shot) and `white`; `network` (`seed`, `anat` and
`traits` of the description of the network, as copies); `volumes`, for each volume `fast_axis` ("x" or
"y"), `events` (line, kind, strength or gain, width, step in um, hold), `offset_px` and `offset_um` (the
displacement of every B-scan, along x and along y, in fine pixels and in um) and `blinks`; `strips`
(axis, line, step, hold); the maps on the grid of the A-scans `reflectance_log10` (and, from package 6,
`reflectance_parts`: signal, vignette, tilt, floaters), `rise` (bright lines), `line_gain` (dark lines),
`blink`, `displacement_um` (largest over the volumes, strips included), `doubling_um` (two volumes:
distance between the places the two volumes took for an A-scan); by slab the masks `replica`,
`replica_left`, `removed_flow`; and `counts`: the `lumen_fraction` of each slab, `lumen_outside_slabs`
(the share of the lumen under the beam, summed over A-scans and cells, that lies in none of the slabs
asked for; a slab that is only computed for the white of the device does not count as asked for),
`lumen_unseen` (the share of the lumen of each slab that no A-scan sees, 3.7; on a device with two
volumes the mean of the shares of the volumes), `segments_without_speed`, `segments_with_speed_0`.
Package C adds `forms` (`look_law`, `speckle_pairs`, `looks_rule`, `speckle_depth_um`, `looks_max`,
`tail_by_calibre_um`, and `scale_per_um` as the two numbers of the two zones: every form of the table
of 3.15 but the two that are plain numbers of the law, `overlap_b` and `smooth_px`; what the picture was
made with, also where the preset has its defaults). Package 7b adds `limited` (3.5) and, for each
volume, `shift_px`: the integer array of the shape (rows, columns, 2) by which every A-scan of the
volume read its cells, offsets and strips together, rounded and limited (3.5), which is what `labels`
reads; `offset_px` stays the rounded offset of each B-scan alone.

### 3.13 Not modelled

Axial shape of the signal and any volume export (the cells exist; a volume would need an axial point-spread
function and layer reflectances, both unmeasured); any shadow beyond "an A-scan sees the first `looks_max`
looks of blood" (static tissue under a vessel keeps its noise); the change of the plateau of a wide vessel
with its width on AngioVue and Triton (3.11); a source of capillary beading other than the speckle (3.7);
loss of capillaries with signal strength (neither prototype has the published fall of density of 0.4 to
0.5 % per unit of the signal strength index); the device's own registration of two volumes (the merge is a
mean; its failures are the strips of 3.5); segmentation errors of the slab surfaces; the slab icon that the
AngioVue export stamps into ROSE-1 pictures (rows 273 to 296, columns 7 to 21: the harness masks it out).
What is left of the raster of cells: the brightness of a capillary still varies by 3 to 5 % with its depth
modulo 5 um (3.2).

Also not modelled, by decisions of this version: red cells in single file as trains (3.7); a form of
the looks that follows the light down to the lower border of a slab (3.7); a mask on weak signal as a
step of its own (3.9: in the family of the static noise it is the same operation as a black point); a
second source of beading of capillaries beyond the speckle (a real layout carries most of its beading
without any speckle; whatever of that a network lacks is the network's to have and is not put into the
instrument, and how much it lacks has not been measured: 3.7; 8.6, item 19); what differs between two acquisitions of one eye
beyond noise, motion and settings (real pairs of one eye keep 8 to 22 % of their bright line unmatched
after a local registration where two seeds of the model have 2 to 3 %; scan lines of real pairs are
displaced against each other by 0.2 to 1.1 px; continuity check, three pairs of one data set).

### 3.14 Cost

Timed in A4 (the final chain as scripts: unoptimised numpy, one core of a machine that other jobs share;
the peak is of the whole process with the judge's measures loaded):

| Preset, network | Cells | Occupancy and looks (s) | Beam and law (s) | One acquisition of three slabs (s) | Peak of the process (GB) |
|---|---|---|---|---|---|
| A3, `units_2001_3` | 44 | 16 | 7.2 | 3.9 | 0.72 |
| A3, `units_57_3` | 46 | 19 | 6.4 | 3.4 | 0.74 |
| A6, `units_2001_6` | 55 | 61 | 14.4 | 9.7 | 1.30 |
| T3, `units_2001_3` | 44 | 12 | 3.2 | 1.7 | 0.59 |
| T3, `units_57_3` | 46 | 17 | 3.2 | 2.7 | 0.61 |
| T6, `units_2001_6` | 55 | 77 | 3.9 | 3.4 | 0.72 |
| P3, `units_2001_3` | 44 | 18 | 2.8 | 2.3 | 0.54 |
| P3, `units_57_3` | 46 | 23 | 3.2 | 2.1 | 0.54 |
| P6, `units_2001_6` | 55 | 96 | 17.2 | 9.8 | 1.31 |

The 3 mm networks have 86,000 to 92,000 segments drawn, the 6 mm network 336,000 to 347,000 (by the
grid of the preset). Occupancy is a loop over segments and is three quarters of a scene; it has to be
vectorised over segments (work package 2), which should take a 6 mm scene from over a minute to
seconds. The beam step is three Gaussian filters per cell
and volume. An acquisition is cheap, as D2 wants. Not timed: displaced sampling (X6: about 0.1 s more per
picture), the labels, the randomiser. The labels were two thirds of a scan in the export prototype (7.8 of
11 to 15 CPU s at 3 mm; 11 to 28 s at 6 mm, engineering judge); here the scene keeps the fine maps they
need (1.2), and T-A17 times them and prints the number that belongs in this section.

Memory: three uint8 arrays of cells x fine pixels (0.07 GB each at A3, 0.15 GB at A6, 0.23 GB at P6), one
cell's fine maps alive at a time in the beam step, and the caches of 1.2. The limit of 2 GB per process
holds on every preset at the fovea (55 cells; largest run 1.35 GB), so four processes at 6 mm need 5.4 GB.
It does not hold for a 6 mm field on the disc as dense arrays (134 cells: 0.57 GB each on P6). Most cells
of most fine pixels are empty, so an implementation may keep each cell's arrays cropped to the box that
holds its lumen, or sparse; no result may depend on how they are stored, and a scene whose dense arrays
would pass 1.2 GB has to be stored that way.

**A data set of 10,000 scans** (the attack's fault 15; eye 8 s as timed there, network 5 to 10 s at 3 mm by
the capillary specification and taken as four times that at 6 mm, scene and acquisition from the table,
labels from the export prototype until T-A17 has measured them):

| | 3 mm | 6 mm |
|---|---|---|
| eye, network, scene, one acquisition, labels: seconds per scan with one scan per scene | 8 + 5 to 10 + 15 to 26 + 2 to 4 + 6 to 10 = 36 to 58 | 8 + 20 to 40 + 75 to 114 + 3 to 10 + 11 to 28 = 117 to 200 |
| CPU hours per 10,000 scans, one scan per scene | 100 to 160 | 325 to 555 |
| the same with four scans per scene | 40 to 70 | 110 to 220 |
| days in four processes (7.2), one scan per scene | 1.0 to 1.7 | 3.4 to 5.8 |
| files; size | about 8 per scan and 9 in the harness folders: 170,000; of the order of 15 GB | the same count; of the order of 30 GB |

One scan per scene, the default, buys a new eye for every picture at the price of eye, network and scene;
several scans per scene vary the instrument on the same anatomy at a tenth of the cost per picture.

**The built core, measured** (`docs/model.md` of the branch, its table "what a scene and a scan cost":
the test that builds a dense network of four capillary beds under two wide vessels, four runs on a
machine of four cores at a load of 4 to 9; processor time, and in brackets the time by the clock):
`angiovue_3mm`, 94,305 pieces in the field: scene 1.1 to 1.4 s (1.2 to 2.5 s); the first scan of a scene
with all slabs 4.7 to 4.8 s (4.9 to 11.0 s; it computes the cells under the beam, which the scene then
keeps); every further scan with the same beam 0.3 to 0.4 s (0.3 to 0.7 s); the measures of one picture
0.9 to 1.0 s (1.0 to 2.1 s); peak of the process 391 to 393 MB. `plex_6mm`, 379,877 pieces: 3.1 to 3.4 s
(3.1 to 8.0 s), 7.9 to 8.7 s (8.3 to 20.6 s), 0.5 to 0.7 s (0.5 to 1.5 s), 2.5 to 2.7 s (2.5 to 7.0 s),
679 to 703 MB. (The last check, at a load of about 4, had 4.2 to 4.5 s and 5.2 to 5.4 s of processor time
for the two first scans: other jobs move processor time too, only less than the clock.) So the occupancy
is vectorised as this section asked, a scene costs seconds where the table above has 12 to 96 s, and the
cells are kept sparse (1.2): the limit of 2 GB holds with room on every preset at the fovea. The cost of
a data set (below) is then smaller in its scene term by an order of magnitude; eye and network dominate.
Not measured: the labels (T-A17), the composition of package 6, displaced sampling. One reading of the
bench is costly by itself: the widening by Otsu's threshold takes 0.09 GB per mm2 of field above what
the process holds (0.8 GB at 3 mm, 3.2 GB at 6 mm).

### 3.15 Forms: what a preset declares, and why no preset has moved (new in version 3)

A **form** is a choice between two rules of the chain that the evidence has not closed, or has closed for
the rule and not for its numbers. A preset declares each as a word or as a number whose 0 means "as
before", and the record of a shot carries them (3.12). The forms of this version:

| Form | Field | What every preset holds | The other form | Settled, and on which evidence | Open |
|---|---|---|---|---|---|
| law of one look | `look_law`, `speckle_pairs` | `lognormal` | `weibull`: the mean of P Weibull variates (3.7) | that a look of a normalised estimator has the Weibull form and not the log-normal one: the raw volume, checked, and nothing else (one eye, one research system). That the look multiplies the flow signal per A-scan before the maximum over the cells: the same | P for a device (which pairs of its repeats it uses); the CV under this law for every preset; whether a picture can show the law at all (on real layouts it did not) |
| count of looks | `looks_rule` | `plus_one` (D17) | `at_least_one` (I1) | nothing: neither the raw volume nor pictures of real layouts decide | which rule; it may differ by device (brightness of blood against tissue, width of the bands: a hypothesis from one synthetic) |
| limit of the looks | `looks_max` | 8 (12 on A6) | another number | that it is a model of the device's output and not of the light (raw volume, checked); that the plateau of a projection does not rise with the calibre (the same; A1) | its value: pictures do not pin it (interval = box; a planted 8 came back as 10 to 13); why A3 is near with 8 and A6 with 12 |
| correlation of the looks along depth | `speckle_depth_um` | 0 | a Gaussian of that FWHM along depth | that it is real for a split spectrum and follows the band: 18.8, 13.8, 9.4 um for bands of a quarter, a third, a half, 4.2 um without a split (raw volume, checked) | its value for a device (the split is not public); pictures do not pin it |
| overlap constant | `overlap_b` | 0.32 by Su's table; 0.50, 0.55 (T3, P3: start values of version 2) | another number | the law (D3, published); the AngioVue's numbers as published numbers | whether real layouts want a lower one on the AngioVue (every fit says so, and the lumen of a traced line can say the same); the Triton's and the PLEX Elite's |
| blur beyond the beam | `smooth_px` | 0.5, 0.5, 0.55, 0.55, 0.58, 0.42 | another number | that it is not to be fitted on the edge of wide vessels (forms check) | the 0.9 to 1.7 um of ridge width that every form misses on tracer layouts at these values (0.55 um of it is the tracer's choice of lines on a planted truth); beam or blur |
| tail by calibre | `tail_by_calibre_um` | 0: one weight | a weight that rises with the calibre (3.8) | that the weight rises with the calibre and that the tail has its own grain (raw volume, checked) | the function and its number on any device; the tail under a capillary |
| growth of the floor's grain | `Noise.scale_per_um` | 0 | a scale that grows with the tissue (3.9) | that it is no law of the instrument, and that a cut does not make the growth in this family (forms check) | what does grow on the AngioVue's vessel-free tissue; what the ring holds between its lines |

**Why every preset keeps what it has.** Every number of every preset was set with the forms of its
column "holds": the CVs, the looks seen, the constants, the whites and the noise in units of V. The forms
are not independent switches:

- With the Weibull law at 0.60 and 8 looks the plateau gain is 1.96 where the preset has 1.74; with 11
  um along depth 1.72, with 18 um 1.56. A capillary of 6.5 um over the plateau is 0.74 under the preset,
  0.71 to 0.79 under the Weibull law with D17 and 0.58 to 0.62 with I1 (raw volume check, on volumes built
  by the model's laws).
- A CV does not carry from one law to the other (3.7), and a constant belongs to the count of looks it was
  fitted with (3.4). The nearest that any experiment has to an equivalent: on the AngioVue's check
  regions the Weibull law at a CV of 0.52 with the published constant gave, to the check's statistics of
  thin vessels, the same picture as the preset (the log-normal law at 0.45), and wide vessels that were
  2.6 SD too smooth by the judge's grain on the ROSE-1 check scans, where the preset is 0.2 SD off (forms
  check). It is no entry: a preset that is switched to `weibull` by hand has no CV that anybody fitted
  (it keeps the 0.45 or 0.30 of the other law, a picture that nobody has rendered); `preset()` takes
  such a change without a word, so the README of a data set says it wherever a preset of the run holds
  a form other than the one its numbers were set with (7.4).
- The patch of the continuity experiment (I1, I2 and its start values) made 13 of 18 or 19 superficial
  quantities better on an unseen eye on Triton and AngioVue and 10 of 17 worse on the PLEX Elite; a lone
  capillary became 22 % (AngioVue) and 13 % (Triton) dimmer against a wide vessel, and the open look that
  it gave was in part a capillary that was too dim (continuity check; the renderer update saw the same
  once it had fitted the constant).
- The numbers that the fit on real layouts proposed for the specification were pairs that no fit had
  returned; rendered, they were worse on the check parts than the preset they would have replaced, and
  on networks they undid what the renderer update's form had gained (forms check).

So a preset moves from one form to another only as a whole and only through the joint fit of 4.3, with
its check. Until then: the pictures of this chain are those of the built core, a data set is made with
the forms that its presets hold, and its README names them (7.4).

**What the forms cost in code** (package C, 10.2): `look_law` and `speckle_pairs` act in `largest_look`
and in the gains; `looks_rule` in `raster.occupancy`; `speckle_depth_um` is built, and the unit V follows
it (3.7); `tail_by_calibre_um` and `scale_per_um` act in package 6. With every form at what the presets
hold, every array of the built core is the array it is today (T-A20).

## 4. Device presets

### 4.1 The record

`Preset` is a frozen dataclass (thin volume). Its fields, in the order of the chain; those marked C are
added by package C, with the value that leaves every picture as it is:

| Field | Type | Read in |
|---|---|---|
| `name`, `device` | str | record; `device` is the name the harness knows (section 7) |
| `field_mm`, `a_scans`, `b_scans`, `export_pixels` | float, int, int, int | 3.1, 3.11 |
| `volumes`, `repeats`, `interscan_ms` | int, int, float | 3.1, 3.3; `repeats` is recorded and not read |
| `beam_fwhm_um`, `scan_duty`, `overlap_b` | float | 3.4 |
| `scatter_inset_um` | float | 3.2 |
| `flow_alpha_per_ms`, `flow_v_ref`, `flow_coupling` | float | 3.3, 5.2 |
| `speckle_cv`, `speckle_corr`, `speckle_depth_um` | float | 3.7 |
| `look_law`, `speckle_pairs` (C) | str, int | 3.7: "lognormal" or "weibull"; 1, 2 or 3 |
| `looks_max` | float | 3.7 |
| `looks_rule` (C) | str | 3.2: "plus_one" or "at_least_one" |
| `tail_weight`, `tail_by_calibre_um` (C), `removal_residue`, `smooth_px` | float | 3.8, 3.9 |
| `slabs` | mapping of name to `SlabRule` | 3.9, 3.11 |
| `noise` | (`Noise`, `Noise`), each with `scale_per_um` (C) | 3.9 |
| `motion` | `Motion` | 3.5 |
| `display` | `Display` | 3.11 |
| `display_gain_sd` | float | 5.3 |

28 fields as built, 32 with package C. The four new fields of `Preset` have no default, as no field of
the record has one (they stand among fields without); `Noise.scale_per_um` has the default 0.0, the
last field of its record. `EVIDENCE[name][place]` gives for each number its kind (P, D, F,
E, A, and from this version R: read on the raw volume), its source or data set with the count of
pictures and the part of the set and, for a fitted
number, the statistic it was fitted on; a place is a field or the way to a number inside a record
(`display.white`, `noise.0.scale`, `slabs.deep.gain`). As built an AngioVue or Triton preset has 74
entries and a PLEX Elite preset 78 (it has a fourth slab); package C adds six to each. An entry begins
with one kind and a colon, and a built test holds the kinds of every place of the six presets, so the
six new entries are given here:

| Place | Kind | The entry says |
|---|---|---|
| `look_law` | A | lognormal: the form with which every number of this preset was set (A2, A4). Not the form that the raw volume of one research system shows, which is the Weibull form (with the citation of 4.4); the entry names that form and no number of the volume |
| `speckle_pairs` | D on A3, A6, P6; A on T3, T6, P3 | not read under `lognormal`; one pair of two repeats (D), or all six pairs of four repeats taken as three independent ones (A; 3.7) |
| `looks_rule` | A | plus_one (D17), with which every number of this preset was set; which rule is right is open |
| `tail_by_calibre_um` | A | 0: off, one weight for every vessel |
| `noise.0.scale_per_um`, `noise.1.scale_per_um` | A | 0: off; no law of the instrument (3.9) |

The kind R is that of a number which a preset would take from the raw volume, such as a
`tail_by_calibre_um` of 37.5 um. **No entry of the six presets has it**, since none holds such a number:
where an entry names the raw volume it names the form that the volume shows (T-P7). A number that a
fit is to set says "start value"; a number that is carried from another preset names it; a number that
was measured on all 39 scans of ROSE-1 says so and that it stands until it is measured again on the
training folder. The numbers stand a second time in the tests (`SPECIFIED` in
`tests/test_octa_presets.py`): a change of a number is a change of two places. A preset reads no file:
the export prototype's JSON beside the code silently replaced 23 to 35 of 84 values (engineering judge).

Cells that the tables of section 3 leave empty hold, in the code, a value that is not read and says so in
its evidence: the Triton presets hold `display.white` 1.30; `white_grey` is 255 where `white_percentile`
is None; the PLEX presets hold the `bright_strength` and `dark_gain` of `angiovue_3mm`. One number of
version 2 is marked in the code as a possible fault: `interscan_ms` of `angiovue_6mm_hd` (5.0) and of
`plex_6mm` (3.5) are the values of the 3 mm patterns and do not follow from 400 and 500 A-scans in a
B-scan; the flow response of the two presets depends on it, and with saturated flow nothing does
(question 15).

### 4.2 The six presets: pattern

| | A3 | A6 | T3 | T6 | P3 | P6 |
|---|---|---|---|---|---|---|
| `name` | `angiovue_3mm` | `angiovue_6mm_hd` | `triton_3mm` | `triton_6mm` | `plex_3mm` | `plex_6mm` |
| `device` | `optovue_rtvue_xr` | `optovue_rtvue_xr` | `topcon_triton` | `topcon_triton` | `zeiss_plex_elite` | `zeiss_plex_elite` |
| `field_mm` | 3 | 6 | 3 | 6 | 3 | 6 |
| `a_scans` = `b_scans` = `export_pixels` | 304 | 400 | 320 | 320 | 300 | 500 |
| pitch (um) | 9.87 | 15.0 | 9.375 | 18.75 | 10.0 | 12.0 |
| `volumes` | 2 | 2 | 1 | 1 | 1 | 1 |
| `repeats` | 2 | 2 | 4 | 4 | 4 | 2 |
| `interscan_ms` | 5.0 | 5.0 | 3.7 | 3.7 | 3.5 | 3.5 |
| `flow_coupling` | 0 | 0 | 0 | 0 | 1 | 1 |
| real pictures a fit may read (4.3) | ROSE-1 training folder, 30 scans, three slabs (restricted); Edinburgh regions 1 to 30 | Edmond controls, 80 and 79 | OCTAGON, 36 eyes, two slabs | OCTAGON, 36 eyes | AROMA graded Good, 109 scans, three slabs | AROMA graded Good, 95 |

Patterns and repeats: Li 2018 Table 1, Munk 2017, Lim 2018, Kraker 2020, Kamalipour 2021, as the research
file confirmed them (AngioVue 70 kHz, two repeats, two volumes with crossed fast axes; Triton 100 kHz, four
repeats); the repeats of PLEX Elite at 6 mm were not found (A). The pixel grids are those of the real
pictures on disk. The Edmond pictures do not name their device; both designers and the measuring judge take
them for AngioVue HD 6 mm. `flow_coupling`: 0 for the ratio algorithms of Optovue and Topcon, 1 for the
difference algorithm of Zeiss; both designs have these values.

All other numbers of the six presets are in the tables of section 3. For a real export on another grid
(the Zeiss software writes 1,024 x 1,024) `preset("plex_3mm", export_pixels=1024)`; pictures and labels
are then both on that grid.

### 4.3 On which pictures a number is fitted, and how the fit is run

**Development parts only.** A network that is trained on pictures from a preset that was fitted on
statistics of the test pictures has seen the test part, however faintly. So every fit of a preset, and
every target that a fit aims at, uses of the sets that are in the harness (`eval/protocol.md`, section 2;
`eval/splits.json`) the development parts only: the ROSE-1 training folder (30 scans: the harness's
training and validation parts), the Edinburgh regions 1 to 30, and OCTA-500 not at all. The label rules of
section 6 stay with the training parts proper (ROSE-1 01 to 25, regions 1 to 21, OCTA-500 10301 to
10440). OCTAGON, AROMA and the Edmond controls are in no test and are used whole. `vnv/octa_fit.py` holds
the list of the files of each set that a fit may read and raises for any other file of a set that is in
the harness, whatever the caller passes (T-F1). **Every real number of AngioVue 3 mm that this text
quotes without saying otherwise was measured by the judges and the designers on all 39 ROSE-1 scans and
all 55 Edinburgh regions, 9 and 25 of which are test parts.** Such numbers are start values and
descriptions; the code marks the 23 numbers of `angiovue_3mm` that rest on them (and the 4, 1 and 1 that
`angiovue_6mm_hd` and the Triton presets carry, and `speckle_sd` of the randomiser), and a test lists
them (`test_the_numbers_that_rest_on_all_scans_of_rose_are_known`): that list is what the fit empties.
Until it is empty, no result on the ROSE-1 test folder is reported as one on unseen data for a method
that saw pictures of such a preset, and the README of a data set says so (7.4).

**The rule of a fit** (D20). No number of a preset changes without a fit that returned it together with
the numbers it depends on, and a check on a part that the fit did not use. A fit declares beforehand,
in its report, its candidates, its free and its held numbers, its cost, the statistics that it keeps out
of the cost to test with, and its check part; a variant that is defined after a check part has been read
is a new fit and needs a new check part. What a fit returns is entered as it was returned: a number is
never entered beside a value of another number that it was not fitted with (the forms fit proposed a CV
with a constant it was not fitted with; that pair, rendered, was worse than the preset).

**Check parts, named now.** The forms experiment has read parts of every set; what is left unread is
named here so that it stays so, as the forms check proposed. "Unread": no rendering of a layout of the
picture exists, and no fit has held a rendering against it. (The real statistics of these pictures did
enter medians and SDs over their sets: the start values of version 2, the renderer update's fits and
the SDs of the forms fit's cost. A fit of work package 9 takes its targets and its SDs from its fit part
alone.)

**The lists are made from the row files, not from the design files.** The forms check wrote that 10 of
the 20 ROSE-1 fit scans and 14 of the 24 OCTAGON fit eyes were never rendered; that counts the design
files of the fits. The experiment rendered more: its first look (the three candidate forms at their
start values beside the real pictures of six scans and eight eyes), its planted runs, its probe of the
kind of layout (four scans under two fitted forms) and its probe of the floor (six scans and six eyes
under eight variants). The reviews of this text found five of the ten scans and six of the fourteen
eyes that it then named as unread among those. The lists below are from a search of every
row file of the forms experiment, of its check and of the content experiment, 54 files under
`octa/forms` and `octa/restricted/forms`, for rows that hold measures of a rendering under the
identifier of a real picture (`design/instrument_v3/rework/rendered.py`, with its output beside it); a
search of every other experiment's folder for the identifiers that were left finds, beside their
layouts and lists, readings of the real pictures only (the continuity and grader experiments, the
harness's trainings). **The script is kept with the lists, and the report of a fit carries the search
again** for whatever has run since: a picture that any experiment has rendered a layout of leaves a
check part before the fit is declared.

| Preset | Real set, development part | Fit part | Check part: no layout of it is rendered, and no rendering held against it, until the numbers of a fit are frozen in its report |
|---|---|---|---|
| A3 | ROSE-1 training folder, 30 scans (restricted) | the 25 scans that the forms experiment rendered a layout of | **five scans**: `train_11`, `14`, `17`, `26`, `29` |
| A3 | Edinburgh regions 1 to 30, with their hand tracings | all 30: the forms experiment fitted on 1 to 21 and checked on 22 to 30 | none is left: the regions cannot check a fit again, and regions 31 to 55 are a test part |
| T3 | OCTAGON 3 mm, 36 eyes | the 28 eyes that the forms experiment rendered: 16 of its fit list and its 12 check eyes (subject 3 of every decade) | **eight eyes**: `30-39_2_R`, `30-39_2_L`, `40-49_1_L`, `40-49_2_L`, `50-59_1_L`, `50-59_2_R`, `60-69_2_R`, `60-69_2_L` (both eyes of two subjects of whom nothing was rendered, and four fellow eyes of eyes of the fit part) |
| P3 | AROMA 3 mm graded Good, 109 scans | the 73 scans of the forms experiment's fit list (it rendered six of them and read the real pictures of twelve more) and the 6 scans of its check list that it rendered | the 30 other scans of its check list (`octa/forms/out/splits.json`), none of which is in any row file |
| T6 | OCTAGON 6 mm, 36 eyes | the eyes of T3's fit part | the eyes of T3's check part |
| A6, P6 | Edmond controls (80 eyes); AROMA 6 mm graded Good (95 scans) | the others | the pictures at the places 3, 6, 9, ... of the sorted identifiers, counted from 1 |

`vnv/octa_fit.py` holds these lists as file names. It refuses to make a layout of a picture of a check
part, to render one and to hold a rendering against the picture, unless it is given the fit report whose
numbers are frozen (a file with their digest); T-F1 holds the refusals. One reading of a check part is
allowed before the freeze and is declared here: step 0 reads the four statistics of the cost on the
real pictures of fit part and check part alike, for the one table "real statistics by part" (no layout,
no rendering; these statistics entered medians before, as said above).

**What so small a check part can carry.** Five scans and eight eyes are what is left, and for the
Edinburgh regions nothing. With five pictures a bootstrap over the pictures has 126 different draws of
them, and a candidate is below the preset in 90 % of the draws only if it is ahead in nearly every
scan: condition (a) of rule 8 can refuse on such a part and can hardly pass. That is the honest state
for `angiovue_3mm`: if no candidate passes, the preset stays, and that is the result (question 10). A
check part can be read once; for A3 nothing is left for a second fit, so a variant that is thought of
after this check has no part to be checked on (the rule of a fit, above).

**How a fit is run.** Every fit is a function of `vnv/octa_fit.py` and a step of the command
`vnv_octa_fit PRESET --steps ...`. It renders, measures real and rendered pictures with the same
functions of `vnv/octa_measures.py` (and of `vnv/octa_continuity.py` for what is kept out of a cost) and
the same field mask, and writes `octa_fit_<preset>.json`: the declaration, the numbers with their
intervals, each statistic before and after, the data set, its part, its citation and the count of
pictures. A person then changes the preset in `presets.py`, its line in `EVIDENCE` and its row of
`SPECIFIED` in the tests. `vnv_octa_fit --labels` is the other use of the command: it fits the numbers
of the policies of 6.5 and runs the calibration of 6.7 (`vnv/octa_graders.py`), reads the training parts
proper only (ROSE-1 01 to 25, regions 1 to 21, OCTA-500 10301 to 10440) and refuses a file of a
validation part as well as one of a test part (T-F1). **The interval of a fitted number** is the 2.5th
to the 97.5th percentile of its fitted value over 200 bootstrap draws of the pictures of the fit part,
each with its seeds, the fit made again in every draw; an interval that ends at an edge of the box of
its number is "not decided" (the forms fit's interval of the Triton's constant ended at the edge of its
box, 0.80). Two kinds of rendering:

- **Fit eyes**: seeds 9000 to 9007 of the capillary model (which no panel and no report of section 8
  uses, and which the capillary specification is asked to keep out of its own reports, panels and
  checks: 12), one field at the fovea each, held against the medians of the real pictures of the fit
  part. They show network and instrument together. The scene of a fit eye is `dataset.scene_of(eye,
  "fovea", preset, ...)` (1.1): the chain from the grown eye to the scene exists once, in package 10.
- **Real layouts** (the forms experiment's way; `octa/forms/code/layouts.py` and `forms.py` are the
  reference): the vessels of a real picture laid out as a network, from its hand tracing where one exists
  (the Edinburgh regions) or by a tracer of the picture, with a lumen from the width of each ridge, and
  rendered through the chain; each rendering is held against the real picture it was drawn on. They show
  the instrument on a real structure, with known faults: a tracer's layout reads the CV 0.04 to 0.1 low
  and renders ridges 0.55 um narrower than the true layout; a constant moves by a factor of 1.35 per um
  of the lumen given to a traced line; wide vessels as pieces of one lumen have too sharp an edge.
  A layout of a restricted picture is restricted (4.4). Two things of a layout are prescribed, because
  the forms experiment left them open and its check found that they decide answers:
  - *The lumen of a thin line.* A stretch whose ridge is wider than the typical ridge of its picture
    gets the lumen that the model gives that excess, by a curve from ridge width to lumen that the
    model itself makes (straight vessels of known lumen, rendered and read). **That curve is made once
    for a preset, with K0, before the fit, and is the same for every candidate**: made under each
    candidate's own forms it would hand every candidate other lumens, and 1 um of that lumen moves the
    brightness of ridges by 0.025, twice what parts the two rules of the looks.
  - *A wide vessel is a stroke*: pieces whose lumen follows the width of the vessel along its course,
    read from the wide mask of the picture, not pieces of one lumen for the whole vessel. The forms fit
    laid a wide vessel out with one lumen; a hand's strokes of changing width made its edge 1.6 to 2.0
    um softer on four fit scans (the fit's number, not made again by its check), and the grain along a
    wide vessel is a statistic of the cost. The planted truths of rule 5 say what the grain of such a
    stroke returns.

Steps, in this order; a later step leaves earlier numbers alone, except where the table says "again":

| Step | Numbers | Statistic matched | How |
|---|---|---|---|
| 0 | none: the real numbers | every statistic of sections 3 and 8 that this text quotes for `angiovue_3mm` from all 39 scans and from all 55 regions, measured again on the fit part of the training folder and on regions 1 to 30. And the table **"real statistics by part"**: the four statistics of the cost of step 2, the grain of wide vessels first, read on all 30 scans of the training folder (a reading of real pictures; no layout is made and nothing is rendered) and given for the fit part and for the check part with their SDs and the standard error of their difference. By the forms experiment's rows of the real pictures (ROSE-1, means over parts only; made again for this text) the grain is 0.103 (SD 0.025) over all 30, 0.104 (SD 0.027) on the 25 scans of the fit part and 0.098 (SD 0.011) on the five of the check part, a difference of 0.006 with a standard error of 0.007, where the Weibull forms rendered 0.093 and the log-normal forms 0.114 to 0.121 on the forms experiment's check layouts; ridges over V 0.546 and 0.571, the judge's beading 0.176 and 0.172, V over W 0.957 and 0.943. (The forms experiment's own halves had 0.097 and 0.116, and that turned the order of the laws between them; the parts that this text first named had 0.107 and 0.096.) The same table is made for every preset | reading only; needs no network. The tables of section 8 are then written again from it. Rule 8 reads the table before a law is chosen |
| 1 | none. `smooth_px` and the beam stay | reported: the width at half height of capillary ridges and the 10 to 90 % edge of wide vessels, with B1 to B3 of the bench beside them (the smoothing moves all three) | - . The edge of wide vessels is in no cost (D11) |
| 2 | **the look, jointly** (below): `speckle_cv`, `speckle_depth_um` and `looks_max` under each of four forms; `display.white` (or nothing, where the white is per picture) solved after each rendering; in the second declared variant also `overlap_b` | capillary ridges over V; the judge's beading of capillary ridges; the grain of wide vessels; V over W | the procedure below |
| 3 | `SlabRule.gain` of the deep and of the combined slab | brightness of capillary ridges of the deep and of the combined slab over that of the superficial slab of the same scan | closed form after one rendering of the fit eyes. Reported as a check, not fitted on: the grey level of the combined picture where one slab is the brighter (A3: 3.9) |
| 4 | `display.local_background`, `row_offset_removal`, `black` | share of black pixels of the picture and gap beside a ridge; plateau of wide vessels against their width (3.11); share of the variance in whole rows; 5th percentile of grey | grid; then `white` of step 2 again. B5 of the bench is reported beside it (the local background of `plex_3mm` narrows wide vessels in that reading) |
| 5 | the numbers of each noise zone | on vessel-free tissue of real pictures (3.9): the core of the pit and the slope inside the avascular zone from 0.7 of its radius, in the superficial and in the deep picture: mean, SD and share of black pixels of each, skewness, autocorrelation at 1 px along rows and columns. Reported and not in the cost: the same between the lines of the ring (25 um and more from every line), and the share of black pixels of the whole picture | least squares in real SDs from the start values. If core and slope cannot be met together: the saturating law of K, then `scale_per_um` (3.9) |
| 6 | `tail_weight`; as a candidate beside it `tail_by_calibre_um`; `removal_residue` | copy of wide superficial vessels in the deep slab, grey level on them and beside them, by class of calibre (under 25, 25 to 40, above 40 um), and correlation of the two slabs outside the zone: without removal (Edmond) for the weight, with removal for the residue | one number each, by bisection; the weight by calibre enters only if it is nearer in every class on the check part |
| 7 | `motion` | first, with events and strips off, `raise_share` and `raise_mean` on the share of the variance in whole rows and on the bright lines that the detector finds from the raises alone; then `event_rate`, the shares and `strip_rate` on the line events per picture along rows and along columns, by kind, beyond those; from at least 200 nominal acquisitions | the raises by a search of two numbers; the rates by iteration (render, count, scale each rate by real over found), because the detector finds a share of what is planted that differs by kind and device (3.5) |

The display (steps 2 and 4) is fitted before the noise (step 5): the noise numbers are levels in units of
V behind a display. Steps 3 to 7 render the fit eyes; step 2 renders both kinds.

**The joint fit of the look (step 2): the procedure.** It is the only way by which a preset moves from
one form of 3.15 to another, and it is written so that it can be run for one preset at a time.

1. *Candidates, declared here.* K0: the preset as it stands, nothing free: the yardstick. K1:
   `lognormal` with `plus_one`, which are the forms that every preset holds, with the free numbers
   fitted again; K2: `lognormal` with `at_least_one`; K3: `weibull` with `plus_one`; K4: `weibull` with
   `at_least_one`. Each has the same free numbers, so that no form wins by its freedom. No candidate is
   added after a check part has been read.
2. *Free.* `speckle_cv` (0.15 to 0.90), `speckle_depth_um` (0 to 22 um), `looks_max` (6, 8, 10, 12, 16).
   *Held.* `overlap_b` at the preset's value (D5); `smooth_px` and the beam at the preset's;
   `speckle_pairs` and `speckle_corr` at the preset's (the CV of a Weibull candidate of a four-repeat
   preset is therefore conditional on its P of 3, which stands for six pairs that the device may not
   use: 3.7; the report says so beside the number); the floor, the tails and the motion of the preset;
   the lumens of the layouts (the curve made with K0, above); the white is solved after every rendering
   on the plateau V at its real grey level and is not fitted first. *A second variant, declared with
   the first:* the same with `overlap_b` free (0.08 to 1.2: the first fit's interval for the Triton
   ended at the edge of a box that ended at 0.80). It is reported beside the first; what it returns may
   be entered only as its whole set, under the same check, and the evidence of such a constant says
   that it is not the published one and with which count of looks it was fitted. The two variants make
   eight candidates beside K0.
3. *Pictures.* The real layouts of the fit part of the preset's set, three seeds a layout at the least
   (the seed is part of the error: one seed understates the noise of every statistic of continuity);
   the seeds of a layout are made from the identifier of its picture, so that no two pictures share a
   noise field. The minimum is searched on the grid of `looks_max`, with a bounded search of the other
   free numbers at each of its values. A response surface may stand in for renderings while the minimum
   is searched and in the bootstrap of an interval; the fitted point itself is rendered, and its
   numbers are those of the renderings.
4. *Cost.* The sum over the four statistics of step 2 of the squared mean miss (rendered less real of the
   same picture) in SDs between the real pictures of the fit part; no weights. For `angiovue_3mm` the
   Edinburgh regions 1 to 30 are in the cost with the statistics that a region has (the measures read a
   region as a small picture without a zone and without wide vessels, so it has no plateau V and no
   grain of wide vessels): the judge's beading, and the capillary ridges over the W of the region, in
   SDs between the regions; the two sums are added. *Kept out of the cost, to test with:* the width of
   ridges, the edge of wide vessels, the dimmest tenth of the ridges, the beading along strands and the
   measures at equal length of line (8.8). **The cost decides whether a candidate enters and is nothing
   else**: it is never printed as a measure of how real a preset is, and no report sums it over presets
   or sets (section 8: no composite score). Before a miss in the brightness of ridges is read as a wrong
   constant, the report says which ridges its measure takes, and the measure is held against a planted
   picture with dim lines beside bright ones (two measures had opposite signs on the same twelve eyes;
   T-F2).
5. *Planted truths first.* Before a real picture is fitted: each of the four forms is planted at two
   points on layouts of the fit part (a rendering with a seed of its own stands in for the real picture),
   in one of them with a smoothing that is not the held one, and fitted by all four. The report says
   what comes back and what does not: which form is told from which, each free number with its interval
   and its bias, and what the grain of a wide vessel laid out as a stroke returns. A number whose
   interval on real pictures is its box or ends at an edge of it, or that a planted truth does not
   return, is "not decided". **Nothing is frozen beside a value that it was not fitted with**: the fit
   of that candidate is run again with the undecided number held at the preset's value, and again if
   that leaves another number undecided; the frozen numbers of a candidate are those of its last fit,
   and the report keeps the earlier ones as what was tried. (In the first fit `looks_max` and
   `speckle_depth_um` were exactly such numbers: their intervals were their boxes, and a planted 8 and
   8 um came back as 10 to 13 and 1 to 14 um.) A candidate that is left with no decided number has the
   preset's numbers under its own forms: K1 is then K0, and K2 to K4 are presets switched by hand, which
   are not held against the check part (3.15).
6. *Freeze.* The numbers of the candidates are written into the report with its digest, together with
   the search of the row files (above) and the table of step 0. Only then:
7. *The check*, once, on the check part of the table: K0 and the frozen candidates rendered on its
   layouts with the same seeds; the cost (for A3 over the four statistics of the scans: no region is
   left to check on) and every statistic kept out, with a bootstrap over pictures and seeds (2,000
   draws). The one check renders the layouts three ways, declared here: as built, with every thin lumen
   1 um smaller, and with every thin lumen 1 um larger (in the first fit "the regions lean to I1" did
   not survive 1 um more of lumen, and planted truths cannot see this, because they share the lumens
   of their layout).
8. *What may enter.* A candidate takes the place of the preset only if all of these hold: (a) on the
   check part, on its layouts as built, its cost is below that of K0 in at least 90 % of the draws; (a') **equal freedom**: a
   candidate whose law or whose rule of the looks is not the preset's (K2, K3, K4) is also below K1 in
   at least 90 % of the draws, and K4, which changes both, also below K2 and below K3, which differ from
   it in one form each: against K0, which has nothing free, a gain may be the fitting and not the form
   (the first fit chose a law between forms of unequal freedom); (b) in no statistic kept out it lies
   farther from the real pictures than K0 by more than one SD between real pictures; (c) **networks
   before presets**: rendered on the fit eyes of the capillary model with the candidate's numbers, the
   judge's beading, the beading along strands and the measures at equal length of line (closed share,
   free ends, share of the largest piece) are not farther from the real pictures than under K0 by more
   than one SD each; (d) no number of it is a point value at an edge of its box, or outside what raw
   data allow for the estimator once the bias that its planted truths showed is carried (for the PLEX
   Elite K0 has no fit behind it and cost 39.1 on the six check scans of the first fit, so that nearly
   any candidate passes (a) there). Two forms have a condition of their own:
   - **The law of a look** is chosen by this check only if the table of step 0 shows the real grain of
     wide vessels of the fit part and of the check part within two standard errors of their
     difference, and only if the candidate passes (a) and (a') also with the real grain of the check
     part set to the mean of all scans of the development part: with five scans two standard errors
     are a wide gate (0.006 for a standard error of 0.007 by the rows of the forms experiment, where
     the two laws render 0.02 to 0.03 apart), and the grain is the statistic that turned the order of
     the laws between the halves of the first fit. If either fails, the law is "not decided", and only
     a candidate with the preset's law may enter.
   - **A rule of the looks** other than the preset's enters only if the candidate passes (a) and (a')
     on all three layouts of rule 7; otherwise the count of looks is "not decided", and only a
     candidate with the preset's rule may enter.

   Where the form is not decided, K1 enters if it passes (a) to (d). Where two candidates pass every
   condition, the one whose forms are nearer the preset's enters (K1 before K2 and K3, these before K4),
   unless the other is below it on the check part in at least 90 % of the draws: a difference that is
   not tested chooses no form. Where none passes, the preset stays, and that is the result. Eight
   candidates are held against one small part; were they independent and none better than K0, one of
   them would pass (a) by chance in about half of such checks (1 - 0.9^8 = 0.57), which is what (a'),
   (b), (c) and (d) stand beside it for, and the report gives the number of candidates that were held
   against the part beside every verdict. The numbers of a form that passes all but (c) are written
   into `EVIDENCE` as what real layouts ask for and what today's networks cannot carry; they do not
   render data sets.
9. *What a passed fit changes*: the forms and the free numbers of the candidate, as one set; then steps
   3 to 7 are run again under it (the unit V has moved), and the calibration of 6.7 and the list of 6.9
   are read again, because every one of them is a property of the pictures. **The set that enters is
   the set that was checked**: after steps 3 to 7 the four statistics of step 2 and those kept out are
   measured again on the fit part, with the display, the noise and the tails as they now are, and if
   one of them has moved by more than 0.5 SD between real pictures from what the frozen candidate had
   there, the preset is not entered (the check part can be read only once, so it cannot be asked
   again; the report then says which later step moved the look).

For the PLEX Elite the same procedure is the first fit that it gets (4.6): its start values have no fit
behind them, and the continuity check asks that it be left as it is until its CV and its constant have
been fitted on AROMA. Its yardstick is a weak one: on the six check scans of the first fit the preset
as it stands cost 39.1 by that fit's cost, more than every fitted form (4.6), so condition (d) of rule 8
is what keeps a number at the edge of its box from entering there. For the 6 mm presets the procedure
runs on tracer layouts of their own sets.

Two rules for every fit.

- A number of the instrument is fitted only on a statistic that the instrument decides: widths, edges,
  grain, ridge brightness, the noise of vessel-free tissue, rows, lines, copies. **Vessel density, skeleton
  length, median grey, distance to the nearest vessel, the area of the zone, the floor between the lines
  of the ring and every measure of continuity are never fitted on**: they depend on network and
  instrument together (measuring judge: they move by 3 to 20 real SDs with the instrument and by 0.4 to 2
  with the capillary design), they are the targets of the pair (section 8), and an instrument fitted on
  them would hide what the network gets wrong. (Ridge brightness over V is the instrument's as long as
  the lumens are the network's and are not fitted with it.) **The beading of capillary ridges is the
  instrument's only on a real layout**: a real layout carries most of its beading without any speckle
  (58 % on regions and 85 % on Triton scans by the forms experiment's first stage), and a network is
  thought to have less of it (a hypothesis as to the cause: what a network's rendering keeps of its
  beading with the speckle off has not been measured, 3.7; 8.6, item 19); that is why step 2 fits on
  real layouts and guards on networks.
- The same code reads real and rendered pictures, with the same field mask.

### 4.4 Restricted pictures: nothing but numbers

- No array, histogram, profile, texture or patch of a real picture is in the code, in a preset, in a test or
  in a fit report. A fit report holds statistics of a set (median, quartiles, count), never one entry per
  picture (the export designer's working files held three histograms for every real picture, 117 of them of
  ROSE-1: not to be repeated).
- Numbers measured on ROSE-1 that the presets and labels hold or will hold: for A3 `smooth_px`,
  `speckle_cv`, `speckle_corr`, `looks_max`, `white`, `levels`, the fourteen noise numbers,
  `removal_residue`, the gains of the deep and of the combined slab, the motion rates, `display_gain_sd`;
  for the labels the cut, levels and ring of the ROSE-1 policies (section 6). Each carries in `EVIDENCE`
  or in `labels.POLICY_EVIDENCE` the words "ROSE-1 (Ma et al. 2021, doi:10.5281/zenodo.12775880)", the
  part of the set ("training folder") and the count of pictures. Publishing them is within the terms of
  the data set (numbers, with a citation).
- The package never downloads ROSE. `vnv/octa_fit.py` and `vnv/octa_report.py` read real exports from
  `~/.cache/vivarium_eye_vessels` or `VEV_DATA_DIR`, with an image library only, and execute nothing found
  there; tests that need a set are skipped where it is absent.
- A sheet that shows a real picture is written only where the user names a directory, and the code refuses
  a directory inside the repository or the package.
- UT-FSOCTA: no picture of it was read for this specification. The export designer fitted the noise of A3 on
  ROSE-1 and UT-FSOCTA together, so those fourteen start values rest on both; when step 5 is repeated it
  uses the ROSE-1 training folder alone.
- OCTAGON is CC BY-NC 4.0 and AROMA CC BY 4.0. The Triton presets hold numbers fitted on OCTAGON.
- The raw volume (Jie et al., figshare 2026, doi:10.6084/m9.figshare.30334420.v1; preprint bioRxiv 2026,
  doi:10.64898/2026.09.30.755749): its record states no licence. Numbers measured on it are quoted with
  this citation, in `EVIDENCE` under the kind R; no series of values, no array, no picture and no file
  derived from it is in the repository, the package, a data set or a figure. No number of a preset is a
  number of that volume.
- Layouts of real pictures (4.3) are derived from the pictures: a layout of a ROSE-1 scan is restricted
  as the scan is, lives in the cache directory beside it and nowhere else, and no fit report holds one.

### 4.5 Another device

`preset(name, **changes)` or a new entry of `PRESETS`. The law (3.2 to 3.4), the flow response and the tail
weight are carried; pattern and slab rule come from the maker's documents; steps 1, 2, 4, 5 and 7 need real
exports of the device. A preset without them takes the numbers of the nearest device (two volumes and two
repeats: A3; one volume and four repeats: T3) and says "carried from ..." in `EVIDENCE`. Because the noise
is given per zone and not per slab of the software, a device with other slabs needs no new noise (the
reason the engineering judge gave for the thin volume's form).

### 4.6 The evidence of each preset as it now stands (new in version 3)

No number of a preset has changed against version 2, and none is fitted. What is known of each:

| Preset | What its numbers are | What has run with them | What the experiments since version 2 say | Not run |
|---|---|---|---|---|
| `angiovue_3mm` | beam and overlap constant published (Su 2016); pattern published; speckle 0.45 with 8 looks seen: start values of A2 and A4 under the log-normal law and `plus_one`; 23 numbers rest on statistics of all 39 ROSE-1 scans (4.3); noise also on UT-FSOCTA | the final chain as scripts (A2, A4 to A7); **the built core**: the first check on the synthetic network (ridges 0.4544 V, beading 0.1681, grain 0.1126, ridges 18.26 um and wide vessels 63.58 um wide; means of four seeds) and on three cached networks; the bench B1 to B5 and B8 (8.2) | On real layouts the preset as it stands costs 10.9 on the check parts by the forms fit's cost; the six fitted Weibull forms with D17 or I1 cost 9.3 to 17.7 there (the two of the variant that was proposed 12.8 and 14.8), the form that follows the light 6.3, and the log-normal fits with a constant of 0.15 to 0.16 the least, 5.5 to 6.0. Nothing of it is entered (forms check: no number of the preset changes on that fit; constant and lumen of a traced line cannot be told apart). With 0.32 the ridges of the check regions are 0.9 to 1.35 um too narrow. On networks of the capillary model's third round (four eyes, one seed; the round 2 renderer's first version, which has this preset's law, looks and constants): ridges over V 0.556 for a real 0.550, grain 0.109 for 0.103, judge's beading 0.156 for 0.176 (-2.9 SD), and at equal length of line the bed far too closed (closed share 0.39 for 0.08); how much of that is the network's and how much the chain's is not separated by any checked experiment (8.8) | noise, tails and motion in the package; labels; the spread V1; any fit on the development parts |
| `angiovue_6mm_hd` | overlap constant by Su's line (0.4145); 12 looks seen; four numbers carried from A3's all-39 statistics; Edmond for noise and tail | one 6 mm network with real surfaces, two settings (A4) | nothing new | everything else |
| `triton_3mm` | speckle 0.30 and constant 0.50: start values of A4; slabs cut as AngioVue's, against the published offsets (D16); white per picture; motion start values that give too many bright lines (3.5) | two eyes, four pairs of speckle and constant (A4); the built core (display, JPEG, the white per picture) | The fit on tracer layouts returns the preset's own CV (0.30 [0.23, 0.36] with a constant of 0.59 and 6 um along depth; 0.28 [0.20, 0.35] with 0.48 and 9 um); with two known biases toward low values the pictures allow 0.30 to about 0.45. On the 12 check eyes the preset costs 5.8 (2.12 without the edge of wide vessels). What every form misses alike there: ridges 1.3 to 1.6 um too narrow at the preset's smoothing and 3 to 6 too many free ends per mm, which goes with the lumen given to a traced line. On networks (four eyes): judge's beading 0.138 for 0.159 (-2.7 SD), closed share at equal length 0.38 for 0.14 | motion in the final chain; labels; JPEG against real files |
| `triton_6mm` | as T3 at Su's constant for its pitch (0.51575) | one network (A4) | nothing new | everything else |
| `plex_3mm` | **a preset without fitted numbers**: speckle 0.30, constant 0.55 and a local background of 0.35 x 60 um are start values of E6 and A4; noise from the export designer's variant; Zeiss slab rule on a `z_rpe` whose place in the layer model is assumed | two eyes (A4); the built core (local background, row offsets) | On tracer layouts of six fit scans the constant runs to the lower edge of its box under every form, in six eyes of six (the rendered ridges are too dim even at constants of 0.21 to 0.35, where the preset has 0.55), and the fitted CVs (0.15 to 0.23) lie under what raw data allow for the estimator (0.41 to 0.46). On the six check scans the preset as it stands costs 39.1 by the fit's cost and the fitted forms 3.1 to 19.7: of all labels the preset is the farthest from real pictures of its device. No entry all the same (forms check: the reasons for numbers outside both ranges are hypotheses, one depth for every line of a slab with three beds among them, and were not tested; six scans, one seed). The continuity patch at its start values made 10 of 17 superficial quantities worse on an unseen eye, where the renderer with these numbers was near in the brightness of the lines, the amount of line, the beading and the tracer's drawing (continuity check: leave it as it is until it is fitted on AROMA) | row offsets against real pictures; motion; labels; `visible` under the local background (R11) |
| `plex_6mm` | as P3 at 6 mm, two repeats (assumed), no local background; residue carried from P3 and too small (3.9) | one network (A4) | nothing new | everything else |

### 4.7 What a preset must not claim (new in version 3)

The lines of the forms fit, in the wording of its check where the check narrowed them, and four of this
text. `EVIDENCE` of a preset must not say more than this allows, the README of a data set repeats what
applies to its presets (7.4), and T-P7 holds the first. The lines are data of the package, not only a
table of this text: `presets.NOT_CLAIMED` holds each line with the presets it holds for (package C), the
README prints from it and T-P7 reads it.

| A preset must not claim | Holds for | Source |
|---|---|---|
| that pictures chose its count of looks | all | forms check, line 11: stands |
| that `looks_max`, `speckle_depth_um` or the weight of the tail were fitted on pictures | all | line 12: stands (the intervals of the fits are their boxes; the deep slab was rendered by nobody) |
| that `smooth_px` is pinned by the edge of wide vessels, or by the width of ridges on a tracer's layout (0.55 um narrower than on the true layout when a rendering is traced; 1.3 um narrower than on a hand layout of the same real region) | all | line 13, narrower wording |
| that its overlap constant is a constant of the device to better than a factor of 2: it moves by a factor of 1.3 to 1.7 per um of the lumen given to a traced capillary, and with the kind of layout by a factor that is 2 at most and, on planted truths, none | all; for A3 the constant is a published number, which is another thing than a number that these pictures support | line 14, narrower wording; line 3 |
| that its CV was fitted free of the smoothing (0.1 to 0.25 of CV hangs on what the soft edge is taken for), of the constant or of the correlation along depth that it was fitted with | all | line 15: stands, with the check's addition |
| that it gives the continuity of a real bed. On a tracer's layout every form is too open on the Triton (3 to 6 too many free ends per mm; closed share 0.03 to 0.05 for 0.064), and that excess goes with the lumen given to a traced line (with 1 um more it falls from 3.1 to 4.5 per mm to 0.2 to 2.2; four eyes, one seed); on networks every form is too closed | all | line 16: stands; forms check 3.5 |
| that "as beaded as real" is one thing: on the same check eyes the judge's beading is met (-0.7 to +0.1 SD), the beading along strands is +3.3 to +3.6 SD and a third measure +0.4 to +0.8 SD | all | line 17: stands, more strongly |
| that the grain of wide vessels is known to 0.02 (ROSE-1 training folder: 0.097 on the 20 scans of the forms experiment's fit list, 0.116 on the 10 of its check list; 0.104 and 0.098 on the fit part and the check part of 4.3); it is this that turned the order of the two laws between the halves of the forms experiment | A3, A6 | line 18: stands |
| that `scale_per_um` is physics, or that a mask or a black point would do its work in the family of 3.9 | all | line 10, narrower wording for the Triton (3.9) |
| that its law of a look is what its device does: every preset holds the log-normal form, with which its numbers were set; the raw volume of one research system shows the Weibull form | all | D4; raw volume check |
| that it is fitted: every number is published, derived, assumed or a start value, and says which | all | 4.6 |
| that the ROSE-1 test folder is unseen by a method trained on its pictures | A3, and A6, T3, T6 for the numbers they carry | D18 |
| that its slabs are the device's published ones | T3, T6 (D16) | version 2 |
| any number as supported by a fit on real pictures | P3, P6 | forms check, line 6 |

## 5. Randomisation

### 5.1 The settings of an acquisition

    @dataclass(frozen=True)
    class Acquisition:
        signal: float = 0.0          # log10 of the reflectance of the scan relative to the median scan
        display_gain: float = 1.0    # factor before the display curve
        black_shift: float = 0.0     # added to display.black, units of V
        speckle: float = 1.0         # factor on speckle_cv
        background: float = 1.0      # factor on the static noise
        defocus_um: float = 0.0      # added in quadrature to the beam
        tilt: float = 0.0            # loss of reflectance from one edge to the other, log10
        tilt_angle: float = 0.0      # radians
        vignette: float = 0.0        # loss of reflectance in the corners, log10
        floaters: int = 0            # shadows of opacities
        blinks: int = 0              # bands of B-scans without signal
        motion: float = 1.0          # factor on the rates of events and strips and on their offsets
        tails: float = 1.0           # factor on tail_weight
        processing: float = 1.0      # factor on row-offset removal and local background

`QUIET` = `Acquisition(speckle=0, background=0, motion=0, tails=0, processing=0)`. As built, both
are the randomiser's (`randomise.py`; `acquire.py` gives them on), and the record checks its values
(5.3).

### 5.2 Reflectance (export)

With u, v the place of an A-scan in the field from -1 to 1, and Lr the log10 of the reflectance there:

    Lr = signal - vignette x clip((u^2 + v^2) / 2, 0, 1)^2
                - tilt x clip((u cos a + v sin a + 1) / 2, 0, 1)
                + least over the floaters of -depth x exp(-((p / length)^2 + (q / width)^2) / 2)

where p, q are u, v turned by the angle of the floater about its centre; each floater has a centre uniform
in (-0.9, 0.9)^2, a length uniform in (0.1, 0.6), a width in (0.04, 0.2), an angle in (0, pi) and a depth in
(0.15, 0.7), from its own stream. Sizes and shapes are assumed (export).

Lr acts twice. The static noise is multiplied by g = max(0.55, 1 + 2.164 Lr) (3.9). The flow F and the
tail T of every volume are multiplied, before the merge, by

    clip((Lr + 1) / 0.5, 0, 1) x 10^(`flow_coupling` x (Lr - signal))

The first factor: flow is lost where the reflectance falls to the mask level, a decade below the median
scan (export; assumed). The second: with a difference algorithm (PLEX Elite) the flow signal follows the
local reflectance, but not the level of the whole scan, which the device's display evens out. This last
point is new and untested; it answers the engineering judge's finding that the export prototype's PLEX
pictures vary six times too much in brightness (median grey 122 with an SD of 32 against 43 with an SD of
5 in 137 real pictures), because there the signal strength of the scan scaled the whole picture.

Not met: a scan of low signal strength should lose capillaries (published: 0.4 to 0.5 % of vessel density
per unit of the signal strength index). Here, as in both prototypes, a lower `signal` lowers the noise
alone. Target T-S of section 8.

### 5.3 `draw(preset, seed, amount, population, only, params)`

Returns an `Acquisition`; the preset is not touched, so one scene serves every acquisition of an eye
(export). One generator, `default_rng(SeedSequence([seed, STREAMS["randomise"]]))`. **All variates are
drawn first, in the order of the table, each by one call that takes a fixed number of values from the
generator** (uniform or standard normal; a Poisson or gamma number is made from one uniform by the inverse
of its distribution function). Then they are used. `amount` enters every setting in one of three ways, and
the table says which: a rate is applied as `u < rate x amount`; a size that is added is `amount x size`; a
factor is `factor^amount`. So a seed is the same scan at every `amount` and in both populations, only
weaker or with fewer of its artifacts, an artifact that a seed has at `amount` 0.5 it has at 1, and
`amount` 0 is the nominal scan (the export prototype promises this and breaks it for 32 and 39 of 200
seeds, because its Poisson and gamma calls take a varying number of values).

| Setting | Drawn as | How `amount` enters | Source |
|---|---|---|---|
| `signal` | normal, SD 0.10, cut at -0.35 and +0.20 | times `amount` | Gao 2016: signal strength 900 to 1220 round 1067 |
| `display_gain` | log-normal, SD of the logarithm `display_gain_sd` of the preset: 0.034 (A3, A6), 0 (T3, T6: the white is per picture, 3.11), 0.063 (P3, P6) | to the power `amount` | F (export designer): plateau of wide vessels between pictures of one device, SD of the logarithm 0.034 (ROSE-1, all 39 scans), 0.063 (AROMA), 0.013 (OCTAGON) |
| `speckle` | log-normal, SD of the logarithm 0.10 | to the power `amount` | F (export designer): grain of wide vessels between pictures, 0.075 (ROSE-1) to 0.136 (AROMA) |
| `background` | log-normal, SD of the logarithm 0.15 | to the power `amount` | A, new, untested: the engineering judge found zone level and share of black pixels to vary too little on Triton (0.55 and 0.60 of the real SD) |
| `black_shift` | normal, SD 0.01 V | times `amount` | A, new, untested: the same finding |
| `defocus_um` | with the rate of the population: uniform 3 to 10 um, one in six uniform 10 to 20 um | the rate | rates below; size assumed (export) |
| `tilt`, `tilt_angle` | with the rate: uniform 0.05 to 0.30; angle uniform | the rate | rates below; size assumed |
| `vignette` | fields above 4 mm only: with probability 0.3 uniform 0 to 0.2 | the rate | A |
| `floaters` | Poisson with mean -ln(1 - rate x `amount`) | in the mean | rates below; shapes assumed |
| `blinks` | 1 with probability 0.099 | the rate | Abu-Yaghi 2022: blink artifact in 9.9 % of scans |
| `motion` | gamma with shape 1.5 and mean 1 | times `amount` | F (export designer): counts of bright lines in OCTAGON are over-dispersed (mean 0.56, variance 0.91 at 6 mm) |
| `tails` | 1 + (normal with SD 0.11), not below 0 | the deviation from 1 times `amount` | F (export designer): Edmond, 80 pairs, quartiles 0.52 and 0.66 round 0.61 |
| `processing` | 1 | - | not varied |

**The speckle setting does not move the plateau.** The picture is in units of V of its own acquisition:
it is divided by `plateau_gain(preset, speckle)` (3.7, 3.11), so that a scan with more speckle has grainier
vessels and the same plateau. In version 1 the plateau gain came from the preset alone, and a setting that
the export design had made for a speckle of mean 1 moved the brightness of wide vessels behind a fixed
white: an SD of the logarithm of 0.045 from this setting alone and 0.067 with `display_gain`, against the
real 0.034, 0.013 and 0.063 that the table quotes (the attack's fault 10; arithmetic checked: the plateau
gain of 8 looks is 1.60, 1.74, 1.92 at speckle 0.82, 1, 1.22 x 0.45).

Rates of scans with the artifact: `population="healthy"` defocus 0.022, tilt 0.039, floaters 0.039 (Abu-Yaghi
2022, Table 1: 181 healthy eyes, Triton 4.5 mm); `population="clinic"`, fields up to 4 mm: 0.190, 0.073,
0.153; above 4 mm: 0.271, 0.368, 0.326 (grades above 0 in AROMA: 137 scans of 3 mm, 144 of 6 mm, patients
and controls). The default is "healthy". `amount` lies in 0 to 1 (else `ValueError`); 0 gives `Acquisition()`
with `motion` 0. `only` keeps the named settings and leaves the others at their nominal value; a name that
`Acquisition` does not have raises.

What is varied beyond the export prototype: the level of the background and the black level (both
untested). What is repaired: the order of the draws; events in both volumes and strips (3.5), where the
prototype drew none along columns in 180 pictures; the brightness of PLEX scans (5.2); the plateau under
the speckle setting. The fixation offset and the side of the eye are drawn by the data set command, not
here (section 7): they belong to the scene.

Target for the spread, V1 (engineering judge's method, with the eyes counted as the real pictures are):
one randomised acquisition at `amount` 1 of each of at least 30 eyes of the capillary model (the report
eyes; as many as there are real pictures of the device where that is fewer); the SD of each of nine
statistics over the rendered pictures divided by the SD over the real pictures of the device lies between
0.67 and 1.5: median grey, 99th percentile, mean grey and share of black pixels in the core of the zone,
sharpness (gradient over contrast), share of the power beyond 0.25 cycles per pixel, banding of rows, line
events per picture along rows and along columns. Version 1 asked for 60 acquisitions on "at least four
eyes"; the real SD of most of the nine holds what differs between eyes, and four eyes estimate that with
three degrees of freedom (a 95 % range of 0.27 to 1.77 for a ratio of SDs), so the target would have
passed or failed by the draw of the eyes (with a true ratio of 1 it lies in 0.67 to 1.5 in 63 % of
the trials). With 30 eyes and 36 to 109 real pictures it does so in 97 to 99 % of the trials. The export
prototype was about right in seven of the nine on A3 and in two of the first seven on T3 and on P3
(engineering judge). Nothing of this was run in this chain.

**As built** (work package 3; `tests/test_octa_randomise.py`). `draw` has a sixth argument, `params`: the
numbers of the table above are `randomise.PARAMS` (21 rates, spreads and ranges; the spread of the display
gain is `display_gain_sd` of the preset), `parameters(params)` gives them with others in their place and
refuses unknown names, and `randomise.EVIDENCE` says where each comes from, in the form of the evidence
of the presets. The table is drawn by twelve calls for 17 numbers, in its order (`signal`, `display_gain`,
`speckle`, `background`, `black_shift`: one normal number each; `defocus_um` and `tilt` three uniform
numbers each; `vignette` two; `floaters`, `blinks`, `motion` one uniform each; `tails` one normal); a new
draw goes to the end. What is drawn depends on the seed alone, not on the preset: the normal number of the
display gain is drawn for Triton too. Where version 2 was silent the built code decided:

- one defocus in six is a strong one **by a uniform number of its own** (the three numbers of the defocus
  say whether there is one, whether it is strong, and where in its range it lies); the export prototype
  took the first number for both, so that a seed whose healthy scan has a weak defocus had a strong one
  at the rates of the clinic;
- the sizes of defocus, tilt and vignette are not multiplied by `amount`, only their rates (the table
  says "the rate");
- `tilt_angle` is 0 where a scan has no tilt, so that `amount` 0 gives `Acquisition()` with `motion` 0;
  keeping `tilt` in `only` keeps `tilt_angle` with it;
- `only` leaves `motion` at its nominal 1 where it is not named (the export prototype set 0);
- the count of floaters is read from the upper tail of the Poisson law, so that a scan has a floater
  exactly where u < rate x `amount`, the rule of every other rate;
- `Acquisition` checks kinds, finiteness, whole counts, and that no number is below 0 but `signal`,
  `black_shift` and `tilt_angle`; `draw` refuses what is no `Preset`, an unknown population and a
  negative `display_gain_sd`.

One scan is held as it is (`THE_SCAN_OF_THE_SEED` in the tests: seed 779 with `angiovue_6mm_hd` at the
rates of the clinic): a change of the order of the draws, of a stream number or of a rule makes every
scan of every seed another scan and moves it. The settings of a scan are drawn independently of each
other; in real scans artifacts come together (a patient who moves is also out of focus), and nothing
models that.

## 6. Labels

`labels(scene, shot, slabs, fine, policies)` returns a dictionary of arrays on the grid of the exported
picture and, with `fine=True`, each soft or boolean label also on the fine grid of the field (4 `a_scans` a
side, key `<name>_fine`). Everything comes from the network and from the record of the shot; nothing is
detected in the picture. `LABELS` holds, for each name, dtype, unit, definition and the slabs it exists
for; the data set writes it as `labels.json`. Module, grids and the geometry are the export prototype's;
slab membership by lumen is the thin volume's. Nothing of this section is built: `labels.py` is work
package 8.

**The principle (D21; new in version 3 as a rule, and what version 2 already did).** A label of a data
set is drawn from the truth of the simulation: from the geometry that was acquired (6.1 to 6.3) and, for
what a picture shows, from the value that the picture is expected to have at a place (6.4), which is a
function of the network, the scene and the settings of the scan and never of the noise that was drawn.
Four things follow.

- **Exact labels** (6.2) are geometry.
- **`visible`** (6.4) is the truth less what this scan cannot show.
- **A policy label** (6.5) is the truth, chosen and drawn as the graders of one public set choose and
  draw. Its rule may read the picture, that is the expected picture value, the noise level of the place
  and the mean and spread of the grey of the picture, **to choose among true vessels and to give a stroke
  its width; it never marks a pixel that no true vessel explains**. (Of these only the mean and the
  spread of the grey are numbers of the picture as it was drawn, noise included; a rule reads them only
  where its level is counted in SDs of the picture, as the graders' is: 6.5, T-L12.) A policy is data, a record of numbers
  and words, not code: its numbers and its form are replaced without a change of the code that draws
  (6.5), which is how the experiments that are planned (6.10) will change it.
- **A rule that reads the picture alone** (a grey cut, a tracer of ridges with a threshold) is a
  measuring instrument. It says what the graders of a real set mark, and it calibrates a policy against
  them (6.7). It is kept with the validation code (`vnv/octa_graders.py`, 6.8) and labels no data set.

Why (the grader check, on 30 trainings of labels read from the picture, the truth only taking marks
away): **a label that is a function of the picture is a filter, and a network taught it learns the
filter.** Measured: the marks of such a network on 30 real development pictures agree with the marks of
its rule at a Dice of 0.82 to 0.83 (ROSE-1 superficial) and 0.95 to 0.96 (Giarratano), and with the
graders at 0.68 and 0.86, where the rule itself has 0.66 and 0.87. On ROSE-1 superficial no label read
from the picture beats the label drawn from the network once a real number sets the threshold (D21). The
one label that marks what a grader marks and is drawn from the truth, the large-vessel label by lumen
(D22, 6.7), is the one that gained. Shown by this: labels by those rules of the picture do not close the
gap to a real label. Not shown: that a label which marks what a grader marks, drawn from the truth, would
not; the experiment that would show it is planned and has not run (6.10).

The sections: 6.1 to 6.4 and 6.6 as in version 2; 6.5 the policies as data; 6.7 the calibration of the
large-vessel label; 6.8 the measuring instruments; 6.9 what is read again when the renderer changes; 6.10
what stays a start value and what would settle it.

### 6.1 Geometry: how a label follows displaced B-scans

A label is first a map on the fine grid of the field (3.1: 4 `a_scans` a side, counted from the first fine
pixel of the field) in the coordinates of the eye. It is then taken through the scan, as the picture was:
fine row R belongs to the picture row floor(R / 4) and fine column C to the picture column floor(C / 4);
in volume 0 the map is read at the place shifted by the offset of the B-scan floor(R / 4) and by the
strips of row floor(R / 4) and column floor(C / 4), in volume 1 by the offset of the B-scan floor(C / 4)
and the same strips. Then:

- a soft label (a share between 0 and 1) of a device with two volumes is the mean of the two displaced
  maps;
- a line or a stroke is drawn in the geometry of volume 0 alone (lines do not average), and `doubling_um`
  says where the two volumes disagree (it is 0 inside a strip, which displaces both alike);
- reduction to the picture grid: the mean of each block of 4 x 4 fine pixels, bilinear resampling if
  `export_pixels` differs from `a_scans`; a boolean label is that mean at or above one half; a line is
  drawn on the picture grid directly (6.3).

The picture and a label are reduced differently on purpose, and both are centred on the A-scan: the
picture reads the beam-blurred signal at the centre of the A-scan (the mean of the four fine pixels
round it, 3.1); a soft label is the share of the whole pixel, the mean of its 16 fine pixels. Neither
is offset against the other (the export prototype's 1/8 pixel came from reading the third fine pixel).

Requirement (engineering judge's registration tool: correlation of the noise-free picture with a label at
shifts of -6 to 6 pixels, peak refined by a parabola): every label lies within 0.2 pixel of the picture, in
displaced B-scans as elsewhere. The export prototype reaches 0.14, the thin volume is 3.9 pixels off in
displaced rows and 0.5 off for every line.

### 6.2 Exact labels

| Name | Type | Definition |
|---|---|---|
| `lumen_<slab>` | float32, 0 to 1 | share of the pixel that lies over lumen in a cell of the slab: the largest `cover[k]` / 255 over the cells of the slab, the same occupancy and the same bounds as the picture (so a vessel is in the label of every slab its lumen reaches, and of no other) |
| `lumen_artery`, `lumen_vein`, `lumen_capillary` | float32 | the same for the segments of one `kind`, over all depths |
| `bed_<n>`, n = 0 to 4 | float32 | the same for the segments of one `bed` |
| `no_flow` | float32 | the same for the segments whose speed is exactly 0 |
| `calibre` | float32, um | lumen diameter of the widest vessel whose lumen covers the pixel centre; 0 outside every lumen |
| `centreline_<slab>` | float32, um | one-pixel lines along the axes of the vessels whose lumen reaches the slab; the value is the lumen diameter (the largest where lines meet), 0 elsewhere |
| `centreline_kind` | uint8 | 1, 2, 3 on the same lines (the widest vessel wins), 0 elsewhere |
| `zone_<slab>` | bool | the avascular zone of the slab: with free = `lumen_<slab>` below 0.25 on the fine grid, the part of free that stays connected to the foveal centre (`meta["anat"]["fovea"]`) when free is eroded by 15 um, grown back by 15 um inside free. All false when the fovea is not in the field |
| `zone_outline` | bool | the inside of the polygon `meta["avascular_zone"]["outline_mm"]` (the network's own label of the zone: the terminal ring); all false when the network gives none |

`lumen_<slab>` is geometry, not what the picture shows: the lower part of a wide vessel that lies in a
deeper slab is in the lumen label of that slab, although an A-scan does not see it there (3.7).
`visible_<slab>` and the policy labels follow the picture.

### 6.3 Lines

A centre line is drawn piece by piece. Both ends of a piece (at most 15 um, so at most two pixels) are
taken to the picture through the offset of the B-scan and the strips each falls in; the pixels are those
that hold the points of the straight line between them at steps of a quarter pixel (`raster.lines`,
built). When all pieces are drawn, the mask is thinned to lines one pixel wide with
`skimage.morphology.skeletonize(mask, method="lee")`; the values are kept on the pixels that remain. A
stroke of width w is the set of pixels whose centre lies within w / 2 of such a line before thinning
(`raster.strokes`, built).

**The thinning method (as built, and other than version 2).** Version 2 named `skeletonize` without a
method. Its default (Zhang's) is not a thinning of drawn lines: it removes pixels from the free end of a
line that runs along one diagonal (drawn at 45 degrees, 11 of 16 placements of a line lose half of the
line or more), and what it leaves depends on which diagonal. Lee's method keeps the ends. The measures
are another matter and keep the default: `label_measures` of `vnv/octa_measures.py` reads the skeleton
of a label of pixels, the public labels were measured with it, and their numbers stand with it (a stroke
of width w reads 0.93 to 0.985 w by area over that skeleton).

The **length** of a line label is counted as the engineering judge's `line_length_px` counts it: a step
between 4-neighbours is 1 pixel, a diagonal step sqrt(2); the length of a pixel label is that of its
skeleton; a stroke width is area over length. Public and rendered labels are measured by this one
function (`vnv/octa_measures.py`, built). The count is not the true length: a straight line at an angle
a to the grid counts cos a + (sqrt 2 - 1) sin a per unit of length, which is 8.2 % too much at 22.5
degrees and right along the axes and the diagonals; T-L5 allows for it. And where an **amount** of a line
label is fitted or compared (6.5, V4), it is the area that the harness scores, the lines grown by a pixel,
not a length that counts links between pixels: a broken line looks shorter by its links and not by its
area (grader check: lines 1.24 times the graders' by pixels where the fit, by length, had 1.03).

### 6.4 What a grader of the picture would draw

For slab S, on the fine grid of the field, in the acquired geometry, with the beam of the shot (defocus
included), from the two fine maps per slab and volume that the scene keeps (1.2):

    c_v,S   = largest s[k] over the cells of the slab that the A-scan sees (n[k] > 0, 3.7)
    n_v,S   = min(`looks_max`, sum of n[k] over those cells)                 the looks seen in the slab
    e_S     = mean over the volumes of c_v,S x looks_gain(c, n_v,S) / plateau gain of the acquisition,
              each volume read through its offsets and the strips, then smoothed with a Gaussian of
              4 `smooth_px` fine pixels (edges repeated)
    a_S     = the same for the cells above the top of the slab (slabs that do not begin at the ILM)
    theta_S = largest over the zones of (`offset` + `scale` Q(0.975^(1 / (psi K_Z)))) x g x background setting,
              not below (b + (white - b) / 255) / display_gain setting       (one grey level above black)
    ridge   = e_S at the nearest fine pixel of a centre line of the slab (the lines of `centreline_<slab>`,
              drawn on the fine grid in the acquired geometry, before thinning); tail = a_S at that same pixel
    seen    = gain_S x ridge >= theta_S;  in a slab with removal also ridge > rho x `tail_weight` x tails x tail
    visible_<slab> = seen and gain_S x e_S >= max(theta_S, 0.5 x gain_S x ridge)

e_S is the picture value that the flow of the slab is expected to have without noise, in units of V: the
noise-free signal times the gain of the largest of the looks that the A-scan sees there (c is the speckle
of the acquisition, `speckle_cv` x speckle setting; `looks_gain` of 3.7), before the flow gain gain_S of
the slab (3.9). theta_S is the level that the static noise of the slab stays below in 97.5 % of the draws
at that place, for the reflectance of this scan (the noise threshold of Gao 2016, as the export prototype
uses it, here per place instead of one number per slab); white is the white of the shot. A vessel is
drawn if its ridge is expected to stand above that level and, where the device removes projections, above
what removal compares it with; and it is drawn as wide as its expected cross-section is at half height,
but nowhere below the noise level.

Version 1 compared the noise-free signal itself, without the gain of the looks, with a noise level given
in units of the plateau, and drew a vessel at half height also where the noise stands above half the ridge
(the attack's fault 3). Measured against a threshold detector over 20 noise seeds (a pixel is above the
noise when it exceeds the 97.5th percentile of the same slab rendered without vessels in at least half of
the scans; A3, final chain with zone noise, tails and removal; A5):

| | Version 1's rule: Dice; centre-line pixels above the noise and not labelled | This rule |
|---|---|---|
| superficial: `mesh_2001_3` / `units_2001_3` / `mesh_2001_3` with the flow response on the design's slow speeds | 0.947 / 0.950 / 0.941; 0.1 / 0.1 / 2.1 % | 0.946 / 0.949 / 0.947; 0.0 / 0.0 / 0.0 % |
| deep: the same three | 0.887 / 0.885 / 0.821; 14.9 / 15.3 / 24.2 % | 0.946 / 0.945 / 0.931; 2.3 / 2.6 / 2.6 % |

The engineering judge had the export prototype's rule at Dice 0.94 in both slabs and the thin volume's
single number of 0.08 V at 0.86 and 0.49. The width clause is worth 0.01 to 0.02 in the deep slab (0.936 /
0.934 / 0.913 without it). The label is made on the fine grid and reduced as 6.1 says; A5 made it on the
picture grid, with the thickness of the zones from a profile about the fovea (its networks have no layer
file) and with nominal settings.

What the rule does not follow: the two subtractions of the display (the row offsets and the local
background of PLEX Elite, 3.11), which lower the picture under and beside a vessel after the composition.
A5 ran A3, which has neither. On P3 the label is expected to be a little wider than what the picture
shows; that is not run (R11), and T-L3 is to be repeated on `plex_3mm` when work package 8 has the labels.

| Name | Type | Definition |
|---|---|---|
| `visible_<slab>` | bool | as above |
| `visible_kind_<slab>` | uint8 | at a visible pixel the `kind` of the piece whose centre line is nearest (the wider piece between equals); 0 elsewhere. Arteries and veins come from the pieces themselves, not from a guess by the nearer lumen (the export prototype labels 13 % of vein pixels as artery) |
| `zone_visible_<slab>` | bool | the rule of `zone_<slab>` on the pixels that are not visible, with an erosion of 30 um (on a picture an opening narrower than the meshes are wide is closed by eye) |

**Under the forms of 3.15.** `looks_gain` in e_S is the gain of the law of a look that the preset holds
(`look_law`, `speckle_pairs`), the looks of a cell are those of its `looks_rule`, and the plateau gain is
that of the acquisition (3.7), as in the picture. Where a zone has a `scale_per_um` above 0, its scale
in theta_S is `scale` x (1 + `scale_per_um` x t), as in the noise (3.9); where the preset has a
`tail_by_calibre_um` above 0, the weight of the tail in the removal clause is w of 3.8 in the place of
`tail_weight`. Nothing else of the rule changes.

**How `labels` computes the rule** (said here so that the builder of package 8 does not have to
choose). `looks_gain` takes one number and averages 200,001 quantiles for it, so the gain over a map is
read from a table of `looks_gain` at n = 0.05, 0.10, ... up to `looks_max`, linear between and the
value at 0.05 below it (where the signal is next to nothing), made once for a shot. theta_S is not
computed a second time in `labels`: it is `compose.static_noise(scene, fields, slab, unit=1, gain,
background)` with fields of the constant 0.975 in the place of the drawn ones and `gain` the
`noise_gain` of the reflectance of the shot, then not below one grey level as the formula says; a fine
pixel has the theta_S of its A-scan. Until package 6 is merged theta_S is that floor alone (10.2). The
numbers above
(A5) are of the log-normal law with `plus_one`. A label is drawn through the dark stretches that the
speckle leaves along a vessel, as a grader draws, and how many there are depends on the law: on the
round 2 renderer the picture is under 0.4 W at 5 to 9 % of the pixels called visible with the log-normal
law and at 13 to 16 % with the Weibull law and `at_least_one` (continuity check), while the share of
centre lines that are visible stays (0.92 to 0.95). V3 is measured again for a preset that changes its
forms. What the scene keeps for this rule (1.2, (b)) is made by `labels` on first use through
`Scene.cached` and `Scene.kept`, which are built.

### 6.5 Labels by the policies of the public data sets

Four label folders of the harness (section 7) and the numbers each has to meet. The harness requires that
whatever in such a rule is fitted to real labels is fitted on the **training parts only** (Giarratano
files 1 to 21, ROSE-1 train folder 01 to 25, OCTA-500 eyes 10301 to 10440), and that a rule changed after
it has been scored on real pictures gets a new tag. A vessel is kept or dropped whole, and its
**level** is the mean, over its pieces in the field and weighed by their lengths in the plane, of
gain_S x ridge / theta_S (6.4): how far the vessel is expected to stand above the noise of this
picture. The ridge and the theta_S of a piece are e_S and theta_S at the fine pixel that holds its
middle, read through the scan as 6.4 reads them.

**What a whole vessel is.** For a piece that is not drawn (a vessel of the beds) it is the pieces of
one `strand`. **For a drawn piece (a role of `interchange.TREE_ROLES`) the format has no name for a
whole vessel**: `tree_segment` names one straight segment of the node table, and the port cuts every
such segment into pieces of at most 12 um. Measured by the builder's review, and again for this text,
on one eye of the engine (seed 11, the 1,707 segments of a 3 mm field at the fovea): a segment is 39 um long in the median
(quartiles 34 to 44 um), and a vessel between two forks is 7 segments (4 to 11) and 261 um. A label that
kept or dropped by `tree_segment` would decide every 40 um of a vessel by itself, and a vessel near a
level would come out dashed in stretches of four pixels. So `labels` builds the unit itself: **a drawn
vessel is the chain of drawn pieces between two nodes at which other than two drawn pieces meet** (a
fork, or an end of the drawn vessels in what the network holds), found from `a`, `b` and the drawn
roles of the pieces that can reach the fine grid; pieces of the beds that hang on a node do not end a
chain. A chain that leaves what a field holds ends there, as a strand does. `tree_segment` is not used
to group (2.1). The stand-ins of 10.1 hid this: there one `tree_segment` is one vessel of 3 mm.

**A policy is a record, and the code that draws reads nothing else** (new in version 3; D21).

    @dataclass(frozen=True)
    class Policy:
        slab: str                    # the slab whose picture the label is for
        kinds: tuple[int, ...]       # the kinds of vessel that may be marked (1 artery, 2 vein, 3 capillary)
        drawn_only: bool = False     # only pieces of the roles interchange.TREE_ROLES
        whole: bool = True           # the cut and the level are of a whole vessel (a strand, or a chain of
                                     # drawn pieces between two forks: above; the median lumen of its
                                     # pieces in the field, its level); False: of each piece by itself
        seen: bool = True            # only vessels that the slab is expected to show (below)
        lumen_um: float = 0.0        # only from this lumen diameter on; 0: no cut
        level: float = 0.0           # only from this level on; 0: no test
        level_unit: str = "noise"    # "noise": the level above. "sd": the grey that the display of the shot
                                     # gives the expected ridge (gain_S x ridge), in SDs of the grey of the
                                     # shot's picture of the slab above its mean: two numbers of the
                                     # picture as it was drawn, and nothing else of it (T-L12)
        ring_um: float = 0.0         # only the pixels outside `zone_visible_<slab>` and within this distance
                                     # of its edge; 0: everywhere. Where the field holds no zone
                                     # (`zone_visible_<slab>` all false) a ring holds nothing
        draw: str = "line"           # "line", "stroke" or "expected"
        stroke: tuple[float, float, float] = (0.0, 0.0, 0.0)
                                     # draw "stroke": w0 (um), a, margin (px); a piece of lumen d is drawn
                                     # max(1, sqrt(w0^2 + (a d)^2) / pixel - margin) px wide
        expected_level: float = 0.5  # draw "expected": a pixel is marked where it is seen (6.4) and
                                     # gain_S x e_S >= max(theta_S, expected_level x gain_S x ridge)
        grey: float | None = None    # draw "expected": instead of expected_level, the grey level of the
                                     # display of gain_S x e_S from which a pixel is marked
        add: tuple[str, ...] = ()    # policies whose chosen vessels are drawn too, as this policy draws
        tag: str = "start"

`labels(..., policies=...)` takes `True` (the table `POLICIES`), `False` (no policy label) or a mapping of
names to records; `POLICY_EVIDENCE[name][field]` says of every number where it comes from (kind, data set
and part, citation, count of pictures, and for a calibrated number the calibration it is from: 6.7).
The record checks itself as a preset does. A policy label is a `bool` array under the name of its
policy, with an entry in `LABELS`. A policy whose slab is not among the slabs asked for is left out
where the policies are the table (`policies=True`) and raises `ValueError`, naming the policy and the
slab, where it was given in a mapping. How the code reads a record:

1. *Candidates*: the pieces of the kinds named that reach the slab, with `drawn_only` those of the drawn
   roles. A piece reaches a slab when, at the A-scan that holds its middle, one of the cells of its
   lumen (those from floor((z - r) / 5) to floor((z + r) / 5), z the depth of its axis at its middle and
   r its drawn radius, um) belongs to the slab by the rule of 3.7.
2. *Vessels*: with `whole` the candidates are grouped into whole vessels as above (strands, and chains
   of drawn pieces); a network whose pieces of the beds have no `strand` has no policy labels (2.3).
3. *Choice*: `lumen_um`; then `seen`: the level of the vessel in units of the noise is at least 1, and in
   a slab with removal the removal clause of 6.4 holds on more than half of the pixels of its centre
   line; then `level` in its unit. With `whole` false the three are asked of each piece.
4. *Drawing*, in the acquired geometry (6.1, 6.3): `line`: all centre lines of the slab are thinned
   once, as `centreline_<slab>` is (6.3), and the pixels are kept whose piece belongs to a chosen
   vessel (the lines of the chosen vessels thinned by themselves would differ at junctions); `stroke`
   the pieces of the chosen vessels as strokes; `expected` the pixels of the rule of the record whose
   nearest centre line of the slab belongs to a chosen vessel. `ring_um` then keeps the pixels of the
   ring.
5. *Added policies*: the vessels that the policies of `add` choose are drawn with the others.

The start values (`POLICIES`), and the real labels of the training parts that each has to meet. The real
numbers are the round 2 set maker's, on the training parts, by that measure
(`round2/judging/sets/README.md`, section 3); version 2 had the engineering judge's on all pictures of
each set (Giarratano 28.0 mm/mm2 and 1.64 px; thick 5.80 mm/mm2 and 2.55 px; thin 9.36 mm/mm2; deep 1.10
mm/mm2), which are superseded as means. What a set's pictures differ by is still known from that
measurement alone: the length of the thin label has quartiles of 7.65 and 12.3 mm/mm2, the deep label
has 225 to 1,582 labelled pixels a picture (mean 828), and its pixels lie 25, 47 and 63 px from the
centre of the picture at their 5th, 50th and 95th percentile. **Those numbers of spread are over all
pictures of each set, test parts among them** (Giarratano regions 31 to 55, the ROSE-1 test folder),
and so are the numbers that version 2's start values were set against: the stroke of 1.6 px for which
`expected_level` 0.7 of `policy_all` was chosen, the amounts for the `level` of `policy_thin` and of
`policy_deep`, the ring for `ring_um` 250. They are descriptions and start values, as the numbers of
`angiovue_3mm` on all 39 scans are (D18): `POLICY_EVIDENCE` marks every number of a policy that rests
on them with the words "all pictures of the set", a test lists them (T-L14), the README of a data set
names both test parts beside them (7.4), and no result on those test parts is one on unseen data for a
network taught such a label until they are measured again. Before a number of a rule is frozen,
package 9 measures the training parts once more, spread included, with `label_measures` of the package
(6.3: a label that reads w was drawn about 4 % wider).

| Label | Record | Numbers to be set, and on what | Real labels of the training part |
|---|---|---|---|
| `policy_all` | slab `superficial`; kinds 1, 2, 3; `whole` false; `draw` "expected" with `expected_level` 0.7 | `expected_level` (version 2's `all_level`) so that the stroke (area over length) is that of the tracings | Giarratano regions 1 to 21: fraction 0.434 (SD 0.086); skeleton 26.06 mm/mm2; stroke 1.69 px |
| `policy_large` | slab `all`; kinds 1, 2; `whole` false; `seen` false; `lumen_um` 18.2; `draw` "stroke" with (18.89, 0.904, 0.51) | **cut and width curve by the calibration of 6.7**, which has to be run for this chain: 18.2 um and (18.89 um, 0.904) are the round 2 renderer's, for its form with dimmed capillaries. The margin 0.51 px is the graders' | OCTA-500 3 mm, eyes 10301 to 10440: fraction 0.0657 (SD 0.0085); skeleton 2.81 mm/mm2; stroke 2.37 px; shares of the skeleton 1 to 2, 3 to 4, 5 and more px wide 0.71, 0.26, 0.03 |
| `policy_thick` | slab `superficial`; kinds 1, 2; `lumen_um` 9.0; `draw` "expected" with `expected_level` 0.5 | `lumen_um` (`thick_um`; 9 um is the cut of Kreitner et al. for ROSE-1, with which the round 2 sets held 7.2 to 8.5 mm/mm2) so that the length is the real one; `expected_level` (`thick_level`) so that the stroke is | ROSE-1 `thick_gt`, train 01 to 25: fraction 0.157 (SD 0.019); skeleton 6.21 mm/mm2; stroke 2.57 px |
| `policy_thin` | slab `superficial`; kinds 1, 2, 3; `level` 2.0; `draw` "line"; `add` (`policy_thick`) | `level` (`thin_level`) so that the mean amount of line off the thick label over the fit eyes is the real one | ROSE-1 `thin_gt`, train 01 to 25: fraction 0.0825; lines 10.0 mm/mm2, of which 4.5 off the thick label; 0.51 of the line pixels on the thick label; thick or thin 0.198 (SD 0.027) |
| `policy_deep` | slab `deep`; kinds 1, 2, 3; `level` 1.5; `ring_um` 250; `draw` "line" | `ring_um` and `level` so that the mean amount over the fit eyes is the real one and the fall with the distance from the zone is met (6.8) | ROSE-1 deep, train 01 to 25: line pixels 0.0094; grown by a pixel 0.036 (SD 0.012); 1.12 mm/mm2; marked share of the centre lines that a picture shows 0.89 within 3 px of the zone, 0.46 at 20 to 25 px, 0.06 at 30 to 40 px (the three shares are the grader experiment's first stage's; its check did not make them again: 6.8) |

`policy_rose`, the union of thick and thin that the harness scores for ROSE-1, is no array of `labels`
and no entry of `LABELS`: the harness joins the folders `thick` and `thin` itself (7.3). A stem (the
second drawn role of the port) is a drawn
vessel like any other here: every rule above goes by kind, lumen and level, none by role. The numbers of
the ROSE-1 policies are measured on restricted labels and carry the citation of 4.4.

**The large-vessel label is cut by lumen (D22).** Version 2 had the vessels of role 0 from a median lumen
of 19.8 um (the cut of Kreitner et al.), drawn 2.3 px wide. The round 2 set maker replaced both numbers by
what the graders of OCTA-500 do (6.7): they mark a vessel where its ridge stands 1.61 SDs of the picture
above the mean of the picture, and they draw it as wide as it looks at half height less 0.51 px. Carried
to the lumen through the renderer's pictures, that is a cut by lumen and a width by lumen. On the same
picture files the label by this rule is ahead of the label by version 2's by +9.6 (+9.0 to +10.2) points
of Dice in the rows of OCTA-500 and by +3.7 (+3.3 to +4.1) at the graders' fraction, in units and in
sprouts and on the ten validation eyes that the rule was not set on (+9.6, +4.0) (transfer check). Its
limits, in the checks' wording: the rule changes the cut and the strokes at once, and which of the two
carries the gain was not separated; 24 % of the +9.6 is which pixels are marked and the rest how many (the
label asks on its training pictures for 29 % more than the graders mark); the two numbers and the form of
the rule were read off the labels of 140 of the 150 pictures that the development part scores, so the
gain is one of knowing how these graders label and says nothing about another data set's graders.

**A level, not a quota.** Version 1 took vessels for the thin and the deep label "until the length is" a
fixed number, so every picture had the same length of label whatever it showed: in a dim scan the rule
reached down to capillaries that it left out of a bright one (the attack's fault 4). A grader has a level.
With one level per rule the amount of label differs from picture to picture as the pictures do, and the
fit sets the level so that the mean over the fit eyes is the real mean. Target V4 holds the spread. (The
round 2 sets had a quota for the thin lines, 9.9 mm/mm2, chosen piece by piece with the widest first;
their excess is below.)

**The thick vessels in the thin label.** The real thin label has half of its line pixels on the thick
label (0.51). The rule keeps all thick vessels in the thin label (`add`), fits the rest on what lies off
the thick label, and the share on it is a target that is measured, not set: T-L10, 0.4 to 0.6. If the fit
of work package 9 finds it above 0.6, the rule is wrong for the wide vessels and is changed there, with a
new tag (R11); nothing is tuned to hide it.

**What has run, and what has not.** **None of the policy rules of this section has run**, in any version
of this chain. What has run are other rules on another renderer, and their results shape the start
values only as far as said:

- *The round 2 sets* (24 eyes of each of four patterns, rendered by the round 2 renderer; labels drawn
  from the network by the set maker's rules: `all` every vessel whose expected ridge stands above the
  noise as a stroke of 1.60 px or its lumen; `thick` every artery and vein from 9 um as a stroke of 2.6 px
  joined with its footprint at half the plateau; `thin` the lines of those and of the widest capillaries
  up to 9.9 mm/mm2; deep lines within 245 um beyond the innermost deep vessel of each direction). Against
  the real training labels they hold: `all` 0.449 to 0.537 of a picture for 0.434; `thick` 0.211 to 0.251
  for 0.157 at strokes of 2.95 to 3.08 px for 2.57; thin lines 16.6 to 18.2 mm/mm2 for 10.0; deep lines
  2.65 to 3.49 mm/mm2 for 1.12. They are the labels that every training of the transfer and of the grader
  experiment calls "the label before", and on ROSE-1 superficial they are what no label read from the
  picture has beaten (D21).
- *Labels read from the picture* (the grader experiment): 6.8. They are not labels of a data set.
- *The large-vessel label by lumen*: above.

So `policy_large` enters with its evidence, and the four others stay start values: rules that are drawn
from the truth as the principle asks, with numbers that nobody has fitted and no training has used. 6.10
says what would settle each. One consequence has to be said plainly. The grader check's advice for
ROSE-1 superficial is to keep "the labels before" until a label is ahead of them; **the start values of
`policy_thick` and `policy_thin` are not those labels.** The labels before are the round 2 set maker's
(first bullet above), which `labels.py` does not draw: its thick label is a stroke joined with a
footprint, and its thin label a quota. The records of this section are version 2's rules (the
coordinator's direction: version 2's labels stay as start values). So until the planned experiment has
run, a `rose1_svc` folder of this chain carries labels that no training has used, and a row of the
harness on it is not a row of the label before.

### 6.6 Where each artifact acted

On the picture grid, from the record of the shot: `replica_<slab>`, `replica_left_<slab>`,
`removed_flow_<slab>` (bool), `bright_lines` (float32: the rise of 3.10), `dark_lines` (float32: the gain of
3.8, 1 where none), `blink` (bool), `displacement_um` (float32: the largest displacement over the volumes,
strips included), `doubling_um` (float32) and `reflectance_log10` (float32).

### 6.7 The large-vessel label: the calibration by which its cut is set (new in version 3)

The label of a set must not change with the noise of an acquisition, and a grader marks a vessel along
its course, not piece by piece. So the label holds the arteries and veins from one lumen on, and that
lumen is found by **reading the label back from rendered pictures exactly as the graders' label was read
from the real ones**. The procedure is the round 2 set maker's (`round2/judging/sets/README.md`, section
4; code `round2/judging/sets/code/apparent.py`, `large2_measure.py`, `large2_rule.py`), ported into
`vnv/octa_graders.py` as `calibrate_large`; it is a measuring instrument, and what it sets is two fields
of one record.

*The estimator*, one for real and rendered pictures, always on the picture as a network gets it, with
its noise: every centre line that the picture itself shows (thin ridges and the skeletons of wide
vessels) is cut into pieces of about 80 um; along a piece the grey profiles across it are aligned and
averaged, and the measuring judge's `line_profile_measures` gives the grey on the ridge and the width at
half height between the ridge and the lowest point beside it. z of a piece is its ridge grey in SDs of
the picture above the mean of the picture: of six readings of a vessel in a picture none predicts the
graders better (area under the curve 0.976; the apparent width alone 0.828; the graders' cut in grey
levels follows the mean of a picture and not the plateau of its wide vessels), and it is what a network
is given, since the harness standardises every picture. (The two areas and the comparison of the six
readings are the set maker's, on the real training pictures; no check made them again. What the transfer
check made again are the two numbers below, from the set maker's stored profiles and not from the real
pictures.)

*The two numbers of the graders*, set on the training part of OCTA-500 3 mm (eyes 10301 to 10440; 140
pictures) and on nothing else:

1. **Z_STAR = 1.61**: a vessel is marked where its ridge stands at least 1.61 SDs of the picture above
   its mean. It is the half point of a logistic fit, weighted by length, of "the graders marked the
   piece" (half of its pixels on their label grown by a pixel) on z, over 103,994 pieces (1.606; from a
   quarter to three quarters marked over 0.381; made again by the transfer check from the stored
   profiles).
2. **The margin, 0.51 px**: a stroke is as wide as the vessel looks at half height, less 0.51 px: the
   median of apparent width less the graders' stroke along their own skeletons (37,895 pieces; 0.505 px
   over 37,390 pieces by the transfer check). It misses a single stroke by 0.69 px (root mean square);
   one width of 2.3 px for every vessel misses by 1.17 px.

These two stay as long as the estimator's code stays: they are numbers of the graders in units of the
picture, together with the measuring code they were fitted with (grader check).

*The two things that are calibrated*, on rendered pictures of the preset, the slab and the forms that
are trained on (for the test `octa500_3m`: `angiovue_3mm`, slab `all`, at the pixel of the export), one
nominal acquisition of each calibration eye:

3. **The cut.** For lumen cuts on a grid (13 to 26 um in steps of 0.5 um) the label "arteries and veins
   from this lumen" is read back from the pictures: the pieces of every centre line that the pictures
   show, each marked or not (on an artery or vein of that lumen or more, with the tolerance of a pixel),
   and the same logistic fit on z. The cut is the lumen whose label has its half point at Z_STAR, between
   two points of the grid. On the round 2 renderer (form "loss", 48 pictures of 24 eyes of two patterns):
   half points of 1.12, 1.31, 1.48, 1.65, 1.78, 1.89 at 13, 15, 17, 19, 21, 23 um, and the cut **18.2 um**
   (SD 0.15 um when the pictures are drawn again with replacement; the SD of the graders' half point adds
   0.12 um; the two patterns by themselves 18.5 and 18.2 um). Version 2's 19.8 um reads back at 1.73
   SDs: by the graders' measure it stops at brighter vessels than they did.
4. **The width curve.** Along the true centre lines of arteries and veins, the apparent width by class
   of lumen, fitted from 15 um on by sqrt(w0^2 + (a x lumen)^2): on the round 2 renderer w0 = 18.89 um
   and a = 0.904 (residual 0.77 um over the classes). The label is then every artery and vein of the slab
   from the cut on, each piece drawn sqrt(w0^2 + (a x lumen)^2) / pixel - margin px wide.

*Reported with every calibration, and not fitted on* (round 2's numbers in brackets): the marked length
of centre lines per picture against the graders' (1.21 times); the label fraction (0.082 to 0.084 for the
graders' 0.0657); the cut at which the graders' length is reached (20.4 um) and the one at which their
fraction is (21.2 um); the Dice of the rule in its picture form with the label on the rendered pictures
(0.739 and 0.745, where the same form has 0.754 with the graders on real pictures); the share of the
label's skeleton on `visible_all` (0.986, 0.987). **The graders' cut and the graders' amount cannot both
be had** while the rendered pictures hold more vessel of the graders' look than real ones do; the rule
keeps the cut, and the amount is a target of the pair (8.4), not a number to tune the cut on.

*Calibration eyes*: seeds 9000 to 9023 of the capillary model, which no panel and no report uses (the
first eight are the fit eyes of 4.3); with 48 pictures the cut was known to 0.15 um.

*When it is run.* For every preset, slab and pixel size that a `large` label is made for, and again
**after every change of the renderer that changes those pictures**: a passed fit of 4.3, another form, a
change of the noise, the display or the network model. The cut is a property of the pictures: the round 2
renderer's own second form, which renders every capillary as this chain does, shows the rule in its
picture form starting at 23 to 24 um where the form with dimmed capillaries gave 18.2 um (grader
check). **So 18.2 um is not known to be right for a single picture of this chain**: `policy_large`
carries it as a start value, `meta.json` of a harness folder says whether the cut was calibrated for the
pictures beside it and by which calibration, and a data set whose cut is not calibrated says so in its
README (7.4). The calibration needs networks with realistic trees, so its first run is part of work
package 9; its code and its tests on phantoms do not wait (10.2).

*What a calibration is, as data.* A run of `calibrate_large` gives a record, and the records that have
run stand in `labels.CALIBRATIONS` (a person enters one as a fitted number of a preset is entered, 4.3):

    {"preset": presets.digest(preset),        # the fields of the preset, forms among them (1.1)
     "slab": "all", "pixel_um": 9.868,        # of the pictures that the cut was read on
     "network": "<SHA-256 of the parameters of the capillary model>",   # of meta["parameters"] of the
                                              # calibration networks, as JSON with sorted keys
     "eyes": [9000, ..., 9023], "cut_um": ..., "stroke": [w0_um, a, margin_px],
     "reported": {...},                       # what the calibration reports and does not tune (above)
     "package": "<version>"}                  # recorded, never compared: it changes with every commit

A data set says "calibrated for these pictures" exactly when one record has the digest of its preset,
its slab, its pixel size and the digest of the parameters of its networks, and the `lumen_um` and
`stroke` of its `policy_large` are those of that record; else it says "not calibrated for these
pictures: the cut is the start value of the specification" (7.3). What the two digests do not see (a
change of the code of the chain or of the capillary model that leaves every parameter as it was) is the
reason for the rule above: after such a change the calibration is run again, and the old record is
taken out.

### 6.8 Rules of the picture alone: measuring instruments (new in version 3)

`vnv/octa_graders.py` holds the rules that read a picture and nothing else, as the grader experiment
fitted them on the training parts (`grader/rules_answer.md`; code `octa/grader/code/rules.py`,
`grader.py`), and the estimator of 6.7. They answer one question, what the graders of a set mark in a
picture, and they are used for three things: to calibrate a policy (6.7), to check the amounts and the
grey scale of rendered pictures (6.9), and as the yardstick "what a filter reaches" beside a network's
score. They label no data set (D21).

| Real label | The rule of the picture | Its numbers (units of the picture; training parts) | Agreement with the graders |
|---|---|---|---|
| Giarratano `all`, regions 1 to 21 | a pixel is marked where the exported grey is T_ALL or more | T_ALL = 64 of 255 | Dice 0.875 on the training regions and 0.864 on the nine validation regions (made again by the check, exactly); the best filter of the harness 0.848 on the validation regions |
| ROSE-1 `thick`, train 01 to 25 | centre lines that the picture shows whose ridge stands Z_HI SDs above the mean, or Z_LO and hanging together with such a piece; every pixel within REACH_THICK of the line whose grey is LEVEL_THICK SDs above the mean | Z_HI 1.5, Z_LO 1.375, REACH_THICK 2.25 px, LEVEL_THICK 0.2 | Dice 0.704; thick or thin 0.664 (0.640 on the validation pictures); the harness's best filter on that union 0.740 (0.719) |
| ROSE-1 `thin` | the lines of the thick pieces and of every other piece with a step of S_THIN SDs, where such pieces make a line of L_THIN | S_THIN 1.25, L_THIN 8 px | centre-line F1 0.843 by the harness's measure |
| ROSE-1 deep | the centre lines outside the avascular zone and within D_RING of its edge with a step of S_DEEP | D_RING 25 px, S_DEEP 1.5 | centre-line F1 at 3 px 0.799 on 25 training and 0.672 on five validation pictures by the check's measure (0.83 and 0.71 by the builder's) |
| OCTA-500 `large`, eyes 10301 to 10440 | 6.7 in its picture form: the pieces at Z_STAR or more, each as wide as it looks less the margin | Z_STAR 1.61, margin 0.51 px | Dice 0.754 (SD 0.030) on the 140 training pictures; the harness's tuned threshold 0.812 on the development part |

What the first stage of the grader experiment found of the graders. **Its check did not make these
measurements again** (it lists "the curves by brightness and width, line ends, offsets, the border
reading" as not checked; what it did hold are the agreements of the table above, two of them by code
of its own and three by the first stage's code scored with its own measure, and, by its own code, the
three shares of the border in the last item, though not that the look there is the same). So
they are hypotheses for a policy of 6.5, to be followed where a record can, until package 9 has
measured them with the package's code:

- Giarratano's tracing is a cut of the raw grey of the export, pixel by pixel; any smoothing lowers the
  agreement.
- ROSE-1's thick label is a choice of vessels by brightness more than by width, with a wide band (half
  marked at 1.03 SDs above the mean; from a quarter to three quarters over 0.92 SD), and its strokes are
  about a quarter of a pixel wider than the vessel looks at half height.
- **ROSE-1's capillary lines cannot be told from the picture**: of the centre lines off the thick
  vessels 40 % have a graders' line within 2 px, and no look says which (best area under the curve 0.67).
  A rule can match how much is traced and how clear it is, not the choice.
- ROSE-1's deep label is nearly every clear ridge within about 0.2 mm of the edge of the avascular zone
  and nothing beyond (6.5, last row of the table).
- Towards the border of a ROSE-1 picture the graders mark less at the same look (0.181 of the 32 px at
  the border, 0.206 inside), and networks mark more there (0.226). No rule has it.

Their limits, by the grader check, which bind the port:

- **The code is the rule.** Three of five stated results do not come out of the rules as text: what
  joins two centre-line pixels decides a quarter of `thick` (0.653 for 0.704 by a second reading of the
  text), which centre lines and which width the estimator takes decide the large rule (0.665 for 0.770),
  and the zone finder with its level decides the deep rule (0.608 for 0.833). So the port ships the code
  with reference pictures (planted, synthetic) and their expected labels as tests, and the three
  front-end pieces (the joining of the tracer, the candidates and widths of the estimator, the zone
  finder) are written down in its docstrings.
- **A rule returns a planted line only at the grey scale it was fitted at**: a scene 26 grey levels
  brighter makes the cut at 64 mark 15 % of empty ground and a line of 3 px 7.4 px wide. The stroke of
  `thick` is the width at a grey level of the picture, 1.4 to 2.9 px more than the width at half height.
- The planted test of the stroke of `thick` in the experiment could not fail; the port tests the stroke
  against the width at half height at several heights. Amounts are fitted by area (6.3).
- The deep rule was read on five validation pictures ([Left out of this copy: five numbers of single pictures of ROSE-1.]).

### 6.9 What is read again when the renderer changes (new in version 3)

A change of the renderer is a change of a preset, of a form, of the network model, or of any step that
moves a picture. After each, before a data set is made for a test, these are read again on rendered
pictures of the calibration eyes (the list of the grader check, its section 5; `vnv/octa_graders.py`
runs it as one report):

| What | The check | Now |
|---|---|---|
| the cut and the width curve of `policy_large` | the calibration of 6.7 | 18.2 um and (18.89 um, 0.904): the round 2 renderer's, for one of its forms; not run for this chain |
| the grey scale of superficial pictures, if a policy uses an absolute grey (`grey` of the record; T_ALL = 64) | the share of pixels of 64 or more on rendered superficial pictures against that of Giarratano's training regions, 0.47 (mean grey 70.0, SD 49.5; the regions differ among themselves with an SD of 0.093) | round 2 renderer: 0.448 and 0.513 for two patterns; this chain: not run |
| the level of the deep zone that the deep rule of 6.8 finds | 0.35 of the grey of the wide vessels of the deep picture (the judge's V, or its 99.5th percentile): the zone that it finds on rendered deep pictures against `zone_visible_deep` | not run |
| the stroke that LEVEL_THICK draws | it moves with the mean and the SD of the picture: the stroke of the thick rule of 6.8 on rendered pictures against that of the label | round 2: strokes 0.3 px wider than the graders' |
| **for every policy, the amount** that it marks on the rendered pictures against the real training labels | pixel fraction and amount of line (lines grown by a pixel) | round 2 renderer: 1.1 to 1.7 times for the labels at the level of capillaries when read from the picture; for its labels drawn from the network 1.3 to 1.6 times the real fraction of `thick`, 1.7 to 1.8 times the real length of thin lines and 2.4 to 3.1 times that of deep lines; the large rule in its picture form 0.73 of the graders' skeleton length |

The numbers of the graders in units of the picture (Z_HI, Z_LO, S_THIN, L_THIN, REACH_THICK, S_DEEP,
D_RING, Z_STAR, the margin) are not on this list: they stay, together with their measuring code. The
truth maps that a policy needs (centre lines, lumen, the expected picture) come with every picture: a
label is made by `labels` from the scene and the shot, never from a stored picture alone.

### 6.10 What stays a start value, and what would settle it (new in version 3)

| Label | State | What would settle it |
|---|---|---|
| `policy_large` | the rule is decided (D22); its cut and width curve are not calibrated for this chain | the calibration of 6.7 on networks of the port; then one pair of trainings, this label against the same label at the cut of the graders' amount, on the development part of OCTA-500 |
| `policy_all` (every visible vessel) | a start value: `expected_level` 0.7 was set for a stroke of 1.6 px and has not run. The grader check allows the grey cut of the picture into a specification ("a point in the row, no loss anywhere": +1.0 in the row and +0.5 at equal amount for one pattern, nothing on the validation regions). This text takes the number and not the form: as an alternative value of the record, `grey` = 64 marks where the *expected* picture is that bright, which has not run either. The harness standardises every picture, so a network cannot use an absolute grey: such a cut can only teach where the lines of a set end | the grey scale of 6.9; then trainings of the two values of the record against each other on the development regions, two each |
| `policy_thick`, `policy_thin` | start values, not run. The grader check: keep the labels before (drawn from the network) on ROSE-1 superficial until a label is ahead of them at a threshold set by a real number; the nearest label read from the picture was 0.3 points behind (0.695 for 0.699 at the graders' fraction). **The start values of `POLICIES` are not those labels**: the labels before are the round 2 set maker's, which `labels.py` does not draw and a `Policy` record cannot say (a quota; a stroke joined with a footprint: 6.5). A `rose1_svc` folder of this chain therefore carries labels that no training has used, and its rows are not rows of the label before | a label drawn from the truth with the graders' choice (brightness in SDs of the picture, the record's `level_unit` "sd", with Z_HI and Z_LO as its first values) and the graders' strokes (the width that a vessel looks, less a margin, as 6.7 has it for the large vessels), trained twice, against the rule of 6.5 and against the round 2 rule on the same pictures (the round 2 labels are then made with the set maker's code, outside the package); the border effect of 6.8 as a variant if ROSE-1 superficial stays a target |
| `policy_deep` | a start value, not run. The rows of the deep test carry no difference between labels so far: +0.6 (-3.5 to +4.6) points with the threshold free, and two variants ended in networks with a ceiling in their output | three trainings per set, a threshold grid beyond 0.95, a check for a ceiling (a network whose marked fraction jumps past the target is refused), the zone finder written down; and the few-label test (8.9), which will say more than the rows do |

**The experiment that is planned and has not run** (the coordinator's note of 4 December): labels drawn
from the truth with the graders' choice of vessels and the graders' strokes, the one kind of label that
the grader check found untested and the kind that gained for the large vessels. Its result will be
numbers and words of `Policy` records (a level in another unit, a width curve, a ring, another tag) and
nothing else: the code that draws does not change. If it needs a field that the record does not have,
that is a change of `labels.py` and of `LABELS` and is made as one, with a new tag for every rule that
it touches.

Until a rule is settled, a data set carries it as a start value and says so (7.4), and a result on a
test whose label is such a rule is reported with the tag of the rule.

## 7. The data set command

    octa_dataset OUT --eyes 0-99 --presets angiovue_3mm,plex_3mm --fields fovea
                 [--scans-per-scene 1] [--amount 1.0] [--population healthy] [--seed 0]
                 [--slabs superficial,deep,all] [--networks DIR [--legacy-networks]] [--keep-networks]
                 [--flow] [--fine-labels] [--png-labels] [--no-harness] [--no-fixation] [--no-mirror]
                 [--eye-digits N] [--params FILE] [--no-finish]
    octa_dataset OUT --finish

also `python -m vivarium_eye_vessels.octa.dataset`, and `write_dataset(...)` and `finish_dataset(out)`
(1.1). The rules of the package's vessel data set (`retina/dataset.py`; Dataset Rules of `CLAUDE.md`) hold
for this command too; 7.4 says how. Nothing of this section is built: it is work package 10, which can be
built now on networks that are given to it (`--networks`), and which grows its own eyes as soon as the
capillary model is in the package.

### 7.1 What a run does

For every eye: grow it (`plexus.run`, `geometry.vessel_nodes`; an eye that `retina.dataset.unfinished`
does not pass is refused), make its plan once (`wiring.eye_plan(state, nodes, params)`: the plan is a
function of `retina/wiring.py` in capillary specification 3, not of `capillaries.py`), and for
every scene, that is for every field and preset, its network (`capillaries.network(state, nodes, centre,
side, params, plan=plan, flow=flow)`, which returns nodes, segments, meta and layer grid; the names are
those of capillary specification 3, section 1.1). **A network is made per scene and not per field**: its
side is the `field_mm` of the preset and its centre holds the fixation offset, which is drawn per scene
(below), so two presets of one field have two networks. `retina.capillaries` and `retina.wiring` are
imported when a network is first asked for; until the port has them
(its third wave) a run without `--networks` is a usage error that says so. With `--networks DIR` the four
files of a network are read with `retina.interchange.load` instead, from the prefix
`e<eye>_f<field>_p<preset number>` where that exists and else from `e<eye>_f<field>`, the eye padded as
in `<id>` (7.3),
so the command works on delivered networks before the capillary model is in the package; with
`--legacy-networks` the three files of 2.3 are read through `scene.legacy_network`, and `--no-harness` is
then implied (no policy labels). For every preset one scene; for every scan `draw(preset, s, amount,
population, params=...)` and `acquire(scene, s, acquisition)`; then `labels`. The chain from the grown
eye to the scene of one eye, field and preset is one public function, `dataset.scene_of` (1.1), which
the fit, the calibration and the report call as well.

**While the chain refuses a setting** (packages 6 and 7b not merged). By these calls no scan can be
asked for today: `draw` at `amount` 0 gives `Acquisition(background=1, tails=1, motion=0)`, the built
`acquire` refuses a background and tails other than 0, and neither the command nor `randomise.PARAMS`
switches them off (run by the builder's review and again for this text). So while `acquire` still
refuses a setting, `write_dataset` renders every scan with each refused setting at the value at which
its step does nothing. It has no list of its own for that: package C gives the table of `acquire.py`
a public reader, `acquire.settings_without_a_step() -> dict[str, float | int]` (today `signal`,
`background`, `tilt`, `vignette`, `floaters`, `blinks`, `motion` and `tails`, each with its value "off";
empty once packages 6 and 7b are merged), and the command replaces those settings of the drawn scan
by those values. It says so in `run.json`, in the row of every scan (`settings_not_rendered`: the
names) and in the README, and when the reader returns nothing the rule does nothing: package 7b takes
the reader and the rule out, and a test holds that they are gone once the nominal scan is taken
(T-DS1). A data set made so is for building and testing the command; it is not a data set of the
instrument.

**Flow** (new in version 3). `--flow` asks the network with its solve (`flow=True`: the port's work
package K; until it is in, the capillary model raises `NotImplementedError`). The command cannot know
that before it has an eye: no name of the capillary specification says whether the solve is in the
package, and the error comes from the call `network(..., flow=True)`. So with `--flow` the first eye of
a process is grown and its first network asked for **before `run.json` or any file of a scan is
written**; a `NotImplementedError` then ends the run as a usage error and leaves `OUT` as it was found.
(A name of the capillary model that says it beforehand would spare the eye: asked of the capillary
specification, 12.) The default is without: every speed is NaN, every
vessel is rendered saturated, which is how every start value of this text was run, and the flow
response of 3.3 does nothing. `run.json` records the choice, the row of a scan records
`meta["flow"]["solved"]` of its network (with `--networks` the networks say it themselves), and the
README says which it was (7.4). Whether the first data set carries flow is a question for the owner from
both specifications (question 14; the capillary specification's question 2).

**Seeds and names.** Every random number of the command comes from `numpy.random.SeedSequence([seed,
DATASET_STREAMS[name], eye, f0, f1, f2, ...])`, with `DATASET_STREAMS` a table of stream numbers in
`dataset.py` (`scan` 7101, `fixation` 7102, `side` 7103: above every stream of the instrument and never
0, for the reason of 1.3, point 4) and (f0, f1, f2) the code of the field: (0, 0, 0) for `fovea`,
(1, 0, 0) for `disc`, (2, 0, 0) for `temporal`, and (3, x + 1,000,000, y + 1,000,000) for a centre given in
mm, x and y in whole micrometres (a centre is rounded to micrometres when it is read). The seed of a scan
is s = `SeedSequence([seed, scan stream, eye, f0, f1, f2, number of the preset, number of the
scan]).generate_state(1, numpy.uint64)[0]`; the number of a preset is its place in `PRESETS` (0
`angiovue_3mm` to 5 `plex_6mm`; a preset changed through `--params` keeps the number of its name), and
scans are numbered from 0. So a scan does not depend on which other eyes, fields or presets a command
names, or in which order. (Version 1 took a 32-bit word, which gives two of 10,000 scans the same seed
with a probability of about 1 %.) The name of a field in identifiers and file names is `fovea`, `disc`,
`temporal`, or for a centre `c<x>_<y>` with the signed whole micrometres, as in `c+1500_-0250`.

**Fields.** A field is `fovea`, `disc`, `temporal` or `x,y` in mm; its side is the `field_mm` of the preset.
What each preset accepts: `fovea` every preset; `disc` every preset; `temporal`, the capillary
specification's field at (-4.24, 4.24), the 3 mm presets only (at 6 mm its corners lie outside what
`capillaries.check_field` accepts); a named field that the preset does not accept is a usage error before
an eye is grown. For `x,y` the answer is `capillaries.check_field(state, centre, side, params)` for the
grown eye: its `ValueError` ends the run for that eye with a message that names eye and field. **Fields
away from the fovea are accepted and untested, and since version 2 less is known of them, not more**:
the pattern that the port carries was built and measured on fields of 3, 4 and 6 mm within 0.5 mm of the
fovea only, and its bed of the nerve fibre layer is under revision (capillary specification 3, sections
1.1 and 3.6; its question 12). A data set with a field off the fovea says so in its README (R10).

**Fixation and side.** Real pictures are not centred on the fovea to the pixel, and half of them are left
eyes: the centre of the avascular zone lies 118 to 185 um (medians of six sets; quartiles 71 to 321 um)
from the centre of the picture (measuring judge's files). So, per scene (eye, field, preset), the centre of
the field is the named centre plus a fixation offset from the stream `fixation` (`SeedSequence([seed,
fixation stream, eye, f0, f1, f2, number of the preset])`): two normal numbers with SD `FIXATION_SD_MM` =
0.12 mm, x first (median distance 0.14 mm), each clipped to +- 0.3 mm; the network is asked for at that
centre, so `check_field` and the border of 2.1 see the field that is acquired (with `--networks` the
network exists already: each axis is clipped to +- min(0.3 mm, its margin less the border of 2.1)
instead, and the offset is 0 where that is negative; with the format's margin of 0.4 mm the second is
0.310 mm for `angiovue_3mm` and 0.239 mm for `triton_6mm`). And per eye, with probability one half (stream `side`:
`SeedSequence([seed, side stream, eye])`, one uniform number below 0.5), the eye is written as a left eye:
every picture and every label array of the eye is flipped left to right as it is written. The row of a
scan records
`centre_x_mm`, `centre_y_mm`, `fixation_x_mm`, `fixation_y_mm` and `mirrored`; places in the row and in the
record are in the engine's frame, before the flip. `--no-fixation` and `--no-mirror` switch each off
(tests; training on the engine's frame). The harness does not see either (it trains on random windows
with flips and quarter turns); a whole-picture task does. Both are assumed in size and form (A).

`--params` names a YAML file with overrides, in sections: `plexus:` and `geometry:` (the engine),
`layers:` and `capillaries:` (the layer model and the capillary model, as their `parameters` take them),
`presets:` (`{angiovue_3mm: {speckle_cv: 0.4, display: {white: 1.2}, noise: {0: {scale: 0.04}}}}`: the
command translates the nested entries into the records of a preset and gives the result to `preset()`,
which refuses what it does not know; a form of 3.15 is changed here like any other field),
`randomise:` (numbers of `randomise.PARAMS`) and `labels:` (records of `POLICIES`, field by field, each
with a `tag` of its own if a number of a rule is changed). An unknown section or name raises. The content
is copied into `run.json` and `dataset.json`; its path is not.

### 7.2 Work in pieces: rows, several processes, the closing step

The unit of work is an eye, and nothing that two eyes write has the same name. So several processes with
disjoint `--eyes` may fill one `OUT` at the same time (four processes on four cores; 3.14 for the memory).

- The first process writes `OUT/run.json` before any eye is grown (with `--flow`: after its first eye is
  grown and its first network has come back with a solve, 7.1; under a temporary name, then renamed):
  format version, package version, the settings that every scan of the data set must share (the presets
  used, each with all its numbers and with the names of those that `--params` replaced; the fields of
  view; slabs; scans per scene; amount; population; seed; fixation; mirror; the options of the labels; the
  content of the params file; eye digits) and their digest (SHA-256 of that list as JSON with sorted
  keys). The eyes are not part of it. `OUT` must not exist, be empty, or hold a `run.json` with the same
  digest (the run is then taken up again, or another process is filling it); anything else is a usage
  error, as is an `OUT` that cannot take files (as `retina.dataset.prepared_directory`).
- A scan is finished when its row `OUT/scans/<id>.json` exists; the row is written last, after every file
  of the scan, by writing a temporary name and renaming. A scan whose row exists is skipped; files of a
  scan without a row are written again. The row holds what `scans.parquet` will hold: id, eye, field,
  centre, fixation, mirrored, preset, seed, the settings of the acquisition, the events and strips, the
  counts of the scene and of the shot, and the digest of the run (7.3 has the columns). **It holds no
  time**: the seconds that each step took go into `OUT/times/<id>.json`, written before the row, which
  no table reads. A row is then a function of the run alone, so that two runs of one data set give the
  same rows and the same tables to the byte (T-DS1; version 2 had the seconds in the row and asked for
  the same bytes).
- The closing step, `octa_dataset OUT --finish` or `finish_dataset(out)`, is run by the command at the end
  of a run (not with `--no-finish`, which is what parallel processes pass) and may be run again at any
  time: it reads `run.json` and all rows, refuses rows of another digest, and writes from them everything
  that is shared: `scans.parquet`, `eyes.parquet`, `dataset.json`, `labels.json`, the harness folders,
  `README.md`, `DATA_DICTIONARY.md`; then it runs `check_dictionary`. It reads no network and renders
  nothing, so it takes seconds.

**Version 3.** The settings that every scan must share, and that `run.json` therefore holds, include
the forms of every preset used (they are fields of the preset), the numbers of the randomiser
(`randomise.PARAMS` with what `--params` replaced), every policy record used with its tag, and whether
the networks were asked for with flow. A scene cannot be copied or handed to another process (1.2): each
process builds the scenes of its own eyes.

### 7.3 The tree

    OUT/
      run.json                     the settings of the run and their digest
      dataset.json                 format version, package version (7.4), the command with placeholders,
                                   every preset used with all fields and its EVIDENCE, POLICY_EVIDENCE,
                                   seeds, counts, the split of each harness folder, the note on restricted data
      labels.json                  the data dictionary of the labels (LABELS)
      README.md, DATA_DICTIONARY.md  (7.4)
      scans.parquet                one row per scan (the rows of scans/)
      eyes.parquet                 one row per eye: seed, mirrored, landmarks and traits, counts of its networks
      scans/<id>.json              the row of one scan, written last
      times/<id>.json              the seconds that each step of the scan took; in no table (7.2)
      images/<slab>/<id>.png       8-bit grey picture
      raw/<slab>/<id>.png          the same slab before removal of projections, where the preset removes
      labels/<id>.npz              every label of the scan on the picture grid (compressed; keys are the names
                                   of LABELS; bool as uint8 0 / 1)
      labels_fine/<id>.npz         the `_fine` labels, with --fine-labels
      labels_png/<name>/<id>.png   boolean and uint8 labels as pictures (0 / 255 or the value), with --png-labels
      networks/e<eye>_f<field>_p<preset number>...
                                   the four files of the network of a scene, with --keep-networks (the
                                   prefix that --networks reads first, 7.1)
      harness/<preset>__svc/           \
      harness/<preset>__inner_retina/   } one folder per slab, in the layout of the harness
      harness/<preset>__dvc/           /

`<id>` is `e<eye>_f<field>_p<preset number>_s<scan, 3 digits>` (the name of the field and the number of
the preset as 7.1 defines them; more than 1,000 scans per scene are a usage error), the eye padded with
zeros to
`--eye-digits` (default: the digits of the largest eye of the first command, at least 5; recorded in
`run.json`; a later command whose eyes need more digits is a usage error), so that identifiers sort by
eye whatever the size of a seed. One npz per scan instead of a file per label: about 8 files per scan
besides the harness folders, where version 1 had about 57.

**The columns of the two tables.** Format version 1 covers the columns, and version 2 named only groups
of them. `TABLES` of `dataset.py` is their one source (7.4); what this text fixes is below, and **the
full list with every type and unit is package 10's to write and is reviewed before the first data set
leaves the machine**, because a column that is changed afterwards is a new format version.

| Table | Columns that this text fixes | Type, unit |
|---|---|---|
| `scans.parquet` | `id`, `eye`, `field`, `preset`, `scan`, `seed` | text; whole number; text; text; whole number; the seed of the scan as text (a 64-bit word) |
| | `centre_x_mm`, `centre_y_mm`, `fixation_x_mm`, `fixation_y_mm`, `mirrored` | mm, in the engine's frame before the flip; bool |
| | one column for each of the fourteen settings of `Acquisition`, under its name; `settings_not_rendered` | as the record has them; the names joined by commas, empty in a data set of the whole chain (7.1) |
| | `events`, `strips`, `blinks` | JSON text, one column each: what the record of the shot holds |
| | `plateau_gain`, `white`, `beam_um`, `limited` | number (the unit V; the white of the shot); um; whole number |
| | the counts of the scene and of the shot, one column each, `segments_over_15um` among them, and `lumen_fraction_<slab>`, `lumen_unseen_<slab>` for every slab | whole numbers; shares |
| | `flow_solved`, `network_parameters` | bool (`meta["flow"]["solved"]`); the SHA-256 of 6.7 |
| | `run` | the digest of the run |
| `eyes.parquet` | `eye`, `mirrored`, the landmarks and the traits of `meta["anat"]` and `meta["traits"]` under their names, the counts of its networks | whole number; bool; mm and plain numbers |

No column holds a time, a path or a date (7.2, 7.4).

**The harness folders** (evaluation protocol, section 6; layout `octa-simset-1`), written by the closing
step. Each holds

    meta.json
    images/<id>.png              one en face picture per sample
    labels/all/<id>.png          every visible vessel, as pixels               (Giarratano policy)
    labels/large/<id>.png        large vessels only, as strokes                (OCTA-500 policy)
    labels/thick/<id>.png        the wider vessels as pixels                   (ROSE-1 thick_gt)
    labels/thin/<id>.png         centre lines, one pixel wide                  (ROSE-1 thin_gt)

with labels of the size of their picture, vessel where the value is above 127, the same stems in every
folder, and only the label folders of the tests the set is meant for:

| Folder | `slab` in meta.json | Picture | Label folders | Test of the harness |
|---|---|---|---|---|
| `<preset>__svc` | `svc` | slab `superficial` | `all` = `policy_all`, `thick` = `policy_thick`, `thin` = `policy_thin` | `giarratano`, `rose1_svc` |
| `<preset>__inner_retina` | `inner_retina` | slab `all` | `large` = `policy_large` | `octa500_3m` |
| `<preset>__dvc` | `dvc` | slab `deep` | `thin` = `policy_deep` | `rose1_dvc` |

`meta.json` has the keys `layout` ("octa-simset-1"), `name` (`vevocta_<first eight hex digits of the
digest of the run>_<preset>_<slab>`: the short name that the harness puts into its file names and tables;
it holds no name of a directory),
`pixel_size_um` (1000 `field_mm` / `export_pixels`), `device` (the preset's), `slab`, and `labels` (for each
folder one sentence on how the label was made, with the fitted numbers of 6.5 and the tag of the rule).

**Whole eyes on either side of the harness's cut.** The harness sorts the identifiers, takes the last
n_val = max(1, n // 10) of the n pictures for its threshold and trains on the rest
(`eval/code/simset.py`). Identifiers sort by eye, but the cut falls between two eyes only by luck (25 eyes
with 2 scans: the 23rd eye is on both sides). The closing step therefore chooses what goes into a harness
folder: the validation eyes are the last K = max(1, floor(E / 10 + 0.5)) of the E eyes; with v_all their
pictures and t_all the pictures of the other eyes, it writes v = min(v_all, floor(t_all / 9)) pictures
of the validation eyes and t = min(t_all, 9 v + 9) pictures of the others, leaving out the last scans
of the last eyes of each side. Then (t + v) // 10 = v and the cut lies between the two groups. A data
set with fewer than 9 pictures of training eyes gets no harness folder, with a note. `dataset.json`
lists, per folder, the training eyes, the validation eyes and the identifiers left out.

Pixel size: the harness resamples a set whose pixel is more than 5 % from the 9.87 um of its tests.
`angiovue_3mm` (9.87 um) and `plex_3mm` (10.0 um) are used as they are; `triton_3mm` (9.375 um, 5.015 %
away) and the 6 mm presets are resampled by the harness. Pictures must be at least 96 px on a side.

**A fifth test of the harness's reader gets no folder.** `eval/code/simset.py` lists, beside the four
tests of the table, `rose1_svc_dvc`: the thick and thin labels of ROSE-1 on pictures of both complexes
(`inner_retina`). By D23 its training folder would be `<preset>__inner_retina` with label folders
`thick` and `thin` made for the slab `all`; no policy of 6.5 is set for that slab (the two records are
of the superficial slab, and nobody has measured what the graders mark of the deep complex in such a
picture), so the command writes none, and `<preset>__inner_retina` carries `large` alone. Whoever wants
that test gives two records with the slab `all` through `--params` (7.1), each with a tag of its own.

The command does not call the harness (it is not part of the package). A test of the package checks the
folders against the rules above; the engineering judge's sets from both prototypes passed
`evaluate_simulated.py --check-only` after two things were added from outside, the wide vessels' centre
lines in `labels/thin` and a deep label, and both are part of the labels here.

**Version 3: which picture goes with which label** (D21 to D23; 3.9 has the slabs).

- A harness folder has **the slab of its test's pictures**. For `octa500_3m`, whose pictures are
  projections of the whole inner retina, that is the folder `<preset>__inner_retina` with the slab `all`,
  as the table has it (transfer check: trained on that slab instead of the superficial one, +11.8 (+8.6
  to +16.0) points in the rows and +3.5 (+2.5 to +4.9) at the graders' fraction, in every one of 16
  pairings; +0.9 with both marking equally much). A `__svc` folder carries no `labels/large`.
- `device` in `meta.json` is the name by which the harness knows the device of the preset
  (`Preset.device`); `labels` holds for each label folder one sentence with the record of its policy,
  its tag, and for `large` the state of its calibration: the record of `labels.CALIBRATIONS` whose
  digest of the preset, slab, pixel size and digest of the parameters of the networks are those of the
  folder, with its eyes and the version of the package that it was made with, or "not calibrated for
  these pictures: the cut is the start value of the specification" (6.7).

### 7.4 The rules of a data set of the package, carried over

- **Format version.** `octa.dataset.FORMAT_VERSION` = 1 covers file names, columns, units, pixel values,
  the names and definitions of the labels and the layout of the tree. A change to any of them is a new
  version, and the dictionary changes with it. `run.json`, `dataset.json` and the README name it.
- **One data dictionary, checked.** `TABLES` (the columns of `scans.parquet` and `eyes.parquet`: name,
  type, unit, meaning), `PICTURES` (every kind of picture file: folder, type, what a pixel value means),
  `LABELS` (`labels.py`) and `other_files()` are the one source of `DATA_DICTIONARY.md` and
  `labels.json`. `check_dictionary(out)` refuses a data set in which a table has a column, an npz a key or
  a directory a file that the dictionary does not describe, or the reverse; the closing step then leaves
  the data set without a README and raises. That holds for the files that the run wrote; a file that
  something else put into the directory is named in a note.
- **A README computed from the run.** Every number in it is computed from the rows or from constants of
  the modules. It says what the pictures are: simulated en face OCTA pictures of healthy eyes of a model,
  which presets, how many eyes and scans, the pixel sizes, the slab rules; for every fitted number of
  the presets and label rules used the real set it was fitted on, with its licence and citation (from
  `EVIDENCE` and `POLICY_EVIDENCE`; for ROSE the words of 4.4). And what they are not: not pictures of a
  device and not of a person; no disease; one capillary model and one instrument model whose known misses
  are listed (`dataset.KNOWN_MISSES`: the list of 8.6 as sentences of the module, held by a test to the
  count of items that 8.6 has); labels that are exact for the model, not gradings;
  not validated by ophthalmologists or trained graders. **New in version 3**, each as a sentence that
  the module builds from the run and that a test reads (T-DS7):
  - *the forms*: for every preset its law of a look, its count of looks and its other forms (3.15), and
    that no number of the preset is fitted: every one is published, derived, assumed or a start value
    (4.6); the lines of 4.7 that hold for the presets of the run (printed from `presets.NOT_CLAIMED`);
    and, where a preset of the run holds a form other than the one its numbers were set with (a change
    through `--params`), that no number of it was fitted under that form and that nobody has held such
    a picture against a real one (3.15);
  - *the labels*: that every label is drawn from the model's own vessels and none is read from a
    picture; for every policy label its record, its tag and that it is a start value which no training
    has used, except `large`, of which it says whether its cut was calibrated for these pictures (6.7)
    and that the rule was read off 140 real labels of the training part of OCTA-500: a gain of knowing
    how those graders label;
  - *the slabs*: which slab is for which test (7.3), and that a slab of Triton is cut as AngioVue's,
    against the published offsets (D16);
  - *the flow*: whether the networks carry a solved flow; if not, that every vessel is rendered as if
    its blood were fast, and that the slabs are then fuller than real ones (R2);
  - *the fields*: for a field off the fovea, that the capillary pattern was measured near the fovea
    only;
  - *what the pictures have seen of test data*: that numbers of `angiovue_3mm` (and those that other
    presets carry from it, by name) rest on statistics of all 39 scans of ROSE-1, nine of which are a
    test part, so that a result on the ROSE-1 test folder is not one on unseen data for a method that
    saw these pictures, until those numbers are measured again (the places that
    `presets.rests_on_all_scans(name)` gives are printed; the built test
    `test_the_numbers_that_rest_on_all_scans_of_rose_are_known` reads the same function from package C
    on, since a module cannot read a test); that numbers of the label rules rest on measurements over
    all pictures of their sets, the Giarratano regions 31 to 55 and the ROSE-1 test folder among them
    (those that `POLICY_EVIDENCE` marks, by name: 6.5), with the same consequence for both test parts;
    and that the validation
    parts of ROSE-1 and of the Giarratano regions are no cleaner than their training parts for pictures
    of a preset that was fitted on the whole development part.
- **Version.** `network.package_version()` without its local part; where `network.runs_as_installed()` is
  false the README and `dataset.json` say that the version is not that of the code that ran. No address
  of a repository and no commit.
- **No path of the machine.** The command is recorded as `octa_dataset OUTPUT_DIRECTORY --eyes ...`,
  with `OUTPUT_DIRECTORY`, `NETWORKS_DIRECTORY` and `PARAMS_FILE` in place of paths, as `vessel_dataset`
  writes it.
- **What a recipient computes with is tested as written.** The formulas and lines of code of the README
  are run by a test, and the units and codes of the dictionary are read from its sentences and held
  against the files (T-DS5).
- The command reads no real picture and writes none.

`setup.py` gets an entry point with the package that builds its module: `octa_dataset` with package 10,
`vnv_octa_fit` with package 9, `vnv_octa_report` with package 11b (none exists in the built core, and
`tests/test_packaging.py` starts every console script that is declared, so none is declared before its
module is there). The package gains no data file (presets and policies are code), so `PACKAGE_DATA` and
`MANIFEST.in` do not change; every dependency of 1.1 is a declared requirement already.

## 8. Targets

There is no composite realism score and none is to be added: every number below is a diagnostic with its
own definition, and realism is judged by a blind panel (8.7). A target measured on real pictures is
measured on rendered pictures by the same code: `vnv/octa_measures.py`, a port of the measuring judge's
`measures.py` with its 74 checks on synthetic pictures (built: work package 0), and for the measures at
equal length of line `vnv/octa_continuity.py` (8.8; work package 11a). `vnv_octa_report` (work package 11b)
prints the tables of this section for eight eyes of the capillary model and the real sets that are in
the cache. What the data sets are for is tested outside the package, by the harness: 8.9.

### 8.1 Definitions and tolerance

V is the plateau of wide vessels of the superficial picture of a scan (median along the centre lines of
connected bright structures at least 3.2 px and 35 um wide and 250 um long); every brightness is a share
of V, also in deeper slabs. Capillary ridges: centre lines of thin bright lines (Hessian at 1 px, curvature
below -0.05 V per px2, at least 60 um long, away from wide vessels and the zone). Beading: coefficient of
variation of the brightness along a ridge. Grain: the same along the centre line of a wide vessel over
pieces of 240 um after a straight line is taken off. Gap: the darkest value within 60 um beside a ridge.
Fixed rule: a pixel is vessel if the picture smoothed by 0.5 px is above 0.35 V; from that mask the density,
the length of the skeleton per area, the distance of background pixels to the nearest vessel and the area
of the avascular zone. Copy: (deep on a wide superficial vessel - deep beside it) / (superficial on it -
superficial beside it); "on" is the cores of the wide vessels of the superficial picture, "beside" the
pixels 40 to 100 um from their outline, and the two grey levels of the deep slab are targets of their own.
Plateau against width: over the 100 um pieces of the wide vessels of a set, the slope of the plateau of a
piece over V of its picture against its width at half height, per 10 um. Ring: the pixels between 1 and 2
inscribed radii of the zone from its centre. Line event: a row or column that is brighter or darker than
its neighbours by more than 5 robust SDs and 0.03 V in more than 65 % of its pixels, or a break in the
correlation of consecutive lines by more than 6 robust SDs and 0.15. The full definitions are sections 1.4
and 7.1 of `measure.md`.

**Tolerance**, one rule for every target on real pictures (the judge's "near"): the median over the rendered
pictures of at least eight eyes lies within two robust SDs of the real pictures (quartile range / 1.349,
and at least 5 % of the real median) or within 10 % of the real median. A rate of line events is near if
it lies within two standard errors of the difference from the real mean. Bench targets carry their own
tolerance.

**Which real pictures.** OCTAGON, AROMA (graded Good) and the Edmond controls whole; of ROSE-1 the training
folder (30 scans) and of the Edinburgh regions the first 30, as 4.3 says. The tables that the two judges
measured (the first tables of 8.3 and 8.4) are over all 39 ROSE-1 scans and all 55 regions and say so;
the tables of the final chain (3.7, 3.9) have the training folder. The medians of the two differ little
(ridges 0.556 and 0.563, beading 0.177 and 0.176, density 0.314 and 0.326, share of black pixels of the
zone 0.397 and 0.373, deep ridges 0.667 and 0.677; most in the correlation of the two slabs, 0.148 and
0.175), so no judgement of this text hangs on which is quoted; the rule is kept all the same.

**Which rendered pictures.** "Thin" and "export" are the two prototypes on the designs' networks (measuring
judge). The chain of version 1 (E3, E6) is no longer the chain of this specification, and its numbers are
left out of the tables below; where a sentence still quotes it, it says "version 1 chain". The final
chain at its start values (A4: one or two eyes, three seeds, saturated flow; not the eight eyes that the
tolerance asks for) is in the tables of 3.7 and 3.9 and below. A dash: not run.

**As built, and the real numbers corrected** (version 3).

- *V is read, not given.* The plateau V of the measures is the median grey of the cores of wide vessels
  (`vnv/octa_measures.py`). It is not the unit V of the chain (3.7): the median along a grainy plateau
  lies below its mean, at 0.97 to 0.98 of the unit on the synthetic network (grey 190 at a white of
  1.30) and 0.95 on a network with real surfaces; a test holds the ratio between 0.94 and 1.0 with
  speckle and at 1.0 within 0.01 without. Every brightness "over V" of this text, real or rendered, is
  over the measured V.
- *The measures.* `measure_scan(pictures, um, valid)` gives 123 numbers of a scan (`QUANTITIES`: 118 of
  a superficial picture, 111 of a deeper slab); `spread`, `near`, `distance` and `rate_near` are the
  rule of the tolerance above; `LEAST_EYES` = 8 names the count that the rule is meant for and is not
  enforced. Known biases of the readings, the same for real and rendered pictures because both have one
  grid: a ridge is read 3 to 5 % under its true peak, a skeleton is up to 8 % longer than the line it
  follows, the grain over pieces of 24 pixels is low for slow grain. No number has been compared by the
  rule on eight eyes yet.
- *The real numbers of `angiovue_3mm`, on the training folder.* Version 2 quoted, where it named
  ROSE-1 as the target of A3, medians over all 39 scans, nine of which are a test part: ridges over V
  0.556, grain of wide vessels 0.098, skeleton 13.8 mm/mm2, median grey 0.235 V. Over the 30 scans of
  the training folder, by the same file of the measuring judge (continuity check, its section 1.4):
  **0.563 (SD 0.050), 0.099 (0.025), 14.0 (3.0), 0.239 (0.030)**; the dimmest tenth of the ridges 0.410
  (0.044), their beading 0.176 (0.007), their width 20.9 (0.7) um, the width of wide vessels 42.7 (5.5)
  um. These are the numbers that a target of A3 is from now on; the tables of 8.3 and 8.4 keep the
  judges' columns as they were measured and say "all 39" there. The means of the same 30 scans by the
  forms experiment's measures are a little other (ridges 0.550, grain 0.103; 8.8), and the grain of wide
  vessels is not known to better than 0.02: it is 0.097 on the 20 scans of the forms experiment's fit
  list and 0.116 on the 10 of its check list (forms check), and 0.104 and 0.098 on the fit part (25
  scans) and the check part (5 scans) that 4.3 names. Step 0 of the fit (4.3) measures all of them again
  with the package's own code, on the fit part, and the four statistics of the cost on both parts.

### 8.2 Bench (phantoms; no real picture)

`octa_measures.BENCH` holds the eight published numbers with their tolerances, and the phantoms and
readings by which a renderer is held against them: long straight round vessels side by side, level in a
flat retina, as a network of the exchange format (`parallel_vessels`: the vessels stand in the order of
their lumens from the smallest x), read as each study read its pictures. Version 2 had the bench of the
version 1 chain and said that work package 5 would run B1 to B5 once. That run is the last column: the
built core, with `angiovue_3mm` unless another device is named (the documentation step of the build;
`docs/validation.md` of the branch, section 7.3; confirmed to the last digit by the second review). A
bench number depends on which of smoothing, speckle and the processing of the software it is read with,
and the column says which.

| # | Target | Published | Tolerance | Thin | Export | The built core |
|---|---|---|---|---|---|---|
| B1 | Mo 2016: width between the steepest points (picture enlarged eight times) less the lumen, weighted to the lumens of that study (3.6 to 38.7 um, mean 14.2 um) | +5.7 um | +/- 0.8 um | phantoms +5.0 to +5.5 (E1); in the eye +5.1 | phantoms +6.2 to +6.6; in the eye +8.8 | +6.9 um without speckle (0.4 outside); **+5.9 um with speckle: met** (three seeds, pieces of 100 um); +6.3 um without speckle and without `smooth_px` |
| B2 | the same, slope against the lumen | none found | at most 0.1 um per um | -0.30 to -0.38 (E1) | -0.15 to -0.17 on phantoms | -0.14 without speckle, -0.24 with it, -0.07 without `smooth_px`: **not met** with the smoothing of the preset (a thin vessel is widened more than a wide one: +10.9 um at 3.6 um and +5.8 um at 38.7 um without speckle) |
| B3 | Su 2016: channels of 8, 12, 24, 32 um against 64 um, at a sampling step of 11.5 um | 0.768, 0.837, 0.934, 0.945 | +/- 0.05 | 0.710, 0.791, 0.898, 0.934 | 0.614, 0.721, 0.875, 0.924 | 0.713, 0.810, 0.919, 0.949 without `smooth_px` (the channel of 8 um 0.005 outside, the others met); 0.607, 0.714, 0.876, 0.922 with it (only the channel of 32 um met) |
| B4 | Su 2016: plateau of the 64 um channel at sampling steps of 17.4 and 23.0 um over that at 11.5 um | 0.892, 0.838 | +/- 0.05 | 0.988, 0.983 | 0.969, 0.935 | 0.984, 0.966 without `smooth_px`; 0.967, 0.929 with it. **Not met** |
| B5 | Yao 2021: Otsu width less lumen, 30 to 75 um, 10 um sampling, on a PLEX Elite (`plex_3mm`) | +4.7 um (4.0 to 5.4) | within 1 um | +3.8 clean, -1.0 with noise | +7.9, +7.7 | +5.8 um without speckle (0.1 outside); **+4.5 um with speckle and `processing` 0: met**; +2.2 um as the preset shows a picture: **not met** (the local background and the row offsets narrow a wide vessel in this reading, from +3.3 um at 30 um to +0.8 um at 75 um) |
| B6 | Gao 2016: mean background against signal strength (S 767 to 1217 over S 1067) | 0.55, 0.59, 0.80, 1.20, 1.41: the line of the paper with its floor below S of about 900 | +/- 0.05 | 0.20 to 0.27 at the low end, 1.21 to 1.34 at the high end | the line without the floor | not run: the core has no static noise and no reflectance (package 6; the line with the floor by construction, 3.9) |
| B7 | Gao 2016: SD over mean of the background at S 917, 1067, 1217 | 0.59, 0.39, 0.31 | +/- 0.1 | falling, but 0.76 to 1.66 at S 917 and 0.48 to 0.94 at S 1217 | 0.64 to 0.70, flat | not run; flat by construction: **not the chain** |
| B8 | flow response: a vessel whose red cells move at 0, 0.1, 0.3, 1 mm/s over the same vessel saturated (A3) | 0, 0.54, 0.90, 1.00 (the rule of 3.3) | +/- 0.03 | 0, 0.56, 0.92, 1.00 | 1.0 at every speed (reads none) | 0.000, 0.537, 0.901, 1.000: met; the rule read back through the chain, not a measurement |

What the bench says of the core. `smooth_px` stands for the blur of a living eye beyond the beam, which a
chip does not have: without it the law that was fitted on the chip gives the channels of the chip, the
thinnest a little low. The smoothing also adds to what widens a thin vessel more than a wide one. Speckle
narrows what Mo's rule reads of a wide vessel and leaves a thin one as wide, so with speckle the mean is
right and the slope is worse. Nothing was changed in the chain to meet a number of this table. The fit
reports the bench beside its statistics where a step moves it: B1 to B3 with step 1, B5 with step 4
(4.3). The Otsu reading takes 0.09 GB per mm2 of field (3.14).

### 8.3 What the instrument decides

The fits of 4.3 work on these and on nothing else. First the judges' measurement of the two prototypes,
superficial slab at 3 mm. Real: median (quartiles) over all 39 ROSE-1 scans, 36 OCTAGON eyes, 109 AROMA
scans.

| # | Quantity | A3 real (ROSE-1, all 39) | thin / export | T3 real (OCTAGON) | thin / export | P3 real (AROMA) | thin / export |
|---|---|---|---|---|---|---|---|
| I1 | wide vessels, width at half height (um) | 42.2 (40.9 to 44.7) | 41.9 / 44.1 | 42.5 (41.3 to 47.3) | 40.9 / 42.8 | 44.0 (41.0 to 49.8) | 41.2 / 47.0 |
| I2 | wide vessels, edge 10 to 90 % (um) | 20.2 (19.4 to 21.6) | 20.8 / 21.3 | 19.4 (18.4 to 20.4) | 20.2 / 18.7 | 21.9 (20.1 to 23.4) | 20.7 / 20.6 |
| I3 | grain of wide vessels (CV) | 0.098 (0.092 to 0.107) | 0.144 / 0.097 | 0.062 (0.056 to 0.071) | 0.082 / 0.070 | 0.076 (0.066 to 0.086) | 0.137 / 0.083 |
| I4 | capillary ridges, width at half height (um) | 20.9 | 20.7 / 19.7 | 20.0 | 21.4 / 18.6 | 22.4 | 23.6 / 21.6 |
| I5 | capillary ridges over V | 0.556 (0.512 to 0.575) | 0.450 / 0.702 | 0.513 (0.494 to 0.525) | 0.485 / 0.590 | 0.514 (0.488 to 0.536) | 0.531 / 0.652 |
| I6 | dimmest tenth of the ridges over V | 0.407 | 0.261 / 0.577 | 0.390 | 0.303 / 0.476 | 0.385 | 0.298 / 0.536 |
| I7 | beading of the ridges (CV) | 0.177 | 0.173 / 0.116 | 0.159 | 0.119 / 0.124 | 0.171 | 0.182 / 0.106 |
| I8 | gap beside a ridge over V | 0.135 (0.126 to 0.143) | 0.072 / 0.161 | 0.159 (0.149 to 0.168) | 0.126 / 0.168 | 0.073 (0.066 to 0.079) | 0.073 / 0.114 |
| I9 | avascular zone: mean and SD over V; share of black pixels | 0.024, 0.033; 0.397 | 0.005, 0.021; 0.833 / 0.037, 0.045; 0.322 | 0.027, 0.040; 0.335 | 0.034, 0.040; 0.216 / 0.028, 0.040; 0.351 | 0.108, 0.048; 0.008 | 0.100, 0.066; 0.069 / 0.102, 0.077; 0.119 |
| I10 | share of black pixels of the picture | 0.019 | 0.032 / 0.011 | 0.018 | 0.005 / 0.016 | 0.201 | 0.104 / 0.154 |
| I11 | autocorrelation along rows at 1 px | 0.735 | 0.824 / 0.756 | 0.760 | 0.854 / 0.774 | 0.761 | 0.822 / 0.794 |
| I12 | share of the variance in whole rows | 0.0045 | 0.0040 / 0.0052 | 0.0100 | 0.0053 / 0.0207 | 0.0003 | 0.0164 / 0.0012 |
| I13 | line events per picture, rows; columns | 0.31; 0.33 | 0.39; 1.00 / 0.33; 0.39 | 0.97; 0.06 | 0.33; 0.39 / 2.11; 0.06 | 0.58; 0.06 | 0.50; 0.06 / 0.33; 0.00 |
| I14 | of the row events: bright; breaks | 0.08; 0.23 | 0.33; 0.06 / 0.28; 0.06 | 0.78; 0.17 | 0.33; 0.00 / 1.28; 0.83 | 0.00; 0.58 | 0.06; 0.44 / 0.00; 0.33 |

The deep slab, with the device's removal of projections (A6: without):

| # | Quantity | A3 real | thin / export | T3 real | thin / export | P3 real | thin / export |
|---|---|---|---|---|---|---|---|
| I15 | capillary ridges over V | 0.667 | 0.480 / 0.694 | 0.624 | 0.305 / 0.582 | 0.382 | 0.336 / 0.656 |
| I16 | 99th percentile (grey) | 203 | 128 / 184 | 215 | 95 / 202 | 125 | 88 / 174 |
| I17 | beading of the ridges (CV) | 0.190 | 0.147 / 0.119 | 0.174 | 0.139 / 0.129 | 0.215 | 0.188 / 0.112 |
| I18 | (ridge - gap) / ridge | 0.708 | 0.578 / 0.636 | - | - | - | - |
| I19 | correlation with the superficial slab outside the zone | 0.148 (0.042 to 0.224) | 0.085 / 0.100 | 0.269 | 0.276 / 0.127 | -0.017 | 0.066 / 0.041 |
| I20 | copy of wide superficial vessels | -0.051 (-0.122 to 0.080) | 0.006 / 0.022 | -0.005 | 0.121 / 0.047 | -0.018 | 0.007 / -0.044 |
| I21 | without removal (Edmond, 6 mm): copy; correlation | 0.482; 0.320 | 0.659; 0.618 / 0.291; 0.350 | | | | |

Two targets that version 1 did not have (the attack's faults 2 and 6):

| # | Quantity | A3 | A6 | T3 | T6 | P3 | P6 |
|---|---|---|---|---|---|---|---|
| I22 | grey level of the deep slab on wide superficial vessels; beside them (with removal; A6 without). Real | 60; 71 | 120; 55 | 85; 86 | 70; 78 | 27; 31 | 55; 47 |
| | final chain (3.9) | 67 to 75; 77 | 116; 59 | 70 to 80; 83 to 89 | 67; 67 | 22 to 24; 26 to 32 | 30; 39 |
| I23 | plateau of wide vessels against their width, V per 10 um. Real (3.11) | -0.015 | -0.027 | +0.012 | +0.005 | -0.030 | -0.015 |
| | final chain (3.11) | not readable on one network | +0.001 | not readable | +0.002 | not readable | -0.001 |

**The final chain against these targets**, at the start values of the six presets: the tables of 3.7
(I1 to I8 and I11: widths, grain, ridges, dimmest tenth, beading, gap, autocorrelation, with V and the 99th
percentile) and of 3.9 (I9 and I10: the zone and the black pixels; I15 to I17, I19 to I22: the deep slab),
each with the real median beside it and a star where the rendered value is not near. In short: near on
every preset: I1, I4 (widths); near on all but one or two: I5, I6 (ridges), I9 on AngioVue and Triton,
I20, I22; not near on several: I7 (beading: 0.02 low at 3 mm), I3 (grain: high on T6, P3, P6), I8 on the
PLEX presets, I10, I19 on Triton, I23 on AngioVue and Triton. Not run in the final chain: I2 (edges),
I12 to I14 (rows and line events: A6 ran the breaks of A3 alone), I18.

### 8.4 What network and instrument decide together

Never fitted on (4.3). ROSE-1 is not a sample of healthy young eyes and the two real AngioVue sets differ by
a factor of 1.6, so the first row is a range, not a point. The column "Version 1 chain" is E3 (A3, flow
response off unless said) and E6 (T3, P3, flow response on with the designs' slow speeds).

| # | Quantity | Real | Thin | Export | Version 1 chain |
|---|---|---|---|---|---|
| N1 | A3 superficial: median grey over V | 0.235 (ROSE-1); 0.323 (Edinburgh regions) | 0.144 | 0.389 | 0.24 to 0.27; with the flow response on slow speeds 0.20 to 0.21 |
| N2 | A3 superficial: density by the fixed rule | 0.314 (0.269 to 0.339); 0.472 | 0.213 | 0.548 | 0.38 to 0.40; 0.34 to 0.35 |
| N3 | A3 superficial: skeleton (mm/mm2) | 13.8 (11.0 to 15.0); 22.3 | 8.1 | 25.1 | 17.8 to 20.9; 16.2 to 16.7 |
| N4 | A3 superficial: area of the zone by the fixed rule (mm2) | 0.510 (0.367 to 0.597) | 0.888 | 0.292 | 0.26 to 0.30; 0.28 to 0.40 |
| N5 | A3 both complexes: median over V; density; skeleton | 0.335; 0.488; 22.7 | 0.352; 0.504; 22.2 | 0.646; 0.813; 27.9 | 0.44 to 0.46; 0.66 to 0.68; 29 to 31. With the flow response 0.39 to 0.42; 0.57 to 0.62 |
| N6 | A3 deep: density; skeleton | 0.402; 20.3 | 0.235; 11.7 | 0.589; 27.8 | - |
| N7 | T3 superficial: median over V; density; skeleton | 0.262; 0.335; 15.7 | 0.193; 0.227; 9.0 | 0.308; 0.463; 25.3 | 0.21 to 0.23; 0.36 to 0.37; 16.3 to 17.6. Flow response off: 0.30; 0.45; 22.5 |
| N8 | T3 deep: median over V; density; skeleton | 0.287; 0.401; 20.7 | 0.081; 0.019; 1.0 | 0.312; 0.460; 27.1 | 0.23 to 0.29; 0.39 to 0.45; 20.7 to 22.9 |
| N9 | P3 superficial: median over V; density; skeleton | 0.205; 0.283; 12.0 | 0.137; 0.169; 6.4 | 0.364; 0.523; 26.1 | 0.22 to 0.24; 0.31 to 0.34; 13.3 to 14.6 |
| N10 | P3 deep: density; skeleton; area of the zone (mm2) | 0.068; 2.9; 1.33 | 0.017; 0.7; 7.0 | 0.536; 27.7; 0.49 | 0.07 to 0.11; 4.3 to 5.7; 0.67 to 0.91 |
| T-S | fall of vessel density with the signal strength of the scan | 0.4 to 0.5 % per unit of the signal strength index (research file) | none | none | none: **neither prototype, not the chain** |

The final chain at its start values (A4; eyes 2001 / 57 at 3 mm, eye 2001 at 6 mm; saturated flow; real:
A3 on the training folder), superficial slab:

| Quantity | A3 real | A3 chain | A6 real | A6 chain | T3 real | T3 chain | T6 real | T6 chain | P3 real | P3 chain | P6 real | P6 chain |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| median grey / V | 0.239 | 0.243 / 0.265 | 0.243 | 0.250 | 0.262 | 0.255 / 0.265 | 0.275 | 0.278 | 0.205 | 0.282* / 0.280* | 0.455 | 0.450 |
| density, fixed rule | 0.326 | 0.399 / 0.421 | 0.291 | 0.317 | 0.335 | 0.369 / 0.393* | 0.334 | 0.348 | 0.283 | 0.395* / 0.393* | 0.677 | 0.728 |
| skeleton, mm/mm2 | 14.0 | 19.1 / 21.0* | 8.1 | 9.8 | 15.7 | 17.3 / 19.7* | 9.4 | 8.8 | 12.0 | 17.5* / 18.1* | 30.4 | 31.5 |
| area of the zone, mm2 | 0.51 | 0.48 / 0.78 | 0.56 | 0.62 | 0.32 | 0.50* / 0.79* | 0.95 | 0.63 | 0.28 | 0.29 / 0.51* | 0.20 | 0.07 |

and the slab of both complexes of A3:

| Quantity | A3 real | A3 chain |
|---|---|---|
| median grey / V | 0.345 | 0.487* / 0.514* |
| density, fixed rule | 0.506 | 0.716* / 0.723* |
| skeleton, mm/mm2 | 23.8 | 29.6 / 28.5 |

With saturated flow the 3 mm slabs of the final chain are 10 to 40 % too full by the fixed rule on every
device, and the slab of both complexes by 40 %, as in version 1 (R2); the 6 mm slabs are near (A6, T6, P6
within 10 % in density), and P6, which version 1 could not explain (ridges 0.59 against 0.72, density
0.50 against 0.68), is near on ridges, median, density and skeleton: its wide vessels no longer lift V.
The area of the zone by the fixed rule follows the eye more than the instrument (0.48 and 0.78 mm2 on the
two eyes of A3).

The 6 mm presets, real medians of the superficial slab (the targets of the final chain's columns in 3.7):

| Quantity | A6 (Edmond) | T6 (OCTAGON) | P6 (AROMA) |
|---|---|---|---|
| ridges over V; dimmest tenth | 0.492; 0.361 | 0.512; 0.384 | 0.718; 0.586 |
| beading; grain of wide vessels | 0.164; 0.086 | 0.151; 0.053 | 0.173; 0.107 |
| wide vessels and ridges at half height (um) | 64.9; 30.1 | 78.0; 33.0 | 57.0; 22.7 |
| median over V; density; skeleton | 0.243; 0.291; 8.1 | 0.275; 0.334; 9.4 | 0.455; 0.677; 30.4 |
| line events, rows; columns | 0.34; 0.51 | 1.31; 0.03 | 0.54; 0.00 |

### 8.5 Spread and labels

- V1: the nine ratios of 5.3 between 0.67 and 1.5, per preset, on one randomised scan of each of at least
  30 eyes. Not run.
- V2: labels within 0.2 pixel of the picture (6.1). Thin volume: 3.9 px in displaced rows; export: 0.14.
  Not run in this chain; the reduction rules of 6.1 are symmetric about the A-scan by construction.
- V3: `visible` against a threshold detector over 20 noise seeds: Dice at least 0.90 in the superficial and
  in the deep slab. Thin volume 0.86 and 0.49; export 0.94 and 0.94; version 1's rule in the final chain
  0.94 to 0.95 and 0.82 to 0.89; the rule of 6.4 0.946 to 0.949 and 0.931 to 0.946 (A5: A3, three
  configurations, the label on the picture grid). **Met** where it was run.
- V4: each policy label of 6.5 on the eight eyes: pixel fraction within the quartiles of the public labels
  of the training part, mean length within 15 %, stroke within 0.2 px, the ring of the deep label within
  10 px at its three percentiles; the length of `policy_thin` outside `policy_thick` and inside it each
  within 15 % of the public 4.7 mm/mm2; and the spread between pictures: the SD over the pictures of the
  length of `policy_thin` and of the pixel count of `policy_deep` within 0.67 to 1.5 of the public SD.
  **Neither prototype, and not run in this chain**: every fraction of the export prototype is 34 to 65 %
  above the public one, the thin volume has no deep label, the export prototype's is not a ring.
- V5: of the visible pixels that are more than half artery lumen at least 95 % are labelled artery, and
  the same for veins. Thin volume 78 % and 80 %; export 94 % and 82 %. Not run.
- **Version 3.** The real numbers of V4 are those of the training parts in the table of 6.5 (the round 2
  set maker's measure; version 2 had the engineering judge's on all pictures of each set), and an amount
  of a line label is compared by the area that the harness scores, the lines grown by a pixel (6.3). For
  `policy_large` V4 holds what the calibration of 6.7 reports and does not tune: on the round 2 renderer
  a label at the graders' cut marks 1.21 times their length and 0.082 to 0.084 of a picture for their
  0.0657. Where V4 names the public 4.7 mm/mm2 of thin line on and off the thick label, the training
  part has 5.5 and 4.5 by that measure (10.0 mm/mm2 of lines, 4.5 of them off the thick label), and the
  percentiles of the ring are those quoted in 6.5 until they are measured again. None of V1 to V5 has
  run in the built core: it has no labels and takes no drawn scan.

### 8.6 What is not met, in one list

What neither prototype met, and where the final chain stands on each (A4 unless said):

1. Capillaries against wide vessels and the fullness of a slab at once (I5, I6, N1, N2, N7, N9): the ridges
   are near on five presets and at the edge on T3; the 3 mm slabs are too full with saturated flow.
   **Open** (R2).
2. Beading of capillaries and grain of wide vessels together (I3, I7): the thin volume has the first, the
   export prototype the second. The final chain is at the edge on both on AngioVue (beading 0.02 low at
   3 mm), and on no one-volume preset has both. **Open** (R6).
3. The slab of both complexes together with the single slabs (N5). **Open.**
4. The deep slab of Triton and of PLEX Elite by one rule (N8, N10): met with a slab rule per device (D16);
   the deep slabs of AngioVue and Triton are still too full.
5. Share of black pixels of the picture (I10): near on A3, T3, T6; half the real share on P3, far too few
   on A6 and P6. **Open** (fit steps 4 and 5).
6. Texture of the deep slab: its beading is 0.02 to 0.04 low on AngioVue and Triton (I17); I18 not run.
7. The mix of bright lines, dark lines and breaks (I13, I14): the breaks of a merged device are in reach
   with strips (A6); Triton's start values give too many bright lines (X6). **Open** (fit step 7).
8. Bench: B2, B4, B5, B7. **Open, and nothing here mends them.**
9. T-S: loss of capillaries with signal strength. **Open.**
10. The public label numbers (V4). **Not run.**
11. The panel (8.7).

New in version 2, found by the attack:

12. The plateau of a wide vessel against its width (I23): the chain is flat; real AngioVue and PLEX fall,
    real Triton rises. On PLEX a local background gives the fall; on AngioVue and Triton **open** (R6).
13. The correlation of the deep with the superficial slab after removal on Triton (I19: 0.03 to 0.06
    against 0.24 to 0.27). **Open.**
14. The removal residue of P6 (I22: grey 30 against 55 on wide vessels). **Open** (fit step 6).

New in version 3: found by the bench on the built core (8.2) and by the experiments on continuity and
forms. Items 15 to 17 and 21 are the instrument's; 18 to 20 are of network and instrument together.

15. Bench B2 (the widening of a vessel against its lumen) with the smoothing of a preset, B4 (the
    plateau of a wide channel against the sampling step), B3 for the thin channels once `smooth_px`
    acts, B5 as `plex_3mm` shows a picture. **Open, and nothing here mends them**; the fit reports them
    (4.3).
16. The edge of wide vessels (I2): 0.5 to 1.9 SD too sharp under every form on the three check parts
    of the forms experiment, on layouts that give a wide vessel one lumen. **Open**; not to be bought
    with `smooth_px` (D11).
17. The width of capillary ridges on real layouts: 0.9 to 1.7 um too narrow on tracer layouts under
    every form at the presets' smoothing (Triton check eyes 1.3 to 1.6 um; on the hand layouts of the
    AngioVue check regions 0.9 and 1.35 um at the published constant); 0.55 um of it is the tracer's
    choice of lines. Beam or blur: **open** (D5, 3.15).
18. **Rendered beds are too closed, real ones open** (8.8): at equal length of line the closed share
    of a rendered superficial slab is 0.26 to 0.42 on networks of the capillary model's third round
    where real slabs have 0.08 (ROSE-1 training folder) and 0.14 (OCTAGON), under every form of the
    instrument that was tried. By the continuity check the open look of a real bed needs three things
    (the display of the export, an instrument that breaks and dims a capillary more than this chain
    does, and a superficial slab that holds less than the networks hold), and how much of the gap is
    the network's and how much the instrument's is not separated by any checked experiment (8.8). No
    form of the instrument that was tried closes it, and the forms that open the bed do it in part by
    dimming capillaries (3.15). **Open; not to be fitted on** (4.3).
19. The beading of capillaries on networks: 2.7 to 2.9 SD low by the judge's measure with the forms of
    the presets (0.156 for 0.176 on the AngioVue, 0.138 for 0.159 on the Triton; four eyes, one seed).
    The forms check's reading, a hypothesis as to the cause: a real layout carries most of its beading
    without any speckle (58 % on regions and 85 % on Triton scans: the numbers of the forms
    experiment's first stage, not made again), and a network has less of it. What the rendering of a
    network keeps of its beading with the speckle off has been measured by nobody; package 11b
    measures it on the report eyes. Item 2 above, with a cause proposed and not shown: **open**.
20. The floor between the lines of a real bed (3.9; question 13): unchecked.
21. What differs between two scans of one eye beyond noise and settings (3.13). **Not modelled.**

### 8.7 The blind panel

Scored in `panel.md`: 72 tiles (24 real, 24 of each prototype; two devices, two slabs, three capillary
designs), three AI vision raters. Mean probability of being real: real 90.2, thin volume 6.4, export 4.9;
scored above 50: 72 of 72, 0 of 72, 0 of 72 ratings. By slab (real / thin volume / export): superficial
92.0 / 7.8 / 5.5; deep 88.4 / 5.1 / 4.4. By device and slab: Triton superficial 93.4 / 11.3 / 8.0, Triton
deep 92.2 / 6.1 / 6.2, PLEX superficial 90.5 / 4.2 / 2.9, PLEX deep 84.7 / 4.2 / 2.7. Paired on the same
network, the thin volume is 1.5 points above the export prototype (SD 1.9; 19 of 24 pairs), which rests on
one rater.

What it supports: neither prototype passes for real on any device, slab or design, and the raters see it
at once; the faults they name are, for the picture: a bed too dim or missing (thin volume, 23 of 24 tiles)
or too bright and dense (export, 12), stripe noise (thin volume on PLEX, 12), full-width hairlines (11 and
5), pearls on wide vessels (9 and 6), smooth grey ghosts of trunks in the deep slab (4 and 12); for the
vessels: closed cells (14 and 23), which is the network's. What it does not support: a choice between the
two prototypes (1.5 points on a scale where both stand at 5), any statement about ophthalmologists or
trained graders, about AngioVue (no tile, its real pictures being restricted), or about this chain, which
no panel has seen. A next panel needs tiles of the chain on networks of the capillary specification, the
restricted device shown to raters only if the terms allow it, and a control that separates network from
instrument (a real network cannot be had; so: one network through both the chain and one prototype).

**Since version 2** no panel has judged a picture, and none has seen this chain. Where an experiment of
this version says how pictures look (the renderer update's sheets, the transfer report's sheets), that is
the reading of one AI vision model and is quoted nowhere in this text as a judgement. The network side
has changed since the panel (the pattern of the capillary specification's third round; a drawn table),
and the instrument's forms are open (3.15): a next panel is of use when the joint fit of 4.3 has run, on
tiles that hold one network under two forms of the instrument as well as two networks under one.

### 8.8 How open a bed is: measures at equal length of line (new in version 3)

A rater of the panel's kind counted closed cells at a fixed share of white, and at a fixed share of white
a picture with dimmer capillaries shows fewer lines and so fewer closed cells: the number is a switch on
brightness. The continuity experiment therefore built measures that do not hang on one threshold
(`octa/continuity/real/code/cont_measures.py` and `tracer.py`, with 58 checks on synthetic pictures; the
check ran them again and planted answers of its own), and its check and the forms check read every
picture **at equal length of line**: at the cut that leaves 15 mm/mm2 of line. They are ported as
`vnv/octa_continuity.py` (work package 11a), with the same rule as the measures of 8.1: no function knows
whether a picture is real.

Definitions (the code's). W is the 99th percentile of the grey of the picture; a cut c is the grey c W.
A **crest** is the centre line of anything line-like in the picture smoothed with a Gaussian of 10 um,
thinned to a pixel, with no cut on brightness; the **line set** S(c) the crest pixels at least c W
bright, its length counted as 6.3 counts a line. The **cut for 15 mm/mm2** is the c at which S(c) has
that length per area. At that cut: the **closed share** is the share of the dark ground (pixels below
the cut) that lies in closed cells (4-connected dark components that do not touch the frame, of 265 to
66,000 um2); **free ends per mm** the pixels of S(c) with one neighbour, per mm of line; a **run** a
stretch of a strand (a crest followed straight on through junctions) that stays above the cut, and
the **run weighted by length** the run that holds a random point of the visible line; the **depth of a
gap** the mean brightness of a stretch below the cut between two runs over that of the strand beside
it; the **share of the largest piece** the length of the largest connected piece of S(c) over the
whole. The **floor level** is the median over the region of the 20th percentile of the lightly smoothed
picture in windows of 5 x 5 pixels, over W. The **beading along strands** is the SD over the mean of the
brightness less its running mean over 9 pixels, on strands of 15 pixels and more.

Real pictures, superficial slab at 3 mm: mean (SD between pictures), as the forms experiment measured
them and as its check used them. ROSE-1: the 30 scans of the training folder, numbers only.

| Quantity | T3 real (OCTAGON, 36 eyes) | A3 real (ROSE-1 training folder, 30 scans) |
|---|---|---|
| cut for 15 mm/mm2 (W) | 0.339 (0.025) | 0.318 (0.042) |
| at that cut: closed share | 0.144 (0.047) | 0.080 (0.035) |
| at that cut: free ends per mm | 24.0 (1.9) | 19.9 (1.5) |
| at that cut: depth of a gap | 0.649 (0.013) | 0.598 (0.019) |
| at that cut: run, weighted by length (um) | 165 (20) | 186 (24) |
| at that cut: share of the largest piece | 0.099 (0.044) | 0.110 (0.036) |
| floor level (W) | 0.173 (0.014) | 0.141 (0.016) |
| judge's beading (8.1) | 0.159 (0.008) | 0.176 (0.007) |
| beading along strands | 0.181 (0.008) | 0.199 (0.011) |
| capillary ridges over V; V over W | 0.510 (0.021); 0.999 (0.019) | 0.550 (0.050); 0.954 (0.037) |

Rendered, on four eyes of the capillary model's third round (6001 to 6004, 3 mm, one seed; forms check),
with the forms that the presets hold (the round 2 renderer's first version) and, in brackets, with the
form `vl` of its second version (`at_least_one`, the Weibull law and the numbers that the renderer update fitted, its
floor among them): closed share on the Triton
0.382 (0.261) for 0.144, on the AngioVue 0.394 (0.335) for 0.080; depth of a gap 0.699 (0.687) for 0.649
and 0.694 (0.684) for 0.598; run 239 (209) for 165 um and 253 (219) for 186 um; share of the largest
piece 0.182 (0.136) and 0.251 (0.153) for 0.099 and 0.110; free ends per mm 21.3 (27.8) for 24.0 and
20.6 (22.6) for 19.9; floor level 0.179 (0.222) for 0.173 and 0.149 (0.207) for 0.141.

How these rows are used.

- They are rows of network and instrument together and are **never fitted on** (4.3); a fit keeps them
  out of its cost and guards with them (4.3, step 2, rule 8 (c)).
- A statement about how open a bed is, is made at equal length of line or with the brightness of the
  capillaries matched, never at a fixed share of white (continuity check).
- Their limits (continuity check): free ends count dips of a line as well as ends; noise breaks crests;
  of a tracer's free ends 32 to 60 % are the ends of pieces of 4 px or less. "As beaded as real" is not
  one thing: on the same check eyes the judge's beading was met while the beading along strands was 3.3
  to 3.6 SD off (4.7).
- What they have shown so far: every rendered bed is too closed and its gaps too shallow, on every
  network and under every form tried (8.6, item 18). The share of that which is the network's and the
  share which is the instrument's is not separated by any experiment that was checked: the continuity
  check accepts the instrument's part as a direction ("on Triton and AngioVue the patch made 13 of 18 or
  19 superficial quantities better on an unseen eye") and the forms check shows that fitted forms of
  the instrument close the bed again.

### 8.9 What the data sets are for: the few-label test (new in version 3)

The owner asked for simulated pictures for pre-training. The test of that is not a row "trained on
simulated pictures alone" (8.10) but the few-label test of the evaluation protocol (its section 7): does
a network that starts from a simulated set do better, with k real labelled images, than one that starts
from scratch, from a null set of random curves, or from an earlier simulator? It is run by the harness,
outside the package, and a data set of section 7 is made so that it can be given to it as it is (7.3).

A first run of it in a development form is under way (`octa/eval/few_dev/`; its addendum to the protocol
was fixed at 02:09 UTC on 4 December, before its first training): k = 1, 5 and 20 real labelled images
of the training part, three draws each, scored on the validation part alone, on the four tests
(Giarratano, OCTA-500 3 mm, ROSE-1 superficial and deep), from scratch, from the null set, from the
earlier simulator and from two sets of this project per test; 180 trainings and 16 readings of saved
networks are planned (196 jobs), and the test parts are not opened. **It has no result**: when this
text was written its table held no training, and when it was reworked (03:48 UTC on 4 December) records
of 132 of the 196 jobs, unchecked and incomplete, of which this text quotes nothing. Its starts are
sets of the round 2 renderer, not of this chain. This section is to be written
again from its tables once they are complete and checked; until then nothing in this specification
rests on it, and nothing may be claimed for a data set of this chain as a start for training.

What it will be able to say, by its own design, and what not: the validation parts of ROSE-1 and of the
Giarratano regions are not clean for pictures of a renderer that was fitted on the whole development
part (D18), and its tables say so beside every such number; the deep test compares a simulated start
with scratch, the null set and the earlier simulator, not one label of this project with another (6.10).

### 8.10 What trainings on simulated pictures alone have shown (new in version 3)

Fifty-four trainings on round 2 sets (the round 2 renderer; four patterns; `round2/judging/transfer/
results.md`), scored on the development parts only, with no real label in a training. The check made
1,670 of 1,671 cells of the report's tables again, trained two runs again bit for bit, and rated the six
answers. What follows is the check's wording; "points" are hundredths of a score; "rows" are scores at a
network's own threshold; a difference is given in the rows and at the graders' fraction (the one
threshold at which a network marks what the graders mark on average).

| Question | Stands | In one line |
|---|---|---|
| the slab | **yes** | trained on the slab of the test's pictures (OCTA-500: both complexes) instead of the superficial slab: +11.8 (+8.6 to +16.0) and +3.5 (+2.5 to +4.9), in every one of 16 pairings and all four patterns; +0.9 with both marking equally much. D23 |
| the label rule | **yes** | the large-vessel label by lumen minus version 2's rule on the same picture files: +9.6 (+9.0 to +10.2) and +3.7 (+3.3 to +4.1); +2.3 with both marking equally much. D22, 6.5 |
| the pattern of the capillaries | as "nothing that can be put on a pattern" | where the label is the same, the four patterns lie within what two trainings differ by at the graders' fraction; where they part by a point, their labels part with them |
| the form of the renderer (every capillary, or capillaries dimmed) | **in sign only** | every capillary is ahead or level wherever both mark equally much; +4.2 in the rows of OCTA-500 is +0.3 at equal marked fractions; on ROSE-1 superficial the rows show nothing (-0.2 to +0.2); on ROSE-1 and Giarratano the label changes with the form |
| the renderer against the prototypes | **in sign only** | what was compared is renderer, eyes, number of pictures and label fraction together; superficial against superficial there is no gain |
| the deep slab | as a reading of four single trainings | the networks put 0.64 to 0.78 of their marks into the zone that the graders traced in; no order of patterns, rows at the end of the threshold grid |

What must not be made of it (the check's section 6, and the grader check).

- **The three sizes are not gains to be had together.** The two best sets already hold the slab and the
  label rule; of the three only the form is still to be had over them, and by the test's own numbers it
  has 1.0 to 1.4 points to add there at the most, not 4.2: what the three effects share is one currency,
  the marked share on real images.
- "The first simulated sets of this project above the best filter" is true of the rows of OCTA-500
  (0.860 to 0.864 against 0.812) and of nothing else, and two things belong beside it: under one label
  rule the earlier simulator's pictures are ahead of every round 2 picture set in the rows (0.831 against
  0.751 to 0.811), so what was shown above it is a label rule fitted to the graders of OCTA-500, not yet
  pictures; and the rule's two numbers were read off 140 real labels of the set that is scored.
- A network of these sets marks about a third less on real images than its label asks on the pictures
  it was trained on (31 and 32 %), under both label rules.
- On ROSE-1 superficial no simulated label is above the best filter of the harness on the validation
  part (0.719; the best of them 0.688, with the threshold fitted on the real training pictures), and on
  the Giarratano validation regions the sets of the grader experiment are not either (0.832 to 0.843 at
  their own thresholds for 0.848) (grader check). Both are numbers of simulated sets on validation
  parts that are not clean for the pictures of those sets (D18: the renderer was fitted on all 30 scans
  and regions); the filter's two numbers are held out.
- None of it is a result on a test part, none of it is of this chain, and none of it says what a
  network gains from simulated pictures once it has real labels (8.9).

## 9. Tests

### 9.1 The tests, by module

Codable invariants. Files: `tests/test_octa_<module>.py`, `tests/test_octa_package.py` (what one module
hands another, and the rules of the sources), `tests/test_vnv_octa_measures.py`,
`tests/test_vnv_octa_graders.py`, `tests/test_vnv_octa_continuity.py`, `tests/test_vnv_octa_fit.py`.
Tests that need real pictures or networks from outside the package are skipped where those are absent;
none downloads anything. "Synthetic network" is a hand-made pair of tables with a flat `Surfaces` object.
Every tolerance below was either measured on a right chain (the run is named) or follows from counting.
A test keeps its number from version 2. Where the build found that a test could not hold as it was
worded, the wording here is the one that the built test has, and says "as built"; 9.2 says which tests
exist, by file; 9.3 lists the tests that are new in this version. Every test runs with numpy set to
raise where it would warn, as Vivarium sets it for a whole process, so that a file passes alone exactly
when it passes with the others.

**presets**
- T-P1 Every preset is frozen. `preset()` raises `ValueError` naming the entry for an unknown preset, an
  unknown field, a value of another kind, a tuple of another length, a second name among the changes.
- T-P2 Every field of every preset has an entry in `EVIDENCE` with a kind in P, D, F, E, A, R (no entry of the six presets has R: 4.1, T-P7); an F or E entry
  names a data set or an experiment and a statistic; an entry that names ROSE holds the DOI and the part of
  the set; a number that a fit is to set says "start value"; `flow_v_ref` is A on every preset.
- T-P3 A preset holds only str, int, float, bool, None, pairs of numbers and the four records; importing
  `octa` opens no file but its own code.
- T-P4 `looks_gain(c, 8)` is 1.000, 1.427, 1.479, 1.741, 2.005 (+/- 0.002) at c = 0, 0.27, 0.30, 0.45, 0.60;
  `looks_gain(0.45, n)` is 1.000, 1.239, 1.288, 1.383, 1.487, 1.893, 2.003 at n = 1, 2, 2.3, 3, 4, 12, 16;
  with `speckle_depth_um` 0, `plateau_gain(preset, s)` equals `looks_gain(speckle_cv x s, looks_max)`
  under the law of the preset. (The log-normal law; T-P6 has the other.)
- T-P5 `overlap_b` (the function) is 0.32 up to 11.5 um, 0.47 +/- 0.01 at 17.4, 0.63 at 23.0 and above; the
  three presets that hold its value hold it to 1e-12.

**surfaces**
- T-S1 `from_layer_grid` returns the arrays at the grid points and is bilinear between; it refuses a grid
  without one of the six arrays it needs, by name, and a place outside the grid (1e-6 mm of slack).
  `flat` returns its constants at every place.
- T-S2 `slab_bounds`: bottom at or below top everywhere; `ZEISS_OPL` = `RPE` - 110; `ZEISS_IPL` = 0.7
  `ZEISS_OPL`; a slab from the ILM begins at `z_ilm`.

**raster**
- T-R1 A long straight vessel, moved across itself to 16 places within a fine pixel, at 0, 15, 30 and 45
  degrees; the sum of the largest `cover` over the cells, taken over 200 whole columns of fine pixels,
  against the true area (200 x 2 r / cos of the angle). Along an axis of the grid within 1.5 % at every
  place for a radius from 0.2 fine pixels and within 0.5 % from 0.6 (the rule is exact there; what is
  left is the rounding to uint8). At the other angles the mean over the 16 places within 1.5 % for every
  radius from 0.3 fine pixels, and a single place within 13 % from 0.3 to 1 fine pixel, 5 % from 1 to 2,
  2.5 % from 2 to 4 and 1.5 % above (A10: 0.90 to 1.12, 0.964 to 1.048, 0.975 to 1.020, 0.989 to 1.011).
  As built: a radius that lies on the border of two bands is held to the wider one (at exactly 2 fine
  pixels and 45 degrees the rule is 2.53 % off at one place, 5 % allowed), and 2.5 % is held at 2.6 and
  at 4.0 fine pixels. The test sums over whole columns, not over a square window, whose corners cut a
  slanted strip.
- T-R2 Under its axis a level vessel **of one piece** at depth z with radius r occupies exactly the cells
  floor((z - r) / 5) to floor((z + r) / 5), and its looks in those cells sum to 1 + 2 r / 5 within 0.01
  per cell, at twenty depths z = 60 + u; a sloped one follows its axis. (As built: where pieces meet,
  the sum is a little more: 3.2.)
- T-R3 Two crossing vessels in one cell give the larger coverage and the larger looks, not the sums.
  T-R4 `raster.py` imports numpy alone and uses no power and no `hypot` (additions, multiplications,
  divisions and square roots only: its arrays are then the same under every set of instructions tried).

**scene**
- T-C1 Each of the seventeen cases of the table in 2.1 is decided where the table says: `check_network`
  raises `ValueError` naming the entry for its ten cases before more than 50 MB is taken; `build_scene`
  for the field outside the network; `acquire` for the two bad seeds and the unknown slab; the constructor
  of `Acquisition` for the unknown setting; the baseline and the seed 2^64 + 5 give pictures, and that
  seed's picture differs from the picture of seed 5. As built it is not one test: the ten cases and the
  field are held in the tests of the scene, the setting and the seeds in those of the randomiser, the
  three cases of `acquire` in its own; the baseline is the scan of the core (2.1) until packages 6 and
  7 are in.
- T-C2 A field whose border (2.1) is not inside `meta["field"]` raises; one that lies just inside does not.
  T-C3 The tables hash the same before and after `build_scene`, `acquire` and `labels`.
- T-C4 A vessel at -40 um and one at 400 um are both inside the depth axis, also where its lumen ends on
  the border of two cells; the first is in the superficial picture and label.
- T-C5 A slab with a lumen fraction below 0.02 gives a note. T-C6 Unknown columns are ignored; an unknown
  `kind`, `bed` or `role` is refused.
- T-C7 A 3 mm scene of 90,000 segments stays under 0.9 GB, a 6 mm scene of 370,000 under 2 GB, measured
  as the high-water mark of a process of its own that builds the scene dense; skipped where a system
  keeps none. (A4: 0.55 to 0.76 and 0.74 to 1.35 GB for a whole process with one acquisition and the
  measures; the built core: 0.39 and 0.70 GB, 3.14.)
- T-C8 A network in the form of 2.3 is refused by `check_network` and accepted after `legacy_network`; the
  tables given to the adapter are not changed; `labels(..., policies=True)` raises for the scene.

**acquire**
- T-A1 The same call gives the same arrays; in a fresh process the same digests of `linear` and of every
  picture that is not a JPEG.
- T-A2 One slab asked alone equals the same slab asked with others, also on a preset with a white per
  picture. A scene with a deeper depth axis (one vessel added far below every slab) gives the same
  superficial picture. With `motion` 0 instead of 1, every line without an event or strip is unchanged
  (package 7).
- T-A3 With and without the scene's cache the arrays are the same. On `angiovue_3mm`, counted from after
  the third of 30 randomised acquisitions (when two beam widths are cached), the cache holds at most two
  beam widths and the process grows by less than 50 MB. As built the test has a small form (a pattern of
  100 A-scans, planted defocus, memory counted by `tracemalloc`), because the core takes no drawn scan;
  the test as worded belongs to package 7 and runs in a process of its own.
- T-A4 Two seeds: correlation of the background on an empty field below 0.02 in absolute value (package
  6); of the speckle on a wide vessel of at least 2,000 pixels below 0.08 (its standard error is 0.014 to
  0.022).
- T-A5 `QUIET` gives the display of the clean signal: grey 0 at every pixel that lies further from every
  lumen than four sigmas of the beam along its wider axis plus four sigmas of `smooth_px` plus one pixel
  (where the two filters end), and `shot.linear[S]` of that acquisition equals the flow gain of the slab
  times `shot.clean[S]`.
- T-A6 The law: on the fine grid, without travel of the beam, the axis of a long straight vessel of radius
  r reads o / (B (1 - o) + o) with o = erf(r / (sigma sqrt 2)), within 0.02 (0.84 for 6.5 um, 8.6 um, 0.32);
  the centre of a channel of 64 um reads 1 within 0.01. With `scan_duty` 0.85 the noise-free signal of a
  thin line across the fast axis is wider than that of one along it: **on the fine grid** by the
  difference of the two sigmas of 3.4 within 5 % (0.75 um); at the A-scans, where the reading of four
  fine pixels and the pitch widen both lines alike, by the variance of the travel within 5 % (5.99 for
  6.02 um2), in both volumes (as built; version 2 asked the first of the picture, where the sigmas
  differ by 0.695 um for 0.748).
- T-A7 B3 of 8.2 through the noise-free chain, **read without the smoothing of a preset**: 24 and 32 um
  within 0.05 of the published ratios (0.919, 0.949); 8 and 12 um reported. With `smooth_px` 0.5 the four
  values are pinned to 0.01 (0.607, 0.714, 0.876, 0.922) and not held against the published ones.
- T-A8 Flow: speed 0 gives no signal, NaN the saturated signal, a red-cell speed of 0.1 mm/s 0.54 +/- 0.01
  of it on A3.
- T-A9 Looks (A1), on vessels of pieces of 10 um. (a) The mean along the axis of a level vessel of 40,
  60 and 100 um, its top 6, 7, 8, 9 and 10 um under the ILM, is the plateau gain within 2 % with
  `looks_max` 8 (measured 0.995 to 1.005 of it); without a limit (through `project(..., looks_max=
  math.inf)`: a preset without a limit has no unit V and `acquire` refuses it) it is `looks_gain(c, 1 +
  d / 5)` for a diameter d within 3 % (A1: within 1.1 % from 40 to 100 um). (b) Twenty parallel
  capillaries of 6.5 um at depths of 60 + u um, u = 0, 0.25 ... 4.75, 8 seeds: the greatest mean over the
  least is at most 1.06 (measured 1.03; one look per touched cell gives 1.12). (c) In a cell with one
  look the autocorrelation of the speckle at one A-scan is `speckle_corr` +/- 0.03 along the fast axis
  and 0 +/- 0.03 along the slow one.
- T-A10 A vessel of 20 um whose lumen reaches two slabs is in both pictures. Of a level vessel of 80 um
  whose top lies 6 um under the ILM, a slab that begins 50 um under the ILM shows nothing without tails
  (below 0.02 V over its axis; A1: 0.000, version 1: 1.00) and `tail_weight` V within 5 % with them
  (package 6); a capillary under that vessel is in no picture. As built the slab is cut from another
  surface (`NFL_GCL`, 30 um deep under flat surfaces, plus 20 um), because a slab whose top is counted
  from the ILM takes every cell above its top (3.7). The record's share of lumen outside the slabs asked
  for is right for a vessel below them.
- T-A11 Tails, read on the linear signal before any gain. A wide vessel above an empty deep slab: the raw
  deep slab reads `tail_weight` V over it (mean within 5 %) and `removal_residue` times that after
  removal; `replica` marks it. A lone capillary above an empty deep slab: the mean of its copy is
  `tail_weight` times the mean of its own picture value within 5 % (version 1: 1.3 to 1.5 times too
  much). A deep capillary under a vessel of 20 um is kept where its flow is above the residue of the tail
  and removed, and marked, where below. With `tail_by_calibre_um` 37.5 and `tail_weight` 0.61 the copy
  of a wide vessel is the weight of 3.8 for its calibre within 5 %, on either side of 35 um: 0.540 at
  28.9 um, 0.635 at 37.5 um and 0.718 at 47.0 um (the weight is not capped at `tail_weight`), and 0.160
  under a capillary of 6.5 um; with 0 every array is the one without the option.
- T-A12 Noise on an empty field: mean and SD of each slab equal those of the law for the K of the place
  within 3 %; the share of zeros is tested where the zone has no thickness (K = `cells_min`; 0.5^K for
  the Laplace family, 26.6 % at 1.91) within 3 % of itself (in tissue the share is 1 % and varies by 3 %
  of itself between fields: no test there); the noise of `all` is nowhere below that of `superficial` or
  `deep`; with `signal` -0.1 the mean is 1 - 0.2164 of the nominal within 2 %, with -0.3 it is 0.55 of it.
  With `scale_per_um` above 0 the scale of a place is that of 3.9 for its thickness, and with 0 every
  array is the one without the option.
- T-A13 Motion with a fixed plan: the lines that differ from the picture without motion are those of the
  events and strips; a bright line of strength s raises a pixel of value L by s tau (V - L) on average; a
  displaced line shows a vessel shifted by the planted offset within a quarter pixel. On a preset with two
  volumes: a strip shifts the vessel in the merged picture by its offset (one vessel, not two), with
  `doubling_um` 0; an event of one volume shows the vessel twice at half weight; events along columns
  occur at the rate of the preset (200 seeds, within three standard errors) and a line shows at half
  strength. **New**: a B-scan displaced by the largest offset that its preset can draw, in a scan with
  the strongest defocus of the randomiser (20 um), reads no place outside the fine grid, and the record
  says `limited` where the reach of 3.5 cut an offset.
- T-A14 Display: monotone in the linear value; at most `levels` grey values; `export_pixels` gives the
  shape of pictures and labels. The gain of a slab scales its flow and nothing else: on an empty field the
  picture of a slab is the same for every gain; with `background` 0 and `tails` 0 the linear picture is
  proportional to the gain. On a preset with a white per picture the `white_percentile` of the superficial
  picture lies at `white_grey` +/- 1 before the JPEG step, and `display_gain` changes no picture.
- T-A15 A blink band is zero in volume 0. T-A16 Reflectance: a tilt lowers the noise on one side by the
  factor g, not below 0.55; flow is zero where Lr <= -1; on PLEX Elite `signal` -0.2 leaves a wide vessel's
  brightness within 1 % while a floater dims it; the plateau of a wide vessel is the same within 1 % at
  the speckle settings 0.8 and 1.25 (mean of 8 seeds).
- T-A17 (as a warning; prints its numbers, which go into 3.14) A 3 mm scene of 90,000 segments is built
  in 40 s, acquired in 10 s and labelled in 15 s on one core. As built the first two are warned by
  processor time and the clock is printed beside them; the third comes with package 8.
- T-A18 The first check, in two parts; each statistic is the mean over four seeds (1 to 4) of the
  superficial picture of `angiovue_3mm` (`speckle_cv` 0.45, `looks_max` 8, flow response off, flat
  surfaces, `Acquisition(background=0, tails=0, motion=0)`), measured with `vnv/octa_measures.py`.
  (a) Always run: the synthetic network of 10.1, which the test builds. Capillary ridges 0.441 to 0.465 V,
  beading 0.158 to 0.178, grain of wide vessels 0.101 to 0.125, ridges 17.7 to 18.9 um and wide vessels
  62.0 to 65.0 um wide at half height (A7, 24 seeds: 0.453, 0.168, 0.113, 18.3, 63.5; **the built core:
  0.4544, 0.1681, 0.1126, 18.26, 63.58**). What this part catches and what it does not, as built: it
  fails a speckle of 0.35 or 0.55, an overlap constant of 0.60, a smoothing of 0.8 px, one volume in
  place of two, 4 or 16 looks seen in place of 8, a beam of 11.8 um and, only just and by the width of
  the ridges alone, a beam that does not travel (17.61 um for a lower limit of 17.7); it passes another
  correlation of the speckle along the fast axis (0.5 or 0). Version 2 said that it passes a beam that
  does not travel, which was read from a table without widths. "No limit on the looks", "one whole look
  per touched cell" and version 1's chain cannot be run through `acquire`; T-A9 (b) and (c) and T-A6 are
  the tests of what this part does not catch.
  (b) Needs the three cached networks of 10.1, else skipped: through `legacy_network`, on each of them
  ridges 0.530 to 0.562 V, beading 0.147 to 0.169, grain 0.100 to 0.128, and a median of 0.265 to 0.288 V
  (mesh), 0.235 to 0.256 (units), 0.251 to 0.273 (growth) (A7, 16 seeds each; the built core, four seeds:
  ridges 0.547 to 0.550, beading 0.156 to 0.161, grain 0.117 to 0.118, medians 0.246 to 0.277).
- T-A19 (needs the 6 mm network of 10.1 with its layer file, else skipped; mean of two seeds) The trunks
  are not in the deep slab: on `angiovue_6mm_hd` the deep slab without removal reads 0.55 to 0.70 V on wide
  superficial vessels (A4: 0.62 to 0.63; real 0.63; version 1: 0.96); on `triton_6mm` the copy of wide
  superficial vessels in the deep slab with removal lies between -0.2 and +0.2 (A4: 0.00 to +0.03; real
  -0.05; version 1: +0.75). (Package 6.)

**randomise**
- T-D1 The same seed gives the same settings; the generator is in the same state after `draw` whatever
  `amount`, `population`, `only` and `params` are.
- T-D2 For 200 seeds every artifact present at `amount` 0.5 is present at 1, and every one present for
  "healthy" is present for "clinic" (it holds because every healthy rate of `PARAMS` is at or below the
  clinic's; `parameters` does not enforce that of other numbers). T-D3 `amount` 0 gives the nominal
  settings with `motion` 0 (every factor 1, every added size 0); outside 0 to 1, and an unknown name in
  `only`, raise.
- T-D4 Over the seeds 0 to 1,999 the rates of defocus, tilt, floaters, blinks and vignette are those of
  the table within three standard errors, at `amount` 1 and at 0.5.

**labels**
- T-L1 Registration (6.1) with 20 planted events of 30 um and 5 strips, on a preset with one volume and on
  one with two: every label within 0.2 px of the noise-free picture, in displaced lines and in the others.
- T-L2 `lumen_<slab>` is the block mean of the occupancy of the slab; a wide vessel whose axis lies below
  the superficial slab and whose lumen reaches it has a lumen label on at least 99 % of the pixels where
  the noise-free superficial picture is above 0.6 V.
- T-L3 (needs the cached networks of 10.1, else skipped) V3 of 8.5: Dice of `visible` against the
  threshold detector over 20 noise seeds at least 0.90 in the superficial and in the deep slab of
  `angiovue_3mm` (A5, with the label made on the picture grid: 0.946 to 0.949 and 0.931 to 0.946).
  T-L4 V5 of 8.5.
- T-L5 Centre lines are one pixel wide (no 2 x 2 block is set) and connected along a vessel, with a free
  straight line at 45 degrees among the cases; their length by the count of 6.3 is 0.97 to 1.09 of the
  true length for every straight line and within 0.02 of cos a + (sqrt 2 - 1) sin a in the mean over the
  places of a line, and 0.99 to 1.06 for curved synthetic vessels (as built in the raster's tests;
  version 2 asked 8 % of every line, which the count itself misses at 22.5 degrees).
- T-L6 On a synthetic ring `zone_<slab>` is the inside of the ring less its lumen, within one pixel;
  `zone_outline` is the inside of the polygon.
- T-L7 The picture lines that differ between a shot with motion and the same shot without are exactly
  those that `bright_lines`, `dark_lines`, `blink` or `displacement_um` mark.
- T-L8 Every array has an entry in `LABELS` with its dtype, and every entry an array.
- T-L9 A segment with speed 0 is absent from the noise-free picture and present in `lumen_*` and
  `no_flow`.
- T-L10 (needs networks of the capillary model: a legacy network has no vessels to keep or drop) V4 of
  8.5; the share of the line pixels of `policy_thin` that lie on `policy_thick` is 0.4 to 0.6 (real
  0.51); two pictures of one scene with `signal` 0 and -0.2 differ in the amount of `policy_thin` (a
  level, not a quota).

**dataset**
- T-DS1 A run on two synthetic networks through `--networks`, one preset, two scans, writes the tree of
  section 7 with equal stems and equal picture sizes; a second call writes nothing; a run into a fresh
  directory gives the same bytes in every file but those of `times/` (preset without JPEG): the rows
  and the tables hold no time (7.2). Two runs with disjoint `--eyes` and `--no-finish`
  into one directory, then `--finish`, give the same tables as one run. The networks are those of 10.1
  (d), the named network among them, made into networks of the format by `tests/octa_helpers.as_format`
  (10.2), so that a harness folder holds a zone and a deep label. While `acquire` refuses a setting,
  the rows name it in `settings_not_rendered` and the README says so; once
  `acquire.settings_without_a_step` is gone, the column is empty and the rule is gone from the command
  (7.1).
- T-DS2 Each harness folder has `meta.json` with the six keys and allowed values, pictures and labels of
  one size, labels of 0 and 255, and only the label folders of its row of the table. For 25 eyes with 2
  scans, and for 7 eyes with 3, no eye has pictures on both sides of the harness's cut (the last
  max(1, n // 10) sorted identifiers), and identifiers sort by eye for the eyes 5, 50 and 100000.
- T-DS3 With an empty data directory the run succeeds: no real picture is read. (With `--networks`
  until the capillary model is in the package; without it from then on.)
- T-DS4 `tests/test_packaging.py`: the entry point `octa_dataset` exists and starts, and every import is
  a declared requirement.
- T-DS5 `check_dictionary` passes on a fresh data set and raises when a column is added to a row, a key to
  an npz or a file to a folder; the README names the format version and the package version without a
  local part, holds no path of the machine and no address of a repository; its lines of code run; a
  killed run (rows missing for the last scans) is taken up again and ends with the same data set.
- T-DS6 Fixation and side: over 200 scenes the offsets have an SD of 0.12 mm +/- 0.02 per axis and none
  beyond 0.3 mm (with `--networks`, which is how the test runs before the capillary model is in the
  package, none beyond min(0.3 mm, margin less border), 7.1: with the format's margin of 0.4 mm that is
  0.3 mm for `angiovue_3mm`, and the tightest clip of a preset, 0.239 mm, still leaves an SD of 0.115
  mm); `mirrored` is true for 40 to 60 % of 200 eyes; a mirrored eye's files are the flipped
  files of the same eye with `--no-mirror`; a label still lies within 0.2 px of its picture.

**fit**
- T-F1 `vnv/octa_fit.py` raises for a list of real files that holds a file of a test part of the harness
  (a ROSE-1 test folder, an Edinburgh region above 30, any OCTA-500 file); with `--labels` (4.3: the fit
  of the policy numbers and the calibration) for one of a validation part as well; and for a file of a
  check part of 4.3 wherever a layout is made of it, rendered or held against its picture, unless it
  is given the frozen report of that fit (step 0's table of the real statistics by part is the one
  reading of a check part that is allowed before). The lists of the check parts are those of 4.3 to
  the name (five scans, eight eyes, thirty scans, every third picture of two sets). The test uses file
  names only and needs no data.

**measures**
- T-M1 The 74 checks of the judge's `test_measures.py`. T-M2 The line detector finds every planted bright
  line of a share of 0.4, and 8 of 10 breaks of 2 px (on synthetic pictures).
- T-M3 No function of `octa_measures` takes an argument that says whether a picture is real or rendered,
  and none branches on a file name: a picture, a pixel size, a mask, and for a deeper slab the reference of
  its superficial picture (V, zone) are all it is given; the mask of the slab icon is chosen by the
  caller, by device, for real and rendered pictures alike (`valid_mask(preset, shape)`; no measure calls
  it).
- T-M4 No picture of a real data set is in the repository: the tree is searched for files with the digests
  of the cached sets (where the cache exists); as built, every file that git tracks or would take up and
  that is neither `.py`, `.md` nor `.rst` must be named in `FILES_OF_THE_REPOSITORY` of the test with a
  line that says what it holds (where git does not answer, every picture file); and no file under
  `octa/`, `vnv/octa_*` or their tests holds a literal array of more than 64 numbers.

### 9.2 Which tests the built core has (new in version 3)

At f929a9f the suite of the branch has 2,210 tests, 940 of them of the instrument and its measures, and
passes (the last check: 2,210 passed with the cached networks and the HRF data; 2,178 passed and 32 were
skipped without a cache, as on the continuous integration; not run: Python 3.12 and 3.13, an installed
wheel). By file (the counts are of collected tests):

| File | Tests | Holds of the list above | Not yet, and with which package it comes |
|---|---|---|---|
| `tests/test_octa_presets.py` | 171 | T-P1 to T-P5; every number of the six presets a second time (`SPECIFIED`); the numbers that rest on all 39 scans of ROSE-1 | T-P6, T-P7, and of T-P1 the refusal of a second name, which is built and held by no test (C) |
| `tests/test_octa_surfaces.py` | 72 | T-S1, T-S2; a slab in a pit; what is refused | - |
| `tests/test_octa_raster.py` | 90 | T-R1 to T-R4; the occupancy against the rule written out piece by piece and cell by cell, to the last value; lines and strokes against their rules; the thinning methods on the lines of the raster (T-L5's numbers) | T-R5 (C) |
| `tests/test_octa_scene.py` | 153 | T-C1 (the ten cases of `check_network`, the field, the baseline), T-C2, T-C3 for `build_scene`, T-C4 to T-C7, T-C8 without its clause on labels; `test_every_lumen_lies_inside_the_depth_axis`, `test_nothing_of_a_scene_can_be_changed`, `test_the_scene_of_a_cached_network` | T-C9 (C); the clauses of T-C3 and T-C8 on `labels` (8) |
| `tests/test_octa_randomise.py` | 225 | T-D1 to T-D4; the rule of `draw` written out a second time; `NUMBERS`; `THE_SCAN_OF_THE_SEED`; of T-C1 the unknown setting and the seeds | - |
| `tests/test_octa_acquire.py` | 96 | T-A1; T-A2 without its sentence on motion; T-A3 in its small form; T-A4 for the speckle; T-A5 to T-A9; T-A10 without its clause on tails; T-A14 without the shape of labels; T-A17 without the labels; T-A18 (a) and (b) (`test_the_first_check_of_the_core_on_the_synthetic_network`, `..._on_a_cached_network`); `test_the_channels_of_the_bench_through_the_noise_free_chain`; `test_a_scene_keeps_the_cells_of_two_beams`; `test_a_setting_whose_step_the_chain_does_not_have_is_refused`; `test_the_nominal_scan_is_not_taken_yet`; `test_what_a_scan_costs` | T-A20, T-A21 (C); T-A11, T-A12, T-A16, T-A19 and the clauses on tails and background (6); T-A13, T-A15, T-A3 as worded, the sentence on motion of T-A2 (7) |
| `tests/test_octa_package.py` | 48 | what one module hands another: the names by which the measures know a device and a slab, a vessel of the bench drawn and pictured where the bench reads it, slabs cut where a layer file puts its surfaces, the beam of every scan that the randomiser draws inside the fine grid, every setting of a scan acted on or refused by its name, a picture made without Vivarium and without the growth engine; the ratio of the measured V to the unit V; rules of the sources: the 74 public names (`PUBLIC`), type hints on every function, every file that is no source and no document named with what it holds; and, at f929a9f, a list of words that no source and no document may say, which package C takes out of the repository (10.2) | the seams of every new module, by the package that adds it |
| `tests/test_vnv_octa_measures.py` | 85 | T-M1 to T-M4; `REFERENCE_NUMBERS`, `REFERENCE_SCAN_SHA256`; the rule of a comparison from both sides; labels; the phantoms and readings of the bench, with the published numbers a second time (`PUBLISHED`) | - |

Not built: T-A11 to T-A13, T-A15, T-A16, T-A19, every T-L, every T-DS, T-F1. Helpers that the new tests
are to use (`tests/octa_helpers.py`): `gate_network()` (10.1 (a)), `little_eye()`, `cached(name)` (the
networks of 10.1 (b) and (c) from the cache directory, or a skip), `CORE = Acquisition(background=0.0,
tails=0.0, motion=0.0)`.

### 9.3 Tests that are new in version 3

- T-P6 (C) The Weibull law: `looks_gain(0.60, n, "weibull", 1)` is 1.000, 1.125, 1.399, 1.961, 2.129 at
  n = 1, 1.3, 2.3, 8, 12, and `looks_gain(0.35, n, "weibull", 3)` 1.000, 1.076, 1.234, 1.536, 1.624
  (+/- 0.003); the quantile function of P = 2 and 3 has mean 1 and the asked coefficient of variation
  within 0.002; an unknown law and a P outside 1 to 3 raise; `looks_gain(c, n)` with two arguments is
  the log-normal gain it was, to the last bit; no call of `looks_gain` or `largest_look` under `src/`
  leaves the law or the pairs to their defaults (the tests may: a built test calls `looks_gain` with two
  arguments, and this test asks for such a call); and no more than two tables of the Weibull law are
  kept (3.7).
- T-P7 (C) `EVIDENCE` and 4.7: every preset has an entry for each of the six places that package C adds,
  with the kinds of the table of 4.1 (the built test of the kinds of every place holds them); no entry
  of a number that 4.6 calls a start value says "fitted"; the entry of `look_law` of every preset says
  "lognormal", names the raw volume with its citation and the form that the volume shows, and holds no
  number of the volume; the letter R stands at the head of no entry of the six presets; no entry of
  `plex_3mm` or `plex_6mm` names a fit on real pictures. `presets.NOT_CLAIMED` has the fourteen lines of
  4.7, each with presets that `PRESETS` has; `presets.rests_on_all_scans` gives 23, 4, 1 and 1 places
  for `angiovue_3mm`, `angiovue_6mm_hd` and the two Triton presets and none for the PLEX presets, and
  the built test of those numbers reads it; `presets.digest` is the same text for the same fields in a
  fresh process and another text when one field, a form among them, is another.
- T-R5 (C) `occupancy(..., looks_rule="at_least_one")`: under the axis of a level vessel of one piece
  the looks of its cells sum to max(1, 2 r / 5) within 0.01 per cell, at twenty depths; `cover` and
  `moving` are the arrays of `plus_one`; an unknown rule raises; with `plus_one` every array is the one
  of the call without the argument.
- T-C9 (C) Roles by what they are. The lookup of the two roles that the instrument writes (2.1) is three
  lines and stands twice, as a private function of `scene.py` and of `vnv/octa_measures.py`, each given
  the tables of the format (the measures import nothing of `octa/`); the helpers of the tests call the
  one of `scene.py`. The test holds the two equal under the thirteen roles of the base and under the
  twelve of the port, and searches the sources under `octa/`, `vnv/octa_*` and their tests for
  `ROLES.index`, of which there is none. That no number is used as a role cannot be read off a source:
  it is held by running the helpers, the phantoms of the bench and `legacy_network` under the port's
  tables, which the test swaps into `interchange` (they then write the roles 0 and 7, `check_network`
  accepts them and `interchange.validate` passes), and the eleven test lines that hold role numbers
  today read the tables. A network whose `meta["roles"]` holds the twelve names is accepted under the
  thirteen roles of the base and gives the pictures of the same pieces. A network with `flow["solved"]`
  false gives one note, and none on the cell-free layer where no piece has a speed.
  `scene.counts` holds `segments_over_15um`.
- T-A20 (C) **The forms change no picture of the built core.** Neither of the two built tests that the
  text of this test first named stores a digest (the first check holds windows of five statistics,
  T-A1 compares two runs), and a digest of float maps does not span machines (1.3, point 9). So the test
  stores, for one shot of each of the six presets on `little_eye()` (`Acquisition(background=0, tails=0,
  motion=0)`, seed 1), the SHA-256 of the 8-bit pictures, with the note that `REFERENCE_SCAN_SHA256`
  has (compared by numbers before a digest is replaced on a new machine), and of `linear` and `clean`
  their mean, their SD and the values at twenty fixed pixels to 1e-6; all of them taken at the tip of
  the branch **before** anything else of package C is written. With the six presets as C leaves them
  they are unchanged, and `SPECIFIED` differs from before by the new fields alone. Once, on one machine,
  the builder also compares every array of such a shot at the head with the tip before C, to the last
  bit, and says so in the report of the package. And the other forms act: with `look_law` "weibull" and
  a `speckle_cv` of 0.60 the mean along a wide vessel is the unit V of that preset within 2 % (T-A9
  (a)). The speckle factor of a lone capillary of 6.5 um (the mean of `flow` over the mean of `clean`
  of the projection at the A-scans on its axis; `angiovue_3mm` on the small pattern, 8 seeds, twenty
  depths 60 + u um, both volumes) over that of a vessel of 60 um **is not the quotient of the gains**
  (3.7): for the log-normal law at 0.45 with `plus_one` the built core gives 0.697 (0.698 and 0.695 in
  the two volumes) where the gains give 0.740, and the test holds 0.697 within 0.02, measured before C
  is begun. For the three other cases the builder of C has measured the number and the test holds it
  within 0.02: 0.604 beside the quotient of the gains 0.625 (log-normal 0.45 with `at_least_one`),
  0.666 beside 0.713 (Weibull 0.60 with `plus_one`) and 0.553 beside 0.574 (Weibull 0.60 with
  `at_least_one`); each is a little below its quotient, for the same reason.
- T-A21 (C) The unit V with a correlation along depth: `plateau_gain` of a preset with `speckle_depth_um`
  above 0 is the mean of the reference column of 3.7 (200,000 columns, the normals of
  `speckle_normals(0, "plateau", 0, j, ...)`), the same number in two processes; it falls with the
  correlation and is the gain without correlation at 0 to the last bit; it is held against numbers
  from outside the construction: 1.72 and 1.55 within 0.02 for the Weibull law at 0.60 with `plus_one`
  and 8 looks at 11 and 18 um (the raw check's model volumes have 1.72 and 1.56, the two reviews' own
  implementations 1.716 to 1.717 and 1.546 to 1.548), and 1.54 and 1.41 within 0.02 for the log-normal
  law at 0.45; a wide vessel of T-A9 (a) rendered with 11 um along depth reads that unit within 2 %
  (measured on the built core: within 1 %); and with 500 um along depth the peak of the process stays
  under 100 MB above what it holds otherwise.
- T-A22 (6) Reflectance, noise and tails leave the core as it is: for `Acquisition(background=0,
  tails=0, motion=0)` every array of a shot is the array of the built core (the stored digests and
  numbers of T-A20).
- T-A23 (7a) The plan and the reach of a displaced B-scan (3.5). `motion.reach_px` is 17, 21, 16, 23,
  17, 19 fine pixels for the six presets at a defocus of 20 um and 24 without defocus, with the end of
  the filter taken from the code that filters (the test asks the beam step for the radius of its
  kernel and does not compute 4 s + 0.5 a second time); no shift that `motion.shifts` returns is beyond
  the reach, and its second array marks the A-scans that were cut. The draws are nested: the events of
  a plan at `motion` 0.5 are the first events of the plan at 1, on the same lines, with half the
  steps, and its raised lines are among those of the plan at 1 with the same raises; the strips of the
  two axes do not move each other, and a blink moves no event. The convention: an offset of (+f, 0)
  makes an A-scan read one fine column to the right, one of (0, +f) one fine row up; the sum of an
  offset and two strips is formed in um and rounded once.
- T-L11 (8a) Policies are data: `labels(..., policies={"x": record})` draws by the record and by nothing
  else (two records that differ in one field give labels that differ as the field says: `whole`,
  `lumen_um`, `level`, `level_unit`, `ring_um`, `draw`, `stroke`, `expected_level`, `grey`, `add`); a
  record of another kind in a field raises by the name of the field; a policy of a slab that was not
  asked for is left out of the table and raises where it was given by name; a policy label is a bool
  array with an entry in `LABELS`, and there is no array `policy_rose`; no branch of `labels.py` names a
  policy.
- T-L12 (8a) A policy label never marks a pixel that no true vessel explains: every marked pixel lies
  within the stroke or the expected footprint of a piece of the network. For a record of the unit
  `noise` the label does not read the noise: on 20 noise seeds of one scene it is the same array. A
  record of the unit `sd` reads two numbers of the picture as it was drawn, its mean and its SD, and
  nothing else of it: two seeds then differ only in vessels whose level lies within 0.05 SD of the cut
  (a bound that is to be confirmed when the test is written; the mean and the SD of a picture of 300
  pixels a side move far less than that between seeds), and with the mean and the SD given to the test
  as fixed numbers the 20 labels are the same array.
- T-L13 (8a) `policy_large` on the phantom of the bench (lumens of 10 to 60 um): the vessels from
  `lumen_um` on are marked and no other; the stroke of a vessel of lumen d is max(1, sqrt(w0^2 +
  (a d)^2) / pixel - margin) px wide within 0.3 px by area over length.
- T-L14 (8a) A whole drawn vessel is a chain (6.5): on a hand-made tree whose trunk forks twice, drawn
  as pieces of 10 um with a `tree_segment` that changes every 40 um, a policy with a level keeps or
  drops each of the five vessels between forks and ends whole, and never a stretch of one
  `tree_segment`; pieces of a bed that hang on a node of the trunk end no chain; a chain that leaves
  the field ends at its last piece. And the marks: every number of `POLICIES` that rests on a
  measurement over all pictures of its set says so in `POLICY_EVIDENCE`, and the test lists them, as
  the built test of the presets lists theirs.
- T-G1 (9; `tests/test_vnv_octa_graders.py`) The measuring instruments on planted pictures: the
  estimator of 6.7 returns the ridge grey and the width at half height of planted lines of 3, 5 and 8 px
  within 0.5 px; the picture form of the large rule marks the lines above Z_STAR and no other; the cut
  at T_ALL marks a planted line at the grey scale it is given and the test records that it does not at
  another (26 grey levels brighter); the stroke of the thick rule is held against the width at half
  height at three heights; the calibration returns a planted cut within 0.5 um on phantoms rendered by
  the chain, and its record has the keys of 6.7; the readers refuse a file of a validation or test part
  by its name.
- T-K1 (11a; `tests/test_vnv_octa_continuity.py`) The 58 checks of the continuity measures on synthetic
  pictures; a planted net of 80 um meshes with planted gaps returns its closed share and its free ends
  per mm at the cut for 15 mm/mm2 within the tolerances of the reference's tests.
- T-DS7 (10) The README says what 7.4 lists: for a run with each of the six presets the sentences on the
  forms, the labels, the slabs, the flow, the fields and the test data are present, each computed from
  the run (a run with `--flow` and one without differ in that sentence and in no other; the sentence on
  test data names the ROSE-1 test folder and the Giarratano regions 31 to 55; the known misses are as
  many as 8.6 has items). A `large` label says "calibrated for these pictures" exactly when a record of
  `labels.CALIBRATIONS` has the digest of its preset, its slab, its pixel size and the digest of the
  parameters of its networks (the test gives a record and takes it away), and else that it is not.
  `run.json` holds the forms, `randomise.PARAMS` and every policy record with its tag, and a second
  process with another policy record is refused by the digest.
- T-F2 (9) The joint fit on planted truths (4.3, step 2, rule 5): on renderings of the synthetic network
  that stand in for real pictures, each of the four forms planted at one point is fitted by all four
  candidates; the fit returns the planted `speckle_cv` within its interval (the percentiles of 200
  bootstrap draws, 4.3) for the planted form; it writes "not decided" for a number whose interval is its
  box or ends at an edge of it, fits again with that number held at the preset's value and freezes the
  numbers of that last fit; it refuses to make a layout of a picture of a check part, or to render one,
  before its numbers are frozen. And the measure of ridge brightness of the cost is held against a
  planted picture with dim lines beside bright ones: the test says which share of the planted lines
  the measure took, and the report of a fit carries that share. Needs no real picture.

## 10. Work packages

### 10.1 The networks to build and check on, until the capillary model is in the package

The port of the capillary model has started and will take some days; its first network comes with its
third wave (12). Until then the instrument is built and tested on four kinds of stand-in. None of them is
a network of the capillary specification, so nothing that is found on them is a result about the model's
eyes. The files of (b) and (c) lie in the cache directory (`~/.cache/vivarium_eye_vessels/octa_gate/`, or
`VEV_DATA_DIR`; 21 files, copied there on 3 December), which is not distributed: the tests that read them
are skipped elsewhere (`tests/octa_helpers.cached`).

**(a) The synthetic network of the first check**, which a test builds; it needs no file
(`tests/octa_helpers.gate_network()`; the reference was `gate_network()` in
`judging_instrument/answer_work/scripts/a7_gate.py`). Lengths in mm, angles in degrees from +x towards
+y.

- Capillaries (radius 0.00325, depth 0.030, kind 3, role: a capillary of a bed, 2.1; bed 1 from package
  C on. As built they have bed 0, a pair of bed and role that the port's table does not have, since a
  capillary of a bed lies in the beds 1 to 3; the chain reads no bed, so no picture moves): two families
  of parallel straight lines, at 20 and at 110 degrees, 0.120 apart, the lines of a family at the signed
  distances (m + 0.5) x 0.120 from the origin along the normal (-sin, cos) of its direction, m = -24 ...
  23. Nodes along a line every 0.010 from -2.8 to +2.8, counted from the foot of the perpendicular from
  the origin. A piece between two consecutive nodes is kept when both nodes lie in the square |x|, |y| <=
  1.9 and its middle lies at least 0.30 from the origin.
- Wide vessels (radius 0.030, depth 0.040, bed 1; kinds 1, 2, 1; role: a drawn vessel, 2.1): three
  straight lines, through (0, 0.95) at 8 degrees, through (0, -0.85) at -6 degrees and through (-1.0, 0)
  at 96 degrees; nodes every 0.010 from -2.8 to +2.8 along each, counted from the named point; a piece is
  kept when both nodes lie in the square.
- `speed` NaN, `strand` and `tree_segment` -1; meta: `format_version` 1, `seed` 0, `field` centre (0, 0),
  side 3.0, margin 0.4, `anat` with `fovea` (0, 0), `avascular_zone` with a circle of radius 0.30 as
  `outline_mm`; flat surfaces at the depths of 2.3. 24,722 pieces, of which 17,374 reach the fine grid of
  an `angiovue_3mm` scene.

**(b) Three networks of the designs as the measuring judge cached them** (bed-coded depths; three files
each, no layer file; read through `legacy_network`, 2.3). MD5 of nodes, segments and JSON:

| Network | `_nodes.parquet` | `_segments.parquet` | `.json` |
|---|---|---|---|
| `mesh_2001_3` | 520ab22e607ce6aeeb6bb0f3a88aa129 | 4ea9fc2ade4453fa9e54472edd079ad0 | 072e2d223043118e5d4994668c0c3f91 |
| `units_2001_3` | cb2e96ab07df798ad74ffce1809522ed | 7cfc93f9ee5e2a0dc23e86ed2979f22a | e44cc774b792dd32ffdc3093065b6f89 |
| `growth_2001_3` | e43b912e21d9102c686d26c1ab23ec73 | ce3d335d656be60798d868e9da9ee2d0 | e6954524dd3c86adcfaf9d4af1cda4a9 |

**(c) Networks of the units design with their own depths and a layer file** (four files each; the layer
file is of before version 2 of the capillary specification; read through `legacy_network(...,
layer_grid=...)`, 2.3): `2001_fovea6mm` for the 6 mm check (T-A19; layers
df4e7523caaee8520751a3aa658259c5, nodes 2250d727a7929e38448651f93db6c0c4, segments
b88fdca02e168d0b4c730ae20864955e, JSON 65fc53738c9b018348a2dcd0aa5c048e), and `2001_fovea3mm` and
`57_fovea3mm`, on which the tables of 3.7 and 3.9 were made.

**(d) Networks with names, for the policy labels** (new in version 3; built by tests, no file). A legacy
network has no vessel that a label could keep or drop whole (2.3): the labels of 6.5 need a `strand` on
every piece of a bed, and they find the whole drawn vessels themselves, as chains between forks (6.5).
Which stand-ins have what:

- the phantom of the bench (`octa_measures.parallel_vessels`), `octa_helpers.network()` and
  `little_eye()` have their names as built: one `strand` for every capillary and one `tree_segment` for
  every artery or vein. Their drawn vessels are single lines without a fork, so each is one chain;
- `gate_network()` has none (every `strand` is -1). Package 8a adds
  `tests/octa_helpers.gate_network(named=True)`: `strand` of a capillary piece is the number of its line
  (0 to 95: 48 lines of each family) and -1 on a wide vessel. It is the stand-in with a zone;
- **a tree**, which no stand-in has and the labels need to be tested on (T-L14): package 8a adds
  `tests/octa_helpers.forked_tree()`, a trunk that forks twice, drawn as pieces of 10 um whose
  `tree_segment` changes every 40 um as a network of the port has it, with a few capillaries of a bed
  on its nodes. On the stand-ins above one `tree_segment` is one vessel of 3 mm, which hid that the
  format names no whole drawn vessel.

They test that the code draws what a record says (T-L11 to T-L14). They cannot test a number of a policy:
their vessels have no calibre that falls along a course and no bed, and all but the last have no tree.

**A stand-in as a network of the format** (for the data set command; new). Of the stand-ins only the
phantoms of the bench pass `interchange.validate`, of the branch and of the development branch alike,
and they hold no zone (their fovea lies at (100, 100) mm), so a data set that is read from them through
`--networks` has empty zone labels and an empty deep label; `gate_network()` and `little_eye()` are
refused by the format (keys of the description and columns are missing), and through
`--legacy-networks` there is no harness folder at all. Package 10 therefore adds
`tests/octa_helpers.as_format(tables, layer_grid)`, which makes a network of the helpers into one that
`interchange.validate` passes: the nodes in the order of the format, every column of the format, the
fourteen keys of the description, a flat layer grid. T-DS1 and T-DS2 run on the named network through
it.

### 10.2 The packages

**A rule of the machine, written into this text by the coordinator at 06:14 UTC on 4 December 2026. It
holds for every package that starts after that time.** The kernel killed three processes at 12 to 13 GB
tonight, and every run of the project shares that memory. Two were tests of deliberately broken code; the
third was a probe of this instrument with a value far outside its range (`speckle_depth_um=1e9` given to
`presets.plateau_gain`), which took memory without end. So:

- Whatever runs code that was changed on purpose (mutants), calls a function with values outside its
  range to see what it does, or builds a scene of 6 mm or more, runs as
  `( ulimit -v 6000000; timeout 300 ... )` at nice 15, one such process at a time. No process of a
  package passes 2 GB (3.14).
- A value of a preset, of an acquisition or of a parameter with which the instrument takes memory
  without bound is a defect of the instrument: it is refused with a `ValueError` that names the field,
  before any array is made, and a test holds the refusal. Package C did so for `speckle_depth_um`; a
  package that finds another such value does the same and names it in its report.
- **Decided at 07:44 UTC, after the integration of package C** (which found five more such numbers and
  left their ranges to me): `Preset.smooth_px` (`acquire.merged`), the sigma of `Display.local_background`
  (`acquire.processed`), and the beam through `Preset.beam_fwhm_um`, `Preset.scan_duty` and
  `Acquisition.defocus_um` (`acquire.cell_under_beam`). Each sets the length of a filter kernel and has no
  upper bound at any door. The rule: **no filter kernel of the chain is longer than the axis that it
  filters.** A number that asks for a longer one is refused with a `ValueError` that names the field, its
  value and the limit, at the first door where the number meets a grid (the check of a preset and an
  acquisition against a scene, and the step itself when it is called alone), before an array is made. The
  records keep taking any finite number from 0 up (a record knows no grid). One test per field holds the
  refusal, and one holds that the largest value of every range of `randomise.PARAMS` passes on every
  preset. Whoever has `acquire.py` in its stage writes it (package 6); if package 6 has returned without
  it, the integrator of that wave does. The radius of the beam's kernel gets a name in `acquire.py` that
  `motion.reach_px` (package 7a, 3.5, T-A23) can take, and the list `TAKEN_FROM_ANOTHER_MODULE` of
  `tests/test_octa_package.py` holds it if it begins with an underscore.
- **Amended at 10:04 UTC, after packages 6 and 7a returned.** Package 6 had begun before the entry above
  was written and built the refusal with a bound of its own: **a Gaussian with a sigma of more than 256
  pixels of its grid is refused** with a `ValueError` before an array is made, at the door by the field
  (`smooth_px`, `display.local_background`, `noise.N.corr_fast_px`, `noise.N.corr_slow_px`, and the beam
  through `beam_fwhm_um`, `scan_duty` and `defocus_um`) and in the steps `merged`, `processed`,
  `cell_under_beam` and `zone_fields`; tests hold it. **That bound stands, and my wording 'no kernel longer
  than the axis that it filters' is withdrawn**: both keep the memory bounded, and a background that is
  smoothed over more than an eighth of the field is a setting that a preset may want. Nothing more is to
  be built for this by the integrator of the wave. Package 7a asks the beam step for the end of its
  filter through public functions and keeps its own kernels inside 257 fine pixels: that stands too; a
  name for the radius of the beam's kernel in `acquire.py` is wanted only when a third reader needs it.
- **Decided at 11:29 UTC, after package 8a (the labels) returned** with points that it passed on. They hold
  for the integrator of its wave and for package 8b, which opens `labels.py` again:
  1. *The parts of the label sets.* The brief of the packages said that all of OCTA-500 shapes nothing; this
     text says that fits of a preset use OCTA-500 not at all and that the label rules of section 6 rest on the
     training parts proper (ROSE-1 01 to 25, regions 1 to 21, OCTA-500 10301 to 10440). **This text stands**;
     the brief's sentence was the coordinator's shortening and does not hold for section 6. Validation and
     test parts shape nothing. The four start values that rest on all pictures of a set
     (`policy_all.expected_level`, `policy_thin.level`, `policy_deep.level`, `policy_deep.ring_um`) keep that
     mark and the tag 'start' until they are measured again on the training parts alone; nobody rounds,
     tunes or 'confirms' them on anything else in the meantime.
  2. *The vessel of a pixel* (6.4) is as package 8a built it: the widest piece whose lumen holds the centre
     of the pixel or whose line passes through it, else the piece of the nearest pixel that has one. The
     words 'the piece whose centre line is nearest' of 6.4 are replaced by that rule; the ridge stays e_S at
     the nearest centre-line pixel.
  3. *Chains by node numbers.* Package 8a finds the nodes of a chain by the place and depth of the ends of
     the pieces, because the scene keeps no node numbers, and counts two nodes at one place as one. The
     capillary pattern can have two nodes at one place. **Package 8b lets the scene carry the two node
     numbers of every piece from the segment table and finds chains by them**; the place of an end is used
     only for a scene that has no numbers. One test holds two nodes at one place and depth apart. No
     picture reads the numbers, so no stored picture may change; if one does, that is reported, not
     stored again.
  4. *e_S has the flow factor of 5.2.* As 6.4 is written and built, the expected value knows nothing of the
     reflectance of the scan, while the composition multiplies the flow by `flow_factor` (signal, tilt,
     vignette, floaters): under a shadow the label would draw vessels that the picture does not show.
     **Package 8b multiplies e_S, and with it the ridge, by the flow factor that the composition applies at
     that place for the reflectance of this scan**, read through the scan as the rest of 6.4. It reads no
     noise, so twenty scans of one scene with one reflectance still have the same labels. Lumen labels,
     centre lines, kinds, beds and calibre do not change: they are the truth of the network. Two tests:
     with a factor of 1 everywhere the labels are those of package 8a to the last bit; a vessel under a
     shadow that takes its expected value below the level is not `visible` and is drawn by no policy that
     asks whether a vessel is seen. Until 8b is merged the limit stands in the documents as 8a stated it.
  5. *As built, for the reviewers to weigh*: the expected footprint is 6 to 10 % larger in area than a
     picture cut at the same level; a lumen that ends exactly on a cell border is on the centre line of a
     slab whose lumen label does not have it; the corner pixels of a field without vessels are not zone;
     thinning can leave 2 x 2 pixels where three lines meet; `raster.lines` hangs on the last bits of the
     piece ends.
  The count of floaters of a scan has no bound (time, not memory): package 6 named it, and it is refused
  above 1,000 by whoever next touches `compose.py`, with a test.
- **Written at 13:58 UTC: a builder that finds work in its worktree.** The worker of the session was restarted at
  about 13:54 UTC, while packages 7b and 10 were being built; the machine stayed up and nothing on disk was lost.
  A builder or an integrator whose worktree holds changes that are not committed, or commits beyond the base
  of its wave, is the second one at that work: the first was cut and did nothing wrong. It reads `git status`,
  `git diff` and the new files before it writes, takes what is there as its own work in progress (it may be
  half written: a file can end in the middle of a function, a test can be red), checks it against its entry
  and goes on from there. It does not reset, stash, check out, clean or delete what it finds, and it does
  not write a file again from nothing because it did not write its first version. At 13:55 the worktree of
  7b (`wt/octa_7b`, `wip/octa-7b` at 663b0c3) held a changed `octa/acquire.py` and `tests/test_octa_acquire.py`
  (1,708 lines added, 244 removed), that of 10 (`wt/octa_10`, `wip/octa-10` at 663b0c3) a new `octa/dataset.py`
  and a changed `tests/octa_helpers.py`. Scratch folders of the first builders: `octa_7b_work/` and, if it is
  package 10's, `ds10/` in the scratchpad; a number from them is no evidence until it is measured again.
- **Decided at 13:58 UTC, after the wave of packages 6, 7a, 8a and 11a was integrated** (`wip/octa-instrument` at
  663b0c3). The points hold for package 8b, which opens `labels.py` again, for package 10 where it words its
  data dictionary, and for the reviewers.
  1. *One bound for every Gaussian filter, in the labels too.* The integration let the labels refuse by
     `compose._MOST_SIGMA_PX` as the acquisition does (`smooth_px` from 0 to 256 pixels of the picture, a beam of
     up to 256 fine pixels), where package 8a had refused a filter longer than its grid. **That stands.** The
     labels smooth what they expect on the fine grid with four times the sigma of the picture, so their own
     filter has up to 1,024 fine pixels: accepted (memory stays small; one such filter took 13 s at 304 A-scans
     and 35 s at 500, at a value that no preset has). `vnv/octa_continuity.py` keeps its own refusal (a pixel
     size at which its Gaussian of 20 um is longer than the shorter side of the picture): it is a door of the
     measures, which take pictures of any source, and no step of the chain.
  2. *What `visible_<slab>` is, and what it is not.* On the reference network of eye 6001 (3 mm about the fovea,
     `angiovue_3mm`, the nominal scan without motion, start values; read as a legacy network) `visible_superficial`
     marks 71.6 % of the pixels, `visible_deep` 66.6 % and `visible_all` 88.1 %; the lumen labels at half a pixel
     or more mark 38.1 %, 32.1 % and 58.1 %, the centre lines 29.1 %, 28.8 % and 34.6 %. Hand-drawn labels of
     scans of this device and field mark far less: on the training part proper of ROSE-1 (pictures 01 to 25 of
     its training folder; Ma et al. 2021) the labels of the superficial slab mark 19.7 % of the pixels (SD 2.8,
     [Left out of this copy: two numbers of single pictures of ROSE-1.]), their thick vessels 15.6 % and their thin ones 8.2 %, and the centre lines of the
     deep slab 0.9 % as drawn (3.6 % as the evaluation harness widens them by one pixel). Added at 14:04:
     the traced regions of the Edinburgh set (regions 1 to 21, 91 x 91 pixels each; Giarratano et al.) mark
     43.4 % of their pixels (SD 8.9, range 20.9 to 52.3), and the large-vessel labels of OCTA-500 (eyes
     10301 to 10440, 3 mm, projections of the whole inner retina) 6.6 % (SD 0.9, range 4.6 to 8.6). Two
     sets of hand-drawn labels of one device and field thus differ by a factor of two in how much they
     mark, and neither marks what `visible` marks. Added at 14:37: over the eight reference networks 6001 to
     6008 (the same field, preset and scan) `visible_superficial` marks 64.3 % (SD 3.3, range 60.5 to 71.6; eye 6001
     is the highest), `visible_deep` 63.3 % (range 60.0 to 66.6), the superficial lumen label at half a pixel
     or more 33.8 % (range 30.1 to 38.1) and the superficial centre lines 26.3 % (range 25.1 to 29.1).
     So `visible_<slab>` is the most that the scan can show (every vessel whose ridge is
     expected to stand above the level, at its width at half height), and **it is not what a grader draws**: a
     grader's drawing is a policy (6.5), and nothing else in the package is called one. Package 8b changes the
     first words of the definitions of `visible_<slab>`, `visible_kind_<slab>` and `zone_visible_<slab>` in
     `LABELS` and of the head of `labels.py` accordingly: they say what the label holds (the vessels of the slab
     whose ridge is expected to stand above the level that hides a vessel in this scan, each as wide as its
     expected cross-section at half height) and name the policies as the labels that imitate a grader. No
     rule and no number changes with it, so no stored label may change. Package 10 takes the wording of
     `LABELS` as it finds it and writes none of its own. For the fit (package 9): the share of the pixels that
     a policy marks, on scans of model eyes with the preset of a label set, is held against the share on the
     training part of that set before anything else is read from the policy; the numbers of ROSE-1 above are
     the first such targets (numbers measured on ROSE, with the citation; no picture and no label of it goes
     anywhere).
  3. *The ridge of a capillary in the labels and in the picture.* As 6.4 is written, e_S is smoothed on the fine
     grid, so the ridge that the labels expect of a capillary is one number wherever the capillary lies between
     the A-scans, while the picture is sampled and then smoothed: 0.93 to 1.19 of the ridge of the picture for
     `angiovue_3mm` and 0.90 to 1.26 for `triton_3mm` (a capillary of 6.5 um; a vessel of 12 um 0.98 to 1.11, one
     of 40 um within 1 %). **The rule stays as written for package 8b.** It is a limit of the labels, which the
     documents state with these numbers: a vessel near the level is in a label or out of it by its expected
     ridge and not by where it lies between two rows of A-scans. The fit measures how many pixels of a policy
     label hang on it (the vessels whose ridge lies within 0.90 to 1.26 of the level). If that is more than a
     few of a hundred, the remedy is to take the decision `seen` from the expected value in the order of the
     chain (sampled at the A-scans, then smoothed) and to leave the widths on the fine grid; that is decided
     then, with the numbers.
  4. *The tail by calibre.* With a weight of the tail by calibre the labels multiply the smoothed expected
     value above the slab by the weight, where the chain smooths the weighted tail; with one weight the two
     are the same. It stays as built and is stated with point 3 (the difference lies in the same 5 to 10 %).
  5. *The removal as an event of a scan.* The label asks whether the expected ridge stands above what the
     removal compares it with; the chain compares the speckled flow with the speckled tail at every A-scan,
     and the largest of a few looks lies below its mean in more than half of the scans. On the three cached
     test networks the removal takes the flow of the deep slab in half of twenty scans or more at 0.6 % of
     the A-scans, and the deep label draws 70 to 76 % of those pixels: about 0.4 % of the pixels of a deep
     picture carry a label of a vessel that most scans do not show. **Not changed by package 8b**; stated as a
     limit with its size. If a reviewer asks for more, the remedy is the median of the flow as the chain draws
     it, in the place of its mean, in the removal clause.
  6. *Start values that drop every capillary.* With the noise level of the composition `policy_thin` (level 2.0
     in units of the noise) keeps the capillaries of the named network on `angiovue_3mm`, where their ridge
     stands at 2.4 levels, and drops them all in the nominal scan on `triton_3mm` and `plex_3mm`, and on
     `angiovue_3mm` at background 2. Nothing is changed: these are start values. The hand-drawn labels with
     capillaries that this text names (ROSE-1, the Edinburgh regions) are of AngioVue 3 mm, so a policy for
     thin vessels is fitted on `angiovue_3mm` first; on which pictures a policy of `triton_3mm` or `plex_3mm`
     could be fitted is for the fit to say, and where there are none, their policy labels stay start values
     and the README of a data set says so for every policy (7.4, as written).
  7. *A preset that blurs a picture to one grey* (`smooth_px` 256): `visible_<slab>` is True at every pixel.
     That is the rule at a value that no device has; nothing is built for it.
- **Decided at 17:33 UTC, after the wave of packages 7b and 10 was integrated** (`wip/octa-instrument` at
  78feeba; the thirteen test files of the instrument: 1,678 passed). The points hold for package 8b where it is
  still at work, for whoever integrates it, for the documents, for the reviewers and for the stage that fixes
  their findings.
  1. *What a label reads where a B-scan was displaced.* The picture is made of the tissue at the displaced
     place, within the bounds of the slab and of the noise zones at the place where the A-scan stands in the
     picture (7b, as built; over the longest displacement, 59 um, the lower bound of the superficial slab
     differs by more than 5 um at a tenth of the places about the pit of a fovea). A label reads what its
     picture shows: the vessels at the displaced place within those same bounds. The bounds do not follow a
     displaced B-scan in this stage. The documents name it as a difference from a device, whose software finds
     the layers in the B-scan as it was taken, and package 9 says whether a fit needs it.
  2. *The reach.* The sentence of 3.5 that the reach 'is still more than the largest single step of an event'
     holds at the nominal motion only. A drawn scan can ask for a larger step (from a motion of 1.97 on
     angiovue_3mm and of 2.00 on plex_3mm, which 11.6 % and 11.2 % of drawn scans pass at amount 1; plex_6mm
     6.6 %, angiovue_6mm_hd 2.9 %, triton_3mm 0.3 %, triton_6mm none), and then the reach cuts it. The text of
     3.5 is read so. `limited` counts the A-scans whose shift was cut, in every volume (a cut B-scan of n
     A-scans counts n), and the README of a data set says what the count means. Whether the reach should grow
     with the motion of a scan is for package 9.
  3. *A run that the chain would refuse is refused before anything is written.* As integrated, a preset of a
     params file that the chain refuses (a `motion.event_rate` of -1, a gamma of 0, a `smooth_px` beyond its
     bound) ends the command at its first scan with a `DatasetError`, and `run.json` is left behind; once
     motion is rendered into data sets, a rate with which a volume would have more events than B-scans is
     refused scan by scan. The command for vessel data sets refuses what is wrong with its arguments before an
     eye is grown, and this command does the same: `acquire` gets a public check of a preset and of the
     settings of one scan that raises the chain's own `ValueError` without taking a scan, and the command
     draws the settings of every scan of the run (the randomiser and the plan of the motion are cheap) and
     checks them before `run.json` is written. It is built by the stage that fixes the reviewers' findings,
     with a test that plants the four presets that the integrator measured and a rate that only some scans
     refuse.
  4. *The frame of B-scan numbers* in `events`, `strips` and `blink_bands` of an eye that is written as a left
     eye is that of the record, before the flip, as built. The data dictionary also spells out how a number
     of the record is found in the flipped picture (column `pixels` - 1 - c where a preset exports one pixel
     for an A-scan, as all six do).
  5. *The columns of the two tables* (`TABLES` of `octa/dataset.py`) are gone through by the reviewer of the
     specification, one by one, before a data set leaves the machine: a column that changes afterwards is a
     new format version. The bound of 1,024 A-scans or B-scans and of 4,096 export pixels for a preset of a
     data set stands as a rule of the machine; the maintainer's review measures the memory at the bound.
  6. *Until 8b is merged* every data set is rendered without motion and without blinks and says so
     (`settings_not_rendered`). The rule goes out of the command with 8b; the report of the integration of
     7b and 10 lists what goes with it (three places of `octa/dataset.py`, four tests).
  7. *Events that begin inside a B-scan* stay left out (3.5, risk R9).

State, and an order that can be built. "After" names what has to be merged first; packages without a
common "after" can be built side by side, and the table of files below says who writes which file. No
two builders of one stage write one file of their own; **four files are shared by all of them** and have
a row and a rule of their own.

**Built** (branch `wip/octa-instrument`, f929a9f; 9.2): 0 measures, 1 presets and surfaces, 2 raster, 3
randomiser, 4 scene, 5 the core of the acquisition, with the first check (T-A18) met and the bench run
(8.2). What 10.2 of version 2 asked of them and they do not have is named with the package that brings
it: the nominal scan (6 and 7), T-A3 as worded (7).

| # | Package | Files it writes | After | Can start |
|---|---|---|---|---|
| C | The core amended | `octa/presets.py`, `octa/raster.py`, `octa/scene.py`, `octa/acquire.py`, `octa/randomise.py` (one line), `vnv/octa_measures.py` (the roles of its phantoms), `tests/octa_helpers.py`, the tests of those | - | now, on the branch as it stands |
| 6 | Reflectance, static noise, tails, composition, removal | `octa/compose.py` (new), `tests/test_octa_compose.py` (new); and it is the one package that edits `octa/acquire.py` and `tests/test_octa_acquire.py` in its stage | C | now, on the stand-ins |
| 7a | Motion: the plan and its arrays | `octa/motion.py` (new), `tests/test_octa_motion.py` (new) | C | now, beside 6 |
| 7b | Motion: into the chain | `octa/acquire.py`, `tests/test_octa_acquire.py` | 6, 7a | when 6 is merged |
| 8a | Labels without motion | `octa/labels.py` (new), `tests/test_octa_labels.py` (new), `tests/octa_helpers.py` (the named network and the tree: two functions added at its end) | C | now, beside 6 and 7a |
| 8b | Labels through displaced B-scans | `octa/labels.py`, `tests/test_octa_labels.py` | 7b, 8a | after 7b |
| 10 | Data set command | `octa/dataset.py` (new), `tests/test_octa_dataset.py` (new), `tests/test_packaging.py`, `tests/octa_helpers.py` (`as_format`: one function added at its end, after 8a's) | 8a (it runs with the scans that the chain takes; the full tree needs 6, 7b, 8b) | with 8a |
| 11a | The measures at equal length of line | `vnv/octa_continuity.py` (new), `tests/test_vnv_octa_continuity.py` (new) | - (it reads pictures and nothing of `octa/`) | now |
| 9 | Fit of the presets, calibration of the labels | `vnv/octa_fit.py`, `vnv/octa_graders.py`, their tests | 6, 7b, 8b, 10 (`scene_of`), 11a (its guards); **networks of the port with its solve and its drawn table** | its code and planted tests now, on 11a; its runs only after the capillary port |
| 11b | Report and validation | `vnv/octa_report.py`, its tests; the documents written anew for the whole instrument: `docs/validation.md`, `docs/model.md`, `CLAUDE.md`, `README.rst` | 9, 10; **the capillary model in the package** | only after the capillary port |
| every package | **the four shared files**, on the package's own branch | `octa/__init__.py` (its paragraph for the module that it adds, and the sentence on what the chain has), `vnv/__init__.py` (a line for every `vnv/octa_*.py` that it adds), `tests/test_octa_package.py` (its names in `PUBLIC`, its seam tests, the tests of that file that its package makes false), `setup.py` (its entry point: 10, 9, 11b) | - | resolved at its merge |
| every package | **the documents of the branch** | the sentences of `CLAUDE.md`, `README.rst`, `docs/model.md`, `docs/validation.md` and of the docstring of `octa/__init__.py` that its merge makes false, and its lines in `CHANGELOG.rst` | - | resolved at its merge |

[Left out of this copy: a passage written for the owner of the project.]

**The four shared files and the documents.** A built test asks a paragraph in the docstring of
`octa/__init__.py` for every module of `octa/` and a line in `vnv/__init__.py` for every
`vnv/octa_*.py` (`test_the_package_says_what_each_of_its_modules_holds`): the branch of every package
that adds a module is red without that edit. `PUBLIC` and the seam tests stand in
`tests/test_octa_package.py`, an entry point in `setup.py`, and `CLAUDE.md`, `README.rst`, `docs/model.md`
(its sections on the instrument), `docs/validation.md` and the docstring of `octa/__init__.py` say today
that `acquire` refuses the nominal scan and that the chain has no static noise, no tails, no
reflectance and no motion, which is false once 6 and 7b are merged, long before 11b. So: every builder
makes these edits on the branch of the package, small and at the place where they belong (a paragraph,
a name, a test, a sentence), and whoever merges resolves the one conflict that each file then has, one
package at a time, in the order of the table. Nobody rewrites one of these files as a whole before
11b, which writes the documents anew for the whole instrument. Two tests of
`tests/test_octa_package.py` are changed by name: package 6 changes
`test_the_acquisition_acts_on_every_setting_of_a_scan_or_refuses_it` (its scan has `background` 0, on
which `signal` -0.1 changes no picture once package 6 lets it act: the flow factor of 5.2 is 1 and
there is no noise; the scan gets a background above 0 and the changed background another value, so
that `signal` acts through the noise), and package C removes the list of forbidden words (point 8
below).

#### C. The core amended

[Left out of this copy: a passage written for the owner of the project.]

1. *The forms* (3.15, 4.1): `Preset` gets `look_law`, `speckle_pairs`, `looks_rule` and
   `tail_by_calibre_um`, `Noise` gets `scale_per_um`; `LOOK_LAWS`, `LOOKS_RULES`; the records check
   them (a word that is none of the list, a `speckle_pairs` outside 1 to 3, a number below 0); the
   record of a preset also refuses a `scatter_inset_um` below 0, which only `build_scene` refused.
   The four new fields of `Preset` have no default; `Noise.scale_per_um` has 0.0 (4.1).
   Values: the tables of 3.7, 3.8 and 3.9. `EVIDENCE` gets its six places per preset with the kinds and
   the words of the table of 4.1; `SPECIFIED` of the tests its rows. Three public names for what other
   packages compute from a preset (1.1): `presets.digest(preset)`, `presets.rests_on_all_scans(name)`
   (the places whose evidence says "all 39 scans"; the built test of those numbers reads it) and
   `presets.NOT_CLAIMED` (the lines of 4.7).
2. *The law of a look* (3.7): `looks_gain(speckle_cv, looks, law="lognormal", pairs=1)` with the
   Weibull quantile functions and their tables, of which the last two are kept;
   `largest_look(normals, looks, speckle_cv, law, pairs)`;
   `project` and `acquire` pass the preset's. Under `src/` no call of `looks_gain` or
   `largest_look` leaves the law or the pairs to their defaults (a test reads the sources; the
   continuity check asked that the pairs be no silent default), so that a preset of another law cannot
   be rendered with a unit of the log-normal one. The log-normal branch keeps its operations in their
   order (exp(sd q - sd^2 / 2), no general quantile function), so that its arrays stay what they are
   to the last bit.
3. *The unit V with a correlation along depth* (3.7): `plateau_gain` as specified, with the normals of
   `speckle_normals(0, "plateau", 0, j, ...)` and no more than 100 MB at once; the stream `plateau`
   (7009) in `randomise.STREAMS`.
4. *The count of looks* (3.2): `raster.occupancy(..., looks_rule="plus_one")`; `build_scene` passes the
   preset's.
5. *The network of capillary specification 3* (2.1, D24). **The sources of the built core read such a
   network already** (2.1): what this point changes is smaller than version 3 first said. The lookup of
   the two roles that the instrument writes, three lines, takes the place of
   `ROLES.index("capillary of a bed")` in `scene.legacy_network` and in the phantoms of
   `vnv/octa_measures.py` (one private function in each module, each given the tables, because the
   measures import nothing of `octa/`; a test holds the two equal), so that a later renaming cannot
   break the sources. `tests/octa_helpers.py` reads `interchange.TREE_ROLES[0]` and calls the lookup of
   `scene.py` where it finds two roles by name today, which is what fails at import under the port's
   tables, and the eleven test lines that hold role numbers read the tables
   (`tests/test_octa_scene.py`: 302, 453, 553, 558, 562, 1953, 1968, 2172, 2282; `tests/octa_helpers.py`:
   271; `tests/test_vnv_octa_measures.py`: 2541; line numbers at 7315828). The capillaries of
   `gate_network()` get bed 1 (10.1 (a)). The range of `role` from `meta["roles"]` is built and stays.
   New: a note for `flow["solved"]` false, and the note on a missing cell-free layer only where a piece
   has a speed (2.1); the count `segments_over_15um`.
6. *The record* (3.12): `record["forms"]`, `scale_per_um` of the two zones among them. And a public
   reader of the settings that the chain has no step for, `acquire.settings_without_a_step()` (7.1),
   which the data set command uses until package 7b takes it out.
7. *No pronoun for an author, a rater or a grader* (the coordinator's notes of 02:20 and 02:45 UTC).
   The summary of `in_situ_summary` held the widening by the rule of Mo et al. (2016), weighted to the
   lumens of that study, under a key with a gendered pronoun for the author; nobody has stated that
   author's pronouns, and a name does not tell them. The coordinator has renamed it on the branch: the
   key is `as_mo_2016_with_mo_lumens` (commit 7315828 on top of f929a9f: the function, its docstring and
   the test that reads it). What is left for this package: to look through the code, the tests and the
   documents of the built core for any other pronoun for an author, a rater or a grader and to write
   "they" or the name in its place. A search of the sources and tests of the instrument and of the lines
   that the branch adds to the documents found none when this was written; the search is to be made
   again on the whole documents. This text follows the same rule.
8. *The list of forbidden words leaves the repository* (the last check's finding 2, as the coordinator
   decided it; its finding 1 falls with it). `tests/test_octa_package.py` holds the rule "no source and
   no document says how the work was organised" by a list (`NOT_SAID`, `NOT_SAID_IN_A_SOURCE`) that
   spells out, each with one letter in brackets, what it forbids, and by two test sentences cut into
   pieces: a reader reads them all. The list, the two sentences and the test that reads them are
   removed. What stays in that file is what holds a rule without naming what is forbidden: type hints
   on every function, every file that is no source and no document named with what it holds, the public
   names (`PUBLIC`). The rule itself is held by review.
9. *The other small findings of the last check*: one test for the refusal of a second name in
   `presets.preset` (a mutant without the refusal passed all 936 tests of the instrument: `preset(
   "angiovue_3mm", name="triton_3mm")` gave the Triton preset without a word), and that `preset(name=
   "triton_3mm", ...)` still works; in the test of a preset that cannot be laid out a second case with a
   `scatter_inset_um` of -1.0 um, which fails at once where the case of -1e6 um hangs without the
   refusal; in `docs/model.md` the cost of a scene and a scan in its first subsection as its last table
   has it (3.14 of this text has the numbers), and "which other jobs move less than the clock" for
   processor time; in `CLAUDE.md` and `docs/validation.md` the place of the MD5 sums of the cached
   networks (`tests/octa_helpers.py`, `CACHED`); in the docstring of `legacy_network` and in the model
   document that the outer retina with which the adapter completes an old layer file is that of the
   files it was written for and no longer that of the layer model (2.3).
10. *Tests*: T-P6, T-P7, T-R5, T-C9, T-A20, T-A21 (9.3) and those of point 9. T-A20's digests and
    numbers are taken at the tip of the branch **before** anything else of this package is written, its
    first quotient (0.697 on the built core) with them; the builder measures the three other quotients
    of T-A20 when the forms are in, writes them into 3.7 and 9.3 of this text, and compares once, on one
    machine, every array of a shot of each preset with the tip before C.
11. *Documents and shared files of the branch* (the rule of the table above): the sections of
    `docs/model.md` and `docs/validation.md` on the instrument and `CLAUDE.md` say the forms, the roles
    and what 4.7 forbids; `PUBLIC` of `tests/test_octa_package.py` gets the new names (`LOOK_LAWS`,
    `LOOKS_RULES`, `digest`, `rests_on_all_scans`, `NOT_CLAIMED`, `settings_without_a_step`);
    `CHANGELOG.rst` its lines.

**Which pictures change: none.** Every array of a shot of every preset is the array of f929a9f (T-A20);
the stand-in networks keep the roles that they have (role 9 for their capillaries and 0 for their drawn
vessels under the thirteen roles of the base), and the capillaries of the synthetic network change
their bed, which no picture reads. What does change: a shot's record has one key more and a
scene's counts one count more; `EVIDENCE` has six entries more per preset; a network without a solve
gets one note where it had another; and a preset that somebody has given a `speckle_depth_um` above 0 (no preset
of the package has one) gets another unit V, because the built core divides such a picture by the gain
without the correlation, so that its wide vessels read below one V: that picture changes, and it was not
in units of V before.

**For whoever merges** (the last check's finding 8; no fault of the branch). A trial merge of f929a9f
into the development branch at 3cbe420 conflicts in seven files: `CHANGELOG.rst`, `CLAUDE.md`,
`README.rst`, `docs/model.md`, `docs/validation.md`, `retina/hemo.py` and `tests/test_retina_layers.py`.
In the two code files the development side is the one to take (its `hemo.relative_viscosity` and its
layer test with the corrected outer retina). Both branches call their new section of `docs/model.md`
section 12: the instrument's section and every reference to it are numbered again. With that the
instrument works on the base of the development branch: of the 2,307 tests of the merged tree all pass
but the test of the word list, which point 8 removes. No source and no test of the branch cites a
section number of a document, and no code of the instrument reads a default of the layer model (2.2),
so no picture moves by the merge.

[Left out of this copy: a passage written for the owner of the project.]

- *OCTAGON*: 36 entries of `triton_3mm` and 35 of `triton_6mm` name it. Fitted on its pictures:
  `speckle_corr`, `removal_residue`, `smooth_px`, the fourteen numbers of the two noise zones,
  `motion.bright_strength`, `motion.raise_share`, `motion.raise_mean`, `display.white_grey`,
  `display.jpeg_quality`. Start values of experiments that were chosen against its statistics:
  `overlap_b` (T3), `speckle_cv`, `slabs.deep.gain`, `motion.event_rate`, `motion.bright_share`,
  `motion.dark_share`, `display.white_percentile`. Decided by its pictures: the cuts of the three slabs
  (D16). And of the randomiser `motion_shape` (fitted on its 6 mm pictures), with `background_sd` and
  `black_shift_sd` assumed against it. This project has no other exports of a Triton: the two presets
  would leave the package until such exports are found and every number of the list is fitted on them,
  and `motion_shape` would be fitted on AROMA or the Edmond controls.
- [Left out of this copy: a passage written for the owner of the project.]
- Nothing of `angiovue_6mm_hd`, `plex_3mm` and `plex_6mm` names either set.

#### 6. Reflectance, static noise, tails, composition, removal

- *Sections*: 5.2 (reflectance), 3.8 (tails; lines and blinks of a volume are 7b's), 3.9 (zones,
  static noise with `scale_per_um`, composition, removal, the masks), 3.12 (the keys `reflectance_log10`,
  `reflectance_parts`, `replica`, `replica_left`, `removed_flow`), 1.3, point 4 (the keys of the
  streams `floaters`, `noise` and `tail`), T-A22.
- *Reference code to port*: `judging_instrument/answer_work/scripts/a4_compose.py` (the whole
  composition as it produced the tables of 3.9; its `cells_of`, its noise fields and its rule of removal)
  on `chain2.py`; for the reflectance the export prototype (`design/export/proto`), whose floaters,
  tilt and vignette are those of 5.2.
- *Public functions* (`compose.py`; all arrays on the A-scan grid of the picture unless said):

      def reflectance(shape: tuple[int, int], acquisition: Acquisition, seed: int
                      ) -> tuple[np.ndarray, dict[str, np.ndarray]]
          # Lr of 5.2: log10 of the reflectance at every A-scan, and its parts (signal, vignette, tilt,
          # floaters) for the record; floaters from generator(seed, "floaters", 0, 0), for each in turn
          # centre u, centre v, length, width, angle, depth
      def flow_factor(log10_reflectance: np.ndarray, signal: float, flow_coupling: float) -> np.ndarray
          # clip((Lr + 1) / 0.5, 0, 1) x 10^(flow_coupling x (Lr - signal))
      def noise_gain(log10_reflectance: np.ndarray) -> np.ndarray          # g = max(0.55, 1 + 2.164 Lr)
      def zone_fields(scene: Scene, seed: int) -> tuple[np.ndarray, np.ndarray]
          # u_Z of the two zones, zone Z from generator(seed, "noise", 0, Z)
      def static_noise(scene: Scene, fields: Sequence[np.ndarray], slab: str, unit: float,
                       gain: np.ndarray, background: float) -> np.ndarray   # N_S of 3.9, with scale_per_um
          # `fields` are the u_Z of the zones or, for the noise level of a place, constants: with
          # fields of 0.975 and unit=1 it gives theta_S of 6.4 before its floor of one grey level
      def tail_weights(scene: Scene, slab: str, shifts: np.ndarray | None = None) -> np.ndarray | float
          # the weight of the tail of a slab at every A-scan: tail_weight, or by calibre (3.8) where
          # tail_by_calibre_um > 0, from the calibre map of the lumen above the top of the slab, which
          # the scene keeps (Scene.kept) and which is read through the shifts of the volume: the
          # integer array (rows, columns, 2) of 3.5, None for a volume without a displacement
      class Composition(NamedTuple): linear; raw; replica; replica_left; removed_flow
      def composed(flow: np.ndarray, tail: np.ndarray | None, noise: np.ndarray, rule: SlabRule,
                   residue: float, unit: float) -> Composition              # the three cases of 3.9

- *In `acquire.py`*: the tail of a volume is a second projection of the cells above a slab,
  `project(scene, sampled, seed, volume, speckle_cv, slabs, stream="tail", above=True)` (the argument
  `above` is this package's; with it a slab takes the cells above its top that are seen, and nothing for
  a slab from the ILM); `flow` and `tail` of every volume are multiplied by `flow_factor` before the
  merge; the line `composed = preset.slabs[name].gain * flow` becomes the call of `compose.composed`;
  `Shot.raw` is the display of `raw`; the entries `signal`, `background`, `tilt`, `vignette`, `floaters`
  and `tails` leave `_WITHOUT_A_STEP`, and the tests that hold them refused become tests that they act.
- *A built test that this package changes, by name*:
  `test_the_acquisition_acts_on_every_setting_of_a_scan_or_refuses_it` (`tests/test_octa_package.py`).
  It holds that every setting, changed alone, changes a picture or is refused, and its scan has
  `background` 0. On that scan `signal` -0.1 does neither once this package lets it act: the flow
  factor of 5.2 is clip(0.9 / 0.5, 0, 1) x 10^0 = 1 and there is no noise, so `without_effect ==
  ["tilt_angle"]` fails. The scan of the test gets a background above 0, and the changed value of
  `background` another one, so that `signal` acts through the noise; the builder edits the test on the
  branch of the package (the rule of the shared files, above).
- *Tests*: T-A11, T-A12, T-A16, T-A19, T-A22, the clauses on tails and background of T-A4 and T-A10;
  the bench B6 and B7 once, reported in 8.2 (B7 is known not to be met). T-A12 needs a layer grid with
  a pit for a zone without thickness: the helper of the built tests that makes one stands in a test
  file and cannot be imported, so this package writes its own in `tests/test_octa_compose.py`.
- *Needs*: C. The files of 10.1 (c) for T-A19, which is skipped without them.
- *Hands on*: to 7b an `acquire` whose only refused settings are `motion` and `blinks`; to 8 the noise
  level of a place for theta_S of 6.4 (`labels` calls `static_noise` with fields of the constant 0.975
  and unit 1, and `noise_gain`; it makes no noise of its own: 6.4) and the masks of the removal; to 9
  every number of step 5 and 6 of the fit.

#### 7. Motion

*If your worktree already holds work when you begin: the entry 'Written at 13:58 UTC: a builder that finds
work in its worktree' at the head of 10.2 holds for you. Read it first.*

- *Sections*: 3.5 with its paragraphs on the order of the draws, on the convention of a displacement
  and on the reach, 3.6 with offsets, the lines and blinks of 3.8, 3.10, 3.12 (the keys `volumes` with
  `shift_px`, `strips`, `rise`, `line_gain`, `blink`, `displacement_um`, `doubling_um`, `limited`),
  1.3, point 4 (the keys of the streams `plan`, `strips` and `texture`), T-A23.
- *Reference code to port*: `judging_instrument/answer_work/scripts/a6_motion_strip.py` (`plan`,
  `strips`, `sampled` with offsets, as it produced the numbers of 3.5); the thin volume
  (`design/physics`) for the events, the export prototype for the kinds of lines and the texture. The
  reference is not the rule in three things that 3.5 says: the order of the draws, the sign of dy, and
  the limit of a sum of offset and strips.
- *7a, public functions* (`motion.py`; a plan is plain arrays, so that the labels can read it from the
  record of a shot):

      @dataclass(frozen=True)
      class Plan:                      # one volume
          offset_um: np.ndarray        # (lines, 2): displacement of every B-scan, along x and along y,
                                       # in the frame of the eye (3.5)
          bright: np.ndarray           # (lines,): strength of the bright line of each B-scan, 0 for none
          gain: np.ndarray             # (lines,): gain of its dark line, 1 for none
          rise: np.ndarray             # (lines,): the small raise of each B-scan
          blink: np.ndarray            # (lines,) bool
          events: tuple[dict[str, Any], ...]      # what was drawn, event by event, for the record
      def reach_px(preset: Preset, beam_fwhm_um: float) -> int             # 3.5; the end of the filter
                                       # from the code that filters
      def plan(preset: Preset, seed: int, volume: int, motion: float, blinks: int) -> Plan
      def strips(preset: Preset, seed: int, motion: float) -> tuple[np.ndarray, np.ndarray]
          # displacement (um, x and y) of every row and of every column of the merged picture:
          # two arrays of the shape (lines, 2)
      def shifts(grid: Grid, volume: int, offset_um: np.ndarray, strips: tuple[np.ndarray, np.ndarray],
                 reach: int) -> tuple[np.ndarray, np.ndarray]
          # the shifts of a volume by the convention of 3.5: an integer array (rows, columns, 2), fine
          # pixels along x and along y, summed in um, rounded with numpy.rint and limited to the reach;
          # and a boolean array (rows, columns) of the A-scans whose shift the reach cut
      def texture(shape: tuple[int, int], seed: int, volume: int) -> np.ndarray     # 3.10
      def rise(plans: Sequence[Plan], textures: Sequence[np.ndarray]) -> np.ndarray  # 3.10, on the picture grid

  Tests on arrays, without a picture (T-A23): the order and the count of the draws; that the events of
  a plan at `motion` 0.5 are the first events of the plan at 1, on the same lines, with half the steps,
  and that its raised lines are among those of the plan at 1; the rates over 200 seeds; the reach; the
  sign and the rounding of a shift.
- *7b, in `acquire.py`*: `cells_at_a_scans(scene, beam_fwhm_um, volume, shifts=None)` reads displaced,
  with the array of `motion.shifts` (the reference algorithm of 3.6: the three maps on the fine grid,
  then sampled; the kept cells of the undisplaced scan are used where a line is not displaced, and a
  test requires the same arrays); `compose.tail_weights` gets the same array;
  `flow` and `tail` of a line times the gain of its dark line, 0 in a blink band; the bright lines of
  3.10 after the smoothing; the record, with `shift_px` of every volume and `limited`; `motion` and
  `blinks` leave `_WITHOUT_A_STEP`, `acquire.settings_without_a_step` and the rule of the data set
  command that reads it are taken out (7.1), and `test_the_nominal_scan_is_not_taken_yet` becomes the
  test that `acquire(scene, seed)` gives the nominal picture.
- *Tests*: T-A13, T-A15, T-A3 as worded (in a process of its own), the sentence on motion of T-A2, the
  seam "every scan that the randomiser draws is taken".
- *Needs*: C for 7a; 6 merged for 7b.
- *Hands on*: to 8b the shifts of every volume, from the record (`shift_px`); to 9 the numbers of
  step 7; to 10 the nominal scan and every drawn scan.

#### 8. Labels

- *Sections*: 6.1 to 6.6 (and 6.7 for what `policy_large` holds and for `CALIBRATIONS`), 1.2 (b), 2.3
  (no policy label for a legacy network), 3.12.
- *Reference code to port*: `judging_instrument/answer_work/scripts/a5_visible.py` for 6.4 (its `theta`
  and its rule, there on the picture grid); the export prototype's label module for the geometry of
  6.1 and for the exact labels; `round2/judging/sets/code/large2_rule.py` (`label_of`) for the stroke
  of the large-vessel label (it chooses piece by piece by the lumen, as the record of `policy_large`
  does, and also takes a capillary of such a lumen that its form shows, where the record takes the
  kinds 1 and 2 only: with the port's lumens that is the same set).
- *Public*: `LABELS`, `Policy`, `POLICIES`, `POLICY_EVIDENCE`, `CALIBRATIONS` (empty until a calibration
  has run), and

      def labels(scene: Scene, shot: Shot, slabs: Sequence[str] | None = None, fine: bool = False,
                 policies: Mapping[str, Policy] | bool = True) -> dict[str, np.ndarray]

- *8a* (after C; side by side with 6 and 7a): every label of 6.2 and 6.3, `visible` and its two
  companions for a slab without static noise and without tails (theta_S is then its floor of one grey
  level; the calls of `compose.static_noise` and of the removal clause are written against the
  signatures above and switched on when 6 is merged), the gain of the looks from its table (6.4), the
  policies as data with the whole drawn vessels as chains (6.5), the stand-ins of 10.1 (d):
  `gate_network(named=True)` and `forked_tree()`.
  Tests: T-L2, T-L5, T-L6, T-L8, T-L9, T-L11 to T-L14, T-C3 and T-C8 for `labels`.
- *8b* (after 7b): 6.1 through displaced B-scans and strips (from `shift_px` of the record), 6.6, and
  with 6 merged the noise level and the removal in 6.4. Tests: T-L1, T-L3, T-L4, T-L7, and the label
  clauses of T-A14 (the shape of labels) and of T-A17 (the time of the labels), which this package
  writes into `tests/test_octa_labels.py`, the one test file that it writes; T-L3 again on `plex_3mm`
  (R11).
- *Needs*: C; networks with names (10.1 (d)); the cached networks for T-L3.
- *Hands on*: to 10 the dictionary `LABELS` and the policy records with their tags; to 9 the rules whose
  numbers it sets.

#### 10. Data set command

*If your worktree already holds work when you begin: the entry 'Written at 13:58 UTC: a builder that finds
work in its worktree' at the head of 10.2 holds for you. Read it first.*

- *Sections*: 7; `retina/dataset.py` for the rules of 7.4.
- *Reference*: `retina/dataset.py` (`prepared_directory`, `check_dictionary`, the README built from
  the run and tested as written); the export prototype's command for the tree.
- *Public*: `FORMAT_VERSION`, `TABLES`, `PICTURES`, `KNOWN_MISSES`, `DATASET_STREAMS`, `FIXATION_SD_MM`,
  `other_files`, `check_dictionary`, `scene_of`, `write_dataset`, `finish_dataset` (1.1), the command
  `octa_dataset`.
- *Now*: on networks given with `--networks`, which a test writes with `interchange.save` from the
  stand-ins of 10.1 made into networks of the format by `tests/octa_helpers.as_format` (this package
  adds it; of the stand-ins as they are only the phantoms of the bench pass the format, and they hold
  no zone), with the scans that the chain takes at the time. **Before 6 and 7b no drawn scan is
  taken**: `draw` at `amount` 0 still asks for background and tails, which the built `acquire` refuses,
  so the command renders every scan with the refused settings at the values at which their steps do
  nothing and says so in `run.json`, in every row and in the README (7.1,
  `acquire.settings_without_a_step`). The tree, the rows, the closing step, the harness folders,
  README and dictionary can all be built and tested so.
- *To decide in this package and to have reviewed before the first data set leaves the machine*: the
  full list of the columns of the two tables (7.3).
- *Tests*: T-DS1 to T-DS7.
- *Needs*: 8a for the labels and their dictionary; 3 (built) for the settings of a scan; C for
  `presets.digest`, `rests_on_all_scans`, `NOT_CLAIMED` and `acquire.settings_without_a_step`; nothing
  of 6 and 7 to be built, everything of them to be complete. Its run without `--networks` needs the
  capillary model in the package.
- *Hands on*: to the harness, outside the package, folders that it reads as they are (7.3); to
  packages 9 and 11b `scene_of`, by which the fit eyes, the calibration eyes and the report eyes are
  made in memory; to package 11b the data sets of its report.

#### 11a. The measures at equal length of line

- *Sections*: 8.8. *Reference code to port*: `octa/continuity/real/code/cont_measures.py` and
  `tracer.py`, with their 58 checks on synthetic pictures.
- *Public* (`vnv/octa_continuity.py`; like the measures of 8.1, no function knows whether a picture is
  real):

      LINE_MM_PER_MM2 = 15.0
      def continuity(picture: np.ndarray, pixel_um: float, valid: np.ndarray | None = None,
                     line_mm_per_mm2: float = LINE_MM_PER_MM2) -> dict[str, float]
          # 8.8: W, the cut for that length of line and, at that cut, the closed share, the free ends
          # per mm, the run weighted by length, the depth of a gap and the share of the largest piece;
          # the floor level; the beading along strands
      QUANTITIES: tuple[str, ...]              # the keys of that dict, with a line each

- *Tests*: T-K1. *Needs*: nothing of `octa/`; it can start now, beside C. *Hands on*: to 9 the
  statistics that the joint fit keeps out of its cost and guards with (4.3, rules 4 and 8); to 11b the
  rows of 8.8.

#### 9. Fit of the presets, calibration of the labels: what it waits for

It waits for three things, all of them: **(i)** networks of the capillary specification as the port
writes them, with the solve of flow (the port's work package K) and the drawn table (M), which is its
fourth wave, for the fit eyes 9000 to 9007 and the calibration eyes 9000 to 9023; **(ii)** packages 6,
7b, 8b and 10 merged, because steps 3 to 7 of the fit and the labels need the whole chain and
`dataset.scene_of`, and 11a, with which it guards; **(iii)** the real sets in the cache directory
(ROSE-1 on request from its authors; the others public).

Public names, so that the two modules can be written against each other and against 4.3:

    # vnv/octa_fit.py
    FIT_PARTS: dict[str, tuple[str, ...]]     # preset -> the file names of its fit part (4.3)
    CHECK_PARTS: dict[str, tuple[str, ...]]   # preset -> the file names of its check part: the lists of
                                              # 4.3 to the name
    def real_files(preset: str, part: str = "fit", frozen: Path | None = None,
                   labels: bool = False) -> list[Path]
        # the files of a part in the cache directory; raises for a test part, with labels=True for a
        # validation part as well, and for a check part without the frozen report of the fit
    def real_statistics(preset: str) -> dict[str, Any]
        # step 0, and its table by part: the one function that reads real pictures of a check part
        # before the freeze, and it reads the four statistics of the cost only (4.3)
    def layout(picture: np.ndarray, pixel_um: float, preset: Preset, tracing: np.ndarray | None = None
               ) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any]]
        # a real layout as a network (4.3): thin lines with lumens by the curve made with K0, wide
        # vessels as strokes
    CANDIDATES = ("K1", "K2", "K3", "K4")
    def joint_fit(preset: Preset, layouts: Sequence[Any], real: Sequence[Mapping[str, float]],
                  candidates: Sequence[str] = CANDIDATES, free_overlap: bool = False,
                  seeds: int = 3) -> dict[str, Any]
        # rules 1 to 6 of the procedure: the declaration, the planted truths, every free number with
        # its interval and its verdict, the frozen numbers and their digest
    def check(report: Mapping[str, Any], layouts: Sequence[Any], real: Sequence[Mapping[str, float]]
              ) -> dict[str, Any]              # rules 7 and 8: once, on the check part
    # the command: vnv_octa_fit PRESET --steps 0,1,2,... | --labels

    # vnv/octa_graders.py
    Z_STAR = 1.61; MARGIN_PX = 0.51; T_ALL = 64                # and Z_HI, Z_LO, REACH_THICK_PX,
                                                               # LEVEL_THICK, S_THIN, L_THIN_PX, D_RING_PX, S_DEEP
    def estimator(picture: np.ndarray, pixel_um: float, valid: np.ndarray | None = None) -> pd.DataFrame
        # 6.7: the pieces of every centre line that a picture shows, each with its place, its length,
        # its ridge grey, its z and its width at half height
    def rule_all(picture: np.ndarray) -> np.ndarray
    def rule_thick(picture: np.ndarray, pixel_um: float) -> np.ndarray
    def rule_thin(picture: np.ndarray, pixel_um: float) -> np.ndarray
    def rule_deep(picture: np.ndarray, pixel_um: float) -> np.ndarray
    def rule_large(picture: np.ndarray, pixel_um: float) -> np.ndarray
        # 6.8: the five rules of the picture alone, each a bool label; measuring instruments
    def calibrate_large(pictures: Sequence[np.ndarray], truths: Sequence[Mapping[str, np.ndarray]],
                        pixel_um: float, cuts_um: Sequence[float] = tuple(np.arange(13.0, 26.5, 0.5))
                        ) -> dict[str, Any]
        # 6.7: `truths` are the labels of each picture (`centreline_all`, `centreline_kind`); returns
        # the cut, the width curve and what a calibration reports, as the record of 6.7 without its
        # digests, which the caller adds
    def read_again(shots: Sequence[tuple[Mapping[str, np.ndarray], Mapping[str, np.ndarray]]],
                   pixel_um: float, real: Mapping[str, Mapping[str, float]]) -> dict[str, Any]
        # the report of 6.9: `shots` are, for each calibration eye, its pictures by slab and its labels;
        # `real` the numbers of the real training parts that each row of 6.9 is held against

What of it does not wait and can be built now, by a builder who touches no file of the others:

- `vnv/octa_fit.py` with its lists of files (the parts of 4.3, the check parts among them, to the
  name), its refusals (T-F1), step 0 (reading real pictures with the built measures: it needs no
  network), and the joint fit of step 2 as code, on planted truths (T-F2);
- the real layouts of step 2 (`octa/forms/code/layouts.py`, `forms.py` as the reference): they are
  networks made from real pictures and need the built core only. The joint fit on real layouts could
  be run on the fit parts as soon as C is merged; what it may **enter** still waits for its rule 8 (c),
  the guard on networks of the port, and nothing is entered before;
- `vnv/octa_graders.py`: the port of the measuring instruments and of the calibration (6.7, 6.8), with
  T-G1.

Its results, when it runs: the fitted presets with `EVIDENCE` and fit reports, first A3, T3, P3, then
the 6 mm presets; the numbers of 6.5 on the training parts and the calibration of 6.7; the real numbers
of A3 measured again on the fit part (step 0); the tables of 3.7, 3.9 and 8.3 written again. Tests:
T-F1, T-F2, T-G1, T-L10.

#### 11b. Report and validation: what it waits for

It waits for 9 and 10, for the capillary model in the package (the port's fifth wave, with eight report
eyes and thirty for V1 that are no fit eyes), and for the harness, which lives outside the package.
`vnv/octa_report.py` has the command `vnv_octa_report` and one public function, `report(presets, eyes,
out) -> dict[str, Any]`, which prints the tables of section 8 from `dataset.scene_of`, the measures and
the measures at equal length of line, and which also measures what the rendering of a network keeps of
its beading with the speckle off (8.6, item 19). With 11b, `scene.legacy_network` and the stand-ins of
10.1 (b) and (c) leave the package, the tests that read the cached files (2.3: five built test
functions with 14 cases, and T-A19 and T-L3) are measured again on networks of the port and their
windows set again, and the documents of the package are written anew for the whole instrument.

**What the packages depend on from outside**: 9 on the real sets being in the cache directory; 9 and
11b on networks of the port; 11b on the harness; the first check, 6 and 8b on the files of 10.1 (b) and
(c) for the tests of 2.3 that read them, which are skipped without them.

Fallbacks, decided now so that a failing step does not stop the build:

- If the noise by zones (3.9) cannot be fitted to the core of the zone and to the slope inside it
  together (step 5), K gets the saturating form with a third number per zone; then `scale_per_um`; if
  that fails too, the export prototype's form is taken (one field per slab of the software, with its
  fitted numbers and a profile in zone radii), at the price of slabs that do not share their noise.
- If the white per picture or the local background fail on more real pictures, the display falls back to
  the export prototype's per-device white and black.
- **If no candidate of the joint fit passes the conditions of its rule 8** ((a), (a'), (b), (c), (d) and
  the two conditions of a form: 4.3), the preset stays as it is, the misses of the candidate with the
  lowest cost on the check part are written into `EVIDENCE`, and the README of a data set says so. With
  a check part of five scans that is the likely end for `angiovue_3mm` (4.3, "What so small a check
  part can carry"). The build does not wait for a new mechanism (version 2 said the same of ridges,
  beading and grain of a one-volume device).
- If T-L10 finds the thin label more than 0.6 on the thick one, the thin rule is changed in work
  package 9 with a new tag (6.5).
- If the port's first networks do not pass `check_network`, or carry roles that the two lookups of 2.1
  do not find, that is a fault of one of the two specifications and is settled between them before a
  picture of such a network is used; the instrument is not bent to read it.

## 11. Open risks, and questions for the owner

### Risks

R1 to R21 keep their numbers from version 2, each as it stands now; R22 to R29 are new. (One of the
two reviews of this text numbers its findings R1 to R18, and `changes.md` keeps those numbers. In this
text an R with a number is always a risk of this list.)

- R1. **The core is built; the rest has run as scripts, and nothing is fitted.** Built as package code
  with tests: grids, occupancy and looks, the flow weight, beam and law, sampling without displacement,
  looks seen, speckle and projection, merging and smoothing, display and export, the randomiser, the
  measures (9.2); on the synthetic network and on three cached networks the core gives the numbers that
  the scripts gave (T-A18). Not built: static noise, tails, removal, reflectance, motion, labels, the
  data set command: the built core refuses the nominal scan. Run nowhere in package code: anything on a
  network of the capillary specification, which does not exist yet; the forms of 3.15 other than the
  presets' (they ran in the experiments' own chains); the policy labels; the fit.
- R2. **Slabs are too full once speeds are right.** With saturated flow, which published speeds give, the
  3 mm slabs of the final chain are 10 to 40 % too full by the fixed rule on every device (A3 density
  0.40 to 0.42 against 0.33 on the training folder, skeleton 19 to 21 against 14.0 mm/mm2; T3 0.37 to 0.39
  against 0.335; P3 0.39 against 0.28), and the slab of both complexes by 40 %. A network without a solve
  (the port's default) is rendered saturated. The red-cell column (`scatter_inset_um` 0.9) brought
  density and skeleton to ROSE-1 in E3 and left the ridges too dim. The instrument must not be fitted
  on these numbers (4.3); the cure may be the network's (R27).
- R3. **The real target is a range.** Two real AngioVue 3 mm sets differ by 1.6 in skeleton length, and
  ROSE-1 is not a healthy young sample. "Near ROSE-1" is not "right" (question 1).
- R4. **The Triton slab rule goes against a published number** (D16, question 2).
- R5. **PLEX Elite is a preset without fitted numbers** (4.6). Its start values have a gap beside a ridge
  twice too bright, half the real share of black pixels and a slab 40 % too full; on tracer layouts of
  six scans its constant and its CV ran to the edges of their boxes, and on the six check scans of the
  forms experiment the preset as it stands cost 39.1 where the fitted forms cost 3.1 to 19.7, with CVs
  of 0.15 to 0.23 where the raw volume allows 0.41 to 0.46 for its estimator: the preset is far from its
  real pictures, and what was nearer is no value that may be entered (4.3, rule 8 (d)); the continuity
  patch made 10 of 17 superficial quantities worse on it; B5 is not met as it shows a picture. Its slab rule hangs on
  `z_rpe`, whose place in the layer model is assumed and has moved by up to about 1 um with the base's
  new defaults (2.2). P6's removal residue is too small.
- R6. **Speckle and looks are a model of an effect, and its forms are open.** The raw volume of one
  research system shows another law of a look than the one every preset holds, no limit of looks in the
  light, and a correlation along depth that the presets do not have; en face pictures decide none of
  them (3.7, 3.15). Until the joint fit of 4.3 has run and been checked, every picture is made with the
  forms that the start values were set with, which are known not to be the forms of the light. Still
  true from version 2: on the one-volume devices no setting gives grain of wide vessels and beading of
  capillaries together; the plateau of a wide vessel against its width is flat where real exports fall
  or rise; A3 is near with 8 looks seen and A6 with 12; T3 and P3 start with constants that nobody
  published. The cell of 5 um and the look of 5 um are part of the calibration.
- R7. **Bench targets B2, B4 and B7 are not met, B3 and B5 only without the smoothing or the processing
  of a preset** (8.2), and nothing here mends them.
- R8. **A scan of low signal does not lose capillaries** (T-S).
- R9. **Motion.** Strips of the merged picture have run once, on A3 (A6); every rate is a start value;
  Triton's start values give 1.4 bright lines per picture against 0.78; lines of part of the width are
  left out; the reach of a displacement in a defocused scan (3.5) is new and not run. Real pairs of
  scans of one eye differ in more than this model moves (3.13).
- R10. **Fields away from the fovea** are untested, and the pattern that the port carries was measured
  within 0.5 mm of the fovea only; its bed of the nerve fibre layer is under revision. On a disc field
  the nerve fibre layer is up to 440 um thick (134 cells for a PLEX `retina` slab), devices cut their
  slabs differently on the nerve head, and no real picture of such a field was measured. `temporal` is
  offered for the 3 mm presets only.
- R11. **Labels.** `visible` meets its target where it was run (A3, three configurations, as a script);
  it does not follow the local background of PLEX Elite. Four of five policy rules are start values
  that no training has used, and the labels that trainings did use held 1.3 to 3.1 times what the real
  labels hold (6.5, 6.9). A label that is read from the picture is a filter (D21). The share of the thin
  label on the thick one may come out above 0.6.
- R12. **The panel.** Both prototypes stood at 5 % against 90 %; this chain has not been before a panel,
  and every judge so far was an AI vision model.
- [Left out of this copy: a passage written for the owner of the project.]
- R14. **Cost.** The built core is measured (3.14): seconds for a scene and for a first scan, at 0.4
  and 0.7 GB. The labels, the composition and displaced sampling are not timed, and three quarters of
  the cost of a data set is eye, network and scene of the capillary model, which the port will measure.
- R15. **JPEG bytes** depend on the library; tests compare before that step. Between processors stored
  numbers need a tolerance (1.3, point 9).
- R16. **A straight display curve is assumed.**
- R17. **The capillary specification** is at its version 3 and its port has started; nothing of it
  exists as package code that writes a network. Its own declared misses reach the pictures: flow is
  owed (the spread of speed is 1.04 to 1.41 where 0.50 is measured in man, a tenth of each bed is nearly
  at rest, and an instrument that dims slow capillaries will dim it); the drawn table is an interim
  rule; fields off the fovea were not measured; the superficial slab of its pattern is more closed than
  a real one. Section 12 lists what does not fit yet.
- R18. **Leaks, found.** Version 1 would have fitted on test parts; version 2 closed that. Still open:
  the numbers of `angiovue_3mm` that rest on all 39 scans of ROSE-1 (23, and those that three other
  presets carry) are not measured again; the validation parts of ROSE-1 and of the Giarratano regions
  are not clean for pictures of a renderer fitted on the whole development part; and the check parts of
  4.3 have to stay unread (D18). **The first lists of the check parts of this text were themselves a
  leak**: they named ten scans of ROSE-1 and fourteen eyes of OCTAGON as unread, and five of the scans
  and six of the eyes had rendered layouts in the row files of the forms experiment (found by the two
  reviews; the lists of 4.3 are now made from a search of every row file, which is to be run again
  when a fit is frozen). What a search of rows cannot see is a layout that was rendered and whose rows
  were not kept.
- R19. **Reference code in a scratch directory.** The stand-in networks are in the cache directory now.
  The code that packages 9, 11a and 11b port (the forms tool and its layouts, the continuity measures,
  the graders' rules, the set maker's calibration), the real layouts, the row files from which the
  lists of the check parts are made with the script that makes them
  (`design/instrument_v3/rework/rendered.py`), and every answer and check that this text cites lie
  under a scratch directory that a restart can clear, and the machine was restarted once in the night
  in which this was written (question 12). Without the row files nobody can show that a check part is
  unread.
- R20. **Start values are single runs.** One or two eyes, two or three seeds, one network at 6 mm; the
  tolerance of 8.1 asks for eight eyes. A star in the tables of 3.7 and 3.9 is an indication.
- R21. **Fixation offset and side of the eye** (7.1) are assumed in size and form, and the left eye is a
  flip of the finished picture.
- R22. **The built core is "ready with small fixes"** by its last check. Until package C has made
  them, one refusal of `preset()` is held by no test, one test hangs instead of failing if a refusal is
  lost, and the tree fails one test after a merge with the development branch.
- R23. **The forms multiply what is untested.** Two laws, three numbers of pairs, two rules of the
  looks, a correlation along depth with a unit of its own, a tail by calibre and a floor that grows: in
  package code only the presets' combination will have rendered a picture that was held against
  anything. T-A20 and T-A21 hold the mechanics of the others, not their pictures.
- R24. **The joint fit may decide nothing.** In the forms experiment pictures of real layouts did not
  tell the law, the rule of the looks, their limit or the correlation along depth, and a constant moved
  with the lumen given to a traced line. The procedure of 4.3 is built to say "not decided" and to
  leave a preset alone, and for `angiovue_3mm` its check part of five scans can refuse a candidate and
  can hardly pass one (4.3). If it does so for every preset, the presets stay start values until data
  of another kind exist: a raw volume of a commercial band, or a known point response (question 10).
- R25. **The check parts are small and not all independent**: five scans of ROSE-1; eight eyes of
  OCTAGON, of which four are fellow eyes of eyes of the fit part and four are both eyes of two
  subjects; thirty scans of AROMA; every third place of the 6 mm scans; the Edinburgh regions have
  none left. Their statistics entered medians that earlier start values were set on. Eight candidates
  are held against each of them (4.3, rule 8).
- R26. **The cut of the large-vessel label is a property of the renderer** and is not calibrated for
  this chain: 18.2 um was read on a form with dimmed capillaries, and on a form with every capillary the
  same rule in its picture form starts at 23 to 24 um. The graders' cut and the graders' amount cannot
  both be had while rendered pictures hold more vessel of the graders' look than real ones.
- R27. **Rendered beds are too closed and too little beaded** on the networks that exist (8.6, items
  18 and 19), under every form of the instrument. A data set made now carries both, whatever the
  instrument does, and the instrument must not be bent to hide them.
- R28. **The evidence of this version is one night's.** Seven experiments, five checked by a second
  agent, some checks within ninety minutes on parts of 9 to 12 pictures with one seed; two results are
  unchecked (the renderer update, the content of a slab) and are used only as questions. The text
  itself was read by two reviewers in the same night and reworked by a third agent
  (the last part of `design/instrument_v3/changes.md`); nobody has read the reworked text against the evidence a second
  time, and its new rules (the conditions (a') and (d) of the joint fit, the chains of drawn pieces,
  the convention of a displacement, the order of the draws of a plan, the record of a calibration) have
  been run by nobody.
- R29. **What the data sets are for has no result yet** (8.9), and what trainings on simulated pictures
  alone have shown is of another renderer, on development parts, at sizes that are mostly a matter of
  how much a network marks (8.10).

### Questions that only the owner can answer

Each is one sentence, followed by what depends on the answer.

1. **Which real pictures define a healthy superficial slab at 3 mm: ROSE-1 (14.0 mm/mm2 of skeleton on
   its training folder; restricted; not a healthy young sample) or the Edinburgh regions (22.3 over all
   55 regions, 25 of which are a test part; to be measured on regions 1 to 30 in step 0 of the fit
   before anything is set against it)?**
   Depends on it: whether network and instrument together are "too full" (R2), and which of the two the
   capillary model is set against.
2. **May the Triton presets cut their slabs as AngioVue's, as OCTAGON's pictures ask and against the
   published offsets, and should a data set carry device slabs, beds, or both?** Depends on it: D16, the
   deep pictures and labels of Triton, and the same question of the capillary specification (its
   question 4).
3. **What scatters: the lumen as the network gives it, or the column of red cells inside it?** Depends
   on it: `scatter_inset_um` (0 or 0.9 um), and with it the density of a slab and the brightness of its
   capillaries (R2); it is tied to the capillary specification's question 5.
4. [Left out of this copy: a passage written for the owner of the project.]
5. **Who judges the next panel, human graders or AI vision models again?** Depends on it: 8.7, and whether AngioVue can be judged at all.
6. [Left out of this copy: a passage written for the owner of the project.]
7. **Is an exported volume wanted, beside en face pictures?** Depends on it: an axial point response
   and reflectances of the layers, which nobody has measured for this model and which D15 left out.
8. **Which population and how much artifact should training data have by default, and are the fixation
   offset and the left eyes of 7.1 wanted by default?** Depends on it: the defaults of `octa_dataset`
   (now "healthy", `amount` 1, both on).
9. **Should a data set imitate the ROSE-1 deep label, a ring of lines round the zone, which is needed to
   be scored on that test, or carry only what is visible?** Depends on it: `policy_deep` and the `__dvc`
   folder of the harness, for a test whose rows have carried no difference between labels so far.
10. **If the joint fit of 4.3 decides nothing, which is likely for `angiovue_3mm` because only five
    scans of ROSE-1 are left unread to check it on, are presets that stay at their start values
    acceptable, or is a round to be spent on data that could decide (a raw volume of a commercial
    device, a line phantom, or ROSE-1 scans that no experiment has rendered)?** Depends on it: whether
    any preset ever leaves "start value" (R6, R24, R25), and what a README may say of realism.
11. **Should a device whose constants nobody published (Triton, PLEX Elite: overlap constants of 0.50 and
    0.55) keep constants of its own, or carry AngioVue's 0.32 with its misses reported?** Depends on it:
    the start values of T3 and P3 and what the joint fit holds for them.
12. **Where are the experiments' code, the real layouts, the row files with the script that makes the
    lists of the check parts from them, and the answers that this text cites to be kept, now that they
    lie in a scratch directory?** Depends on it: whether packages 9, 11a and 11b can port what they
    name, and whether anybody can show that a check part is unread (R18, R19).
13. **Are the floor of a preset and the density of the capillary bed to be set together, the floor
    first and on vessel-free tissue?** Depends on it: step 5 of the fit and the capillary model's target
    for the length of line in a slab (25 to about 40 mm/mm2 by an unchecked experiment; 3.9).
14. **Does the first data set carry the solved flow of the capillary model, no flow, or does it wait for
    a repair of the flow?** Depends on it: the brightness of capillaries only (`--flow`; a tenth of each
    bed would be dimmed), and the same question of the capillary specification (its question 2).
15. **Are the interscan times of `angiovue_6mm_hd` (5.0 ms) and `plex_6mm` (3.5 ms) meant as those of
    the 3 mm patterns, or as what 400 and 500 A-scans in a B-scan give?** Depends on it: the flow
    response of the two presets once flow is solved; nothing while it is saturated.
16. **May the first data set carry the labels `all`, `thick`, `thin` and deep by rules that are start
    values, or does it wait for the experiment on labels drawn from the truth with the graders' choice
    and strokes?** Depends on it: whether the harness folders for the Giarratano regions and for ROSE-1
    are written into the first data set, and with which tags.
17. **May the documents of the package quote numbers measured on the raw volume, whose record states no
    licence, with its citation, as this text does?** Depends on it: the evidence of kind R in the
    presets, and D4, of whose second form that volume is the only evidence.
18. **Are trains of red cells in single file wanted in the chain, at about twice the time of an
    acquisition?** Depends on it: 2 to 3 free ends per mm in a tracer's drawing of a rendered bed and a
    more open deep slab at a fixed share of white, by the continuity check; this text leaves them out
    (3.7).

## 12. What the instrument requires of the network and of the layer model

Each requirement, and whether `capillaries_spec_v3.md` (version 3; 441,310 bytes, md5
52e1cf80ac63e94f77e5d593c27b095d) meets it. "Met" means that the specification says it, and "built"
that the package has it: the layer model, the randomness of the tissue, blood and the exchange format
are built (the base, merged into the development branch); the generator of the beds is being ported and
has written no network. Rows Q1 to Q25 keep their numbers from version 2; Q26 to Q30 are new.

| # | Requirement | State |
|---|---|---|
| Q1 | Four objects in exchange format version 1: nodes (`x`, `y`, `depth`), segments (`a`, `b`, `radius`, `kind`, `bed`, `role`, `speed`, `strand`, `tree_segment`), meta, layer grid; `interchange.load` and `capillaries.network` return them | **Met**; the format is built (`interchange.validate`, `save`, `load`). `capillaries.network(state, nodes, centre, side, params, layers, plan, flow, nerve_fibre_bed)` comes with the port's third wave |
| Q2 | Units: mm for places, depths and radii, mm/s for speeds; finite values; `interchange.validate` refuses others | **Met and built** (no depth outside -0.3 to 1.5 mm, no radius above 0.2 mm); the instrument checks again (2.1) |
| Q3 | The network complete to the border of 2.1 beyond the field on every side (86 to 161 um by preset), the same in every field of the eye | **Met**: a margin of 0.4 mm is saved, and a halo of 1.0 mm is built beyond it so that two fields agree where they overlap |
| Q4 | Straight pieces of at most 15 um | **Met**: at most 12 um for a drawn vessel, 12.5 um for any other |
| Q5 | `radius` is the lumen, one meaning for every vessel | **Met** as a format. Which lumen is right for pictures (6.5 um chosen for the speed of red cells; histology 6.9 to 8.3) is its question 5 and this specification's question 3 |
| Q6 | `depth` of the centre of the lumen below the ILM of the layer model, with everything that moves a vessel in depth already in it; negative values allowed and said | **Met and built** in the format |
| Q7 | A lumen never left without a slab: an inner surface over vessels that rise above the layer model | **Met, and simpler than in version 2**: `z_ilm` is 0 everywhere in a network of the port; a lumen above it (a negative depth) is taken by every slab that begins at the ILM (3.7), and the depth axis reaches it (3.1) |
| Q8 | The surfaces `z_ipl_inl`, `z_inl_opl`, `z_opl_onl` on a grid over field and margin | **Met and built** (eleven surfaces on a grid of 20 um at whole multiples of 0.02 mm, so that two fields share their points) |
| Q9 | The surface that a device fits to the pigment epithelium, apart from Bruch's membrane, for the Zeiss rule | **Met** in form: `z_rpe` and `z_bm`. Its place is assumed (a quarter of the distance from the external limiting membrane to Bruch's membrane), and that distance has changed in the base since version 2 (2.2): `z_rpe` lies up to about 1 um otherwise, and the Zeiss cuts with it. Inside 0.9 mm the Zeiss rule still cuts below the deep bed, so that a fifth of the deep bed of a 3 mm field is in the Zeiss superficial slab only; the pictures are the better for it (3.9) |
| Q10 | The beds where each device's slab rule expects them, with a target | **Met** for the deep bed. **Not met** for the Triton as this specification cuts it (D16), and no target says where the intermediate bed lies; new in its version 3: 15 % of the intermediate bed lies above the border at which one preset ends its superficial slab (its question 4) |
| Q11 | `speed` on every piece, as the mean over the lumen, NaN where not solved, 0 only where there is no flow | **Met**; and a network may be made without a solve (`flow=False`, the default of the port): every speed is then NaN, `meta["flow"]["solved"]` is false, and the instrument renders it saturated and says so (2.1, 7.1) |
| Q12 | The thickness of the cell-free layer under a fixed key of the JSON | **Met now**: `meta["flow"]["cell_free_layer_um"]`, written with a solve. Without a solve the key is absent, and nothing reads it (every weight is 1) |
| Q13 | Red-cell speeds at the published level, and few capillaries nearly at rest | **Not met, and declared so**: "flow is owed" (its risk 1): the spread of speed is 1.04 to 1.41 where at most 0.90 to 0.95 is asked, 10 to 13 % of the length of a bed is nearly at rest, and the solve needs more pressure than the trees have. The flow response of 3.3 would dim a tenth of each bed; the default of the data set command is without flow (question 14) |
| Q14 | `kind` and `bed` defined by what a vessel is, not by its lumen | **Met** (by `role`) |
| Q15 | A way to tell drawn vessels from the vessels of the beds, for the labels | **Met, with other numbers than in version 2**: twelve roles, the drawn ones `interchange.TREE_ROLES` = (0, 1): a kept segment of the node table and a stem. The instrument reads the tuple, never a number (D24). The large-vessel label needs no role: it goes by kind and lumen (D22) |
| Q16 | A name for a whole vessel, stable between fields, for labels that keep or drop a vessel whole | **Met for the vessels of the beds, not for the drawn ones.** `strand` names a whole vessel on every piece that is not drawn. `tree_segment` on a drawn piece is the row of one straight segment of the node table, which the port cuts into pieces of at most 12 um: it names no vessel (on one eye of the engine a segment is 39 um long in the median, and a vessel between two forks is 7 segments and 261 um: 6.5; the builder's review, run again for this text). Nothing is asked: the instrument builds the whole drawn vessels itself, as the chains of drawn pieces between forks (6.5), and reads `tree_segment` for nothing. A strand that leaves what a field saves can have two numbers in two fields, and a chain ends at the edge of what a field saves; a label of one field does not see either |
| Q17 | The avascular zone as a closed polygon whenever a field holds a piece of the terminal ring | **Met**: `outline_mm` through all nodes of the chain of the ring, written also by a field that holds a part of it, and null for a network that saves no piece of the ring |
| Q18 | Field centre, side and margin, landmarks (fovea) and traits in the JSON | **Met** |
| Q19 | Fields on the disc and in the periphery without steps in depth | **Met** as specified; **untested**, and less is known than in version 2: the pattern was built and measured within 0.5 mm of the fovea only, and its bed of the nerve fibre layer is under revision (R10) |
| Q20 | No reflectance of layers | **Not required** (D15) |
| Q21 | Networks that exist: packages 9 and 11b need eyes of the specification, with fit eyes kept apart from the eyes of reports and panels | **Not met yet**: the port's first network comes with its third wave, the solve and the drawn table with its fourth, the model in the simulation with its fifth. Until then: the stand-ins of 10.1. Fit eyes 9000 to 9007 and calibration eyes 9000 to 9023 are kept from the reports and panels of the instrument. **The capillary specification does not name these seeds**, and its own reports and calibrations run on eyes that it chooses: a sentence is asked of it (below) |
| Q22 | (was implied by version 1: no lumen of a wide vessel in a slab below the one that shows it) | **Not required.** With the limit on the looks (3.7) an A-scan does not see the lower part of a wide lumen in a deeper slab, and nothing is asked of the network |
| Q23 | The network of a field at any centre, so that the fixation offset of 7.1 can be acquired with the border of 2.1 | **Met** for `fovea` and `disc`: `capillaries.check_field(state, centre, side, params)` says whether a field can be built. **Not met** for `temporal` with a 6 mm preset |
| Q24 | Networks to build and check the instrument on now | **Met from this side** by the adapter of 2.3 and the stand-ins of 10.1, which are in the cache directory |
| Q25 | A source of variation along a capillary | **Open again.** Version 2 asked nothing, because a lumen that varies from piece to piece did not mend the beading (A8). In the forms fit's first stage 58 to 85 % of the judge's beading of a real layout was there without any speckle (numbers of that stage, which the forms check did not make again), and networks rendered with the forms of the presets are 2.7 to 2.9 SD low in the judge's beading (8.6, item 19). That something of a real bed that beads, be it its course, its crossings or its neighbours, is missing in the network is a hypothesis: no experiment has taken the speckle off a rendered network and measured what is left, and package 11b does (10.2). Nothing is asked yet; it is named so that it is not put into the instrument |
| Q26 | Roles that a reader can use without knowing their numbers | **Met** by the format's tables `ROLES`, `ROLE_KINDS`, `ROLE_BEDS`, `TREE_ROLES`, and a network carries the names of its roles: `roles` is one of the keys of its description, and `interchange.validate` requires it to be the list of the installed format. Until the port's work package A has changed the tables, the base has thirteen roles and the port's text twelve. One consequence, which both texts should say alike: `interchange.load` refuses a network whose roles are not those of the installed format, so a network written before the port's package A cannot be loaded after it, and the reverse; `check_network`, which takes the range of the roles from the description, is the door that takes both, and `--networks` (7.1) reads through `interchange.load` and therefore takes only networks of the installed format |
| Q27 | To know whether a network carries a solved flow | **Met**: `meta["flow"]["solved"]` |
| Q28 | To know what of the node table a network draws | **Met**: the key `drawn` of the description (`rule`: "stems" or "every row"). The instrument copies it into the record of a data set and reads nothing of it |
| Q29 | A cut for the labels of large vessels | **Not taken from the network.** The capillary specification writes `label_um` (15 um of average lumen) for whoever makes labels of arterioles and venules; the instrument's `lumen_artery`, `lumen_vein` and `centreline_kind` go by `kind`, and its `policy_large` by a cut that is calibrated on pictures (6.7), which is another thing: where the graders of one set stop. Both are said in the README of a data set |
| Q30 | The same eye from the same seed in every field and every run | **Met** as a rule of the port (names in the tissue; two fields agree where they overlap); **to be shown** by its reference test in the third wave |

**What still does not fit**, in one list:

1. Speeds (Q13): the flow of the pattern is uneven and declared as owed; the instrument's flow response
   is built and tested, and off in effect while networks carry no solve.
2. The Triton rule (Q10), and where the intermediate bed lies against a device's cut.
3. The Zeiss rule near the fovea (Q9), and a `z_rpe` whose place is assumed.
4. Fields off the fovea (Q19, Q23).
5. No network of the specification exists (Q21).
6. The roles of the built format and of the port's text differ until the port's first package is merged
   (Q26). The sources of the built core read a network of either table as they are; its test helpers
   and eleven lines of its tests name roles that the port changes, and package C mends that (2.1).
7. Rendered beds of the pattern are more closed than real ones (the capillary specification says so of
   its own pattern: 0.385 of a superficial slab inside closed loops where real scans of one device have
   0.158; 8.8 has the measure at equal length of line).
8. The format has no name for a whole drawn vessel (Q16): the instrument builds its chains itself.

**What this text asks the capillary specification to say**, each a sentence and none a change of its
model:

- that the seeds 9000 to 9023 are the instrument's fit and calibration eyes, and that no report, panel
  or check of the capillary model uses them (Q21; 4.3, 6.7);
- a name that says whether the solve of flow is in the package, so that `octa_dataset --flow` can
  refuse before it grows an eye (7.1); until there is one the command grows its first eye to find out;
- that `interchange.load` takes only networks whose roles are those of the installed format, so that a
  network written before the port's work package A is not loaded after it (Q26).

**What changes in the instrument when the port's first network exists** (its third wave), in this
order:

1. Package C must be merged before the port's work package A is: the sources of the built core read a
   network of twelve roles as they are (2.1), and it is the tests that break, at the import of their
   helpers; with C the helpers and the tests read the format's tables, and T-C9 holds the lookups
   under both tables.
2. `check_network` and `build_scene` are run on the port's reference networks (three eyes); what they
   refuse is settled between the two specifications (10.2, last fallback).
3. The tests that read the cached files (2.3: five built test functions with 14 cases, and T-A19 and
   T-L3) get a second form on networks of the port, with windows measured there (they are start values
   of the pair, not targets); the stand-ins stay until package 11b.
4. The data set command runs without `--networks` (7.1), first without flow.
5. With the fourth wave (the solve and the drawn table): the fit eyes and the calibration eyes are
   made, and package 9 can run.
6. With the fifth wave: package 11b, and `legacy_network` leaves the package.

In the other direction, the capillary specification says three things of an instrument model: that it
reads the four files of its section 1.3 and is specified elsewhere; that a reader which asks for the
drawn arterioles and venules takes both drawn roles; and that one which makes labels of arterioles and
venules applies the label cut of its section 4 by the lumen and the traits of the eye. The first two
are in this specification (2.1, D24); the third is Q29.
