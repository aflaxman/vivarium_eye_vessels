How to read a row. The verification of the pilot showed that on OCTA-500 a difference between two sets at each
network's own threshold is mostly a difference of how MUCH each network marks on real images. So every network
is given here by several readings, all from histograms of its output over the pixels of each development image
(`code/rescore.py`, after the verifier's scripts; it gives every record's own Dice again to [[max(max(r['record_made_again_to']) for t in ('octa500_3m','rose1_svc','giarratano') for r in R['tests'][t]['sets'].values() if r and 'record_made_again_to' in r)|.0e]] per image at worst):

- **at its own threshold**: the row of the harness; the threshold is the one of the harness's grid (0.05 to 0.95)
  that scores best on the set's own 9 validation pictures;
- **marks**: the share of pixels it marks at that threshold on its own validation pictures, beside the share its
  label marks there; and the share it marks on the real images, beside what the graders mark;
- **at the graders' mean fraction**: ONE threshold for all images, set so that the network marks on average what
  the graders mark. This uses the mean labelled fraction of the real images and nothing else of the labels; it is
  an operating point, not an oracle per image;
- **at its best single threshold**: uses the real labels; a diagnosis of what the network's ranking of pixels is
  worth, not a row.

Sets are compared at the graders' fraction first and at their own thresholds second. The yardstick for every
difference is what two trainings of ONE set differ by (the last column of each table, and the table of the
yardstick below); under a point is nothing, and under two points against the null set, whose trainings differ
more. The best filter is read on the validation part, where its parameters were not searched; it marks about
what the graders mark as it stands, so it is held against a set at its own threshold and at the graders'
fraction alike. "Better on N of M images" is not used anywhere: one training of a set is better than another
training of the same set on nearly every image when it marks more.

A threshold at an end of the harness's grid is marked END OF GRID: such a row is where the grid stopped, not
where the network's own pictures put it.

The designs are judged as delivered and through one renderer; the labels are the pilot's policies with their
known excesses (README of the sets). Nothing here is a composite score; each quantity stands by itself.

"Carried by the evidence", as it stands under each answer: **yes** when the difference has the same sign in every
pairing of a training of one set with a training of the other, is in its smallest pairing more than a point at the
networks' own thresholds and more than the farthest two trainings of one of the sets lie apart, and keeps its sign at
the graders' fraction; **in sign only** when the sign holds in every pairing and the size is under a point where it
matters or cannot be put on one cause; **no** when the sign does not hold; **not run** when the trainings are missing.
