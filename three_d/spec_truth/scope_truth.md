# The scratch truth in depth: what it is, exactly

Written on 5 December 2026, 09:41 UTC for those who will design the form of the truth volume in the package. It designs
nothing. The full result with every number is `three_d/spec_truth/scope_truth.json`.

## 0. What was read, what was run, how to read the numbers
**Read whole:** `three_d/exp1/truth` with `truth/check`; the protocol's 2.2, 3.1 to 3.7 and 12.4; addendum 2, 1.5 and
1.7; the plan. **Read in part:** the instrument's branch at commit 772b677 and the port's `interchange.py`, at the lines
named below. Of the files that count eight eyes, the sums and the entries of eyes 6001 to 6006 were read; logs that
repeat a number file were not opened. One file (`check/walls.json`) was printed whole, with a line each for eyes 6007
and 6008; neither line is used here.

**Run by this reading** (5 December 2026, 09:20 to 09:28 UTC; with the instrument of the branch, not the experiment's
snapshot): the scratch code's 23 planted tests (all pass, also with numpy set to raise); `measure.py digest` on eye 6001
(the 27 digests equal the builder's and the checker's, also under a numpy that raises); `measure.py cost` on eye 6001 at
3 mm; and two probes on eyes 6001 to 6006, `S/probe_model_grid.py` (the truth on cells of 5 um: counts, packed bytes)
and `S/probe_thin_and_crossings.py` (thin capillaries; crossings in the descriptions).

**Every eye** is a simulated prototype network read through `scene.legacy_network`: not an eye of the package, flow not
solved. Unless a line says otherwise the grid is that of the preset `angiovue_3mm`, which stands under a notice of its
own. The numbers here are counts, sizes, volumes of tubes and seconds; none is a number of the preset. A statistic of a
picture or a label rendered with that preset is marked **[N]** and is not for a text that is passed on.

**Sources:** `T/` = `three_d/exp1/truth/`; `C/` = `T/check/`; `P:` = lines of the protocol; `A2:` = lines of addendum 2;
`O/` = `src/vivarium_eye_vessels/octa/` of the instrument's branch; `S/` = `three_d/spec_truth/scope_truth/`. A bare
`:n` is a line of `T/tubes.py` (SHA-256 c1cd2ef2..., 869 lines).

## 1. The rule as built
### 1.1 A piece in space
- **Input.** A scene of the instrument. `of_scene` (:185-212) takes `scene.pieces`: the straight pieces of the network
  whose box, grown by the drawn radius and one fine pixel, meets the fine grid (`O/scene.py:1464-1503`). So the truth is
  made per scene (network, preset, centre). No piece is cut.
- **Ends.** x along the columns from the left edge of the fine grid, y along the rows from its top edge, depth below the
  ILM of the layer model, all in um (:117-131, :199-200). The depth is the node table's depth, bit for bit
  (`C/layer_check.json`). Row 0 is superior, column 0 has the smallest x.
- **Radius.** The lumen radius of the network, also where a preset draws a narrower lumen (:190-191; the instrument
  draws `radius - scatter_inset_um`, `O/scene.py:1479`). The inset is 0 in the three presets without a notice, and no
  piece of the six scenes read here is drawn narrower (`S/probe_model_grid_angiovue_3mm.json`).
- **Shape.** A cylinder about the straight line between the two nodes, with a ball of the same radius at either end
  (:3-7). The truth is the union of all pieces: a place inside two lumens counts once.
- **Edge cases.** A piece of length 0 is a ball (`C/test_planted.py:295-300`). A radius of 0 is not drawn (:297). A
  lumen of 0.2 um radius or less is drawn here and left out by the instrument's raster (`O/raster.py:124`), "not a rule
  that anyone decided" (`C/test_planted.py:405-427`). The networks hold no such piece (`C/walls.json`).

### 1.2 The share of a voxel: a closed form along depth, 16 sample points in the plane
- **Fine columns.** 4 to an A-scan in each axis (:59; the instrument's fine grid, `O/scene.py:157`): 2.467 um on 304
  A-scans over 3 mm, 3.75 um on 400 A-scans over 6 mm. The fine grid reaches 8 A-scans (32 fine columns) beyond the
  field on every side (:60, :90-114).
- **A chord.** Under the centre of a fine column the lumen of one piece is one stretch of depth, `lo` to `hi`. `chords`
  (:269-359) computes it in closed form: the two balls (:320-330) and the cylinder between its end planes (:331-354). A
  piece whose squared sine to the beam is below 1e-12 is taken as upright and is the span of its two balls (:87, :334).
  The code uses +, -, x, / and square roots only, and draws no random number. Column centres tried: those in the box of
  the piece grown by its radius, cut at the rim of the fine grid (:285-296); nothing wraps round
  (`C/test_planted.py:362-365`).
- **Union.** The chords of all pieces under one column are merged where they overlap or touch (`merged`, :379-404).
- **Fine voxels.** Depth is cut into layers of 2.5 um, layer h from 2.5 h to 2.5 h + 2.5 um below the ILM (:57,
  :362-376). A fine voxel (one fine column in one layer) holds the height of merged lumen in it, um, 64-bit (:407-437).
  Only fine voxels that hold something are kept (`Truth`, :134-179).
- **A voxel of a grid** is a block of fine voxels: 16 fine columns x (step / 2.5) layers. Its share is the sum of their
  heights over 16 x step (`voxels`, :626-712; :703), kept as float32. Top and step are whole numbers of layers
  (:647-650): 5 um is two, 12.5 um is five. A sample of 12.5 um is two and a half cells and cannot be made from cells
  (`T/README.md:131-137`).

### 1.3 Nodes, ends, the border, the top, the bottom
- **Joint.** Both pieces bring a ball, so a bend has no gap; where the radius changes the wider ball reaches into the
  thinner piece. A vessel in four pieces is the vessel in one piece to 5e-14 um (`T/planted.json`). **Free end:**
  rounded; the lumen reaches one radius beyond the node.
- **Border.** Tubes are drawn over field and margin; the margin serves displaced scans. The arrays of a grid hold the
  A-scans of the field only (`_readers`, :604-623). A piece that leaves the field gives what lies over the field
  (`C/test_planted.py:346-378`).
- **Top and bottom.** The store has every layer that holds lumen, also above the ILM (`C/test_planted.py:381-402`). A
  grid has a top and a count. Lumen over the field above or below the grid is in no voxel and is summed in `outside_um3`
  (:690-691, :711): 0 in every field measured (`T/volume_*.json`, `C/volume_by_graph.json`).
- **The model's own grid** (`model_grid`, :777-784): cell k from 5 k to 5 k + 5 um, first cell `scene.grid.k_top`, count
  `scene.grid.cells`. The instrument sets both: from 10 um above the highest point of the inner surface to 20 um below
  the deepest OPL_ONL or the deepest bottom of a slab, widened to hold every lumen (`O/scene.py:1572-1609`). Measured:
  k_top -2 and 44 to 47 cells in six eyes on `angiovue_3mm`, lumen in cells 0 to 34, 35 or 36
  (`S/probe_model_grid_angiovue_3mm.json`); 67 and 68 cells on `plex_3mm` (`C/label_check.json`); 52 on
  `angiovue_6mm_hd` (`T/cost_eye6001_6mm.json`). **The depth count is not one number per preset.**
- **Faces.** A voxel is a half-open box; a centre line on a face belongs to the voxel that begins there (P:86-87;
  `C/test_planted.py:264-276`).

### 1.4 Who has a voxel that several pieces claim, and its layer
- **`piece`:** the widest piece (largest lumen radius) with lumen in the voxel under one of its 16 column centres; among
  equal radii the one that stands first in the table (`ranks`, :215-222; :676-684, :700-704). The value is the row of
  the piece in the segment table of the network files.
- **`kind`, `bed`, `calibre_um`** are those of that piece; the calibre is twice its lumen radius (:705-707).
  **`several`:** more than one piece has lumen in the voxel (:699). **`classes`:** one bit, `(kind - 1) x 5 + bed`, for
  every kind and bed with lumen in the voxel (:225-230, :685).
- **`line`:** the widest piece whose axis passes through the voxel, found exactly, from the places where the axis
  crosses the faces of the fine voxels (`_line_voxels`, :440-476).
- `piece` is not the piece with the most lumen in the voxel and not the widest by geometry. A wide vessel that touches a
  corner has the voxel (`T/README.md:309-310`; numbers in 3.7).
- **`layer`** is the number of surfaces at or above the centre of the voxel, at the centre of its A-scan (`layer_of`,
  :715-737). Surfaces: ILM, NFL_GCL, GCL_IPL, IPL_INL, INL_OPL, OPL_ONL, RPE, BM, as far as the scene has them (:66,
  :753). Values: 0 above the ILM, 1 NFL, 2 GCL, 3 IPL, 4 INL, 5 OPL, 6 OPL_ONL to RPE, 7 RPE to BM, 8 below (:67-77). It
  comes from the scene's surfaces, not from the graph.

### 1.5 A displaced scan, and the instrument's own cells
- Every grid function takes the shifts of one volume: whole fine pixels (sx, sy) for every A-scan. The A-scan reads the
  fine columns sx to the right and sy above (:571-595), the instrument's rule (`O/acquire.py:631-650`). `layer` is taken
  at the place read (:730-732). A shift beyond the fine grid is refused (:591-594). A scan of two volumes has two
  truths; the module does not merge them.
- `en_face(scene)` (:802-811) copies `scene.cell(k).cover`: uint8, (cells, fine rows, fine columns) over field and
  margin, the share of each fine pixel over lumen in the cell times 255. It is the instrument's drawing, with level
  tubes, not this module's. `slab_cover` and `slab_label` (:814-852) make today's 2D lumen label from it.

### 1.6 The masks of the protocol's 3.3 to 3.5 belong to the experiment and are not built in `truth/`
`truth/` holds no code for them (searched for `klass`, `shown`, `cells_at_a_scans`: nothing). By A2:186-190 the files of
12.4 lie in the harness' cache, which was closed for this reading. The rules below are the protocol's words.

| name | rule | lines | whose |
|---|---|---|---|
| class voxel | `(lumen >= 0.5) \| (line >= 0)` in one draw: "the rule of the package's 2D masks, taken to voxels" | P:346-350 | experiment |
| five draws, `klass`, `both` | all pieces; arteries and veins; arteries; veins; capillaries. Wide wins over capillary; artery or vein by the draw of its own, else the larger share, artery at equal shares | P:338-342, P:427-436 | experiment |
| holder | the piece of `line` where a line passes, else of `piece`, in the draw of its own kind; gives calibre and bed | P:437-441 | experiment |
| `shown`, "the scan could show" | in at least one volume of the scan, a cell that overlaps the voxel's depths has noise-free signal above 0 and looks seen above 0 (`acquire.cells_at_a_scans`, `acquire.looks_seen`) | P:449-462 | the scan's: preset, beam, motion. The experiment has motion 0, so one mask a field |
| `under`; `k` and runs | a voxel below a thick voxel (holder of 10 um or more) that is not of its own run; artery or vein, not both, holder of 15 um or more, shown, in runs by 26 neighbours | P:480-501 | experiment (scores U and K); `under` is made from the truth alone |
| tail label | where tail is above flow and above 0 in that scan | P:503-504 | the volume maker's: signal, not truth |
| `label_lumen`, `label_large`, `label_capillary`, `k2` | projections of the above | P:544-553 | experiment (scores P, K2) |

## 2. The arrays
### 2.1 What `tubes.voxels` gives (:626-712, :740-766; `T/README.md:72-93`), in the order (depth, row, column)

| array | type | unit | meaning | what of it depends on the grid |
|---|---|---|---|---|
| `lumen` | float32 | share, 0 to 1 | part of the voxel's volume inside some lumen | the block summed; the rule does not |
| `piece` | int32 | row of the segment table; -1 none | 1.4 | which pieces reach the block |
| `kind` | uint8 | 1 artery, 2 vein, 3 capillary; 0 none | of `piece` | as `piece` |
| `bed` | int8 | 0 to 3; 4 between beds; -1 none | of `piece` | as `piece` |
| `calibre_um` | float32 | um; 0 none | twice the lumen radius of `piece` | as `piece` |
| `line` | int32 | row; -1 none | widest piece whose axis passes | the block |
| `classes` | uint16 | 15 bits | every kind and bed with lumen in the voxel | the block |
| `several` | bool | | more than one piece has lumen in the voxel | the block |
| `layer` | uint8 | 0 to 8 | 1.4 | the voxel's centre |
| `surfaces`, `top_um`, `step_um`, `outside_um3` | text, float64 | um, um^3 | the surfaces used, the top of the first sample, the step; lumen over the A-scans above or below the grid | all |
| `en_face(scene)` | uint8 | share x 255 | (cells, fine rows, fine columns): the instrument's cover of every cell | the cells of 5 um only |

In memory the nine voxel arrays take 22 bytes a voxel: 87.3 MB at 3 mm (4,158,720 voxels), 174.6 MB at 6 mm (8,320,000)
(`T/cost_eye6001_3mm.json`, `T/cost_eye6001_6mm.json`; the scratch files count a MB as 2^20 bytes).

### 2.2 The arrays of 12.4 (P:1182-1205): one file a field, 14 fields, all (16, 304, 304) or (304, 304)

| array | type | rule in short | truth or experiment |
|---|---|---|---|
| `lumen` | float32; kept as half floats (A2:189) | the draw of all pieces | truth; the grid is the experiment's |
| `klass` | uint8: 0, 1 artery, 2 vein, 3 capillary | class voxels by the five draws | experiment |
| `both` | bool | wide class voxel and not exactly one of artery, vein | experiment |
| `calibre_um` | float32, um | twice the lumen radius of the holder | experiment's holder rule |
| `bed` | int8 | the bed of the holder; -1 where `klass` is 0 | experiment's holder rule |
| `layer` | uint8 | as 1.4, at the sample's centre 12.5 s + 6.25 um | truth |
| `shown` | bool | protocol 3.3, both volumes | the scan's |
| `under` | bool | protocol 3.4 | experiment |
| `k` | uint8: 0, 1, 2 | protocol 3.5 | experiment |
| `label_lumen`, `label_large`, `label_capillary` | bool, 2D | protocol 3.6 | experiment |
| `k2` | uint8, 2D: 0 to 3 | protocol 3.6 | experiment |

What depends on the experiment's grid: the shape; the class rule itself, which was chosen because a voxel of 9.87 x 9.87
x 12.5 um is larger than a capillary (3.6); the three cells that overlap a sample in `shown` (P:454-455); the limits of
10 um, 15 um and 200 voxels; the 26 neighbours.

## 3. What was measured
### 3.1 The volume of the tubes against the shares, per bed
Each group drawn by itself; lumen over the field; eye 6001 / eye 6005; rows as mended (`C/after_mend_volume_*.json`,
`C/after_mend_ends_*.json`, `T/README.md:165-200`). The random points have a standard error of 0.06 to 0.29 %.

| group | voxels over pi r^2 length | the same with half a ball at every free end | voxels over the union by random points |
|---|---|---|---|
| bed 0 | 0.9989 / 0.9988 | 0.9932 / 0.9923 | 0.9997 / 1.0028 |
| bed 1 | 0.9830 / 0.9820 | 0.9823 / 0.9810 | 0.9983 / 1.0002 |
| bed 2 | 0.9829 / 0.9848 | 0.9824 / 0.9838 | 0.9998 / 0.9994 |
| bed 3 | 0.9867 / 0.9863 | 0.9861 / 0.9853 | 1.0007 / 0.9992 |
| bed 4, between beds | 1.0681 / 1.0858 | 1.0037 / 1.0100 | 0.9999 / 0.9935 |
| all pieces | 0.9733 / 0.9715 | the same | 0.9997 / 0.9997 |

- **A third computation by other code** (lattice points 1.5 um apart, each counted once; eyes 6001, 6005, 6003): the
  voxels over that union are 0.9981 to 1.0012 for every bed and 0.9997 to 0.9999 for all pieces
  (`C/volume_by_graph.json`). Both grids hold the store's volume to 1.000000.
- **The reference is the union, not pi r^2 length.** The vessels between beds alone are 6.8 and 8.6 % above pi r^2
  length: 1,033 free ends in 4,119 pieces (eye 6001), each with a ball that in the whole network lies inside the vessel
  it joins. All pieces together are 0.9733 and 0.9715 of it: lumens lie inside one another. The plan's "within 2 % of
  the volume of the tubes" holds for every bed only against the union (within 0.2 %).

### 3.2 Planted tubes
- `T/test_tubes.py`, 10 checks, against "is this point within the radius of a piece?" asked every 0.01 um under every
  column: largest difference in a fine voxel 0.005 um (`T/planted.json`). Level, 45 degrees, vertical (cells 3 to 12
  hold lumen), 40 um down over 3 um (no empty cell between), two through each other (the wider has the shared voxels).
  `C/test_planted.py`, 12 tests, against a rule without a closed form: also a piece above the ILM, one that leaves the
  field, sharp angles, a ball, two nodes 5 nm apart, layers and shifts; shares agree to 2e-7.
  `C/test_length_in_field.py`: 1 test.
- **A single thin tube is off by where it stands in a fine column.** Over 200 random places (seed 5): an upright tube of
  6 um has 0.89 to 1.30 of its volume, mean 0.992; a level one of 6 um 0.96 to 1.06; a level one of 3.4 um 0.84 to 1.25,
  mean 1.001 (`T/planted.json`). **A tube thinner than a fine column can be missed:** 2 um of lumen between two rows of
  centres gives no voxel at 4 columns to an A-scan and 1.03 of its volume at 16; its centre line is still marked
  (`T/test_tubes.py:156-181`).
- **Twice as fine in the plane** (8 to an A-scan; eye 6001; `T/finer_eye6001_3mm.json`): the lumen volume changes by
  0.003 %; a share by 0.013 (root mean square; largest 0.18). Voxels at least half lumen agree at a Dice of 0.977, a
  quarter 0.985, a tenth 0.990. "Any lumen" is not stable: 41,096 of 446,432 voxels (9.2 %) hold lumen at 8 and none at
  4. `piece` is the same in 83.6 % of the lumen voxels, `line` in all 149,845.

### 3.3 The largest en face share against the 2D lumen label
- **Exact.** `slab_label([slab_cover(...)])` equals `labels.labels(scene, shot)["lumen_<slab>"]` in every pixel as
  32-bit numbers (largest difference 0), and the fine cover equals `scene.slabs[slab].lumen` byte for byte: eyes 6001
  and 6005 on `angiovue_3mm`, 92,416 pixels, three slabs (`T/label_eye600*.json`); eyes 6001 and 6003 on `plex_3mm`
  (90,000 pixels, four slabs) and on `angiovue_3mm`, by the checker with a second plain reading (`C/label_check.json`).
  Still, and moving through `shift_px` of each volume (one moving scan an eye).
- **Only on the fine pixels.** If the 16 fine pixels of an A-scan are averaged first, the largest value over a slab is
  never above the label and falls short of it: on `plex_3mm` by 0.0006 to 0.061 on average (label means 0.13 to 0.53),
  by up to 0.55 in one pixel, and by more than 0.01 in 1,296 to 42,148 of 90,000 pixels (`C/label_check.json`). So the
  en face share is kept on fine pixels: 70.3 MB at 3 mm, 137.3 MB at 6 mm, in memory (`T/cost_*.json`).
- **The truth's own projection is not the label** [N]: "any lumen in the A-scan" by the true tubes and "any cover" by
  the label agree at a Dice of 0.977 (`T/scan_eye6001_3mm.json`). They are two rasters.

### 3.4 The same bytes twice; time, peak memory, size
SHA-256 of the 13 arrays of the model grid, the 13 of the experiment grid and the en face share, eye 6001 at 3 mm: the
same in three runs of the builder (`T/digest_eye6001_3mm_*.json`), two of the checker (`C/digest_*.json`) and two of
this reading, one of them under a numpy that raises (`S/own_digest_eye6001_3mm.json`). At 6 mm: 13 arrays and the en
face share, two runs (`T/digest_eye6001_6mm_*.json`). All on one machine.

| | 3 mm (eye 6001; 304 x 304 x 45; 108,109 pieces) | 6 mm (eye 6001; `angiovue_6mm_hd`; 400 x 400 x 52; 401,540 pieces) |
|---|---|---|
| the instrument's scene | 1.4 s | 5.5 s; 3.7 s |
| draw the tubes | 3.7 s; 3.9 s | 12.2 s; 14.3 s |
| lay on the model grid | 1.5 s; 1.7 s | 3.9 s; 3.3 s |
| peak memory of the process | 922 MB; 910 MB | 1,753 MB; 1,731 MB |
| of it after the scene | 407 MB | 621 MB; 583 MB |

Sources: `T/cost_eye6001_3mm.json`; `S/own_cost_eye6001_3mm.json`; `T/cost_eye6001_6mm.json`; `C/cost_6mm.json`. Six
eyes at 3 mm: draw 2.9 to 4.1 s, grid 1.3 to 1.7 s (`S/probe_model_grid_angiovue_3mm.json`). Twice as fine in the plane:
25.9 s against 5.6 s (`T/finer_eye6001_3mm.json`). Through shifts: 4.0 and 3.8 s a volume against 1.2 s still
(`T/scan_eye6001_3mm.json`).

**Size of a file.** The scratch form writes none (`T/README.md:315`). Packed in memory by this reading
(`numpy.savez_compressed`; six eyes; 304 x 304 x 44 to 47; `S/probe_model_grid_angiovue_3mm.json`):

| what | MB packed (10^6 bytes) |
|---|---|
| all nine arrays of 2.1 | 4.86 to 5.53 |
| `lumen` as float32 / as float16 / as a byte of 255 | 1.56 to 1.83 / 0.90 to 1.05 / 0.55 to 0.65 |
| `piece` / `calibre_um` / `line` | 0.93 to 1.08 / 0.86 to 0.97 / 0.48 to 0.56 |
| `classes` / `kind` / `bed` / `several` / `layer` | 0.30 to 0.35 / 0.23 to 0.26 / 0.23 to 0.26 / 0.20 to 0.22 / 0.04 to 0.05 |
| en face share, field and margin (72 to 77 MB raw) / the field alone | 2.91 to 3.31 / 2.61 to 2.96 |

As float16 a share is off by 0.00024 at most. As a byte, 6,466 to 7,491 voxels with lumen a field round to 0. The plan's
"about 3 to 4 MB" is another prototype's (six arrays, 35 cells of `plex_3mm`, no en face share:
`inputs/scope_code.json`).

### 3.5 The faults of depth (eight 3 mm fields summed; `T/faults_of_depth.json`, `T/README.md:233-281`)
Nothing is mended. 2,991,981 voxels of the model grid hold lumen.
- **Lumens through each other:** 3,815 places; 36,914 pairs of pieces; 32,374 voxels (1.08 %); 0.0020 mm^3 claimed twice
  (0.49 % of 0.40 mm^3). Voxels by kinds: artery and capillary 13,122; vein and capillary 7,654; two capillaries 5,447;
  artery and vein 4,489; two arteries 3,082; two veins 994. "Two vessels" means: no common node, and more than max(2,
  ceil(2 (r1 + r2) / 10 um)) pieces between them along the graph (`T/faults.py:35-41`). **That rule is an assumption and
  was not varied.** Without it 223,959 pairs overlap; the rule takes 187,045 as one vessel.
- **Walls below a layer.** Drawn vessels (arteries and veins of bed 1), lower wall below INL_OPL: 0 of 544.6 mm; below
  IPL_INL: 0; below GCL_IPL: 3.7 mm, of which 1.6 mm in vessels of 15 um or more (267.4 mm). Nothing was counted at 6 mm
  (`T/README.md:325`); the plan's 3.6 % and 0.6 % at 6 mm are another check's.
- **Nerve fibre bed.** Capillaries of bed 0 with their centre below NFL_GCL: 111.6 of 516.2 mm (21.6 %; 19.6 to 26.5 %
  by eye); 42,433 of 176,153 voxels. In eye 6001 the centres lie 2 to 43 um below the surface (median 20), 1.0 to 1.8 mm
  from the fovea (`T/bed0_eye6001_3mm.json`).
- **Other beds.** Intermediate bed, lumen reaching outside its thickness: 10.9 of 1,756 mm (0.62 %). Against bands that
  are ASSUMED (`T/faults.py:227-247`): bed 1 centre outside 5.8 of 2,021 mm; beds 3 and 4: 0. **Nodes close together:**
  nearest two 3.06 nm (eye 6006); 4 pairs within 10 nm, 43 within 100 nm, 449 within 1 um; no piece of length 0.
- **How often the wider piece was chosen.** 84 % of the lumen voxels hold several pieces (mostly neighbours along one
  vessel); 121,933 hold two kinds (4.1 %), 119,418 two beds (4.0 %), 199,119 either (6.7 %). On the experiment's grid:
  4.9 % and 4.6 % of 1,786,958.

### 3.6 The positive class: why "half lumen by volume" leaves capillaries out
**Arithmetic** (P:352-354): a voxel of the experiment is 9.87 x 9.87 x 12.5 um. A centred lumen of 6 um fills 22.9 % of
it, one of 8 um 40.8 %, one of 10 um 63.7 %. The capillaries of these eyes have a median calibre of 6.1 to 7.1 um.
**Counted:** of the voxels that a centre line passes, the share that a threshold on `lumen` keeps (left
`T/positive_class.json`; right `S/probe_model_grid_angiovue_3mm.json`, the same count on the model grid):

| centre line of | experiment grid, eight fields: half / quarter / tenth | cells of 5 um, six fields: half / quarter / tenth |
|---|---|---|
| capillaries | 1.3 / 27.5 / 78.6 % | 19.4 / 66.3 / 94.6 % |
| capillaries between beds | 2.1 / 41.2 / 83.5 % | 11.9 / 65.1 / 96.5 % |
| arteries and veins | 49.2 / 83.6 / 98.6 % | 78.0 / 96.8 / 100.0 % |
| lumen under 8 um | 0.6 / 23.7 / 76.7 % | 16.3 / 63.9 / 94.2 % |
| lumen 8 to 15 um | 20.8 / 71.5 / 97.6 % | 64.5 / 94.9 / 100 % |
| lumen 15 to 25 um | 96.3 / 100 / 100 % | 100.0 / 100 / 100 % |

- **On cells of 5 um, too, "at least half" is not the capillaries**: four fifths of their centre-line voxels fall below
  it. It depends on where a capillary lies in a cell. Every centre-line voxel holds some lumen on both grids.
- **The class "half, or the centre line".** Experiment grid: 109,887 to 130,672 voxels a field, with 80 to 82 % of the
  lumen volume (P:384, P:395-396). Cells of 5 um, six eyes: 151,563 to 180,928 voxels a field and 77.0 to 78.2 % of the
  volume; "half" alone has 56,420 to 96,678 voxels and 46.9 to 58.2 % of the volume (this reading).
- **Its cost.** A centre line that clips a corner makes a class voxel: 938 of 123,206 line voxels are passed for less
  than 0.05 um and 14.8 % for less than 1 um (experiment grid); 1,334 of 149,845 and 16.9 % on the cells
  (`C/line_lengths.json`, eye 6001).

### 3.7 What the checker found, and what was mended after
1. **A slip in `length_in_field_um`**, a function that only the checks use: a piece without extent along x or y that
   lies beside the field was given its whole length (44 capillary pieces between beds in eye 6001, 0.46 mm). Mended on 5
   December 2026 (`C/mend_length_in_field.diff`; :250-255); a test fails before and passes after (`C/mend_before.log`,
   `C/test_length_in_field.py`). No array changed. The rows of 3.1 were made again. Stale since: `T/volume_*.json`,
   `T/ends_*.json`, and the capillary length between beds in `T/faults_of_depth.json` (173.38 mm; 169.23 mm after).
2. **`piece` follows the 16 column centres, not the geometry.** In 2,000 lumen voxels of eye 6001 the module's own rule
   is met in all (share to 3e-8). But in 294 of them (model grid; 319 on the experiment's) another piece is the widest
   whose lumen reaches the box: 96 of the same calibre, 8 of another kind, 15 of another bed; the calibre is short by
   0.2 um in the median and by up to 21.9 um (`C/piece_and_line.json`).
3. **A sum over labels is not the volume of a bed.** A voxel has one share (all pieces) and one bed (the widest piece).
   Lumen summed over the voxels labelled bed 0 is 0.92 of bed 0 drawn by itself (0.89 to 0.90 on the experiment's grid);
   capillaries 0.93 to 0.95; arteries and veins 1.02 to 1.03 (`C/bed_by_label.json`, eyes 6001 and 6005, both grids).
   The protocol therefore draws each kind by itself.
4. **`line` names one piece a voxel.** Of 95,903 pieces whose axis passes the model grid, 15,501 have no voxel of their
   own (21,106 on the experiment's grid); a wider or earlier piece has each of their voxels. All 998.79 mm of centre
   line lie in marked voxels; 8.0 % of the marked voxels hold less than 1 um of it (`C/piece_and_line.json`,
   `C/line_total_length.json`).
5. **The fault count misses shallow overlaps.** By geometry (axes nearer than r1 + r2) 6,813 pairs go through each other
   in eye 6001 and 6,265 in eye 6005; under a column centre 5,885 and 5,476. The pairs missed overlap by 0.44 um in the
   median (`C/faults_6001.json`, `C/faults_6005.json`).
6. **Confirmed by other code:** the volume (3.1); the label on a second preset (3.3); the layer of every voxel and the
   frame (0 differ; `C/layer_check.json`); a displaced scan against a plain reading (share to 3e-8, `piece` equal;
   `C/through_shifts.json`); the digests; the cost at 6 mm; that 0 to 200 um holds every wall of the six fields read
   here (highest 3.2 to 3.8 um, lowest 174 to 182 um below the ILM; `C/walls.json`).
7. **One trace does not close.** `C/mend_after.log` records the SHA-256 39219d0a... for the mended module at 01:33; the
   module as it stands (01:34) has c1cd2ef2.... Its diff against the text before the mend shows the one mend only; tests
   and digests were run after 01:34.

## 4. What a package form needs that the scratch form lacks
### 4.1 Tied to prototype networks read through the legacy adapter
- **Every measurement** went through `scene.legacy_network` (`T/measure.py:34-42`, `T/faults.py:44-53`,
  `C/common.py:25-35`). The module itself takes any scene. No network of the package was ever drawn (`T/README.md:324`).
- **What those networks are** (`S/probe_model_grid_angiovue_3mm.json`, eye 6001): no `format_version`; segment columns
  a, b, radius, kind, bed, flow, speed, role, unit, link; node columns x, y, depth, pressure; no `strand`, `pathway`,
  `tree_segment`, `tree_node`. The adapter sets `role` from the kind and `strand` and `tree_segment` to -1
  (`O/scene.py:1136-1140`). Flow is not solved, so nothing about speed was tried.
- **Their layer file** has six surfaces: no `z_ilm`, `z_hfl_onl`, `z_elm`, `z_ez`, `z_bm`. The adapter puts the inner
  surface at depth 0 and constructs the pigment epithelium above Bruch's membrane (`O/scene.py:1148-1157`,
  `:1259-1284`). So here the inner surface is a plane (0.0 um everywhere in six eyes) and **no voxel of layer 0 holds
  lumen**. In a network of the exchange format the inner surface rises above depth 0 where a wide vessel leaves a thin
  retina (`O/surfaces.py:23-25`): a top of the depth axis that moves, and lumen in layer 0, were never met.
- **`layer` knows eight surfaces**; the exchange format has eleven. Layers 6 and 7 rest on the adapter's outer retina,
  which "is not that of the layer model" (`O/scene.py:1153-1157`).
- **Crossings.** `truth/` reads none. The descriptions of the prototypes do hold them: 230 to 294 entries a network,
  each with x, y and `artery_on_top` (186 to 228 with the artery on top; `S/probe_thin_and_crossings.json`). The port's
  format has the same three keys (`retina/interchange.py:285` of the port's branch).

### 4.2 What changes on a grid of 5 um cells
- The depth count follows the eye and the preset (1.3): the plan's "A-scans x A-scans x depth cells" has no fixed third
  number yet. Lumen voxels: 343,788 to 415,067 a field of 4.07 to 4.34 million (8.1 to 9.7 %); 84 % of them hold several
  pieces (3.5). The plan's "about 2 % of the lumen voxels" claimed by two pieces is not what was measured: 1.08 % lie in
  two vessels by the fault rule, 4.1 % hold two kinds.
- "At least half lumen" keeps 19 % of the capillary centre-line voxels (3.6). The scratch arrays from which a recipient
  can make a class are `lumen` and `line`. The plan's list for the file has none of `line`, `classes`, `several`.
- **The plane is sampled four times an A-scan whatever the pitch.** A fine column is 2.34 to 2.5 um on the three 3 mm
  grids, 3.0 um on `plex_6mm`, 3.75 um on `angiovue_6mm_hd` and 4.69 um on `triton_6mm`. A lumen thinner than a fine
  column can vanish from `lumen` (3.2). By the lumens of the six 3 mm fields: none of the capillary length is that thin
  on the 3 mm grids and on `plex_6mm`; 0.003 to 0.08 % on `angiovue_6mm_hd`; 0.4 to 4.3 % on `triton_6mm`
  (`S/probe_thin_and_crossings.json`). The lumens of a 6 mm field were not read.
- The en face share exists on cells of 5 um and fine pixels only; it has no form on another depth step
  (`T/README.md:313-314`).
- Steep vessels are where the truth and the cells part: about half of the length between beds is steeper than 45 degrees
  (47.8 to 53.1 %; beds 0 and 1 about a tenth, bed 2 5 to 7 %, bed 3 none; `S/probe_thin_and_crossings.json`). The level
  rule keeps 0.73 and 0.72 of their height (`T/level_eye600*.json`).

### 4.3 What the scratch form does not have at all
- **A file.** Arrays are made in memory (`T/README.md:315`). No names in a data set, no entries of a data dictionary, no
  sentence of a README, no check against a dictionary, no command.
- **What a scan could show.** Defined for the experiment's grid and motion 0 (1.6); not in `truth/`.
- **One truth for a scan of two volumes.** The share of a merged scan is the mean of two shares; `piece`, `kind` and
  `bed` cannot be averaged, and the module does not choose (`T/README.md:158-161`). The instrument has no motion along
  depth.
- **A left eye.** The data set flips every picture and label of a left eye as it is written (`O/dataset.py:73-77`);
  nothing here was flipped.
- **A rule for the least lumen and for the inset of a preset** (1.1). **Mended eyes:** the faults of 3.5 are in the
  arrays as truth, and their counter is scratch code with assumed rules, no column of an eye.

### 4.4 What is untested, and what is slow
- **Untested** (`T/README.md:324-327`, and this reading): any preset but `angiovue_3mm`, `angiovue_6mm_hd` and, for the
  label only, `plex_3mm`; volume and faults at 6 mm; the fault rule under another threshold; a second machine; more than
  one moving scan an eye; memory with 8 fine columns to an A-scan; `plex_6mm`, the largest grid (500 A-scans, 2,064 fine
  columns a side).
- **Memory at 6 mm** stays under the plan's 2 GB by a quarter of a GB on `angiovue_6mm_hd` (1.73 to 1.75 GB; 0.6 GB of
  it is the instrument's scene). Nothing larger was run.
- **Slow parts:** drawing (3 to 4 s at 3 mm, 12 to 14 s at 6 mm); a volume through shifts (3 times a still one); the
  experiment's five draws a field; 8 fine columns (4.6 times); the fault count (about 11 s an eye; `C/after_mend.log`).
- **The tests are scratch tests.** 23 planted tests import the module by its path; the checks on eyes are scripts with
  number files. Tests and digests hold under a numpy that raises (this reading).

## 5. Not settled, and not checked
**Not settled** (nothing here decides it):
- Which reference a test of the volume names: the union holds to 0.2 %; pi r^2 length does not. How many depth cells a
  file has, and what layer a voxel above depth 0 has.
- Whether `piece` should follow the column centres (as built) or the geometry, and whether one kind a voxel is enough
  where 4.1 % of the lumen voxels hold two.
- Whether a truth volume on the grid of a noticed preset is "a label rendered with" it. It takes from the preset the
  A-scans, the field and, through the scene, the depth axis.
- Whether the lumen that the instrument leaves out or draws narrower is truth. The fault rule's threshold; the bands of
  beds 1, 3 and 4.
- Why two counts of "capillary centre-line voxels at least half lumen" differ: 1.3 % summed over eight fields
  (`T/positive_class.json`) against 1.6 to 4.5 % by eye in the protocol (P:380). They may count different voxels; the
  protocol's script was closed for this reading.

**Not checked by this reading:** the files of 12.4 and the code that writes them; anything at 6 mm (only the 3 mm
networks of eyes 6001 to 6006 were open); eyes 6007 and 6008; a second machine; the instrument's specification; how the
experiment's snapshot of the instrument differs from the branch (the digests of eye 6001 do not).
