# Log: version 3 of the capillary specification

Times are UTC, read from the clock (`date -u`).

## 3 December

- 20:30 Started. The folder `design/v3` did not exist; made it. No note files
  (`NOTE_FROM_THE_COORDINATOR_*.md`) in it. Machine: load 6.3 on four cores, 13 GB of disk free.
  Plan: read version 2 in full, the prototype's design.md, all of its code, the second
  judge's report, the package code on the base; then write the specification from a copy of
  version 2, then the port map.
- 20:40 Read so far, in full: version 2 (2,043 lines); the prototype's design.md; README.txt, hashing.py,
  tissue.py, layers.py, plan.py, beds.py, sprout.py, bedgrow.py, wire.py, field.py, assemble.py of the
  prototype; sections 0, 2, 3, 5 to 9 of the second judge's report; of the base: docs/model.md section 12,
  tissue.py, layers.py, retina/__init__.py, interchange.py (format, constants, every check).
  First findings that shape the text:
  1. The prototype has NO cut by flow (`twig_cut` of version 2, section 4, is nowhere in its code): a "twig"
     is the last unbranched stretch of a tree (plan.py), and the sleeve of an artery follows the lumen
     (12 to 20 um; 15 to 20 um on a twig). design.md says the cut of section 4 is "unchanged"; the code
     holds.
  2. The prototype's randomness is of three kinds: hashes of whole numbers (hashing.py, everything of
     growth), generators seeded by eye and stream or tile (units' layers.py, tissue.py, plan.py: traits,
     depth, ring and warp noise, kinds of pathways, where collecting venules begin, the nerve fibre bed)
     and a sine of the place (beds._hash01: which vessel is on top at a crossing, bow and swing of a
     course, three numbers of the nerve fibre bed). The package's tissue.py and layers.py are the first
     kind only, with other traits (SD of density 0.10 for 0.08, of nfl 0.07 for 0.10, lumen 6.5 for
     6.6 um). So the stored networks can be reproduced by the package only with the prototype's numbers
     fed in: the reference test needs a seam, and the text has to say where it runs.
  3. `tissue.hash_u64` of the base takes one key of an eye; the prototype hashes with the key of a
     sprout (an array). `tissue.STREAMS` has 47 names of version 2's design; the prototype has 22 with
     the numbers 51001 to 51033, and 777 for the key of a bed.
  4. wire.py imports networkx (not a requirement of the package: to be checked in setup.py).
  5. The prototype writes the kit's format (11 roles, `unit`, `link`), not format version 1 of the
     package (13 roles, `strand`, `pathway`, `tree_node`, `tree_segment`, node order by place).
  6. The rule of the foveal switch (`fovea_near`: a box farther than 1.3 mm from the fovea builds without
     the lines of the zone) is a rule per field whose reach has to be stated.
- 20:52 Checks run (scripts in `checks/`, one process at nice 15 each; outputs quoted in the text):
  - `c01_engine.py 6001`: the engine of the base as it stands on disk grows eye 6001 to the node table and the
    tissue sites of the pinned engine, every column bit for bit (61,108 rows); `plexus.avascular_zone_radius`
    is the prototype's own copy of the planned outline to the last bit. 21.7 s.
  - `c02_params.py`, `c03_param_use.py`: the prototype's parameters as in force after every override
    (`checks/prototype_params.json`: 140 names in PARAMS, 35 in sprout.GROW, 19 in grow.all) and where each
    is read. 23 names are read by nothing, 4 more only by code that no path reaches.
  - `c04_layers.py`: eyes 6001 to 6003. Traits of the prototype and of the package differ for one seed
    (eye 6001: critical thickness 71.4 against 61.3 um, density 1.159 against 0.903, lumen 6.56 against
    7.12 um). With the prototype's traits put into the package's `Layers`, every thickness and every inner
    boundary is the prototype's to the last bit (20,000 places in the box of a 3 mm field, 5,000 in an 18 mm
    square), `zone_radius` at 0, 2 and 32 um likewise, Bruch's membrane is the prototype's `z_rpe`; the
    depth of a drawn vessel differs at 185 to 213 rows per eye, all within 0.3 mm outside the rim of the
    disc and none inside the box of a 3 mm field at the fovea (nearest 3.25 mm; the box reaches 3.15 mm).
    Hashes: `seed_key`, `hash_u64`, `hash01`, `hash_normal` of the base are the prototype's for the same
    stream number (with `any_stream=True`); the base refuses the prototype's stream numbers without it and
    refuses an array of names as the key.
  - The second judge's 144 records of two fields compared (`anatomy_b/work/rules/*.json`): the largest
    distance between matched ends is 0.0 mm and the largest difference of a lumen 0 in every one of them:
    on one machine two fields of an eye agree to the last bit, not only to the 1 nm of the comparison.
  - The package has no `networkx` among its requirements (`setup.py`, INSTALL_REQUIREMENTS).
  No new note file in `design/v3/`.
  Decisions for the text: the reference test feeds the prototype's numbers through three objects that the
  port has anyway (the layer model, the plan of an eye, the generator of the nerve fibre bed), kept under
  `tests/reference/`; the pattern's own hashes keep their stream numbers; roles of the format become the
  prototype's eleven with the drawn vessels split in two.
- 21:12 A note file has arrived (`NOTE_FROM_THE_COORDINATOR_2053.md`, read at 21:12, below); `round3/nfl` does not exist; the judge of the two designs for the thinnest
  vessels is still at work (its log ends with measurements of the other eyes queued). Written so far, as parts
  under `parts/` that a script joins with the spans of version 2 that stand (2.1, 2.3, the text of 3.6 and
  of 4, the table of decisions): head and what changed, decisions D16 to D30, 1 (modules, public names,
  determinism, format), 2 (layers), 3.0 to 3.5 (the growth of a bed rule by rule, the three beds, the
  sleeve, drawn vessels in depth), 3.6 and 4 with their interfaces, 5 (places, vessels between beds,
  lumens, flow as measured). Every rule was held against the code again after writing; what I had wrong
  in the first draft and mended: a mark "stays" of a tip that no caller sets; the condition under which
  the prototype's constant of 1.3 mm for the rules of the fovea is safe (declared outline within 0.55 mm
  and deep edge within 0.60 mm, not "0.55 mm" for the deep edge); the fade of a bow near the ring, which
  acts in every field; the side to which a course swings needs the direction of the vessel, which the
  format does not keep, so the text names the first node of every kind of vessel.

## 21:34 UTC. The note of 20:53 worked in; sections 6 to 8 written

(Clock read: Thu Dec 3 21:34:07 UTC 2026. This stage was cut once for length and continued
from this log and from the parts on disk.)

- The note `NOTE_FROM_THE_COORDINATOR_2053.md` (read at 21:12): the base is commit 6acab4b.
  Worked in: the head cites the commit; 1.3 lists the rules that the built format added; 1.1
  says what becomes of each "provisional" item of the base (42 streams replaced; `ring_phase`
  read; `lattice_angle` struck; power per bed; plateaus; twelve roles; fourteen keys kept);
  section 7 says what becomes of A4, A6, D6, H3, H4; `check_field` is in the capillaries
  package with test 60. No new note at 21:20 and at 21:34; `round3/nfl` does not exist; the
  judge of the macula designs has written no answer yet. Sections 3.6 and 4 stay as they are:
  interface, the rule that is carried, version 2's text, "under revision".
- Parts written since: `h_randomness.md` (6), `i_targets.md` (7), `j_tests.md` (8).
- Found while writing 6.2, by reading `sprout.matern_seeds` again: the gap of a candidate for
  a seed is `hard / sqrt(max(n, 1e-9))` with no upper limit. Computed from the rule (not
  run): 0.03 / 0.07 / 0.09 mm on the plateaus, 0.3 to 0.5 mm where a bed is asked for least
  about the fovea, 0.54 mm for the intermediate bed in the temporal field, 2.8 mm where it is
  asked for 3 mm/mm2. Written into 6.2 as a reach that the halo does not bound where a bed
  thins out, with test 51 on the temporal fixture, and into the risks.
- Found in `networks/built.json`: the builders' record has 0 to 2 bare terminals in the built
  boxes of the 3 mm fields and 23 in the 6 mm field of eye 6001. 5.2 and E1 say so, and that
  nobody looked where they lie.
- The prototype's files: segments have `unit` and `link`, no `strand`, `tree_node` or
  `pathway`; the layer file has six surfaces on the built box. The reference test (8.1)
  compares what both have and says what it leaves out.
- Core files of the prototype: 4,303 lines (the head said 4,400; corrected).

## 21:52 UTC. Version 3 assembled; the port map written

(Clock read: Thu Dec 3 21:52:35 UTC 2026. The last check for notes was at 21:51: none but
the one of 20:53; `round3/nfl` does not exist; the judge of the macula designs has written no
answer.)

- `capillaries_spec_v3.md` (3,779 lines) is made by `assemble.py` from `parts/` (a to m) and
  five passages of version 2 that stand (its lines 53 to 69, 448 to 502, 570 to 596, 971 to
  1019, 1023 to 1068), with three numbers of 2.1 mended to what the base built. Version 2 is
  only read (md5 b8fdffc680a9d5591edd17c0da925373, as before). To change the text: edit a
  part, run `assemble.py`.
- `port_map.md`: every function of the ten core files (inventory by grep of `def` and
  `class`; the blocks of `field.build` by their lines) with the function of the package that
  holds it or the reason why it is not ported.
- Sections written in this stretch: 9 (work packages A to K in five waves; 9.1 what replaces
  `hashing.py`, `tissue.py`, `layers.py`), 10 (20 risks, 15 questions), the appendix (A.1 the
  layer parameters, A.2 `fields.PARAMS`, A.3 names not carried, A.4 numbers in rules). A
  script held the appendix against `checks/prototype_params.json`: every one of the 200
  names of the prototype's `PARAMS`, `GROW` and per-bed rules stands in it.
- Checked against the code while writing, and mended in the text: `regress` takes the
  LONGEST side of a tiny mesh (test 20 had "shortest"); `chains` returns the degree of the
  nodes, not a length; `resolve_crossings` returns the count of nodes made, and a piece is
  cut once per pass; the marks `capture` and `stays`, the argument `hold_blind` of `regress`
  and the argument `plane` of `take_dives` are set by no caller (not ported); of the streams
  of the first round only `ring`, `depth`, `warp`, `rpc` and `rpc` + 1 are read; the plan's
  third generator gives first all directions and then all shares; `tissue.waves` of the base
  computes a wave vector by another formula than `hashing.Noise` (equal to about 1e-16), so
  the reference tolerances are 1e-9 mm for a place and 1e-12 mm for a lumen, not bits; with
  `large_from_disc` = 0 the base's `vessel_depth` is the prototype's rule (read in the
  code: a ramp of no span is a step); the ten core files open no dataset.
- Added to the design of the port while writing: substitution (the prototype run with one
  function replaced by the package's) as an early judge of packages A, B, D, E, H1;
  `EyePlan.of_eye` so that the reference test can give other draws through a subclass;
  `beds.rules`, `BY_BED`; `plateau` as an argument of `grow_bed`; `nerve_fibre` after
  `fields` in the order of imports (its request names their types); the solve as a package
  of its own (K), held against the flows that the second measurement saved per eye.
- Not done, and said in the text: nothing was run to check the reach of the seed rule in the
  temporal field (computed only); the stage recorder of the reference test is specified, not
  written; no eye of the package has been measured.
