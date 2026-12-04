## 1. What is built

### 1.1 Modules and public functions

All under `src/vivarium_eye_vessels/octa/`; a name that begins with `vnv/` is under
`src/vivarium_eye_vessels/vnv/`. Type hints on everything, black at 94. Dependencies, all of them declared
requirements of the package already (`setup.py`): numpy, scipy, pandas with pyarrow, Pillow (PNG and JPEG
files only; no drawing with it), scikit-image (`skeletonize`: thinning of line labels, and the measures).

| Module | Holds |
|---|---|
| `presets.py` | `Preset` and its parts, the six presets, the evidence of every number, `preset()`, `overlap_b`, `looks_gain`, `plateau_gain` |
| `surfaces.py` | the surfaces of an eye as the instrument reads them; slab bounds |
| `raster.py` | occupancy and looks of the cells, strokes and lines on the fine grid (numpy only) |
| `scene.py` | `Scene`, `build_scene`, `check_network`, `legacy_network` |
| `acquire.py` | `Acquisition`, `Shot`, `acquire`: the chain of section 3 |
| `randomise.py` | `draw`: the settings of one acquisition for training data |
| `labels.py` | `labels`, `LABELS` (the data dictionary of section 6), `POLICY_EVIDENCE` |
| `dataset.py` | `write_dataset`, `finish_dataset`, the data dictionary of a data set and its check, the command `octa_dataset` |
| `vnv/octa_measures.py` | the targets of section 8 as functions of a picture (a port of the measuring judge's `measures.py` with its self-tests) |
| `vnv/octa_report.py` | the command `vnv_octa_report`: targets, bench and spread, real against rendered |
| `vnv/octa_fit.py` | the fits of section 4; reads real exports from the cache directory, refuses the test parts of the harness (4.3), and is skipped where the sets are absent |

Public names; everything else is private to its module:

```
# presets.py
@dataclass(frozen=True)
class SlabRule:
    top: tuple[str, float]          # surface name, offset in um (positive is deeper)
    bottom: tuple[str, float]
    removal: bool                   # the device removes projections from this slab
    gain: float                     # factor on the in situ flow of this slab; not on its noise or tails (3.9)

@dataclass(frozen=True)
class Noise:                        # static noise of one depth zone (3.9); levels in units of V
    top: tuple[str, float]          # surface name, offset in um
    bottom: tuple[str, float]
    family: str                     # "laplace" or "normal"
    scale: float
    offset: float
    cells_min: float                # K where the zone has no thickness
    cells_per_um: float             # growth of K with the thickness of the zone
    corr_fast_px: float             # along a picture row (along a B-scan of volume 0)
    corr_slow_px: float             # along a picture column (across the B-scans of volume 0)

@dataclass(frozen=True)
class Motion:                       # residual motion (3.5, 3.10)
    event_rate: float               # mean number of events per volume
    strip_rate: tuple[float, float] # mean number of strips of the merged picture: along rows, along columns
    bright_share: float             # share of the events that begin with a bright line
    dark_share: float               # share that begin with a dark line; the rest have no line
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
    white: float                    # the level shown at grey 255; not read where white_percentile is set
    white_percentile: float | None  # a white per picture: this percentile of the superficial picture ...
    white_grey: int                 # ... is shown at this grey level
    gamma: float
    levels: int
    jpeg_quality: int | None
    local_background: tuple[float, float]   # amount, sigma in um; (0, 0) = none
    row_offset_removal: float

@dataclass(frozen=True)
class Preset: ...                   # the fields of section 4.1

PRESETS: dict[str, Preset]          # angiovue_3mm, angiovue_6mm_hd, triton_3mm, triton_6mm, plex_3mm, plex_6mm
EVIDENCE: dict[str, dict[str, str]] # preset name -> field name -> kind (P, D, F, A, E), source, data set
def preset(name: str, **changes: Any) -> Preset
def overlap_b(pitch_um: float) -> float                     # Su 2016, Table 2, against the sampling step (3.4)
def looks_gain(speckle_cv: float, looks: float) -> float    # expected largest of `looks` looks (3.7)
def plateau_gain(preset: Preset, speckle: float = 1.0) -> float   # looks_gain(speckle_cv x speckle, looks_max): the unit V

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
def legacy_network(nodes: pd.DataFrame, segments: pd.DataFrame, meta: dict[str, Any],
                   depths_um: dict[str, float] | None = None,
                   layer_grid: dict[str, np.ndarray] | None = None
                   ) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any], Surfaces]   # 2.3
def build_scene(nodes: pd.DataFrame, segments: pd.DataFrame, meta: dict[str, Any], surfaces: Surfaces,
                preset: Preset, centre: tuple[float, float] | None = None) -> Scene

# acquire.py
@dataclass(frozen=True)
class Acquisition: ...              # the settings of one scan (section 5.1); Acquisition() is the nominal scan
QUIET: Acquisition                  # no noise, speckle, motion, tails or processing
@dataclass(frozen=True)
class Shot:
    images: dict[str, np.ndarray]   # slab -> uint8 picture on the export grid
    linear: dict[str, np.ndarray]   # slab -> float32 on the export grid, in units of V, before the display curve
    clean: dict[str, np.ndarray]    # slab -> float32 on the export grid: the noise-free signal C_S of 3.7
                                    # (1 = free flow), in the acquired geometry, merged and smoothed as the picture
    raw: dict[str, np.ndarray]      # slab with removal -> the same slab before removal, uint8
    record: dict[str, Any]          # settings, events, displacement of every B-scan of every volume,
                                    # the reflectance map, counts (section 3.12)
def acquire(scene: Scene, seed: int, acquisition: Acquisition | None = None,
            slabs: Sequence[str] | None = None) -> Shot

# randomise.py
def draw(preset: Preset, seed: int, amount: float = 1.0, population: str = "healthy",
         only: Sequence[str] | None = None) -> Acquisition

# labels.py
LABELS: dict[str, dict[str, str]]           # name -> dtype, unit, definition, slabs
POLICY_EVIDENCE: dict[str, dict[str, str]]  # fitted number of a policy rule -> value, data set, citation, count, tag
def labels(scene: Scene, shot: Shot, slabs: Sequence[str] | None = None, fine: bool = False,
           policies: bool = True) -> dict[str, np.ndarray]

# dataset.py
FORMAT_VERSION: int                         # 1: file names, columns, units, pixel values of a data set (section 7)
TABLES: dict[str, ...]                      # scans.parquet and eyes.parquet: column, type, unit, meaning
PICTURES: dict[str, ...]                    # every kind of picture file: folder, type, what a value means
def other_files(...) -> dict[str, str]      # every other file of a data set, by pattern, with one line each
def check_dictionary(out: Path) -> None     # raises if the tree and the dictionary do not describe each other
def write_dataset(out: Path, eyes: Sequence[int], presets: Sequence[str],
                  fields: Sequence[str | tuple[float, float]],   # "fovea", "disc", "temporal" or (x, y) in mm
                  scans_per_scene: int = 1, amount: float = 1.0, population: str = "healthy",
                  seed: int = 0, slabs: Sequence[str] | None = None,       # None: every slab of each preset
                  networks: Path | None = None, legacy_networks: bool = False, keep_networks: bool = False,
                  harness: bool = True, fine_labels: bool = False, png_labels: bool = False,
                  fixation: bool = True, mirror: bool = True, eye_digits: int | None = None,
                  params: dict[str, Any] | None = None, finish: bool = True) -> None
def finish_dataset(out: Path) -> None       # the closing step: tables, harness folders, README, check
```

`preset(name, **changes)` returns the named preset with the given fields replaced and raises `ValueError`
for a name that `PRESETS` does not have, for a field that `Preset` does not have, for a value of another
kind than the default, and for a tuple of another length, as `plexus.parameters` does. `Acquisition` is a
frozen dataclass, so a misspelt setting cannot pass (in the export prototype it passes without a word).

### 1.2 Scene, acquisition, preset

A **preset** is numbers and names only (section 4): the scan pattern, the constants of the law, speckle and
looks, noise, tails and removal, motion rates, the slab rules, the display. It holds no array and reads no
file.

A **scene** is built once for a network, its surfaces, a preset and a field centre, and is never changed:

- the grids: the A-scan grid (`a_scans` x `b_scans` over `field_mm`), the fine grid (four fine pixels per
  A-scan in each axis and a margin of 8 A-scans on every side), the depth axis (cells of 5 um from
  `z_top` to `z_bottom`, 3.1);
- per cell, on the fine grid and as uint8: the occupancy, the moving occupancy and the looks (3.2);
- per slab of the preset the top and bottom on the A-scan grid, and per noise zone its thickness (3.9);
- the tables of the segments in the field with their flow weights, read only;
- what the labels need of the network (section 6), made on first use;
- counts: segments in the field, segments outside the depth axis (always 0, see 3.1), segments without a
  speed, segments with speed 0, and per slab the lumen area fraction, with a warning in `scene.notes` when a
  slab holds less than 0.02 (both prototypes render a nearly empty Zeiss deep slab without a word).

A scene may keep two things per fast axis and beam width, for at most two beam widths, the older one
dropped: (a) the cells of the undisplaced scan at the A-scans (signal, lumen share and looks: S, O and Phi
of 3.6), and (b) per slab the two fine maps that the labels need (6.4: the largest noise-free signal that
is seen in the slab, and the looks that are seen in it), and for a slab that does not begin at the ILM the
same two maps of the cells above its top (in every preset of this text those are the maps of its
superficial slab, which ends where the deep slab begins). A displaced B-scan reads (b) shifted by its
offset, so `labels` does not repeat the beam step. Nothing else is cached, and no result may depend on
whether a cache was used (tested). The nominal beam is always one of the two. Sizes of (a) and (b)
together for one beam width, as float32: 0.18 GB (A3), 0.34 GB (A6), 0.11 GB (T6), 0.30 GB (P6). Nothing
is written beside the code.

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
3. **A seed is a whole number from 0 up**, checked as `retina.dataset` checks it: what `operator.index`
   accepts and is not a `bool`, of any size. `acquire`, `draw` and `write_dataset` raise `ValueError` for a
   negative seed and for anything else (1.5; also 3.0: a float cannot say which whole number was meant
   from 2^53 on). 2^64 + 5 is accepted and is a seed of its own, not the seed 5 (`SeedSequence` takes the
   whole number).
4. Every random field has a generator of its own, `numpy.random.default_rng(numpy.random.SeedSequence([seed,
   STREAMS[name], volume, index]))`, where `STREAMS` is a table of stream numbers in `acquire.py` that are
   never reused and `index` is the absolute number of the depth cell plus 1000 (cell 0 begins at the ILM of
   the layer model; the sum is never negative) or 0. Streams: `plan`, `strips`, `speckle`, `tail`, `noise`
   (index: the number of the zone), `texture`, `floaters`, `randomise`. No stream is named by a hash of
   text (the export prototype sums character codes), and no field is drawn for "the volume as a whole":
   the speckle of cell k does not depend on how many cells the scene has (in the thin volume a taller
   volume gives another picture for the same seed).
5. A seed fixes: the motion plan of every volume and the strips, the speckle of every cell, the noise of
   every zone, the texture of motion lines, the places of shadows. Switching one of them off, or asking for
   fewer slabs, leaves the others as they were. One slab alone gives the picture it gives together with
   the others; on a device with a white per picture (3.11) the superficial slab is then computed for the
   white and not returned.
6. Different seeds are independent: correlation of the background of two seeds below 0.02 in absolute value
   on a field without vessels, of the speckle on wide vessels below 0.08 (T-A4).
7. `randomise.draw(preset, seed, amount, population, only)` draws every number it could need, in a fixed
   order, before it uses any; so a seed means the same scan at every `amount` and for both populations, only
   weaker or with fewer of its events (tested; the export prototype promises this and fails it for 32 and 39
   of 200 seeds).
8. Neither `numpy.random`'s global generator nor the engine's is read or advanced.
