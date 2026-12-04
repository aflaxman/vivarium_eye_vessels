## 8. What the networks mark that the graders did not, and miss that they marked

Measured on every development image (`runs_work/diagnose.py`, seed 0) and looked at on sheets of
validation images (`runs_work/sheets.py`; green: marked and labelled, red: marked, not labelled, blue:
labelled, missed). In the tables: the surplus is the share of a network's marked pixels that the label
does not hold, and how much of it lies within 2 px of the label (a wider stroke, or the pixel beside a
line) rather than on something else; the missing is the share of the label's pixels left unmarked, and
how much of it lies within 2 px of a mark (a narrower stroke) rather than on a vessel not marked at all;
"extra lines" are pieces of the marks' centre line with no labelled line within 3 px, and the share of
them that hangs on a labelled vessel; grey values are in standard deviations above the mean of the image.

### OCTA-500 (sheets: `pilot/runs_sheets/real_octa500_3m__best_and_worst.png`, `..._crop.png`)

{{T('marks', 'octa500_3m')}}

- The networks of the four sets with capillaries mark next to nothing that the graders did not:
  {{XRPC(CAP, 'octa500_3m', 'marked_not_labelled_line_share', digits=1)}} of their centre line has no labelled line
  within 3 px, and what little surplus there is ({{XRPC(CAP, 'octa500_3m', 'surplus_share_of_marks', digits=1)}} of
  the marks) is rim ({{XRPC(CAP, 'octa500_3m', 'surplus_beside_a_label')}} of it within 2 px of the label).
- They miss {{XRPC(CAP, 'octa500_3m', 'labelled_missed_line_share')}} of the labelled lines: the finer and
  dimmer labelled branches (grey {{XR(CAP, 'octa500_3m', 'grey_z_labelled_missed_line', digits=2)}} sd on the
  missed lines against {{XR(CAP, 'octa500_3m', 'grey_z_labelled_found_line', digits=2)}} on the found ones).
  On the sheets the main trunks are green and their side branches blue, and a vessel is dropped along
  its course where it thins. Of the label pixels they leave unmarked,
  {{XRPC(CAP, 'octa500_3m', 'missing_beside_a_mark')}} lie beside a mark; the rest belong to branches
  without any mark.
- The trees-only network of the thin-volume instrument, which has never seen a capillary, marks what
  it should not: {{XPC('trees_physics_svc', 'octa500_3m', 'marked_not_labelled_line_share', digits=1)}} of its centre
  line is away from any label, {{XPC('trees_physics_svc', 'octa500_3m', 'surplus_share_of_marks', digits=1)}} of its
  marks are surplus and only {{XPC('trees_physics_svc', 'octa500_3m', 'surplus_beside_a_label')}} of that is
  rim; on the sheets the rest are clumps of bright capillaries and horizontal line artifacts taken for
  vessels. It also misses the least ({{XPC('trees_physics_svc', 'octa500_3m', 'labelled_missed_line_share')}}),
  which is why its row is the highest. The trees-only network of the picture-plane instrument stands
  between ({{XPC('trees_export_svc', 'octa500_3m', 'marked_not_labelled_line_share', digits=1)}};
  {{XPC('trees_export_svc', 'octa500_3m', 'labelled_missed_line_share')}} missed).
- For comparison, the earlier simulator's network misses
  {{XPC('kreitner', 'octa500_3m', 'labelled_missed_line_share')}} of the labelled lines and has
  {{XPC('kreitner', 'octa500_3m', 'surplus_share_of_marks', digits=1)}} of surplus, nearly all of it rim
  ({{XPC('kreitner', 'octa500_3m', 'surplus_beside_a_label')}}): strokes wider than the graders', which its
  stroke-label variant halves ({{XPC('kreitnerstroke', 'octa500_3m', 'surplus_share_of_marks', digits=1)}}).

### ROSE-1 superficial (sheets, restricted: `restricted/_sheets/pilot/runs_real_rose1_svc__best_and_worst.png`, `..._crop.png`)

Every row of a prototype set: {{ROSE_NOTE}}. The last three columns use the pixel label of the wide
vessels (`thick_gt`) apart from the centre lines that lie off it ("thin-only lines").

{{T('marks', 'rose1_svc')}}

- Found: the wide vessels (of the thick label {{XR(SVC6, 'rose1_svc', 'thick_recall', digits=2)}};
  earlier simulator {{X('kreitner', 'rose1_svc', 'thick_recall', digits=2)}}) and most traced capillaries
  ({{XR(SVC6, 'rose1_svc', 'thin_only_line_recall_1px', digits=2)}} of the thin-only lines have a mark within a
  pixel). Only {{XRPC(SVC6, 'rose1_svc', 'labelled_missed_line_share')}} of the labelled lines have no mark
  within 3 px.
- Marked and not labelled: {{XRPC(SVC6, 'rose1_svc', 'marked_not_labelled_line_share')}} of the centre
  line of the marks has no labelled line within 3 px, and
  {{XRPC(SVC6, 'rose1_svc', 'marks_elsewhere')}} of the marked pixels lie neither in the thick label nor
  within a pixel of a traced line. These are capillaries that the picture shows and the graders did not
  trace (grey {{XR(SVC6, 'rose1_svc', 'grey_z_marked_not_labelled_line', digits=2)}} sd on those lines, against
  {{XR(SVC6, 'rose1_svc', 'grey_z_background', digits=2)}} for the unmarked background), and the rims of marks
  that are wider than a one-pixel line.
- Missed: {{XRPC(SVC6, 'rose1_svc', 'missing_share_of_label')}} of the label's pixels, of which
  {{XRPC(SVC6, 'rose1_svc', 'missing_beside_a_mark')}} lie within 2 px of a mark: for the greater part not
  vessels that were overlooked but marks that sit a pixel beside the traced line or cover a wide vessel
  less widely than `thick_gt` does. The labelled lines without any mark near them are the faintest
  (grey {{XR(SVC6, 'rose1_svc', 'grey_z_labelled_missed_line', digits=2)}} sd: at the image mean).
- On the sheets (three validation images, the best set and the two lowest): the picture-plane network
  marks bright blotches, tufts of capillaries and blocks of line artifacts, as patches; the thin-volume
  networks trace many fine lines on capillaries that the graders left out and draw the wide vessels
  narrower than `thick_gt` (blue rims); all three leave parts of the traced capillary loops unmarked.
- Between the instruments: the thin-volume sets with capillaries find more of the traced capillaries
  ({{XR(['units_physics_svc', 'mesh_physics_svc', 'meshnotwigs_physics_svc'], 'rose1_svc', 'thin_only_line_recall_1px', digits=2)}}
  against {{X('units_export_svc', 'rose1_svc', 'thin_only_line_recall_1px', digits=2)}}) and less of the
  thick label ({{XR(['units_physics_svc', 'mesh_physics_svc', 'meshnotwigs_physics_svc'], 'rose1_svc', 'thick_recall', digits=2)}}
  against {{X('units_export_svc', 'rose1_svc', 'thick_recall', digits=2)}}), as their label policies would have
  it (thin volume: thick from a lumen of 15 um and many lines; picture plane: thick from 9 um).

### Giarratano (sheet: `pilot/runs_sheets/real_giarratano__units_and_trees_export.png`)

{{T('marks', 'giarratano')}}

- units_export_svc finds everything the rater marked ({{XPC('units_export_svc', 'giarratano', 'missing_share_of_label')}}
  of the label's pixels unmarked) and marks {{XPC('units_export_svc', 'giarratano', 'surplus_share_of_marks')}}
  more than they did, {{XPC('units_export_svc', 'giarratano', 'surplus_beside_a_label')}} of it within 2 px of
  the label: wider marks, which close the gaps between neighbouring capillaries into patches. On the
  sheet it also marks grains inside the avascular zone, as the null set's network does with strokes.
- trees_export_svc leaves {{XPC('trees_export_svc', 'giarratano', 'missing_share_of_label')}} of the label
  unmarked: it marks the wide vessels and the edge of the zone and no capillary bed.

### ROSE-1 deep (sheet, restricted: `restricted/_sheets/pilot/runs_real_rose1_dvc__units.png`)

Every row of a prototype set: {{ROSE_NOTE}}. The zone is the convex hull of the labelled lines, grown by
3 px ({{XPC('units_export_dvc', 'rose1_dvc', 'zone_share_of_image')}} of an image).

{{T('marks', 'rose1_dvc')}}

- The thin-volume network has learned where the ring is: {{XPC('units_physics_dvc', 'rose1_dvc', 'marks_inside_zone')}}
  of its marks lie in the zone; it marks {{X('units_physics_dvc', 'rose1_dvc', 'marked_fraction_inside_zone', digits=2)}}
  of the zone and {{X('units_physics_dvc', 'rose1_dvc', 'marked_fraction_outside_zone', digits=2)}} of the rest
  (the graders' grown lines cover {{X('units_physics_dvc', 'rose1_dvc', 'labelled_fraction_inside_zone', digits=2)}}
  of the zone). It finds {{S('units_physics_dvc', 'rose1_dvc', 'cl_recall')}} of the labelled lines within
  3 px and {{S('units_physics_dvc', 'rose1_dvc', 'cl_recall_t1')}} within one, and more than half of its
  centre line ({{XPC('units_physics_dvc', 'rose1_dvc', 'marked_not_labelled_line_share')}}) has no labelled
  line near it.
- The picture-plane network marks less of the zone
  ({{X('units_export_dvc', 'rose1_dvc', 'marked_fraction_inside_zone', digits=2)}}) and about as much of the rest
  ({{X('units_export_dvc', 'rose1_dvc', 'marked_fraction_outside_zone', digits=2)}}):
  {{XPC('units_export_dvc', 'rose1_dvc', 'marks_inside_zone')}} of its marks lie in the zone, and it misses
  {{XPC('units_export_dvc', 'rose1_dvc', 'labelled_missed_line_share')}} of the labelled lines.
- On the sheet (three validation images): in two of them the picture-plane network leaves the ring
  unmarked and marks clumps elsewhere; the thin-volume network marks the inner edge of the ring in all
  three, with a band beyond it where it marks more than the graders traced, and in one image a bright
  patch away from the ring.
- Neither the null set nor the earlier simulator prefers the zone
  ({{XPC('nullcurves', 'rose1_dvc', 'marks_inside_zone')}} and {{XPC('kreitner', 'rose1_dvc', 'marks_inside_zone')}}
  of their marks, for a zone of {{XPC('units_export_dvc', 'rose1_dvc', 'zone_share_of_image')}} of the image);
  they score on recall alone.
- Why the weaker pictures give the better row. On their own simulated validation pictures the
  thin-volume network reaches a cl-F1@3 of
  {{f3(REC('units_physics_dvc', 'rose1_dvc', 'select_scores_on_simulated_validation')[0])}} and the picture-plane
  one {{f3(REC('units_export_dvc', 'rose1_dvc', 'select_scores_on_simulated_validation')[0])}} (final training loss
  {{f"{REC('units_physics_dvc', 'rose1_dvc', 'loss_last')[0]:.2f}"}} against
  {{f"{REC('units_export_dvc', 'rose1_dvc', 'loss_last')[0]:.2f}"}}). The thin-volume label marks lines that
  its pictures show poorly (check, section 4.2), so its network could not learn to follow them and
  learned the band round the dark zone instead; the picture-plane network learned to follow a clean
  wire net, which a real, speckled deep picture does not show. The real test rewards the band
  (protocol, section 11, point 3b). This is a statement about the ring rule and the test, not about
  either instrument's deep pictures.

