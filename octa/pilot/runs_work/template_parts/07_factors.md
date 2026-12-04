## 5. The factors

Each line is one set minus another on the same development images (the same 32 eyes and 128
acquisitions on the simulated side). Two sets have two seeds; every other comparison is one training
against one, and section 4 says how little that can be worth. The last column is the share of pixels
that each network marks. No line of this section is a choice between designs or instruments: both
instruments are superseded.

{{T('pairs')}}

### 5.1 Capillaries against trees only

- Picture-plane instrument, units_export_svc minus trees_export_svc, two seeds each. OCTA-500:
  {{EP('units_export_svc', 'trees_export_svc', 'octa500_3m', 0)}} points with seed 0 and
  {{EP('units_export_svc', 'trees_export_svc', 'octa500_3m', 1)}} with seed 1 (mean
  {{EP('units_export_svc', 'trees_export_svc', 'octa500_3m')}}; the set with capillaries is better on
  {{EN('units_export_svc', 'trees_export_svc', 'octa500_3m', 0)}} and
  {{EN('units_export_svc', 'trees_export_svc', 'octa500_3m', 1)}} eyes). ROSE-1 superficial:
  {{EP('units_export_svc', 'trees_export_svc', 'rose1_svc', 0)}} and
  {{EP('units_export_svc', 'trees_export_svc', 'rose1_svc', 1)}} (mean
  {{EP('units_export_svc', 'trees_export_svc', 'rose1_svc')}}; better on
  {{EN('units_export_svc', 'trees_export_svc', 'rose1_svc', 0)}} and
  {{EN('units_export_svc', 'trees_export_svc', 'rose1_svc', 1)}} images). The sign holds in both seeds on
  both tests; the size does not: the two seeds give
  {{pts(pair('units_export_svc', 'trees_export_svc', 'octa500_3m')['difference_range_between_seeds'])}}
  points apart on OCTA-500 and
  {{pts(pair('units_export_svc', 'trees_export_svc', 'rose1_svc')['difference_range_between_seeds'])}} on
  ROSE-1, because the trees-only set is the unsteady one (section 4). On OCTA-500 the label rule is the
  same for the two sets, so the difference is the picture; on ROSE-1 it is picture and label (the
  trees-only label holds no capillary line).
- Thin-volume instrument, one training each. units_physics_svc minus trees_physics_svc:
  {{EP('units_physics_svc', 'trees_physics_svc', 'octa500_3m')}} points on OCTA-500 and
  {{EP('units_physics_svc', 'trees_physics_svc', 'rose1_svc')}} on ROSE-1 superficial: nothing, by the
  spread of section 4. mesh_physics_svc minus trees_physics_svc, the pair made from one network:
  {{EP('mesh_physics_svc', 'trees_physics_svc', 'octa500_3m')}} (better on
  {{EN('mesh_physics_svc', 'trees_physics_svc', 'octa500_3m')}} eyes) and
  {{EP('mesh_physics_svc', 'trees_physics_svc', 'rose1_svc')}} (better on
  {{EN('mesh_physics_svc', 'trees_physics_svc', 'rose1_svc')}} images): larger than any distance between two
  seeds seen in this run, against the capillaries, and without a second training on either side.
- The sign on OCTA-500 is made by the operating point of section 6, not by what the capillaries are
  worth: at the graders' number of pixels the set with capillaries is ahead in all three pairs, by
  {{pts(x('units_export_svc', 'octa500_3m', 'break_even_dice') - x('trees_export_svc', 'octa500_3m', 'break_even_dice'))}}
  points (picture plane, units; {{pts(x('units_export_svc', 'octa500_3m', 'break_even_dice', 1) - x('trees_export_svc', 'octa500_3m', 'break_even_dice', 1))}}
  with seed 1), {{pts(x('units_physics_svc', 'octa500_3m', 'break_even_dice') - x('trees_physics_svc', 'octa500_3m', 'break_even_dice'))}}
  (thin volume, units) and {{pts(x('mesh_physics_svc', 'octa500_3m', 'break_even_dice') - x('trees_physics_svc', 'octa500_3m', 'break_even_dice'))}}
  (thin volume, mesh). What the capillaries teach is what a large vessel is not: the networks of the
  sets with capillaries put {{XRPC(CAP, 'octa500_3m', 'marked_not_labelled_line_share', digits=1)}} of their centre
  line away from a labelled vessel, the two trees-only networks
  {{XPC('trees_export_svc', 'octa500_3m', 'marked_not_labelled_line_share', digits=1)}} and
  {{XPC('trees_physics_svc', 'octa500_3m', 'marked_not_labelled_line_share', digits=1)}} (section 8). What they cost is
  recall: the same networks leave {{XRPC(CAP, 'octa500_3m', 'labelled_missed_line_share')}} of the labelled
  lines out, the trees-only ones {{XPC('trees_physics_svc', 'octa500_3m', 'labelled_missed_line_share')}} and
  {{XPC('trees_export_svc', 'octa500_3m', 'labelled_missed_line_share')}}.
- Giarratano (picture plane, one training each): {{EP('units_export_svc', 'trees_export_svc', 'giarratano')}}
  points. This is no measure of how well capillaries are drawn: the trees-only label holds none, and the
  null set, which has curves and no anatomy, scores what the set with capillaries scores.

### 5.2 The thin twigs: mesh against mesh without twigs under 12 um (thin volume)

- OCTA-500: {{EP('mesh_physics_svc', 'meshnotwigs_physics_svc', 'octa500_3m')}} points for the set with
  twigs (better on {{EN('mesh_physics_svc', 'meshnotwigs_physics_svc', 'octa500_3m')}} eyes;
  {{pts(x('mesh_physics_svc', 'octa500_3m', 'break_even_dice') - x('meshnotwigs_physics_svc', 'octa500_3m', 'break_even_dice'))}}
  points at the graders' number of pixels). ROSE-1 superficial:
  {{EP('mesh_physics_svc', 'meshnotwigs_physics_svc', 'rose1_svc')}} (better on
  {{EN('mesh_physics_svc', 'meshnotwigs_physics_svc', 'rose1_svc')}} images).
- One training each, the signs differ between the two tests, and both sizes are inside what two
  trainings on one set can differ by (section 4). The `large` labels of the two sets are the same
  files, so on OCTA-500 the difference is the picture alone. Read: the twigs under 12 um change
  nothing that this run can see; if they change anything, it is about a point.

### 5.3 Capillary design: units against mesh (thin volume)

- units_physics_svc minus mesh_physics_svc: {{EP('units_physics_svc', 'mesh_physics_svc', 'octa500_3m')}} points
  on OCTA-500 (better on {{EN('units_physics_svc', 'mesh_physics_svc', 'octa500_3m')}} eyes) and
  {{EP('units_physics_svc', 'mesh_physics_svc', 'rose1_svc')}} on ROSE-1 superficial (better on
  {{EN('units_physics_svc', 'mesh_physics_svc', 'rose1_svc')}} images). On OCTA-500 most of it is again how
  much is marked ({{X('units_physics_svc', 'octa500_3m', 'pred_fraction')}} against
  {{X('mesh_physics_svc', 'octa500_3m', 'pred_fraction')}} of the pixels): at the graders' number of pixels
  {{pts(x('units_physics_svc', 'octa500_3m', 'break_even_dice') - x('mesh_physics_svc', 'octa500_3m', 'break_even_dice'))}}
  points remain. On ROSE-1 the three readings agree, and the difference stays.
- One training each. Both sizes are above the largest distance between two seeds seen in this run
  ({{pts(SEEDR('trees_export_svc', 'octa500_3m'))}} and {{pts(SEEDR('trees_export_svc', 'rose1_svc'))}} points),
  and the sign is the same on every eye and image; that makes the difference likely, not established.
  What it would be a difference of is not separated here: in the thin-volume pictures a design also
  brings its own layer model and with it another background (check, section 5), and the two designs'
  `thick` and `thin` labels hold different vessels. The patterns are being redesigned.

### 5.4 Instrument: picture plane against thin volume

- OCTA-500, the one test with one label rule for both, one training each (seed 0): units_export_svc
  minus units_physics_svc {{EP('units_export_svc', 'units_physics_svc', 'octa500_3m')}} points;
  trees_export_svc minus trees_physics_svc {{EP('trees_export_svc', 'trees_physics_svc', 'octa500_3m')}}.
  With capillaries the two instruments are level. For trees alone the thin volume is ahead by less than
  the two seeds of trees_export_svc differ, and section 8 shows what its network does to get there:
  it marks capillary clumps as well as vessels, which happens to pay on this label.
- ROSE-1 superficial, where each instrument brings its own label policy: units
  {{EP('units_export_svc', 'units_physics_svc', 'rose1_svc')}} points (better on
  {{EN('units_export_svc', 'units_physics_svc', 'rose1_svc')}} images), trees
  {{EP('trees_export_svc', 'trees_physics_svc', 'rose1_svc')}}. Picture and label together.
- ROSE-1 deep (the pilot's ring rule, one training each): units_export_dvc minus units_physics_dvc
  {{EP('units_export_dvc', 'units_physics_dvc', 'rose1_dvc')}} points of cl-F1@3 (section 3.4, section 8).

