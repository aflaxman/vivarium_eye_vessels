## 2. How to read the rows

- **Development parts.** A network trained on simulated pictures has seen no real label, so the real
  training and validation parts are unseen data for it: {{NIMG('octa500_3m')}} eyes of OCTA-500,
  {{NIMG('rose1_svc')}} images of each ROSE-1 slab, {{NIMG('giarratano')}} regions of Giarratano. No test
  part was read.
- **The bar** (`eval/results_dev.md`): the best classical filter, the U-Net trained on the null set
  (random bright curves, no anatomy), the U-Net trained on the earlier public simulator's set (Kreitner
  et al. 2024), and for orientation the U-Net trained on all real labels, which has a score on the
  validation part only. The filter's parameters were searched on images of the training part: its score on
  the whole development part is optimistic, its score on the validation part is clean but rests on
  {{NIMG('octa500_3m', 'val')}} eyes, {{NIMG('rose1_svc', 'val')}} images and {{NIMG('giarratano', 'val')}}
  regions.
- **Home ground.** The label rules of the prototypes and of the pilot were fitted on training parts (and
  some on more: next point), so the training parts, {{NIMG('octa500_3m', 'train')}} of the
  {{NIMG('octa500_3m')}} eyes and {{NIMG('rose1_svc', 'train')}} and {{NIMG('giarratano', 'train')}} of the
  30 images and regions, are home ground for them. The Giarratano labels mark
  {{LF('giarratano', 'train')}} of the training part and {{LF('giarratano', 'val')}} of the validation part:
  a rule that suits the one suits the other less.
- **ROSE-1 is not "no real test image was used".** The check of the sets found (`pilot/check.md`, section
  5): both instruments' AngioVue presets were fitted on statistics of all 39 ROSE-1 pictures of each slab,
  the 9 test pictures of the harness among them, and the prototypes' own label constants on all 39 ROSE-1
  labels (thin volume: also on all 55 Giarratano labels). The sentence holds for OCTA-500 only. It stands
  again above each ROSE-1 table.
- **Label policies.** Only `labels/large` (OCTA-500) is one rule for both instruments. `all`, `thick` and
  `thin` are each prototype's own policy: a difference between the instruments on Giarratano and ROSE-1 is
  a difference of picture and label. The thin-volume labels mark more than its pictures show. The deep
  label is the pilot's ring rule, which by the check traces 2.6 to 3.3 times what the graders traced and,
  grown by a pixel as the harness trains it, fills 75 to 86 % of its ring (real: 38 %): a deep row says
  whether a network finds the ring, not how good a design or an instrument is.
- **OCTA-500 shows another slab.** The sets show the superficial slab, the test images the projection from
  the inner limiting membrane to the outer plexiform layer (both plexuses). The harness writes the warning
  into every record ("{{REC('units_export_svc', 'octa500_3m', 'warnings')[0]}}"). The mismatch is the same for
  every set of the pilot and does not hold for the earlier simulator, whose set is a projection of both.
- **Spread between trainings.** Most rows are one training. The bar has three, three, two and one seeds;
  the null set's seeds differ by up to {{NULL_RANGE()}} points; the two prototype sets with a second seed
  are in section 4. The protocol's yardstick is that a difference under a point between two sets (two
  points against the null row) is nothing; section 4 shows that for sets like these a point is not
  enough.
- **One network, one length of training.** Every row is the small U-Net
  ({{REC('units_export_svc', 'octa500_3m', 'parameters')}} parameters) after
  {{REC('units_export_svc', 'octa500_3m', 'steps')}} steps of batch {{REC('units_export_svc', 'octa500_3m', 'batch')}}
  on the {{REC('units_export_svc', 'octa500_3m', 'n_sim_train')}} training pictures of a set (29 eyes), with
  the threshold taken from its {{REC('units_export_svc', 'octa500_3m', 'n_sim_select')}} validation pictures
  (three eyes).

