## 5. What it would take to bring the closing stage into the package

**Code** (`variants/engine_study.patch`: one file, `retina/plexus.py`, PATCHLINES; written for a study, not
yet in the form of the package):

- parameters: for the stage alone eleven (`fine_gain` 1.5, `fine_q` 0.25 mm2, `fine_power` 2, `fine_reach`
  (1.5, 2.4) mm, `refine_rounds` 40, `refine_below` 0.485 mm2, `refine_template` -1, `refine_touch` 0,
  `refine_carry` (0.1, 0.2, 0.4) mm2, `refine_hold` 1, and `template_q` 0.485 mm2); `fine_during` and
  `template_thin` only if the rules that act while the eye develops are to stay available. `PARAMS` grows
  from 124 to 135 or 137 entries; `refine_carry` joins `carry_levels` among the lists of any length;
- the foveal part of the template per edge, kept in the mesh (`_foveal_log`, `mesh["foveal_log"]`);
- `_edge_gradient` with two optional arguments, handed through `_flows_and_pressures`, `_update`, `_attach`
  and `_remodel` (with both None these are the functions of the package);
- `_refine(state)`, called first in `_finish`, before the engine's own closing step (so that a venous vessel
  that the stage has put into the plexus edge of an arterial one is taken out by the step that exists);
  the state gains `study`, `study_closing` and `refine_moved`, none of them part of the interface;
- nothing in `geometry.py`, `network.py`, `dataset.py` or the components: the defaults of `RetinalVasculature`
  are generated from `PARAMS`, and the reports of this study ran through Vivarium with the new parameters in a
  model specification (`variants/specs/`). The node table has the columns it had: the dataset format stays
  version 1.

To do before it is package code: names that say what the things are (not "study"), black and isort (not run on
the copy), the parameter comments checked against `docs/model.md`, and tests: with the stage off the two
pinned eyes as they are; with it on, every system one tree with one root, flows equal to the demand that hangs
on a channel, a channel of `refine_below` and more at the start of the stage with the parent it had
(`refine_hold` 1), every site beyond `fine_reach` with the parent it had, no vessel of 0.485 mm2 in the plexus
edge of one of the other system, the same eye through `simulate run` and `network.generate`, and a pinned eye
of the stage.

**Two ways to take it, and what each asks to be run again.**

*A. As a stage that is off by default* (`refine_rounds` 0 in `PARAMS` and in `model_spec.yaml`; the OCTA
pipeline switches it on). The engine of the package stays, to the last bit, the engine that the fourth panel
judged with the two changes that `CLAUDE.md` names: checked here on eyes 6001 and 6003 and on the two pinned
eyes (`work/pins.json`, rows "base"). To run again: the test suite (682 tests; the pins hold), `black` and
`isort`; and the documents get a paragraph (`docs/model.md` 4.7 and 6, `CLAUDE.md`: 124 parameters, the state).
Nothing of `docs/validation.md` changes, no panel is owed. The price: an eye then has two node tables that
differ within 2.4 mm of the fovea (section 3.2 says by how much), and a dataset must say which one its
pictures were made of; a fundus drawing and an OCTA field of one eye would not show the same thin vessels
at the macula.

*B. As the default* (every eye of the package changes within 2.4 mm of its fovea, and by a few per cent in
the lumens of the vessels that feed the macula out to 4 mm). To run again, in this order:

1. the two pinned eyes measured again (`THE_EYE_OF_THE_SEED`, `THE_DEFAULT_EYE_OF_THE_SEED`; section 3.2 has
   their new numbers for the stage as built here) and the whole test suite;
2. `vnv_report` on the seeds 101 to 108 and on the thirty seeds (`docs/validation.md` 3.5 and 3.6: every
   table of results; here only eight seeds were run), and the robustness of 3.4 (thirty eyes through Vivarium
   and through `network.generate`, no warning, `shared_edges_left`);
3. the screen for a vein left in the edge of an artery (two screens of 1,000 seeds, `docs/model.md` 4.7): the
   stage runs before that step and may hand it other edges; here none of the eyes 6001 to 6008 and neither
   pinned eye has one under any form of the stage, and the logs of the reports carry no warning;
4. the calibration of the spread between eyes (`docs/validation.md` 3.7, 120 eyes: `eye_caliber_sd` 0.055 was
   set so that the vessel area of drawings differs as between real masks; the stage moves twigs across the
   calibre at which a labeller stops near the macula) and the check of the twig anchor (23.5 um);
5. a fifth blind panel on fundus drawings, with seeds nobody has seen (`vnv_blind_panel`): the four panels
   judged the engine without the stage, and 46 to 49 % of the vessel pixels of a drawing within 1.5 mm of the
   fovea have no partner within 42 um (section 3.2), with the hold as without. The macula is the third thing the judges of panel 4
   named ("a sunburst of forked twigs, brooms and long ruler-straight twigs round a round free zone"), so a
   panel may also find a gain there; nothing here shows one. The judges of all four panels were AI vision
   models;
6. the documents and figures: `docs/model.md` (4.7, 6, 10 and every count of nodes, branch points and length
   in 5.1 and 8), `docs/validation.md` (3.4 to 3.8, 4.4 and 4.8: which engine was judged), `CLAUDE.md`
   ("the engine in the package is the one that the fourth blind panel judged, with two things changed": a
   third), the contact sheet and the growth film, and a note for datasets already given out (the seeds 2001
   to 2012 are other eyes at the macula);
7. everything of the OCTA work that was measured on the eyes as they are: the label table of section 4 of the
   capillary specification (4.1 mm/mm2 and 20.8 crossings at 15 um become OCTALABELS), the places where the
   beds hang on the trees and the flow solve of each bed generator, the harness's start table, and the
   experiments on the eyes 6001 to 6008.

**What could go wrong.**

1. *A wide vessel along the zone, or round the fovea.* The first form of the stage laid rings of 30 um at
   0.5 mm; the form kept here turns only thin channels, and still RINGTEXT. A count across circles rewards a
   ring. This needs eyes on pictures before anything else: I looked at drawings of the node tables of two
   eyes (`sheets/eye6001_finalists.png`, `sheets/eye6002_finalists.png`; an AI vision model's reading, seen by
   nobody else): the sunburst is gone and the trunks carry combs of short branches; in eye 6001 a vein of
   about 25 um runs along the upper rim of the zone for about 1 mm under `ref40_f15_tm1_nt`. The dial is
   `template_q`: with 0.25 mm2 (`..._hold_tq25`) 12 % of the wide vessel at 0.8 to 1.5 mm run round the fovea,
   and a part of the gain is given up (31.1 rows across 1.2 mm, 4.71 branches per mm, 8.0 straight rows aimed
   at the fovea).
2. *Fewer trunks carry the same blood to the zone*, so vessels of 30 um come to 0.6 mm of the fovea instead
   of 0.8 mm. The tissue of the engine asks for as much blood beside the zone as 1.3 mm from it (the mesh of
   the macula is equally dense up to the zone); a real inner retina thins on the foveal slope. A demand that
   falls towards the zone would take the blood out of these vessels; it changes the tissue sites and with
   them every eye, and was not tried.
3. *The labels lose length*: the rows of 15 to 20 um are what the stage gathers into trunks, and they are a
   sixth of what a cut at 15 um marks (4.13 -> 3.46 mm/mm2; graders mark 4.4). The cut of the labels would
   have to be set again on the new trees (section 4 of the specification).
4. *The beds hang on the thin twigs* (nine tenths of the feeding places of the bed generator lie on arteries
   under 15 um). The stage moves those twigs: the flow rows of every bed generator are to be judged again
   (section 4 has what the harness's quick table shows on two eyes; it has no flow rows).
5. *Three numbers are not calibrated*: the gain (1.5 and 3 were run), `fine_q` (0.25 mm2 only), the reach
   (1.5 and 2.4 mm only). They were chosen by counts on node tables of eight eyes, not by pictures, as the
   coordinator's note 4 asks; a fit to picture rows is still to do, with the instrument that is being fitted.
6. *The seam at 1.5 to 2.4 mm.* Inside, thin vessels are combs on few trunks; outside they are the engine's.
   A 6 mm field shows both. The law fades smoothly; nobody looked at a 6 mm field.
7. *The straightness of the trunks stays* (77 % of the rows of 20 um and more straight over 200 um; unchanged 81 %; real 52 %):
   the stage holds them. Only a rule that acts while the eye develops bends them (66 to 70 %), at the price of
   section 3.
