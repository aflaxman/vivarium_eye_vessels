# The truth in depth, drawn from the graph

Scratch code of experiment 3D-1 (step 3 of its plan). It is not in the package and has not
been reviewed by a second reader.

A 3D label must say what lies in every voxel. The instrument's depth cells do not hold that
for steep vessels: its raster draws every piece as a level tube, and a vertical piece as a
disc at its start. This module draws every piece of a network as a true tube in space, a
cylinder between its two nodes with a ball at either end, and keeps the union of the tubes.

How much that matters, on eyes 6001 and 6005 at 3 mm (`against_level_tubes.py`): for the
vessels between beds the level rule fills 0.893 and 0.892 of the fine voxels that the true
tubes touch, and keeps 0.731 and 0.719 of their height along the beam. For the four beds it
fills 0.971 to 0.998 of the voxels and keeps 0.941 to 0.998 of the height. An earlier
scratch check with other code and a sample every 0.5 um (`three_d/judge/check_graph.py`)
found 0.903 and 0.719 for the vessels between beds of eye 6005.

Every number below was made on simulated eyes: the prototype networks
`octa/round3/combined/networks/eye600N_3mm_fovea` (seeds 6001 to 6008) and
`eye6001_6mm_fovea`, read through `scene.legacy_network`. They are not the package's
networks, and their flow is not solved (no speed). Nothing real was read. The 3 mm numbers
use the grid of the preset `angiovue_3mm`, which is under a non-commercial notice of its
own: numbers may be reported, no array or picture made with it goes to anybody.

## Files

| File | What it is |
|---|---|
| `tubes.py` | the module (numpy alone) |
| `test_tubes.py` | planted tubes with known voxels: `python -B -m pytest -q test_tubes.py` |
| `measure.py` | the measurements on eyes: modes `volume`, `ends`, `label`, `cost`, `digest`, `finer` |
| `faults.py`, `summarise_faults.py` | the count of the faults of depth |
| `look_bed0.py`, `look_bed0_raw.py` | where the bed-0 capillaries below their layer lie, read two ways |
| `against_level_tubes.py` | the true tubes against the level-tube rule of the instrument's raster |
| `positive_class.py` | how much of each kind of vessel a threshold on the lumen share keeps |
| `through_a_scan.py` | the voxels as each volume of one moving scan read them |
| `run_all.sh` | the order in which the measurements were run |
| `check/` | a second set of checks by other code: planted tubes held against another rule, the volume against a lattice of points, the 2D label for two presets, the piece of 2,000 voxels by brute force, the centre lines walked, the faults counted again |
| `faults_of_depth.json` | the counts, per eye and summed (`all_eyes`) |
| `planted.json`, `volume_*.json`, `ends_*.json`, `label_*.json`, `cost_*.json`, `digest_*.json`, `finer_*.json`, `bed0_*.json`, `level_*.json`, `positive_class.json`, `scan_*.json` | the numbers quoted here |

Run with `PYTHONPATH=<exp1>/src_octa/src /opt/vev/bin/python -B`.

## Interface

```python
import tubes as tb
tubes, plane = tb.of_scene(scene)            # scene = scene.build_scene(...) of the instrument
truth = tb.draw(tubes, plane)                # the tubes, kept sparse (3.7 s at 3 mm)
made = tb.model_grid(truth, scene)           # A-scans x A-scans x depth cells of 5 um
made = tb.experiment_grid(truth, scene)      # 304 x 304 A-scans x 16 samples of 12.5 um
made = tb.experiment_grid(truth, scene, shifts)   # as one volume of a displaced scan read it
cover = tb.en_face(scene)                    # the instrument's own cells, not drawn again
label = tb.slab_label([tb.slab_cover(cover, scene, "deep")])   # today's 2D lumen label
```

- `of_scene(scene, fine=4) -> (Tubes, Plane)`. Takes a scene of the instrument. `Tubes` holds
  plain arrays over the pieces: the two ends `a_um`, `b_um` (x along the columns, y along the
  rows, depth below the inner limiting membrane, um), `radius_um` (the lumen radius of the
  network), `kind`, `bed`, `row` (row in the segment table) and `nodes`. `fine` is the number
  of fine columns to an A-scan in each axis: 4 is the fine grid of the instrument, 8 costs
  four times as much.
- `draw(tubes, plane, chosen=None) -> Truth`. Draws all tubes, or those of `chosen`.
- `model_grid`, `experiment_grid`, and `voxels(truth, first_um, step_um, count, shifts=None)`
  for any depth grid cut at whole layers of 2.5 um. Each returns a dict of arrays.
- `shifts_of(shot)`: the shifts of every volume of a shot, as its record gives them.
- `en_face(scene)`, `slab_cover(cover, scene, slab, shifts=None)`, `slab_label(of_volumes)`,
  `a_scan_share(cover, scene)`: what the instrument's cells hold.
- `volume_um3(truth)`, `tube_volume_um3(tubes, plane)`, `length_in_field_um(tubes, plane)`:
  for checks.

## The arrays

Order: (depth, row, column). Depth runs from the top down. Row 0 is the superior edge and
column 0 has the smallest x, as in the pictures of the instrument. All depths are counted
from the inner limiting membrane of the layer model, so every grid is flat at its top.

| Array | Type | Meaning |
|---|---|---|
| `lumen` | float32, 0 to 1 | The share of the voxel's volume that lies inside the lumen of some vessel. |
| `piece` | int32 | The row in the segment table of the piece that has the voxel: the widest piece with lumen in it; -1 for none. |
| `kind` | uint8 | The kind of that piece: 1 artery, 2 vein, 3 capillary; 0 for none. |
| `bed` | int8 | The bed of that piece: 0 to 3, or 4 for a vessel between beds; -1 for none. |
| `calibre_um` | float32, um | The lumen diameter of that piece; 0 for none. |
| `line` | int32 | The row of the widest piece whose centre line passes through the voxel; -1 for none. |
| `classes` | uint16 | One bit, `(kind - 1) * 5 + bed`, for every kind and bed that has lumen in the voxel. |
| `several` | bool | Whether more than one piece has lumen in the voxel. |
| `layer` | uint8 | The layer of the voxel's centre: the number of surfaces at or above it (0 above the ILM, 1 NFL, 2 GCL, 3 IPL, 4 INL, 5 OPL, 6 from OPL_ONL to RPE, 7 RPE to BM, 8 below). |
| `surfaces`, `top_um`, `step_um` | | The names of the surfaces used, the top of the first sample and the depth step. |
| `outside_um3` | float64, um^3 | Lumen over the A-scans that lies above or below the grid (0 in every field measured). |
| `en_face(scene)` | uint8, (cells, fine rows, fine columns) | The share of each fine pixel that lies over lumen in each depth cell, times 255: `scene.cell(k).cover`, over field and margin. |

Among pieces of the same radius the one that stands first in the table has the voxel.

## How a tube is drawn, and how exact it is

The plane is cut into fine columns, four to an A-scan in each axis (2.47 um at 3 mm). Under
the centre of a fine column the lumen of one piece is one stretch of depth, computed in
closed form. Stretches of several pieces under one column are merged where they overlap. So
the truth is exact along depth and sampled at the centres of the fine columns in the plane.

- Against a plain rule (is this point within the radius of a piece?) asked every 0.01 um
  under every column: the largest difference in a fine voxel is 0.005 um, in ten planted
  cases (`test_tubes.py`, `planted.json`).
- A vessel cut into four pieces is the vessel in one piece to 5e-14 um.
- A single thin tube is off by where it stands in a fine column. Over 200 random places
  (seed 5): an upright tube of 6 um has 0.89 to 1.30 of its volume, mean 0.992; a level tube
  of 6 um 0.96 to 1.06, mean 1.003; a level tube of 3.4 um 0.84 to 1.25, mean 1.001.
- A tube thinner than a fine column can be missed where it runs between two rows of column
  centres (planted: 2 um of lumen, no voxel found at 4 columns to an A-scan; 1.03 of its
  volume at 16). The thinnest lumen of eye 6001 is 3.3 um. The centre line does not
  depend on this: it marks every voxel that the axis passes.
- Sampling the plane twice as finely (8 columns to an A-scan; eye 6001 at 3 mm,
  `measure.py finer`, 26 s against 6 s) changes the lumen volume by 0.003 %. The share of a
  voxel of the model grid differs by 0.013 (root mean square; mean share 0.243; largest
  0.18). Voxels that are at least half lumen agree at a Dice of 0.977, at least a quarter
  0.985, at least a tenth 0.990. "Any lumen at all" is not stable: 41,096 of 446,432 voxels
  (9.2 %) hold lumen at 8 columns and none at 4, where the edge of a tube passes between
  column centres. The piece is the same in 83.6 % of the voxels with lumen. The centre line
  is the same in every voxel (149,845). So a positive class is better set by a share or by
  the centre line than by "share above 0".

## The two grids

- **The model's own**: the A-scans of the preset x the depth cells of the scene, 5 um each;
  cell k lies 5 k to 5 k + 5 um below the ILM and the first is `scene.grid.k_top` (-2 at
  3 mm: 304 x 304 x 45).
- **The experiment's**: 304 x 304 A-scans x 16 samples of 12.5 um; sample n lies 12.5 n to
  12.5 n + 12.5 um below the ILM.

Both are sums of the same fine voxels: fine columns x layers of 2.5 um. A cell is 16 columns
x 2 layers, a sample 16 columns x 5 layers. The share of a voxel is the lumen height summed
over its fine voxels, over 16 times its depth step. So a share of volume stays a share of
volume. A sample of 12.5 um is two and a half cells: it is not a mean of cells, and it
cannot be made from the cell grid without the half cell. Checked: the lumen volume is the
same on both grids to within 1e-3 um^3 of 4,547 (planted), and on the model grid it is the
store's volume to 1 part in 10^10 (eyes 6001 and 6005).

## A displaced scan

`model_grid(truth, scene, shifts)` and `experiment_grid(truth, scene, shifts)` take the
shifts of one volume as the record of a shot gives them:
`shot.record["volumes"][v]["shift_px"]` (`shifts_of(shot)` lists them), whole fine pixels
(sx, sy) for every A-scan. The
A-scan then reads the fine columns sx to the right of its own and sy above, the instrument's
rule. `layer` is taken at the place that was read. Checked: zero shifts give the same bytes
as no shifts; a shift of one A-scan moves the arrays by one column or row; and through the
shifts of a real moving scan the en face share gives the instrument's 2D label exactly (see
(c)).

On one moving scan the voxels themselves were read (`through_a_scan.py`; eye 6001, scan seed
2, motion 3.0; 5,096 and 8,208 displaced A-scans in the two volumes). At the A-scans without
a shift every array is the still one, exactly. At the displaced A-scans the projection of
the truth agrees with the instrument's 2D label, read through the same shifts, at a Dice of
0.980 and 0.976; without the shifts it is 0.894 and 0.878. The experiment's grid takes 4.0 s
a volume through shifts and 1.2 s still.

What is missing: a scan of two volumes has two sets of shifts, so it has two truths. The
share of the merged scan is the mean of the two shares, as the 2D label does it; the piece,
kind and bed cannot be averaged, and this module does not choose between the volumes. The
instrument moves a scan in the plane only, so nothing is read for motion along depth.

## How it was tested

(a) **Volume per bed** (`measure.py volume` and `ends`; each group drawn by itself; lumen
over the field; eye 6001 / eye 6005). "Free ends" adds half a ball at every end of a piece
that no other piece of the group shares.

| Group | voxels over pi r^2 length | over pi r^2 length with free ends | over the union by random points |
|---|---|---|---|
| bed 0 | 0.9989 / 0.9988 | 0.9932 / 0.9923 | 0.9997 / 1.0028 |
| bed 1 | 0.9830 / 0.9820 | 0.9823 / 0.9810 | 0.9983 / 1.0002 |
| bed 2 | 0.9829 / 0.9848 | 0.9824 / 0.9838 | 0.9998 / 0.9994 |
| bed 3 | 0.9867 / 0.9863 | 0.9861 / 0.9853 | 1.0007 / 0.9992 |
| bed 4, between beds | 1.0681 / 1.0858 | 1.0037 / 1.0100 | 0.9999 / 0.9935 |
| all pieces together | 0.9733 / 0.9715 | the same | 0.9997 / 0.9997 |

Beds 0 to 3 are within 2 % of pi r^2 length. The vessels between beds by themselves are 6.8
and 8.6 % above it: a group of 4,119 pieces has 1,033 free ends (eye 6001), and each has a
ball that in the whole network lies inside the vessel it joins. With those balls counted,
all five groups are within 2 % (-1.9 to +1.0 %). What is left, 0.7 to 1.9 %, is lumen that
pieces share where three or more meet (3,782 such nodes in bed 1 of eye 6001). The third
column is a second computation by other code: random points in every tube, each counted
once however many tubes hold it, by the plain distance rule (standard error 0.06 to 0.29 %).
All pieces together are 2.7 and 2.8 % below pi r^2 length, because lumens lie inside one
another (a branch inside its trunk, and the faults below).

The number to hold the voxels against is the union (the third column), not pi r^2 length:
a label for every voxel counts each place once. A third computation by other code
(`check/volume_by_graph.py`: points 1.5 um apart, each counted once; eyes 6001, 6005 and
6003) has the voxels within 0.2 % of the union for every bed and for all pieces together.

The rows of the vessels between beds and of all pieces were made again on 5 December 2026,
after a mend of `length_in_field_um` (`check/after_mend_*.json`, the same scripts). Before
it a piece without extent along x or y that lies beside the field was given its whole
length (44 capillary pieces between beds in eye 6001, 0.46 mm), and the rows read
1.0638 / 1.0807, 0.9998 / 1.0056 and 0.9730 / 0.9711. `volume_*.json`, `ends_*.json` and the
lengths of the capillaries between beds in `faults_of_depth.json` (173.38 mm in the eight
fields; 169.23 mm after the mend) are from before it. No array changed: the digests of (e)
are the same before and after (`check/mend_length_in_field.diff`,
`check/test_length_in_field.py`).

(b) **Planted tubes** (`test_tubes.py`, 10 checks, all pass): level (share on the axis row
0.2329, as computed by hand), 45 degrees (chord on the axis 8.485 um = 6 x sqrt 2, six known
centre-line voxels), vertical (cells 3 to 12 all hold lumen, share 15/80 under the axis),
descending 40 um over 3 um (no empty cell between the first and the last), thinner than a
voxel, two through each other (the union is 226 um^3 less than the two alone; the wider has
the shared voxels; `classes` names both).

(c) **Today's 2D label** (`measure.py label`; eyes 6001 and 6005; slabs superficial, deep
and all of `angiovue_3mm`). Still scan (seed 1, motion 0): `slab_label([slab_cover(...)])`
equals `labels.labels(scene, shot)["lumen_<slab>"]` in every one of the 92,416 pixels, as
32-bit numbers (largest difference 0), and the fine cover equals `scene.slabs[slab].lumen`
byte for byte. Moving scan (seed 2, motion 3.0; 5,096 and 8,208 displaced A-scans in the two
volumes): read through `shift_px` of each volume, the same holds exactly in all three slabs
of both eyes. The identity needs the fine pixels. If the 16 fine pixels of an A-scan are
averaged first and the largest value over the slab is taken after, the result is never
above the label, falls short of it by 0.017 to 0.060 on average (the label's mean is 0.30
to 0.53) and by up to 0.57 in one pixel. So the en face share is kept on the fine pixels:
70 MB at 3 mm, 137 MB at 6 mm.

(d) **Cost** (`measure.py cost`). Eye 6001 at 6 mm on the grid of `angiovue_6mm_hd` (400 x
400 A-scans x 52 cells, 401,540 pieces): 12.2 s to draw, 3.9 s to lay on the grid, after
5.5 s for the instrument's scene. Peak memory of the whole process 1,753 MB, of which 621 MB
stood after the scene; new memory during drawing and gridding peaked at 1,123 MB. At 3 mm
(eye 6001): 3.7 s and 1.5 s, peak 922 MB.

(e) **The same bytes twice** (`measure.py digest`, separate processes). Eye 6001 at 3 mm:
the 13 arrays of the model grid, the 13 of the experiment grid and the en face share have
the same SHA-256 in two runs, and in a third after the last edit of the module. Eye 6001 at
6 mm: the 13 arrays of the model grid and the en face share, the same in two runs.

## The faults of depth (`faults_of_depth.json`)

A voxel label carries what the network holds, faults included. Counted in the eight 3 mm
fields, summed; nothing is mended. 2,991,981 voxels of the model grid hold lumen.

1. **Lumens through each other.** Two pieces count as two vessels unless they share a node
   or at most max(2, ceil(2 (r1 + r2) / 10 um)) pieces lie between them along the graph (a
   branch inside the trunk it leaves is one lumen, not a fault). That threshold is an
   assumption of this count and was not varied. 3,815 places; 36,914 pairs of pieces; 32,374
   voxels (1.08 % of the lumen voxels); 0.0020 mm^3 claimed twice (0.49 % of the 0.40 mm^3
   of lumen). Voxels
   by kinds: artery and capillary 13,122; vein and capillary 7,654; capillary and capillary
   5,447; artery and vein 4,489; artery and artery 3,082; vein and vein 994. Capillary pairs
   by beds: bed 1 with bed 1 1,508; bed 0 with bed 0 1,323; bed 0 with bed 1 772; bed 3 with
   bed 3 407; bed 2 with bed 4 398; bed 2 with bed 2 291; bed 1 with bed 2 238; bed 4 with
   bed 4 163; bed 3 with bed 4 73; bed 1 with bed 4 3. Without the rule, 223,959 pairs of
   pieces without a common node have lumens that overlap; the rule takes 187,045 of them as
   one vessel.
2. **Lumen outside the layers of its bed** (in mm of vessel by the middle of each piece, and
   in voxels by the centre of the voxel and the piece that has it).
   - Capillaries of bed 0, nerve fibre layer: centre below the NFL/GCL surface in 111.6 of
     516.2 mm (21.6 %); 42,433 of 176,153 voxels. By eye 19.6 to
     26.5 %. They are not at the surface: in eye 6001 their centres lie 2 to 43 um below it
     (5th to 95th percentile; median 20 um), 32 to 77 um deep where the layer is 23 to 42 um
     thick, 1.0 to 1.8 mm from the fovea (`look_bed0.py`). A second reading from the raw
     files alone, without the instrument's code, gives 20.9 of 98.4 mm for eye 6001
     (`look_bed0_raw.py`). The specification names this fault on the nerve head (5.3 %);
     in these fields at the fovea it is four times that.
   - Capillaries of bed 2, inside the thickness of the intermediate bed: centre outside 0 mm;
     lumen reaching outside 10.9 of 1,756 mm (0.62 %); 12,164 of 605,336 voxels have their
     centre outside.
   - Drawn vessels (arteries and veins of bed 1), lower wall below INL_OPL: 0 of 544.6 mm.
     Below IPL_INL: 0 mm. Below GCL_IPL: 3.7 mm, of which 1.6 mm in vessels of 15 um or
     more (267.4 mm).
   - Arteries and veins of bed 0: centre below the layer in 2.2 of 7.5 mm. Of bed 2: lumen
     reaching outside in 7.1 of 208.6 mm; 3,071 of 91,238 voxels.
   - Capillaries of bed 1 against an ASSUMED band (NFL/GCL surface to the middle of the inner
     nuclear layer): centre outside 5.8 of 2,021 mm; lumen reaching outside 50.6 mm; 3,189
     of 675,380 voxels. Beds 3 and 4 against ASSUMED bands (IPL_INL to OPL_ONL; ILM to
     OPL_ONL): 0.
3. **Nodes close together** (the whole network files, field and margin): the nearest two
   nodes are 3.06 nm apart (eye 6006); 4 pairs within 10 nm, 43 within 100 nm, 449 within
   1 um. No piece has length 0.
4. **How often the wider piece had to be chosen.** Model grid: 84 % of the lumen voxels hold
   several pieces (mostly neighbours along one vessel); 121,933 hold two kinds (4.1 %),
   119,418 two beds (4.0 %), 199,119 either (6.7 %). Experiment grid: 1,786,958 voxels with
   lumen; 86,751 with two kinds (4.9 %), 82,077 with two beds (4.6 %). At least half lumen:
   565,095 of the model grid's lumen voxels (18.9 %) and 140,816 of the experiment grid's
   (7.9 %).

## For the choice of a positive class (`positive_class.py`, `positive_class.json`)

On the experiment's grid, in the eight 3 mm fields: of the voxels that the centre line of a
vessel passes, how many would be positive by a threshold on the lumen share?

| Centre line of | at least half lumen | at least a quarter | at least a tenth |
|---|---|---|---|
| capillaries | 1.3 % | 27.5 % | 78.6 % |
| capillaries of bed 0 / 1 / 2 / 3 | 3.1 / 1.8 / 0.8 / 0.5 % | 33.5 / 28.0 / 25.5 / 25.7 % | 84.7 / 77.6 / 76.8 / 79.8 % |
| capillaries between beds | 2.1 % | 41.2 % | 83.5 % |
| arteries and veins | 49.2 % | 83.6 % | 98.6 % |
| lumen under 8 um | 0.6 % | 23.7 % | 76.7 % |
| lumen 8 to 15 um | 20.8 % | 71.5 % | 97.6 % |
| lumen 15 to 25 um | 96.3 % | 100 % | 100 % |

Every centre-line voxel holds some lumen. So "at least half lumen" leaves out nearly every
capillary, and a tenth keeps about four fifths of their length.

## What it is not

- Not the picture's signal. It says where lumen is, not what a scan shows.
- Not exact in the plane: see the numbers above for thin tubes.
- Not a label of speed or flow: these networks have none.
- Not mended: the faults above are in the arrays as truth.
- Not the cells of the instrument. For level vessels the two agree closely; for steep ones
  they do not, which is why this exists.
- `piece` is the widest piece with any lumen in the voxel, not the piece with the most
  lumen in it. A wide vessel that touches a corner of a voxel has it.
- `layer` uses the surfaces of the legacy adapter. Its pigment epithelium and Bruch's
  membrane are constructed, not those of the layer model.
- The en face share is not laid on the experiment's grid: a sample of 12.5 um is two and a
  half cells, and the cover of half a cell is not known.
- No file format. The arrays are made in memory.

## Checked, and not checked

Checked: the ten planted checks; volume per bed on eyes 6001 and 6005; the 2D label on eyes
6001 and 6005, still and moving; cost on eye 6001 at 3 and 6 mm; the same bytes twice; the
fault counts on eight eyes, run twice with the same result; the level-tube rule against an
earlier check by other code.

Not checked: any network of the package (none exists yet); any preset but `angiovue_3mm`
and `angiovue_6mm_hd`; the fault rule under another threshold; volume and faults at 6 mm; a
second machine; more than one moving scan per eye; memory with 8 fine columns to an A-scan.
Nobody but the author has read the code.
