# Rules for the thin twigs of the trees, and the code that measured them

Everything here is under
`/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/twigs/`.
Python is run through `run.sh` of that folder (the pinned engine, the design kit and `code/` on the path,
one thread, no window):

```
T=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/twigs
$T/run.sh SCRIPT [ARGS]
```

## Apply a rule to a network

A network is the four files of the exchange format as the designs of round 2 write them
(`PREFIX_nodes.parquet`, `PREFIX_segments.parquet`, `PREFIX.json`, `PREFIX_layers.npz`).

```python
import twigs as T

net = T.load(PREFIX)                 # nodes, segments, meta, layers
out = T.apply(net, "T6+T3@20")       # a rule, or several joined by "+"; "@20": the rule treats what is below 20 um (15 if left out)
T.save(OUT_PREFIX, out)              # the same four files; every tool that reads the format reads them
```

`"T6+T3@20"` is the rule that `../log.md` recommends: every drawn piece below 20 um of lumen (in an eye of
average calibre) gets the wave T6, and a twig below 20 um that serves no superficial bed dives (T3).

Two cuts, two numbers. The number after `@` says which drawn pieces a rule *treats*. `label_cut_um` (15 um
unless said) says which drawn pieces get the role "pathway vessel", that is, which are no drawn arterioles
and venules in the labels of large vessels, crossings and bifurcations. It stays at the cut of the
specification whatever a rule treats, so the table of section 4 of the specification keeps its numbers:
`T.apply(net, "T6+T3@20")` waves the vessels of 15 to 20 um and leaves them drawn arterioles and venules.
`T.apply(net, "T6+T3@20", label_cut_um=None)` moves the labels with the rule (the cut of the specification
itself at 20 um).

From the shell:

```
$T/run.sh -c "import twigs as T; T.save('OUT_PREFIX', T.apply(T.load('PREFIX'), 'T6+T3@20'))"
```

`apply` reads the node table of the eye of `net.meta["seed"]` from `work/eyes/eye<seed>.pkl`, or grows it
once with the pinned engine (7 to 11 s) and keeps it there. The node table is never changed. A rule keeps
the rows of both tables and their order: only `radius` (T1), `x` and `y` of nodes (T2, T6), `depth` of
nodes and `bed` (T3) and `role` change; pathway pieces get the role "pathway vessel", appended to
`meta["roles"]`, and `meta["twig_rule"]` records the rule and both cuts; the moves of T2 and T6 are
recorded in `meta["twig_rule_moved"]`, so that a second rule or a count can find every piece on its row again. Cost: 0.4 to 1.3 s for a 3 mm network, 0.5 to
2.0 s for a 6 mm network, 0.6 GB; the written files are those of the delivered network with the same rows,
columns and types (`../work/applied/` holds what the call above writes for lobules 6001).

| Name | What it does to a twig (a subtree of drawn pieces below the cut) |
|---|---|
| `T0` | nothing: as specified; only the role of its pieces is set |
| `T1` | lumen tapers from the lumen at its base to that of a first-order vessel at its tip (8.4 um arterial, 9.8 um venous in An 2020, scaled by the capillary lumen of the eye), never wider than the node table |
| `T1cap` | lumen at most that of a second-order vessel (10.9 and 12.1 um, scaled the same way) |
| `T1both` | both |
| `T2` | a tissue-fixed wave across its course, as the capillaries of the designs wave between two junctions (6 um rms at 70 to 170 um), nothing at base and tip |
| `T6` | the same wave with what real small vessels show (8 um rms at 150 to 400 um) |
| `T3` | a twig whose unit serves no superficial bed, and on which nothing superficial hangs, dives over its first 60 um to the plane of the bed it serves and gets that bed's label |
| `@18`, `@20`, `@23.5` | the rule treats what is below that lumen (of an eye of average calibre) instead of 15 um: T5 of the task. 23.5 um is the thinnest twig that a fundus photograph shows |

T4 of the task (the twig replaced by a chain of bed capillaries) is not built; `../log.md` says why.
Options of `apply`: `amplitude_um`, `wavelengths_um`, `ease_um` (T2, T6), `dive_um`, `only_free` (T3).
Each rule is said exactly in the text of its function in `twigs.py`.

## Files

| File | What |
|---|---|
| `twigs.py` | the rules; `tree_of` (the node table with base, length from the base and to the tip of every row below the cut), `drawn_of` (every drawn piece of a network on its row), hashes of whole numbers |
| `eyes.py` | the node table of a seed, grown once and kept |
| `spokes.py` | the counter: vessels that stand out from the bed on circles about the avascular zone of a picture, their width, straightness and angle; spokes. Definitions at its top |
| `synth.py`, `test_spokes.py` | synthetic pictures with a known answer and the ten tests of the counter (`run.sh code/test_spokes.py`, 40 s) |
| `overlay.py` | a picture with circles and crossings drawn on it |
| `treestats.py` | what the node table itself holds on the circles, by lumen class |
| `bedwave.py` | how the capillaries of a network wave (numbers of T2; why T4 was dropped) |
| `flow.py`, `flow_rules.py` | the flow of a network before and after a rule: inflows given, and inlets held at the pressures of T0 |
| `same_tissue.py` | a field against the same tissue in a larger field, piece by piece |
| `render_rules.py` | networks under rules through the frozen renderer (`../work/renderer/`), measured by `spokes.py` |
| `sources.py`, `screen.py`, `twigtables.py`, `closing.py` | tables from the records (`tables.py` is the same file under its first name; the judge's folder has a module of that name, which hides it once `spokes` is imported) |
| `labels.py` | what a rule does to the labels of large vessels, crossings and bifurcations and to the four numbers of the table of section 4 |
| `make_panel.py`, `make_sheets.py` | the tiles of the blind panel; the sheets |

A design that takes the rule into its own generator should apply it to the drawn pieces before it lays its
capillaries and before it separates crossing vessels in depth: the rule needs the node table and the layer
model only, and applied afterwards it moves 0.5 crossings per eye into each other's lumens and, where
capillaries run along the twigs, lets 2 to 3 % more of the twig length touch a capillary (`../log.md`).

Scripts of single experiments and all numbers are under `../work/`; the running log is `../log.md`.
