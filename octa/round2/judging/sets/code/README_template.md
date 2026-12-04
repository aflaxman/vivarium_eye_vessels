# Round 2 training sets for the main test

Made on 3 December 2026 (12:33 to {{finished_at}} UTC) for the pre-training branch of the judging of round 2:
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

1. **{{sets_count}} sets, {{sets_files}} files, {{sets_mb}} MB, all pass the harness's own check.** Per design and form
   ("loss": after the renderer's stand-in loss of capillaries; "all": every capillary) a superficial set
   (`_svc`), a set of the slab of both (`_inner`, the picture that OCTA-500 shows) and a deep set (`_dvc`); and
   two sets with a second rule for the large-vessel label (`_inner_large2`). 96 pictures of 24 eyes each.
2. **Pass `--tests` with every set** (section 1): a superficial folder would otherwise also be trained for
   ROSE-1 deep from the wrong slab, and for OCTA-500 from the superficial slab.
3. **The labels are the pilot's policies, and they carry the pilot's known excesses** (section 3): `thick` or
   `thin` marks about half as much again as the ROSE-1 graders ({{thick_or_thin_range}} of a picture against
   {{thick_or_thin_real}}), and the deep label, grown by a pixel as the harness trains it, about twice as much
   ({{deep_grown_range}} against {{deep_grown_real}}). `large` is near the graders' label in fraction and length
   ({{large_fraction_range}} against {{large_fraction_real}}; one width of stroke). `all` is near Giarratano's tracings in
   units and lobules (fraction {{all_fraction_ul}} against {{all_fraction_real}}, skeleton {{all_skel_ul}} against {{all_skel_real}}
   mm/mm2) and **holds a quarter to a third more skeleton in sprouts and fitted** ({{all_skel_sf}} mm/mm2), where
   it also marks more than the pictures show (section 3.5).
4. **The second rule** (section 4). The graders of OCTA-500 went by how bright a vessel is, not by how wide it
   looks: the grey on the ridge in units of the picture (SDs above its mean) says whether they marked a piece
   with an area under the curve of {{real_auc_z}}, its apparent width with {{real_auc_width}}. They marked half of the
   pieces at {{z_star}} SDs. Read back from the rendered inner pictures in the same way, a label that holds the
   arteries and veins from {{d_star}} um has that half point; the pilot's cut of 19.8 um has its own at {{pilot_half}}
   SDs. {{large2_short}}
5. **Where the pictures are far from the real ones they stand for** (section 6), by one measuring code on both
   sides: {{far_summary}}
6. Evidence that is weak or unverified is marked where it is used (section 7).

## 1. The sets

{{set_files}}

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

{{builds}}

A network was deleted as soon as its pictures and labels were written. What is kept of it: `work/records/
net_<design>_<seed>.json` (the call, the margin, the checksum of every file of the prototype that was imported,
and a checksum of what the renderer reads of the network) and `builds.csv` (one line per eye and design).
`code/py.sh code/build_network.py DESIGN SEED` builds it again; that a network built again is the network of
its record, and renders the stored files again bit for bit, was shown for {{verified_eyes}}
({{verified_files}} pictures and labels compared, {{verified_differences}} differ; `code/verify_eye.py`). For sprouts 6305 the grown
eye was first taken out of the cache: it grew again as the same file, byte for byte, so on this machine a set
can be made again from the code and the records alone.

### 2.2 Pictures

`octa_render.py` as it stands, device `angiovue_3mm` (304 px at 9.87 um, two volumes merged, 84 grey levels,
display white at 1.243 V, the renderer's own static noise, tails and removal of projections; no motion, no
defocus, no line artifacts: it has none). Per network one scene ({{scene_s_range}} s with the reading), then per
acquisition the three pictures in both forms ({{render_s_per_acquisition}} s): the renderer's `superficial`, `deep` and
`all`; the labels of both forms {{label_s_per_eye}} s per eye. The form "loss" is the renderer's stand-in (rule
"graded", number 0.6525): every capillary strand keeps a share of its signal that a hash of its place gives;
{{capillary_length_not_shown_share}} of the capillary length in the field keeps less than half and counts as not shown
(section 3). Arteries and veins keep theirs in every form.

Why both forms: the renderer's maker reports that with the loss an AngioVue picture is 2.4 real SDs too dark,
and an experiment on why real capillary beds look open (`octa/continuity/real/report.md`; one colleague's
work, **not verified**) says that the open look of a real superficial slab is first a matter of where an
export puts its capillaries against its white and second of speckle along a line, not of whole capillaries
lost; so the loss is probably the wrong tool for the superficial slab. Section 6 measures both forms
(there the median grey of the "loss" pictures of units lies {{pd_svc_loss_units_grey}} real SDs from that of ROSE-1
superficial, of lobules {{pd_svc_loss_lobules_grey}}, of sprouts and fitted {{pd_svc_loss_sprouts_grey}} and {{pd_svc_loss_fitted_grey}}).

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
| `large` (svc, inner) | `label_rules.large_vessels` and `draw_strokes` of the pilot, imported as they stand: every vessel of the slab that the picture shows with a lumen of 19.8 um or more, as a stroke 2.3 px wide | rule of the pilot | 19.8 um: the cut of Kreitner et al. 2024 (literature); 2.3 px: the protocol's stroke, measured there on all 200 OCTA-500 labels and found the same on the 140 training labels (pilot/check.md; by area over skeleton the 140 give {{large_stroke_real}} px here) |
| `thick` (svc) | arteries and veins of the superficial slab with a lumen of 9 um or more as strokes 2.6 px wide, joined with their footprint (noise-free signal of the slab at half of the plateau or more, within the lumen and one pixel beyond) | `policy_rose_thick` of the pilot's picture-plane instrument, carried to the renderer's quantities (the renderer has no such policy; its chain descends from that prototype) | 9 um: Kreitner et al. for ROSE-1; 2.6 px: the 25 ROSE-1 training labels give {{thick_stroke_real}} px (the prototype had 2.6 from all 39) |
| `thin` (svc) | one-pixel centre lines of the vessels of `thick` and of the widest capillaries of the superficial slab that the form shows, up to 9.9 mm per mm2; drawn by the pilot's `draw_lines` (thinned, as the check of the pilot mended it) | `policy_rose_thin` of the picture-plane instrument, completed by the pilot with the wide vessels' lines | 9.9 mm/mm2: the length of the thin lines of the 25 ROSE-1 training labels by the pilot's measure (pilot/sets.md; by the measure of this folder {{thin_length_real}}); the prototype had 10.0 from all 39 |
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

{{labels_all}}

The real labels are regions of 91 x 91 px, 4 of the 21 on the avascular zone and 17 beside it; the fraction of
a set is a mean over whole pictures. Like for like (the tile at the middle of a picture and its four
neighbours):

{{labels_all_regions}}

Units and lobules lie near the tracings in fraction, length and stroke. **Sprouts and fitted hold a quarter to
a third more skeleton** ({{all_skel_sf}} against {{all_skel_real}} mm/mm2 over whole pictures, and so beside the zone) at
a thinner stroke ({{all_stroke_sf}} px against {{all_stroke_real}}), and their label fills more of the region on the
fovea. Section 3.5 shows that in these two designs the label also stands less well on the picture.

### 3.2 `labels/large` beside the graders of OCTA-500 (eyes 10301 to 10440)

{{labels_large}}

The strokes of the pilot's rule are of one width; the graders' follow the vessel (a quarter of their skeleton
is 3 to 4 px wide). The labels of the second rule (`_large2`) follow the graders in the widths of their
strokes and **cover a quarter more of a picture than the graders' labels** ({{large2_fraction_range}} against
{{large_fraction_real}}). Section 4 is about this label; 4.5 says where the quarter comes from.

### 3.3 `labels/thick` and `labels/thin` beside ROSE-1 superficial (train folder 01 to 25)

{{labels_thick}}

{{labels_thin}}

**These two carry the excess that the check of the pilot found in its picture-plane sets, unchanged**: `thick`
takes every artery and vein from a lumen of 9 um, a third more length than the graders' thick label and wider
strokes, and `thin` adds 9.9 mm/mm2 of capillaries to the wide vessels' own lines, which is the real length of
all thin lines together. A network that reproduces thick or thin marks about half as much again as the
ROSE-1 graders did, whatever the capillaries look like; in the pilot the count of marked pixels on real
pictures came out right all the same, for the wrong reason (pilot/results.md, section 10, point 3). The
capillary lines are also chosen piece by piece (the widest first), not vessel by vessel.

### 3.4 Deep `labels/thin` beside ROSE-1 deep (train folder 01 to 25)

{{labels_deep}}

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

{{visibility_svc}}

{{visibility_other}}

{{visibility_reading}}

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
({{real_pieces_picture}} pieces), and a piece counts as marked when half of its pixels lie on the graders'
label grown by a pixel ({{real_marked_share}} of the length).

{{large2_looks}}

- The task proposed the apparent width as the measure of how far down the tree the graders went. It is a weak
  one: no cut, a slope from 6 % marked at 15 to 20 um to 85 % at 40 to 50 um.

{{large2_marked_by_width}}

- The grey on the ridge is a strong one, and the sharpest when it is read as the harness hands a picture to a
  network: in SDs of the picture above its mean.

{{large2_marked_by_z}}

- Why SDs of the picture and not the plateau of its wide vessels: from eye to eye the graders' cut (in grey
  levels) follows the mean of the picture (correlation {{cut_corr_mean}}), its SD ({{cut_corr_sd}}) and the grey of its
  typical thin ridge ({{cut_corr_bed}}), and not the plateau V ({{cut_corr_v}}); the plateau of these pictures also sits at
  the top of their scale (median 238 of 255, 1 % of the pixels at 255). Within a class of grey the apparent
  width adds little.

**Number 1: a vessel is marked where its ridge stands at least {{z_star}} SDs of the picture above the mean of the
picture** (the half point of a logistic fit over all pieces).

### 4.2 How the graders drew

Along the graders' own skeletons ({{real_pieces_label}} pieces), the width of their stroke across each piece
against the apparent width of the vessel under it:

{{large2_stroke}}

**Number 2: a stroke is as wide as the vessel looks at half height, less {{stroke_margin}} px** (the median of
apparent width minus stroke). It misses a single stroke by {{stroke_rms_margin}} px (root mean square); a stroke of
{{stroke_ratio}} times the apparent width by {{stroke_rms_ratio}} px; the pilot's one width of 2.3 px by {{stroke_rms_one_width}} px.

### 4.3 The rule on a picture, tried on the training part

On a picture alone (`large2_rule.picture_rule`): the pieces of the centre lines that the picture shows, those
at {{z_star}} SDs or more, each drawn as wide as it looks less the margin. On all 140 training pictures:

{{large2_try_real}}

By eye, six training pictures (every 28th eye, fixed before any was looked at), each with the graders' label,
the rule's marks and their difference: `sheets/large2_on_octa500_training.png`. The rule marks the vessels
that the graders marked. It ends earlier on their dim last stretches ({{real_share_below_z_star}} of the labelled
length lies under the cut: a grader follows a vessel on), it breaks at crossings and branch points, where
the picture-side machinery finds no centre line, and it adds short bright pieces of capillary knots. The third
row of the table separates the two causes: even with the graders' own choice of pieces, this way of finding
centre lines and drawing them reaches a Dice of {{try_real_carried_dice}}, so most of what is missing to the
graders' label is the machinery, not the two numbers. (For scale: the harness's tuned adaptive threshold
scores 0.812 on the development part. The picture form of the rule is a demonstration, not a method.)

### 4.4 The rule on a network

A label of a set must not change with the noise of an acquisition, and a grader marks a vessel along its
course, not piece by piece. So the label of a set holds the arteries and veins from one lumen, and that lumen
is found by reading the label back from the rendered pictures exactly as the graders' label was read from the
real ones: the pieces of every centre line that the stored pictures show (acquisition 0 of every eye of both
designs, {{calibration_pictures}} pictures), each marked or not (on an artery or vein of the lumen or more), and the
same logistic fit on the grey of the ridge. The lumen whose label has its half point where the graders' has
theirs is the cut:

{{large2_cut_curve}}

{{large2_read_back}}

- **The cut is {{d_star}} um** (SD {{d_star_sd}} um when the rendered pictures are drawn again with replacement; the
  graders' half point, {{z_star}} SDs with an SD of {{z_star_sd}} over the 140 eyes drawn again, adds {{d_star_sd_from_z}} um;
  each design by itself: {{per_set_d_star}}). The pilot's 19.8 um reads back at {{pilot_half}} SDs: by the graders'
  measure it stops a little early, at brighter vessels than they did.
- Marked length is another matter: the pilot's cut marks {{pilot_over_real_length}} times the length of centre
  lines per picture that the graders marked, the second rule {{second_over_real_length}} times. The rendered pictures
  hold more vessel at the graders' look than the real ones do (section 6.1): a label that goes as far down in
  look as the graders did holds more than theirs; a label that holds as much as theirs stops earlier (section
  4.5 gives the cuts for the graders' amount).

What the stored pictures show of a lumen, along the true centre lines of arteries and veins (same estimator):

{{large2_by_lumen}}

- The grey on the ridge rises steadily with the lumen; the apparent width hardly does below 20 um. A picture
  tells a 10 um twig from a 20 um vessel by its grey, as the graders do.
- The apparent width follows sqrt({{width_w0}}^2 + ({{width_a}} x lumen)^2) um from 15 um on (residual {{width_fit_rms}} um
  over the classes); this curve gives the width of the strokes.
- The renderer's noise-free signal was not used, although the task names it: it lacks the gain of the looks,
  so it shows thin vessels brighter against wide ones, and wider, than any picture does (last two columns).
  The label itself is made from geometry alone (the lumen of every piece, kept from the renderer's scene).

So the label (`large2_rule.label_of`): **every artery and vein of the slab of both with a lumen of {{d_star}} um
or more, drawn sqrt({{width_w0}}^2 + ({{width_a}} x lumen)^2) / 9.87 - {{stroke_margin}} px wide** with the pilot's
`draw_strokes`. The cut and the width curve are properties of this renderer's pictures of this device and
slab, measured, not numbers of the rule; with another renderer or form they are measured again
(`large2_measure.py sim`, `large2_rule.py calibrate`).

How much the reading of "as bright as" matters:

{{large2_other_readings}}

{{large2_pictures}}

Relative to the plateau alone the cut would lie lower, because the rendered pictures have a larger SD
against their plateau than the real ones. The reading in SDs was taken because it predicts the graders best,
is the steadiest from eye to eye, and is what a network is given.

### 4.5 The sets, and what each label holds

{{large2_sets}}

What the pictures show under each label, by the estimator of 4.1 along the skeleton of the label:

{{large2_label_looks}}

And the rule in its picture form on the stored pictures, beside the label made from the network
(`sheets/large2_on_rendered.png`):

{{large2_try_sim}}

{{large2_reading}}

## 5. Checks

- **Takeover.** The session was cut at 13:18:43 while the render of units 6304 was writing its first
  acquisition. All 17 files of that eye were removed and the eye was made again from nothing. Every stored
  file was decoded to its last pixel, and the two eyes written just before the cut (lobules 6303, fitted 6303)
  were built and rendered again and compared (section 2.1).
- **The harness's own check** (`code/check_sets.sh`: `evaluate_simulated.py --check-only` with the harness's
  interpreter and code as they stand, `-I -B`, its folders pointed into `work/harness_root` by its own switch
  so that nothing is written under `eval/`): {{harness_passed}} of {{harness_checked}} sets exit 0.

{{harness_check}}

  A superficial set satisfies the policies all, large, thick_thin, thin and thick, hence `--tests`.
- **Files** (`code/integrity.py`): {{integrity_files}} PNG files decoded, 304 x 304, 8-bit grey, labels 0 and 255
  only; every one of the {{integrity_records}} render records has its files; {{integrity_faults}} faults.
- **Registration** (`code/registration.py`, on the stored files, every acquisition): the pilot's test (grey
  under the label against the label moved by a pixel) and the renderer's (correlation under shifts, refined);
  the mirror (no label fits the flipped picture as well as its own; the column shift turns its sign between
  odd and even seeds); the eye (a label laid on the next eye's picture, and a deep label laid on the
  superficial picture of the same name, find nothing). {{registration_labels_checked}} labels in {{registration_sets}} sets:
  {{registration_faults}} faults; the largest shift of any single label by correlation is {{registration_largest_px}} px;
  {{registration_fail_whole_pixel}} fail the pilot's whole-pixel test. In the mean the masks lie within {{reg_mask_largest_mean}} px of
  their pictures. The one-pixel lines (`thin`) lie {{reg_thin_rows}} px off in the rows, to the same side for odd
  and even seeds (in {{reg_thin_rows_same_side}} of the {{reg_thin_labels}} line labels of the sets), and {{reg_thin_cols}} px off in the columns, to
  opposite sides for odd and even seeds (in {{reg_thin_sign_turns}} of {{reg_thin_labels}}): a small constant offset of the drawn lines,
  which the mirror of the even seeds turns in the columns and not in the rows. That is the mirror seen in the
  stored files. Where the offset comes from was not looked for (the thinning of the lines is the likely place).

{{registration}}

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
share of their length that is as bright as the vessels the graders mark as large ({{z_star}} SDs; section 4).

In each cell: the median over the 24 pictures of the set and, in brackets, its distance from the real median
in SDs between the real pictures. **Bold: {{far_sd}} SDs or more.** "(n.v.)": the real pictures do not vary in the
quantity (SD under 2 % of their median: the top of the scale of OCTA-500, a percentile at grey 0); bold then
means more than 5 % of the real median away. A flag is not a score: some real sets are small (25 scans, 21
regions), and a quantity that hardly varies between real pictures is flagged for a small difference.

### 6.1 The slab of both against OCTA-500 (140 training pictures)

{{pictures_inner}}

The centre lines that the pictures themselves show (thin ridges and skeletons of wide vessels, in pieces of
about 80 um; `large2_measure.py`, the estimator of section 4.1), by how wide and how bright they look; in
brackets the length against the real pictures:

{{large2_lines_shown}}

### 6.2 The superficial slab against ROSE-1 superficial (25 training scans; numbers only)

{{pictures_svc}}

### 6.3 The deep slab against ROSE-1 deep (the same 25 scans; V and zone of the superficial picture)

{{pictures_dvc}}

### 6.4 Regions of the superficial slab against Giarratano's regions 1 to 21

All regions (five per simulated picture: one on the zone, four beside it; real: 4 on the zone, 17 beside):

{{pictures_regions}}

Regions beside the zone only:

{{pictures_regions_beside}}

### 6.5 Said plainly

{{pictures_reading}}

Every flag, by set:

{{pictures_far}}

## 7. Problems, limits, and what is unverified

{{problems}}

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
started while the load average was above 4 (the queue waited {{queue_waited_min}} minutes for the load in all, and was
paused for single measurements). The
largest process was a render with its scene ({{peak_mb}} MB). {{time_summary}}

Disk: the whole folder holds {{disk_all_mb}} MB: the sets {{sets_mb}} MB, `work/` {{disk_work_mb}} MB (of it the grown eyes
{{disk_eyes_mb}} MB and the kept arrays {{disk_kept_mb}} MB), the sheets {{disk_sheets_mb}} MB. {{networks_left}} network files are left on
disk. The grown eyes were kept because a further form builds every network again from them, and the engine's
node table is not the same to the last digit on every processor: with the cache, a third form is rendered from
the same eyes wherever it is made. On this machine an eye grows again as the same file (8 s), so the cache
can be deleted if disk is needed and the next form is made here.
