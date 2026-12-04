
**Which slab for which use** (D23). A preset exports every slab of its table from one acquisition, and
they share their cells, their noise fields and their motion. What a slab is for:

| Slab | A picture of | A training set for | Why |
|---|---|---|---|
| `superficial` | the superficial complex as the device shows it | tests on superficial pictures: the Giarratano regions, ROSE-1 superficial | the slab of the test's pictures |
| `deep` | the deep complex, with the device's removal of projections (and `raw` before it) | ROSE-1 deep | the same; nothing is settled for its label (6.5) |
| `all` | both complexes | **tests whose pictures are projections of the whole inner retina: OCTA-500** | transfer check: trained on the slab of both instead of the superficial slab, the same eyes, seeds and label files, a network scores +11.8 (+8.6 to +16.0) points of Dice on the development part of OCTA-500 at its own threshold and +3.5 (+2.5 to +4.9) at the graders' fraction, in every one of 16 pairings and in all four patterns (the round 2 renderer on round 2's networks; two trainings a set) |
| `retina` (PLEX) | the whole retina, as AROMA exports it | none yet | not run |

A superficial set read on a test of the other slab is also unsteady (one of five such sets lay 5.8 points
apart between its two trainings; the inner sets 0.5 at the most). The data set command writes the
harness folder of each slab with the label folders of the tests that the slab is for, and no other (7.3).
