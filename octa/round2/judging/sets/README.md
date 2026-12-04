# Round 2 training sets for the main test

Made on 3 December 2026 (12:33 to 16:26 UTC) for the pre-training branch of the judging of round 2:
the four capillary designs "units" (round 1), "lobules", "sprouts" and "fitted" (round 2), each as delivered,
looked at through the renderer of round 2 (`round2/judging/render/octa_render.py`, used as it is), device
`angiovue_3mm`. Everything here is under `octa/round2/judging/sets/`. Code: `code/`. Trail of the work, with
every hypothesis, what was run and what came out: `log.md`. The session was restarted at 13:17 and the work
changed hands there; the log says from which point, and what of the first colleague's work was checked before
it was built on (section 5).

Every table below, and every number of this task's own measurements in the sentences, is written from the
measurement files by `code/tables.py` (not typed); `code/README_template.md` and `code/README_parts/` hold the
sentences. Numbers quoted from other documents (the pilot, the protocol, colleagues' reports) are typed and
say where they come from.

## In short

1. **26 sets, 7,322 files, 230 MB, all pass the harness's own check.** Per design and form
   ("loss": after the renderer's stand-in loss of capillaries; "all": every capillary) a superficial set
   (`_svc`), a set of the slab of both (`_inner`, the picture that OCTA-500 shows) and a deep set (`_dvc`); and
   two sets with a second rule for the large-vessel label (`_inner_large2`). 96 pictures of 24 eyes each.
2. **Pass `--tests` with every set** (section 1): a superficial folder would otherwise also be trained for
   ROSE-1 deep from the wrong slab, and for OCTA-500 from the superficial slab.
3. **The labels are the pilot's policies, and they carry the pilot's known excesses** (section 3): `thick` or
   `thin` marks about half as much again as the ROSE-1 graders (0.276 to 0.314 of a picture against
   0.198), and the deep label, grown by a pixel as the harness trains it, about twice as much
   (0.063 to 0.077 against 0.036). `large` is near the graders' label in fraction and length
   (0.061 to 0.062 against 0.066; one width of stroke). `all` is near Giarratano's tracings in
   units and lobules (fraction 0.45 to 0.48 against 0.434, skeleton 27.0 to 28.8 against 26.1
   mm/mm2) and **holds a quarter to a third more skeleton in sprouts and fitted** (32.8 to 35.2 mm/mm2), where
   it also marks more than the pictures show (section 3.5).
4. **The second rule** (section 4). The graders of OCTA-500 went by how bright a vessel is, not by how wide it
   looks: the grey on the ridge in units of the picture (SDs above its mean) says whether they marked a piece
   with an area under the curve of 0.976, its apparent width with 0.828. They marked half of the
   pieces at 1.61 SDs. Read back from the rendered inner pictures in the same way, a label that holds the
   arteries and veins from 18.2 um has that half point; the pilot's cut of 19.8 um has its own at 1.73
   SDs. So the pilot's cut lies close to where the graders stopped, a little above it. The second label
   takes in the vessels from 18.2 to 19.8 um as well and draws every vessel as wide as the pictures show it
   less the graders' margin of 0.51 px, where the pilot draws 2.3 px throughout. **It covers
   0.082 to 0.084 of a picture where the graders' labels cover 0.066 and the pilot's rule
   0.061 to 0.062**: at the graders' cut the rendered pictures hold 1.21 times the marked length of
   the real ones, and they show a vessel wider. The graders' share of the picture would need a cut of
   21.2 um (section 4.5).
5. **Where the pictures are far from the real ones they stand for** (section 6), by one measuring code on both
   sides: the form "loss" is far too dark and sparse for Giarratano's regions in every design (median grey
   37 to 44 against 64, density 0.32 to 0.34 against 0.48, skeleton 14.5 to 17.3 against
   22.4 mm/mm2); the form "all" is too full for ROSE-1 in every design (superficial skeleton 20.5 to 27.0
   against 14.1 mm/mm2), and in sprouts and fitted also too bright there and in the deep slab; the slab of
   both lacks the stretched and clipped top of OCTA-500 (plateau 209 to 212 against 238) and shows
   thin ridges 21.8 to 22.2 ("loss") and 23.1 to 23.5 um ("all") wide against 20.4; every slab and form
   has 84 grey levels where the real pictures have 134 to 252, and more length of thin ridges than
   the real pictures (deep slab 8.2 to 8.5 against 5.6 mm/mm2); and in the superficial and deep
   pictures of "loss" the ridges that look 15 to 30 um wide and are as bright as marked large vessels are
   about half as many again as in ROSE-1 (2.8 to 2.9 against 2.0 and 2.3 to 2.5 against 1.6 mm/mm2).
   Near in median grey, density and skeleton: "loss" on ROSE-1 (which the renderer was fitted to), "loss" of
   the slab of both on OCTA-500, and "all" on Giarratano's regions taken together.
6. Evidence that is weak or unverified is marked where it is used (section 7).

## 1. The sets

| set | pictures | labels | slab in `meta.json` | `--tests` | MB |
|---|---|---|---|---|---|
| `r2_fitted_all_dvc` | 96 | thin | dvc | rose1_dvc | 8.2 |
| `r2_fitted_all_inner` | 96 | large | inner_retina | octa500_3m | 8.1 |
| `r2_fitted_all_svc` | 96 | all, large, thick, thin | svc | giarratano, rose1_svc | 11.0 |
| `r2_fitted_loss_dvc` | 96 | thin | dvc | rose1_dvc | 7.9 |
| `r2_fitted_loss_inner` | 96 | large | inner_retina | octa500_3m | 8.0 |
| `r2_fitted_loss_svc` | 96 | all, large, thick, thin | svc | giarratano, rose1_svc | 10.7 |
| `r2_lobules_all_dvc` | 96 | thin | dvc | rose1_dvc | 8.1 |
| `r2_lobules_all_inner` | 96 | large | inner_retina | octa500_3m | 8.1 |
| `r2_lobules_all_svc` | 96 | all, large, thick, thin | svc | giarratano, rose1_svc | 10.7 |
| `r2_lobules_loss_dvc` | 96 | thin | dvc | rose1_dvc | 7.8 |
| `r2_lobules_loss_inner` | 96 | large | inner_retina | octa500_3m | 8.0 |
| `r2_lobules_loss_svc` | 96 | all, large, thick, thin | svc | giarratano, rose1_svc | 10.4 |
| `r2_sprouts_all_dvc` | 96 | thin | dvc | rose1_dvc | 8.1 |
| `r2_sprouts_all_inner` | 96 | large | inner_retina | octa500_3m | 8.1 |
| `r2_sprouts_all_svc` | 96 | all, large, thick, thin | svc | giarratano, rose1_svc | 11.0 |
| `r2_sprouts_loss_dvc` | 96 | thin | dvc | rose1_dvc | 7.9 |
| `r2_sprouts_loss_inner` | 96 | large | inner_retina | octa500_3m | 8.0 |
| `r2_sprouts_loss_inner_large2` | 96 | large | inner_retina | octa500_3m | 8.0 |
| `r2_sprouts_loss_svc` | 96 | all, large, thick, thin | svc | giarratano, rose1_svc | 10.7 |
| `r2_units_all_dvc` | 96 | thin | dvc | rose1_dvc | 8.1 |
| `r2_units_all_inner` | 96 | large | inner_retina | octa500_3m | 8.1 |
| `r2_units_all_svc` | 96 | all, large, thick, thin | svc | giarratano, rose1_svc | 10.8 |
| `r2_units_loss_dvc` | 96 | thin | dvc | rose1_dvc | 7.8 |
| `r2_units_loss_inner` | 96 | large | inner_retina | octa500_3m | 8.0 |
| `r2_units_loss_inner_large2` | 96 | large | inner_retina | octa500_3m | 8.1 |
| `r2_units_loss_svc` | 96 | all, large, thick, thin | svc | giarratano, rose1_svc | 10.5 |

- Name: `r2_<design>_<form>_<slab>`. `<form>` is a parameter everywhere (section 2.4): a third form of the
  renderer gets sets of the same kind under its own name without touching these.
- `_svc`: the superficial slab; `labels/all`, `labels/large`, `labels/thick`, `labels/thin`. For `giarratano`
  and `rose1_svc`. (`labels/large` is there so that the set can be held beside the pilot's superficial sets on
  `octa500_3m`; the harness then warns of the slab.)
- `_inner`: the slab of both, the renderer's `all`: one maximum projection over the superficial and the deep
  slab, as the images of OCTA-500 are (ILM to OPL); `labels/large` only. For `octa500_3m`. The pilot trained
  on superficial slabs for that test.
- `_dvc`: the deep slab after the renderer's removal of projections; `labels/thin` only. For `rose1_dvc`.
- `_inner_large2`: the pictures of the `_inner` set of the same design and form (the same files, copied) with
  another `labels/large`: the second rule (section 4). Made for units and sprouts, form "loss".
- Samples: `e<seed>_a<acquisition>.png`, seeds 6301 to 6324, the same eyes in every design. **Four acquisitions
  per eye, but three of eye 6322 (a0 to a2) and five of eye 6324 (a0 to a4).** The harness takes the last
  `96 // 10 = 9` sorted names for the threshold; with four pictures of every eye those would be two eyes and
  one picture of a third, whose other three pictures would be trained on. With three and five the validation
  part is exactly the eyes 6323 and 6324 (9 pictures), the training part the eyes 6301 to 6322 (87 pictures),
  and a set still holds 96 pictures.
- Noise seed of an acquisition: 10 x seed + acquisition, the same in every design, form and slab, so two sets
  differ by what they are named for and not by the draw. The renderer has no motion: **the labels do not depend
  on the acquisition** (shown for two seeds, both forms: `work/logs/tests_units_6301.json`), so a set is 24
  anatomies, each seen four times with other speckle and noise.
- Eyes with an even seed are stored mirrored left to right, picture and labels together (as in the pilot).
- `meta.json`: the keys the harness requires (`device` `optovue_rtvue_xr`; `slab` `svc`, `inner_retina` or
  `dvc`; one sentence per label) and, free, what the set is, the measures of its labels and of the real
  training labels, and checksums of the code.

The command (the harness's; one training at a time, never beside another):

    S=octa/round2/judging/sets
    RUN="env OCTA_EVAL_THREADS=1 OMP_NUM_THREADS=1 octa/eval/venv/bin/python -I octa/eval/code/evaluate_simulated.py --dev --nets unet"
    $RUN --set $S/r2_units_loss_svc          --tag r2_units_loss_svc          --tests giarratano,rose1_svc
    $RUN --set $S/r2_units_loss_inner        --tag r2_units_loss_inner        --tests octa500_3m
    $RUN --set $S/r2_units_loss_inner_large2 --tag r2_units_loss_inner_large2 --tests octa500_3m
    $RUN --set $S/r2_units_loss_dvc          --tag r2_units_loss_dvc          --tests rose1_dvc

(four runs, one after the other; `--dev` scores on the real training and validation parts, without it the
harness scores on the test parts.)

A tag names one set for good (the harness fingerprints pictures and labels): a set that is made again, for
instance with a later renderer, needs a new tag.

## 2. How they were made

### 2.1 Eyes and networks

Seeds 6301 to 6324, grown once each with the pinned engine (`wt/engine_pin/src`) through the prototypes' own
`grow.py`, which is the same file in all four (one checksum); its cache was pointed to `work/eyes/` before
anything was built, so nothing was written into a designer's folder (checked at the end: no file in the four
prototypes, the pilot, the harness's code, the measuring code, the restricted folder or the engine is newer
than the start of this task). Each network is the 3 x 3 mm field at the fovea by the design's own `assemble.make(seed,
(0, 0), 3.0, margin, prefix)` with default parameters and the margin of its own README or driver: units 0.6 mm,
lobules 0.4, sprouts 0.4, fitted 0.6 (its field proper is what the renderer reads; the renderer's grid reaches
0.08 mm beyond the field). One process per design (their module names collide).

| design | eyes | segments per network (median) | vessel length in the field, mm/mm2 | of it capillaries | lumen 19.8 um and more | arteries and veins of 9 um and more | build, CPU s | scene, renders and labels of both forms, s | peak MB of a render | units without a flow solution |
|---|---|---|---|---|---|---|---|---|---|---|
| units | 24 | 166,127 to 198,555 (180,586) | 83.0 | 62.9 | 2.63 | 12.6 | 11 | 40 | 704 | 1 |
| lobules | 24 | 134,287 to 195,715 (163,540) | 82.8 | 70.1 | 2.62 | 9.9 | 10 | 44 | 703 | 0 |
| sprouts | 24 | 111,746 to 152,563 (131,305) | 87.8 | 72.5 | 2.65 | 11.3 | 9 | 40 | 688 | 0 |
| fitted | 24 | 176,105 to 264,533 (220,890) | 90.2 | 79.4 | 2.62 | 10.8 | 6 | 47 | 707 | 0 |

A network was deleted as soon as its pictures and labels were written. What is kept of it: `work/records/
net_<design>_<seed>.json` (the call, the margin, the checksum of every file of the prototype that was imported,
and a checksum of what the renderer reads of the network) and `builds.csv` (one line per eye and design).
`code/py.sh code/build_network.py DESIGN SEED` builds it again; that a network built again is the network of
its record, and renders the stored files again bit for bit, was shown for fitted 6303, lobules 6303, sprouts 6305
(216 pictures and labels compared, 0 differ; `code/verify_eye.py`). For sprouts 6305 the grown
eye was first taken out of the cache: it grew again as the same file, byte for byte, so on this machine a set
can be made again from the code and the records alone.

### 2.2 Pictures

`octa_render.py` as it stands, device `angiovue_3mm` (304 px at 9.87 um, two volumes merged, 84 grey levels,
display white at 1.243 V, the renderer's own static noise, tails and removal of projections; no motion, no
defocus, no line artifacts: it has none). Per network one scene (24 to 46 s with the reading), then per
acquisition the three pictures in both forms (1.6 s): the renderer's `superficial`, `deep` and
`all`; the labels of both forms 2 s per eye. The form "loss" is the renderer's stand-in (rule
"graded", number 0.6525): every capillary strand keeps a share of its signal that a hash of its place gives;
0.21 of the capillary length in the field keeps less than half and counts as not shown
(section 3). Arteries and veins keep theirs in every form.

Why both forms: the renderer's maker reports that with the loss an AngioVue picture is 2.4 real SDs too dark,
and an experiment on why real capillary beds look open (`octa/continuity/real/report.md`; one colleague's
work, **not verified**) says that the open look of a real superficial slab is first a matter of where an
export puts its capillaries against its white and second of speckle along a line, not of whole capillaries
lost; so the loss is probably the wrong tool for the superficial slab. Section 6 measures both forms
(there the median grey of the "loss" pictures of units lies -1.7 real SDs from that of ROSE-1
superficial, of lobules -1.2, of sprouts and fitted -0.2 and -0.2).

### 2.3 Kept for later rules

`work/kept/<design>/e<seed>__geometry.npz` (every piece of an artery or vein and of a capillary with a lumen
of 9 um or more: ends on the picture grid, lumen, kind, bed, slab; the renderer's calibre and large-vessel
lumen maps; the zone) and `e<seed>__<form>.npz` (the renderer's noise-free signal and `visible_*` of the three
slabs, the weight of the kept pieces). The second rule was made from these without building a network again.

### 2.4 A further form

A form is a name. `code/forms.py` is the one place that knows what a form is: put a function there that gives
one weight (0 to 1) per row of the segments table, then

    /opt/vev/bin/python -I -B code/run_queue.py --forms NAME

builds every network again from its record's recipe and renders only the new form into `r2_<design>_NAME_*`.
Set names, records, labels, the queue, the checks, the measurements and the tables take the form from the
names. If the renderer itself gets the form, list its name in `forms.BUILT_IN`. Shown on one network: a scene
that carries "loss" beside a third form gives the renderer's own "loss" pixel for pixel (test T2 in
`work/logs/tests_units_6301.json`).

While these sets were made, a colleague began a second version of the renderer with further forms under
`round2/judging/render/update/` (from 15:07; not part of this task, **not verified here**). The sets here are
of `render/octa_render.py` as it stood at 12:09; its checksum is in every `meta.json`, and the file was the
same at the end of this task. For a form of a new module: point `common.RENDER` at its folder (one line), list
the form in `forms.BUILT_IN`, and run the queue with `--forms NAME`. `code/verify_eye.py DESIGN SEED` then
says whether the new module gives the stored "loss" and "all" files again.

## 3. Label rules

Every label is computed from the network and from what the renderer says of the picture without noise; none
is made from a picture. The pilot had two rules of its own (`large`, deep `thin`) and otherwise took each of
its two instrument prototypes' own policies, which are what the renderer replaces. So:

| label | rule | where it comes from | numbers, and what they were set on |
|---|---|---|---|
| `all` (svc) | the renderer's own label `traced_superficial`, as it gives it: every vessel of the superficial slab whose expected ridge in this form stands above the static noise there (97.5th percentile), as a stroke 1.60 px wide, or its lumen where that is wider | the pilot's policy for `all` was "the instrument's own"; this is the renderer's own | 1.60 px: set by the renderer's maker so that area over skeleton length reads the 1.66 px of Giarratano's hand tracings; he fitted it on regions 1 to 30, the training AND the validation part of the harness's split (not on the test part) |
| `large` (svc, inner) | `label_rules.large_vessels` and `draw_strokes` of the pilot, imported as they stand: every vessel of the slab that the picture shows with a lumen of 19.8 um or more, as a stroke 2.3 px wide | rule of the pilot | 19.8 um: the cut of Kreitner et al. 2024 (literature); 2.3 px: the protocol's stroke, measured there on all 200 OCTA-500 labels and found the same on the 140 training labels (pilot/check.md; by area over skeleton the 140 give 2.37 px here) |
| `thick` (svc) | arteries and veins of the superficial slab with a lumen of 9 um or more as strokes 2.6 px wide, joined with their footprint (noise-free signal of the slab at half of the plateau or more, within the lumen and one pixel beyond) | `policy_rose_thick` of the pilot's picture-plane instrument, carried to the renderer's quantities (the renderer has no such policy; its chain descends from that prototype) | 9 um: Kreitner et al. for ROSE-1; 2.6 px: the 25 ROSE-1 training labels give 2.57 px (the prototype had 2.6 from all 39) |
| `thin` (svc) | one-pixel centre lines of the vessels of `thick` and of the widest capillaries of the superficial slab that the form shows, up to 9.9 mm per mm2; drawn by the pilot's `draw_lines` (thinned, as the check of the pilot mended it) | `policy_rose_thin` of the picture-plane instrument, completed by the pilot with the wide vessels' lines | 9.9 mm/mm2: the length of the thin lines of the 25 ROSE-1 training labels by the pilot's measure (pilot/sets.md; by the measure of this folder 10.0); the prototype had 10.0 from all 39 |
| `thin` (dvc) | `label_rules.deep_ring` and `draw_lines` of the pilot, as they stand: every vessel of the deep slab that the form shows and that lies no more than 245 um beyond the innermost deep vessel of its direction from the fovea (36 directions) | rule of the pilot | 245 um: the reach within which 90 % of the line pixels of the 25 ROSE-1 deep training labels lie |

Two things had to be decided because the renderer is not the pilot's instruments:

- **Slab of a vessel.** The pilot's rule (the slab that holds the middle of its axis) with the renderer's
  slabs: its bed-coded depth against the device's cut (superficial above 100 um, deep 100 to 190 um), because
  that is the slab the picture shows. The designs' own layer models are not used for it.
- **A form dims capillaries.** A rule that asks which vessels there are (`thin`, the ring, `large`) is applied
  to the vessels that the form shows: every artery and vein, and the capillaries that keep at least half of
  their signal (the renderer's own line between kept and lost). In the form "all" every vessel is shown and
  each rule is the pilot's to the letter.

### 3.1 `labels/all` beside Giarratano's tracings (regions 1 to 21)

| set | fraction | skeleton, mm/mm2 | stroke (area over skeleton), px | share of the skeleton 1-2 / 3-4 / 5+ px wide | area kept by a 3 x 3 opening |
|---|---|---|---|---|---|
| REAL Giarratano, regions 1 to 21 (91 px) | 0.434 (sd 0.086) | 26.06 | 1.69 | 0.87 / 0.13 / 0.00 | 0.35 |
| `r2_units_loss_svc`, whole pictures | 0.449 (sd 0.020) | 27.00 | 1.68 | 0.85 / 0.14 / 0.01 | 0.40 |
| `r2_lobules_loss_svc`, whole pictures | 0.459 (sd 0.029) | 27.51 | 1.69 | 0.85 / 0.14 / 0.01 | 0.40 |
| `r2_sprouts_loss_svc`, whole pictures | 0.515 (sd 0.031) | 33.20 | 1.57 | 0.87 / 0.12 / 0.01 | 0.39 |
| `r2_fitted_loss_svc`, whole pictures | 0.500 (sd 0.036) | 32.78 | 1.55 | 0.88 / 0.11 / 0.01 | 0.34 |
| `r2_units_all_svc`, whole pictures | 0.469 (sd 0.021) | 28.59 | 1.66 | 0.85 / 0.14 / 0.01 | 0.41 |
| `r2_lobules_all_svc`, whole pictures | 0.476 (sd 0.030) | 28.84 | 1.67 | 0.85 / 0.14 / 0.01 | 0.40 |
| `r2_sprouts_all_svc`, whole pictures | 0.537 (sd 0.032) | 35.16 | 1.55 | 0.87 / 0.12 / 0.01 | 0.40 |
| `r2_fitted_all_svc`, whole pictures | 0.517 (sd 0.037) | 34.41 | 1.53 | 0.88 / 0.11 / 0.01 | 0.35 |

The real labels are regions of 91 x 91 px, 4 of the 21 on the avascular zone and 17 beside it; the fraction of
a set is a mean over whole pictures. Like for like (the tile at the middle of a picture and its four
neighbours):

| `labels/all` in regions of 91 x 91 px: on the fovea / the four beside it | fraction | skeleton, mm/mm2 | stroke, px | largest disc without label, px (radius) |
|---|---|---|---|---|
| REAL, regions with the zone (4) / beside it (17) | 0.268 / 0.473 | 15.7 / 28.5 | 1.75 / 1.68 | 26.0 / 4.3 |
| `r2_units_loss_svc` | 0.232 / 0.440 | 14.2 / 26.6 | 1.67 / 1.68 | 23.9 / 5.6 |
| `r2_lobules_loss_svc` | 0.241 / 0.449 | 14.7 / 27.1 | 1.66 / 1.68 | 25.9 / 5.7 |
| `r2_sprouts_loss_svc` | 0.290 / 0.517 | 18.7 / 33.6 | 1.58 / 1.56 | 24.8 / 5.4 |
| `r2_fitted_loss_svc` | 0.323 / 0.494 | 22.0 / 32.6 | 1.50 / 1.54 | 24.1 / 5.3 |
| `r2_units_all_svc` | 0.248 / 0.460 | 15.3 / 28.2 | 1.65 / 1.66 | 23.8 / 5.1 |
| `r2_lobules_all_svc` | 0.255 / 0.466 | 15.8 / 28.4 | 1.64 / 1.66 | 25.7 / 5.4 |
| `r2_sprouts_all_svc` | 0.305 / 0.541 | 20.0 / 35.8 | 1.56 / 1.54 | 24.7 / 5.2 |
| `r2_fitted_all_svc` | 0.339 / 0.512 | 23.4 / 34.3 | 1.47 / 1.51 | 24.1 / 5.3 |

Units and lobules lie near the tracings in fraction, length and stroke. **Sprouts and fitted hold a quarter to
a third more skeleton** (32.8 to 35.2 against 26.1 mm/mm2 over whole pictures, and so beside the zone) at
a thinner stroke (1.53 to 1.57 px against 1.69), and their label fills more of the region on the
fovea. Section 3.5 shows that in these two designs the label also stands less well on the picture.

### 3.2 `labels/large` beside the graders of OCTA-500 (eyes 10301 to 10440)

| set | fraction | skeleton, mm/mm2 | stroke (area over skeleton), px | share of the skeleton 1-2 / 3-4 / 5+ px wide | area kept by a 3 x 3 opening |
|---|---|---|---|---|---|
| REAL OCTA-500 3 mm, eyes 10301 to 10440 | 0.066 (sd 0.009) | 2.81 | 2.37 | 0.71 / 0.26 / 0.03 | 0.51 |
| `r2_units_loss_inner` | 0.061 (sd 0.007) | 2.73 | 2.27 | 0.94 / 0.06 / 0.00 | 0.13 |
| `r2_lobules_loss_inner` | 0.061 (sd 0.006) | 2.72 | 2.27 | 0.94 / 0.06 / 0.00 | 0.13 |
| `r2_sprouts_loss_inner` | 0.062 (sd 0.007) | 2.74 | 2.27 | 0.93 / 0.07 / 0.00 | 0.13 |
| `r2_fitted_loss_inner` | 0.061 (sd 0.006) | 2.72 | 2.26 | 0.94 / 0.06 / 0.00 | 0.13 |
| `r2_units_all_inner` | 0.061 (sd 0.007) | 2.73 | 2.27 | 0.94 / 0.06 / 0.00 | 0.13 |
| `r2_lobules_all_inner` | 0.061 (sd 0.006) | 2.72 | 2.27 | 0.94 / 0.06 / 0.00 | 0.13 |
| `r2_sprouts_all_inner` | 0.062 (sd 0.007) | 2.74 | 2.27 | 0.93 / 0.07 / 0.00 | 0.13 |
| `r2_fitted_all_inner` | 0.061 (sd 0.006) | 2.72 | 2.26 | 0.94 / 0.06 / 0.00 | 0.13 |
| `r2_units_loss_inner_large2` | 0.082 (sd 0.011) | 3.22 | 2.57 | 0.73 / 0.27 / 0.00 | 0.45 |
| `r2_sprouts_loss_inner_large2` | 0.084 (sd 0.009) | 3.28 | 2.58 | 0.73 / 0.26 / 0.00 | 0.44 |
| `r2_units_loss_svc` | 0.061 (sd 0.007) | 2.73 | 2.27 | 0.94 / 0.06 / 0.00 | 0.13 |
| `r2_lobules_loss_svc` | 0.061 (sd 0.006) | 2.72 | 2.26 | 0.94 / 0.06 / 0.00 | 0.13 |
| `r2_sprouts_loss_svc` | 0.061 (sd 0.006) | 2.72 | 2.26 | 0.94 / 0.06 / 0.00 | 0.13 |
| `r2_fitted_loss_svc` | 0.061 (sd 0.006) | 2.72 | 2.26 | 0.94 / 0.06 / 0.00 | 0.13 |
| `r2_units_all_svc` | 0.061 (sd 0.007) | 2.73 | 2.27 | 0.94 / 0.06 / 0.00 | 0.13 |
| `r2_lobules_all_svc` | 0.061 (sd 0.006) | 2.72 | 2.26 | 0.94 / 0.06 / 0.00 | 0.13 |
| `r2_sprouts_all_svc` | 0.061 (sd 0.006) | 2.72 | 2.26 | 0.94 / 0.06 / 0.00 | 0.13 |
| `r2_fitted_all_svc` | 0.061 (sd 0.006) | 2.72 | 2.26 | 0.94 / 0.06 / 0.00 | 0.13 |

The strokes of the pilot's rule are of one width; the graders' follow the vessel (a quarter of their skeleton
is 3 to 4 px wide). The labels of the second rule (`_large2`) follow the graders in the widths of their
strokes and **cover a quarter more of a picture than the graders' labels** (0.082 to 0.084 against
0.066). Section 4 is about this label; 4.5 says where the quarter comes from.

### 3.3 `labels/thick` and `labels/thin` beside ROSE-1 superficial (train folder 01 to 25)

| set | fraction | skeleton, mm/mm2 | stroke (area over skeleton), px | share of the skeleton 1-2 / 3-4 / 5+ px wide | area kept by a 3 x 3 opening |
|---|---|---|---|---|---|
| REAL ROSE-1 superficial `thick_gt`, train 01 to 25 | 0.157 (sd 0.019) | 6.21 | 2.57 | 0.59 / 0.38 / 0.04 | 0.65 |
| `r2_units_loss_svc` | 0.245 (sd 0.019) | 8.43 | 2.95 | 0.44 / 0.49 / 0.07 | 0.78 |
| `r2_lobules_loss_svc` | 0.211 (sd 0.012) | 7.16 | 2.98 | 0.44 / 0.50 / 0.06 | 0.77 |
| `r2_sprouts_loss_svc` | 0.217 (sd 0.012) | 7.36 | 2.99 | 0.44 / 0.50 / 0.06 | 0.77 |
| `r2_fitted_loss_svc` | 0.213 (sd 0.012) | 7.29 | 2.96 | 0.46 / 0.49 / 0.05 | 0.76 |
| `r2_units_all_svc` | 0.251 (sd 0.019) | 8.46 | 3.01 | 0.41 / 0.52 / 0.07 | 0.81 |
| `r2_lobules_all_svc` | 0.217 (sd 0.012) | 7.18 | 3.06 | 0.40 / 0.53 / 0.07 | 0.81 |
| `r2_sprouts_all_svc` | 0.224 (sd 0.012) | 7.38 | 3.08 | 0.40 / 0.53 / 0.07 | 0.82 |
| `r2_fitted_all_svc` | 0.218 (sd 0.012) | 7.31 | 3.02 | 0.42 / 0.52 / 0.06 | 0.79 |

| set | `thin`: fraction | length of the lines, mm/mm2 | of it off the thick label | share of the line pixels on the thick label | thick or thin, fraction (what `rose1_svc` trains on) |
|---|---|---|---|---|---|
| REAL ROSE-1 superficial `thin_gt` and `gt`, train 01 to 25 | 0.0825 | 10.0 | 4.5 | 0.51 | 0.198 (sd 0.027) |
| `r2_units_loss_svc` | 0.1497 | 18.1 | 6.9 | 0.58 | 0.308 (sd 0.017) |
| `r2_lobules_loss_svc` | 0.1376 | 16.6 | 7.3 | 0.52 | 0.276 (sd 0.011) |
| `r2_sprouts_loss_svc` | 0.1567 | 17.8 | 8.3 | 0.47 | 0.301 (sd 0.012) |
| `r2_fitted_loss_svc` | 0.1483 | 17.1 | 7.3 | 0.51 | 0.286 (sd 0.011) |
| `r2_units_all_svc` | 0.1504 | 18.2 | 6.8 | 0.58 | 0.314 (sd 0.017) |
| `r2_lobules_all_svc` | 0.1372 | 16.6 | 7.2 | 0.53 | 0.281 (sd 0.011) |
| `r2_sprouts_all_svc` | 0.1585 | 17.8 | 8.2 | 0.47 | 0.309 (sd 0.012) |
| `r2_fitted_all_svc` | 0.1465 | 16.9 | 6.6 | 0.53 | 0.287 (sd 0.011) |

**These two carry the excess that the check of the pilot found in its picture-plane sets, unchanged**: `thick`
takes every artery and vein from a lumen of 9 um, a third more length than the graders' thick label and wider
strokes, and `thin` adds 9.9 mm/mm2 of capillaries to the wide vessels' own lines, which is the real length of
all thin lines together. A network that reproduces thick or thin marks about half as much again as the
ROSE-1 graders did, whatever the capillaries look like; in the pilot the count of marked pixels on real
pictures came out right all the same, for the wrong reason (pilot/results.md, section 10, point 3). The
capillary lines are also chosen piece by piece (the widest first), not vessel by vessel.

### 3.4 Deep `labels/thin` beside ROSE-1 deep (train folder 01 to 25)

| set | lines: fraction | grown by one pixel (what `rose1_dvc` trains on) | lines, mm per mm2 of picture | edge of the zone, um (median radius of the innermost deep vessels) | pictures with an empty label |
|---|---|---|---|---|---|
| REAL ROSE-1 deep, train 01 to 25 | 0.0094 | 0.036 (sd 0.012) | 1.12 | - | - |
| `r2_units_loss_dvc` | 0.0210 | 0.063 (sd 0.007) | 2.68 | 342 | 0 of 96 |
| `r2_lobules_loss_dvc` | 0.0211 | 0.065 (sd 0.006) | 2.65 | 372 | 0 of 96 |
| `r2_sprouts_loss_dvc` | 0.0241 | 0.073 (sd 0.006) | 3.06 | 393 | 0 of 96 |
| `r2_fitted_loss_dvc` | 0.0227 | 0.069 (sd 0.006) | 2.86 | 370 | 0 of 96 |
| `r2_units_all_dvc` | 0.0236 | 0.067 (sd 0.007) | 3.05 | 337 | 0 of 96 |
| `r2_lobules_all_dvc` | 0.0238 | 0.069 (sd 0.006) | 3.04 | 366 | 0 of 96 |
| `r2_sprouts_all_dvc` | 0.0270 | 0.077 (sd 0.007) | 3.49 | 388 | 0 of 96 |
| `r2_fitted_all_dvc` | 0.0259 | 0.073 (sd 0.007) | 3.33 | 364 | 0 of 96 |

**The pilot's ring rule, with what the check and the verification of the pilot said of it**: it traces every
shown vessel of the ring, two to three times the length that the graders traced, and grown by one pixel, as
the harness trains, the label fills most of its ring. A deep row says whether a network finds the band round
the zone, not how a capillary bed looks; in the pilot the worse picture scored higher on it. Between designs
the label also differs by where each design's deep bed ends (the edge of the zone in the table).

### 3.5 Do the labels mark what the pictures show?

The measure of the check of the pilot (its `08_visibility.py`, copied unchanged into `code/visibility.py`; the
real training pairs measured again with it here): the picture standardised and lightly smoothed against its
own local level (median over about 22 px); on the centre line of a label, the share of pixels at which the
picture is not above that level, and how far the centre line stands above it. A line laid at random gives
one half. Acquisition 0 of every eye.

| set | `all`: share of the centre line not above its surroundings | how far it stands out, SD | probability that a pixel of `all` is brighter than one outside it | share of the picture away from `all` that is as bright as its centre line | `thick`: share not above | `thin`, whole | `thin` off the thick label | `large` |
|---|---|---|---|---|---|---|---|---|
| REAL, training parts (Giarratano; OCTA-500; ROSE-1) | 0.144 (worst 0.19; over 0.20 in 0 of 21) | 0.59 | 0.923 | 0.00 | 0.011 | 0.126 | 0.259 | 0.001 |
| `r2_units_loss_svc` | 0.146 (worst 0.18; over 0.20 in 0 of 24) | 0.57 | 0.902 | 0.00 | 0.007 | 0.062 | 0.139 | 0.000 |
| `r2_lobules_loss_svc` | 0.148 (worst 0.20; over 0.20 in 0 of 24) | 0.53 | 0.905 | 0.00 | 0.003 | 0.057 | 0.120 | 0.000 |
| `r2_sprouts_loss_svc` | 0.212 (worst 0.26; over 0.20 in 17 of 24) | 0.39 | 0.874 | 0.00 | 0.004 | 0.104 | 0.200 | 0.000 |
| `r2_fitted_loss_svc` | 0.201 (worst 0.26; over 0.20 in 12 of 24) | 0.39 | 0.878 | 0.00 | 0.004 | 0.076 | 0.161 | 0.000 |
| `r2_units_all_svc` | 0.119 (worst 0.15; over 0.20 in 0 of 24) | 0.56 | 0.928 | 0.00 | 0.012 | 0.046 | 0.097 | 0.000 |
| `r2_lobules_all_svc` | 0.113 (worst 0.16; over 0.20 in 0 of 24) | 0.54 | 0.936 | 0.00 | 0.006 | 0.043 | 0.085 | 0.000 |
| `r2_sprouts_all_svc` | 0.185 (worst 0.24; over 0.20 in 8 of 24) | 0.38 | 0.908 | 0.00 | 0.009 | 0.095 | 0.176 | 0.000 |
| `r2_fitted_all_svc` | 0.165 (worst 0.24; over 0.20 in 3 of 24) | 0.38 | 0.918 | 0.00 | 0.008 | 0.058 | 0.122 | 0.000 |

| set | deep `thin`: share of the centre line not above its surroundings | how far it stands out, SD | share of the picture away from the label that is as bright | `large` of the inner set: share not above | how far it stands out, SD |
|---|---|---|---|---|---|
| REAL ROSE-1 deep / OCTA-500, training parts | 0.074 (worst 0.12; over 0.20 in 0 of 25) | 0.97 | 0.15 | 0.001 (worst 0.01; over 0.20 in 0 of 140) | 1.74 |
| `r2_units_loss_dvc` / `_inner` / `_inner_large2` | 0.070 (worst 0.10; over 0.20 in 0 of 24) | 0.79 | 0.21 | 0.000 (worst 0.00; over 0.20 in 0 of 24) / 0.001 (worst 0.00; over 0.20 in 0 of 24) | 1.76 / 1.70 |
| `r2_lobules_loss_dvc` / `_inner` | 0.063 (worst 0.10; over 0.20 in 0 of 24) | 0.81 | 0.20 | 0.000 (worst 0.00; over 0.20 in 0 of 24) | 1.83 |
| `r2_sprouts_loss_dvc` / `_inner` / `_inner_large2` | 0.094 (worst 0.12; over 0.20 in 0 of 24) | 0.72 | 0.22 | 0.000 (worst 0.00; over 0.20 in 0 of 24) / 0.001 (worst 0.00; over 0.20 in 0 of 24) | 1.82 / 1.74 |
| `r2_fitted_loss_dvc` / `_inner` | 0.087 (worst 0.13; over 0.20 in 0 of 24) | 0.72 | 0.24 | 0.000 (worst 0.00; over 0.20 in 0 of 24) | 1.81 |
| `r2_units_all_dvc` / `_inner` | 0.074 (worst 0.10; over 0.20 in 0 of 24) | 0.72 | 0.23 | 0.000 (worst 0.00; over 0.20 in 0 of 24) | 1.50 |
| `r2_lobules_all_dvc` / `_inner` | 0.064 (worst 0.12; over 0.20 in 0 of 24) | 0.73 | 0.23 | 0.000 (worst 0.00; over 0.20 in 0 of 24) | 1.48 |
| `r2_sprouts_all_dvc` / `_inner` | 0.095 (worst 0.12; over 0.20 in 0 of 24) | 0.63 | 0.25 | 0.001 (worst 0.00; over 0.20 in 0 of 24) | 1.51 |
| `r2_fitted_all_dvc` / `_inner` | 0.097 (worst 0.14; over 0.20 in 0 of 24) | 0.64 | 0.27 | 0.001 (worst 0.00; over 0.20 in 0 of 24) | 1.46 |

The measure parts the designs.

- **Units and lobules: the labels stand on their pictures as the real labels stand on theirs.** On
  0.146 and 0.148 ("loss"; 0.119 and 0.113 in "all") of the centre line of `all`
  the picture is not above its surroundings (Giarratano's tracings: 0.144, worst region
  0.19), and the line stands 0.53 to 0.57 SD above them (0.59).
- **Sprouts and fitted: `labels/all` marks more than the pictures show.** 0.212 and 0.201 in
  "loss" (over 0.20 in 17 and 12 of the 24 pictures), 0.185 and 0.165 in "all";
  the line stands out by 0.38 to 0.39 SD. These are the two designs whose label holds a
  quarter to a third more skeleton than Giarratano's tracings at a thinner stroke (section 3.1). The pilot's thin-volume
  sets had 0.23 to 0.25 here, which its check called a label on what the picture shows poorly; these stand
  between that and the real tracings. The label is the renderer's own and was taken as it is given; why it
  runs ahead of the picture in these two designs was not looked for (their superficial beds hold 31 and
  31 mm/mm2 of capillaries against 26 in units and 30 in lobules, so length alone is not
  the reason).
- The deep lines (0.063 to 0.097; ROSE-1 deep 0.074) and both large-vessel labels stand
  on their pictures in every set; the deep lines stand out less than the graders' (0.63 to 0.81
  against 0.97 SD).
- The capillary lines of `thin` lie on plainer vessels than the graders' lines do (0.09 to 0.20 off
  the thick label against 0.26): the policy takes the widest capillaries first, and hand-drawn
  lines sit less exactly.
- The form "loss" does not put labels on vessels that it took away, because a rule marks only what the form
  shows; `all` still stands a little worse in "loss" than in "all" (first two points).
- What the table cannot show: a label can stand on bright ridges and still be the wrong choice of vessels
  (sections 3.3 and 3.4).

## 4. The second rule for the large-vessel label (`_inner_large2`)

The pilot's rule cuts at a lumen of 19.8 um, which a picture does not show, and draws every vessel 2.3 px
wide. The second rule is to mark what a grader of OCTA-500 would mark in the picture, drawn as they draw. It
has two numbers, both set on the training part of OCTA-500 3 mm (eyes 10301 to 10440, read with the harness's
loader; the code asserts the list) and on nothing else. `code/large2_measure.py` measures, `code/large2_rule.py`
sets the numbers, tries the rule and makes the sets; `work/large2/rule.json` holds every number below.

### 4.1 What the graders went by

One estimator on every picture, real or rendered, always the picture as a network gets it (with its noise):
along a path, grey profiles across it, aligned and averaged over about 80 um of path, then the measuring
judge's `line_profile_measures`: the grey on the ridge and the width at half height between the ridge and the
lowest point beside it (`code/apparent.py`, on `measures.py`). In the 140 training pictures every centre line
that a picture itself shows (thin ridges and the skeletons of wide vessels) was cut into pieces of about 80 um
(103,994 pieces), and a piece counts as marked when half of its pixels lie on the graders'
label grown by a pixel (0.317 of the length).

| what of a vessel in the picture | area under the curve for "the graders marked it" | half marked at | from a quarter to three quarters over | length on the wrong side of the best cut | SD of the cut between eyes, in units of that band |
|---|---|---|---|---|---|
| z: (grey on the ridge - mean of the picture) / SD of the picture | 0.976 | 1.606 | 0.381 | 0.070 | 0.29 |
| grey on the ridge / plateau V of the wide vessels | 0.969 | 0.762 | 0.091 | 0.076 | 0.47 |
| (grey - grey of the typical thin ridge) / (V - that grey) | 0.975 | 0.340 | 0.228 | 0.070 | 0.30 |
| (grey - grey of the typical thin ridge) / SD of the picture | 0.976 | 0.559 | 0.372 | 0.069 | 0.24 |
| grey on the ridge, 0 to 255 | 0.973 | 181.190 | 20.604 | 0.072 | 0.38 |
| apparent width, um | 0.828 | 29.000 | 11.164 | 0.217 | 0.11 |

- The task proposed the apparent width as the measure of how far down the tree the graders went. It is a weak
  one: no cut, a slope from 6 % marked at 15 to 20 um to 85 % at 40 to 50 um.

| apparent width, um | length of centre lines per picture, px | share that the graders marked |
|---|---|---|
| under 15 | 105 | 0.010 |
| 15 to 20 | 1560 | 0.064 |
| 20 to 25 | 1959 | 0.227 |
| 25 to 30 | 1011 | 0.475 |
| 30 to 35 | 498 | 0.688 |
| 35 to 40 | 247 | 0.799 |
| 40 to 50 | 172 | 0.849 |
| 50 to 60 | 53 | 0.855 |
| 60 and more | 32 | 0.893 |

- The grey on the ridge is a strong one, and the sharpest when it is read as the harness hands a picture to a
  network: in SDs of the picture above its mean.

| grey on the ridge, SDs of the picture above its mean | length of centre lines per picture, px | share that the graders marked |
|---|---|---|
| below 0.50 | 743 | 0.001 |
| 0.50 to 0.75 | 806 | 0.002 |
| 0.75 to 1.00 | 953 | 0.018 |
| 1.00 to 1.25 | 760 | 0.064 |
| 1.25 to 1.50 | 504 | 0.206 |
| 1.50 to 1.75 | 356 | 0.501 |
| 1.75 to 2.00 | 315 | 0.818 |
| 2.00 to 2.25 | 360 | 0.960 |
| 2.25 to 2.50 | 402 | 0.989 |
| 2.50 and more | 435 | 0.996 |

- Why SDs of the picture and not the plateau of its wide vessels: from eye to eye the graders' cut (in grey
  levels) follows the mean of the picture (correlation 0.65), its SD (0.54) and the grey of its
  typical thin ridge (0.78), and not the plateau V (-0.30); the plateau of these pictures also sits at
  the top of their scale (median 238 of 255, 1 % of the pixels at 255). Within a class of grey the apparent
  width adds little.

**Number 1: a vessel is marked where its ridge stands at least 1.61 SDs of the picture above the mean of the
picture** (the half point of a logistic fit over all pieces).

### 4.2 How the graders drew

Along the graders' own skeletons (37,895 pieces), the width of their stroke across each piece
against the apparent width of the vessel under it:

| apparent width of the vessel under the graders' skeleton, um | share of the labelled length | the graders' stroke across it, px: median (quartiles) | the rule: apparent width - margin, px |
|---|---|---|---|
| 15 to 20 | 0.047 | 1.38 (1.12 to 1.62) | 1.26 |
| 20 to 25 | 0.233 | 1.75 (1.44 to 2.12) | 1.77 |
| 25 to 30 | 0.272 | 2.12 (1.88 to 2.75) | 2.28 |
| 30 to 35 | 0.206 | 2.88 (2.19 to 3.12) | 2.78 |
| 35 to 40 | 0.120 | 3.12 (2.88 to 3.62) | 3.29 |
| 40 to 50 | 0.085 | 3.81 (3.12 to 4.25) | 4.05 |
| 50 to 60 | 0.023 | 5.12 (4.44 to 5.50) | 5.06 |
| 60 and more | 0.013 | 7.06 (6.12 to 8.00) | 6.58 |

**Number 2: a stroke is as wide as the vessel looks at half height, less 0.51 px** (the median of
apparent width minus stroke). It misses a single stroke by 0.69 px (root mean square); a stroke of
0.83 times the apparent width by 0.71 px; the pilot's one width of 2.3 px by 1.17 px.

### 4.3 The rule on a picture, tried on the training part

On a picture alone (`large2_rule.picture_rule`): the pieces of the centre lines that the picture shows, those
at 1.61 SDs or more, each drawn as wide as it looks less the margin. On all 140 training pictures:

| on the 140 training pictures | fraction | skeleton, mm/mm2 | stroke (area over skeleton), px | share of the skeleton 1-2 / 3-4 / 5+ px wide | Dice with the graders' label |
|---|---|---|---|---|---|
| the graders' label | 0.0657 (sd 0.0085) | 2.81 | 2.37 | 0.71 / 0.26 / 0.03 | 1 |
| the rule on the picture alone | 0.0548 (sd 0.0052) | 2.07 | 2.69 | 0.66 / 0.30 / 0.04 | 0.754 (sd 0.030); precision 0.83, recall 0.69 |
| the pieces that the graders marked, drawn by the rule's stroke | 0.0573 (sd 0.0071) | 2.20 | 2.64 | 0.67 / 0.29 / 0.04 | 0.793 |

By eye, six training pictures (every 28th eye, fixed before any was looked at), each with the graders' label,
the rule's marks and their difference: `sheets/large2_on_octa500_training.png`. The rule marks the vessels
that the graders marked. It ends earlier on their dim last stretches (0.146 of the labelled
length lies under the cut: a grader follows a vessel on), it breaks at crossings and branch points, where
the picture-side machinery finds no centre line, and it adds short bright pieces of capillary knots. The third
row of the table separates the two causes: even with the graders' own choice of pieces, this way of finding
centre lines and drawing them reaches a Dice of 0.793, so most of what is missing to the
graders' label is the machinery, not the two numbers. (For scale: the harness's tuned adaptive threshold
scores 0.812 on the development part. The picture form of the rule is a demonstration, not a method.)

### 4.4 The rule on a network

A label of a set must not change with the noise of an acquisition, and a grader marks a vessel along its
course, not piece by piece. So the label of a set holds the arteries and veins from one lumen, and that lumen
is found by reading the label back from the rendered pictures exactly as the graders' label was read from the
real ones: the pieces of every centre line that the stored pictures show (acquisition 0 of every eye of both
designs, 48 pictures), each marked or not (on an artery or vein of the lumen or more), and the
same logistic fit on the grey of the ridge. The lumen whose label has its half point where the graders' has
theirs is the cut:

| lumen cut of the label, um | 13.0 | 14.0 | 15.0 | 16.0 | 17.0 | 18.0 | 19.0 | 20.0 | 21.0 | 22.0 | 23.0 | 24.0 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| half marked at, SDs above the mean | 1.12 | 1.22 | 1.31 | 1.40 | 1.48 | 1.57 | 1.65 | 1.73 | 1.78 | 1.84 | 1.89 | 1.95 |

| label, read from the pictures: pieces of every centre line that a picture shows, marked or not | half marked at, SDs above the mean | from a quarter to three quarters over | area under the curve | length on the wrong side of the best cut | marked share of the length of centre lines | marked length per picture, px of path |
|---|---|---|---|---|---|---|
| REAL: the graders, OCTA-500 training part (140 pictures) | 1.61 | 0.38 | 0.976 | 0.070 | 0.317 | 1785 |
| rendered (48 pictures): arteries and veins from 18.2 um (the second rule) | 1.61 | 0.33 | 0.977 | 0.078 | 0.311 | 2156 |
| rendered: arteries and veins from 19.8 um (the pilot's cut) | 1.73 | 0.31 | 0.980 | 0.069 | 0.268 | 1856 |

- **The cut is 18.2 um** (SD 0.15 um when the rendered pictures are drawn again with replacement; the
  graders' half point, 1.61 SDs with an SD of 0.009 over the 140 eyes drawn again, adds 0.12 um;
  each design by itself: units 18.5 um, sprouts 18.2 um). The pilot's 19.8 um reads back at 1.73 SDs: by the graders'
  measure it stops a little early, at brighter vessels than they did.
- Marked length is another matter: the pilot's cut marks 1.04 times the length of centre
  lines per picture that the graders marked, the second rule 1.21 times. The rendered pictures
  hold more vessel at the graders' look than the real ones do (section 6.1): a label that goes as far down in
  look as the graders did holds more than theirs; a label that holds as much as theirs stops earlier (section
  4.5 gives the cuts for the graders' amount).

What the stored pictures show of a lumen, along the true centre lines of arteries and veins (same estimator):

| lumen of an artery or vein, um | pieces | grey on its ridge, SDs above the mean (median) | share at 1.61 SD or more | grey / V | apparent width, um: median (quartiles) | width of the fitted curve | stroke of the rule, px | noise-free signal of the renderer | apparent width in the noise-free signal |
|---|---|---|---|---|---|---|---|---|---|
| 9 to 10 | 2811 | 0.85 | 0.03 | 0.623 | 26.3 (21.2 to 34.5) | 20.8 | 1.59 | 0.732 | 31.7 |
| 10 to 11 | 4302 | 0.99 | 0.04 | 0.653 | 26.8 (21.6 to 34.5) | 21.1 | 1.63 | 0.754 | 32.5 |
| 11 to 12 | 3629 | 1.04 | 0.04 | 0.670 | 26.2 (21.4 to 33.9) | 21.3 | 1.65 | 0.767 | 31.9 |
| 12 to 13 | 2485 | 1.09 | 0.05 | 0.682 | 25.3 (21.4 to 32.3) | 22.0 | 1.72 | 0.780 | 30.6 |
| 13 to 14 | 2487 | 1.16 | 0.07 | 0.701 | 25.1 (21.4 to 31.6) | 22.2 | 1.74 | 0.795 | 30.6 |
| 14 to 15 | 1843 | 1.27 | 0.12 | 0.718 | 25.6 (21.7 to 31.3) | 23.0 | 1.82 | 0.807 | 30.5 |
| 15 to 16 | 1752 | 1.31 | 0.16 | 0.738 | 25.0 (21.5 to 30.7) | 23.5 | 1.87 | 0.822 | 29.4 |
| 16 to 17 | 1529 | 1.40 | 0.21 | 0.754 | 24.7 (21.9 to 29.9) | 24.1 | 1.93 | 0.837 | 29.5 |
| 17 to 18 | 1358 | 1.46 | 0.27 | 0.770 | 25.3 (22.6 to 30.6) | 24.6 | 1.99 | 0.852 | 29.6 |
| 18 to 19 | 1257 | 1.56 | 0.43 | 0.794 | 25.1 (22.8 to 29.2) | 24.9 | 2.02 | 0.862 | 29.6 |
| 19 to 20 | 981 | 1.61 | 0.50 | 0.810 | 25.5 (23.0 to 29.0) | 25.8 | 2.11 | 0.876 | 29.4 |
| 20 to 21 | 708 | 1.69 | 0.61 | 0.824 | 26.0 (23.9 to 29.7) | 26.1 | 2.14 | 0.889 | 30.3 |
| 21 to 22 | 762 | 1.78 | 0.76 | 0.845 | 26.2 (24.1 to 29.9) | 26.8 | 2.20 | 0.896 | 30.7 |
| 22 to 24 | 1327 | 1.86 | 0.83 | 0.867 | 27.3 (25.5 to 30.4) | 27.8 | 2.30 | 0.913 | 31.7 |
| 24 to 27 | 2232 | 2.04 | 0.96 | 0.906 | 28.9 (27.0 to 31.4) | 29.5 | 2.47 | 0.934 | 33.1 |
| 27 to 32 | 2883 | 2.22 | 1.00 | 0.955 | 31.5 (29.8 to 33.9) | 32.3 | 2.76 | 0.957 | 36.0 |
| 32 to 40 | 1760 | 2.41 | 1.00 | 1.001 | 36.5 (34.3 to 39.2) | 36.5 | 3.18 | 0.979 | 41.4 |
| 40 to 60 | 523 | 2.51 | 1.00 | 1.029 | 46.0 (43.1 to 49.9) | 44.4 | 3.99 | 0.995 | 50.7 |

- The grey on the ridge rises steadily with the lumen; the apparent width hardly does below 20 um. A picture
  tells a 10 um twig from a 20 um vessel by its grey, as the graders do.
- The apparent width follows sqrt(18.89^2 + (0.904 x lumen)^2) um from 15 um on (residual 0.77 um
  over the classes); this curve gives the width of the strokes.
- The renderer's noise-free signal was not used, although the task names it: it lacks the gain of the looks,
  so it shows thin vessels brighter against wide ones, and wider, than any picture does (last two columns).
  The label itself is made from geometry alone (the lumen of every piece, kept from the renderer's scene).

So the label (`large2_rule.label_of`): **every artery and vein of the slab of both with a lumen of 18.2 um
or more, drawn sqrt(18.89^2 + (0.904 x lumen)^2) / 9.87 - 0.51 px wide** with the pilot's
`draw_strokes`. The cut and the width curve are properties of this renderer's pictures of this device and
slab, measured, not numbers of the rule; with another renderer or form they are measured again
(`large2_measure.py sim`, `large2_rule.py calibrate`).

How much the reading of "as bright as" matters:

| reading of "as bright as the vessels of which the graders marked half" | lumen at which the rendered pictures show it, um |
|---|---|
| in SDs of the picture above its mean, half point of the label read back from the pictures (the rule) | 18.2 |
| the same, the cut that leaves as much length above it as is marked (graders: 1.55 SD) | 18.0 |
| in SDs, the lumen whose true centre line is shown at the graders' half point or brighter in half of its pieces | 18.9 |
| in SDs, half point of the label read back without the tolerance of a pixel (pieces whose own pixels lie on the lumen) | 18.1 |
| grey / plateau V, half point of the label read back (graders: 0.762) | 16.1 |
| between the thin ridges and V, half point of the label read back (graders: 0.340) | 17.4 |

| pictures | plateau V | mean | SD | typical thin ridge | V in SDs above the mean | thin ridge in SDs above the mean | lumen shown at 1.61 SD, um |
|---|---|---|---|---|---|---|---|
| REAL OCTA-500, training part (medians of 140) | 238 | 97.2 | 52.7 | 151.5 | 2.69 | 1.03 | - |
| `r2_units_loss_inner` (24 eyes) | 209 | 86.4 | 51.2 | 140.4 | 2.37 | 1.05 | 18.5 |
| `r2_sprouts_loss_inner` (24 eyes) | 209 | 87.9 | 49.0 | 141.8 | 2.49 | 1.07 | 18.2 |

Relative to the plateau alone the cut would lie lower, because the rendered pictures have a larger SD
against their plateau than the real ones. The reading in SDs was taken because it predicts the graders best,
is the steadiest from eye to eye, and is what a network is given.

### 4.5 The sets, and what each label holds

| set | eyes | vessel in the label, mm/mm2 (true length) | above the pilot's cut of 19.8 um | stroke, px (mean by length) | label fraction | the pilot's rule on the same eyes | Dice of the two labels | capillary pieces in the label | share of the label's skeleton on the renderer's `visible_all` |
|---|---|---|---|---|---|---|---|---|---|
| `r2_units_loss_inner_large2` | 24 | 3.12 | 2.63 | 2.61 | 0.0819 | 0.0613 | 0.851 | 0 | 0.986 |
| `r2_sprouts_loss_inner_large2` | 24 | 3.21 | 2.65 | 2.59 | 0.0838 | 0.0617 | 0.842 | 0 | 0.987 |

What the pictures show under each label, by the estimator of 4.1 along the skeleton of the label:

| label | skeleton pieces per picture, px | share of the labelled length by apparent width: under 20 / 20-25 / 25-30 / 30-35 / 35-40 / 40-50 / 50+ um | apparent width, um: 10th, 25th, 50th, 75th, 90th percentile | grey on the ridge in SDs above the mean: 5th, 10th, 25th, 50th, 75th, 90th | stroke across the skeleton, px: median (quartiles); mean |
|---|---|---|---|---|---|
| REAL: the graders' label, OCTA-500 training part | 2161 | 0.05 / 0.23 / 0.27 / 0.21 / 0.12 / 0.09 / 0.04 | 21.5, 24.5, 28.9, 34.7, 41.4 | 1.31, 1.49, 1.81, 2.16, 2.46, 2.68 | 2.31 (1.75 to 3.12); 2.64 |
| `r2_sprouts_loss_inner`, the pilot's rule | 2084 | 0.00 / 0.08 / 0.31 / 0.30 / 0.17 / 0.12 / 0.03 | 25.5, 28.2, 31.7, 36.7, 42.7 | 1.61, 1.73, 1.94, 2.18, 2.40, 2.58 | 2.25 (2.12 to 2.50); 2.38 |
| `r2_sprouts_loss_inner`, the second rule | 2437 | 0.00 / 0.12 / 0.30 / 0.28 / 0.15 / 0.11 / 0.03 | 24.4, 27.3, 31.2, 36.0, 42.3 | 1.48, 1.60, 1.83, 2.10, 2.36, 2.55 | 2.75 (2.12 to 3.12); 2.80 |
| `r2_units_loss_inner`, the pilot's rule | 2082 | 0.00 / 0.07 / 0.27 / 0.30 / 0.18 / 0.14 / 0.04 | 25.9, 28.8, 32.5, 37.7, 44.2 | 1.55, 1.66, 1.86, 2.09, 2.31, 2.49 | 2.25 (2.12 to 2.50); 2.38 |
| `r2_units_loss_inner`, the second rule | 2404 | 0.00 / 0.10 / 0.28 / 0.28 / 0.16 / 0.13 / 0.04 | 24.9, 27.9, 31.8, 37.1, 43.6 | 1.44, 1.56, 1.77, 2.03, 2.28, 2.47 | 2.75 (2.12 to 3.12); 2.81 |

And the rule in its picture form on the stored pictures, beside the label made from the network
(`sheets/large2_on_rendered.png`):

| set | the label marks | the rule on the stored picture alone marks | Dice of the two | precision / recall of the picture's marks against the label | Dice of the picture's marks with the pilot's label |
|---|---|---|---|---|---|
| `r2_units_loss_inner_large2` | 0.0819 | 0.0729 | 0.739 (sd 0.038) | 0.78 / 0.71 | 0.696 |
| `r2_sprouts_loss_inner_large2` | 0.0838 | 0.0736 | 0.745 (sd 0.021) | 0.80 / 0.70 | 0.705 |

Read together:

- **The second label is the pilot's label carried a little further down the trees and drawn to the look.** In
  units and sprouts it holds 3.12 and 3.21 mm/mm2 of vessel against 2.63 and 2.65 above the pilot's cut. The two labels
  of an eye overlap with a Dice of 0.851 and 0.842. Every piece of it is an artery or vein that the form shows
  (0.986 and 0.987 of its skeleton lies on the renderer's `visible_all`).
- **It covers a quarter more of a picture than the graders' labels do: 0.082 to 0.084 against
  0.066.** The pilot's rule covers 0.061 to 0.062. Both causes are in the pictures, not in the two
  numbers of the rule. More length: a label that stops where the graders stopped, by their own measure, marks
  1.21 times their length of centre lines per picture, because the rendered inner pictures hold more
  vessel of that look than the real ones (section 6.1); its skeleton is 3.22 to 3.28 mm/mm2 against
  2.81. Wider strokes: under the label a vessel looks 31 to 32 um wide at the median, under
  the graders' label 29 um, so strokes drawn to the look come out wider (area over skeleton
  2.57 to 2.58 px against 2.37).
- **The graders' cut and the graders' amount cannot both be had** as long as the trees and the look of a vessel
  are as they are. The rule keeps the cut. For the amount (`code/large2_cuts.py`; no set was made):

| lumen cut, um | centre lines of the pictures that such a label marks, px per picture | against the graders' | half marked at, SDs above the mean | label fraction, units | label fraction, sprouts | against the graders' fraction | vessel in the label, mm/mm2 |
|---|---|---|---|---|---|---|---|
| 17.0 | 2496 | 1.40 x | 1.48 | 0.0921 | 0.0923 | 1.40 x | 3.61 / 3.66 |
| 18.0 | 2274 | 1.27 x | 1.57 | 0.0833 | 0.0852 | 1.28 x | 3.19 / 3.28 |
| 18.2 (the second rule) | 2156 | 1.21 x | 1.61 | 0.0819 | 0.0838 | 1.26 x | 3.12 / 3.21 |
| 19.0 | 2047 | 1.15 x | 1.65 | 0.0766 | 0.0777 | 1.17 x | 2.87 / 2.91 |
| 19.8 (the pilot's cut) | 1856 | 1.04 x | 1.73 | 0.0716 | 0.0721 | 1.09 x | 2.63 / 2.65 |
| 20.5 | 1778 | 1.00 x | 1.76 | 0.0687 | 0.0691 | 1.05 x | 2.50 / 2.51 |
| 21.0 | 1729 | 0.97 x | 1.78 | 0.0664 | 0.0665 | 1.01 x | 2.39 / 2.39 |
| 22.0 | 1597 | 0.89 x | 1.84 | 0.0628 | 0.0628 | 0.96 x | 2.22 / 2.22 |
| 23.0 | 1482 | 0.83 x | 1.89 | 0.0588 | 0.0588 | 0.89 x | 2.04 / 2.04 |

  The graders' length of marked centre lines is reached from a lumen of 20.4 um (such a label
  has its half point at 1.76 SD, the graders at 1.61); the graders' share of the picture, with
  the strokes of the second rule, from 21.2 um (1.82 SD).
- **The strokes** are spread in width as the graders' are, but for their few widest: shares of the skeleton 1-2 /
  3-4 / 5+ px wide 0.73 / 0.26 / 0.00 and 0.73 / 0.27 / 0.00 against 0.71 / 0.26 / 0.03; the pilot's rule 0.93 / 0.07 / 0.00 and 0.94 / 0.06 / 0.00.
- **By the yardstick of the rule's own picture form** the second label stands to the rendered pictures about as
  the graders' label stands to the real ones: Dice 0.739 and 0.745 here, 0.754 there; the pilot's label on the
  same pictures 0.696 and 0.705.
- **What neither label has.** The graders follow a vessel on to its dim end (0.146 of their
  labelled length lies under their own half point; a twentieth of it under 1.31 SD, of the second label
  under 1.44 to 1.48), and 0.28 of their labelled length looks under 25 um wide (0.10 to 0.13 of
  the second label's, 0.07 to 0.08 of the pilot's). Both rules cut a vessel where its lumen passes one number,
  and in the rendered pictures no class of arteries and veins looks narrower than 25 um, whatever
  its lumen (4.4).
- Which of the two labels serves the test better is what the trainings are for. Nothing here predicts it.
- For another design or form: add the pair to `large2_rule.LARGE2_SETS`, run `large2_measure.py sim DESIGN FORM`,
  `large2_rule.py calibrate` (the cut is measured again on all pairs together) and `sets`.

## 5. Checks

- **Takeover.** The session was cut at 13:18:43 while the render of units 6304 was writing its first
  acquisition. All 17 files of that eye were removed and the eye was made again from nothing. Every stored
  file was decoded to its last pixel, and the two eyes written just before the cut (lobules 6303, fitted 6303)
  were built and rendered again and compared (section 2.1).
- **The harness's own check** (`code/check_sets.sh`: `evaluate_simulated.py --check-only` with the harness's
  interpreter and code as they stand, `-I -B`, its folders pointed into `work/harness_root` by its own switch
  so that nothing is written under `eval/`): 26 of 26 sets exit 0.

    r2_fitted_all_dvc: exit 0: set r2_fitted_all_dvc: 96 images, 9.87 um per pixel, device optovue_rtvue_xr, slab dvc, label policies ['thin']
    r2_fitted_all_inner: exit 0: set r2_fitted_all_inner: 96 images, 9.87 um per pixel, device optovue_rtvue_xr, slab inner_retina, label policies ['large']
    r2_fitted_all_svc: exit 0: set r2_fitted_all_svc: 96 images, 9.87 um per pixel, device optovue_rtvue_xr, slab svc, label policies ['all', 'large', 'thick_thin', 'thin', 'thick']
    r2_fitted_loss_dvc: exit 0: set r2_fitted_loss_dvc: 96 images, 9.87 um per pixel, device optovue_rtvue_xr, slab dvc, label policies ['thin']
    r2_fitted_loss_inner: exit 0: set r2_fitted_loss_inner: 96 images, 9.87 um per pixel, device optovue_rtvue_xr, slab inner_retina, label policies ['large']
    r2_fitted_loss_svc: exit 0: set r2_fitted_loss_svc: 96 images, 9.87 um per pixel, device optovue_rtvue_xr, slab svc, label policies ['all', 'large', 'thick_thin', 'thin', 'thick']
    r2_lobules_all_dvc: exit 0: set r2_lobules_all_dvc: 96 images, 9.87 um per pixel, device optovue_rtvue_xr, slab dvc, label policies ['thin']
    r2_lobules_all_inner: exit 0: set r2_lobules_all_inner: 96 images, 9.87 um per pixel, device optovue_rtvue_xr, slab inner_retina, label policies ['large']
    r2_lobules_all_svc: exit 0: set r2_lobules_all_svc: 96 images, 9.87 um per pixel, device optovue_rtvue_xr, slab svc, label policies ['all', 'large', 'thick_thin', 'thin', 'thick']
    r2_lobules_loss_dvc: exit 0: set r2_lobules_loss_dvc: 96 images, 9.87 um per pixel, device optovue_rtvue_xr, slab dvc, label policies ['thin']
    r2_lobules_loss_inner: exit 0: set r2_lobules_loss_inner: 96 images, 9.87 um per pixel, device optovue_rtvue_xr, slab inner_retina, label policies ['large']
    r2_lobules_loss_svc: exit 0: set r2_lobules_loss_svc: 96 images, 9.87 um per pixel, device optovue_rtvue_xr, slab svc, label policies ['all', 'large', 'thick_thin', 'thin', 'thick']
    r2_sprouts_all_dvc: exit 0: set r2_sprouts_all_dvc: 96 images, 9.87 um per pixel, device optovue_rtvue_xr, slab dvc, label policies ['thin']
    r2_sprouts_all_inner: exit 0: set r2_sprouts_all_inner: 96 images, 9.87 um per pixel, device optovue_rtvue_xr, slab inner_retina, label policies ['large']
    r2_sprouts_all_svc: exit 0: set r2_sprouts_all_svc: 96 images, 9.87 um per pixel, device optovue_rtvue_xr, slab svc, label policies ['all', 'large', 'thick_thin', 'thin', 'thick']
    r2_sprouts_loss_dvc: exit 0: set r2_sprouts_loss_dvc: 96 images, 9.87 um per pixel, device optovue_rtvue_xr, slab dvc, label policies ['thin']
    r2_sprouts_loss_inner: exit 0: set r2_sprouts_loss_inner: 96 images, 9.87 um per pixel, device optovue_rtvue_xr, slab inner_retina, label policies ['large']
    r2_sprouts_loss_inner_large2: exit 0: set r2_sprouts_loss_inner_large2: 96 images, 9.87 um per pixel, device optovue_rtvue_xr, slab inner_retina, label policies ['large']
    r2_sprouts_loss_svc: exit 0: set r2_sprouts_loss_svc: 96 images, 9.87 um per pixel, device optovue_rtvue_xr, slab svc, label policies ['all', 'large', 'thick_thin', 'thin', 'thick']
    r2_units_all_dvc: exit 0: set r2_units_all_dvc: 96 images, 9.87 um per pixel, device optovue_rtvue_xr, slab dvc, label policies ['thin']
    r2_units_all_inner: exit 0: set r2_units_all_inner: 96 images, 9.87 um per pixel, device optovue_rtvue_xr, slab inner_retina, label policies ['large']
    r2_units_all_svc: exit 0: set r2_units_all_svc: 96 images, 9.87 um per pixel, device optovue_rtvue_xr, slab svc, label policies ['all', 'large', 'thick_thin', 'thin', 'thick']
    r2_units_loss_dvc: exit 0: set r2_units_loss_dvc: 96 images, 9.87 um per pixel, device optovue_rtvue_xr, slab dvc, label policies ['thin']
    r2_units_loss_inner: exit 0: set r2_units_loss_inner: 96 images, 9.87 um per pixel, device optovue_rtvue_xr, slab inner_retina, label policies ['large']
    r2_units_loss_inner_large2: exit 0: set r2_units_loss_inner_large2: 96 images, 9.87 um per pixel, device optovue_rtvue_xr, slab inner_retina, label policies ['large']
    r2_units_loss_svc: exit 0: set r2_units_loss_svc: 96 images, 9.87 um per pixel, device optovue_rtvue_xr, slab svc, label policies ['all', 'large', 'thick_thin', 'thin', 'thick']

  A superficial set satisfies the policies all, large, thick_thin, thin and thick, hence `--tests`.
- **Files** (`code/integrity.py`): 7,296 PNG files decoded, 304 x 304, 8-bit grey, labels 0 and 255
  only; every one of the 192 render records has its files; 0 faults.
- **Registration** (`code/registration.py`, on the stored files, every acquisition): the pilot's test (grey
  under the label against the label moved by a pixel) and the renderer's (correlation under shifts, refined);
  the mirror (no label fits the flipped picture as well as its own; the column shift turns its sign between
  odd and even seeds); the eye (a label laid on the next eye's picture, and a deep label laid on the
  superficial picture of the same name, find nothing). 4,800 labels in 26 sets:
  0 faults; the largest shift of any single label by correlation is 0.08 px;
  0 fail the pilot's whole-pixel test. In the mean the masks lie within 0.006 px of
  their pictures. The one-pixel lines (`thin`) lie +0.01 to +0.04 px off in the rows, to the same side for odd
  and even seeds (in 16 of the 16 line labels of the sets), and 0.01 to 0.03 px off in the columns, to
  opposite sides for odd and even seeds (in 16 of 16): a small constant offset of the drawn lines,
  which the mirror of the even seeds turns in the columns and not in the rows. That is the mirror seen in the
  stored files. Where the offset comes from was not looked for (the thinning of the lines is the likely place).

| set | label | pictures | empty labels | fail the whole-pixel test | shift of the label by correlation, columns, px: odd / even seeds | rows: odd / even | largest of any picture: columns, rows | shift by the grey under the label (the pilot's fit), px: rows odd / even; columns odd / even | labels that fit the flipped picture as well | picture under the label against 3 px beside it, SD: own picture / next eye's / (deep) the superficial picture |
|---|---|---|---|---|---|---|---|---|---|---|
| `r2_fitted_all_dvc` | thin | 96 | 0 | 0 | +0.026 / -0.034 | +0.027 / +0.029 | 0.06, 0.05 | +0.03 / +0.03; +0.03 / -0.03 | 0 | +0.94 / -0.01 / +0.02 |
| `r2_fitted_all_inner` | large | 96 | 0 | 0 | -0.002 / +0.001 | +0.003 / -0.004 | 0.03, 0.03 | +0.00 / -0.00; -0.00 / +0.00 | 0 | +1.20 / -0.01 |
| `r2_fitted_all_svc` | all | 96 | 0 | 0 | +0.000 / -0.000 | +0.001 / -0.001 | 0.01, 0.01 | +0.00 / -0.00; +0.00 / -0.00 | 0 | +0.67 / -0.00 |
| `r2_fitted_all_svc` | large | 96 | 0 | 0 | -0.000 / +0.002 | +0.003 / -0.002 | 0.03, 0.02 | +0.00 / -0.00; -0.00 / +0.00 | 0 | +1.49 / -0.01 |
| `r2_fitted_all_svc` | thick | 96 | 0 | 0 | +0.002 / -0.004 | -0.000 / -0.001 | 0.02, 0.01 | -0.00 / +0.00; +0.00 / -0.00 | 0 | +0.88 / -0.00 |
| `r2_fitted_all_svc` | thin | 96 | 0 | 0 | +0.017 / -0.015 | +0.026 / +0.023 | 0.03, 0.04 | +0.03 / +0.02; +0.02 / -0.02 | 0 | +1.07 / -0.00 |
| `r2_fitted_loss_dvc` | thin | 96 | 0 | 0 | +0.027 / -0.030 | +0.027 / +0.028 | 0.06, 0.05 | +0.03 / +0.03; +0.03 / -0.03 | 0 | +0.98 / -0.00 / +0.02 |
| `r2_fitted_loss_inner` | large | 96 | 0 | 0 | -0.002 / +0.003 | +0.005 / -0.002 | 0.03, 0.03 | +0.00 / -0.00; -0.00 / +0.00 | 0 | +1.37 / -0.01 |
| `r2_fitted_loss_svc` | all | 96 | 0 | 0 | +0.001 / -0.001 | +0.001 / -0.001 | 0.01, 0.01 | +0.00 / -0.00; +0.00 / -0.00 | 0 | +0.62 / +0.00 |
| `r2_fitted_loss_svc` | large | 96 | 0 | 0 | -0.001 / +0.002 | +0.004 / -0.000 | 0.03, 0.03 | +0.00 / +0.00; -0.00 / +0.00 | 0 | +1.59 / -0.01 |
| `r2_fitted_loss_svc` | thick | 96 | 0 | 0 | +0.003 / -0.003 | -0.000 / -0.001 | 0.02, 0.01 | -0.00 / -0.00; +0.00 / -0.00 | 0 | +0.98 / -0.00 |
| `r2_fitted_loss_svc` | thin | 96 | 0 | 0 | +0.018 / -0.015 | +0.025 / +0.020 | 0.03, 0.04 | +0.03 / +0.02; +0.02 / -0.02 | 0 | +1.04 / -0.00 |
| `r2_lobules_all_dvc` | thin | 96 | 0 | 0 | +0.034 / -0.034 | +0.037 / +0.034 | 0.06, 0.06 | +0.04 / +0.03; +0.03 / -0.03 | 0 | +0.98 / -0.00 / +0.03 |
| `r2_lobules_all_inner` | large | 96 | 0 | 0 | -0.005 / +0.002 | +0.001 / +0.001 | 0.03, 0.04 | -0.00 / +0.00; -0.01 / +0.00 | 0 | +1.19 / -0.01 |
| `r2_lobules_all_svc` | all | 96 | 0 | 0 | +0.002 / -0.001 | +0.000 / -0.003 | 0.01, 0.01 | +0.00 / -0.00; +0.00 / -0.00 | 0 | +0.70 / -0.00 |
| `r2_lobules_all_svc` | large | 96 | 0 | 0 | -0.001 / +0.003 | +0.003 / +0.000 | 0.03, 0.03 | +0.00 / +0.00; -0.00 / +0.00 | 0 | +1.42 / -0.01 |
| `r2_lobules_all_svc` | thick | 96 | 0 | 0 | -0.002 / -0.002 | -0.000 / -0.003 | 0.02, 0.02 | -0.00 / -0.00; -0.00 / -0.00 | 0 | +0.83 / -0.00 |
| `r2_lobules_all_svc` | thin | 96 | 0 | 0 | +0.023 / -0.023 | +0.026 / +0.022 | 0.03, 0.04 | +0.03 / +0.02; +0.02 / -0.02 | 0 | +1.07 / -0.00 |
| `r2_lobules_loss_dvc` | thin | 96 | 0 | 0 | +0.032 / -0.032 | +0.035 / +0.036 | 0.07, 0.06 | +0.03 / +0.04; +0.03 / -0.03 | 0 | +1.02 / -0.01 / +0.03 |
| `r2_lobules_loss_inner` | large | 96 | 0 | 0 | -0.005 / +0.002 | +0.002 / +0.000 | 0.03, 0.04 | +0.00 / +0.00; -0.01 / +0.00 | 0 | +1.36 / -0.01 |
| `r2_lobules_loss_svc` | all | 96 | 0 | 0 | +0.002 / -0.002 | +0.001 / -0.003 | 0.01, 0.01 | +0.00 / -0.00; +0.00 / -0.00 | 0 | +0.64 / -0.00 |
| `r2_lobules_loss_svc` | large | 96 | 0 | 0 | -0.001 / +0.003 | +0.003 / +0.001 | 0.03, 0.03 | +0.00 / +0.00; -0.00 / +0.00 | 0 | +1.54 / -0.01 |
| `r2_lobules_loss_svc` | thick | 96 | 0 | 0 | -0.000 / +0.001 | -0.000 / -0.003 | 0.01, 0.02 | -0.00 / -0.00; -0.00 / +0.00 | 0 | +0.94 / -0.00 |
| `r2_lobules_loss_svc` | thin | 96 | 0 | 0 | +0.022 / -0.021 | +0.026 / +0.023 | 0.04, 0.04 | +0.03 / +0.02; +0.02 / -0.02 | 0 | +1.05 / -0.00 |
| `r2_sprouts_all_dvc` | thin | 96 | 0 | 0 | +0.021 / -0.016 | +0.020 / +0.021 | 0.04, 0.05 | +0.02 / +0.02; +0.02 / -0.02 | 0 | +0.93 / +0.01 / +0.04 |
| `r2_sprouts_all_inner` | large | 96 | 0 | 0 | +0.003 / +0.003 | +0.006 / +0.002 | 0.03, 0.03 | +0.00 / +0.00; +0.00 / +0.00 | 0 | +1.19 / -0.00 |
| `r2_sprouts_all_svc` | all | 96 | 0 | 0 | -0.000 / -0.001 | -0.000 / -0.001 | 0.01, 0.01 | -0.00 / -0.00; +0.00 / -0.00 | 0 | +0.59 / +0.00 |
| `r2_sprouts_all_svc` | large | 96 | 0 | 0 | +0.001 / +0.001 | +0.004 / +0.002 | 0.03, 0.03 | +0.00 / +0.00; -0.00 / +0.00 | 0 | +1.42 / -0.00 |
| `r2_sprouts_all_svc` | thick | 96 | 0 | 0 | +0.001 / +0.002 | +0.001 / +0.003 | 0.02, 0.01 | -0.00 / +0.00; +0.00 / +0.00 | 0 | +0.78 / -0.00 |
| `r2_sprouts_all_svc` | thin | 96 | 0 | 0 | +0.009 / -0.009 | +0.015 / +0.013 | 0.02, 0.03 | +0.01 / +0.01; +0.01 / -0.01 | 0 | +0.95 / -0.00 |
| `r2_sprouts_loss_dvc` | thin | 96 | 0 | 0 | +0.020 / -0.014 | +0.020 / +0.020 | 0.04, 0.04 | +0.02 / +0.02; +0.02 / -0.01 | 0 | +0.95 / +0.01 / +0.03 |
| `r2_sprouts_loss_inner` | large | 96 | 0 | 0 | +0.002 / +0.002 | +0.005 / +0.003 | 0.02, 0.04 | +0.00 / +0.00; +0.00 / +0.00 | 0 | +1.34 / -0.01 |
| `r2_sprouts_loss_inner_large2` | large | 96 | 0 | 0 | +0.001 / +0.004 | +0.003 / +0.004 | 0.02, 0.02 | +0.00 / +0.01; +0.00 / +0.01 | 0 | +1.23 / -0.01 |
| `r2_sprouts_loss_svc` | all | 96 | 0 | 0 | +0.001 / -0.002 | -0.001 / -0.001 | 0.01, 0.01 | -0.00 / -0.00; +0.00 / -0.00 | 0 | +0.53 / +0.00 |
| `r2_sprouts_loss_svc` | large | 96 | 0 | 0 | +0.001 / +0.002 | +0.005 / +0.002 | 0.02, 0.03 | +0.00 / +0.00; -0.00 / +0.00 | 0 | +1.53 / -0.01 |
| `r2_sprouts_loss_svc` | thick | 96 | 0 | 0 | +0.003 / -0.000 | +0.002 / +0.001 | 0.02, 0.01 | +0.00 / +0.00; +0.00 / +0.00 | 0 | +0.90 / -0.00 |
| `r2_sprouts_loss_svc` | thin | 96 | 0 | 0 | +0.010 / -0.011 | +0.014 / +0.013 | 0.02, 0.03 | +0.01 / +0.01; +0.01 / -0.01 | 0 | +0.93 / -0.00 |
| `r2_units_all_dvc` | thin | 96 | 0 | 0 | +0.032 / -0.022 | +0.017 / +0.019 | 0.06, 0.04 | +0.02 / +0.02; +0.03 / -0.02 | 0 | +0.92 / +0.01 / +0.02 |
| `r2_units_all_inner` | large | 96 | 0 | 0 | +0.000 / +0.002 | +0.003 / -0.003 | 0.03, 0.04 | +0.00 / -0.00; -0.00 / +0.00 | 0 | +1.20 / -0.01 |
| `r2_units_all_svc` | all | 96 | 0 | 0 | +0.001 / -0.002 | +0.000 / +0.000 | 0.01, 0.01 | +0.00 / +0.00; +0.00 / -0.00 | 0 | +0.69 / -0.00 |
| `r2_units_all_svc` | large | 96 | 0 | 0 | +0.001 / +0.002 | +0.003 / -0.000 | 0.03, 0.04 | +0.00 / +0.00; -0.00 / +0.00 | 0 | +1.41 / -0.02 |
| `r2_units_all_svc` | thick | 96 | 0 | 0 | -0.000 / +0.001 | -0.001 / -0.004 | 0.01, 0.02 | -0.00 / -0.00; -0.00 / +0.00 | 0 | +0.79 / -0.00 |
| `r2_units_all_svc` | thin | 96 | 0 | 0 | +0.016 / -0.015 | +0.018 / +0.014 | 0.03, 0.03 | +0.02 / +0.01; +0.02 / -0.02 | 0 | +1.04 / -0.00 |
| `r2_units_loss_dvc` | thin | 96 | 0 | 0 | +0.024 / -0.021 | +0.016 / +0.020 | 0.08, 0.05 | +0.02 / +0.02; +0.02 / -0.02 | 0 | +0.93 / +0.01 / +0.02 |
| `r2_units_loss_inner` | large | 96 | 0 | 0 | +0.000 / +0.000 | +0.003 / -0.001 | 0.03, 0.04 | +0.00 / -0.00; -0.00 / +0.00 | 0 | +1.32 / -0.01 |
| `r2_units_loss_inner_large2` | large | 96 | 0 | 0 | -0.002 / +0.004 | +0.001 / -0.000 | 0.02, 0.03 | +0.00 / +0.00; -0.00 / +0.01 | 0 | +1.21 / -0.01 |
| `r2_units_loss_svc` | all | 96 | 0 | 0 | +0.001 / -0.002 | +0.001 / +0.000 | 0.01, 0.01 | +0.00 / +0.00; +0.00 / -0.00 | 0 | +0.64 / -0.00 |
| `r2_units_loss_svc` | large | 96 | 0 | 0 | +0.001 / +0.001 | +0.004 / -0.000 | 0.02, 0.03 | +0.00 / +0.00; -0.00 / +0.00 | 0 | +1.50 / -0.02 |
| `r2_units_loss_svc` | thick | 96 | 0 | 0 | +0.002 / -0.000 | -0.003 / -0.004 | 0.02, 0.01 | -0.00 / -0.00; +0.00 / +0.00 | 0 | +0.87 / -0.00 |
| `r2_units_loss_svc` | thin | 96 | 0 | 0 | +0.016 / -0.015 | +0.020 / +0.017 | 0.03, 0.03 | +0.02 / +0.02; +0.02 / -0.02 | 0 | +1.01 / -0.00 |

- **The chain** (`code/tests.py` on units 6301, the first colleague's run; `work/logs/tests_units_6301.json`):
  the renderer's 44 label arrays are the same for two noise seeds in both forms; the same seed gives the same
  pictures; every label within 0.05 px of its picture; in the form "all" every vessel is shown.
- **No ROSE image or label** is under this folder; `work/real_labels.json` and `work/real_pictures.json` hold
  statistics of sets of pictures. No sheet of this task shows ROSE, so nothing was put under
  `restricted/_sheets/round2_judging/`. Real labels and pictures were read through the harness's loaders,
  training parts only (Giarratano 1 to 21, ROSE-1 train 01 to 25, OCTA-500 10301 to 10440); no validation or
  test part was opened by any script here.

## 6. The pictures against the real training pictures of the test they are for

One measurement on both sides: the measuring judge's `measures.measure_picture`, unchanged
(`code/measure_pictures.py`). Of a set one acquisition of every eye (a0, 24 pictures). The plateau V is the
median grey of the cores of wide vessels; the density is the fixed rule (smoothed picture above 0.35 V); a
thin ridge is a bright line away from wide vessels, zone and border. "Vessels that look 15 to 30 um wide"
are the ridges whose width at half height lies there, which is nearly all of them on both sides (a capillary
looks about 20 um wide at this pixel size): so how they stand out is given as their grey against the plateau,
their height above the gap beside them, how far the brightest tenth stands above the typical one, and the
share of their length that is as bright as the vessels the graders mark as large (1.61 SDs; section 4).

In each cell: the median over the 24 pictures of the set and, in brackets, its distance from the real median
in SDs between the real pictures. **Bold: 2 SDs or more.** "(n.v.)": the real pictures do not vary in the
quantity (SD under 2 % of their median: the top of the scale of OCTA-500, a percentile at grey 0); bold then
means more than 5 % of the real median away. A flag is not a score: some real sets are small (25 scans, 21
regions), and a quantity that hardly varies between real pictures is flagged for a small difference.

### 6.1 The slab of both against OCTA-500 (140 training pictures)

| quantity | REAL: median (quartiles), n = 140 | units, loss | lobules, loss | sprouts, loss | fitted, loss | units, all | lobules, all | sprouts, all | fitted, all |
|---|---|---|---|---|---|---|---|---|---|
| median grey | 90 (84 to 94) | 80 (-1.0) | 80 (-1.0) | 83 (-0.7) | 83 (-0.7) | 98 (+0.8) | 101 (+1.1) | 104 (+1.3) | 108 (+1.7) |
| grey, 1st percentile | 11 (9 to 14) | 9 (-0.6) | 9 (-0.6) | 12 (+0.3) | 12 (+0.3) | 12 (+0.3) | 10 (-0.2) | 12 (+0.3) | 12 (+0.3) |
| 5th percentile | 26 (23 to 28) | **18 (-2.2)** | **18 (-2.2)** | 22 (-1.1) | 22 (-1.1) | **18 (-2.2)** | 20 (-1.7) | 22 (-1.1) | 25 (-0.3) |
| 95th percentile | 200 (196 to 202) | **184 (-2.7)** | **181 (-3.3)** | **181 (-3.2)** | **182 (-3.0)** | **187 (-2.2)** | **187 (-2.2)** | **187 (-2.2)** | 190 (-1.7) |
| 99th percentile | 255 (255 to 255) | **224 (n.v.)** | **222 (n.v.)** | **222 (n.v.)** | **224 (n.v.)** | **224 (n.v.)** | **224 (n.v.)** | **224 (n.v.)** | **227 (n.v.)** |
| share of pixels at 0 | 0.0010 (0.0005 to 0.0019) | 0.0002 (-0.8) | 0.0002 (-0.8) | 0.0002 (-0.8) | 0.0002 (-0.8) | 0.0002 (-0.8) | 0.0002 (-0.8) | 0.0002 (-0.8) | 0.0002 (-0.8) |
| share of pixels at 255 | 0.0104 (0.0102 to 0.0105) | **0.0021 (-36.9)** | **0.0021 (-37.2)** | **0.0021 (-36.8)** | **0.0021 (-36.9)** | **0.0023 (-35.9)** | **0.0023 (-36.0)** | **0.0024 (-35.8)** | **0.0025 (-35.3)** |
| grey levels used | 134 (124 to 145) | **84 (-2.7)** | **84 (-2.7)** | **84 (-2.7)** | **84 (-2.7)** | **84 (-2.7)** | **84 (-2.7)** | **84 (-2.7)** | **84 (-2.7)** |
| plateau V of the wide vessels, grey | 238 (234 to 243) | **209 (-4.5)** | **209 (-4.5)** | **209 (-4.5)** | **209 (-4.5)** | **212 (-4.0)** | **212 (-4.0)** | **212 (-4.0)** | **212 (-4.0)** |
| median grey / V | 0.373 (0.346 to 0.395) | 0.380 (+0.1) | 0.375 (+0.0) | 0.397 (+0.5) | 0.401 (+0.6) | **0.469 (+2.0)** | **0.473 (+2.1)** | **0.489 (+2.4)** | **0.513 (+2.9)** |
| V in SDs of the picture above its mean | 2.69 (2.54 to 2.84) | 2.39 (-1.1) | 2.50 (-0.7) | 2.47 (-0.8) | 2.47 (-0.8) | 2.18 (-1.9) | 2.20 (-1.8) | 2.22 (-1.8) | **2.12 (-2.1)** |
| density by the fixed rule (above 0.35 V) | 0.570 (0.518 to 0.612) | 0.556 (-0.1) | 0.561 (-0.1) | 0.593 (+0.2) | 0.607 (+0.4) | 0.694 (+1.3) | 0.712 (+1.5) | 0.760 (+2.0) | **0.776 (+2.2)** |
| skeleton of that mask, mm/mm2 | 27.2 (24.0 to 29.1) | 24.6 (-0.6) | 25.9 (-0.3) | 27.3 (+0.0) | 28.4 (+0.3) | 29.7 (+0.5) | 30.7 (+0.8) | 31.7 (+1.0) | 32.3 (+1.1) |
| thin ridges, mm/mm2 | 6.65 (6.21 to 6.98) | **8.24 (+2.6)** | **8.28 (+2.7)** | **7.89 (+2.0)** | **7.91 (+2.1)** | 7.74 (+1.8) | 7.75 (+1.8) | 7.27 (+1.0) | 7.39 (+1.2) |
| apparent width of a thin ridge, um | 20.4 (20.1 to 20.7) | **22.2 (+3.7)** | **21.8 (+3.0)** | **21.8 (+2.9)** | **22.0 (+3.4)** | **23.4 (+6.2)** | **23.5 (+6.3)** | **23.1 (+5.5)** | **23.5 (+6.4)** |
| ridges that look 15 to 30 um wide: share of the ridge length | 0.93 (0.92 to 0.94) | 0.90 (-1.8) | 0.91 (-1.3) | 0.92 (-0.7) | 0.91 (-1.0) | **0.87 (-3.0)** | **0.87 (-3.2)** | **0.89 (-2.0)** | **0.87 (-3.0)** |
| their grey / V, typical ridge | 0.639 (0.624 to 0.657) | 0.695 (+1.8) | 0.672 (+1.0) | 0.702 (+2.0) | 0.691 (+1.7) | **0.722 (+2.6)** | **0.704 (+2.1)** | **0.728 (+2.8)** | **0.739 (+3.2)** |
| their grey / V, brightest tenth | 0.903 (0.883 to 0.918) | 0.911 (+0.3) | 0.904 (+0.0) | 0.921 (+0.6) | 0.918 (+0.5) | 0.924 (+0.7) | 0.925 (+0.8) | 0.932 (+1.0) | 0.925 (+0.7) |
| brightest tenth over typical | 1.406 (1.370 to 1.445) | 1.315 (-1.6) | 1.356 (-0.9) | 1.301 (-1.8) | 1.316 (-1.5) | **1.276 (-2.2)** | 1.309 (-1.6) | **1.277 (-2.2)** | **1.249 (-2.7)** |
| their height above the gap beside, in V: typical | 0.366 (0.358 to 0.383) | **0.416 (+2.3)** | 0.404 (+1.7) | 0.407 (+1.8) | **0.412 (+2.1)** | 0.410 (+2.0) | 0.401 (+1.6) | 0.382 (+0.7) | 0.394 (+1.3) |
| height: tallest tenth | 0.592 (0.572 to 0.611) | 0.615 (+0.7) | 0.601 (+0.3) | 0.593 (+0.0) | 0.602 (+0.3) | 0.578 (-0.4) | 0.567 (-0.8) | 0.543 (-1.5) | 0.553 (-1.2) |
| their grey in SDs above the mean: typical | 1.07 (1.01 to 1.12) | 1.13 (+0.6) | 1.10 (+0.3) | 1.20 (+1.1) | 1.15 (+0.7) | 1.05 (-0.2) | 0.98 (-0.7) | 1.03 (-0.3) | 1.01 (-0.4) |
| in SDs: brightest tenth | 2.24 (2.14 to 2.36) | 2.04 (-0.9) | 2.12 (-0.5) | 2.14 (-0.5) | 2.11 (-0.6) | 1.85 (-1.8) | 1.88 (-1.6) | 1.92 (-1.4) | 1.81 (-1.9) |
| share of their length as bright as a marked large vessel (1.61 SD) | 0.255 (0.227 to 0.288) | 0.268 (+0.2) | 0.277 (+0.3) | 0.310 (+0.9) | 0.286 (+0.5) | 0.207 (-0.8) | 0.193 (-1.0) | 0.226 (-0.5) | 0.174 (-1.3) |
| that length, mm/mm2 | 1.60 (1.40 to 1.79) | 1.98 (+1.3) | 2.06 (+1.5) | **2.26 (+2.2)** | 2.06 (+1.5) | 1.38 (-0.7) | 1.30 (-1.0) | 1.49 (-0.3) | 1.18 (-1.4) |
| avascular zone by the fixed rule, mm2 | 0.353 (0.283 to 0.436) | 0.312 (-0.3) | 0.336 (-0.1) | 0.334 (-0.1) | 0.282 (-0.5) | 0.243 (-0.8) | 0.268 (-0.6) | 0.260 (-0.7) | 0.236 (-0.8) |

The centre lines that the pictures themselves show (thin ridges and skeletons of wide vessels, in pieces of
about 80 um; `large2_measure.py`, the estimator of section 4.1), by how wide and how bright they look; in
brackets the length against the real pictures:

| centre lines that a picture shows, px of path per picture | REAL OCTA-500, training part | `r2_sprouts_loss_inner` | `r2_units_loss_inner` |
|---|---|---|---|
| all | 5635 | 6780 (1.20 x) | 7086 (1.26 x) |
| looking under 20 um wide | 1664 | 1300 (0.78 x) | 1254 (0.75 x) |
| 20 to 25 um | 1959 | 1988 (1.01 x) | 1999 (1.02 x) |
| 25 to 30 um | 1011 | 1574 (1.56 x) | 1592 (1.57 x) |
| 30 to 35 um | 498 | 998 (2.01 x) | 1089 (2.19 x) |
| 35 to 40 um | 247 | 461 (1.87 x) | 553 (2.24 x) |
| 40 to 50 um | 172 | 348 (2.02 x) | 430 (2.50 x) |
| 50 um and more | 84 | 111 (1.31 x) | 168 (1.99 x) |
| ridge under 1.0 SD above the mean | 2502 | 2914 (1.16 x) | 3134 (1.25 x) |
| 1.0 to 1.61 SD | 1434 | 1709 (1.19 x) | 1906 (1.33 x) |
| 1.61 SD and more (where the graders mark a large vessel) | 1699 | 2157 (1.27 x) | 2045 (1.20 x) |
| of those: looking under 30 um wide | 961 | 1046 (1.09 x) | 872 (0.91 x) |

### 6.2 The superficial slab against ROSE-1 superficial (25 training scans; numbers only)

| quantity | REAL: median (quartiles), n = 25 | units, loss | lobules, loss | sprouts, loss | fitted, loss | units, all | lobules, all | sprouts, all | fitted, all |
|---|---|---|---|---|---|---|---|---|---|
| median grey | 47 (43 to 49) | 37 (-1.7) | 40 (-1.2) | 46 (-0.2) | 46 (-0.2) | 52 (+0.8) | 55 (+1.3) | **65 (+3.0)** | **66 (+3.3)** |
| grey, 1st percentile | 0 (0 to 0) | 0 (n.v.) | 0 (n.v.) | 0 (n.v.) | **3 (n.v.)** | 0 (n.v.) | 0 (n.v.) | 2 (n.v.) | **3 (n.v.)** |
| 5th percentile | 6 (6 to 6) | 6 (+0.0) | 6 (+0.0) | 6 (+0.0) | 6 (+0.0) | 6 (+0.0) | 6 (+0.0) | 6 (+0.0) | 6 (+0.0) |
| 95th percentile | 167 (160 to 171) | 169 (+0.2) | 169 (+0.2) | 168 (+0.0) | 169 (+0.2) | 172 (+0.4) | 169 (+0.2) | 169 (+0.2) | 169 (+0.2) |
| 99th percentile | 210 (206 to 213) | 210 (+0.1) | 209 (-0.1) | 209 (-0.1) | 209 (-0.1) | 212 (+0.3) | 212 (+0.3) | 210 (+0.1) | 212 (+0.3) |
| share of pixels at 0 | 0.0181 (0.0165 to 0.0233) | 0.0126 (-1.1) | 0.0123 (-1.1) | 0.0103 (-1.5) | 0.0094 (-1.7) | 0.0124 (-1.1) | 0.0119 (-1.2) | 0.0100 (-1.6) | 0.0091 (-1.7) |
| share of pixels at 255 | 0.0002 (0.0002 to 0.0003) | **0.0010 (+35.3)** | **0.0010 (+35.8)** | **0.0010 (+35.3)** | **0.0010 (+33.8)** | **0.0010 (+37.5)** | **0.0010 (+37.5)** | **0.0010 (+36.0)** | **0.0010 (+36.0)** |
| grey levels used | 223 (215 to 233) | **84 (-10.9)** | **84 (-10.9)** | **84 (-10.9)** | **84 (-10.9)** | **84 (-10.9)** | **84 (-10.9)** | **84 (-10.9)** | **84 (-10.9)** |
| plateau V of the wide vessels, grey | 197 (196 to 201) | 197 (+0.0) | 197 (+0.0) | 197 (+0.0) | 197 (+0.0) | 197 (+0.0) | 197 (+0.0) | 200 (+0.7) | 200 (+0.7) |
| median grey / V | 0.240 (0.218 to 0.246) | 0.191 (-1.8) | 0.203 (-1.3) | 0.232 (-0.3) | 0.235 (-0.2) | 0.262 (+0.8) | 0.275 (+1.3) | **0.327 (+3.2)** | **0.332 (+3.3)** |
| V in SDs of the picture above its mean | 2.79 (2.65 to 2.97) | 2.63 (-0.5) | 2.69 (-0.3) | 2.72 (-0.2) | 2.68 (-0.4) | 2.44 (-1.2) | 2.45 (-1.1) | 2.50 (-1.0) | 2.47 (-1.1) |
| density by the fixed rule (above 0.35 V) | 0.328 (0.281 to 0.348) | 0.317 (-0.2) | 0.315 (-0.2) | 0.326 (-0.0) | 0.333 (+0.1) | 0.412 (+1.5) | 0.432 (+1.9) | **0.467 (+2.5)** | **0.477 (+2.7)** |
| skeleton of that mask, mm/mm2 | 14.1 (12.0 to 15.7) | 14.1 (+0.0) | 14.5 (+0.1) | 15.2 (+0.4) | 16.5 (+0.8) | **20.5 (+2.3)** | **22.5 (+3.0)** | **24.9 (+3.8)** | **27.0 (+4.6)** |
| thin ridges, mm/mm2 | 7.27 (6.64 to 7.87) | **9.57 (+2.7)** | **10.08 (+3.3)** | **9.48 (+2.6)** | **9.47 (+2.6)** | **9.81 (+3.0)** | **10.40 (+3.7)** | **9.61 (+2.8)** | **9.30 (+2.4)** |
| apparent width of a thin ridge, um | 20.9 (20.5 to 21.3) | 19.8 (-1.5) | **19.4 (-2.1)** | **19.3 (-2.3)** | **19.1 (-2.5)** | 20.2 (-0.9) | 19.9 (-1.3) | 19.8 (-1.5) | 19.8 (-1.6) |
| ridges that look 15 to 30 um wide: share of the ridge length | 0.94 (0.92 to 0.95) | 0.94 (+0.3) | 0.95 (+0.4) | 0.93 (-0.1) | 0.93 (-0.2) | 0.93 (-0.3) | 0.93 (-0.3) | 0.92 (-0.7) | 0.91 (-1.0) |
| their grey / V, typical ridge | 0.585 (0.546 to 0.604) | 0.604 (+0.4) | 0.529 (-1.3) | 0.572 (-0.3) | 0.561 (-0.5) | 0.598 (+0.3) | 0.576 (-0.2) | 0.583 (-0.0) | 0.599 (+0.3) |
| their grey / V, brightest tenth | 0.899 (0.879 to 0.936) | 0.886 (-0.3) | 0.872 (-0.6) | 0.877 (-0.5) | 0.882 (-0.4) | 0.884 (-0.4) | 0.870 (-0.7) | 0.883 (-0.4) | 0.874 (-0.6) |
| brightest tenth over typical | 1.545 (1.500 to 1.611) | 1.466 (-0.8) | 1.628 (+0.9) | 1.523 (-0.2) | 1.546 (+0.0) | 1.458 (-0.9) | 1.516 (-0.3) | 1.508 (-0.4) | 1.459 (-0.9) |
| their height above the gap beside, in V: typical | 0.423 (0.404 to 0.450) | 0.463 (+1.3) | 0.413 (-0.3) | 0.415 (-0.3) | 0.422 (-0.0) | 0.449 (+0.8) | 0.441 (+0.6) | 0.411 (-0.4) | 0.434 (+0.3) |
| height: tallest tenth | 0.733 (0.715 to 0.757) | 0.725 (-0.2) | 0.709 (-0.7) | 0.697 (-1.1) | 0.723 (-0.3) | 0.699 (-1.0) | 0.679 (-1.6) | **0.662 (-2.1)** | 0.699 (-1.0) |
| their grey in SDs above the mean: typical | 1.15 (1.08 to 1.22) | 1.16 (+0.1) | **0.91 (-2.3)** | 1.07 (-0.7) | 0.99 (-1.5) | 1.00 (-1.4) | **0.91 (-2.3)** | **0.91 (-2.3)** | 0.95 (-1.9) |
| in SDs: brightest tenth | 2.43 (2.35 to 2.61) | 2.19 (-0.9) | 2.20 (-0.9) | 2.26 (-0.6) | 2.21 (-0.8) | 2.03 (-1.5) | 1.98 (-1.7) | 2.05 (-1.4) | 1.99 (-1.6) |
| share of their length as bright as a marked large vessel (1.61 SD) | 0.290 (0.262 to 0.313) | 0.322 (+0.7) | 0.303 (+0.3) | 0.318 (+0.6) | 0.317 (+0.6) | 0.231 (-1.3) | 0.213 (-1.7) | 0.237 (-1.2) | 0.227 (-1.4) |
| that length, mm/mm2 | 1.96 (1.72 to 2.15) | **2.93 (+2.6)** | **2.87 (+2.5)** | **2.81 (+2.3)** | **2.78 (+2.2)** | 2.10 (+0.4) | 2.08 (+0.3) | 2.08 (+0.3) | 1.91 (-0.2) |
| avascular zone by the fixed rule, mm2 | 0.456 (0.371 to 0.562) | 0.460 (+0.0) | 0.383 (-0.5) | 0.357 (-0.6) | 0.291 (-1.1) | 0.256 (-1.3) | 0.275 (-1.2) | 0.270 (-1.2) | 0.238 (-1.4) |

### 6.3 The deep slab against ROSE-1 deep (the same 25 scans; V and zone of the superficial picture)

| quantity | REAL: median (quartiles), n = 25 | units, loss | lobules, loss | sprouts, loss | fitted, loss | units, all | lobules, all | sprouts, all | fitted, all |
|---|---|---|---|---|---|---|---|---|---|
| median grey | 56 (52 to 63) | 52 (-0.5) | 52 (-0.5) | 56 (+0.1) | 58 (+0.3) | 66 (+1.3) | 68 (+1.5) | **77 (+2.6)** | **82 (+3.2)** |
| grey, 1st percentile | 3 (3 to 3) | **6 (+3.1)** | **6 (+3.1)** | **6 (+3.1)** | **6 (+3.1)** | **6 (+3.1)** | **6 (+3.1)** | **9 (+6.2)** | **9 (+6.2)** |
| 5th percentile | 12 (10 to 12) | 12 (+0.0) | 12 (+0.0) | 15 (+1.7) | 15 (+1.7) | 15 (+1.7) | 15 (+1.7) | **16 (+2.5)** | **18 (+3.3)** |
| 95th percentile | 170 (162 to 175) | 151 (-1.2) | 144 (-1.7) | 151 (-1.2) | 149 (-1.4) | 166 (-0.3) | 166 (-0.3) | 166 (-0.3) | 174 (+0.2) |
| 99th percentile | 206 (199 to 209) | 190 (-1.4) | **181 (-2.2)** | 190 (-1.4) | 188 (-1.5) | 203 (-0.3) | 200 (-0.5) | 203 (-0.3) | 209 (+0.3) |
| share of pixels at 0 | 0.0074 (0.0069 to 0.0080) | **0.0011 (-3.0)** | **0.0010 (-3.0)** | **0.0009 (-3.1)** | **0.0007 (-3.1)** | **0.0010 (-3.0)** | **0.0009 (-3.0)** | **0.0008 (-3.1)** | **0.0007 (-3.2)** |
| share of pixels at 255 | 0.0002 (0.0002 to 0.0003) | **0.0005 (+6.3)** | 0.0003 (+1.1) | **0.0006 (+8.3)** | **0.0005 (+5.5)** | **0.0009 (+15.4)** | **0.0007 (+9.6)** | **0.0009 (+15.9)** | **0.0012 (+21.7)** |
| grey levels used | 252 (238 to 255) | **84 (-8.1)** | **84 (-8.1)** | **84 (-8.1)** | **84 (-8.1)** | **84 (-8.1)** | **84 (-8.1)** | **84 (-8.1)** | **84 (-8.1)** |
| plateau V of the wide vessels, grey | 197 (196 to 201) | 197 (+0.0) | 197 (+0.0) | 197 (+0.0) | 197 (+0.0) | 197 (+0.0) | 197 (+0.0) | 200 (+0.7) | 200 (+0.7) |
| median grey / V | 0.279 (0.264 to 0.313) | 0.268 (-0.3) | 0.268 (-0.3) | 0.287 (+0.2) | 0.294 (+0.4) | 0.338 (+1.5) | 0.351 (+1.8) | **0.387 (+2.7)** | **0.411 (+3.4)** |
| V in SDs of the picture above its mean | 2.60 (2.41 to 2.74) | 2.95 (+0.8) | 3.14 (+1.3) | 3.00 (+0.9) | 2.99 (+0.9) | 2.41 (-0.4) | 2.41 (-0.4) | 2.40 (-0.5) | 2.25 (-0.8) |
| density by the fixed rule (above 0.35 V) | 0.420 (0.387 to 0.461) | 0.383 (-0.5) | 0.393 (-0.3) | 0.422 (+0.0) | 0.439 (+0.2) | 0.510 (+1.1) | 0.529 (+1.4) | 0.567 (+1.8) | **0.591 (+2.2)** |
| skeleton of that mask, mm/mm2 | 22.0 (19.2 to 23.1) | 19.8 (-0.5) | 21.1 (-0.2) | 22.8 (+0.2) | 23.3 (+0.3) | 26.0 (+1.0) | 27.3 (+1.3) | 29.7 (+1.8) | **30.3 (+2.0)** |
| thin ridges, mm/mm2 | 5.60 (5.19 to 5.83) | **8.20 (+4.3)** | **8.54 (+4.9)** | **8.45 (+4.8)** | **8.52 (+4.9)** | **8.23 (+4.4)** | **8.55 (+4.9)** | **8.22 (+4.4)** | **8.26 (+4.4)** |
| apparent width of a thin ridge, um | 19.9 (19.7 to 20.3) | 19.3 (-1.1) | 19.1 (-1.3) | 19.0 (-1.4) | 19.3 (-1.0) | 19.9 (+0.1) | 19.9 (+0.1) | 20.0 (+0.2) | 20.6 (+1.4) |
| ridges that look 15 to 30 um wide: share of the ridge length | 0.95 (0.94 to 0.96) | 0.95 (n.v.) | 0.96 (n.v.) | 0.96 (n.v.) | 0.96 (n.v.) | 0.94 (n.v.) | 0.94 (n.v.) | 0.94 (n.v.) | 0.95 (n.v.) |
| their grey / V, typical ridge | 0.686 (0.661 to 0.723) | 0.636 (-0.8) | 0.616 (-1.1) | 0.619 (-1.1) | 0.628 (-0.9) | 0.697 (+0.2) | 0.702 (+0.3) | 0.695 (+0.1) | 0.724 (+0.6) |
| their grey / V, brightest tenth | 0.859 (0.840 to 0.899) | 0.806 (-1.1) | **0.756 (-2.1)** | 0.800 (-1.2) | 0.798 (-1.3) | 0.839 (-0.4) | 0.812 (-1.0) | 0.834 (-0.5) | 0.858 (-0.0) |
| brightest tenth over typical | 1.245 (1.220 to 1.286) | 1.270 (+0.4) | 1.231 (-0.2) | 1.302 (+0.9) | 1.274 (+0.5) | 1.217 (-0.5) | 1.160 (-1.4) | 1.198 (-0.8) | 1.179 (-1.1) |
| their height above the gap beside, in V: typical | 0.482 (0.461 to 0.507) | 0.432 (-1.0) | 0.416 (-1.4) | 0.407 (-1.6) | 0.416 (-1.4) | 0.465 (-0.4) | 0.463 (-0.4) | 0.440 (-0.9) | 0.468 (-0.3) |
| height: tallest tenth | 0.649 (0.630 to 0.667) | **0.573 (-2.1)** | **0.540 (-3.0)** | **0.562 (-2.4)** | **0.570 (-2.2)** | 0.586 (-1.7) | **0.573 (-2.1)** | **0.560 (-2.5)** | 0.592 (-1.6) |
| their grey in SDs above the mean: typical | 1.33 (1.32 to 1.40) | 1.34 (+0.2) | 1.35 (+0.4) | 1.25 (-1.2) | 1.29 (-0.6) | 1.20 (-2.0) | 1.22 (-1.6) | **1.14 (-2.8)** | **1.15 (-2.6)** |
| in SDs: brightest tenth | 2.02 (1.95 to 2.20) | 2.09 (+0.3) | 2.02 (-0.0) | 2.11 (+0.4) | 2.07 (+0.2) | 1.79 (-1.2) | 1.67 (-1.9) | 1.73 (-1.6) | 1.67 (-1.9) |
| share of their length as bright as a marked large vessel (1.61 SD) | 0.305 (0.266 to 0.334) | 0.327 (+0.4) | 0.292 (-0.2) | 0.279 (-0.5) | 0.280 (-0.5) | **0.183 (-2.2)** | **0.132 (-3.1)** | **0.140 (-2.9)** | **0.123 (-3.2)** |
| that length, mm/mm2 | 1.60 (1.44 to 1.69) | **2.52 (+3.2)** | **2.42 (+2.9)** | **2.26 (+2.3)** | **2.25 (+2.3)** | 1.42 (-0.6) | 1.05 (-1.9) | 1.08 (-1.8) | **0.95 (-2.3)** |
| avascular zone by the fixed rule, mm2 | 0.271 (0.238 to 0.396) | 0.358 (+0.5) | 0.452 (+1.1) | 0.506 (+1.4) | 0.423 (+0.9) | 0.334 (+0.4) | 0.412 (+0.8) | 0.471 (+1.2) | 0.403 (+0.8) |

### 6.4 Regions of the superficial slab against Giarratano's regions 1 to 21

All regions (five per simulated picture: one on the zone, four beside it; real: 4 on the zone, 17 beside):

| quantity | REAL: median (quartiles), n = 21 | units, loss | lobules, loss | sprouts, loss | fitted, loss | units, all | lobules, all | sprouts, all | fitted, all |
|---|---|---|---|---|---|---|---|---|---|
| median grey | 64 (61 to 66) | **37 (-2.3)** | **37 (-2.3)** | 44 (-1.7) | 44 (-1.7) | 49 (-1.3) | 49 (-1.3) | 63 (-0.1) | 61 (-0.3) |
| grey, 1st percentile | 3 (0 to 3) | 3 (+0.0) | 3 (+0.0) | 3 (+0.0) | 3 (+0.0) | 3 (+0.0) | 3 (+0.0) | 3 (+0.0) | 3 (+0.0) |
| 5th percentile | 10 (9 to 11) | 6 (-1.8) | 6 (-1.8) | 9 (-0.5) | 6 (-1.8) | 6 (-1.8) | 6 (-1.8) | 9 (-0.5) | 9 (-0.5) |
| 95th percentile | 172 (166 to 179) | 162 (-0.8) | 160 (-0.9) | 157 (-1.1) | 157 (-1.1) | 163 (-0.7) | 160 (-0.9) | 160 (-0.9) | 162 (-0.8) |
| 99th percentile | 212 (206 to 214) | 203 (-0.8) | 200 (-1.0) | 200 (-1.0) | 200 (-1.0) | 203 (-0.8) | 200 (-1.0) | 200 (-1.0) | 202 (-0.9) |
| share of pixels at 0 | 0.0088 (0.0083 to 0.0101) | **0.0039 (-2.1)** | **0.0033 (-2.4)** | **0.0016 (-3.1)** | **0.0018 (-3.0)** | **0.0035 (-2.3)** | **0.0031 (-2.5)** | **0.0014 (-3.2)** | **0.0017 (-3.1)** |
| grey levels used | 179 (165 to 191) | **82 (-5.0)** | **82 (-5.0)** | **82 (-5.0)** | **82 (-5.0)** | **82 (-5.0)** | **82 (-5.0)** | **82 (-5.0)** | **82 (-5.0)** |
| plateau V of the wide vessels, grey | 194 (187 to 198) | 185 (-0.5) | 184 (-0.6) | 185 (-0.6) | 185 (-0.6) | 186 (-0.5) | 185 (-0.5) | 185 (-0.5) | 186 (-0.5) |
| median grey / V | 0.328 (0.319 to 0.335) | **0.193 (-2.9)** | **0.197 (-2.8)** | 0.237 (-2.0) | **0.234 (-2.0)** | 0.255 (-1.6) | 0.265 (-1.4) | 0.337 (+0.2) | 0.323 (-0.1) |
| density by the fixed rule (above 0.35 V) | 0.482 (0.447 to 0.488) | **0.319 (-2.3)** | **0.319 (-2.3)** | **0.334 (-2.1)** | 0.345 (-2.0) | 0.412 (-1.0) | 0.429 (-0.8) | 0.484 (+0.0) | 0.483 (+0.0) |
| skeleton of that mask, mm/mm2 | 22.4 (20.0 to 22.8) | **14.5 (-2.3)** | **14.6 (-2.3)** | 15.6 (-2.0) | 17.3 (-1.5) | 20.5 (-0.5) | 22.1 (-0.1) | 25.6 (+1.0) | 27.3 (+1.4) |
| thin ridges, mm/mm2 | 7.50 (6.97 to 7.71) | 9.52 (+1.8) | **10.03 (+2.3)** | 9.28 (+1.6) | 9.36 (+1.7) | 9.63 (+1.9) | **10.19 (+2.5)** | 9.58 (+1.9) | 9.14 (+1.5) |
| apparent width of a thin ridge, um | 21.1 (20.9 to 21.8) | 19.8 (-1.3) | 19.5 (-1.7) | 19.2 (-2.0) | **19.0 (-2.2)** | 20.1 (-1.0) | 19.7 (-1.4) | 19.5 (-1.6) | 19.4 (-1.8) |
| ridges that look 15 to 30 um wide: share of the ridge length | 0.96 (0.92 to 0.99) | 0.94 (-0.5) | 0.94 (-0.4) | 0.92 (-0.8) | 0.93 (-0.6) | 0.93 (-0.7) | 0.93 (-0.6) | 0.92 (-0.9) | 0.91 (-0.9) |
| their grey / V, typical ridge | 0.692 (0.664 to 0.731) | 0.624 (-1.2) | **0.575 (-2.0)** | 0.620 (-1.2) | 0.611 (-1.4) | 0.640 (-0.9) | 0.618 (-1.3) | 0.631 (-1.0) | 0.646 (-0.8) |
| their grey / V, brightest tenth | 0.999 (0.959 to 1.031) | 0.906 (-1.5) | 0.908 (-1.5) | 0.921 (-1.3) | 0.913 (-1.4) | 0.899 (-1.7) | 0.913 (-1.4) | 0.917 (-1.4) | 0.914 (-1.4) |
| brightest tenth over typical | 1.448 (1.296 to 1.483) | 1.435 (-0.1) | 1.564 (+1.0) | 1.461 (+0.1) | 1.485 (+0.3) | 1.399 (-0.4) | 1.474 (+0.2) | 1.447 (-0.0) | 1.411 (-0.3) |
| their height above the gap beside, in V: typical | 0.489 (0.465 to 0.533) | 0.493 (+0.1) | 0.467 (-0.4) | 0.462 (-0.5) | 0.471 (-0.3) | 0.489 (+0.0) | 0.482 (-0.1) | 0.460 (-0.5) | 0.482 (-0.1) |
| height: tallest tenth | 0.752 (0.721 to 0.790) | 0.744 (-0.1) | 0.747 (-0.1) | 0.732 (-0.3) | 0.758 (+0.1) | 0.726 (-0.4) | 0.720 (-0.5) | 0.696 (-1.0) | 0.738 (-0.2) |
| their grey in SDs above the mean: typical | 1.22 (1.12 to 1.30) | 1.34 (+0.4) | 1.14 (-0.3) | 1.26 (+0.1) | 1.20 (-0.1) | 1.16 (-0.2) | 1.04 (-0.6) | 1.04 (-0.7) | 1.06 (-0.6) |
| in SDs: brightest tenth | 2.39 (2.18 to 2.48) | 2.29 (-0.4) | 2.35 (-0.2) | 2.37 (-0.1) | 2.30 (-0.4) | 2.05 (-1.5) | 2.11 (-1.2) | 2.12 (-1.2) | 2.02 (-1.6) |
| share of their length as bright as a marked large vessel (1.61 SD) | 0.305 (0.275 to 0.375) | 0.375 (+0.5) | 0.369 (+0.5) | 0.380 (+0.6) | 0.353 (+0.4) | 0.281 (-0.2) | 0.260 (-0.3) | 0.264 (-0.3) | 0.255 (-0.4) |

Regions beside the zone only:

| quantity | REAL: median (quartiles), n = 17 | units, loss | lobules, loss | sprouts, loss | fitted, loss | units, all | lobules, all | sprouts, all | fitted, all |
|---|---|---|---|---|---|---|---|---|---|
| median grey | 64 (64 to 66) | **37 (-9.6)** | **37 (-9.6)** | **46 (-6.4)** | **46 (-6.4)** | **52 (-4.3)** | **52 (-4.3)** | 65 (+0.4) | 65 (+0.4) |
| grey, 1st percentile | 3 (3 to 3) | 3 (+0.0) | 3 (+0.0) | 3 (+0.0) | 3 (+0.0) | 3 (+0.0) | 3 (+0.0) | 3 (+0.0) | 3 (+0.0) |
| 5th percentile | 10 (10 to 11) | **6 (-4.1)** | **6 (-4.1)** | 9 (-1.0) | 9 (-1.0) | **6 (-4.1)** | **6 (-4.1)** | 9 (-1.0) | 9 (-1.0) |
| 95th percentile | 176 (171 to 179) | 166 (-1.5) | 163 (-1.9) | **160 (-2.4)** | 163 (-1.9) | 166 (-1.5) | 166 (-1.5) | 163 (-1.9) | 166 (-1.5) |
| 99th percentile | 213 (210 to 214) | 206 (-1.2) | 206 (-1.2) | 203 (-1.7) | 203 (-1.7) | 206 (-1.2) | 206 (-1.2) | 206 (-1.2) | 206 (-1.2) |
| share of pixels at 0 | 0.0087 (0.0078 to 0.0088) | **0.0031 (-6.3)** | **0.0031 (-6.3)** | **0.0014 (-8.2)** | **0.0016 (-8.0)** | **0.0030 (-6.4)** | **0.0028 (-6.7)** | **0.0012 (-8.4)** | **0.0013 (-8.3)** |
| grey levels used | 180 (167 to 191) | **83 (-5.6)** | **83 (-5.6)** | **83 (-5.6)** | **83 (-5.6)** | **83 (-5.6)** | **83 (-5.6)** | **83 (-5.6)** | **83 (-5.6)** |
| plateau V of the wide vessels, grey | 195 (192 to 200) | 191 (-0.6) | 190 (-0.7) | 189 (-0.8) | 189 (-0.9) | 192 (-0.5) | 190 (-0.8) | 190 (-0.7) | 189 (-0.8) |
| median grey / V | 0.330 (0.326 to 0.340) | **0.204 (-11.7)** | **0.205 (-11.6)** | **0.245 (-7.9)** | **0.244 (-8.0)** | **0.269 (-5.7)** | **0.274 (-5.2)** | 0.344 (+1.3) | 0.336 (+0.6) |
| density by the fixed rule (above 0.35 V) | 0.486 (0.477 to 0.492) | **0.327 (-8.4)** | **0.329 (-8.3)** | **0.345 (-7.5)** | **0.350 (-7.2)** | **0.424 (-3.3)** | **0.441 (-2.4)** | 0.497 (+0.6) | 0.496 (+0.6) |
| skeleton of that mask, mm/mm2 | 22.5 (21.7 to 23.1) | **15.1 (-6.3)** | **15.1 (-6.3)** | **16.5 (-5.0)** | **17.4 (-4.3)** | 21.1 (-1.2) | 22.9 (+0.4) | **26.6 (+3.5)** | **28.3 (+4.9)** |
| thin ridges, mm/mm2 | 7.63 (7.35 to 7.93) | **9.66 (+3.8)** | **10.16 (+4.7)** | **9.53 (+3.6)** | **9.66 (+3.8)** | **9.80 (+4.0)** | **10.47 (+5.3)** | **9.80 (+4.1)** | **9.35 (+3.2)** |
| apparent width of a thin ridge, um | 21.4 (21.0 to 22.1) | **20.0 (-2.4)** | **19.7 (-3.0)** | **19.3 (-3.7)** | **19.2 (-3.8)** | 20.3 (-1.9) | **19.9 (-2.7)** | **19.7 (-2.9)** | **19.7 (-2.9)** |
| ridges that look 15 to 30 um wide: share of the ridge length | 0.95 (0.92 to 0.99) | 0.92 (-0.5) | 0.91 (-0.7) | 0.91 (-0.8) | 0.90 (-0.9) | 0.90 (-1.1) | 0.92 (-0.6) | 0.91 (-0.8) | 0.90 (-1.0) |
| their grey / V, typical ridge | 0.685 (0.663 to 0.713) | 0.641 (-1.3) | **0.579 (-3.2)** | 0.630 (-1.7) | 0.622 (-1.9) | 0.638 (-1.4) | **0.608 (-2.3)** | 0.631 (-1.6) | 0.646 (-1.2) |
| their grey / V, brightest tenth | 1.000 (0.961 to 1.031) | 0.911 (-1.6) | 0.913 (-1.5) | 0.925 (-1.3) | 0.917 (-1.5) | 0.901 (-1.7) | 0.915 (-1.5) | 0.928 (-1.2) | 0.919 (-1.4) |
| brightest tenth over typical | 1.453 (1.414 to 1.485) | 1.422 (-0.4) | 1.571 (+1.4) | 1.448 (-0.1) | 1.487 (+0.4) | 1.403 (-0.6) | 1.502 (+0.6) | 1.467 (+0.2) | 1.430 (-0.3) |
| their height above the gap beside, in V: typical | 0.483 (0.461 to 0.495) | 0.497 (+0.5) | 0.462 (-0.7) | 0.463 (-0.7) | 0.477 (-0.2) | 0.483 (-0.0) | 0.465 (-0.6) | 0.453 (-1.0) | 0.476 (-0.2) |
| height: tallest tenth | 0.752 (0.721 to 0.790) | 0.753 (+0.0) | 0.747 (-0.1) | 0.733 (-0.3) | 0.759 (+0.1) | 0.726 (-0.4) | 0.718 (-0.5) | 0.697 (-0.9) | 0.741 (-0.2) |
| their grey in SDs above the mean: typical | 1.19 (1.10 to 1.26) | 1.27 (+0.7) | 1.07 (-1.0) | 1.22 (+0.3) | 1.16 (-0.3) | 1.09 (-0.9) | 0.97 (-1.9) | 1.00 (-1.7) | 1.01 (-1.5) |
| in SDs: brightest tenth | 2.42 (2.31 to 2.48) | 2.25 (-0.8) | 2.31 (-0.5) | 2.34 (-0.3) | 2.30 (-0.5) | 2.01 (-1.9) | 2.09 (-1.5) | 2.12 (-1.4) | 2.04 (-1.7) |
| share of their length as bright as a marked large vessel (1.61 SD) | 0.300 (0.258 to 0.334) | 0.356 (+0.9) | 0.358 (+0.9) | 0.380 (+1.3) | 0.356 (+0.9) | 0.269 (-0.5) | 0.254 (-0.7) | 0.262 (-0.6) | 0.259 (-0.6) |

### 6.5 Said plainly

Read with section 7, point 6 in mind: the renderer's AngioVue numbers were fitted on ROSE-1, so 6.2 and 6.3
show whether that fit holds for designs it was not made with, and only 6.1 and 6.4 compare with pictures that
the renderer was not fitted to.

- **Which form stands for which real pictures.** The two real AngioVue sets differ by half in fullness:
  Giarratano's regions have a density of 0.48 and a skeleton of 22.4 mm/mm2, the ROSE-1
  superficial scans 0.33 and 14.1. No one form can stand for both.
  - The form "loss" stands where ROSE-1 stands, in every design: superficial density 0.32 to 0.33,
    skeleton 14.1 to 16.5 mm/mm2, median grey 37 to 46 against 47 (units and lobules the darker:
    37 to 40); deep density 0.38 to 0.44 against 0.42, skeleton 19.8 to 23.3 against
    22.0 mm/mm2, median grey 52 to 58 against 56. None of these is flagged.
  - The form "loss" is **far too sparse and dark for Giarratano's regions**, in every design: density
    0.32 to 0.34, skeleton 14.5 to 17.3 mm/mm2, median grey 37 to 44 against 64. Beside the zone,
    where the real regions hardly differ from one another, every one of the three is flagged in every design
    (second table of 6.4).
  - The form "all" is the nearer one for Giarratano: density 0.41 to 0.48, skeleton 20.5 to 27.3 mm/mm2,
    median grey 49 to 63; over all 21 regions no design is flagged in these three. Beside the zone the
    designs part. Units and lobules have the real skeleton (21.1 to 22.9 against 22.5 mm/mm2) and
    stay darker and sparser (median grey 52 against 64, density 0.42 to 0.44 against
    0.49); sprouts and fitted have the real grey and density (65; 0.50) and
    too much skeleton (26.6 to 28.3 mm/mm2).
  - The form "all" is **too full for ROSE-1**, in every design: superficial skeleton 20.5 to 27.0 against
    14.1 mm/mm2; sprouts and fitted are also too bright (median grey 65 to 66 against 47
    superficial, 77 to 82 against 56 deep).
  - So the nearer pictures for `giarratano` are in the sets `_all_svc`, for `rose1_svc` and `rose1_dvc` in the
    sets `_loss_svc` and `_loss_dvc`.
- **The slab of both against OCTA-500.** The form "loss" is near in the body of the picture in every design:
  median grey 80 to 83 against 90, density 0.56 to 0.61 against 0.57, skeleton
  24.6 to 28.4 against 27.2 mm/mm2. The form "all" is brighter and fuller (98 to 108;
  0.69 to 0.78; 29.7 to 32.3); its median grey against the plateau is flagged in every design
  (0.47 to 0.51 against 0.37). **Far in both forms:** the top of the grey scale (the makers of
  OCTA-500 stretched every picture until 1 % of its pixels are at 255; the renderer shows AngioVue's display:
  95th percentile 181 to 184 against 200, plateau 209 against 238; a network is given a
  picture standardised by its mean and SD, which undoes a stretch but not the clipping); and the thin ridges,
  which look 21.8 to 22.2 um wide in "loss" and 23.1 to 23.5 in "all" against 20.4, and of which
  "loss" has more (7.9 to 8.3 against 6.6 mm/mm2). One-sided in every design, flagged only in
  "all" of fitted: the wide vessels stand less far above the rest (the plateau lies 2.39 to 2.50 SDs above
  the mean of a "loss" picture, 2.12 to 2.22 of an "all" picture, 2.69 of a real one).
- **Every slab and form:** 84 grey levels, where real pictures use 134 (OCTA-500) to
  252 (ROSE-1 deep); and more length of thin ridges than the real pictures hold, flagged in every
  superficial and deep set (superficial 9.5 to 10.1 against 7.3, deep 8.2 to 8.5 against
  5.6 mm/mm2 in "loss"; the same in "all").
- **How vessels that look 15 to 30 um wide stand out.** Nearly every thin ridge looks that wide, on both sides,
  so the class is the capillary bed and the twigs together. A typical one is about as bright against the
  plateau as a real one in the superficial slab (0.53 to 0.60 against 0.58), a little dimmer in the deep
  slab of "loss" (0.62 to 0.64 against 0.69), brighter in the slab of both (0.67 to 0.70 in "loss",
  0.70 to 0.74 in "all" against 0.64; flagged in "all") and dimmer in Giarratano's regions
  (0.58 to 0.62 and 0.62 to 0.65 against 0.69). The brightest tenth stands about as far above the typical
  one as in real pictures in the superficial slab (1.47 to 1.63 against 1.55 times) and less far in the
  slab of both (1.30 to 1.36 against 1.41). **What is far is how much of them stands out in "loss":**
  the length of such ridges that are as bright as a vessel the graders mark as large is 2.8 to 2.9 mm/mm2
  in the superficial slab against 2.0 and 2.3 to 2.5 against 1.6 in the deep slab (flagged in every
  design), and 2.0 to 2.3 against 1.6 in the slab of both (flagged in sprouts). In the form "all"
  the brighter bed raises the mean and SD of a picture and the same ridges stand out less (1.9 to 2.1,
  0.9 to 1.4, 1.2 to 1.5); in the deep slab then too few of them do (share 0.12 to 0.18 against
  0.31, flagged in every design). The table of centre lines in 6.1 says the same of the slab of both in
  another way: the inner pictures of sprouts and units (form loss) show 1.20 to 1.26 times the length of centre lines of the OCTA-500 training pictures, 1.75 to 1.90 times the length that looks 25 to 50 um wide, and 1.20 to 1.27 times the length that is as bright as the vessels the graders mark (section 6.1).
- **The avascular zone** by the fixed rule: superficial 0.29 to 0.46 mm2 in "loss" and 0.24 to 0.27 in "all"
  against 0.46; slab of both 0.28 to 0.34 and 0.24 to 0.27 against 0.35; deep
  0.36 to 0.51 and 0.33 to 0.47 against 0.27. No set is flagged (real zones differ widely). The loss
  dims the capillaries at the edge of the zone and the rule then finds a larger zone, as the renderer's maker
  noted.
- **Between the designs.** The four share the eyes and the drawn trees, and in most quantities they lie nearer
  to one another than any of them to the real pictures. Where they part, sprouts and fitted are the fuller and
  brighter pair (superficial "all": median grey 65 to 66 against 52 to 55, skeleton
  24.9 to 27.0 against 20.5 to 22.5 mm/mm2).

Every flag, by set:

- `r2_fitted_all_svc` against Giarratano regions 1 to 21: grey levels used 82 against 179 (-5.0 SD); share of pixels at 0 0.00169 against 0.00882 (-3.1 SD)
- `r2_fitted_loss_svc` against Giarratano regions 1 to 21: grey levels used 82 against 179 (-5.0 SD); share of pixels at 0 0.00181 against 0.00882 (-3.0 SD); apparent width of a thin ridge, um 19 against 21.1 (-2.2 SD); median grey / V 0.234 against 0.328 (-2.0 SD)
- `r2_lobules_all_svc` against Giarratano regions 1 to 21: grey levels used 82 against 179 (-5.0 SD); share of pixels at 0 0.00314 against 0.00882 (-2.5 SD); thin ridges, mm/mm2 10.2 against 7.5 (+2.5 SD)
- `r2_lobules_loss_svc` against Giarratano regions 1 to 21: grey levels used 82.5 against 179 (-5.0 SD); median grey / V 0.197 against 0.328 (-2.8 SD); share of pixels at 0 0.00332 against 0.00882 (-2.4 SD); density by the fixed rule (above 0.35 V) 0.319 against 0.482 (-2.3 SD); thin ridges, mm/mm2 10 against 7.5 (+2.3 SD); median grey 37 against 64 (-2.3 SD); skeleton of that mask, mm/mm2 14.6 against 22.4 (-2.3 SD); their grey / V, typical ridge 0.575 against 0.692 (-2.0 SD)
- `r2_sprouts_all_svc` against Giarratano regions 1 to 21: grey levels used 82 against 179 (-5.0 SD); share of pixels at 0 0.00145 against 0.00882 (-3.2 SD)
- `r2_sprouts_loss_svc` against Giarratano regions 1 to 21: grey levels used 82 against 179 (-5.0 SD); share of pixels at 0 0.00157 against 0.00882 (-3.1 SD); density by the fixed rule (above 0.35 V) 0.334 against 0.482 (-2.1 SD)
- `r2_units_all_svc` against Giarratano regions 1 to 21: grey levels used 82 against 179 (-5.0 SD); share of pixels at 0 0.0035 against 0.00882 (-2.3 SD)
- `r2_units_loss_svc` against Giarratano regions 1 to 21: grey levels used 82 against 179 (-5.0 SD); median grey / V 0.193 against 0.328 (-2.9 SD); density by the fixed rule (above 0.35 V) 0.319 against 0.482 (-2.3 SD); skeleton of that mask, mm/mm2 14.5 against 22.4 (-2.3 SD); median grey 37 against 64 (-2.3 SD); share of pixels at 0 0.00386 against 0.00882 (-2.1 SD)
- `r2_fitted_all_svc` against Giarratano regions 1 to 21 beside the zone: share of pixels at 0 0.00133 against 0.00869 (-8.3 SD); grey levels used 83 against 180 (-5.6 SD); skeleton of that mask, mm/mm2 28.3 against 22.5 (+4.9 SD); thin ridges, mm/mm2 9.35 against 7.63 (+3.2 SD); apparent width of a thin ridge, um 19.7 against 21.4 (-2.9 SD)
- `r2_fitted_loss_svc` against Giarratano regions 1 to 21 beside the zone: median grey / V 0.244 against 0.33 (-8.0 SD); share of pixels at 0 0.00163 against 0.00869 (-8.0 SD); density by the fixed rule (above 0.35 V) 0.35 against 0.486 (-7.2 SD); median grey 46 against 64 (-6.4 SD); grey levels used 83 against 180 (-5.6 SD); skeleton of that mask, mm/mm2 17.4 against 22.5 (-4.3 SD); thin ridges, mm/mm2 9.66 against 7.63 (+3.8 SD); apparent width of a thin ridge, um 19.2 against 21.4 (-3.8 SD)
- `r2_lobules_all_svc` against Giarratano regions 1 to 21 beside the zone: share of pixels at 0 0.00278 against 0.00869 (-6.7 SD); grey levels used 83 against 180 (-5.6 SD); thin ridges, mm/mm2 10.5 against 7.63 (+5.3 SD); median grey / V 0.274 against 0.33 (-5.2 SD); median grey 52 against 64 (-4.3 SD); 5th percentile 6 against 10 (-4.1 SD); apparent width of a thin ridge, um 19.9 against 21.4 (-2.7 SD); density by the fixed rule (above 0.35 V) 0.441 against 0.486 (-2.4 SD); their grey / V, typical ridge 0.608 against 0.685 (-2.3 SD)
- `r2_lobules_loss_svc` against Giarratano regions 1 to 21 beside the zone: median grey / V 0.205 against 0.33 (-11.6 SD); median grey 37 against 64 (-9.6 SD); density by the fixed rule (above 0.35 V) 0.329 against 0.486 (-8.3 SD); share of pixels at 0 0.00308 against 0.00869 (-6.3 SD); skeleton of that mask, mm/mm2 15.1 against 22.5 (-6.3 SD); grey levels used 83 against 180 (-5.6 SD); thin ridges, mm/mm2 10.2 against 7.63 (+4.7 SD); 5th percentile 6 against 10 (-4.1 SD); their grey / V, typical ridge 0.579 against 0.685 (-3.2 SD); apparent width of a thin ridge, um 19.7 against 21.4 (-3.0 SD)
- `r2_sprouts_all_svc` against Giarratano regions 1 to 21 beside the zone: share of pixels at 0 0.00121 against 0.00869 (-8.4 SD); grey levels used 83 against 180 (-5.6 SD); thin ridges, mm/mm2 9.8 against 7.63 (+4.1 SD); skeleton of that mask, mm/mm2 26.6 against 22.5 (+3.5 SD); apparent width of a thin ridge, um 19.7 against 21.4 (-2.9 SD)
- `r2_sprouts_loss_svc` against Giarratano regions 1 to 21 beside the zone: share of pixels at 0 0.00139 against 0.00869 (-8.2 SD); median grey / V 0.245 against 0.33 (-7.9 SD); density by the fixed rule (above 0.35 V) 0.345 against 0.486 (-7.5 SD); median grey 46 against 64 (-6.4 SD); grey levels used 83 against 180 (-5.6 SD); skeleton of that mask, mm/mm2 16.5 against 22.5 (-5.0 SD); apparent width of a thin ridge, um 19.3 against 21.4 (-3.7 SD); thin ridges, mm/mm2 9.53 against 7.63 (+3.6 SD); 95th percentile 160 against 176 (-2.4 SD)
- `r2_units_all_svc` against Giarratano regions 1 to 21 beside the zone: share of pixels at 0 0.00302 against 0.00869 (-6.4 SD); median grey / V 0.269 against 0.33 (-5.7 SD); grey levels used 83 against 180 (-5.6 SD); median grey 52 against 64 (-4.3 SD); 5th percentile 6 against 10 (-4.1 SD); thin ridges, mm/mm2 9.8 against 7.63 (+4.0 SD); density by the fixed rule (above 0.35 V) 0.424 against 0.486 (-3.3 SD)
- `r2_units_loss_svc` against Giarratano regions 1 to 21 beside the zone: median grey / V 0.204 against 0.33 (-11.7 SD); median grey 37 against 64 (-9.6 SD); density by the fixed rule (above 0.35 V) 0.327 against 0.486 (-8.4 SD); share of pixels at 0 0.00308 against 0.00869 (-6.3 SD); skeleton of that mask, mm/mm2 15.1 against 22.5 (-6.3 SD); grey levels used 83 against 180 (-5.6 SD); 5th percentile 6 against 10 (-4.1 SD); thin ridges, mm/mm2 9.66 against 7.63 (+3.8 SD); apparent width of a thin ridge, um 20 against 21.4 (-2.4 SD)
- `r2_fitted_all_inner` against OCTA-500 training part: 99th percentile 227 against 255 (n.v.); share of pixels at 255 0.00247 against 0.0104 (-35.3 SD); apparent width of a thin ridge, um 23.5 against 20.4 (+6.4 SD); plateau V of the wide vessels, grey 212 against 238 (-4.0 SD); their grey / V, typical ridge 0.739 against 0.639 (+3.2 SD); ridges that look 15 to 30 um wide: share of the ridge length 0.871 against 0.932 (-3.0 SD); median grey / V 0.513 against 0.373 (+2.9 SD); grey levels used 84 against 134 (-2.7 SD); brightest tenth over typical 1.25 against 1.41 (-2.7 SD); density by the fixed rule (above 0.35 V) 0.776 against 0.57 (+2.2 SD); V in SDs of the picture above its mean 2.12 against 2.69 (-2.1 SD)
- `r2_fitted_loss_inner` against OCTA-500 training part: 99th percentile 224 against 255 (n.v.); share of pixels at 255 0.00212 against 0.0104 (-36.9 SD); plateau V of the wide vessels, grey 209 against 238 (-4.5 SD); apparent width of a thin ridge, um 22 against 20.4 (+3.4 SD); 95th percentile 182 against 200 (-3.0 SD); grey levels used 84 against 134 (-2.7 SD); their height above the gap beside, in V: typical 0.412 against 0.366 (+2.1 SD); thin ridges, mm/mm2 7.91 against 6.65 (+2.1 SD)
- `r2_lobules_all_inner` against OCTA-500 training part: 99th percentile 224 against 255 (n.v.); share of pixels at 255 0.00233 against 0.0104 (-36.0 SD); apparent width of a thin ridge, um 23.5 against 20.4 (+6.3 SD); plateau V of the wide vessels, grey 212 against 238 (-4.0 SD); ridges that look 15 to 30 um wide: share of the ridge length 0.869 against 0.932 (-3.2 SD); grey levels used 84 against 134 (-2.7 SD); 95th percentile 187 against 200 (-2.2 SD); median grey / V 0.473 against 0.373 (+2.1 SD); their grey / V, typical ridge 0.704 against 0.639 (+2.1 SD)
- `r2_lobules_loss_inner` against OCTA-500 training part: 99th percentile 222 against 255 (n.v.); share of pixels at 255 0.00206 against 0.0104 (-37.2 SD); plateau V of the wide vessels, grey 209 against 238 (-4.5 SD); 95th percentile 181 against 200 (-3.3 SD); apparent width of a thin ridge, um 21.8 against 20.4 (+3.0 SD); grey levels used 84 against 134 (-2.7 SD); thin ridges, mm/mm2 8.28 against 6.65 (+2.7 SD); 5th percentile 18 against 26 (-2.2 SD)
- `r2_sprouts_all_inner` against OCTA-500 training part: 99th percentile 224 against 255 (n.v.); share of pixels at 255 0.00236 against 0.0104 (-35.8 SD); apparent width of a thin ridge, um 23.1 against 20.4 (+5.5 SD); plateau V of the wide vessels, grey 212 against 238 (-4.0 SD); their grey / V, typical ridge 0.728 against 0.639 (+2.8 SD); grey levels used 84 against 134 (-2.7 SD); median grey / V 0.489 against 0.373 (+2.4 SD); 95th percentile 187 against 200 (-2.2 SD); brightest tenth over typical 1.28 against 1.41 (-2.2 SD); ridges that look 15 to 30 um wide: share of the ridge length 0.892 against 0.932 (-2.0 SD)
- `r2_sprouts_loss_inner` against OCTA-500 training part: 99th percentile 222 against 255 (n.v.); share of pixels at 255 0.00214 against 0.0104 (-36.8 SD); plateau V of the wide vessels, grey 209 against 238 (-4.5 SD); 95th percentile 181 against 200 (-3.2 SD); apparent width of a thin ridge, um 21.8 against 20.4 (+2.9 SD); grey levels used 84 against 134 (-2.7 SD); that length, mm/mm2 2.26 against 1.6 (+2.2 SD); thin ridges, mm/mm2 7.89 against 6.65 (+2.0 SD)
- `r2_units_all_inner` against OCTA-500 training part: 99th percentile 224 against 255 (n.v.); share of pixels at 255 0.00233 against 0.0104 (-35.9 SD); apparent width of a thin ridge, um 23.4 against 20.4 (+6.2 SD); plateau V of the wide vessels, grey 212 against 238 (-4.0 SD); ridges that look 15 to 30 um wide: share of the ridge length 0.872 against 0.932 (-3.0 SD); grey levels used 84 against 134 (-2.7 SD); their grey / V, typical ridge 0.722 against 0.639 (+2.6 SD); 95th percentile 187 against 200 (-2.2 SD); brightest tenth over typical 1.28 against 1.41 (-2.2 SD); 5th percentile 18 against 26 (-2.2 SD); median grey / V 0.469 against 0.373 (+2.0 SD)
- `r2_units_loss_inner` against OCTA-500 training part: 99th percentile 224 against 255 (n.v.); share of pixels at 255 0.00212 against 0.0104 (-36.9 SD); plateau V of the wide vessels, grey 209 against 238 (-4.5 SD); apparent width of a thin ridge, um 22.2 against 20.4 (+3.7 SD); 95th percentile 184 against 200 (-2.7 SD); grey levels used 84 against 134 (-2.7 SD); thin ridges, mm/mm2 8.24 against 6.65 (+2.6 SD); their height above the gap beside, in V: typical 0.416 against 0.366 (+2.3 SD); 5th percentile 18 against 26 (-2.2 SD)
- `r2_fitted_all_dvc` against ROSE-1 deep, training folder: share of pixels at 255 0.00117 against 0.00024 (+21.7 SD); grey levels used 84 against 252 (-8.1 SD); grey, 1st percentile 9 against 3 (+6.2 SD); thin ridges, mm/mm2 8.26 against 5.6 (+4.4 SD); median grey / V 0.411 against 0.279 (+3.4 SD); 5th percentile 18 against 12 (+3.3 SD); share of their length as bright as a marked large vessel (1.61 SD) 0.123 against 0.305 (-3.2 SD); median grey 81.5 against 56 (+3.2 SD); share of pixels at 0 0.000671 against 0.00737 (-3.2 SD); their grey in SDs above the mean: typical 1.15 against 1.33 (-2.6 SD); that length, mm/mm2 0.948 against 1.6 (-2.3 SD); density by the fixed rule (above 0.35 V) 0.591 against 0.42 (+2.2 SD); skeleton of that mask, mm/mm2 30.3 against 22 (+2.0 SD)
- `r2_fitted_loss_dvc` against ROSE-1 deep, training folder: grey levels used 84 against 252 (-8.1 SD); share of pixels at 255 0.000474 against 0.00024 (+5.5 SD); thin ridges, mm/mm2 8.52 against 5.6 (+4.9 SD); share of pixels at 0 0.000698 against 0.00737 (-3.1 SD); grey, 1st percentile 6 against 3 (+3.1 SD); that length, mm/mm2 2.25 against 1.6 (+2.3 SD); height: tallest tenth 0.57 against 0.649 (-2.2 SD)
- `r2_lobules_all_dvc` against ROSE-1 deep, training folder: share of pixels at 255 0.000654 against 0.00024 (+9.6 SD); grey levels used 84 against 252 (-8.1 SD); thin ridges, mm/mm2 8.55 against 5.6 (+4.9 SD); grey, 1st percentile 6 against 3 (+3.1 SD); share of their length as bright as a marked large vessel (1.61 SD) 0.132 against 0.305 (-3.1 SD); share of pixels at 0 0.000933 against 0.00737 (-3.0 SD); height: tallest tenth 0.573 against 0.649 (-2.1 SD)
- `r2_lobules_loss_dvc` against ROSE-1 deep, training folder: grey levels used 84 against 252 (-8.1 SD); thin ridges, mm/mm2 8.54 against 5.6 (+4.9 SD); grey, 1st percentile 6 against 3 (+3.1 SD); height: tallest tenth 0.54 against 0.649 (-3.0 SD); share of pixels at 0 0.00102 against 0.00737 (-3.0 SD); that length, mm/mm2 2.42 against 1.6 (+2.9 SD); 99th percentile 181 against 206 (-2.2 SD); their grey / V, brightest tenth 0.756 against 0.859 (-2.1 SD)
- `r2_sprouts_all_dvc` against ROSE-1 deep, training folder: share of pixels at 255 0.000922 against 0.00024 (+15.9 SD); grey levels used 84 against 252 (-8.1 SD); grey, 1st percentile 9 against 3 (+6.2 SD); thin ridges, mm/mm2 8.22 against 5.6 (+4.4 SD); share of pixels at 0 0.000785 against 0.00737 (-3.1 SD); share of their length as bright as a marked large vessel (1.61 SD) 0.14 against 0.305 (-2.9 SD); their grey in SDs above the mean: typical 1.14 against 1.33 (-2.8 SD); median grey / V 0.387 against 0.279 (+2.7 SD); median grey 77 against 56 (+2.6 SD); 5th percentile 16.5 against 12 (+2.5 SD); height: tallest tenth 0.56 against 0.649 (-2.5 SD)
- `r2_sprouts_loss_dvc` against ROSE-1 deep, training folder: share of pixels at 255 0.000594 against 0.00024 (+8.3 SD); grey levels used 84 against 252 (-8.1 SD); thin ridges, mm/mm2 8.45 against 5.6 (+4.8 SD); grey, 1st percentile 6 against 3 (+3.1 SD); share of pixels at 0 0.000873 against 0.00737 (-3.1 SD); height: tallest tenth 0.562 against 0.649 (-2.4 SD); that length, mm/mm2 2.26 against 1.6 (+2.3 SD)
- `r2_units_all_dvc` against ROSE-1 deep, training folder: share of pixels at 255 0.0009 against 0.00024 (+15.4 SD); grey levels used 84 against 252 (-8.1 SD); thin ridges, mm/mm2 8.23 against 5.6 (+4.4 SD); grey, 1st percentile 6 against 3 (+3.1 SD); share of pixels at 0 0.000987 against 0.00737 (-3.0 SD); share of their length as bright as a marked large vessel (1.61 SD) 0.183 against 0.305 (-2.2 SD)
- `r2_units_loss_dvc` against ROSE-1 deep, training folder: grey levels used 84 against 252 (-8.1 SD); share of pixels at 255 0.000513 against 0.00024 (+6.3 SD); thin ridges, mm/mm2 8.2 against 5.6 (+4.3 SD); that length, mm/mm2 2.52 against 1.6 (+3.2 SD); grey, 1st percentile 6 against 3 (+3.1 SD); share of pixels at 0 0.00109 against 0.00737 (-3.0 SD); height: tallest tenth 0.573 against 0.649 (-2.1 SD)
- `r2_fitted_all_svc` against ROSE-1 superficial, training folder: grey, 1st percentile 3 against 0 (n.v.); share of pixels at 255 0.00101 against 0.000229 (+36.0 SD); grey levels used 84 against 223 (-10.9 SD); skeleton of that mask, mm/mm2 27 against 14.1 (+4.6 SD); median grey / V 0.332 against 0.24 (+3.3 SD); median grey 66.5 against 47 (+3.3 SD); density by the fixed rule (above 0.35 V) 0.477 against 0.328 (+2.7 SD); thin ridges, mm/mm2 9.3 against 7.27 (+2.4 SD)
- `r2_fitted_loss_svc` against ROSE-1 superficial, training folder: grey, 1st percentile 3 against 0 (n.v.); share of pixels at 255 0.000965 against 0.000229 (+33.8 SD); grey levels used 84 against 223 (-10.9 SD); thin ridges, mm/mm2 9.47 against 7.27 (+2.6 SD); apparent width of a thin ridge, um 19.1 against 20.9 (-2.5 SD); that length, mm/mm2 2.78 against 1.96 (+2.2 SD)
- `r2_lobules_all_svc` against ROSE-1 superficial, training folder: share of pixels at 255 0.00105 against 0.000229 (+37.5 SD); grey levels used 84 against 223 (-10.9 SD); thin ridges, mm/mm2 10.4 against 7.27 (+3.7 SD); skeleton of that mask, mm/mm2 22.5 against 14.1 (+3.0 SD); their grey in SDs above the mean: typical 0.907 against 1.15 (-2.3 SD)
- `r2_lobules_loss_svc` against ROSE-1 superficial, training folder: share of pixels at 255 0.00101 against 0.000229 (+35.8 SD); grey levels used 84 against 223 (-10.9 SD); thin ridges, mm/mm2 10.1 against 7.27 (+3.3 SD); that length, mm/mm2 2.87 against 1.96 (+2.5 SD); their grey in SDs above the mean: typical 0.91 against 1.15 (-2.3 SD); apparent width of a thin ridge, um 19.4 against 20.9 (-2.1 SD)
- `r2_sprouts_all_svc` against ROSE-1 superficial, training folder: share of pixels at 255 0.00101 against 0.000229 (+36.0 SD); grey levels used 84 against 223 (-10.9 SD); skeleton of that mask, mm/mm2 24.9 against 14.1 (+3.8 SD); median grey / V 0.327 against 0.24 (+3.2 SD); median grey 65 against 47 (+3.0 SD); thin ridges, mm/mm2 9.61 against 7.27 (+2.8 SD); density by the fixed rule (above 0.35 V) 0.467 against 0.328 (+2.5 SD); their grey in SDs above the mean: typical 0.907 against 1.15 (-2.3 SD); height: tallest tenth 0.662 against 0.733 (-2.1 SD)
- `r2_sprouts_loss_svc` against ROSE-1 superficial, training folder: share of pixels at 255 0.000998 against 0.000229 (+35.3 SD); grey levels used 84 against 223 (-10.9 SD); thin ridges, mm/mm2 9.48 against 7.27 (+2.6 SD); that length, mm/mm2 2.81 against 1.96 (+2.3 SD); apparent width of a thin ridge, um 19.3 against 20.9 (-2.3 SD)
- `r2_units_all_svc` against ROSE-1 superficial, training folder: share of pixels at 255 0.00105 against 0.000229 (+37.5 SD); grey levels used 84 against 223 (-10.9 SD); thin ridges, mm/mm2 9.81 against 7.27 (+3.0 SD); skeleton of that mask, mm/mm2 20.5 against 14.1 (+2.3 SD)
- `r2_units_loss_svc` against ROSE-1 superficial, training folder: share of pixels at 255 0.000998 against 0.000229 (+35.3 SD); grey levels used 84 against 223 (-10.9 SD); thin ridges, mm/mm2 9.57 against 7.27 (+2.7 SD); that length, mm/mm2 2.93 against 1.96 (+2.6 SD)

## 7. Problems, limits, and what is unverified

1. **The session was cut once (13:18), and the work changed hands.** Nothing was lost but the eye in work; what
   the first colleague had made was checked before it was used (section 5). His choices that the sets rest on
   are in `log.md` (12:33 to 12:58) and were kept: the acquisitions of eyes 6322 and 6324, the port of the
   picture-plane policies for `thick` and `thin`, the renderer's own label for `all`, the renderer's slabs, the
   rule of what a form shows.
2. **"The policies of the pilot, unchanged" has no single meaning for `all`, `thick` and `thin`**: the pilot took
   each of its two instruments' own policies there, and those instruments are what the renderer replaces
   (section 3). The sets carry one of the two (the picture-plane instrument's) for `thick` and `thin`. A row of
   these sets on ROSE-1 superficial stands beside the pilot's `*_export_svc` rows, not beside its
   `*_physics_svc` rows.
3. **The labels carry the pilot's known excesses** (sections 3.3, 3.4): thick or thin 0.276 to 0.314 of a
   picture against 0.198 real; the deep label grown by one pixel 0.063 to 0.077 against
   0.036. They were not mended: the task asks for the pilot's policies, so that the sets can be held
   beside the pilot's.
4. **In sprouts and fitted `labels/all` runs ahead of the picture** (sections 3.1, 3.5): a quarter to a third
   more skeleton than Giarratano's tracings (32.8 to 35.2 against 26.1 mm/mm2), and on a fifth of its centre
   line the "loss" picture is not above its surroundings (0.212 and 0.201; the tracings
   0.144). The label is the renderer's own, taken as given. A `giarratano` row of these two designs is
   trained on a label whose lines lie more often on pixels no brighter than their surroundings than
   Giarratano's tracings do; units and lobules are not affected.
5. **One label constant rests on a validation part.** The stroke of the renderer's `traced_superficial`
   (1.60 px) was set by the renderer's maker on Giarratano's regions 1 to 30: the 21 training and the 9
   validation regions of the harness's split. The protocol asks for training parts only. The label was taken as
   the renderer gives it. The test part (31 to 55) was not used. On the 21 training regions alone the same
   measure reads 1.69 px (mean) where he read 1.66.
6. **The renderer's AngioVue numbers were fitted on ROSE-1** (floor, display white and the loss number, on the 30
   scans of the training folder: the harness's training and validation part). So the comparisons of section
   6.2 and 6.3 are made on the target of that fit, with 25 of its 30 scans; only the comparisons with OCTA-500
   and with Giarratano's regions are with pictures that the renderer was not fitted to. And the ROSE-1 rows of
   these sets are, as in the pilot, "an instrument fitted to statistics of ROSE-1 development scans", not "has
   seen no real picture" (the test scans were not used).
7. **The second rule depends on how "as bright as" is read** (section 4.4): 18.2 um in SDs of the picture,
   16.1 um against the plateau, 17.4 um between thin ridges and plateau. The reading in
   SDs is the best supported on the training part, but it is a choice, made after the data were seen. The cut
   and the width curve were measured on the same rendered eyes that the sets hold (acquisition 0).
8. **The second label covers a quarter more than the graders' labels** (0.082 to 0.084 against
   0.066; section 4.5). It was not pulled to their amount: that would have been a third number, set
   to make a statistic agree. Whoever wants the amount finds the cut for it in 4.5.
9. **The second rule was not defined from the renderer's noise-free pictures**, as the task proposed. Its cut was
   measured on the stored pictures with their noise, because that is how the graders' label was read, and the
   noise-free signal shows thin vessels brighter and wider against wide ones than any picture does (4.4). The
   label itself is made from the renderer's geometry (lumen), and was checked against its `visible_all`.
10. **The rule in its picture form is a rough tool** (section 4.3): Dice 0.754 with the graders on the
    training part, 0.793 at best with this way of finding and drawing centre lines. It shows which
    vessels the two numbers choose; it is not a segmentation method, and its marks are fewer and wider than
    the graders' for reasons that are not the two numbers.
11. **A hard cut is not what a grader does.** The graders follow a marked vessel on to its dim end
    (0.146 of their labelled length lies under their own half point) and leave bright bits of
    capillaries unmarked. Both rules cut every vessel where its lumen passes one number.
12. **A set is 24 anatomies, each seen four times.** The renderer has no motion, no defocus, no line artifact and
    no variation of the scan; the four acquisitions of an eye differ by speckle and static noise only, and their
    labels are one label. The pilot's instruments drew far more variation (and displaced copies of vessels).
    The validation part of a set is two eyes.
13. **Where the pictures are far from the real ones**: section 6.5. In short, the form "loss" is far too dark and sparse for Giarratano's regions in every design (median grey
   37 to 44 against 64, density 0.32 to 0.34 against 0.48, skeleton 14.5 to 17.3 against
   22.4 mm/mm2); the form "all" is too full for ROSE-1 in every design (superficial skeleton 20.5 to 27.0
   against 14.1 mm/mm2), and in sprouts and fitted also too bright there and in the deep slab; the slab of
   both lacks the stretched and clipped top of OCTA-500 (plateau 209 to 212 against 238) and shows
   thin ridges 21.8 to 22.2 ("loss") and 23.1 to 23.5 um ("all") wide against 20.4; every slab and form
   has 84 grey levels where the real pictures have 134 to 252, and more length of thin ridges than
   the real pictures (deep slab 8.2 to 8.5 against 5.6 mm/mm2); and in the superficial and deep
   pictures of "loss" the ridges that look 15 to 30 um wide and are as bright as marked large vessels are
   about half as many again as in ROSE-1 (2.8 to 2.9 against 2.0 and 2.3 to 2.5 against 1.6 mm/mm2).
   Near in median grey, density and skeleton: "loss" on ROSE-1 (which the renderer was fitted to), "loss" of
   the slab of both on OCTA-500, and "all" on Giarratano's regions taken together.
14. **The trees.** Every design shares the drawn arteries and veins of the engine. An experiment of a colleague
    (`octa/twigs/log.md`; **not verified**) counts 17.9 vessels per circle that stand out near the fovea in
    rendered slabs against 10.2 in real pictures. Measured here, by another measure: the inner pictures of sprouts and units (form loss) show 1.20 to 1.26 times the length of centre lines of the OCTA-500 training pictures, 1.75 to 1.90 times the length that looks 25 to 50 um wide, and 1.20 to 1.27 times the length that is as bright as the vessels the graders mark (section 6.1).
    This is a property of the trees, not of a capillary pattern, and no label rule removes it.
15. **Designs as delivered.** No design was mended. The judging of the anatomy
    (`round2/judging/anatomy/report.md`; **not verified here**) says what each leaves open (sprouts: vessels on
    no way from artery to vein; lobules: capillaries of one bed crossing without joining, not a function of the
    tissue; fitted: a lane beside every drawn vessel, a margin constant). On the sheet sprouts shows
    wedge-shaped gaps in its superficial bed.
16. **Evidence by eye is weak.** Every sheet was looked at by one AI model (the writer), no person. No number
    above rests on it.
17. **Unverified, and used only as reasons, not as results**: the continuity experiment's reading of why real
    beds look open (section 2.2), the twigs experiment (point 14), the renderer's maker's own account of its
    calibration and limits (`round2/judging/part1_renderer.json`).
18. **The one-process rule was broken once, by the writer**: two analyses of about 30 s each ran beside the queue
    (the load rose to 4.8; `log.md`). After that every measurement was run with the queue paused. The machine
    was shared with other sessions throughout; the queue waited 77 minutes for the load in all.
19. **The renderer is being changed while these sets stand.** A second version with further forms is in the
    making under `render/update/` (a colleague's work, begun at 15:07; not verified here). These sets are of the
    first version (checksum in every `meta.json`). Sets of a later renderer need new tags, and the cut and the
    width curve of the second rule are measured again for it (section 4.4).
20. **No training was run.** Whether a fault named here costs a point or ten is not known.

## 8. Files, time, disk

| file | what |
|---|---|
| `r2_*/` | the sets (section 1) |
| `README.md`, `log.md`, `builds.csv` | this file; the trail; one line per eye and design |
| `sheets/sets_e6301_a0.png` | one row per design and form: the three pictures of one eye, each beside its labels (simulated pictures only) |
| `sheets/large2_on_octa500_training.png`, `sheets/large2_on_rendered.png` | the second rule beside the graders on six training pictures of OCTA-500; the two large-vessel labels on rendered pictures |
| `code/common.py`, `forms.py`, `policies.py` | names, eyes, slabs; the forms; the label rules |
| `code/build_network.py`, `render_sets.py`, `run_queue.py`, `py.sh`, `alone.sh` | one network; pictures and labels of an eye; the resumable queue; the interpreter with the engine; a command run with the queue paused |
| `code/large2_measure.py`, `large2_rule.py`, `apparent.py`, `large2_cuts.py` | the second rule; what other cuts would mark |
| `code/measure_labels.py`, `label_measures.py`, `measure_pictures.py` | labels and pictures beside the real training parts |
| `code/finish_sets.py`, `check_sets.sh`, `registration.py`, `integrity.py`, `verify_eye.py`, `tests.py` | `meta.json`; the checks |
| `code/sheets.py`, `visibility.py`, `tables.py`, `README_template.md`, `README_parts/`, `after_queue.sh` | sheets; labels on what the pictures show; the tables and this file; the closing steps in their order |
| `work/records/`, `work/kept/`, `work/eyes/` | build and render records; what is kept of each network; the grown eyes |
| `work/large2/`, `work/*.json`, `work/check/`, `work/logs/` | measurements, the harness's outputs, logs |

One process at a time and one thread each, but for the breach of section 7, point 18; nothing heavy was
started while the load average was above 4 (the queue waited 77 minutes for the load in all, and was
paused for single measurements). The
largest process was a render with its scene (707 MB). CPU time of the 96 builds 14 minutes (the 24 eyes grown among them), of the 96 render jobs (192 eye-and-form records) 64 minutes.

Disk: the whole folder holds 647 MB: the sets 230 MB, `work/` 403 MB (of it the grown eyes
251 MB and the kept arrays 138 MB), the sheets 12 MB. 0 network files are left on
disk. The grown eyes were kept because a further form builds every network again from them, and the engine's
node table is not the same to the last digit on every processor: with the cache, a third form is rendered from
the same eyes wherever it is made. On this machine an eye grows again as the same file (8 s), so the cache
can be deleted if disk is needed and the next form is made here.
