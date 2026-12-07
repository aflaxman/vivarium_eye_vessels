### 3.2 Every seed that the step takes

- **Eyes**, as above: 558001 to 558016 and 385001 to 385006. The number of an eye is also the
  number e of its field in every seed of a scan.
- **Scans.** The instrument's seed of scan q of field e is 100 e + q. Training: 55800100 to
  55800105, 55800200 to 55800205, and so on to 55801600 to 55801605 (96 seeds). Thresholds:
  38500100 to 38500105 and 38500200 to 38500205 (12 seeds; each serves the scan of the random
  and of the held family, and the six of eye 385001 also the control of 4.3). Development:
  38500300 to 38500303, 38500400 to 38500403, 38500500 to 38500503 and 38500600 to 38500603 (16
  seeds). Every other random field of a scan comes from
  `numpy.random.default_rng([e, q, family, stream])`, with the family number 2 for random, 3 for
  held and 0 for the control as built, and the streams 0 to 4, as the unchanged maker has it.
- **Trainings.** 90 for both runs (ruling 6). It sets Python, NumPy and PyTorch, so both runs
  start from the same first weights. Their windows come from the generators `[0, 90, 8000]` and
  `[0, 90, 16000]`, so they are other windows, as with the twins of 3D-1. 91 for the rehearsal
  *(proposal)*: generator `[0, 91, 200]`. The fixed windows of the loss come from the generator
  `[0, 99]`, as in 3D-1; they are drawn from other volumes here, so they are other windows. 90
  and 91 are entered into the register as used by this step; rule 1 asks that the later test
  uses neither.
- **Set aside, and taken only by the rule of 3.3** *(proposal)*: 558017 to 558020 and 385007 to
  385010.
- **Not touched:** 444001 to 444999 and the scan seeds 44400100 to 44499999 (rule 3); 366001 to
  366050 (no tube field); 385035 and 385090 (rule 5).

They are entered into the register on the day this text is fixed, with what is done on which
eyes (ruling 14). The register lies outside the step's folder, and no process of the step writes
it. What the gate looks for in `register.json` *(proposal)*: entries whose `runs` hold the
numbers above, whose `use` names this step and the SHA-256 of this text, and whose `maker` names
the commit of the grower. There is one entry for each use, and it says what the step does with
its numbers:

| kind | numbers | what the entry says |
|---|---|---|
| eye | 558001 to 558016 | training eyes of step 0: grown; arm R is trained on their 96 random scans, twice |
| eye | 385001, 385002 | threshold eyes of step 0: grown, and grown again with every row drawn for a count; the thresholds of every look and end are set on their random scans; the checks are asked of their 24 scans |
| eye | 385003 to 385006 | development eyes of step 0: grown, and grown again with every row drawn for a count; arm R is scored on their 16 held scans at the sixteen looks of the long run and at the end of the short run, and the scores are sealed; the form of the later experiment is chosen with them |
| eye | 558017 to 558020, 385007 to 385010 | set aside by step 0 for a seed that the package refuses (3.3) |
| scan | the 124 seeds above | the scans of step 0 |
| training | 90, 91 | the two runs and the rehearsal of step 0; the later test uses neither |

The gate stops without these entries. When the step has ended, the same entries are completed
with what was done, and the result names them.

### 3.3 The field, and how an eye is grown

The field is 3 mm at the fovea: centre (0.0, 0.0) mm, side 3.0 mm. The eye is grown with the
package's defaults; the step sets no parameter for the 22 networks of its volumes (ruling 9).
That is a choice: rule 4 names the commit and the field, and no parameter.

What the choice bears on. One default is the rule for which arteries and veins a network draws
(`stems` = 1, "kept segments and stems"). It keeps what a fundus photograph shows and lets
thinner vessels end in short stems. By the package's own document at the commit this leaves too
few labelled vessels: 7.6 crossings of a labelled artery and a labelled vein in a field, as the
mean of eight eyes, where 17.2 are marked on real pictures; with every row drawn (`stems` = 0)
the same eyes have 20.2 (`docs/model.md`, section 10, the capillary beds, item 1; section 12.6).
U rests on places where one vessel lies under another. The prototype networks of 3D-1 were most
likely made with every row drawn; that could not be checked (the package note, 1.5).

The flow is not solved, which is the default, so a volume renders every vessel at full signal
and there is no label of speed. One process grows one eye, with the four lines of the package's
own document at that commit (`docs/model.md`, section 12):

    state = plexus.run(seed)
    table = network.vessel_network(state, seed)
    nodes, segments, meta, layer_grid = capillaries.network(state, table, (0.0, 0.0), 3.0)
    interchange.save(prefix, nodes, segments, meta, layer_grid)

The prefix is `networks/eye<seed>_3mm_fovea` in the step's folder; `interchange.save` writes four
files under it.

**Six networks with every row drawn** (ruling 9). For the two threshold eyes and the four
development eyes the network of the same field is built a second time from the same eye, with
the parameters with which the package rebuilds the prototype's networks: the two files of
`tests/reference/` in the grower's checkout (2.5). Looked up for this text: they differ from the
defaults in two parameters of the beds, `stems` (0, every row drawn, for 1) and `halo` (1.0 mm
for 1.5 mm: what is built beyond the margin and not saved); the 77 parameters of the layers are
the defaults. The third line then reads:

    params = json.load(open("tests/reference/params.json"))
    layers = capillaries.eye_layers(state, json.load(open("tests/reference/layer_params.json")))
    nodes, segments, meta, layer_grid = capillaries.network(
        state, table, (0.0, 0.0), 3.0, params=params, layers=layers)

These six networks serve the count of 5.2 and nothing else: no volume is made of them, no check
is run on them and nothing is trained on them. Each is written to a scratch place in the step's
folder, grown twice like every network of the step (3.4), counted, and removed; its digests stay
in `eyes.json` *(proposal: that they are removed)*.

If the package refuses a seed (the eye is no finished eye, or the field cannot be built), the
refusal is written with the package's own words, and the lowest number that is set aside for
that part is taken in its place *(proposal)*. Such a number is entered into the register when it
is taken. An eye that the package grows is never replaced.

### 3.4 Growing an eye twice gives the same bytes: how that is shown

Every one of the 22 eyes is grown twice, in two processes that are started apart
*(proposal: every eye, not a sample)*. The first writes the four files into `networks/`. The
second writes into a scratch place inside the step's folder, takes the SHA-256 of its four
files, and removes them. The step goes on only if, for every eye, the four digests of the second
growth are those of the first. An eye whose two growths differ stops the step until the
coordinator has decided in writing; it is not grown a third time to see which pair agrees. The
six networks with every row drawn are held the same way.

One thing in the four files does not come from the grower. The description of a network names
the version of the package that `/opt/vev` has installed (2.1), and the main checkout behind
that installation is in work. Every growth writes into `eyes.json` what
`network.package_version()` gave, and the gate holds that version unchanged from the first
growth to the second (ruling 12). If the package is installed again between two growths, the
description differs though no vessel does. Where the two growths of an eye differ in the
description alone, and there in that version alone, the step stops as for any other difference
(7.4); the record says that the version is what differs, and the coordinator decides in
writing.

What this shows: the same bytes on this machine, with these libraries, on this day. It does not
show them for another machine (the package's document names differences of a few nodes between
machines).

### 3.5 What is recorded of each eye

In `eyes.json`, one entry an eye, and one more for each of the six networks with every row
drawn:

- the seed and its part;
- the commit and the source digest of the grower, and the file from which the package was
  loaded;
- for both growths, what `network.package_version()` gave: the version that the description of
  the network names, which is not the grower's (2.1);
- for both growths, the SHA-256 and the size of each of the four files;
- the seconds of the growth, of the node table, of the network and of the writing, and the peak
  memory of the process;
- the numbers of nodes and of pieces, and the pieces by kind (artery, vein, capillary);
- from the description of the network: the field (centre, side, margin), the format version,
  that the flow is not solved, and by which rule the drawn vessels were taken from the node
  table (its entry `drawn`, and `stems` and `halo` among its parameters);
- of the growth: the number of steps, the day, that development is complete, and the edges that
  an artery and a vein still share;
- the versions of 2.4, and the time.

The result says in these words: "The description of a network names the version of the package
that is installed in the instrument's Python. It is not the version of the grower. The grower is
held by its commit and its digest."

No picture of an eye is drawn.
