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

**Section numbers.** A section keeps its number wherever its content stays, so that the code, the tests
and the documents of the built core, which cite sections of version 2, still find them. What is new has a
new number at the end of its chapter (3.15, 4.6, 4.7, 6.7 to 6.10, 8.8 to 8.10, 9.2, 9.3; the list of tests
of version 2 is now 9.1) and new decisions the numbers D20 to D25. Work package numbers stay (0 to 11); the one new package has the key C.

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
over, numbers do not**, and no number measured on it is the number of a preset. Neither the experiment
nor its check could read the preprint (the server refused them): the lateral scale of the volume, on
which every calibre measured in it, its beam and the tail by calibre depend, is taken from the record
alone.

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
| work packages | 0 to 11 | 0 to 5 built; C (the core amended); 6, 7, 8, 10 for builders who start now; 9 and 11 wait for networks of the port | 10 |
| the last check of the built core | - | "ready with small fixes": the fixes are part of package C; the list of forbidden words leaves the repository; a key of the measures has lost its pronoun on the branch (`as_mo_2016_with_mo_lumens`), and this text names no author, rater or grader by a gendered pronoun | 10.2 |
| [Left out of this copy: a passage written for the owner of the project.] | | | |
