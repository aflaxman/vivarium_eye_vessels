# The OCTA instrument model: the specification

Written 3 December 2026 from two designs ("physics": a thin volume; "export": layers in the plane of the
exported picture), the reports of the measuring judge and of the engineering judge, a blind panel, and five
experiments made while writing. It says what is to be built in `vivarium_eye_vessels`, in a form that can be
implemented without the designs at hand.

Evidence, all under
`/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/judging_instrument/`:
`measure.md` (both prototypes against real exports, one code, twelve networks), `engineering.md` (both
prototypes on fifteen unseen networks), `panel.md` (the panel, scored), `spec_work/LOG.md` (the running log
of the panel scoring P1 and P2 and of the experiments E1, E3, E4, E5 and E6 quoted below; the number E2 was
not used; scripts in `spec_work/scripts/`, numbers in `spec_work/`). The experiments are small: a core chain
of 220 lines on three of the designs' networks with two noise seeds each, measured with the measuring judge's
code. They decide between alternatives; they are not a validation of the instrument, and section 8 says what
they did not measure. The network that the instrument is given is specified in `design/capillaries_spec.md`.
This text was begun against its version 1 and was checked against version 2 (written 06:52 on 3 December,
172,875 bytes, md5 b8fdffc680a9d5591edd17c0da925373) when that replaced it; sections 2 and 12 are of
version 2.

Words used throughout. **Thin volume**: the prototype in `design/physics`. **Export prototype**: the one in
`design/export`. **Network**: nodes and segments of one field of one eye in exchange format version 1.
**Surfaces**: the layer boundaries of that eye as functions of place. **Preset**: one device, scan pattern
and export software, as numbers. **Scene**: one network and its surfaces seen by one preset; everything that
does not depend on a single scan. **Acquisition**: one scan of a scene. **Shot**: what an acquisition
returns. **Slab**: the part of the retina between two surfaces that a device projects into one picture.
**Cell**: one of the depth cells of 5 um into which the instrument divides every A-scan. **V**: the grey
level of the plateau of wide vessels in a picture, as the measuring judge reads it; brightness "over V" is
relative to it. **Untested** marks whatever neither prototype showed; for each such item the text says
what, if anything, an experiment of this session showed instead.

Lengths are um unless mm is written; depths are below the inner limiting membrane (ILM) of the layer model at
the same (x, y);
the frame is the engine's (fovea at the origin, disc at positive x, +y superior). A picture has +y at the
top and positive x at the right.

Real pictures are named by their data set: ROSE-1 (Optovue AngioVue 3 mm; restricted: Ma et al. 2021,
doi:10.5281/zenodo.12775880), OCTAGON (Topcon Triton, CC BY-NC 4.0), AROMA (Zeiss PLEX Elite 9000, CC BY
4.0), the Edmond controls (taken to be AngioVue HD 6 mm; CC0), the Edinburgh regions of Giarratano et al.
(AngioVue 3 mm, CC BY 4.0). No UT-FSOCTA picture was read for this specification.

## 0. The decisions, each with its source and its evidence

| # | Decision | Taken from | Evidence that decided |
|---|---|---|---|
| D1 | A thin volume: every A-scan is a stack of depth cells of 5 um; a slab is cut from the cells between two surfaces; all slabs of an acquisition come from the same cells | thin volume | Engineering judge: it took the layer descriptions of all three capillary designs unchanged, each device cuts its own slabs, a wide vessel shows in every slab its lumen reaches, slabs share their background (correlation 0.99 against 0.002), a volume exists. The export prototype sorts a segment into one slab by the depth of its axis against two flat depths: up to 40 % of the wide-vessel length leaves the superficial slab 6 mm from the fovea |
| D2 | Organisation: a scene once per eye and preset, a cheap acquisition per scan, a shot that records what acted where | export | Engineering judge: 2.2 against 19.3 CPU s per 3 mm acquisition; three quarters of the thin volume's time is geometry computed again for every scan. E3: the chain of this specification costs 5 s per acquisition and 0.4 GB at 3 mm in a first, unoptimised form |
| D3 | The overlap law sits in the plane of each cell: s = m / (B (1 - o) + o), o the share of the beam that lies over lumen in that cell and m the same share weighted by flow. No axial dilution of a lumen by a gate | export (its law), in the cells of D1 | Measuring judge: the thin volume is dark because a capillary fills a third of its 18 um gate (a lone 6 um capillary reads 0.23 of the plateau; real ridges need about 0.45); the export prototype's law agrees with Su, comes within 0.5 um of Mo's mean and gives the real ridge brightness for lumens of 4.5 to 6.5 um. E1: with Su's B the thin volume's law needs a gate of 5 to 6.5 um, the size of the lumen, which is this law |
| D4 | Speckle is drawn per cell and A-scan and multiplies the flow signal before the maximum over the cells of a slab | thin volume (speckle per voxel); the export prototype has the same idea as an option that every one of its presets switches off | E3, on three networks: the law of D3 without it gives ridges at 0.68 to 0.69 V (real 0.556); with a speckle of CV 0.45 per cell 0.52, with the real dim tail of ridges (0.39 to 0.42 against 0.407), the real beading (0.155 to 0.161 against 0.177) and the real grain of wide vessels (0.105 to 0.112 against 0.098) at once. The thin volume has the beading and not the grain (0.144), the export prototype the grain and not the beading (0.116). E4: Mo's widening inside the rendered eye falls from +8.6 to +6.0 um in the superficial slab (published +5.7) |
| D5 | Constants of the law: beam 8.6 um FWHM and the overlap constant B of Su's table (0.32 up to a sampling step of 11.5 um, 0.027 more per um beyond) on every device. No device has a fitted B | export (its AngioVue numbers, which are Su's), carried to all devices; the export prototype fits 0.60 for Triton, the thin volume 0.26, 0.75 and 0.60 | Su 2016 Table 2. E3 and E6, three networks each: with B 0.32 capillary ridges stand at 0.52 V on AngioVue (real 0.556), 0.53 to 0.55 on Triton (0.513) and 0.50 to 0.55 on PLEX Elite (0.514), and the density of each superficial slab and the deep slabs of Triton and PLEX Elite are near by the rule of 8.1 (the skeleton of AngioVue only on two of the three networks or with the flow response on slow speeds), once each device has its slab rule (D16) and its display (D10). The fitted values of both designers made up for what their chains lacked (D3, D4). Measuring judge: Triton capillary ridges are 1.4 um too narrow with the export prototype's beam and 1.4 um too wide with the thin volume's 11.8 um; the blur that is left goes into one fitted number after the law (D11) |
| D6 | Flow response switched on: weight 1 - exp(-alpha tau v / v_ref) per segment with the speed of the red cells; a segment without a speed is saturated, one with speed 0 gives no signal | thin volume | Both judges: the export prototype reads no speeds and draws an unperfused capillary at full brightness; disease then cannot be rendered. E3: with it and the designs' own speeds the superficial skeleton falls from 17.8 to 20.9 to 16.2 to 16.7 mm/mm2 (ROSE-1: 13.8) |
| D7 | Static noise: the export prototype's families and fitted numbers (the largest of K values with Laplace or normal tails, cut at zero), drawn once per acquisition for two depth zones that the slabs share; K grows with the thickness of the zone at each place, read from the surfaces | numbers and family: export; noise that slabs share and a thickness from the layer model: thin volume; the way the two are joined (one field per zone, K a straight line in the thickness): new, untested | Measuring judge: share of black pixels in the zone 0.32 (export) against 0.83 (thin volume), real 0.40; mean and SD of the zone near in both. Engineering judge: the core of the zone is black in every thin-volume picture (no thickness, so no noise voxel); the export prototype's slabs do not share their background |
| D8 | Replicas: the tail of the vessels above a slab is a share w of their noise-free signal with a grain of its own; removal by the "resolved" rule with a residue | export; the strength of the grain (that of one cell) is new | Measuring judge: without removal the export prototype has the real correlation between slabs (0.35 against 0.32; thin volume 0.62) and both have the copy within 1.4 SD; with removal both are near at 3 mm. Panel: both draw the trunks as smooth grey bands in the deep slab (12 export tiles and 4 thin-volume tiles of 24), where the export prototype's tail has a grain of 0.15 to 0.22; hence the stronger grain, which is untested |
| D9 | Motion: residual events per volume, each a short run of B-scans with an offset that is held for a few lines, and on its first line a bright line, a dark line or nothing; both volumes of a merged scan have events; the picture is sampled B-scan by B-scan at the displaced places and the labels with it | events, held offsets and two volumes: thin volume; sampling, the formula of a bright line and labels: export | Measuring judge: thin volume within two standard errors of the real rate in 9 of 12 cases, export in 8; the export prototype has no event along columns (real AngioVue: 0.33 per picture); neither has the real mix of bright lines, dark lines and breaks, so the three shares are numbers of the preset. Engineering judge: labels follow displaced B-scans to 0.14 px in the export prototype and are 3.9 px off in the thin volume. Panel: full-width hairlines named on 11 thin-volume and 5 export tiles of 24; the export prototype's lines carry a texture and fade where the slab is thin |
| D10 | Display: the export prototype's chain (black, white, grey levels, JPEG), with three additions: a gain per slab, a ceiling per device, and for PLEX Elite a local background subtraction | chain: export; local background: thin volume, at about half its amount; gain per slab and ceiling: new, from measurements of the judges and of this session | Measuring judge: a real deep export is shown about 1.25 times brighter than the same structures in the combined slab (39 ROSE-1 scans). E5 and E6: in all 36 OCTAGON pictures the plateau equals the 99th percentile at grey 239; with a ceiling at 240 beading and grain of wide vessels are both near (0.16 to 0.17 and 0.045 to 0.058 against 0.159 and 0.062), without it one of them is off whatever the speckle. E6: PLEX Elite with a local background of 0.35 times a Gaussian of 60 um has the real share of black pixels (0.21 against 0.20) and gap beside a ridge (0.07 to 0.10 against 0.07 V); the thin volume's 0.6 gives 0.36. Panel: real PLEX tiles are contrast-enhanced with 11 to 17 % black pixels |
| D11 | One Gaussian of sigma `smooth_px` after the merge stands for all blur beyond the bench beam | export | Measuring judge: edges of wide vessels near in both prototypes on five of six devices; whole-picture autocorrelation nearer in the export prototype on every device |
| D12 | Labels are made in the geometry that was acquired, on the grid of the exported picture and on the fine grid; "visible" is the noise-free signal against the noise level of the slab at that place; a vessel is labelled in every slab its lumen reaches | label module: export; slab membership by lumen: thin volume | Engineering judge: offset 0.14 px against 3.9 px under displaced B-scans; "visible" against a threshold detector Dice 0.94 against 0.49 in the deep slab; in the thin volume 51 % of bright wide-vessel pixels have no lumen label 6 mm from the fovea |
| D13 | Randomiser returns the settings of one acquisition and leaves the preset alone; `amount`, `population`, `only` | export | Engineering judge: one scene serves every acquisition and labels need nothing new; AngioVue spread about right in 7 of 9 statistics. Its faults (a seed is not the same scan at every setting; PLEX brightness six times too wide; no events along columns) are repaired in section 5 |
| D14 | Presets are one frozen dataclass in the code with the evidence beside each number; pictures and labels on the export grid; new devices by replacing fields | thin volume | Engineering judge: the export prototype's presets exist twice (a JSON file silently replaces 23 to 35 of 84 values) |
| D15 | No reflectance per layer anywhere in the chain | export | Engineering judge: the thin volume's ten layer reflectances are assumed, and its fitted B, noise exponent (3, 0.5 and 0 for three devices) and mask levels cannot be told apart from them. Measuring judge: on a common display scale deep and superficial capillaries are equally bright (0.53 and 0.556 V), so no bed needs another law |
| D16 | Slab rules are data of the preset, cut from surfaces. AngioVue: the published default (Lavia 2019). PLEX Elite: the published Zeiss rule. Triton: the cut of AngioVue, not the published offsets | rules as data and the first two rules: thin volume; Triton's cut: export (which cuts every device as AngioVue) | Measuring judge: with the published Triton rule the thin volume's deep slab is nearly empty (density 0.02 against 0.40 in OCTAGON), the export prototype's, which holds the intermediate bed, is near (0.46); the real PLEX Elite deep slab is nearly empty (0.07), which the Zeiss rule gives and AngioVue's cut does not. E6 on three networks: Triton with AngioVue's cut has both slabs near (deep density 0.39 to 0.45, skeleton 20.7 to 22.9 against 20.7 mm/mm2); with the published offsets (one network) the deep slab has density 0.20 and skeleton 12.4 at the display gain that fits its ridges. PLEX Elite with the Zeiss rule has the real deep slab (density 0.07 to 0.11, 99th percentile 124 to 138 against 0.068 and 125); with AngioVue's cut (one network) 0.27 and 170. The Triton decision goes against a published number: question 2 to the owner |

Where a row names two designs, the parts are separate things and each is taken whole; nothing is an average
of two designs.

## 1. What is built

### 1.1 Modules and public functions

All under `src/vivarium_eye_vessels/octa/`; a name that begins with `vnv/` is under
`src/vivarium_eye_vessels/vnv/`. Type hints on everything, black at
94. Dependencies: numpy, scipy, pandas, Pillow (PNG and JPEG files only; no drawing with it).

| Module | Holds |
|---|---|
| `presets.py` | `Preset` and its parts, the six presets, the evidence of every number, `preset()` |
| `surfaces.py` | the surfaces of an eye as the instrument reads them; slab bounds |
| `raster.py` | occupancy of cells, strokes and lines on the fine grid (numpy only) |
| `scene.py` | `Scene`, `build_scene`, the checks of the input |
| `acquire.py` | `Acquisition`, `Shot`, `acquire`: the chain of section 3 |
| `randomise.py` | `draw`: the settings of one acquisition for training data |
| `labels.py` | `labels`, `LABELS` (the data dictionary of section 6) |
| `dataset.py` | `write_dataset` and the command `octa_dataset` |
| `vnv/octa_measures.py` | the targets of section 8 as functions of a picture (a port of the measuring judge's `measures.py` with its self-tests) |
| `vnv/octa_report.py` | the command `vnv_octa_report`: targets, bench and spread, real against rendered |
| `vnv/octa_fit.py` | the fits of section 4; reads real exports from the cache directory and is skipped where they are absent |

Public names; everything else is private to its module:

```
# presets.py
@dataclass(frozen=True)
class SlabRule:
    top: tuple[str, float]          # surface name, offset in um (positive is deeper)
    bottom: tuple[str, float]
    removal: bool                   # the device removes projections from this slab
    gain: float                     # display gain of this slab (3.11)

@dataclass(frozen=True)
class Noise:                        # static noise of one depth zone (3.9); levels in units of V
    top: tuple[str, float]          # surface name, offset in um
    bottom: tuple[str, float]
    family: str                     # "laplace" or "normal"
    scale: float
    offset: float
    cells_min: float                # K where the zone has no thickness
    cells_per_um: float             # growth of K with the thickness of the zone
    corr_fast_px: float
    corr_slow_px: float

@dataclass(frozen=True)
class Motion:                       # residual motion of one volume (3.5, 3.10)
    event_rate: float               # mean number of events per volume
    bright_share: float             # share of the events that begin with a bright line
    dark_share: float               # share that begin with a dark line; the rest are breaks alone
    bright_strength: tuple[float, float]
    dark_gain: tuple[float, float]
    offset_um: float
    hold_lines: tuple[int, int]
    raise_share: float
    raise_mean: float
    blink_lines: tuple[int, int]

@dataclass(frozen=True)
class Display:                      # (3.11); levels in units of V
    black: float
    white: float
    gamma: float
    levels: int
    ceiling: int
    jpeg_quality: int | None
    local_background: tuple[float, float]   # amount, sigma in um; (0, 0) = none
    row_offset_removal: float

@dataclass(frozen=True)
class Preset: ...                   # the fields of section 4.1

PRESETS: dict[str, Preset]          # angiovue_3mm, angiovue_6mm_hd, triton_3mm, triton_6mm, plex_3mm, plex_6mm
EVIDENCE: dict[str, dict[str, str]] # preset name -> field name -> kind (P, D, F, A, E), source, data set
def preset(name: str, **changes: Any) -> Preset
def plateau_gain(preset: Preset) -> float           # signal of a wide vessel after the maximum over its cells (3.7)

# surfaces.py
SURFACES: tuple[str, ...]           # "ILM", "NFL_GCL", "GCL_IPL", "IPL_INL", "INL_OPL", "OPL_ONL", "HFL_ONL",
                                    # "ELM", "EZ", "RPE", "BM", and the derived "ZEISS_OPL", "ZEISS_IPL"
class Surfaces:
    def boundary(self, name: str, x_mm: np.ndarray, y_mm: np.ndarray) -> np.ndarray   # um below the ILM
    def describe(self) -> dict[str, Any]
def from_layer_grid(grid: dict[str, np.ndarray]) -> Surfaces    # the PREFIX_layers.npz of the exchange format
def flat(depths_um: dict[str, float]) -> Surfaces               # constant surfaces: tests, networks without a layer file
def slab_bounds(surfaces: Surfaces, rule: SlabRule, x_mm: np.ndarray,
                y_mm: np.ndarray) -> tuple[np.ndarray, np.ndarray]                   # top, bottom in um; bottom >= top

# scene.py
@dataclass(frozen=True)
class Scene: ...                    # 1.2
def check_network(nodes: pd.DataFrame, segments: pd.DataFrame, meta: dict[str, Any]) -> None
def build_scene(nodes: pd.DataFrame, segments: pd.DataFrame, meta: dict[str, Any], surfaces: Surfaces,
                preset: Preset, centre: tuple[float, float] | None = None) -> Scene

# acquire.py
@dataclass(frozen=True)
class Acquisition: ...              # the settings of one scan (section 5.1); Acquisition() is the nominal scan
QUIET: Acquisition                  # no noise, speckle, motion, tails or processing
@dataclass(frozen=True)
class Shot:
    images: dict[str, np.ndarray]   # slab -> uint8 picture on the export grid
    linear: dict[str, np.ndarray]   # slab -> float32, in units of V, before the display
    clean: dict[str, np.ndarray]    # slab -> float32 noise-free signal in the acquired geometry
    raw: dict[str, np.ndarray]      # slab with removal -> the same slab before removal, uint8
    record: dict[str, Any]          # settings, events, displacement of every B-scan of every volume,
                                    # the reflectance map, counts (section 3.12)
def acquire(scene: Scene, seed: int, acquisition: Acquisition | None = None,
            slabs: Sequence[str] | None = None) -> Shot

# randomise.py
def draw(preset: Preset, seed: int, amount: float = 1.0, population: str = "healthy",
         only: Sequence[str] | None = None) -> Acquisition

# labels.py
LABELS: dict[str, dict[str, str]]   # name -> dtype, unit, definition, slabs
def labels(scene: Scene, shot: Shot, slabs: Sequence[str] | None = None, fine: bool = False,
           policies: bool = True) -> dict[str, np.ndarray]

# dataset.py
def write_dataset(out: Path, eyes: Sequence[int], presets: Sequence[str], fields: Sequence[dict[str, Any]],
                  scans_per_scene: int = 1, amount: float = 1.0, population: str = "healthy",
                  seed: int = 0, networks: Path | None = None, harness: bool = True,
                  fine_labels: bool = False, params: dict[str, Any] | None = None) -> None
```

`preset(name, **changes)` returns the named preset with the given fields replaced and raises `ValueError`
for a name that `PRESETS` does not have, for a field that `Preset` does not have, for a value of another
kind than the default, and for a tuple of another length, as `plexus.parameters` does. `Acquisition` is a
frozen dataclass, so a misspelt setting cannot pass (in the export prototype it passes without a word).

### 1.2 Scene, acquisition, preset

A **preset** is numbers and names only (section 4): the scan pattern, the constants of the law, speckle,
noise, tails and removal, motion rates, the slab rules, the display. It holds no array and reads no file.

A **scene** is built once for a network, its surfaces, a preset and a field centre, and is never changed:

- the grids: the A-scan grid (`a_scans` x `b_scans` over `field_mm`), the fine grid (four fine pixels per
  A-scan in each axis and a margin of 8 A-scans on every side), the depth axis (cells of 5 um from
  `z_top` to `z_bottom`, 3.1);
- per cell the occupancy and the moving occupancy on the fine grid, as uint8 (3.2);
- per slab of the preset the top and bottom on the A-scan grid, and per noise zone its thickness (3.9);
- the tables of the segments in the field with their flow weights, read only;
- what the labels need of the network (section 6), made on first use;
- counts: segments in the field, segments outside the depth axis (always 0, see 3.1), segments without a
  speed, segments with speed 0, and per slab the lumen area fraction, with a warning in `scene.notes` when a
  slab holds less than 0.02 (both prototypes render a nearly empty Zeiss deep slab without a word).

A scene may keep the beam-blurred signals of the cells for the undisplaced scan (one entry per fast axis and
beam width, at most two beam widths, the older one dropped); nothing else is cached, and no result may depend
on whether a cache was used (tested). Nothing is written beside the code.

An **acquisition** is one scan: `acquire(scene, seed, acquisition)` runs the chain of section 3 and returns a
`Shot`. `Acquisition()` is the nominal scan of the device (median signal strength, the preset's own motion
rates, no blink, no defocus, no shadow); `QUIET` gives the display of the noise-free signal.

### 1.3 What is deterministic, and what a seed fixes

1. `build_scene` is a function of its arguments. The network tables and the surfaces are the same before and
   after (tested by a hash of the tables).
2. `acquire(scene, seed, acquisition, slabs)` is a function of its arguments: the same call gives the same
   arrays, byte for byte, in the same numerical environment, in a fresh process and after other work in the
   same process (both prototypes hold this: 101 and 82 arrays). JPEG bytes (Triton) are compared on one
   environment only; `shot.linear` and the picture before the JPEG step carry the test elsewhere.
3. Every random field has a generator of its own, `numpy.random.default_rng(numpy.random.SeedSequence([seed,
   STREAMS[name], volume, index]))`, where `STREAMS` is a table of stream numbers in `acquire.py` that are
   never reused and `index` is the absolute number of the depth cell plus 1000 (cell 0 begins at the ILM of
   the layer model; the sum is never negative) or 0. No
   stream is named by a hash of text (the export prototype sums character codes), and no field is drawn for
   "the volume as a whole": the noise of cell k does not depend on how many cells the scene has (in the thin
   volume a taller volume gives another picture for the same seed).
4. A seed fixes: the motion plan of every volume, the speckle of every cell, the noise of every zone, the
   texture of motion lines, the places of shadows. Switching one of them off, or asking for fewer slabs,
   leaves the others as they were. One slab alone gives the picture it gives together with the others.
5. Different seeds are independent: correlation of the background of two seeds below 0.02 in absolute value
   on a field without vessels, of the speckle on wide vessels below 0.05.
6. `randomise.draw(preset, seed, amount, population, only)` draws every number it could need, in a fixed
   order, before it uses any; so a seed means the same scan at every `amount` and for both populations, only
   weaker or with fewer of its events (tested; the export prototype promises this and fails it for 32 and 39
   of 200 seeds).
7. Neither `numpy.random`'s global generator nor the engine's is read or advanced.

## 2. Input

### 2.1 The network

Exchange format version 1 of `capillaries_spec.md`, section 1.3: `nodes`, `segments`, `meta` and the layer
grid, as `retina.interchange.load` and `retina.capillaries.network` return them. Read, and only these:

| Table | Column or key | Use |
|---|---|---|
| nodes | `x`, `y` (mm) | place |
| nodes | `depth` (mm below the ILM of the layer model at (x, y), of the centre of the lumen; may be negative) | cells, slabs |
| segments | `a`, `b` | end nodes |
| segments | `radius` (mm, of the lumen) | occupancy, labels |
| segments | `kind` (1 artery, 2 vein, 3 capillary) | labels |
| segments | `bed` (0 to 3; 4 between beds) | labels |
| segments | `role` (index into `meta["roles"]`; 0 kept vessel, 1 pathway vessel of the node table) | large-vessel labels |
| segments | `speed` (mm/s, mean over the lumen; NaN if not solved) | flow response |
| segments | `strand` (the vessel between two junctions; -1 for roles 0 and 1) | policy labels that keep or drop a whole vessel |
| segments | `tree_segment` (for roles 0 and 1 the row of the node table the piece lies on) | the same, for the drawn vessels |
| meta | `format_version` (must be 1), `field` (`centre`, `side`, `margin`) | checks |
| meta | `avascular_zone["outline_mm"]` | zone label |
| meta | `flow["cell_free_layer_um"]`; where it is absent, 0.9 um and a note in `scene.notes` (section 12, Q12) | speed of the red cells (3.3) |
| meta | `seed`, `anat`, `traits` | copied into the record of a shot |

Columns that the instrument does not know are ignored; a `kind`, `bed` or `role` outside the lists above is
refused.

`check_network` raises `ValueError` with a message that names the entry, before any memory is taken, for:
a missing column of the table above; a coordinate, depth or radius that is not finite; a radius of 0 or
less, or above 0.2 mm (a table in um); a depth outside -0.3 to 1.5 mm (a table in um); a negative speed
(the format has none: `speed` is an absolute value); `format_version` other than 1; an empty segment table.
`build_scene` raises when the field with a border of 0.1 mm is not inside `meta["field"]` (centre, side and
margin), so a field outside the network cannot give a picture of noise without a word. These are the 17
cases of the engineering judge's `tools/edge_cases.py`, each refused with a message or accepted on purpose
(accepted: unknown columns, a missing `flow`, NaN speeds).

What is required of the network (the list with the state of each requirement is in section 12):

- complete to 0.1 mm beyond the field on every side (fine-grid margin of 8 A-scans, 79 to 150 um; the format
  gives 0.4 mm);
- straight pieces no longer than 15 um (the format gives 10 and 12 um), so that a piece lies in one or two
  cells and in one B-scan;
- `radius` is the lumen. Whether the instrument should draw the lumen or the column of red cells is the
  setting `scatter_inset_um` (3.2);
- `speed` for every segment, at the level that is measured in people (red cells in capillaries at 1.0 to 1.6
  mm/s); the instrument dims what is slow (3.3);
- `depth` consistent with the surfaces: the same ILM, everything that moves a bed in depth already in
  `depth`.

### 2.2 The surfaces

An object with `boundary(name, x_mm, y_mm)` in um below the ILM of the layer model (the thin volume's
interface, which took all three capillary designs). `from_layer_grid` reads the arrays of
`PREFIX_layers.npz` (`x`, `y` on a 20 um grid over field and margin, and eleven surfaces in mm) and
interpolates bilinearly; `flat` gives constant surfaces for tests and for delivered networks that have no
layer file. There is no maker from the layer model itself: the inner surface depends on the vessels of the
field, and the layer grid that `capillaries.network` returns has it. Names and what is read:

| Name | Array of the layer file | Read by |
|---|---|---|
| `ILM` | `z_ilm`: the inner surface, 0 nearly everywhere and negative where a drawn vessel rises above the layer model | top of every slab that begins at the ILM; top of the depth axis |
| `NFL_GCL`, `GCL_IPL` | `z_nfl_gcl`, `z_gcl_ipl` | nothing in the chain; reports |
| `IPL_INL` | `z_ipl_inl` | AngioVue and Triton slabs |
| `INL_OPL` | `z_inl_opl` | optional AngioVue slabs "intermediate" and "deep_plexus" |
| `OPL_ONL` | `z_opl_onl` | AngioVue and Triton slabs; bottom of the depth axis |
| `HFL_ONL`, `ELM`, `EZ` | `z_hfl_onl`, `z_elm`, `z_ez` | nothing in the chain |
| `RPE` | `z_rpe`: the surface that a device fits to the pigment epithelium | Zeiss rule; slab "retina" |
| `BM` | `z_bm`: Bruch's membrane | nothing in the chain |
| `ZEISS_OPL` | `RPE` - 110 um | Zeiss slabs |
| `ZEISS_IPL` | 0.7 x `ZEISS_OPL` | Zeiss slabs |

The three things that version 2 of the capillary specification asks of the instrument (its 1.3) are done:
the boundaries are read from the file and from nowhere else; the depth axis takes its ends from the file
(3.1); a slab that begins at the ILM begins at `z_ilm`. No reflectance is read (D15). A layer file without
one of the arrays `z_ilm`, `z_ipl_inl`, `z_inl_opl`, `z_opl_onl`, `z_rpe`, `z_bm` (a file of version 1 of
that specification, whose `z_rpe` was Bruch's membrane) is refused with a message that names the array. A
name that the surfaces do not have raises `ValueError`; a surface that is not finite somewhere in field
and margin raises.

## 3. The chain

Twelve steps. Steps 1 to 3 are done once per scene, the rest per acquisition. Each step names the design it
comes from; "E3 chain" means that the step is as it ran in the experiments E3, E5 and E6
(`spec_work/scripts/e3_core_chain.py`, 220 lines), so what is written here has produced the numbers quoted
for it. Columns of the parameter tables: A3 `angiovue_3mm`, A6 `angiovue_6mm_hd`, T3 `triton_3mm`, T6
`triton_6mm`, P3 `plex_3mm`, P6 `plex_6mm`. Kind of a number: P published, D derived from published numbers,
F fitted on real pictures (section 4.3 says on which and how), E start value from an experiment of this
session, to be fitted, A assumed. **No 6 mm preset has run in this chain: every number in the columns A6, T6
and P6 is untested here**, whatever its kind.

| # | Step | From |
|---|---|---|
| 1 | grids and depth axis | thin volume (depth cells), export (fine grid) |
| 2 | occupancy of the cells | E3 chain; the idea of an exact lumen coverage on a fine grid is the export prototype's |
| 3 | flow weight of a segment | thin volume |
| 4 | beam and overlap law, cell by cell | export (the law), in the cells of the thin volume |
| 5 | scan plan: events of each volume | thin volume, with the export prototype's kinds of lines |
| 6 | sampling at the A-scans, B-scan by B-scan | export |
| 7 | speckle per cell, maximum over the cells of a slab | thin volume (per voxel), E3 chain |
| 8 | tails; lines and blinks of a volume; merging; smoothing | export |
| 9 | static noise; composition; removal of projections | export; zones and thickness new |
| 10 | bright lines of bulk motion | export |
| 11 | display and export | export, with gain per slab, ceiling, local background |
| 12 | the record | export |

### 3.1 Grids and depth axis

- Pitch p = 1000 x `field_mm` / `a_scans` (um). All presets are square (`b_scans` = `a_scans`); another
  shape raises. Column j of a picture has x = cx - field/2 + (j + 0.5) p, row i has y = cy + field/2 -
  (i + 0.5) p, with (cx, cy) the `centre` given to `build_scene` or else `meta["field"]["centre"]`.
- Fine grid: fine pixel f = p / 4; side N = 4 (`a_scans` + 16) fine pixels; the field begins at fine pixel 32
  in both axes. A-scan (i, j) has its centre on the corner shared by the fine rows 32 + 4 i + 1 and
  32 + 4 i + 2 and the fine columns 32 + 4 j + 1 and 32 + 4 j + 2; **the value of a fine map at an A-scan is
  the mean of those four fine pixels**. (The export prototype took the third fine pixel for the picture and
  the mean of four for the labels, which put the labels 1/8 pixel off; here both use the mean of four.)
- Volumes: volume 0 has its fast axis along x, its B-scans are the rows; volume 1, on the devices that merge
  two volumes, has its fast axis along y, its B-scans are the columns.
- Depth axis: cells of `DZ_UM` = 5 um; cell k covers the depths [5 k, 5 k + 5) um below the ILM of the layer
  model and has its centre at z_k = 5 k + 2.5; k may be negative. The scene holds the cells k_top to
  k_bottom - 1 with k_top = floor(min(least `ILM` - 10, least depth - radius) / 5) and k_bottom =
  ceil(max(greatest `OPL_ONL` + 20, deepest slab bottom, greatest depth + radius) / 5), over the segments and
  the A-scans of field and margin. So every lumen lies inside the axis and none is dropped (the thin volume
  keeps 45 um above and 205 um below the ILM and silently loses what lies deeper, 15 to 21 % of the deep bed
  of a disc field by the capillary specification; the export prototype loses segments below its deep slab).
  More than 200 cells raise (a table in the wrong unit). 5 um is a constant of the model, not a setting: the
  speckle of step 7 is calibrated for it.

### 3.2 Occupancy of the cells

Two arrays of uint8 per scene, `cover[k, r, c]` and `moving[k, r, c]`, on the fine grid: the share of the
fine pixel (r, c), times 255, that lies over lumen in cell k, and the same weighted by the flow of the vessel.

For every segment with end nodes a and b (plane positions A, B in fine pixels, depths z_a, z_b in um), drawn
radius r_um = 1000 x `radius` - `scatter_inset_um` (a segment with r_um <= 0.2 is not drawn and is counted)
and r = r_um / f, and for every fine pixel centre q in the bounding box of the segment grown by r + 1:

    t    = clip((q - A) . (B - A) / |B - A|^2, 0, 1)        (0 where A = B)
    d    = |q - A - t (B - A)|                              distance to the axis, fine pixels
    cov  = clip(r - d + 0.5, 0, 1)                          the edge is a ramp one fine pixel wide
    z    = z_a + t (z_b - z_a)                              depth of the axis under q, um
    h    = sqrt(max(r_um^2 - (d f)^2, 0))                   half height of the lumen under q, um
    cells floor((z - h) / 5) ... floor((z + h) / 5), both included:
        cover[k, q]  = max(cover[k, q],  round(255 cov))
        moving[k, q] = max(moving[k, q], round(255 cov w))  w: flow weight of the segment (3.3)

Vessels that overlap in a cell do not add: the larger value stands. A capillary of 6.5 um reaches two or
three cells, a vessel of 60 um twelve. This is plain numpy; no drawing library is used (the export
prototype's lumens depended on a correction of 0.31 and 0.40 drawing pixels measured on one Pillow).
Checked in E3 against the export prototype on the same network without speckle: capillary ridges 0.688
against 0.704 V, median 0.397 against 0.406 V, density 0.554 against 0.563, wide vessels 45.1 um in both.

`scatter_inset_um` (preset, default 0 on every device): the lumen is drawn as the network gives it, as both
prototypes do. With 0.9 um (the red-cell column) E3 gives, on one network, capillary ridges at 0.452 V, a
median of 0.206 V and a skeleton of 13.7 mm/mm2 in the superficial slab against 0.518, 0.270 and 20.9 with
the lumen (ROSE-1: 0.556, 0.235, 13.8). The evidence does not decide which column scatters; the simpler
reading, the lumen, is the default, and the choice is question 3 to the owner.

### 3.3 Flow weight of a segment (thin volume)

    v_red = speed x (r / max(r - c, 0.0005))^2      r = radius (mm), c = meta["flow"]["cell_free_layer_um"] / 1000
    w     = 1 - exp(-`flow_alpha_per_ms` x `interscan_ms` x v_red / `flow_v_ref`)

`speed` is the network's mean over the lumen (mm/s), v_red the speed of the red-cell column by the rule of
the capillary specification. A segment whose speed is NaN has w = 1 and is counted in `scene.counts`; a
speed of exactly 0 gives w = 0, no signal, and the label `no_flow` (section 6). `flow_alpha_per_ms` = 0
switches the response off (w = 1 everywhere).

| Parameter | A3 | A6 | T3 | T6 | P3 | P6 | Kind, source |
|---|---|---|---|---|---|---|---|
| `flow_alpha_per_ms` | 2.0 | 2.0 | 2.0 | 2.0 | 2.0 | 2.0 | D: Hwang 2023, saturation of the signal at 1.3 mm/s, as the thin volume uses it; no published link from decay rate to mm/s (research file) |
| `flow_v_ref` (mm/s) | 1.3 | 1.3 | 1.3 | 1.3 | 1.3 | 1.3 | P: Hwang 2023 |
| `interscan_ms` | 5.0 | 5.0 | 3.7 | 3.7 | 3.5 | 3.5 | P for AngioVue (about 5 ms), D for the others (A-scan rate and pattern) |

A vessel whose red cells move at 0.1 mm/s reads 0.54 of its saturated signal on A3 and 0.42 on P3; at 1 mm/s
1.00. The measuring judge's bench gave 0.56 and 0.43 to 0.45 for the thin volume, which takes the speed as
the network gives it. The conversion matters: in a capillary of 6 um the red cells are twice as fast as the
mean over the lumen. The response acts on slow vessels only: with red-cell speeds at the published level
(1.0 to 1.6 mm/s) it is saturated in nearly every capillary.

### 3.4 Beam and overlap law, cell by cell (export prototype's law, E3 chain)

For each volume and each cell that holds lumen:

    sigma  = hypot(`beam_fwhm_um`, defocus_um) / 2.3548 / f                  fine pixels
    s_fast = hypot(sigma, `scan_duty` x 4 / sqrt(12))                        along the fast axis of the volume
    o = G(cover[k] / 255),  m = G(moving[k] / 255)                           G: Gaussian, sigma across and s_fast
                                                                             along the fast axis, zero outside the grid
    s[k] = m / (B (1 - o) + o)                                               0 where o = 0

o is the share of the beam that lies over lumen in the cell, s the decorrelation signal of the cell relative
to free flow; with every flow weight 1 this is the law of Su 2016, s = o / (B (1 - o) + o). The travel of the
beam during an A-scan is a box of `scan_duty` pitches, replaced by a Gaussian of the same variance.
**Nothing in this step depends on depth**: a lumen is not diluted by an axial gate, and there is no
reflectance of a layer. B = `overlap_b(p)` = 0.32 + 0.027 max(0, p - 11.5), not above 0.63.

| Parameter | A3 | A6 | T3 | T6 | P3 | P6 | Kind, source |
|---|---|---|---|---|---|---|---|
| `beam_fwhm_um` | 8.6 | 8.6 | 8.6 | 8.6 | 8.6 | 8.6 | P: Su 2016 (bench beam of an AngioVue); carried to the other devices, whose beams are not published (A) |
| B from the pitch | 0.32 | 0.41 | 0.32 | 0.52 | 0.32 | 0.33 | P: Su 2016 Table 2 (0.32, 0.47, 0.63 at steps of 11.5, 17.4, 23.0 um), straight line between; at 6 mm untested |
| `scan_duty` | 0.85 | 0.85 | 0.85 | 0.85 | 0.85 | 0.85 | A (thin volume); the export prototype has 1.0; as run in E3 and E6 |

Why here and with these constants (the question the task put). The two prototypes have one family of laws
and differ in what a capillary is diluted by. Bench and real brightness cannot both hold with a gate:

- Bench, E1, on the thin volume's code with Su's B and beam: Mo's widening weighted to Mo's lumens is +5.0 to
  +5.5 um for gates of 10 to 5 um (published +5.7, two standard errors 0.4); Su's ratios for channels of 8,
  12, 24, 32 um are 0.71, 0.79, 0.90, 0.93 (published 0.768, 0.837, 0.934, 0.945). The bench does not choose
  the gate. The brightness of a lone capillary does: 6.5 um reads 0.34 of the plateau behind a gate of 10 um,
  0.44 at 6.5 um, 0.49 at 5 um, and real ridges need about 0.45. So the gate would have to be as short as the
  lumen, which is the law without a gate; on cells of 5 um a gate of 6.5 um cannot even be represented (its
  weights give 0.80 or 0.53 of the signal depending on where the lumen lies in its cell).
- The law without a gate on phantoms, measured by the measuring judge on the export prototype: Mo +6.2 to
  +6.6 um with a slope of -0.15 to -0.17 um per um of lumen; Su 0.709, 0.809, 0.917, 0.948 before the
  smoothing of the export and 0.614, 0.721, 0.875, 0.924 after it.
- In a rendered eye, E4, read as Mo read (the judge's `insitu`): this chain +6.0 um in the superficial slab
  (slope -0.36; apparent width 20.0 um, SD 5.6, smallest 11.0; Mo: 19.9, 5.9, 11) and +7.8 um in Mo's slab of
  both complexes; the thin volume +5.1 and +5.4, the export prototype +8.8 and +11.3, this chain without
  speckle +8.6 and +12.5.
- Real brightness: steps 4 and 7 together, E3 and E6 (tables in 3.7).

Not met by this step, as by neither prototype: Su's fall of the plateau with the sampling step (0.892 and
0.838 at 17.4 and 23.0 um; all variants 0.93 to 0.99); Mo's independence of the widening from the lumen;
Su's thin channels 4 to 8 % low after smoothing.

### 3.5 Scan plan (thin volume's events, export prototype's kinds)

For each volume, from its own stream, with L its number of B-scans and M the `motion` setting of the
acquisition (1 at nominal):

    n ~ Poisson(`event_rate` x M)
    for each event, always in this order:
        line   = uniform integer in [2, L - 2)
        u      = uniform(0, 1): bright if u < `bright_share`, dark if u < `bright_share` + `dark_share`, else neither
        s      = uniform(`bright_strength`);  g = uniform(`dark_gain`)
        width  = 2 with probability 1/6, else 1                      lines that the bright or dark line covers
        step   = (uniform(-1, 1), uniform(-1, 1)) x `offset_um` x M   displacement of the eye, um
        hold   = uniform integer in [`hold_lines`[0], `hold_lines`[1]]
        offset[line : line + hold] += step;  bright[line : line + width] = max(.., s);  gain[line : line + width] *= g
    raise[l] = Exponential(`raise_mean`) with probability `raise_share` x min(M, 1 / `raise_share`), else 0, for every line l
    blinks (acquisition setting `blinks`, volume 0 only): each a band of uniform integer [`blink_lines`] lines
        from a uniform start in [0, L - 4)

Every variate of an event is drawn whether it is used or not. Offsets are rounded to whole fine pixels and
limited to 24 fine pixels per axis. An event is what tracking and re-scanning leave behind: a displacement
that lasts a few B-scans and, in some, a B-scan whose repeats were decorrelated by the movement (bright) or
that lost signal (dark). A held offset leaves a break at its start and one at its end.

| Parameter | A3 | A6 | T3 | T6 | P3 | P6 | Kind |
|---|---|---|---|---|---|---|---|
| `event_rate` (per volume) | 0.35 | 0.45 | 1.0 | 1.4 | 0.6 | 0.55 | E, untested: set from the real rates below |
| `bright_share` | 0.3 | 0.5 | 0.7 | 0.8 | 0 | 0 | E, untested |
| `dark_share` | 0 | 0.05 | 0.15 | 0.25 | 0 | 0 | E, untested |
| `bright_strength` | 0.3 to 0.9 | 0.3 to 0.9 | 0.15 to 1.0 | 0.15 to 0.85 | - | - | F by the export designer (OCTAGON) for Triton; A for AngioVue |
| `dark_gain` | 0.6 to 0.9 | 0.6 to 0.9 | 0.6 to 0.9 | 0.6 to 0.9 | - | - | A (the export prototype's band gain) |
| `offset_um` | 30 | 30 | 12 | 12 | 30 | 30 | A (thin volume 30; export 12 for Triton); a break is found by the detector from 2 pixels on |
| `hold_lines` | 2 to 11 | 2 to 11 | 2 to 11 | 2 to 11 | 2 to 11 | 2 to 11 | A (thin volume) |
| `raise_share`, `raise_mean` | 0, 0 | 0, 0 | 0.3, 0.02 | 0.8, 0.02 | 0, 0 | 0, 0 | F by the export designer (0.03; his rows vary twice too much, 0.021 against 0.010 of the variance, hence 0.02) |
| `blink_lines` | 3 to 12 | 3 to 12 | 3 to 12 | 3 to 12 | 3 to 12 | 3 to 12 | A (export) |

Where a share is 0 its range is not read; the preset then holds the values of A3.

Targets of the fit (measuring judge's detector, events per picture, real): AngioVue 3 mm rows 0.31 (bright
0.08, breaks 0.23), columns 0.33 (0.15, 0.18); AngioVue HD 6 mm rows 0.34 (0.17, dark 0.05, breaks 0.12),
columns 0.51 (0.30, 0.21); Triton 3 mm rows 0.97 (bright 0.78, dark 0.17, breaks 0.17), columns 0.06; Triton
6 mm rows 1.31 (1.19, 0.42, 0.06); PLEX Elite 3 mm rows 0.58, 6 mm rows 0.54, breaks only (no bright line in
204 pictures). Neither prototype has the mix of kinds on all devices; the thin volume draws bright lines
where AngioVue shows breaks, the export prototype has too many events on Triton and too few on PLEX Elite.

Left out on purpose: events that begin inside a B-scan (lines of part of the width). The panel named
full-width hairlines as a fault, but the detector counts whole rows on real pictures too and nothing
measures how many real lines are partial. The simpler rule stands; see risk R9.

### 3.6 Sampling (export)

The A-scan (i, j) of a volume takes each cell's s[k] at its place shifted by the offset of its B-scan (row i
in volume 0, column j in volume 1), by the rule of 3.1. This gives S_v[k, i, j], the noise-free signal of
every cell in the geometry that the volume acquired. Reference algorithm: compute s[k] on the whole fine
grid, then sample. An implementation may keep the sampled cells of the undisplaced scan per fast axis and
beam width and compute s[k] again only in the bands of fine rows or columns that displaced B-scans need; a
test requires the same arrays.

### 3.7 Speckle and projection (thin volume's place for the speckle; E3 chain)

For each volume v, cell k and A-scan:

    xi_v[k] = exp(sd z - sd^2 / 2),  sd^2 = ln(1 + c^2),  c = `speckle_cv` x speckle setting
    z: standard normal, independent between cells and between volumes; along the fast axis an AR(1) series
       z_n = rho z_(n-1) + sqrt(1 - rho^2) e_n, z_0 = e_0, rho = `speckle_corr`; independent along the slow axis
    F_v,S = max over the cells k of slab S at the A-scan of S_v[k] xi_v[k]          flow of the slab
    C_v,S = max over the same cells of S_v[k]                                       the same without speckle

A cell belongs to slab S at an A-scan if top_S <= z_k < bottom_S there (3.9 gives the bounds). A slab whose
top is defined from the ILM begins at the inner surface `z_ilm` of the layer file, which bulges over a
vessel that rises above the layer model (the capillary specification, 3.4 rules 5 and 6), and takes every
cell above that surface too, so that no lumen can lie above every slab. Where a slab has no cell, F and C
are 0.
If `speckle_depth_um` > 0, z is first smoothed along depth with a Gaussian of that FWHM, computed from the
normals of the absolute cell numbers and divided by the root of the sum of the squared weights; the default
is 0 on every device.

The speckle stands for the fluctuation of the decorrelation estimate of one resolution cell (few repeats,
few red cells). Because the projection takes the largest cell, a vessel that fills many cells reads above
its mean and a capillary, which fills two or three, does not. That, not the law of 3.4, sets a capillary
against a wide vessel. **Plateau gain**: the expected largest of 8 independent values of xi,

    plateau_gain(preset) = mean over m = 0 ... 200000 of exp(sd Phi^-1(u_m^(1/8)) - sd^2 / 2),  u_m = (m + 0.5) / 200001

(1.000, 1.427, 1.479, 1.741, 2.005 for `speckle_cv` 0, 0.27, 0.30, 0.45, 0.60). It is the unit "V" in which
the preset gives noise, black and white: a wide vessel reads about one V after projection (E3 at 0.45: 1.71
against 1.741). It is computed from the preset, not from the acquisition's speckle setting.

| Parameter | A3 | A6 | T3 | T6 | P3 | P6 | Kind |
|---|---|---|---|---|---|---|---|
| `speckle_cv` | 0.45 | 0.45 | 0.45 | 0.45 | 0.45 | 0.45 | E: E3 (A3), E6 (T3, P3); F in work package 7 on beading and grain |
| `speckle_corr` | 0.15 | 0.15 | 0.15 | 0.15 | 0.5 | 0.1 | F by the export designer on the grain of wide vessels along rows; in this chain untested beyond 0.15 |
| `speckle_depth_um` | 0 | 0 | 0 | 0 | 0 | 0 | E: see below |

Evidence, superficial slab, real against this chain on the designs' networks mesh / units / growth. A3 is E3
with the flow response off and a plain exponential noise; T3 and P3 are E6 with the flow response on, the
slab rules of D16 and the display of 3.11. One eye of each design, two noise seeds:

| Quantity | A3 real (ROSE-1) | A3 chain | T3 real (OCTAGON) | T3 chain | P3 real (AROMA) | P3 chain |
|---|---|---|---|---|---|---|
| capillary ridges / V | 0.556 | 0.518 / 0.524 / 0.519 | 0.513 | 0.525 / 0.551 / 0.531 | 0.514 | 0.503 / 0.552 / 0.528 |
| dimmest tenth of the ridges | 0.407 | 0.413 / 0.390 / 0.421 | 0.390 | 0.388 / 0.376 / 0.370 | 0.385 | 0.350 / 0.362 / 0.342 |
| beading, CV along a ridge | 0.177 | 0.161 / 0.159 / 0.155 | 0.159 | 0.170 / 0.163 / 0.166 | 0.171 | 0.187 / 0.184 / 0.188 |
| grain of wide vessels, CV | 0.098 | 0.105 / 0.112 / 0.106 | 0.062 | 0.058 / 0.045 / 0.057 | 0.076 | 0.141 / 0.135 / 0.143 |
| median grey / V | 0.235 | 0.270 / 0.239 / 0.246 | 0.262 | 0.233 / 0.233 / 0.210 | 0.205 | 0.223 / 0.240 / 0.221 |
| density, fixed rule | 0.314 | 0.403 / 0.375 / 0.398 | 0.335 | 0.368 / 0.374 / 0.357 | 0.283 | 0.308 / 0.344 / 0.328 |
| skeleton, mm/mm2 | 13.8 | 20.9 / 17.8 / 20.6 | 15.7 | 17.6 / 16.6 / 16.3 | 12.0 | 13.3 / 14.6 / 14.0 |
| wide vessels at half height, um | 42.2 | 43.1 / 41.8 / 42.3 | 42.5 | 43.1 / 44.2 / 43.9 | 44.0 | 42.0 / 41.7 / 42.6 |
| ridge at half height, um | 20.9 | 19.3 / 20.4 / 19.7 | 20.0 | 19.5 / 20.4 / 19.9 | 22.4 | 21.5 / 22.6 / 21.9 |

For comparison, A3: the thin volume has ridges at 0.450 V, grain 0.144, median 0.144 V, skeleton 8.1; the
export prototype 0.702, 0.097, 0.389, 25.1; this chain without speckle 0.68 to 0.69, 0, 0.36 to 0.40, 24 to
27. A3 with the flow response on: ridges 0.484 / 0.507 / 0.501, median 0.214 / 0.211 / 0.195, density 0.337 /
0.348 / 0.339, skeleton 16.7 / 16.2 / 16.3.

What these runs do not show. (i) The flow response was fed the designs' own speeds, which are four to seven
times below the published ones (measuring judge). With published speeds the response saturates and a slab
is as full as without it: skeleton 17.8 to 20.9 mm/mm2 on A3 (ROSE-1 13.8, the Edinburgh regions 22.3) and
22.5 on T3 (15.7). (ii) Speckle correlated over 18 um of depth fits ridges and beading of A3 better (0.557 to
0.561 V, 0.177 to 0.182) and the grain of wide vessels worse (0.134 to 0.146); independent cells are the
simpler choice and are kept. (iii) Two forms of an extra beading of capillaries were tried in E5 and
rejected: more speckle variance on capillary cells raises their brightness by 0.10 V, random gaps do not
change the beading. (iv) P3's wide vessels are too grainy at 0.45 (four repeats); its `speckle_cv` has to
come down and its beading (0.19 against 0.17) leaves room for it.

### 3.8 Tails, lines of a volume, merging, smoothing (export)

For a slab whose top is not defined from the ILM, per volume:

    A_v,S = max over the cells above top_S at the A-scan of S_v[k]             noise-free signal above the slab
    T_v,S = `tail_weight` x tails setting x plateau_gain x A_v,S x eta_v,S

eta is a field of the same law as xi (log-normal, mean 1, `speckle_cv`, AR(1) along the fast axis), one per
slab and volume. `tail_weight` is the brightness of the copy of a saturated wide vessel as a share of the
vessel's own plateau. No shadow is drawn under a vessel: both prototypes assume one (0.3 in the export
prototype) and no measurement constrains it.

Then, per volume: F and T of a line are multiplied by the gain of its dark line, and are 0 in a blink band.
Volumes are merged by their mean (F_S, T_S, C_S). Each merged map is smoothed with a Gaussian of
`smooth_px` pixels (edges repeated). `smooth_px` stands for all blur beyond the bench beam: the optics of a
living eye, registration and merging, the interpolation of the export.

| Parameter | A3 | A6 | T3 | T6 | P3 | P6 | Kind |
|---|---|---|---|---|---|---|---|
| `tail_weight` | 0.61 | 0.61 | 0.61 | 0.61 | 0.61 | 0.61 | F by the export designer on the Edmond controls (80 pairs without removal; quartiles 0.52 to 0.66), carried to the other devices; in this chain untested |
| `smooth_px` | 0.5 | 0.5 | 0.55 | 0.55 | 0.58 | 0.42 | F by the export designer on the edge of wide vessels and the width of ridges; as run in E3 and E6 at 3 mm |

Evidence for the export prototype's tail (measuring judge, deep slab without removal, Edmond): copy of wide
vessels 0.29 of their contrast and correlation with the superficial slab 0.35 against 0.48 and 0.32 real;
the thin volume 0.66 and 0.62. The copy is weak but within 1.4 SD, the correlation right. The export
prototype's tail has a grain of its own with a CV of 0.15 to 0.22, like its vessels; the panel found the
trunks in deep slabs smooth and grey, on 12 export tiles and 4 thin-volume tiles of 24. Here the tail has
the speckle of one cell (0.45): untested.

### 3.9 Slabs, static noise, composition, removal

**Slabs** (D16). Bounds on the A-scan grid from `surfaces.slab_bounds`: top = surface + offset, bottom =
surface + offset, bottom raised to the top where it would lie above it. Offsets are um, positive downward;
`ILM` is `z_ilm`.

| Preset | Slab | Top | Bottom | Removal | Display gain | Source |
|---|---|---|---|---|---|---|
| A3, A6 | `superficial` | ILM | IPL_INL - 9 | no | 1.0 | Lavia 2019, default of the AngioVue software |
| | `deep` | IPL_INL - 9 | OPL_ONL + 9 | yes (A6: no) | 1.25 | the same; gain: measuring judge, 39 ROSE-1 scans |
| | `all` | ILM | OPL_ONL + 9 | no | 1.05 | both complexes; gain: the same measurement |
| T3, T6 | `superficial` | ILM | IPL_INL - 9 | no | 1.0 | AngioVue's cut (D16). Published and not used: ILM + 2.6 to IPL_INL + 15.6 |
| | `deep` | IPL_INL - 9 | OPL_ONL + 9 | yes | 1.25 | published and not used: IPL_INL + 15.6 to + 70.2; gain: E6 |
| | `all` | ILM | OPL_ONL + 9 | no | 1.05 | as AngioVue's; untested |
| P3, P6 | `superficial` | ILM | ZEISS_IPL | no | 1.0 | Zeiss rule (AROMA record) |
| | `deep` | ZEISS_IPL | ZEISS_OPL | yes | 1.0 | the same; gain: E6 |
| | `all` | ILM | ZEISS_OPL | no | 1.0 | both slabs; untested |
| | `retina` | ILM | RPE | no | 1.0 | whole retina, as AROMA exports it; untested |

A6 has `removal` off for `deep` because the only real pictures of that device and slab (Edmond) were
exported without it; `preset("angiovue_6mm_hd", ...)` with the rule replaced gives the other. Optional slabs
that any preset may be given by replacing `slabs`: `intermediate` (IPL_INL - 9 to INL_OPL + 6) and
`deep_plexus` (INL_OPL + 6 to OPL_ONL + 9), Lavia's custom split.

Evidence for the rules, deep slab, real against E6 (mesh / units / growth): T3 ridges 0.624 against 0.632 /
0.667 / 0.651 V, median 0.287 against 0.228 / 0.292 / 0.234, density 0.401 against 0.386 / 0.454 / 0.392,
skeleton 20.7 against 22.1 / 22.9 / 20.7 mm/mm2, 99th percentile 215 against 232 / 240 / 237. P3 ridges 0.382
against 0.395 / 0.414 / 0.413, density 0.068 against 0.068 / 0.106 / 0.090, skeleton 2.9 against 4.3 / 5.7 /
5.3, 99th percentile 125 against 124 / 138 / 132. A3 (E3, on the superficial scale): ridges 0.50 to 0.53,
median 0.20 to 0.25, 99th percentile 142 to 153 against 0.53, 0.22 and 162 for the real export divided by
1.25. With the published Triton offsets: density 0.196, skeleton 12.4, median 0.067 at a gain of 1.65.

**Static noise** (export prototype's law and numbers; the zones are new, untested). Each preset has two
zones, `noise[0]` with the bounds of its superficial slab and `noise[1]` with those of its deep slab. For a
zone Z, once per acquisition, on the A-scan grid:

    z   = standard normal field, Gaussian-filtered with (`corr_slow_px` along rows, `corr_fast_px` along
          columns), wrapped at the edges, divided by its standard deviation
    u_Z = clip(Phi(z), 1e-9, 1 - 1e-9)
    K_Z = `cells_min` + `cells_per_um` x thickness of Z at the A-scan (um)

A slab S takes from every zone Z, with psi = 1 where S contains Z at the A-scan (also where Z has no
thickness there) and else the share of Z's thickness that lies in S:

    x     = Q(u_Z^(1 / (psi K_Z)))              Q: quantile of the family; nothing where psi K_Z = 0
            laplace: -ln(2 (1 - u)) for u >= 0.5, ln(2 u) below;  normal: Phi^-1(u)
    N_S,Z = max(0, (`offset` + `scale` x) x plateau_gain x g x background setting)
    N_S   = largest N_S,Z over the zones;  0 in a blink band
    g     = max(0, 1 + 2.164 Lr)                Lr: log10 of the reflectance at the A-scan (section 5.2)

x is distributed as the largest of psi K independent values of the family: the projection over psi K
resolution cells of static tissue. Because a zone has one field, the slab of both complexes shows the noise
of the two single slabs where each is the larger, and a slab that holds part of a zone shows a weaker
version of the same field. g is the law of Gao 2016 for the mean (Da = 5.60e-5 S - 0.0391, S = 800 log10 R +
const; 0.0207 at the mean S of 1067). The fall of the relative spread of the background with signal strength,
which the same paper gives (target B7), is not built: both prototypes miss it, a second gain for the spread
would be a new construction on a law that is cut at zero, and the simpler form, one gain, is kept.

| Zone | Field | A3 | A6 | T3 | T6 | P3 | P6 |
|---|---|---|---|---|---|---|---|
| inner | `family` | laplace | laplace | laplace | laplace | normal | normal |
| | `scale`, `offset` | 0.0381, 0 | 0.0422, 0 | 0.062, 0 | 0.0602, 0 | 0.0549, 0.1333 | 0.124, 0.2878 |
| | `cells_min` | 1.91 | 1.19 | 0.68 | 1.14 | 1 | 1 |
| | `cells_per_um` | 0.046 | 0.053 | 0.058 | 0.054 | 0 | 0 |
| | `corr_fast_px`, `corr_slow_px` | 0.6, 0.6 | 0.75, 0.75 | 0.55, 0.55 | 0.55, 0.55 | 0.85, 0.6 | 0.4, 0.3 |
| outer | `family` | laplace | laplace | laplace | laplace | normal | normal |
| | `scale`, `offset` | 0.0586, 0 | 0.0571, 0 | 0.0366, 0 | 0.0376, 0 | 0.0413, 0.0776 | 0.0902, 0.2016 |
| | `cells_min` | 5.94 | 4.32 | 14 | 14 | 1 | 1 |
| | `cells_per_um` | 0.036 | 0.038 | 0 | 0 | 0 | 0 |
| | `corr_fast_px`, `corr_slow_px` | 0.55, 0.55 | 0.7, 0.7 | 0.55, 0.55 | 0.55, 0.55 | 0.7, 0.5 | 0.4, 0.3 |

All F by the export designer, per slab of his prototype, on the avascular zone of real pictures (mean, SD,
share of black pixels and its fall towards the edge of the zone, skewness, two autocorrelations): A3 on
ROSE-1 and UT-FSOCTA, A6 on the Edmond controls, T on OCTAGON, P on AROMA; P3 from his variant with an
unsharp mask, which is the one that has a local background as this chain has. `cells_per_um` is D: his cells
in tissue less his cells in the pit, over the nominal thickness of the zone outside the pit (102 um inner,
88 um outer). His prototype met the zone on A3 (share of black pixels 0.32 against 0.40 real, mean and SD
over V 0.037 and 0.045 against 0.024 and 0.033) where the thin volume's zone is black (0.83). **In this chain
none of these numbers has run**: E3 and E6 used a plain exponential noise, whose zone is far from real (SD
0.003 V, no black pixel). They are start values for work package 6, and P3's have to be fitted again in any
case, because the local background of 3.11 acts on them.

**Composition and removal** (export prototype's "resolved" rule), with rho = `removal_residue`:

    slab from the ILM:               L_S = max(F_S, N_S)
    slab below, removal off:         L_S = max(F_S, T_S, N_S)
    slab below, removal on:          kept = F_S where F_S > rho T_S, else 0
                                     L_S  = max(kept, rho T_S, N_S);  raw_S = max(F_S, T_S, N_S)

In situ flow survives where it stands out from the tail above it, and the tail is left at a share rho.
`shot.raw[S]` is the display of raw_S. Masks for the labels: `replica` = T_S > max(F_S, N_S) and T_S > 0;
`replica_left` = rho T_S > max(kept, N_S) and T_S > 0; `removed_flow` = F_S > N_S and kept = 0 and F_S >
0.2 plateau_gain.

| Parameter | A3 | A6 | T3 | T6 | P3 | P6 | Kind |
|---|---|---|---|---|---|---|---|
| `removal_residue` | 0.55 | 0.55 | 0.48 | 0.48 | 0.26 | 0.26 | F by the export designer on the grey level over wide superficial vessels in the deep slab; in this chain untested |

Evidence (measuring judge, copy of wide superficial vessels in the deep slab with removal): real -0.05,
-0.01, -0.02 on A3, T3, P3; export prototype 0.02, 0.05, -0.04; thin volume 0.01, 0.12, 0.01. At 6 mm the
export prototype leaves a dark trace on P6 (-0.21 against +0.09) and the thin volume a bright copy on T6
(0.25 against -0.05): the residue has to be fitted per preset.

### 3.10 Bright lines of bulk motion (export)

    rise  = mean over the volumes of clip((bright + raise of the B-scan) x texture_v, 0, 1)
            texture_v: log-normal, mean 1, CV 0.35, independent per A-scan
    tau_S = min(1, thickness of slab S at the A-scan / 50 um)
    L_S  <- L_S + rise x tau_S x (plateau_gain - L_S)    where L_S < plateau_gain, outside blink bands

Movement of the eye between the repeats of a B-scan decorrelates static tissue: every value below that of
free flow rises towards it by the share that the event drew. A line of one of two merged volumes shows at
half strength. The rise fades where the slab is thin (the pit). Applied after smoothing, so a line is one
pixel sharp. 50 um and the CV of the texture are assumed (the export prototype used a fixed profile of the
pit and a gamma law of the same CV).

### 3.11 Display and export (export prototype's chain; gain per slab, ceiling and local background added)

With d = L_S / plateau_gain (the picture in units of V), in this order:

    d <- d x slab gain x display_gain setting
    d <- max(d - `row_offset_removal` x processing x (m_i - trend_i), 0)     m_i: mean of row i; trend: m smoothed
                                                                             with a Gaussian of 15 rows
    d <- max(d - a x processing x G(d, sigma_um / p), 0)                     (a, sigma_um) = `local_background`
    v  = clip((d - b) / (`white` - b), 0, 1)^`gamma`                          b = `black` + black_shift setting
    v  = round(v (`levels` - 1)) / (`levels` - 1)                            if `levels` < 256
    grey = round(`ceiling` x v), uint8
    resize to `export_pixels` (bicubic) if it differs from `a_scans`; JPEG at `jpeg_quality` and back if set

`shot.linear[S]` is d after the first line. `white` is the level that is shown at the top grey level
`ceiling`; everything above it is flat.

| Parameter | A3 | A6 | T3 | T6 | P3 | P6 | Kind |
|---|---|---|---|---|---|---|---|
| `white` | 1.30 | 1.36 | 0.89 | 0.93 | 1.08 | 1.55 | E for A3, T3, P3 (99th percentile of the superficial slab at the real 209, ceiling reached by the 96th percentile, 99th percentile at 215); the others F by the export designer in his chain, T6 scaled by T3's ratio |
| `black` | 0 | 0 | 0 | 0 | 0 | 0.045 | F by the export designer (P6); P3: 0 with the local background |
| `gamma` | 1 | 1 | 1 | 1 | 1 | 1 | A: a straight display; nothing in the pictures settles a bend (measuring judge, limits) |
| `levels` | 84 | 84 | 256 | 256 | 256 | 256 | F: grey levels used by ROSE-1 and Edmond pictures (export designer) |
| `ceiling` | 255 | 255 | 240 | 240 | 255 | 255 | F: E5, plateau and 99th percentile of 36 OCTAGON pictures at 239 (238 to 241) |
| `jpeg_quality` | - | - | 75 | 75 | - | - | F: read from OCTAGON's files (export designer) |
| `local_background` | 0, 0 | 0, 0 | 0, 0 | 0, 0 | 0.35, 60 | 0, 0 | E: E6 (P3). The thin volume has 0.6 and 0.3 with 60 um; real P6 pictures have 3.5 % black pixels against 20 % at 3 mm, so P6 starts without |
| `row_offset_removal` | 0 | 0 | 0 | 0 | 0.65 | 0.9 | F by the export designer on the share of the variance in whole rows (AROMA: 0.0003 and 0.0000) |
| `export_pixels` | 304 | 400 | 320 | 320 | 300 | 500 | the real pictures of each set have the acquisition grid |

Evidence: gain of the deep slab, measuring judge (39 ROSE-1 scans): where the deep slab is the brighter, the
combined picture shows grey 50, 90, 130, 170 as 39, 71, 105, 142; where the superficial is, as 51, 93, 139,
183. E6 for Triton and PLEX Elite as quoted in 3.9. Ceiling, Triton with AngioVue's cut and a speckle of 0.45:
without it (E5) beading 0.164 and grain of wide vessels 0.114, with it (E6) 0.163 to 0.170 and 0.045 to 0.058;
real 0.159 and 0.062. Local background, E6, P3: share of black pixels 0.000 without, 0.21 with 0.35 (real
0.20), 0.36 with 0.6; gap beside a ridge 0.120, 0.07 to 0.10, 0.036 V (real 0.073); the first and the last of
the three with B 0.60.

Dropped from the designs: the thin volume's row noise for PLEX Elite (its rows carry 0.016 and 0.050 of the
variance against 0.0003 and 0.0004 real, and its detector finds 0.5 line events per picture without any
motion); the export prototype's `tissue` terms of the PLEX background (they "only reproduce the observation"
that gaps are darker than the pit, which the local background does); a display white per picture.

### 3.12 The record of a shot

`shot.record` holds: the name of the preset and the fields that were replaced; the seed; the settings of the
acquisition; `plateau_gain`; per volume the fast axis, the list of events (line, kind, strength or gain,
width, step in um, hold), the displacement of every B-scan in fine pixels and in um, the blink bands; the
reflectance map Lr and its parts; the maps `rise` (bright lines), `line_gain` (dark lines), `blink`,
`displacement_um` (largest over the volumes), `doubling_um` (two volumes: distance between the places the two
volumes took for an A-scan), `replica`, `replica_left`, `removed_flow` per slab; and counts: the lumen area
fraction of each slab, the share of the lumen that lies in none of the slabs asked for, segments without a
speed, segments with speed 0.

### 3.13 Not modelled

Axial shape of the signal and any volume export (the cells exist; a volume would need an axial point-spread
function and layer reflectances, both unmeasured); shadows under vessels; loss of capillaries with signal
strength (neither prototype has the published fall of density of 0.4 to 0.5 % per unit of the signal
strength index); the device's own registration of two volumes (the merge is a mean); segmentation errors of
the slab surfaces; doubled vessels; the slab icon that the AngioVue export stamps into ROSE-1 pictures
(rows 273 to 296, columns 7 to 21: the harness masks it out).

### 3.14 Cost

E3 and E6, unoptimised numpy, one core: occupancy of a 3 mm field with 87,000 segments about 9 s (a loop over
segments); an acquisition with two volumes 5 s; peak memory 0.33 to 0.51 GB. Expected at 6 mm from the sizes
(371,000 segments, 1,664 or 2,064 fine pixels a side, 60 cells): occupancy 40 s, acquisition 15 to 25 s, 0.9
to 1.3 GB: untested. The limit of 2 GB per process holds if the cells are kept as uint8 and only one cell's
fine signal is alive at a time.

## 4. Device presets

### 4.1 The record

`Preset` is a frozen dataclass (thin volume). Its fields, in the order of the chain:

| Field | Type | Read in |
|---|---|---|
| `name`, `device` | str | record; `device` is the name the harness knows (section 7) |
| `field_mm`, `a_scans`, `b_scans`, `export_pixels` | float, int, int, int | 3.1, 3.11 |
| `volumes`, `repeats`, `interscan_ms` | int, int, float | 3.1, 3.3; `repeats` is recorded and not read |
| `beam_fwhm_um`, `scan_duty` | float | 3.4 |
| `scatter_inset_um` | float | 3.2 |
| `flow_alpha_per_ms`, `flow_v_ref`, `flow_coupling` | float | 3.3, 5.2 |
| `speckle_cv`, `speckle_corr`, `speckle_depth_um` | float | 3.7 |
| `tail_weight`, `removal_residue`, `smooth_px` | float | 3.8, 3.9 |
| `slabs` | mapping of name to `SlabRule` | 3.9, 3.11 |
| `noise` | (`Noise`, `Noise`) | 3.9 |
| `motion` | `Motion` | 3.5 |
| `display` | `Display` | 3.11 |

About 70 numbers. `EVIDENCE[name][field]` gives for each its kind (P, D, F, E, A), its source or data set
with the count of pictures and, for a fitted number, the statistic it was fitted on. A preset reads no
file: the export prototype's JSON beside the code silently replaced 23 to 35 of 84 values (engineering
judge).

### 4.2 The six presets: pattern

| | A3 | A6 | T3 | T6 | P3 | P6 |
|---|---|---|---|---|---|---|
| `name` | `angiovue_3mm` | `angiovue_6mm_hd` | `triton_3mm` | `triton_6mm` | `plex_3mm` | `plex_6mm` |
| `device` | `optovue_rtvue_xr` | `optovue_rtvue_xr` | `topcon_triton` | `topcon_triton` | `zeiss_plex_elite` | `zeiss_plex_elite` |
| `field_mm` | 3 | 6 | 3 | 6 | 3 | 6 |
| `a_scans` = `b_scans` = `export_pixels` | 304 | 400 | 320 | 320 | 300 | 500 |
| pitch (um) | 9.87 | 15.0 | 9.375 | 18.75 | 10.0 | 12.0 |
| `volumes` | 2 | 2 | 1 | 1 | 1 | 1 |
| `repeats` | 2 | 2 | 4 | 4 | 4 | 2 |
| `interscan_ms` | 5.0 | 5.0 | 3.7 | 3.7 | 3.5 | 3.5 |
| `flow_coupling` | 0 | 0 | 0 | 0 | 1 | 1 |
| real pictures | ROSE-1, 39 scans, three slabs (restricted); Edinburgh regions, 55 | Edmond controls, 80 and 79 | OCTAGON, 36 eyes, two slabs | OCTAGON, 36 eyes | AROMA graded Good, 109 scans, three slabs | AROMA graded Good, 95 |

Patterns and repeats: Li 2018 Table 1, Munk 2017, Lim 2018, Kraker 2020, Kamalipour 2021, as the research
file confirmed them (AngioVue 70 kHz, two repeats, two volumes with crossed fast axes; Triton 100 kHz, four
repeats); the repeats of PLEX Elite at 6 mm were not found (A). The pixel grids are those of the real
pictures on disk. The Edmond pictures do not name their device; both designers and the measuring judge take
them for AngioVue HD 6 mm. `flow_coupling`: 0 for the ratio algorithms of Optovue and Topcon, 1 for the
difference algorithm of Zeiss; both designs have these values.

All other numbers of the six presets are in the tables of section 3. For a real export on another grid
(the Zeiss software writes 1,024 x 1,024) `preset("plex_3mm", export_pixels=1024)`; pictures and labels
are then both on that grid.

### 4.3 On which pictures a number is fitted, and how the fit is repeated

Every fit is a function of `vnv/octa_fit.py` and a step of the command `vnv_octa_fit PRESET --steps ...`.
It renders the fit eyes (seeds 9000 to 9007 of the capillary model, which no panel and no report of
section 8 uses; one field at the fovea each), measures real and rendered pictures with the same functions
of `vnv/octa_measures.py`, and writes `octa_fit_<preset>.json`: the numbers, each statistic before and
after, the data set, its citation and the count of pictures. A person then changes the preset in
`presets.py` and its line in `EVIDENCE`. Steps in this order; a later step leaves earlier numbers alone:

| Step | Numbers | Statistic matched (median over pictures) | How |
|---|---|---|---|
| 1 | `smooth_px` | width at half height of capillary ridges; 10 to 90 % edge of wide vessels (superficial slab) | search of one number on the two misses in real SDs |
| 2 | `speckle_cv`, `speckle_corr`, `display.white` | beading of capillary ridges (CV along the course); grain of wide vessels (CV along the centre line) and its autocorrelation at 1 px; 99th percentile of grey, or with a ceiling the percentile that reaches it | grid over `speckle_cv` from 0.25 to 0.60 in steps of 0.05, `white` solved after each rendering (it is a scale) |
| 3 | `SlabRule.gain` | brightness of capillary ridges of the deep and of the combined slab over that of the superficial slab of the same scan; for A3 also the grey level of the combined picture where one slab is the brighter | closed form after one rendering |
| 4 | the seven numbers of each noise zone | inside the avascular zone of the superficial and of the deep picture: mean, SD and share of black pixels in the core and in a ring at its edge, skewness, autocorrelation at 1 px along rows and columns | least squares in real SDs from the start values |
| 5 | `tail_weight`; `removal_residue` | copy of wide superficial vessels in the deep slab and correlation of the two slabs outside the zone: without removal (Edmond) for the weight, with removal for the residue | one number each, by bisection |
| 6 | `display.local_background`, `row_offset_removal`, `black` | share of black pixels and gap beside a ridge; share of the variance in whole rows; 5th percentile of grey | grid; then step 4 again |
| 7 | `motion` | line events per picture along rows and along columns, by kind, from at least 60 nominal acquisitions; share of the variance in whole rows for the raises | rates in closed form from the counts; strengths from the detected ones |

Two rules for every fit.

- A number of the instrument is fitted only on a statistic that the instrument decides: widths, edges,
  grain, beading, the zone's noise, rows, lines, copies. **Vessel density, skeleton length, median grey,
  distance to the nearest vessel and the area of the zone are never fitted on**: they depend on network and
  instrument together (measuring judge: they move by 3 to 20 real SDs with the instrument and by 0.4 to 2
  with the capillary design), they are the targets of the pair (section 8), and an instrument fitted on them
  would hide what the network gets wrong.
- The same code reads real and rendered pictures, with the same field mask.

Which preset rests on what today:

| Preset | In this chain | Never run in this chain |
|---|---|---|
| A3 | steps 1 and 2 by E3 (speckle 0.45, white 1.30), slab rule, gains from the judge's measurement | noise, tails, removal, motion |
| T3 | steps 1 and 2 by E6 with ceiling, slab rule and deep gain by E6 | noise, tails, removal, motion, JPEG after noise |
| P3 | slab rule, local background and deep gain by E6; `speckle_cv` known to be too high | noise, tails, removal, motion, row offsets |
| A6, T6, P6 | nothing | everything; start values are the export designer's fits in his chain and Su's table |

### 4.4 Restricted pictures: nothing but numbers

- No array, histogram, profile, texture or patch of a real picture is in the code, in a preset, in a test or
  in a fit report. A fit report holds statistics of a set (median, quartiles, count), never one entry per
  picture (the export designer's working files held three histograms for every real picture, 117 of them of
  ROSE-1: not to be repeated).
- Numbers measured on ROSE-1 that the presets and labels hold or will hold: for A3 `smooth_px`,
  `speckle_cv`, `speckle_corr`, `white`, `levels`, the fourteen noise numbers, `removal_residue`, the gains
  of the deep and of the combined slab, the motion rates; for the labels the cut, level, length and ring
  of the ROSE-1 policies (section 6). Each carries in `EVIDENCE` or in `labels.POLICY_EVIDENCE` the words
  "ROSE-1 (Ma et al. 2021, doi:10.5281/zenodo.12775880)" and the count of pictures. Publishing them is
  within the terms of the data set (numbers, with a citation).
- The package never downloads ROSE. `vnv/octa_fit.py` and `vnv/octa_report.py` read real exports from
  `~/.cache/vivarium_eye_vessels` or `VEV_DATA_DIR`, with an image library only, and execute nothing found
  there; tests that need a set are skipped where it is absent.
- A sheet that shows a real picture is written only where the user names a directory, and the code refuses
  a directory inside the repository or the package.
- UT-FSOCTA: no picture of it was read for this specification. The export designer fitted the noise of A3 on
  ROSE-1 and UT-FSOCTA together, so those fourteen start values rest on both; when step 4 is repeated it
  uses ROSE-1 alone.
- OCTAGON is CC BY-NC 4.0 and AROMA CC BY 4.0. The Triton presets hold numbers fitted on OCTAGON.

### 4.5 Another device

`preset(name, **changes)` or a new entry of `PRESETS`. The law (3.2 to 3.4), the flow response and the tail
weight are carried; pattern and slab rule come from the maker's documents; steps 1, 2, 4, 6 and 7 need real
exports of the device. A preset without them takes the numbers of the nearest device and says "carried
from ..." in `EVIDENCE`. Because the noise is given per zone and not per slab of the software, a device
with other slabs needs no new noise (the reason the engineering judge gave for the thin volume's form).

## 5. Randomisation

### 5.1 The settings of an acquisition

    @dataclass(frozen=True)
    class Acquisition:
        signal: float = 0.0          # log10 of the reflectance of the scan relative to the median scan
        display_gain: float = 1.0    # factor before the display curve
        black_shift: float = 0.0     # added to display.black, units of V
        speckle: float = 1.0         # factor on speckle_cv
        background: float = 1.0      # factor on the static noise
        defocus_um: float = 0.0      # added in quadrature to the beam
        tilt: float = 0.0            # loss of reflectance from one edge to the other, log10
        tilt_angle: float = 0.0      # radians
        vignette: float = 0.0        # loss of reflectance in the corners, log10
        floaters: int = 0            # shadows of opacities
        blinks: int = 0              # bands of B-scans without signal
        motion: float = 1.0          # factor on the event rate and on the offsets
        tails: float = 1.0           # factor on tail_weight
        processing: float = 1.0      # factor on row-offset removal and local background

`QUIET` = `Acquisition(speckle=0, background=0, motion=0, tails=0, processing=0)`.

### 5.2 Reflectance (export)

With u, v the place of an A-scan in the field from -1 to 1, and Lr the log10 of the reflectance there:

    Lr = signal - vignette x clip((u^2 + v^2) / 2, 0, 1)^2
                - tilt x clip((u cos a + v sin a + 1) / 2, 0, 1)
                + least over the floaters of -depth x exp(-((p / length)^2 + (q / width)^2) / 2)

where p, q are u, v turned by the angle of the floater about its centre; each floater has a centre uniform
in (-0.9, 0.9)^2, a length uniform in (0.1, 0.6), a width in (0.04, 0.2), an angle in (0, pi) and a depth in
(0.15, 0.7), from its own stream. Sizes and shapes are assumed (export).

Lr acts twice. The static noise is multiplied by g = max(0, 1 + 2.164 Lr) (3.9). The flow F and the tail T
of every volume are multiplied, before the merge, by

    clip((Lr + 1) / 0.5, 0, 1) x 10^(`flow_coupling` x (Lr - signal))

The first factor: flow is lost where the reflectance falls to the mask level, a decade below the median
scan (export; assumed). The second: with a difference algorithm (PLEX Elite) the flow signal follows the
local reflectance, but not the level of the whole scan, which the device's display evens out. This last
point is new and untested; it answers the engineering judge's finding that the export prototype's PLEX
pictures vary six times too much in brightness (median grey 122 with an SD of 32 against 43 with an SD of
5 in 137 real pictures), because there the signal strength of the scan scaled the whole picture.

Not met: a scan of low signal strength should lose capillaries (published: 0.4 to 0.5 % of vessel density
per unit of the signal strength index). Here, as in both prototypes, a lower `signal` lowers the noise
alone. Target T-S of section 8.

### 5.3 `draw(preset, seed, amount, population, only)`

Returns an `Acquisition`; the preset is not touched, so one scene serves every acquisition of an eye
(export). One generator, `default_rng(SeedSequence([seed, STREAMS["randomise"]]))`. **All variates are
drawn first, in the order of the table, each by one call that takes a fixed number of values from the
generator** (uniform or standard normal; a Poisson or gamma number is made from one uniform by the inverse
of its distribution function). Then they are used. A rate is applied as `u < rate x amount`, a size as
`amount x size` or `factor^amount`. So a seed is the same scan at every `amount` and in both populations,
only weaker or with fewer of its artifacts, and an artifact that a seed has at `amount` 0.5 it has at 1
(the export prototype promises this and breaks it for 32 and 39 of 200 seeds, because its Poisson and
gamma calls take a varying number of values).

| Setting | Drawn as | Source |
|---|---|---|
| `signal` | normal, SD 0.10, cut at -0.35 and +0.20, times `amount` | Gao 2016: signal strength 900 to 1220 round 1067 |
| `display_gain` | log-normal, SD of the logarithm 0.05, to the power `amount` | F (export designer): plateau of wide vessels between pictures of one device, SD of the logarithm 0.034 (ROSE-1), 0.063 (AROMA), 0.013 (OCTAGON) |
| `speckle` | log-normal, SD of the logarithm 0.10 | F (export designer): grain of wide vessels between pictures, 0.075 (ROSE-1) to 0.136 (AROMA) |
| `background` | log-normal, SD of the logarithm 0.15 | A, new, untested: the engineering judge found zone level and share of black pixels to vary too little on Triton (0.55 and 0.60 of the real SD) |
| `black_shift` | normal, SD 0.01 V | A, new, untested: the same finding |
| `defocus_um` | with the rate of the population: uniform 3 to 10 um, one in six uniform 10 to 20 um | rates below; size assumed (export) |
| `tilt`, `tilt_angle` | with the rate: uniform 0.05 to 0.30; angle uniform | rates below; size assumed |
| `vignette` | fields above 4 mm only: with probability 0.3 uniform 0 to 0.2 | A |
| `floaters` | Poisson with mean -ln(1 - rate) | rates below; shapes assumed |
| `blinks` | 1 with probability 0.099 | Abu-Yaghi 2022: blink artifact in 9.9 % of scans |
| `motion` | gamma with shape 1.5 and mean 1, times `amount` | F (export designer): counts of bright lines in OCTAGON are over-dispersed (mean 0.56, variance 0.91 at 6 mm) |
| `tails` | 1 + `amount` x (normal with SD 0.11) , not below 0 | F (export designer): Edmond, 80 pairs, quartiles 0.52 and 0.66 round 0.61 |
| `processing` | 1 | not varied |

Rates of scans with the artifact: `population="healthy"` defocus 0.022, tilt 0.039, floaters 0.039 (Abu-Yaghi
2022, Table 1: 181 healthy eyes, Triton 4.5 mm); `population="clinic"`, fields up to 4 mm: 0.190, 0.073,
0.153; above 4 mm: 0.271, 0.368, 0.326 (grades above 0 in AROMA: 137 scans of 3 mm, 144 of 6 mm, patients
and controls). The default is "healthy". `amount` lies in 0 to 1 (else `ValueError`); 0 gives `Acquisition()`
with `motion` 0. `only` keeps the named settings and leaves the others at their nominal value; a name that
`Acquisition` does not have raises.

What is varied beyond the export prototype: the level of the background and the black level (both
untested). What is repaired: the order of the draws; events in both volumes (3.5), where the prototype
drew none along columns in 180 pictures; the brightness of PLEX scans (5.2).

Target for the spread (engineering judge's method): over 60 randomised acquisitions at `amount` 1 on at
least four eyes, the SD of each of nine statistics over the rendered pictures divided by the SD over the
real pictures of the device lies between 0.67 and 1.5: median grey, 99th percentile, mean grey and share of
black pixels in the core of the zone, sharpness (gradient over contrast), share of the power beyond 0.25
cycles per pixel, banding of rows, line events per picture along rows and along columns. The export
prototype was about right in seven of the nine on A3 and in two of the first seven on T3 and on P3
(engineering judge). Nothing of this was run in this chain.

## 6. Labels

`labels(scene, shot, slabs, fine, policies)` returns a dictionary of arrays on the grid of the exported
picture and, with `fine=True`, each soft or boolean label also on the fine grid of the field (4 `a_scans` a
side, key `<name>_fine`). Everything comes from the network and from the record of the shot; nothing is
detected in the picture. `LABELS` holds, for each name, dtype, unit, definition and the slabs it exists
for; the data set writes it as `labels.json`. Module, grids and the geometry are the export prototype's;
slab membership by lumen is the thin volume's.

### 6.1 Geometry: how a label follows displaced B-scans

A label is first a map on the fine grid in the coordinates of the eye. It is then taken through the scan,
as the picture was: fine row R belongs to B-scan floor(R / 4) of volume 0 (fine column C to B-scan
floor(C / 4) of volume 1), and the map is read at the place shifted by the offset of that B-scan. Then:

- a soft label (a share between 0 and 1) of a device with two volumes is the mean of the two displaced
  maps;
- a line or a stroke is drawn in the geometry of volume 0 alone (lines do not average), and `doubling_um`
  says where the two volumes disagree;
- reduction to the picture grid: the mean of each block of 4 x 4 fine pixels, bilinear resampling if
  `export_pixels` differs from `a_scans`; a boolean label is that mean at or above one half; a line is
  drawn on the picture grid directly (6.3).

Requirement (engineering judge's registration tool: correlation of the noise-free picture with a label at
shifts of -6 to 6 pixels, peak refined by a parabola): every label lies within 0.2 pixel of the picture, in
displaced B-scans as elsewhere. The export prototype reaches 0.14, the thin volume is 3.9 pixels off in
displaced rows and 0.5 off for every line.

### 6.2 Exact labels

| Name | Type | Definition |
|---|---|---|
| `lumen_<slab>` | float32, 0 to 1 | share of the pixel that lies over lumen in a cell of the slab: the largest `cover[k]` / 255 over the cells of the slab, the same occupancy and the same bounds as the picture (so a vessel is in the label of every slab its lumen reaches, and of no other) |
| `lumen_artery`, `lumen_vein`, `lumen_capillary` | float32 | the same for the segments of one `kind`, over all depths |
| `bed_<n>`, n = 0 to 4 | float32 | the same for the segments of one `bed` |
| `no_flow` | float32 | the same for the segments whose speed is exactly 0 |
| `calibre` | float32, um | lumen diameter of the widest vessel whose lumen covers the pixel centre; 0 outside every lumen |
| `centreline_<slab>` | float32, um | one-pixel lines along the axes of the vessels whose lumen reaches the slab; the value is the lumen diameter (the largest where lines meet), 0 elsewhere |
| `centreline_kind` | uint8 | 1, 2, 3 on the same lines (the widest vessel wins), 0 elsewhere |
| `zone_<slab>` | bool | the avascular zone of the slab: with free = `lumen_<slab>` below 0.25 on the fine grid, the part of free that stays connected to the foveal centre (`meta["anat"]["fovea"]`) when free is eroded by 15 um, grown back by 15 um inside free. All false when the fovea is not in the field |
| `zone_outline` | bool | the inside of the polygon `meta["avascular_zone"]["outline_mm"]` (the network's own label of the zone: the terminal ring); all false when the network gives none |

### 6.3 Lines

A centre line is drawn piece by piece. Both ends of a piece (at most 15 um, so at most two pixels) are
taken to the picture through the offset of the B-scan each falls in; the pixels are those that hold the
points of the straight line between them at steps of a quarter pixel. When all pieces are drawn, the mask is
thinned to lines one pixel wide with the 8-neighbour rule of Zhang and Suen (1984), written in `raster.py`
(no dependency on scikit-image, which the package does not have); the values are kept on the pixels that
remain. A stroke of width w is the set of pixels whose centre lies within w / 2 of such a line before
thinning.

### 6.4 What a grader of the picture would draw

For slab S, on the fine grid, in the acquired geometry, with the beam of the shot (defocus included):

    c_S     = noise-free signal of the slab: largest s[k] over the cells of the slab, mean of the volumes,
              smoothed with 4 `smooth_px` fine pixels                     (the fine version of C_S of 3.7)
    theta_S = largest over the zones of (`offset` + `scale` Q(0.975^(1 / (psi K_Z)))) x plateau_gain x g,
              not below (b + (`white` - b) / `ceiling`) x plateau_gain    (one grey level above black)
    ridge   = c_S at the nearest fine pixel of a centre line of the slab
    seen    = ridge >= theta_S;  in a slab with removal also ridge > rho x `tail_weight` x tails x
              plateau_gain x (noise-free signal above the slab there)
    visible_<slab> = seen and c_S >= 0.5 ridge

theta_S is the level that the static noise of the slab stays below in 97.5 % of the draws at that place,
for the reflectance of this scan (the noise threshold of Gao 2016, as the export prototype uses it, here
per place instead of one number per slab). A vessel is drawn if its ridge stands above that level, and as
wide as its noise-free cross-section is at half height. The engineering judge tested the export
prototype's rule against a threshold detector over 20 noise seeds: Dice 0.94 in both slabs, 99.5 % and 94 %
of the labelled pixels above the noise; the thin volume's single number of 0.08 V gives 0.86 and 0.49. In
this chain the rule is untested, and it compares a signal without speckle with the noise; the test of
section 9 (T-L3) is the judge's.

| Name | Type | Definition |
|---|---|---|
| `visible_<slab>` | bool | as above |
| `visible_kind_<slab>` | uint8 | at a visible pixel the `kind` of the piece whose centre line is nearest (the wider piece between equals); 0 elsewhere. Arteries and veins come from the pieces themselves, not from a guess by the nearer lumen (the export prototype labels 13 % of vein pixels as artery) |
| `zone_visible_<slab>` | bool | the rule of `zone_<slab>` on the pixels that are not visible, with an erosion of 30 um (on a picture an opening narrower than the meshes are wide is closed by eye) |

### 6.5 Labels by the policies of the public data sets

Four folders of the harness (section 7) and the numbers each has to meet. The harness requires that
whatever in such a rule is fitted to real labels is fitted on the **training parts only** (Giarratano
files 1 to 21, ROSE-1 train folder 01 to 25, OCTA-500 eyes 10301 to 10440), and that a rule changed after
it has been scored on real pictures gets a new tag. The fractions below are of the training parts
(protocol, section 6); lengths, strokes and the ring were measured by the engineering judge on all
pictures of each set and have to be measured again on the training parts before a rule is frozen
(`vnv_octa_fit --labels`). A vessel is kept or dropped whole: for roles 0 and 1 the pieces of one
`tree_segment`, for the others the pieces of one `strand`.

| Label | Slab | Rule | Fitted numbers | Public numbers to meet |
|---|---|---|---|---|
| `policy_all` | superficial | every visible vessel as pixels: seen and c_S >= `all_level` x ridge | `all_level` (start 0.7) so that the stroke (area over length) is 1.6 px | Giarratano: fraction 0.434; 28.0 mm/mm2; stroke 1.64 px |
| `policy_large` | all | vessels of role 0 (kept vessels of the node table) with a median lumen diameter of at least `large_um`; their centre lines drawn 2.3 px wide | `large_um` (start 19.8, the cut of Kreitner et al.) so that the length is 2.8 mm/mm2 | OCTA-500 3 mm: fraction 0.066; 2.82 mm/mm2; stroke 2.35 px |
| `policy_thick` | superficial | vessels of kinds 1 and 2 whose lumen reaches the slab, with a median diameter of at least `thick_um`: seen and c_S >= `thick_level` x ridge | `thick_um` so that the length is 5.8 mm/mm2; `thick_level` so that the stroke is 2.55 px | ROSE-1 thick: fraction 0.156; 5.80 mm/mm2; stroke 2.55 px |
| `policy_thin` | superficial | one-pixel centre lines of the thick vessels and of the visible capillary vessels with the highest mean ridge over theta_S, taken in that order until the length is `thin_mm` | `thin_mm` (9.4 mm/mm2) | ROSE-1 thin: fraction 0.082; 9.36 mm/mm2; half of it inside the thick label |
| `policy_deep` | deep | one-pixel centre lines of the visible vessels of the deep slab that lie within `deep_ring_um` outside `zone_visible_deep`, those with the highest mean ridge over theta_S first, until the length is `deep_mm` | `deep_ring_um` (start 400), `deep_mm` (1.10 mm/mm2) | ROSE-1 deep: fraction 0.009; 1.10 mm/mm2; 5th, 50th, 95th percentile of the distance from the picture centre 25, 47, 63 px |

`policy_rose` is `policy_thick` or `policy_thin`. Pathway vessels (role 1: the drawn twigs below the cut of
the capillary specification) are not large vessels; in `policy_thick` they count by their lumen like any
other.

Where this comes from and what is new. The engineering judge measured both prototypes' policy labels: the
lengths are near, the strokes a pixel too wide (every pixel fraction 34 to 65 % above the public one in the
export prototype), the thin label lacks the centre lines of the wide vessels, the deep label of the export
prototype is the widest deep vessels anywhere and not a ring (distances 60, 121, 179 px), the thin volume
has no deep label. The levels (`all_level`, `thick_level`), the choice of capillaries by how far they stand
above the noise instead of by lumen "whatever the picture shows", the wide vessels' lines in the thin
label and the ring are the remedies; all are new and untested. The numbers of the ROSE-1 policies are
measured on restricted labels and carry the citation of 4.4.

### 6.6 Where each artifact acted

On the picture grid, from the record of the shot: `replica_<slab>`, `replica_left_<slab>`,
`removed_flow_<slab>` (bool), `bright_lines` (float32: the rise of 3.10), `dark_lines` (float32: the gain of
3.8, 1 where none), `blink` (bool), `displacement_um` and `doubling_um` (float32), `reflectance_log10`
(float32).

## 7. The data set command

    octa_dataset OUT --eyes 0-99 --presets angiovue_3mm,plex_3mm --fields fovea
                 [--scans-per-scene 1] [--amount 1.0] [--population healthy] [--seed 0]
                 [--slabs superficial,deep,all] [--networks DIR] [--keep-networks]
                 [--fine-labels] [--no-harness] [--params FILE]

also `python -m vivarium_eye_vessels.octa.dataset`, and `write_dataset(...)` (1.1). For every eye: grow it
(`plexus.run`, `geometry.vessel_nodes`), make its plan once (`capillaries.eye_plan`), and for every field
its network (`capillaries.network`, which returns nodes, segments, meta and layer grid); with `--networks`
the four files of each `PREFIX` in that directory are read with `retina.interchange.load` instead, so the
command works on delivered networks before the capillary model is in the package. For every preset one
scene; for every scan `draw(preset, s, amount, population)` and `acquire(scene, s, ...)` with s the first
32-bit word of `SeedSequence([seed, eye, number of the field, number of the preset, number of the scan])`;
then `labels`. One process, one scene alive at a time; a scan whose files exist is skipped, so a run can
be taken up again; the row of a scan is written last.

A field is `fovea`, `disc`, `temporal` (the standard fields of the capillary specification, the side
taken from the preset) or `x,y` in mm; fields away from the fovea are accepted and untested (risk R10). `--params` names a YAML file with overrides for the engine, the
capillary model and presets (`presets: {angiovue_3mm: {speckle_cv: 0.4}}`); an unknown name raises.

    OUT/
      dataset.json                 command line, package version, every preset used with all fields and
                                   its EVIDENCE, seeds, counts, the note on restricted data
      labels.json                  the data dictionary (LABELS)
      scans.parquet                one row per scan: id, eye, field, centre, preset, seed, the settings of
                                   the acquisition, the events, counts of the scene and of the shot
      images/<slab>/<id>.png       8-bit grey picture
      raw/<slab>/<id>.png          the same slab before removal of projections, where the preset removes
      labels/<name>/<id>.png       boolean and uint8 labels (0 / 255 or the value)
      labels/<name>/<id>.npz       float32 labels, and all `_fine` labels with --fine-labels
      networks/<eye>_<field>...    the four files of the network, with --keep-networks
      harness/<preset>__svc/           \
      harness/<preset>__inner_retina/   } one folder per slab, in the layout of the harness
      harness/<preset>__dvc/           /

`<id>` is `e<eye, 5 digits>_f<field>_p<preset number>_s<scan, 3 digits>`.

**The harness folders** (evaluation protocol, section 6; layout `octa-simset-1`). Each holds

    meta.json
    images/<id>.png              one en face picture per sample
    labels/all/<id>.png          every visible vessel, as pixels               (Giarratano policy)
    labels/large/<id>.png        large vessels only, as strokes                (OCTA-500 policy)
    labels/thick/<id>.png        the wider vessels as pixels                   (ROSE-1 thick_gt)
    labels/thin/<id>.png         centre lines, one pixel wide                  (ROSE-1 thin_gt)

with labels of the size of their picture, vessel where the value is above 127, the same stems in every
folder, and only the label folders of the tests the set is meant for:

| Folder | `slab` in meta.json | Picture | Label folders | Test of the harness |
|---|---|---|---|---|
| `<preset>__svc` | `svc` | slab `superficial` | `all` = `policy_all`, `thick` = `policy_thick`, `thin` = `policy_thin` | `giarratano`, `rose1_svc` |
| `<preset>__inner_retina` | `inner_retina` | slab `all` | `large` = `policy_large` | `octa500_3m` |
| `<preset>__dvc` | `dvc` | slab `deep` | `thin` = `policy_deep` | `rose1_dvc` |

`meta.json` has the keys `layout` ("octa-simset-1"), `name` (`<data set name>_<preset>_<slab>`),
`pixel_size_um` (1000 `field_mm` / `export_pixels`: 9.87 for `angiovue_3mm`, the pixel of all four tests),
`device` (the preset's), `slab`, and `labels` (for each folder one sentence on how the label was made, with
the fitted numbers of 6.5 and the tag of the rule). The harness trains on the first 90 % of the sorted
identifiers and takes its threshold from the last 10 %; the identifiers sort by eye, so no eye is on both
sides. A set whose pixel is more than 5 % from 9.87 um is resampled by the harness: `plex_3mm` at 10.0 um
is not, `triton_3mm` at 9.375 um is 5.0 % away and lies on the border of that rule, and the 6 mm presets
are resampled.

The command does not call the harness (it is not part of the package). A test of the package checks the
folders against the rules above; the engineering judge's sets from both prototypes passed
`evaluate_simulated.py --check-only` after two things were added from outside, the wide vessels' centre
lines in `labels/thin` and a deep label, and both are part of the labels here.

The command reads no real picture and writes none. `setup.py` gets the entry points `octa_dataset`,
`vnv_octa_report` and `vnv_octa_fit`; the package gains no data file (presets are code), so `PACKAGE_DATA`
and `MANIFEST.in` do not change, and Pillow is declared as a requirement if it is not one yet.

## 8. Targets

There is no composite realism score and none is to be added: every number below is a diagnostic with its
own definition, and realism is judged by a blind panel (8.7). A target measured on real pictures is
measured on rendered pictures by the same code: `vnv/octa_measures.py`, a port of the measuring judge's
`measures.py` with its 74 checks on synthetic pictures. `vnv_octa_report` prints the tables of this
section for eight eyes of the capillary model and the real sets that are in the cache.

### 8.1 Definitions and tolerance

V is the plateau of wide vessels of the superficial picture of a scan (median along the centre lines of
connected bright structures at least 3.2 px and 35 um wide and 250 um long); every brightness is a share
of V, also in deeper slabs. Capillary ridges: centre lines of thin bright lines (Hessian at 1 px, curvature
below -0.05 V per px2, at least 60 um long, away from wide vessels and the zone). Beading: coefficient of
variation of the brightness along a ridge. Grain: the same along the centre line of a wide vessel over
pieces of 240 um after a straight line is taken off. Gap: the darkest value within 60 um beside a ridge.
Fixed rule: a pixel is vessel if the picture smoothed by 0.5 px is above 0.35 V; from that mask the density,
the length of the skeleton per area, the distance of background pixels to the nearest vessel and the area
of the avascular zone. Copy: (deep on a wide superficial vessel - deep beside it) / (superficial on it -
superficial beside it). Line event: a row or column that is brighter or darker than its neighbours by more
than 5 robust SDs and 0.03 V in more than 65 % of its pixels, or a break in the correlation of consecutive
lines by more than 6 robust SDs and 0.15. The full definitions are sections 1.4 and 7.1 of `measure.md`.

**Tolerance**, one rule for every target on real pictures (the judge's "near"): the median over the rendered
pictures of at least eight eyes lies within two robust SDs of the real pictures (quartile range / 1.349,
and at least 5 % of the real median) or within 10 % of the real median. A rate of line events is near if
it lies within two standard errors of the difference from the real mean. Bench targets carry their own
tolerance.

Columns: "thin" and "export" are the two prototypes on the designs' networks (measuring judge); "chain" is
E3 (A3, flow response off unless said) and E6 (T3, P3, flow response on with the designs' slow speeds):
three networks, two noise seeds, a plain exponential noise, no tails, no motion. A dash: not run.

### 8.2 Bench (phantoms; no real picture)

| # | Target | Published | Tolerance | Thin | Export | Chain |
|---|---|---|---|---|---|---|
| B1 | Mo 2016: width between the steepest points (picture enlarged eight times) less the lumen, weighted to Mo's lumens | +5.7 um | +/- 0.8 um | phantoms +5.0 to +5.5 (E1: its code with Su's constants and gates of 5 to 10 um); in the eye +5.1 | phantoms +6.2 to +6.6; in the eye +8.8 | in the eye +6.0 (both complexes: +7.8) |
| B2 | the same, slope against the lumen | none found | at most 0.1 um per um | -0.30 to -0.38 (E1) | -0.15 to -0.17 on phantoms | -0.36 (both complexes -0.69). **Neither prototype; not the chain** |
| B3 | Su 2016: channels of 8, 12, 24, 32 um against 64 um | 0.768, 0.837, 0.934, 0.945 | +/- 0.05 | 0.710, 0.791, 0.898, 0.934 | 0.614, 0.721, 0.875, 0.924 | - (the law is the export prototype's: 0.709, 0.809, 0.917, 0.948 before smoothing). Thin channels 4 to 8 % low in both |
| B4 | Su 2016: plateau at sampling steps of 17.4 and 23.0 um | 0.892, 0.838 | +/- 0.05 | 0.988, 0.983 | 0.969, 0.935 | -. **Neither prototype** |
| B5 | Yao 2021: Otsu width less lumen, 30 to 75 um, 10 um sampling | +4.7 um (4.0 to 5.4) | within 1 um | +3.8 clean, -1.0 with noise | +7.9, +7.7 | -. **Neither prototype** |
| B6 | Gao 2016: mean background against signal strength (S 767 to 1217 over S 1067) | 0.19, 0.59, 0.80, 1.20, 1.41 | +/- 0.05 | 0.20 to 0.27 at the low end, 1.21 to 1.34 at the high end | as published | as the export prototype by construction |
| B7 | Gao 2016: SD over mean of the background at S 917, 1067, 1217 | 0.59, 0.39, 0.31 | +/- 0.1 | falling, but 0.76 to 1.66 at S 917 and 0.48 to 0.94 at S 1217 | 0.64 to 0.70, flat | flat by construction. **Neither prototype; not the chain** |
| B8 | flow response: a vessel whose red cells move at 0, 0.1, 0.3, 1 mm/s over the same vessel saturated (A3) | 0, 0.54, 0.90, 1.00 (the rule of 3.3) | +/- 0.03 | 0, 0.56, 0.92, 1.00 | 1.0 at every speed (reads none) | the rule itself |

### 8.3 What the instrument decides: superficial slab at 3 mm

Real: median (quartiles). The fits of 4.3 work on these and on nothing else.

| # | Quantity | A3 real (ROSE-1) | thin / export / chain | T3 real (OCTAGON) | thin / export / chain | P3 real (AROMA) | thin / export / chain |
|---|---|---|---|---|---|---|---|
| I1 | wide vessels, width at half height (um) | 42.2 (40.9 to 44.7) | 41.9 / 44.1 / 41.8 to 43.1 | 42.5 (41.3 to 47.3) | 40.9 / 42.8 / 43.1 to 44.2 | 44.0 (41.0 to 49.8) | 41.2 / 47.0 / 41.7 to 42.6 |
| I2 | wide vessels, edge 10 to 90 % (um) | 20.2 (19.4 to 21.6) | 20.8 / 21.3 / 19.2 to 20.7 | 19.4 (18.4 to 20.4) | 20.2 / 18.7 / 17.8 to 19.5 | 21.9 (20.1 to 23.4) | 20.7 / 20.6 / 19.9 to 22.3 |
| I3 | grain of wide vessels (CV) | 0.098 (0.092 to 0.107) | 0.144 / 0.097 / 0.105 to 0.112 | 0.062 (0.056 to 0.071) | 0.082 / 0.070 / 0.045 to 0.058 | 0.076 (0.066 to 0.086) | 0.137 / 0.083 / 0.135 to 0.143 |
| I4 | capillary ridges, width at half height (um) | 20.9 | 20.7 / 19.7 / 19.3 to 20.4 | 20.0 | 21.4 / 18.6 / 19.5 to 20.4 | 22.4 | 23.6 / 21.6 / 21.5 to 22.6 |
| I5 | capillary ridges over V | 0.556 (0.512 to 0.575) | 0.450 / 0.702 / 0.518 to 0.524 | 0.513 (0.494 to 0.525) | 0.485 / 0.590 / 0.525 to 0.551 | 0.514 (0.488 to 0.536) | 0.531 / 0.652 / 0.503 to 0.552 |
| I6 | dimmest tenth of the ridges over V | 0.407 | 0.261 / 0.577 / 0.390 to 0.421 | 0.390 | 0.303 / 0.476 / 0.370 to 0.388 | 0.385 | 0.298 / 0.536 / 0.342 to 0.362 |
| I7 | beading of the ridges (CV) | 0.177 | 0.173 / 0.116 / 0.155 to 0.161 | 0.159 | 0.119 / 0.124 / 0.163 to 0.170 | 0.171 | 0.182 / 0.106 / 0.184 to 0.188 |
| I8 | gap beside a ridge over V | 0.135 (0.126 to 0.143) | 0.072 / 0.161 / 0.071 to 0.099 | 0.159 (0.149 to 0.168) | 0.126 / 0.168 / 0.067 to 0.094 | 0.073 (0.066 to 0.079) | 0.073 / 0.114 / 0.071 to 0.095 |
| I9 | avascular zone: mean and SD over V; share of black pixels | 0.024, 0.033; 0.397 | 0.005, 0.021; 0.833 / 0.037, 0.045; 0.322 / - | 0.027, 0.040; 0.335 | 0.034, 0.040; 0.216 / 0.028, 0.040; 0.351 / - | 0.108, 0.048; 0.008 | 0.100, 0.066; 0.069 / 0.102, 0.077; 0.119 / - |
| I10 | share of black pixels of the picture | 0.019 | 0.032 / 0.011 / - | 0.018 | 0.005 / 0.016 / - | 0.201 | 0.104 / 0.154 / 0.206 to 0.219 |
| I11 | autocorrelation along rows at 1 px | 0.735 | 0.824 / 0.756 / 0.77 to 0.80 | 0.760 | 0.854 / 0.774 / - | 0.761 | 0.822 / 0.794 / - |
| I12 | share of the variance in whole rows | 0.0045 | 0.0040 / 0.0052 / - | 0.0100 | 0.0053 / 0.0207 / - | 0.0003 | 0.0164 / 0.0012 / - |
| I13 | line events per picture, rows; columns | 0.31; 0.33 | 0.39; 1.00 / 0.33; 0.39 / - | 0.97; 0.06 | 0.33; 0.39 / 2.11; 0.06 / - | 0.58; 0.06 | 0.50; 0.06 / 0.33; 0.00 / - |
| I14 | of the row events: bright; breaks | 0.08; 0.23 | 0.33; 0.06 / 0.28; 0.06 / - | 0.78; 0.17 | 0.33; 0.00 / 1.28; 0.83 / - | 0.00; 0.58 | 0.06; 0.44 / 0.00; 0.33 / - |

Read with the tolerance: on A3 the chain is near on I1 to I6 and I11 at its lower end, at the edge on I7
(two SDs are 0.018) and low on I8; on T3 near on I1 to I7 and low on I8; on P3 near on all but I3. The low
gaps and everything marked with a dash wait for the noise of 3.9.

The deep slab, with the device's removal of projections (A6: without):

| # | Quantity | A3 real | thin / export / chain | T3 real | thin / export / chain | P3 real | thin / export / chain |
|---|---|---|---|---|---|---|---|
| I15 | capillary ridges over V | 0.667 | 0.480 / 0.694 / 0.63 to 0.66 | 0.624 | 0.305 / 0.582 / 0.632 to 0.667 | 0.382 | 0.336 / 0.656 / 0.395 to 0.414 |
| I16 | 99th percentile (grey) | 203 | 128 / 184 / 178 to 191 | 215 | 95 / 202 / 232 to 240 | 125 | 88 / 174 / 124 to 138 |
| I17 | beading of the ridges (CV) | 0.190 | 0.147 / 0.119 / - | 0.174 | 0.139 / 0.129 / - | 0.215 | 0.188 / 0.112 / - |
| I18 | (ridge - gap) / ridge | 0.708 | 0.578 / 0.636 / - | - | - | - | - |
| I19 | correlation with the superficial slab outside the zone | 0.148 (0.042 to 0.224) | 0.085 / 0.100 / - | 0.269 | 0.276 / 0.127 / - | -0.017 | 0.066 / 0.041 / - |
| I20 | copy of wide superficial vessels | -0.051 (-0.122 to 0.080) | 0.006 / 0.022 / - | -0.005 | 0.121 / 0.047 / - | -0.018 | 0.007 / -0.044 / - |
| I21 | without removal (Edmond, 6 mm): copy; correlation | 0.482; 0.320 | 0.659; 0.618 / 0.291; 0.350 / - | | | | |

For A3 the chain's deep numbers are E3's on the scale of the superficial slab times the gain of 1.25.

### 8.4 What network and instrument decide together

Never fitted on (4.3). ROSE-1 is not a sample of healthy young eyes and the two real AngioVue sets differ by
a factor of 1.6, so the first row is a range, not a point.

| # | Quantity | Real | Thin | Export | Chain |
|---|---|---|---|---|---|
| N1 | A3 superficial: median grey over V | 0.235 (ROSE-1); 0.323 (Edinburgh regions) | 0.144 | 0.389 | 0.24 to 0.27; with the flow response on slow speeds 0.20 to 0.21 |
| N2 | A3 superficial: density by the fixed rule | 0.314 (0.269 to 0.339); 0.472 | 0.213 | 0.548 | 0.38 to 0.40; 0.34 to 0.35 |
| N3 | A3 superficial: skeleton (mm/mm2) | 13.8 (11.0 to 15.0); 22.3 | 8.1 | 25.1 | 17.8 to 20.9; 16.2 to 16.7 |
| N4 | A3 superficial: area of the zone by the fixed rule (mm2) | 0.510 (0.367 to 0.597) | 0.888 | 0.292 | 0.26 to 0.30; 0.28 to 0.40 |
| N5 | A3 both complexes: median over V; density; skeleton | 0.335; 0.488; 22.7 | 0.352; 0.504; 22.2 | 0.646; 0.813; 27.9 | 0.44 to 0.46; 0.66 to 0.68; 29 to 31. With the flow response 0.39 to 0.42; 0.57 to 0.62 |
| N6 | A3 deep: density; skeleton | 0.402; 20.3 | 0.235; 11.7 | 0.589; 27.8 | - |
| N7 | T3 superficial: median over V; density; skeleton | 0.262; 0.335; 15.7 | 0.193; 0.227; 9.0 | 0.308; 0.463; 25.3 | 0.21 to 0.23; 0.36 to 0.37; 16.3 to 17.6. Flow response off: 0.30; 0.45; 22.5 |
| N8 | T3 deep: median over V; density; skeleton | 0.287; 0.401; 20.7 | 0.081; 0.019; 1.0 | 0.312; 0.460; 27.1 | 0.23 to 0.29; 0.39 to 0.45; 20.7 to 22.9 |
| N9 | P3 superficial: median over V; density; skeleton | 0.205; 0.283; 12.0 | 0.137; 0.169; 6.4 | 0.364; 0.523; 26.1 | 0.22 to 0.24; 0.31 to 0.34; 13.3 to 14.6 |
| N10 | P3 deep: density; skeleton; area of the zone (mm2) | 0.068; 2.9; 1.33 | 0.017; 0.7; 7.0 | 0.536; 27.7; 0.49 | 0.07 to 0.11; 4.3 to 5.7; 0.67 to 0.91 |
| T-S | fall of vessel density with the signal strength of the scan | 0.4 to 0.5 % per unit of the signal strength index (research file) | none | none | none: **neither prototype, not the chain** |

The 6 mm presets, real medians of the superficial slab, as targets for work package 9 (nothing has run):

| Quantity | A6 (Edmond) | T6 (OCTAGON) | P6 (AROMA) |
|---|---|---|---|
| ridges over V; dimmest tenth | 0.492; 0.361 | 0.512; 0.384 | 0.718; 0.586 |
| beading; grain of wide vessels | 0.164; 0.086 | 0.151; 0.053 | 0.173; 0.107 |
| wide vessels and ridges at half height (um) | 64.9; 30.1 | 78.0; 33.0 | 57.0; 22.7 |
| median over V; density; skeleton | 0.243; 0.291; 8.1 | 0.275; 0.334; 9.4 | 0.455; 0.677; 30.4 |
| line events, rows; columns | 0.34; 0.51 | 1.31; 0.03 | 0.54; 0.00 |

At 6 mm both prototypes draw wide vessels too grainy (0.114 and 0.116 against 0.086 on A6; 0.197 and 0.170
against 0.107 on P6), and P6's real pictures are far fuller than P3's; nothing in this specification
explains the last point yet (risk R5).

### 8.5 Spread and labels

- V1: the nine ratios of 5.3 between 0.67 and 1.5, per preset.
- V2: labels within 0.2 pixel of the picture (6.1). Thin volume: 3.9 px in displaced rows; export: 0.14.
- V3: `visible` against a threshold detector over 20 noise seeds: Dice at least 0.90 in the superficial and
  in the deep slab. Thin volume 0.86 and 0.49; export 0.94 and 0.94.
- V4: each policy label of 6.5 on the eight eyes: pixel fraction within the quartiles of the public labels
  of the training part, length within 15 %, stroke within 0.2 px, the ring of the deep label within 10 px
  at its three percentiles. **Neither prototype**: every fraction of the export prototype is 34 to 65 %
  above the public one, the thin volume has no deep label, the export prototype's is not a ring.
- V5: of the visible pixels that are more than half artery lumen at least 95 % are labelled artery, and
  the same for veins. Thin volume 78 % and 80 %; export 94 % and 82 %.

### 8.6 What neither prototype met, in one list

1. Capillaries against wide vessels and the fullness of a slab at once: ridges, dimmest tenth, median and
   density of every superficial slab at 3 mm lie between the two (I5, I6, N1, N2, N7, N9). The chain is near
   on the ridges of all three devices and on N7 to N10 with slow speeds; N1 to N3 depend on which real set
   and which speeds.
2. Beading of capillaries and grain of wide vessels together (I3, I7): the thin volume has the first, the
   export prototype the second; on Triton both are too smooth. The chain has both on A3 and T3, not on P3.
3. The slab of both complexes together with the single slabs (N5 against N1 to N3). The thin volume has
   N5 and misses the single slabs; the chain has it the other way round. **Open.**
4. The deep slab of Triton and of PLEX Elite by one rule (N8, N10): the thin volume's Triton slab is empty,
   the export prototype's PLEX slab full. The chain has both, with a slab rule per device (D16).
5. Share of black pixels and of saturated pixels of the picture (I10), on every device.
6. Texture of the deep slab on A3: beading and (ridge - gap) / ridge (I17, I18).
7. The mix of bright lines, dark lines and breaks (I13, I14); events along columns in the export
   prototype's randomised pictures.
8. Bench: B2, B4, B5, B7.
9. T-S: loss of capillaries with signal strength.
10. The public label numbers (V4).
11. The panel (8.7).

### 8.7 The blind panel

Scored in `panel.md`: 72 tiles (24 real, 24 of each prototype; two devices, two slabs, three capillary
designs), three AI vision raters. Mean probability of being real: real 90.2, thin volume 6.4, export 4.9;
scored above 50: 72 of 72, 0 of 72, 0 of 72 ratings. By slab (real / thin volume / export): superficial
92.0 / 7.8 / 5.5; deep 88.4 / 5.1 / 4.4. By device and slab: Triton superficial 93.4 / 11.3 / 8.0, Triton
deep 92.2 / 6.1 / 6.2, PLEX superficial 90.5 / 4.2 / 2.9, PLEX deep 84.7 / 4.2 / 2.7. Paired on the same
network, the thin volume is 1.5 points above the export prototype (SD 1.9; 19 of 24 pairs), which rests on
one rater.

What it supports: neither prototype passes for real on any device, slab or design, and the raters see it
at once; the faults they name are, for the picture: a bed too dim or missing (thin volume, 23 of 24 tiles)
or too bright and dense (export, 12), stripe noise (thin volume on PLEX, 12), full-width hairlines (11 and
5), pearls on wide vessels (9 and 6), smooth grey ghosts of trunks in the deep slab (4 and 12); for the
vessels: closed cells (14 and 23), which is the network's. What it does not support: a choice between the
two prototypes (1.5 points on a scale where both stand at 5), any statement about ophthalmologists or
trained graders, about AngioVue (no tile, its real pictures being restricted), or about this chain, which
no panel has seen. A next panel needs tiles of the chain on networks of the capillary specification, the
restricted device shown to raters only if the terms allow it, and a control that separates network from
instrument (a real network cannot be had; so: one network through both the chain and one prototype).

## 9. Tests

Codable invariants. Files: `tests/test_octa_<module>.py`, `tests/test_vnv_octa_measures.py`. Tests that
need real pictures or networks of the capillary model are skipped where those are absent; none downloads
anything. "Synthetic network" is a hand-made pair of tables with a flat `Surfaces` object.

**presets**
- T-P1 Every preset is frozen. `preset()` raises `ValueError` naming the entry for an unknown preset, an
  unknown field, a value of another kind, a tuple of another length.
- T-P2 Every field of every preset has an entry in `EVIDENCE` with a kind in P, D, F, E, A; an F or E entry
  names a data set or an experiment and a statistic; an entry that names ROSE holds the DOI.
- T-P3 A preset holds only str, int, float, bool, None, pairs of numbers and the four records; importing
  `octa` opens no file.
- T-P4 `plateau_gain` is 1.000, 1.427, 1.479, 1.741, 2.005 (+/- 0.002) at `speckle_cv` 0, 0.27, 0.30, 0.45,
  0.60. T-P5 `overlap_b` is 0.32 up to 11.5 um, 0.47 +/- 0.01 at 17.4, 0.63 at 23.0 and above.

**surfaces**
- T-S1 `from_layer_grid` returns the arrays at the grid points and is bilinear between; it refuses a grid
  without one of the six arrays it needs, by name. `flat` returns its constants at every place.
- T-S2 `slab_bounds`: bottom at or below top everywhere; `ZEISS_OPL` = `RPE` - 110; `ZEISS_IPL` = 0.7
  `ZEISS_OPL`; a slab from the ILM begins at `z_ilm`.

**raster**
- T-R1 A straight vessel of radius 2 to 50 um at 0, 30 and 45 degrees: the sum of the largest `cover` over
  the cells is 2 r L within 1 %, whatever its place within a fine pixel.
- T-R2 Under its axis a level vessel at depth z with radius r occupies exactly the cells floor((z - r) / 5)
  to floor((z + r) / 5); a sloped one follows its axis.
- T-R3 Two crossing vessels in one cell give the larger coverage, not the sum. T-R4 `raster.py` imports
  numpy alone.
- T-R5 Thinning: a bar three pixels wide becomes a line one pixel wide; a line one pixel wide is unchanged;
  no 2 x 2 block is set; ends move by at most one pixel.

**scene**
- T-C1 `check_network` refuses each of the seventeen cases of the engineering judge's list (2.1) with a
  message that names the entry, before more than 50 MB is taken.
- T-C2 A field that is not inside `meta["field"]` raises. T-C3 The tables hash the same before and after
  `build_scene`, `acquire` and `labels`.
- T-C4 A vessel at -40 um and one at 400 um are both inside the depth axis; the first is in the
  superficial picture and label.
- T-C5 A slab with a lumen fraction below 0.02 gives a note. T-C6 Unknown columns are ignored; an unknown
  `kind`, `bed` or `role` is refused.
- T-C7 (slow) A 3 mm scene of 90,000 segments stays under 0.8 GB, a 6 mm scene of 370,000 under 2 GB.

**acquire**
- T-A1 The same call gives the same arrays; in a fresh process the same digests of `linear` and of every
  picture that is not a JPEG.
- T-A2 One slab asked alone equals the same slab asked with others. A scene with a deeper depth axis (one
  vessel added far below every slab) gives the same superficial picture. With `motion` 0 instead of 1, every
  line without an event is unchanged.
- T-A3 With and without the scene's cache the arrays are the same; after 30 randomised acquisitions the
  cache holds at most two beam widths and the process has grown by less than 100 MB.
- T-A4 Two seeds: correlation of the background on an empty field below 0.02 in absolute value; of the
  speckle on a wide vessel below 0.05.
- T-A5 `QUIET` gives the display of the clean signal: zero further than three beam sigmas and three
  smoothing sigmas from any lumen.
- T-A6 The law: on the fine grid, without travel of the beam, the axis of a long straight vessel of radius
  r reads o / (B (1 - o) + o) with o = erf(r / (sigma sqrt 2)), within 0.02 (0.84 for 6.5 um, 8.6 um, 0.32);
  the centre of a channel of 64 um reads 1 within 0.01.
- T-A7 B3 of 8.2 through the noise-free chain: 24 and 32 um within 0.05 of the published ratios; 8 and 12
  um reported.
- T-A8 Flow: speed 0 gives no signal, NaN the saturated signal, a red-cell speed of 0.1 mm/s 0.54 +/- 0.01
  of it on A3.
- T-A9 Speckle: over a vessel that fills exactly 8 cells the mean of the projection is `plateau_gain`
  within 1 %; in a single cell the autocorrelation at one A-scan is `speckle_corr` +/- 0.03 along the fast
  axis and 0 +/- 0.03 along the slow one.
- T-A10 A vessel whose lumen reaches two slabs is in both pictures; the record's share of lumen outside
  the slabs asked for is right for a vessel below them.
- T-A11 Tails: a wide vessel above an empty deep slab reads `tail_weight` V in the raw deep picture (mean
  within 5 %) and `removal_residue` times that after removal; `replica` marks it; a deep capillary under it
  is kept where its flow is above the residue of the tail and removed, and marked, where below.
- T-A12 Noise on an empty field: mean, SD and share of zeros of each slab equal those of the law for the K
  of the place, within 3 %; the noise of `all` is nowhere below that of `superficial` or `deep`; with
  `signal` -0.1 the mean is 1 - 0.2164 of the nominal within 2 %.
- T-A13 Motion with a fixed plan: the rows that differ from the picture without motion are those of the
  event; a bright line of strength s raises a pixel of value L by s tau (V - L) on average; a displaced row
  shows a vessel shifted by the planted offset within a quarter pixel. On a preset with two volumes, events
  along columns occur at the rate of the preset (200 seeds, within three standard errors) and a line shows
  at half strength.
- T-A14 Display: monotone in the linear value; at most `levels` grey values; none above `ceiling` before
  the JPEG step; `export_pixels` gives the shape of pictures and labels; the gain of a slab scales
  `linear`.
- T-A15 A blink band is zero in volume 0. T-A16 Reflectance: a tilt lowers the noise on one side by the
  factor g; flow is zero where Lr <= -1; on PLEX Elite `signal` -0.2 leaves a wide vessel's brightness
  within 1 % while a floater dims it.
- T-A17 (slow, as a warning) A 3 mm scene of 90,000 segments is built in 30 s and acquired in 10 s on one
  core.
- T-A18 (first checkpoint; needs the measuring judge's cached networks, else skipped) With flat surfaces
  at the judge's depths (slab cut at 102 um), `speckle_cv` 0.45, the flow response off and
  `Acquisition(background=0, tails=0, motion=0)`, the superficial picture of `angiovue_3mm` on the three
  designs' networks has capillary ridges at 0.50 to 0.54 V, beading 0.15 to 0.17, grain of wide vessels 0.10
  to 0.12, and a median of 0.21 to 0.28 V: the table of 3.7, whose runs had a weak noise in place of none.

**randomise**
- T-D1 The same seed gives the same settings; the generator is in the same state after `draw` whatever
  `amount`, `population` and `only` are.
- T-D2 For 200 seeds every artifact present at `amount` 0.5 is present at 1, and every one present for
  "healthy" is present for "clinic". T-D3 `amount` 0 gives the nominal settings with `motion` 0; outside 0
  to 1, and an unknown name in `only`, raise.
- T-D4 Over 2,000 seeds the rates of defocus, tilt, floaters and blinks are those of the table within
  three standard errors.

**labels**
- T-L1 Registration (6.1) with 20 planted events of 30 um, on a preset with one volume and on one with
  two: every label within 0.2 px of the noise-free picture, in displaced B-scans and in the others.
- T-L2 `lumen_<slab>` is the block mean of the occupancy of the slab; a wide vessel whose axis lies below
  the superficial slab and whose lumen reaches it has a lumen label on at least 99 % of the pixels where
  the noise-free superficial picture is above 0.6 V.
- T-L3 V3 of 8.5. T-L4 V5 of 8.5.
- T-L5 Centre lines are one pixel wide, connected along a vessel, and their length is within 8 % of the
  true length for straight and curved synthetic vessels.
- T-L6 On a synthetic ring `zone_<slab>` is the inside of the ring less its lumen, within one pixel;
  `zone_outline` is the inside of the polygon.
- T-L7 The picture rows that differ between a shot with motion and the same shot without are exactly
  those that `bright_lines`, `dark_lines`, `blink` or `displacement_um` mark.
- T-L8 Every array has an entry in `LABELS` with its dtype, and every entry an array.
- T-L9 A segment with speed 0 is absent from the noise-free picture and present in `lumen_*` and
  `no_flow`.
- T-L10 (needs networks) V4 of 8.5; the share of `policy_thin` that lies inside `policy_thick` is 0.4 to
  0.6.

**dataset**
- T-DS1 A run on two synthetic networks through `--networks`, one preset, two scans, writes the tree of
  section 7 with equal stems and equal picture sizes; a second call writes nothing; a run into a fresh
  directory gives the same bytes (preset without JPEG).
- T-DS2 Each harness folder has `meta.json` with the six keys and allowed values, pictures and labels of
  one size, labels of 0 and 255, and only the label folders of its row of the table.
- T-DS3 With an empty data directory and no network the run succeeds: no real picture is read.
- T-DS4 `tests/test_packaging.py`: the three entry points exist and every import is a declared
  requirement.

**measures**
- T-M1 The 74 checks of the judge's `test_measures.py`. T-M2 The line detector finds every planted bright
  line of a share of 0.4, and 8 of 10 breaks of 2 px.
- T-M3 No function of `octa_measures` takes anything but a picture, a pixel size and a mask: real and
  rendered pictures cannot be read by different definitions.
- T-M4 No picture file of a real data set is in the repository (the tree is searched for files with the
  digests of the cached sets, where the cache exists).

## 10. Work packages

In an order that can be built. "After" names what has to exist; packages without a common "after" can be
built at the same time. Networks: until the capillary model is in the package, the designs' networks as
the measuring judge cached them (`judging_instrument/work/nets`, bed-coded depths) with flat surfaces, read
through `--networks`.

| # | Package | Files | Input | Output | Tests | After |
|---|---|---|---|---|---|---|
| 0 | Measures | `vnv/octa_measures.py`, `tests/test_vnv_octa_measures.py` | the judge's `measures.py`, `measure_run.py`, `insitu.py`, `bench.py`, `test_measures.py` (copied, same definitions); 8.1 | the functions of 8.1, the tolerance rule, phantoms | T-M1 to T-M4 | - |
| 1 | Presets and surfaces | `octa/presets.py`, `octa/surfaces.py`, tests | the tables of sections 3 and 4; 2.2 | six presets with `EVIDENCE`; `Surfaces`, `slab_bounds` | T-P1 to T-P5, T-S1, T-S2 | - |
| 2 | Raster | `octa/raster.py`, tests | 3.2, 6.3; `spec_work/scripts/e3_core_chain.py` (`occupancy`) as the reference | occupancy by cell, coverage by kind and bed, lines, strokes, thinning | T-R1 to T-R5 | - |
| 3 | Randomiser | `octa/randomise.py`, tests | 5.1, 5.3 | `Acquisition`, `QUIET`, `draw` | T-D1 to T-D4 | 1 |
| 4 | Scene | `octa/scene.py`, tests | 2.1, 3.1, 3.3 | `check_network`, `build_scene`, counts and notes | T-C1 to T-C7 | 1, 2 |
| 5 | Core of the acquisition | `octa/acquire.py`, tests | 3.4, 3.6 without offsets, 3.7, merging and smoothing of 3.8, 3.11, 3.12 | `acquire`, `Shot`; the first checkpoint: E3 again, by package code | T-A1 to T-A10, T-A14, T-A17, T-A18 | 4 |
| 6 | Noise, tails, removal, reflectance | `octa/acquire.py` | 3.8, 3.9, 5.2 | the full composition; `shot.raw` | T-A11, T-A12, T-A16 | 5 |
| 7 | Motion | `octa/acquire.py` | 3.5, 3.6 with offsets, 3.10 | events, displaced sampling, lines, blinks | T-A13, T-A15, T-A3 | 5 |
| 8 | Labels | `octa/labels.py`, tests | section 6 | `labels`, `LABELS`; policy rules with start values | T-L1 to T-L9 | 5; T-L1 and T-L7 need 7 |
| 9 | Fit of the presets and of the label rules | `vnv/octa_fit.py`, command `vnv_octa_fit` | 4.3; real sets in the cache; fit eyes | fitted presets with `EVIDENCE`, fit reports; first A3, T3, P3, then the 6 mm presets; the numbers of 6.5 on the training parts | T-L10; the tables of 8.3 as the result | 0, 6, 7, 8 |
| 10 | Data set command | `octa/dataset.py`, `setup.py`, tests | section 7 | `octa_dataset`, the tree, the harness folders | T-DS1 to T-DS4 | 3, 8 |
| 11 | Report and validation | `vnv/octa_report.py`, command `vnv_octa_report`, `docs/validation.md`, `docs/model.md`, `CLAUDE.md`, `README.rst` | section 8; eight eyes of the capillary model; real sets | the tables of section 8 real against rendered; the spread V1; a blind panel; the harness in its development mode on the three sets | - | 9, 10, the capillary model |

At once: 0, 1, 2. Then 3 and 4. Then 5, the checkpoint: if E3's table is not reproduced, nothing after it
is started. Then 6, 7 and 8 side by side (6 and 7 both edit `acquire.py`: one person, or two with the
composition of 3.9 and the plan of 3.5 as separate functions). 9 and 10 side by side. 11 last.

What the packages depend on from outside: package 9 on the real sets being in the cache directory (ROSE-1
on request from its authors, the others public); packages 9 and 11 on networks of the capillary
specification with the layer file of its version 2 (the cached design networks have no such file); package
11 on the harness, which lives outside the package.

Fallbacks, decided now so that a failing step does not stop the build: if the noise by zones (3.9) cannot
be fitted to the zone statistics of step 4, the export prototype's form is taken instead (one field per
slab of the software, with its fitted numbers), at the price of slabs that do not share their noise; if the
ceiling or the local background fail on more real pictures, the display falls back to the export
prototype's per-device white and black.

## 11. Open risks, and questions for the owner

### Risks

- R1. **The chain as a whole has not run.** E3 and E6 are its core (occupancy, law, speckle, projection,
  smoothing, a simple display) with a plain noise, on three networks of the designs with bed-coded depths
  and two noise seeds. The noise by zones, the tails with their grain, removal, motion, the labels, the
  randomiser and every 6 mm preset are untested in this chain. The checkpoint of package 5 and the
  fallbacks of section 10 are the answer.
- R2. **Slabs are a third too full once speeds are right.** The fits of E3 and E6 that look best use the
  flow response on speeds four to seven times below the published ones. With speeds at the published
  level: A3 superficial skeleton 17.8 to 20.9 mm/mm2 against 13.8 (ROSE-1) and 22.3 (Edinburgh regions), T3
  22.5 against 15.7. The slab of both complexes is too full in every variant (N5). The red-cell column
  (`scatter_inset_um` 0.9) brings density and skeleton of both to ROSE-1 (0.294 and 13.7; 0.507 and 25.2)
  and leaves the ridges too dim (0.452 against 0.556 V). The instrument must not be fitted on these
  numbers (4.3); the cure may be the network's.
- R3. **The real target is a range.** Two real AngioVue 3 mm sets differ by 1.6 in skeleton length, and
  ROSE-1 is not a healthy young sample. "Near ROSE-1" is not "right" (question 1).
- R4. **The Triton slab rule goes against a published number** (D16, question 2). If the published offsets
  are what OCTAGON's device used, the fault is elsewhere: in the depth of the intermediate bed, or in a
  deep bed that is too sparse.
- R5. **PLEX Elite is the least supported device.** Its noise, row offsets and tails are untested here;
  its wide vessels are too grainy at the common speckle; its 6 mm pictures are far fuller and brighter
  than its 3 mm pictures (median 0.455 against 0.205 V, density 0.68 against 0.28) for no reason this
  specification gives; its slab rule hangs on `z_rpe`, whose place in the layer model is assumed.
- R6. **The speckle is a model of an effect.** That the largest of several fluctuating cells sets a
  capillary against a wide vessel fits brightness, beading and grain on three devices with one constant.
  An axial point-spread function, a threshold of the device on weak decorrelation, or the granularity of
  red cells could give the same statistics. The cell of 5 um is part of the calibration. A device that
  projects the mean would be a test; none is among the presets.
- R7. **Bench targets B2, B4, B5 and B7 are not met** and nothing here mends them.
- R8. **A scan of low signal does not lose capillaries** (T-S).
- R9. **Motion.** Shares and rates are start values; a held offset leaves two breaks where a real picture
  may show one; lines of part of the width are left out; the panel's objection to hairlines may stand.
- R10. **Fields away from the fovea** are untested: on a disc field the nerve fibre layer is up to 440 um
  thick (more than 100 cells, 0.4 to 0.7 GB of occupancy), devices cut their slabs differently on the
  nerve head, and 18 to 38 % of the kept vessel length of a temporal field has its lower wall at the limit
  of the inner retina (capillary specification, 3.4).
- R11. **Labels.** The visible rule compares a signal without speckle with the noise; the policy rules
  are new; lengths and strokes of the public labels have not been measured on the training parts alone.
- R12. **The panel.** Both prototypes stand at 5 % against 90 %. Closed cells, named on 14 and 23 of 24
  tiles, are the network's and no instrument cures them. This chain has not been before a panel.
- R13. [Left out of this copy: a passage written for the owner of the project.]
- R14. **Cost at 6 mm** is an estimate (3.14); the loop over 370,000 segments may have to be vectorised.
- R15. **JPEG bytes** depend on the library; tests compare before that step.
- R16. **A straight display curve is assumed.** If a device bends it, the lumen that a real ridge
  brightness stands for shifts with it; nothing in the pictures settles this (measuring judge).
- R17. **The capillary specification changed while this was written.** Section 12 is against its version 2.
  Its flow targets (F3 to F5) are shown in a rig, not in a prototype, and never through an instrument.

### Questions that only the owner can answer

1. **Which real pictures define a healthy slab?** ROSE-1 (13.8 mm/mm2 of skeleton, restricted, not a healthy
   young sample) or the Edinburgh regions (22.3)? It decides whether the pair is too full.
2. **Triton slabs.** By OCTAGON's pictures the intermediate bed is in the deep slab, against the published
   offsets (cut 15.6 um below IPL/INL), which put it in the superficial slab. This specification follows the
   pictures. Is that acceptable, and which slabs and labels should the data set carry: device slabs, beds,
   or both? (The capillary specification asks the same from its side: its question 4.)
3. **What scatters: the lumen or the red-cell column?** Default: the lumen as the network gives it. With
   the column the slabs have ROSE-1's density and dimmer capillaries (R2). It is tied to the capillary
   specification's question 5 (which lumen) and question 2 (whether the instrument should be given solved
   speeds as they are; this specification takes them as they are).
4. **Which devices first?** `angiovue_3mm` has the pixel of all four tests of the harness. Are Triton and
   PLEX Elite, and the 6 mm fields, needed for the first data set?
5. **The next panel:** human graders or AI raters again?
6. **Licences.** [Left out of this copy: a passage written for the owner of the project.]
7. **Is a volume wanted?** The cells exist; an exported volume would need an axial point-spread function
   and reflectances that nobody has measured for this model.
8. **Training data: which population and how much artifact?** The default is `population="healthy"`,
   `amount=1`.
9. **The ROSE-1 deep label** marks a ring round the zone and nothing else. Should the data set imitate it
   (`policy_deep`, needed to score on that test) or carry only what is visible?

## 12. What the instrument requires of the network and of the layer model

Each requirement, and whether `capillaries_spec.md` (version 2, 06:52) meets it. "Met" means that the
specification says it; nothing of that specification is built yet.

| # | Requirement | State |
|---|---|---|
| Q1 | Four objects in exchange format version 1: nodes (`x`, `y`, `depth`), segments (`a`, `b`, `radius`, `kind`, `bed`, `role`, `speed`, `strand`, `tree_segment`), meta, layer grid; `interchange.load` and `capillaries.network` return them | **Met** (1.1, 1.3) |
| Q2 | Units: mm for places, depths and radii, mm/s for speeds; finite values; `interchange.validate` refuses others | **Met** (1.3); the instrument checks again (2.1) |
| Q3 | The network complete to 0.1 mm beyond the field on every side, the same in every field of the eye | **Met**: margin 0.4 mm, "complete and the same in every field" |
| Q4 | Straight pieces of at most 15 um | **Met**: 12 um for drawn vessels, 10 um for the others |
| Q5 | `radius` is the lumen, one meaning for every vessel | **Met** as a format. Which lumen is right for pictures (6.5 um chosen for the speed of red cells; histology 6.9 to 8.3) is its question 5 and this specification's question 3 |
| Q6 | `depth` of the centre of the lumen below the ILM of the layer model, with everything that moves a vessel in depth already in it; negative values allowed and said | **Met** (1.3; version 1 said it only in 3.4) |
| Q7 | A lumen never left without a slab: an inner surface over vessels that rise above the layer model | **Met**: `z_ilm` (new in version 2; a minimal shape, assumed, that nobody has rendered) |
| Q8 | The surfaces `z_ipl_inl`, `z_inl_opl`, `z_opl_onl` on a grid over field and margin | **Met** (20 um grid) |
| Q9 | The surface that a device fits to the pigment epithelium, apart from Bruch's membrane, for the Zeiss rule | **Met** in form: `z_rpe` and `z_bm` (version 1 had Bruch's membrane under the name `z_rpe`). Its place, 20 to 22 um above Bruch's membrane (a quarter of the distance from the external limiting membrane), is assumed (its question 4): with it the deep bed lies wholly in the Zeiss deep slab, without it the rule cuts through the bed |
| Q10 | The beds where each device's slab rule expects them, with a target | **Met** for the deep bed (its target K1, at least 0.95 in the deep slab of each rule; rig 0.999 to 1). **Not met** for the Triton as this specification cuts it: K1 lists the published Topcon rule, which this specification does not use (D16); with AngioVue's cut the deep bed is in the deep slab as well. No target says where the intermediate bed lies, and E6 shows that this decides the Triton and PLEX pictures |
| Q11 | `speed` on every piece, as the mean over the lumen, NaN where not solved, 0 only where there is no flow | **Met** (1.3) |
| Q12 | The thickness of the cell-free layer under a fixed key of the JSON | **Not met as written**: the rule and a parameter `cell_free_layer` (0.9 um) are named, the key is not. The instrument reads `meta["flow"]["cell_free_layer_um"]` and, where it is absent, takes 0.9 um and says so in `scene.notes` |
| Q13 | Red-cell speeds at the published level, and few capillaries nearly at rest: the flow response dims what is slow, and a network that is slow all over is dimmed all over (the designs' prototypes: 0.54 to 0.99 mm/s; four to seven times too slow by the measuring judge's reading) | **Specified, not shown**: targets F3 (1.0 to 1.6 mm/s), F4 (SD over mean at most 0.90 or 0.95) and F5 (at most 6 % of the length below a tenth of the mean); in the rig F4 is 0.86 to 0.92 and F5 5.7 to 7.2 %, on single beds with ideal ties; no prototype meets them, and none was looked at through an instrument |
| Q14 | `kind` and `bed` defined by what a vessel is, not by its lumen | **Met** (by `role`) |
| Q15 | A way to tell kept vessels from pathway vessels and from capillaries, for the large-vessel labels | **Met**: `role` 0, 1, 2 to 12. Whether large-vessel labels may leave out pathway vessels is its question 1 |
| Q16 | A name for a whole vessel, stable between fields, for labels that keep or drop a vessel whole | **Met** for roles 2 to 12 (`strand`); for roles 0 and 1 `strand` is -1 and the instrument uses `tree_segment` |
| Q17 | The avascular zone as a closed polygon whenever a field holds a piece of the terminal ring | **Met** (2.4, item 5; version 1 gave an open chain when a field cut the ring) |
| Q18 | Field centre, side and margin, landmarks (fovea) and traits in the JSON | **Met** |
| Q19 | Fields on the disc and in the periphery without steps in depth | **Met** as specified (the step of 118 to 151 um at the edge of the disc of version 1 is gone); untested through an instrument (R10) |
| Q20 | No reflectance of layers | **Not required** any more (D15); the layer model need not give one |
| Q21 | Networks that exist: packages 9 and 11 need eyes of the specification, with fit eyes kept apart from the eyes of reports and panels | **Not met yet**: nothing of the capillary specification is built; until then the instrument is built and checked on the designs' networks |

In the other direction, version 2 of the capillary specification asks three things of the instrument (its
1.3), and risk 24 there says that the instrument prototype cannot read what it writes. All three are in
this specification: the boundaries are read from the layer file (2.2), the depth axis takes its ends from
it (3.1), and a slab from the ILM begins at `z_ilm` (3.7).
