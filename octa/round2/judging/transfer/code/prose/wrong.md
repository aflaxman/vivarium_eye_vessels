The three pairs of columns are the best inner set, the worst, and the best set's twin: `[[WTAG(2)]]` is the same pictures
as the best set with the pilot's label, so best against twin is the label alone, and twin against worst is the
design alone.

**At the networks' own thresholds.**

- **All miss the same kind of thing: thin labelled vessels, and ends towards the fovea.** Of the label's centre line
  drawn 1 to 2 px wide the best set finds [[WM(0, 'own', 'label_line_under_3px_found')|.2f]], its twin [[WM(2, 'own', 'label_line_under_3px_found')|.2f]]
  and the worst [[WM(1, 'own', 'label_line_under_3px_found')|.2f]]; of the line drawn 3 to 4 px wide [[WM(0, 'own', 'label_line_3_to_5px_found')|.2f]],
  [[WM(2, 'own', 'label_line_3_to_5px_found')|.2f]] and [[WM(1, 'own', 'label_line_3_to_5px_found')|.2f]]. Of the missed line
  [[WM(0, 'own', 'missed_line_on_a_label_piece_found_in_part')|.2f]], [[WM(2, 'own', 'missed_line_on_a_label_piece_found_in_part')|.2f]] and
  [[WM(1, 'own', 'missed_line_on_a_label_piece_found_in_part')|.2f]] lies on a labelled piece of which another part was found: it is the
  ends and side branches of vessels whose trunk is marked; of the [[WM(0, 'own', 'label_pieces')|.0f]] labelled pieces of an image
  [[WM(0, 'own', 'label_pieces_missed_whole')|.1f]], [[WM(2, 'own', 'label_pieces_missed_whole')|.1f]] and [[WM(1, 'own', 'label_pieces_missed_whole')|.1f]] are
  missed whole. In the inner third of the image [[WM(0, 'own', 'missed_line_inner_third')|.2f]], [[WM(2, 'own', 'missed_line_inner_third')|.2f]] and
  [[WM(1, 'own', 'missed_line_inner_third')|.2f]] of the labelled line is missed, in the outer third [[WM(0, 'own', 'missed_line_outer_third_and_corners')|.2f]],
  [[WM(2, 'own', 'missed_line_outer_third_and_corners')|.2f]] and [[WM(1, 'own', 'missed_line_outer_third_and_corners')|.2f]]. Missed line is dimmer in
  the real picture than found line: [[WM(0, 'own', 'grey_missed_line')|.2f]] to [[WM(1, 'own', 'grey_missed_line')|.2f]] SDs above the image's mean
  against [[WM(0, 'own', 'grey_found_line')|.2f]] to [[WM(1, 'own', 'grey_found_line')|.2f]].
- **Almost nothing that a network marks at its own threshold is off the label:** [[WM(0, 'own', 'line_marked_not_labelled')|.3f]],
  [[WM(2, 'own', 'line_marked_not_labelled')|.3f]] and [[WM(1, 'own', 'line_marked_not_labelled')|.3f]] of the marks' centre line. The
  networks are exact and timid, not confused.
- **Between the best and the worst set stands the label rule, and what it changes is area.** With the pilot's label
  (a stroke of 2.3 px on every vessel) a network marks [[WM(2, 'own', 'label_area_3_to_5px_marked')|.2f]] (twin) and
  [[WM(1, 'own', 'label_area_3_to_5px_marked')|.2f]] (worst) of the label's area on vessels that the graders drew 3 to 4 px wide, and
  [[WM(2, 'own', 'label_area_5px_and_more_marked')|.2f]] and [[WM(1, 'own', 'label_area_5px_and_more_marked')|.2f]] on those drawn 5 px and wider:
  it finds their centre line and draws them too narrow. With the second label, whose strokes follow the width that the
  pictures show, [[WM(0, 'own', 'label_area_3_to_5px_marked')|.2f]] and [[WM(0, 'own', 'label_area_5px_and_more_marked')|.2f]]; on the vessels drawn
  1 to 2 px wide [[WM(0, 'own', 'label_area_under_3px_marked')|.2f]] against [[WM(2, 'own', 'label_area_under_3px_marked')|.2f]] and
  [[WM(1, 'own', 'label_area_under_3px_marked')|.2f]]. The marks' stroke (area over centre-line length) is [[WM(0, 'own', 'stroke_marked_px')|.2f]] px
  against [[WM(2, 'own', 'stroke_marked_px')|.2f]] and [[WM(1, 'own', 'stroke_marked_px')|.2f]]; the graders' is [[WM(0, 'own', 'stroke_labelled_px')|.2f]].
- **The design alone changes little:** the twin and the worst set ([[WTAG(2).split('_')[1]]] and [[WTAG(1).split('_')[1]]], the same label rule) miss
  [[WM(2, 'own', 'line_labelled_missed')|.2f]] and [[WM(1, 'own', 'line_labelled_missed')|.2f]] of the labelled line and mark
  [[WM(2, 'own', 'marked')|.3f]] and [[WM(1, 'own', 'marked')|.3f]] of an image.

**At the graders' fraction** (thresholds of [[min(n['threshold_graders'] for n in R['wrong']['networks'].values() if n['tag'] != WTAG(0))|.4f]] to
[[max(n['threshold_graders'] for n in R['wrong']['networks'].values() if n['tag'] != WTAG(0))|.4f]] for the pilot's label and
[[min(n['threshold_graders'] for n in R['wrong']['networks'].values() if n['tag'] == WTAG(0))|.3f]] to
[[max(n['threshold_graders'] for n in R['wrong']['networks'].values() if n['tag'] == WTAG(0))|.3f]] for the second).

- The networks of the pilot's label reach the graders' amount by going on to thin vessels and to clutter. They then
  miss [[WM(2, 'graders', 'line_labelled_missed')|.2f]] (twin) and [[WM(1, 'graders', 'line_labelled_missed')|.2f]] (worst) of the labelled line, about what
  the best set misses ([[WM(0, 'graders', 'line_labelled_missed')|.2f]]), but [[WM(2, 'graders', 'line_marked_not_labelled')|.3f]] and
  [[WM(1, 'graders', 'line_marked_not_labelled')|.3f]] of their marks' centre line is off the label, in
  [[WM(2, 'graders', 'marked_components_alone')|.0f]] and [[WM(1, 'graders', 'marked_components_alone')|.0f]] pieces per image that touch no
  labelled vessel (the best set: [[WM(0, 'graders', 'line_marked_not_labelled')|.3f]], [[WM(0, 'graders', 'marked_components_alone')|.0f]]
  pieces); in the inner third of the image [[WM(2, 'graders', 'surplus_line_inner_third')|.2f]] and [[WM(1, 'graders', 'surplus_line_inner_third')|.2f]]
  of what they mark is off the label (the best set: [[WM(0, 'graders', 'surplus_line_inner_third')|.2f]]). Their wide vessels stay
  under-covered ([[WM(2, 'graders', 'label_area_3_to_5px_marked')|.2f]] and [[WM(1, 'graders', 'label_area_3_to_5px_marked')|.2f]] of the area of
  vessels drawn 3 to 4 px wide against [[WM(0, 'graders', 'label_area_3_to_5px_marked')|.2f]]).
- So the second label does not make a network find more of the graders' vessels at a given amount of marking; it
  makes it draw what it finds as wide as the graders did, and stop before the clutter.

**On the sheets** (`sheets/wrong_10301.png` and `wrong_10357.png` were looked at by one AI vision model, the writer;
weak evidence, and no number rests on it): at their own thresholds the networks of the pilot's label lay a narrow
white stroke along the middle of every trunk, so that the widest vessels stay blue beside it (labelled, not marked),
and they leave thin side branches and the twigs that run towards the fovea blue; the network of the second label
fills the wide trunks and leaves fewer side branches blue, and the twigs nearest the fovea stay blue for it as
well. At the graders' fraction the pilot's label adds orange specks at forks and in the capillary bed; the second
label adds few.
