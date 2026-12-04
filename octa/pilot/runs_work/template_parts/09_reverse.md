## 7. The reverse test: networks trained on real labels read the simulated pictures

The harness's U-Net was trained on real labels, once on the Giarratano training part (every visible
vessel; {{RT('giarratano', 'n_train')}} regions, {{RT('giarratano', 'steps')}} steps) and once on the
OCTA-500 training part (large vessels; {{RT('octa500_3m', 'n_train')}} eyes, {{RT('octa500_3m', 'steps')}}
steps), with the harness's own training function and the settings of its rows "all real labels" (seed
0, learning rate {{RT('octa500_3m', 'lr')}}, window and standardisation of the test, threshold from the
real validation part). The test parts were not loaded; ROSE was not used. Each network was then
applied to all 128 pictures of each of the six superficial sets of stage i and scored by the harness's
`metrics.score` against the set's own label of the same policy (`runs_work/reverse_test.py`).

Are they the harness's networks? Compared with its records of the rows "all real labels":
{{REVERSE_SAME()}}.

A picture that such a network reads as it reads real ones is, for that network, in the distribution of
the real ones. The yardstick is the network's score on real images that it has not seen: the validation
part, first row of each table.

### 7.1 The network of OCTA-500 (large vessels), whole pictures, against `labels/large`

{{T('reverse_octa500')}}

- On real images that it has not seen the network scores {{RT('octa500_3m', 'dice')}} (cl-prec@3
  {{RT('octa500_3m', 'cl_precision')}}, cl-rec@3 {{RT('octa500_3m', 'cl_recall')}}; it marks
  {{RT('octa500_3m', 'pred_fraction')}} of the pixels, the graders {{RT('octa500_3m', 'label_fraction')}}). On
  the simulated pictures it scores {{VR('octa500_3m', SVC6, 'dice')}} against the sets' own `large` label:
  none of the six sets is read as real pictures are.
- What it does there: it finds the labelled vessels (cl-rec@3 {{VR('octa500_3m', SVC6, 'cl_recall')}}) and
  goes on where the label stops. It marks {{VR('octa500_3m', SVC6, 'pred_fraction')}} of a picture where
  the label marks {{VR('octa500_3m', SVC6, 'label_fraction')}};
  {{f"{100 * min(v('octa500_3m', n, 'far_line_share') for n in SVC6):.0f} to {100 * max(v('octa500_3m', n, 'far_line_share') for n in SVC6):.0f} %"}}
  of its centre line has no labelled large vessel within 3 px, and that part lies on vessels of the
  picture, not on background: on vessels of the set's own thick label or, in the thin-volume pictures,
  of the rest of its `all` label; {{f"{100 * max(v('octa500_3m', n, 'pred_in_nothing') for n in SVC6):.0f} %"}}
  of its marks or less lie on nothing that any label of the set holds. On the sheets these are the
  continuations and side branches of the labelled vessels.
- Most where there is no capillary bed: in the trees-only pictures it marks
  {{f"{v('octa500_3m', 'trees_export_svc', 'pred_fraction') / v('octa500_3m', 'trees_export_svc', 'label_fraction'):.1f}"}}
  (picture plane) and
  {{f"{v('octa500_3m', 'trees_physics_svc', 'pred_fraction') / v('octa500_3m', 'trees_physics_svc', 'label_fraction'):.1f}"}}
  (thin volume) times the label: every drawn tree vessel on a dark ground looks large to it.
- Least in units_export_svc, where it marks as much as the label
  ({{V('octa500_3m', 'units_export_svc', 'pred_fraction')}} and {{V('octa500_3m', 'units_export_svc', 'label_fraction')}})
  and still agrees with it no better ({{V('octa500_3m', 'units_export_svc', 'dice')}}): among capillaries
  drawn as bright as wide vessels it finds {{f"{100 * v('octa500_3m', 'units_export_svc', 'large_found'):.0f} %"}}
  of the large label and puts {{f"{100 * v('octa500_3m', 'units_export_svc', 'pred_in_thick_not_large'):.0f} %"}}
  of its marks on smaller vessels.
- So a network that has learned the graders' idea of a large vessel disagrees with the sets' `large`
  label by {{pts(rt('octa500_3m')['validation_part_summary']['dice']['mean'] - max(v('octa500_3m', n, 'dice') for n in SVC6))}}
  to {{pts(rt('octa500_3m')['validation_part_summary']['dice']['mean'] - min(v('octa500_3m', n, 'dice') for n in SVC6))}}
  points of Dice more than it disagrees with the graders, in the direction of marking more. That is the same fault seen from the other side as in section 6, where networks taught
  by this label mark too little on real pictures: by the look of the simulated pictures more vessels
  are large than a lumen of 19.8 um allows, because the rule does not look and because both
  instruments draw small arterioles and venules bold (check, section 7).

### 7.2 The network of Giarratano (every visible vessel), against `labels/all`

This network has only ever seen regions of 91 x 91 px, each standardised by its own grey values. A
whole picture of 304 px, standardised as a whole, is not what it was trained on, so each picture was
read as nine tiles of 91 px (a 3 x 3 grid about the middle: the tile at the fovea and eight beside it);
the last column gives the whole pictures for comparison. Of the nine real validation regions,
{{rt('giarratano')['validation_regions_with_the_zone']['n']}} hold the avascular zone.

{{T('reverse_giarratano')}}

- On real regions that it has not seen the network scores {{RT('giarratano', 'dice')}}
  ({{f3(rt('giarratano')['validation_regions_with_the_zone']['dice']['mean'])}} on the
  {{rt('giarratano')['validation_regions_with_the_zone']['n']}} regions with the zone,
  {{f3(rt('giarratano')['validation_regions_beside_it']['dice']['mean'])}} on the
  {{rt('giarratano')['validation_regions_beside_it']['n']}} beside it; cl-F1@1 {{RT('giarratano', 'cl_f1_t1')}}; it
  marks {{RT('giarratano', 'pred_fraction')}} of the pixels, the rater {{RT('giarratano', 'label_fraction')}}).
- units_export_svc is read as real regions are, or more easily: {{V('giarratano', 'units_export_svc', 'dice')}}
  over all tiles ({{V('giarratano', 'units_export_svc', 'dice', 'centre')}} at the fovea,
  {{V('giarratano', 'units_export_svc', 'dice', 'beside_the_centre')}} beside it), cl-F1@1
  {{V('giarratano', 'units_export_svc', 'cl_f1_t1')}}. {{f"{100 * v('giarratano', 'units_export_svc', 'precision'):.0f} %"}}
  of its marks lie on the set's label. Where the two differ, the label is the larger: the network marks
  {{V('giarratano', 'units_export_svc', 'pred_fraction')}} of a tile and the label
  {{V('giarratano', 'units_export_svc', 'label_fraction')}}. A network that has learned the rater's width
  finds the set's `all` label
  {{f"{100 * (v('giarratano', 'units_export_svc', 'label_fraction') / v('giarratano', 'units_export_svc', 'pred_fraction') - 1):.0f} %"}}
  too large. Easy is not the same as real: a clean, closed, bright net is the easiest picture there is
  for this network, and the test cannot see what such a picture lacks (grain, broken capillaries).
- The three thin-volume sets with capillaries are read worse than real regions:
  {{VR('giarratano', ['units_physics_svc', 'mesh_physics_svc', 'meshnotwigs_physics_svc'], 'dice')}}. The
  network finds the wide vessels of the label
  ({{VR('giarratano', ['units_physics_svc', 'mesh_physics_svc', 'meshnotwigs_physics_svc'], 'recall_wide', digits=2)}})
  and {{VR('giarratano', ['units_physics_svc', 'mesh_physics_svc', 'meshnotwigs_physics_svc'], 'recall_capillary_part', digits=2)}}
  of its capillary part; the capillary label that it does not mark lies on pixels darker than the
  mean of the tile (grey {{VR('giarratano', ['units_physics_svc', 'mesh_physics_svc', 'meshnotwigs_physics_svc'], 'grey_z_capillary_missed', digits=2)}}
  sd; {{VR('giarratano', ['units_physics_svc', 'mesh_physics_svc', 'meshnotwigs_physics_svc'], 'grey_z_capillary_found', digits=2)}}
  where it marks). It marks {{VR('giarratano', ['units_physics_svc', 'mesh_physics_svc', 'meshnotwigs_physics_svc'], 'pred_fraction')}}
  of a tile where the label marks {{VR('giarratano', ['units_physics_svc', 'mesh_physics_svc', 'meshnotwigs_physics_svc'], 'label_fraction')}}.
  This is the check's finding (the thin-volume labels mark more than its pictures show) measured by
  another road:
  {{f"{100 * (1 - max(v('giarratano', n, 'recall_capillary_part') for n in ('units_physics_svc', 'mesh_physics_svc', 'meshnotwigs_physics_svc'))):.0f} to {100 * (1 - min(v('giarratano', n, 'recall_capillary_part') for n in ('units_physics_svc', 'mesh_physics_svc', 'meshnotwigs_physics_svc'))):.0f} %"}}
  of that label's capillary part is not there for a network that reads real capillaries well.
- The two trees-only sets are read well beside the fovea
  ({{V('giarratano', 'trees_export_svc', 'dice', 'beside_the_centre')}} and
  {{V('giarratano', 'trees_physics_svc', 'dice', 'beside_the_centre')}}: wide vessels on a dark ground) and
  badly at it ({{V('giarratano', 'trees_export_svc', 'dice', 'centre')}} and
  {{V('giarratano', 'trees_physics_svc', 'dice', 'centre')}}): in a tile that holds next to no vessel
  (the label marks {{V('giarratano', 'trees_export_svc', 'label_fraction', 'centre')}} and
  {{V('giarratano', 'trees_physics_svc', 'label_fraction', 'centre')}} of it) the network marks
  {{V('giarratano', 'trees_export_svc', 'pred_fraction', 'centre')}} and
  {{V('giarratano', 'trees_physics_svc', 'pred_fraction', 'centre')}}: grains of the noise, which a tile
  standardised by its own grey values turns into structure. No real region is as empty.
- Read as whole pictures (last column) the sets with capillaries score
  {{pts(min(v('giarratano', n, 'dice') - v('giarratano', n, 'dice', 'whole') for n in CAP))}} to
  {{pts(max(v('giarratano', n, 'dice') - v('giarratano', n, 'dice', 'whole') for n in CAP))}} points lower
  than as tiles, and the two trees-only sets higher
  ({{V('giarratano', 'trees_export_svc', 'dice', 'whole')}} and {{V('giarratano', 'trees_physics_svc', 'dice', 'whole')}}),
  because their empty middle is then a ninth of a picture and no tile of its own. The network was not
  trained on that reading; the tiles are the like-for-like one.

### 7.3 What the reverse test says

- For the reading "every visible vessel" the picture-plane pictures with capillaries are inside what
  the real-trained network can read, and easier than real ones. The thin-volume sets score lower, and
  what is lost is capillary label on pixels darker than their surroundings: a disagreement with a
  label that marks what the picture does not show, more than a failure to read the picture.
- For the reading "large vessels" none of the six sets agrees with a network that learned from the
  graders: the sets' label stops at a lumen that the pictures do not show.
- Both disagreements are with labels at least as much as with pictures. The reverse test cannot tell
  a wrong label from a wrong picture any better than the forward test can; it can say on which side
  of the label the real-trained network stands (it marks more large vessels and fewer faint
  capillaries than the sets do), and that is the direction in which the next label rules have to move.
- It says nothing about what the simulated pictures lack. A real-trained network is not asked to
  miss grain, broken capillaries or artifacts that are not there.

Sheets (simulated pictures only): `pilot/runs_sheets/reverse_octa500_3m__e6001_a1.png`,
`reverse_octa500_3m__e6030_a2.png`, `reverse_giarratano__e6001_a1.png`, `reverse_giarratano__e6030_a2.png`.

