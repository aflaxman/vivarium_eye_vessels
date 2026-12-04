# The grader model, stage 3: an independent check of the rules, the sets and the readings

4 December 2026, 00:13 to 01:33 UTC, in two sittings (the machine was restarted at 00:58). Folder `octa/grader/verify/`
(`code/`, `out/`, `log.md`). A point is 0.01 of a score. Nothing here was trained, no PyTorch was loaded, no test
part was opened, and nothing image-like was derived from ROSE (this folder holds numbers, code and logs only).

## 0. First, for the few-label test (coordinator's note of 01:22)

**None of the eight rows that the few-label test took is wrong as a number.** `g1lumen_units_inner`, `g1_units_inner`,
`g1_units_svc` and `g1_sprouts_svc` (Giarratano), `g1s_units_svc`, `r2_units_all_svc`, `g1_units_dvc` and
`g1old_units_dvc`: every record came out of its saved weights by my own network and scores (largest difference on
a picture 0.0024, on the deep test; 0.00015 on the mask tests), and none of these networks has the fault of the two
deep variants (below). Three things about what the rows mean:

- **The two deep rows do not carry a difference.** Two trainings of `g1_units_dvc` lie 6.6 points apart (0.669 and
  0.734). The rows of `g1old_units_dvc` (0.615, 0.593) sit at the end of the harness's threshold grid (0.95); at
  0.998 the same two networks score 0.704 and 0.688. With the threshold free the new label minus the old one is +0.6
  (-3.5 to +4.6 over the pairings of trainings).
- **`g1s_units_svc` is one training**, and the best row of a simulated set on ROSE-1 superficial only at its own
  threshold (0.692 against 0.673). Once a real number sets the threshold, `r2_units_all_svc` is ahead by 0.3 to 0.5
  (0.699 against 0.695; higher in 22 of 30 pictures).
- **The cells of 0.000 are a failed reading, and the failure is in the two networks.** `g1l_units_dvc`: its highest
  output is 0.751585, and 6.3 % of the pixels of a real picture have that output to the sixth digit; `g1s_units_dvc`: 0.800288
  on 3.7 % of the pixels. Above that ceiling nothing is marked, so the marked fraction jumps from 6.3 % (3.7 %) to
  nothing; stage 2's halving for "the output at which the network marks the graders' fraction" ends a hair above
  the ceiling, the mask is empty, its score is written as 0 and the share of an empty mask outside the label is None
  (the TypeError of 01:19:47). What the cells should hold: **`g1s_units_dvc` 0.702, validation part 0.641** (its one
  operating point marks 0.037 of a picture, the graders 0.035; against the old label +2.0, validation +5.0, not
  -68.2 and -59.1); **`g1l_units_dvc`: no reading** (it marks 0.064 or nothing; at its one operating point it scores
  0.480, validation 0.440). Its row at its own threshold (0.477, "20 points down") is that one point of a network
  that also scores only 0.60 on its own simulated validation pictures (the 13 other deep networks: 0.81 to 0.93); the
  labels of the set are sound. **No direction of an effect of the ring can be read from block C on the deep test.**

## 1. The verdict in brief

The work of both colleagues is clean, and the numbers of their two answers hold; one table that the queue wrote
after stage 2's answer does not (section 0). I found no leak; the rules read the picture and nothing
else; the truth only takes marks away; the files of the sets are the rules as coded; all 43 networks that I read
again give their records. The verdicts on the label SETS stand, and with all 30 trainings in they are, in my words:

| test | what stands |
|---|---|
| OCTA-500, large | The lumen form of large2 is the best label: 0.878 and 0.879 / 0.878 and 0.880 (two trainings, units / sprouts), +4.1 / +3.6 over the form read from the picture and +4.2 / +4.4 over the pilot's label with the threshold set by a real number, in 150 of 150 eyes, the same on the validation eyes. The form read from the picture gains its 3.3 to 3.6 points of the row by the operating point alone (+0.1 / +0.7 at equal amount; 78 / 98 of 150 eyes). |
| ROSE-1 superficial | No label read from the picture beats the old label once a real number sets the threshold: stricter -0.3, wandering -0.8, fitted -1.1 (units) and -1.9 (sprouts), looser -2.3. The fitted label is behind in 30 of 30 pictures (units) and 29 of 30 (sprouts). On the validation part the best filter has 0.719; at their own thresholds every simulated label is 4.6 points or more under it, and with the threshold fitted on the real training pictures the best of them, the old label on the sprouts pictures, is 3.1 under it (0.688). |
| Giarratano | +1.0 in the row for units, +0.5 at equal amount on the development part and nothing on the validation regions (+0.0); +2.3 in the row and +1.7 at equal amount for sprouts, where the old label was the weaker one. On the validation regions the new sets (0.832 to 0.843) are not above the best filter (0.848). |
| ROSE-1 deep | Not settled, and less settled than stage 2 wrote: see section 0. |

What does not stand is the step from these sets to the hypothesis, the wording of the rules, and one claim about
the renderer (section 3). In one sentence: **a label that is a function of the picture is a filter, and the network
learns the filter**; I measured that (section 2.4), and it decides what can be expected of such labels.

## 2. What stands, task by task

### 2.1 Leaks (task 1)
- **No test part.** Every loader of `octa/grader/code/` names the training part; the one function that takes "val"
  asserts `part in ("train", "val")`. Stage 2 lists identifiers 1 to 30, 01 to 30 of the train folder and 10301 to
  10450 only; the queue's command has `--dev` written into it; `octa/eval/runs/` (records of test parts) holds no
  record with a tag `g1*` and no file newer than 3 December 06:53.
- **Validation parts after the fits, once.** File times: fits 20:15, 20:38, 20:43:08; `rules.json` 20:43:16;
  `rules.py` last changed 20:37, `grader.py` 20:32; training part read 21:15:40, validation part 21:15:56 to
  21:16:32 (the command refuses a second run); large2 on validation eyes 21:19:48. No parameter of a rule or of a
  variant is a number of a validation part (variants: a quarter of the band of the graders' choice, one SD of the
  graders' cut between regions, the reach over which the deep label fades, the offset of hand-drawn lines; all
  from training parts).
- **What a rule reads.** `rules.py` and `grader.py` take the picture. The truth enters `make_sets.py` as centre
  lines and as "a lumen is here" (not how wide), and only in `& keep`. No noise-free signal, kind, depth or declared
  zone is read by a rule. By recomputation (2.3): no label pixel of 24 pictures lies off the truth, and the truth
  of another eye would have taken 93 to 4,900 pixels a picture.
- **Tags.** Label files: main sets and variants s and l 20:45:24 to 21:14:57, wander sets 21:32:37 to 21:33:17,
  lumen sets 21:48:15 to 21:48:22; first training 22:56. The hashes of `rules.py` and `grader.py` that every
  `meta.json` records are those of the files as they stand. No set kept its tag after its rule changed.

### 2.2 The rules on real pictures, by code of my own (task 2)
| rule | stated | mine | reading |
|---|---|---|---|
| Giarratano `all` (grey of 64 or more), 21 training regions | found 0.910, right 0.845, Dice 0.875, marked 0.468 | the same four numbers; validation regions 0.909 / 0.825 / 0.864 / 0.406, also the same | stands exactly. 64 is also the best cut by Dice (0.872 at 60, 0.875 at 64, 0.867 at 70); the best cut relative to a region's own grey gives 0.859 |
| ROSE-1 `thick`, 25 training pictures | found 0.709, right 0.702, Dice 0.704, marked 0.157; thick or thin 0.664 | first reading of the text: 0.572 / 0.765 / 0.653 / 0.116. With the path tracer's rule of joining written again by me: 0.709 / 0.702 / 0.704 / 0.157; union 0.663 | the numbers stand; the text does not carry them |
| ROSE-1 `thin` | found 0.852, right 0.813, cl-F1 0.881 (a square of 3 px) | 0.799 / 0.761 / 0.843 (a circle, as the harness) | near; his measure is 3 to 4 points more lenient, as he says |
| OCTA-500 `large` (large2, picture form), five training eyes | Dice 0.770 (35 eyes) | my reading of the sentence 0.665; his code on the same five eyes 0.771 | his number is what his code gives; the sentence is not the rule |
| ROSE-1 deep, 25 training / 5 validation pictures | cl-F1 0.833 / 0.706 | my reading (my zone) 0.608 / 0.463; his code scored by my measure 0.799 / 0.672; my lines inside his zone 0.802 / 0.675 | his numbers are what his code gives; the zone finder is the rule |

Planted cases of my own (lines of known place, width and height in noise of known level):
- `all`: a line 3 px wide, 8.75 noise SDs high, on a ground of 30: axis 1.00, width 3.06 px, ground 0. The same
  scene 26 grey levels brighter: width 7.4 px and 15 % of the empty ground marked. At 0.6 of its gain: 17 % of the
  axis. **The rule returns the planted line only at the grey scale it was fitted at.**
- `thick`: bright lines 2 / 3 / 5 / 8 px wide at half height come back as strokes of 3.4 / 5.0 / 5.8 / 8.5 px
  (120 grey levels high) and 3.7 / 4.9 / 6.9 / 10.7 px (60 high) by his code, and the same to 0.02 px for the first
  three by mine: the choice comes back, the stroke does not; it
  is the width at a grey level of the picture (mean + 0.2 SD), 1.4 to 2.9 px more than the width at half height.
- `thin`: a line with a step of 2.3 SD is traced whole, one of 1.0 SD in 41 to 43 % of its length (dashes at the
  cut), one of 0.65 SD not; nothing on empty ground. Comes back.
- large2 (his code): lines 3 / 5 / 8 px wide get 3.0 / 5.0 / 7.0 px (asked 2.5 / 4.5 / 7.5). Comes back.

### 2.3 The sets (task 3)
- `g1_units_svc`, `g1_sprouts_svc`, `g1s_units_svc`, four pictures each, labels made again from picture and truth:
  `all` 0 pixels differ in 12 of 12; `thick` Dice 0.996 to 0.999 with the file; `thin` 0.986 to 0.996 of the file's
  line pixels within a pixel of mine. Deep (`g1_units_dvc`, `g1_sprouts_dvc`, `g1s_units_dvc`, four pictures each, my
  own zone finder): 0.954 to 1.000 of my lines within a pixel of a file's line, no file pixel off the truth or
  inside my zone; the files hold 5 to 30 % more line, further out, because their zone is not mine.
- All 18 sets: 96 of 96 pictures are the source picture byte for byte; the two lumen sets carry round 2's large2
  labels byte for byte.
- Label statistics against the real training parts, my measures (pixel shares): every stated ratio holds. The
  fitted sets hold more than the real labels (units / sprouts: thick 0.190 / 0.171 against 0.157; line pixels 1.40 /
  1.42 times, off thick 1.45 / 1.68 times; deep lines 1.24 / 1.44 times); the stricter variant holds them (thick 0.150, lines 0.93 times); the old labels
  held 1.8 (lines) and 2.5 times (deep lines). From `all` the truth takes 0 to 4 pixels a picture: a true centre line or
  lumen lies within a pixel of 77 to 89 % of all pixels.
- Grey scale: Giarratano's training regions mean 70.0, SD 49.5, share of 64 or more 0.468 (SD between regions
  0.093); rendered units 64.9, 54.4, 0.448 (SD between pictures 0.017); sprouts 70.2, 51.6, 0.513. The present
  renderer is near enough for the absolute cut; the real regions differ three to five times more among themselves.

### 2.4 The readings (task 4)
- **43 networks read again from their weights** (the 30 of stage 2's queue, 13 of the transfer experiment on the
  same pictures), with a U-Net written in numpy and scores of my own: every record came out. My reading had all
  30 records of the queue (the last written 01:19:05).
- **Spread between trainings.** Mask tests: 0.0 to 0.2 at the networks' own thresholds, except where two trainings
  of a set picked different thresholds on its nine simulated validation pictures (`g1_sprouts_svc` on Giarratano:
  0.868 and 0.861; `r2_sprouts_all_svc` there: 0.843 and 0.839; `g1_sprouts_inner`: 0.843 and 0.848); 0.0 to 0.3 at
  the graders' fraction. Deep: 2.2 to 6.6 at their own thresholds.
- **Label or threshold.** Every difference above is given with the threshold set by a real number, three ways: the
  graders' fraction over the development part; the threshold fitted on the real training part and read on the
  validation part; each network at its best threshold of the grid. They give the same ordering everywhere, and on
  ROSE-1 superficial and OCTA-500 the same differences to 0.3. "Would the old label with its
  threshold moved do the same?": on ROSE-1 superficial it does better (0.699 to 0.706 against 0.686 to 0.696); on
  OCTA-500 the pilot's label with its threshold moved equals the picture form (0.836 against 0.837 to 0.845) and
  stays 4 points under the lumen form.
- **The amount in the label, ROSE-1 superficial, five labels on the same pictures** (label holds of a picture; own
  threshold; graders' fraction; validation part with the threshold fitted on the training part):
  looser 0.315; 0.641; 0.676; 0.658 - old 0.317; 0.673; 0.699; 0.679 - fitted 0.251; 0.682; 0.687; 0.666 -
  wandering 0.252; 0.686; 0.690; 0.668 - stricter 0.190; 0.692; 0.695; 0.675. The row follows the amount (5 points
  from looser to stricter). At one real amount the stricter label is still the better one (30 of 30 pictures
  against the fitted one), and the old label is 2.3 points ahead of the looser one, which holds as much, in 30 of 30
  pictures: at equal amount of label the rule of the picture teaches worse than the old label.
- **Does a network do its rule on real pictures?** Dice of the network's marks with the marks of the rule itself
  on the 30 real development pictures (my implementation): ROSE-1 superficial 0.82 to 0.83 (a network of the old
  label 0.77); Giarratano 0.95 to 0.96 (0.97 at the rule's amount; old label 0.88). With the graders the same networks have
  0.68 and 0.86, the rule itself 0.66 and 0.87. Stage 2's sentence "the pictures carry the rule over" stands, now
  measured. On Giarratano's validation regions the network loses 3 points of agreement with its rule at its own
  threshold and none at the rule's amount (it marks 0.431, the rule 0.406): it cannot know an absolute grey of a
  picture that the harness hands it standardised.
- **The filter.** Its parameters were searched on real training pictures with their labels (21, 25, 10, 30
  pictures), so its validation number is held out and its development number is not; stage 2 gives both and names
  the first optimistic. Like for like on the validation part: Giarratano 0.848 against 0.832 to 0.843 (own
  thresholds) and 0.841 to 0.849 (threshold fitted on the training regions); ROSE-1 superficial 0.719 against 0.651
  to 0.673 (the looser variant 0.619); OCTA-500 0.802 against 0.832 to 0.841 (picture form) and 0.874 to 0.877 (lumen form); deep 0.353 to
  0.366 against 0.58 to 0.66. No ordering changes when the network is given one real number too.
- Stage 2's planted marks on real training labels come out (thick alone 0.884 against the label that the harness
  scores; a pixel of stroke on every side 0.749 with the lines exact; OCTA-500, a pixel wider on one side 0.877).

### 2.5 What a network of the new labels gets wrong on real pictures (task 5)
At the record's threshold, development part, one training each (`out/errors__*.json`).
- **ROSE-1 superficial (`g1_units_svc`; in brackets the old label's network).** Missed: 27.8 % (22.3 %) of the
  label. By brightness of the label pixel (grey in SDs of the picture above its mean): below the mean 98 % (84 %),
  which is 16 % of the label; 0 to 0.5: 58 % (45 %); 0.5 to 1: 20 % (14 %); 1 to 1.5: 6 % (3 %); above 2: 0.1 %.
  By the stroke the pixel belongs to: 1 to 2 px 41 % (33 %), which is 55 % of the label; 3 to 4 px 12 % (9 %);
  5 px and more 6 % (6 %). Whole vessels missed (centre line of the label with no mark within 2 px): 9.4 %
  (8.5 %), all in strokes of 1 to 2 px. thick missed 16.7 % (11.8 %); hand-drawn lines off thick with no mark
  within a pixel 30 % (27 %): 83 % at z 0 to 0.5, 45 % at 0.5 to 1, 17 % at 1 to 1.5. Outside the label: 35.5 %
  (40.5 %) of the marks; 18 % of all marks lie within a pixel of the label (stroke), 6 % at 1 to 2 px, 11.6 %
  (13.0 %) further (vessels the graders did not take). By brightness of the mark, off the label: 52 % at z 0.5 to
  1, 42 % at 1 to 1.5, 28 % at 1.5 to 2, 10 % above 2. In the 32 px at the border 39 % of the marks are off the
  label, inside 33 %; the graders mark 0.181 of that frame and 0.206 inside, the network 0.226 and 0.217.
- **Giarratano (`g1_units_svc`).** Missed 9.8 %: 57 % of the label below the picture's mean (16 % of the label),
  3 % at z 0 to 0.5, nothing above; whole vessels 0.5 %. Outside 16.4 % of the marks, 13.8 % within a pixel, 1.1 %
  further than 2 px; 47 % of the marks below the mean grey are off the label.
- **OCTA-500 (picture form; in brackets the lumen form).** Missed 18.1 % (13.5 %). Whole vessels 21.0 % (12.7 %):
  of strokes 1 to 2 px wide 29.5 % (17.8 %), of wider ones 0.3 % (0.1 %); by brightness of the vessel 74 % (47 %)
  at z 1.5 to 2 and 15 % (8.5 %) above 2. Outside 13.7 % (10.8 %) of the marks, nearly all within a pixel of the
  label; further than 2 px 0.6 % (1.0 %): neither marks vessels the graders did not.
- **ROSE-1 deep (`g1_units_dvc`, seed 1; in brackets the old label).** Lines with no mark within 3 px 28 % (24 %),
  flat in brightness above z 1; marks further than 3 px from a line 24 % (49 %); 82 % (60 %) of the marks inside
  the zone the graders traced in; of the marks off the lines 46 % (62 %) lie more than 30 px outside that zone;
  length of marks over length of lines 0.92 (1.72).

## 3. What does not stand

1. **"The hypothesis does not hold" (stage 2, section 1) as a verdict on the hypothesis.** What was trained are
   labels by these rules, and the rules do not mark what the graders mark: on ROSE-1 superficial the rule's own
   marks have Dice 0.66 with the graders' label, the best filter 0.72 to 0.74. A network taught such a label does
   the rule on real pictures (0.82 to 0.97 with the rule's own marks) and so scores what the rule scores, give or
   take two points (measured for ROSE-1 superficial and Giarratano; on OCTA-500 the network is 7 points above its
   rule's own 0.77, because it marks whole vessels where the rule marks pieces, and I did not measure its agreement
   with the rule there). For ROSE-1 superficial the outcome was fixed before a training ran. Shown: these rules do
   not close the gap. Not shown: that a label which marks what a grader marks would not. The one label of that kind
   that exists, large2 carried to the lumen through the renderer, is the one that gained 4 points.
2. **The rules as they are written.** Three of five stated results do not come out of the text of
   `rules_answer.md` (table in 2.2): what joins two centre-line pixels decides a quarter of `thick`; which centre
   lines and which width `apparent.py` takes decide large2; and "0.35 of the plateau" is 0.35 of the grey of the
   wide vessels (the judge's V, or the 99.5th percentile), which the answer does not say: read as 0.35 of the
   picture's median it gives a zone of half the radius and a deep rule 20 points worse.
3. **"None depends on how the renderer draws a vessel" (stage 1; coordinator's note 3).** Three parameters do:
   T_ALL (an absolute grey; planted case above), the level of the deep zone (it hangs on the brightest vessels of
   the deep picture), and LEVEL_THICK through the picture's own mean and SD (the stroke of `thick` is the width at
   that level, not at half height). And the amount that every rule in SDs of the picture marks moves with the
   renderer: large2 read from the picture starts at 23 to 24 um of lumen on the form "all" where the lumen cut,
   set on the form "loss", is 18.2 um. My list is in section 5.
4. **The cells of the two deep variants in stage 2's tables of 01:20** (section 0), and with them the words "yes,
   down" and "the sign does not hold at the graders' fraction" in those rows.
5. **"A label read from the picture moves the row in every kind" (stage 2, summary).** With the second trainings
   the deep row of the sprouts pictures is not up in every pairing (-2.0 to +4.9), and the +9.7 of the units
   pictures is the end of the threshold grid (+0.6 with the threshold free). Stage 2's own tables of 01:20 say so;
   its text is of 13 trainings.

## 4. Faults

Severity: A the conclusion does not follow; B wrong number; C weak evidence; D minor.

| | fault | evidence | remedy |
|---|---|---|---|
| A | Stage 2: from "these labels did not help" to "the hypothesis does not hold" | rule with graders 0.66 (ROSE-1 superficial; filter 0.72 to 0.74), 0.87 (Giarratano); network with its rule 0.82 to 0.83 and 0.95 to 0.97, with the graders 0.68 and 0.86 (`out/net_vs_rule.json`) | say "labels by these rules"; if the hypothesis is to be tested, a label whose choice follows the graders and whose marks are drawn from the truth (what large2 by lumen is); that needs the experiment's rule on the truth changed, which is the coordinator's decision |
| A | Stage 2, tables of 01:20: the deep variants read as an effect of the ring ("yes, down"; -68.2, -69.6, -59.1, -62.4 points) | the two networks have a ceiling: 6.3 % and 3.7 % of the pixels at exactly the highest output (0.7516, 0.8003); `g1l_units_dvc` scores 0.60 on its own validation pictures (others 0.81 to 0.93) (`out/ceiling.json`; stage 2's own histograms) | empty the cell of `g1l_units_dvc`, write 0.702 / 0.641 for `g1s_units_dvc`; train both again with another seed; let the reading step refuse a network whose marked fraction jumps past the target |
| B | Stage 1: three rules do not come out of their text | `thick` 0.653 instead of 0.704 (marked 0.116 instead of 0.157); large2 0.665 instead of 0.770; deep 0.608 / 0.463 instead of 0.833 / 0.706 (`out/rules_on_real_*.json`, `deep_on_real.json`, `diag_*.json`) | write down the joining of the tracer, the candidates and widths of `apparent.py`, the zone finder with its level; or make the code the rule and ship reference pictures with their labels |
| B | Stage 1: "every parameter is a number of the graders; none depends on the renderer" | planted: 26 grey levels brighter, `all` marks 15 % of empty ground and a 3 px line 7.4 px wide; zone at 0.35 of the median: half the radius; thick strokes 1.4 to 2.9 px over the half-height width | section 5: three parameters and all amounts go on the list "read again after the renderer changes" |
| B | Stage 2, summary: "moves the row in every kind"; deep +5.3 and +11.9 / +2.2 | 30 trainings: sprouts -2.0 to +4.9; units +0.6 (-3.5 to +4.6) with the threshold free | take the sentence out; the deep row needs a grid beyond 0.95 or the best threshold beside it |
| C | Stage 1: the planted test of the stroke of `thick` cannot fail (it holds the stroke against the width at the rule's own level) | my planted lines; on the sets the strokes are 0.3 px wider than the graders' (his measure 2.86 against 2.57; mine 3.27 against 2.97), and on ROSE-1 a pixel of stroke on every side costs 25 points of Dice | a planted test against the width at half height at several heights; fit the stroke as large2 does (look less a margin) |
| C | Stage 1: the amount term of the fits is a length that counts links between pixels, so broken lines look shorter | the deep rule's lines are 1.24 times the graders' line pixels on the training pictures (validation 1.42) where the answer has 1.03 (1.29) by length; superficial lines 1.06 against 0.98 | fit the amount by the area that the harness scores (lines grown by a pixel) |
| C | Stage 1: the deep rule on the validation part | 0.80 to 0.67 by my measure (0.83 to 0.71 by his); five pictures: [Left out of this copy: five numbers of single pictures of ROSE-1.] | cannot be mended on ROSE-1 without the test folder; say that the deep rule is read on five pictures |
| C | Stage 2: variants with one training; deep sets with two that lie 2.2 to 6.6 apart; a training can end in a ceiling | section 0; wandering lines +0.3 to +0.4, in sign only | three trainings for every deep set; a second for every variant |
| C | Stage 2: "the network does what its rule does" was read off two Dice numbers with the graders | measured here for ROSE-1 superficial and Giarratano; not for deep and large | the same measurement for the deep and the large rule |
| C | Both: the validation parts of ROSE-1 and Giarratano are not clean for the PICTURES (the renderer was fitted on all 30 scans and regions; `transfer/verify.md`, point 4) | not checked by me | say so beside every validation number of these two sets |
| C | Stage 1: the one use of the truth takes next to nothing away | 0 to 4 pixels a picture; a true vessel lies within a pixel of 77 to 89 % of all pixels | a narrower truth (the vessels this picture shows above its noise) if the step is to do anything |
| D | Stage 2: "two trainings lie 0.0 to 0.4 apart" on the mask tests | new sets up to 0.75 at their own thresholds (threshold picked on nine simulated pictures) | give the spread at one threshold too (0.0 to 0.3) |
| D | Stage 1: cl-F1 with a square of 3 px | 3 to 4 points above the harness's circle (thin 0.881 / 0.843, deep 0.833 / 0.799) | said by him; use the harness's measure |
| D | Stage 1: "the front end is fitted to nothing"; the hash of `make_sets.py` in `meta.json` | the front end was changed twice after the first fits on training pictures (his log, 20:26, 20:32); the file on disk is not the version that wrote the labels (his log, 21:35) | word it as it was; keep the version that wrote the labels |
| D | Stage 2: "no capillary label can raise" ROSE-1's Dice; "one pixel beside 0.855"; tags `g1old_*`; the text is of 13 trainings | lines exactly in place raise 0.884 to 1.0, a pixel beside lowers it to 0.844 (mine); the rest as he says himself | write the text again from the 30 records |

## 5. Which parameters stay, and which must be read again when the renderer changes

- **Numbers of the graders, in units of the picture, that stay, together with the measuring code they were fitted
  with** (another front end gives other labels at the same numbers): Z_HI 1.5 and Z_LO 1.375, S_THIN 1.25, L_THIN 8
  px, REACH_THICK 2.25 px (ROSE-1 superficial); S_DEEP 1.5, D_RING 25 px (ROSE-1 deep); Z_STAR 1.61 and the margin
  of 0.51 px (OCTA-500, the set maker's `apparent.py`).
- **To be read again after every change of the renderer:**
  T_ALL = 64 (an absolute grey: check that the share of pixels of 64 or more on rendered superficial pictures is
  that of Giarratano's training regions, 0.47);
  the level of the deep zone (0.35 of the grey of the wide vessels, or of the 99.5th percentile, of the deep picture);
  LEVEL_THICK 0.2 SD (the stroke that it draws moves with the mean and SD of the picture);
  the lumen cut of 18.2 um and the width model (18.89 um, 0.904) of the lumen form of large2, which is the label
  that scores best: set again by the set maker's procedure on pictures of the form that is trained on;
  and, for every rule, the AMOUNT it marks on rendered pictures against the real training labels (now 1.1 to 1.7
  times for the capillary-level labels; large2 read from the picture marks 0.73 of the graders' skeleton length).
- The truth maps that the removal needs must come with every picture.

## 6. Before the label rules go into the specification

1. **Large vessels:** the lumen form of large2 goes in, with its calibration by the picture rule written down as a
   procedure; the form read from the picture stays a measuring instrument (it is what sets the cut), not a label.
2. **`all`:** the grey cut may go in (a point in the row, no loss anywhere), with the check of the grey scale of
   section 5 and the sentence that the harness standardises pictures, so a network cannot use the absolute grey.
3. **`thick` and `thin`:** not yet. Keep the old labels on ROSE-1 superficial until a label is ahead of them at a
   threshold set by a real number; the nearest is the stricter variant (-0.3). Second trainings of the variants first.
4. **Deep:** not yet. Three trainings per set, a threshold grid beyond 0.95, the check for a ceiling, both
   variants trained again, the zone finder written down. The few-label test will say more than the rows do.
5. **The rules as text:** the three front-end pieces written down or shipped as code with reference pictures and
   their expected labels; the planted test of the `thick` stroke replaced; amounts fitted by area.
6. **The border:** ROSE-1's graders mark less in the 32 px at the border (0.181 against 0.206) and the networks more
   (0.226); it is in no rule. A variant, if ROSE-1 superficial stays a target.
7. **Stage 2's tables and text** corrected (section 0; fault table), before anything else is chosen from them.

## 7. What I took over, and the limits of this check

- **Taken over.** The first sitting (00:13 to 00:58, cut by the restart) had logged tasks 1 to 4 and had read 31 networks
  again (its log says 34; 31 files exist).
  I loaded every file it left (50 JSON files, none cut short), logged what it had run and not logged (the planted
  marks, the errors of seven networks), ran what it had written and not run (`net_vs_rule.py`), and did not run
  again what was logged. From the second sitting: twelve more networks, the deep rule on set pictures and on real
  pictures, the hashes of all sets, the table of all pairs with block C, the ceiling.
- My network is a numpy copy of the harness's U-Net read from the weight files; it agrees with every record, and
  it is not the harness. Scores are mine (Dice; cl-F1 at 3 px with a circle).
- Three of my five readings of the rules did not reproduce; for those the stated numbers are confirmed by the
  colleague's own code scored by my measure (a diagnosis that imports his code), not by independent code.
- Sets: 12 superficial and 12 deep pictures recomputed (the deep ones with a zone of my own, so "consistent
  with", not "equal"); the `large` labels of the inner sets were held against their sources by hash only.
- Not checked: his measurements of what graders mark (the curves by brightness and width, line ends, offsets, the
  border reading); that the cost was written before the first fit (the log and the file times agree; a log can be
  edited); the transfer verification's finding about the renderer and the validation parts; why two trainings
  ended in a ceiling.
- The validation parts were read by me too (networks; Giarratano's cut; the deep rule by his code): readings,
  nothing fitted. They are small: 9 regions, 5 and 5 pictures, 10 eyes.
- The errors of section 2.5 are of one training each, OCTA-500 on every third eye.
- No significance test was made; I give pairings, spreads and counts of pictures. No composite score.
- Everything was read by me, an AI model, and by nobody else.

## 8. Files

- This check: `octa/grader/verify/verify_answer.md`, `log.md`, `code/` (`vlib.py`, `myrules.py`, `rescore.py`,
  `verdicts.py`, `verdicts2.py`, `errors.py`, `net_vs_rule.py`, `sets_check.py`, `deep_check.py`,
  `deep_on_real.py`, `diag_front.py`, `diag_large.py`, `diag_deep.py`, `planted.py`, `planted_theirs.py`,
  `label_planted.py`, `ceiling.py`, `rules_on_real.py`), `out/` (`rescore__*.json` for 43 networks,
  `verdicts.json`, `verdicts2.json` and `.txt`, `errors__*.json`, `net_vs_rule.json`, `ceiling.json`,
  `sets_recompute.json`, `sets_statistics.json`, `deep_recompute.json`, `deep_on_real.json`, `diag_*.json`,
  `set_hashes.json`, `planted*.json`, `label_planted.json`, `grey_scale.json`, `rules_on_real_*.json`).
- Image-like files derived from ROSE: none of mine. Under `octa/restricted/grader/` lie the four PNG files of
  stage 1 (`look_rose1_train_01.png`, `look_rose1_train_13.png`, `look_rule_svc_train_01.png`,
  `sheet_rules_on_rose1_training.png`), unchanged. Stage 2's `runs/out/rescore/hist__*.npz` hold counts of
  network outputs per picture, no pixels.
