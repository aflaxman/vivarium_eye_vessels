## 1. What is built

### 1.1 Modules and public functions

All under `src/vivarium_eye_vessels/octa/`; a name that begins with `vnv/` is under
`src/vivarium_eye_vessels/vnv/`. Type hints on everything, black at 94. Dependencies, all of them declared
requirements of the package already (`setup.py`): numpy, scipy, pandas with pyarrow, Pillow (PNG and JPEG
files only; no drawing with it), scikit-image (`skeletonize`: thinning of line labels, and the measures).
"Built" means: in the branch `wip/octa-instrument` at f929a9f, with tests (9.2). Where this section and
version 2 differ in a name of a built module, this section is the built code (D25).

| Module | Holds | State |
|---|---|---|
| `presets.py` | `Preset` and its parts, the six presets, the evidence of every number, `preset()`, `overlap_b`, `looks_gain`, `plateau_gain` | built; amended by package C (the forms of 3.15) |
| `surfaces.py` | the surfaces of an eye as the instrument reads them; slab bounds | built |
| `raster.py` | occupancy and looks of the cells, coverage, lines and strokes on a grid (numpy only) | built; C adds the rule of the looks |
| `scene.py` | `Scene`, `Grid`, `build_scene`, `check_network`, `legacy_network`, `flow_weight`, `border_um` | built; C amends how a role is found |
| `randomise.py` | `Acquisition`, `QUIET`, `draw`, the streams of random numbers of the whole instrument | built |
| `acquire.py` | `Shot`, `acquire` and the steps of the chain from the beam to the export (3.4, 3.6, 3.7, the merge of 3.8, 3.11, 3.12) | built as the core; C, 6 and 7 amend it |
| `compose.py` | reflectance, static noise, tails, composition and removal (3.8, 3.9, 5.2) | package 6 |
| `motion.py` | the scan plan, strips, displacements, bright and dark lines, blinks (3.5, 3.10) | package 7 |
| `labels.py` | `labels`, `LABELS`, `Policy`, `POLICIES`, `POLICY_EVIDENCE` (section 6) | package 8 |
| `dataset.py` | `write_dataset`, `finish_dataset`, the data dictionary of a data set and its check, the command `octa_dataset` | package 10 |
| `vnv/octa_measures.py` | the targets of section 8 as functions of a picture (a port of the measuring judge's `measures.py` with its self-tests), the bench, the rule of "near" | built |
| `vnv/octa_graders.py` | the rules of the picture alone: what graders of the public sets mark, as measuring instruments (6.8), and the calibration of 6.7 | package 9 |
| `vnv/octa_continuity.py` | the measures at equal length of line (8.8) | package 11 |
| `vnv/octa_fit.py` | the fits of section 4; reads real exports from the cache directory, refuses the test parts of the harness and the check parts of a fit that is not frozen (4.3), and is skipped where the sets are absent | package 9 |
| `vnv/octa_report.py` | the command `vnv_octa_report`: targets, bench and spread, real against rendered | package 11 |

Public names. The built modules have more than version 2 listed, because every step of the chain is a
function that another can take the place of; `PUBLIC` in `tests/test_octa_package.py` pins them (a name
more or less is a decision that is made there). What a later package adds is marked with its key.

```
# presets.py (built; the lines marked C are package C's)
@dataclass(frozen=True)
class SlabRule:
    top: tuple[str, float]          # surface name, offset in um (positive is deeper)
    bottom: tuple[str, float]
    removal: bool                   # the device removes projections from this slab
    gain: float                     # factor on the in situ flow of this slab; not on its noise or tails (3.9)

@dataclass(frozen=True)
class Noise:                        # static noise of one depth zone (3.9); levels in units of V
    top: tuple[str, float]
    bottom: tuple[str, float]
    family: str                     # "laplace" or "normal"
    scale: float
    offset: float
    cells_min: float                # K where the zone has no thickness
    cells_per_um: float             # growth of K with the thickness of the zone
    corr_fast_px: float             # along a picture row (along a B-scan of volume 0)
    corr_slow_px: float             # along a picture column (across the B-scans of volume 0)
    scale_per_um: float = 0.0       # C: growth of the scale with the thickness of the zone (3.9); 0: none

@dataclass(frozen=True)
class Motion: ...                   # as version 2: event_rate, strip_rate, bright_share, dark_share,
                                    # bright_strength, dark_gain, offset_um, hold_lines, raise_share,
                                    # raise_mean, blink_lines (3.5, 3.10)
@dataclass(frozen=True)
class Display: ...                  # as version 2: black, white, white_percentile, white_grey, gamma, levels,
                                    # jpeg_quality, local_background, row_offset_removal (3.11)
@dataclass(frozen=True)
class Preset: ...                   # the fields of section 4.1; every record checks itself when it is made

PRESETS: dict[str, Preset]          # angiovue_3mm, angiovue_6mm_hd, triton_3mm, triton_6mm, plex_3mm, plex_6mm
EVIDENCE: dict[str, dict[str, str]] # preset name -> place -> "<kind>: ..." (P, D, F, E, A; source, data set,
                                    # statistic); a place is a field or the way to a number inside one:
                                    # "display.white", "motion.event_rate", "noise.0.scale", "slabs.deep.gain"
def preset(name: str | None = None, /, **changes: Any) -> Preset
def overlap_b(pitch_um: float) -> float                     # Su 2016, Table 2, against the sampling step (3.4)
def looks_gain(speckle_cv: float, looks: float,
               law: str = "lognormal", pairs: int = 1) -> float     # C: law and pairs (3.7)
def plateau_gain(preset: Preset, speckle: float = 1.0) -> float     # the unit V of an acquisition (3.7)
LOOK_LAWS: tuple[str, ...]          # C: ("lognormal", "weibull")
LOOKS_RULES: tuple[str, ...]        # C: ("plus_one", "at_least_one")

# surfaces.py (built)
SURFACES: tuple[str, ...]           # "ILM", "NFL_GCL", "GCL_IPL", "IPL_INL", "INL_OPL", "OPL_ONL", "HFL_ONL",
                                    # "ELM", "EZ", "RPE", "BM", and the derived "ZEISS_OPL", "ZEISS_IPL"
class Surfaces:
    def boundary(self, name: str, x_mm: np.ndarray, y_mm: np.ndarray) -> np.ndarray   # um below the ILM
    def describe(self) -> dict[str, Any]      # kind, surfaces, depths_um, grid, digest: plain values
def from_layer_grid(grid: Mapping[str, np.ndarray]) -> Surfaces    # the PREFIX_layers.npz of the exchange format
def flat(depths_um: Mapping[str, float]) -> Surfaces               # constant surfaces
def slab_bounds(surfaces: Surfaces, rule: SlabRule | Noise, x_mm: np.ndarray,
                y_mm: np.ndarray) -> tuple[np.ndarray, np.ndarray]                   # top, bottom in um; bottom >= top

# raster.py (built): places in pixels of the grid given, radii and depths in um
DZ_UM = 5.0; COVER_FULL = 255; LOOKS_ONE = 100; THINNEST_UM = 0.2; LINE_STEP_PX = 0.25
class Occupancy(NamedTuple): cover; moving; looks; counts
def occupancy(start, end, depth_um, radius_um, shape, fine_um, k_top, cells, weight=None,
              looks_rule: str = "plus_one") -> Occupancy                             # C: looks_rule (3.2)
def coverage(start, end, radius_um, shape, fine_um, group, groups) -> np.ndarray     # cover without depth, by kind or bed
def lines(start, end, shape, rank=None) -> np.ndarray       # the number of the piece on each pixel, -1 for none
def strokes(start, end, width_px, shape, rank=None) -> np.ndarray
def values_of(holder: np.ndarray, value: np.ndarray, elsewhere: float = 0) -> np.ndarray

# scene.py (built)
FINE_PER_A_SCAN = 4; A_SCANS_BEYOND = 8; MOST_CELLS = 200; CELL_FREE_LAYER_UM = 0.9
LEAST_LUMEN_FRACTION = 0.02; BEAMS_KEPT = 2; FLAT_DEPTHS_UM: Mapping[str, float]
class Grid: ...                     # 3.1; at_a_scans(fine_map), blocks(fine_map), pitch_um, fine_um, a_scans,
                                    # k_top, k_bottom
class Pieces: ...                   # the pieces that can reach the fine grid: ends, depths, radii, kind, bed,
                                    # role, strand, tree_segment, speed, weight, row in the segment table
class Slab: ...                     # top, bottom at every A-scan; first, end, holds(k); lumen on the fine grid
class Zone: ...                     # top, bottom at every A-scan; thickness_um
class Cell(NamedTuple): cover; moving; looks
class Scene: ...                    # 1.2
def border_um(preset: Preset) -> float
def flow_weight(speed_mm_s, radius_mm, preset: Preset, cell_free_layer_um: float) -> np.ndarray
def check_network(nodes: pd.DataFrame, segments: pd.DataFrame, meta: dict[str, Any]) -> None
def legacy_network(nodes: pd.DataFrame, segments: pd.DataFrame, meta: dict[str, Any],
                   depths_um: Mapping[str, float] | None = None,
                   layer_grid: Mapping[str, np.ndarray] | None = None
                   ) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any], Surfaces]   # 2.3
def build_scene(nodes: pd.DataFrame, segments: pd.DataFrame, meta: dict[str, Any], surfaces: Surfaces,
                preset: Preset, centre: tuple[float, float] | None = None) -> Scene

# randomise.py (built)
STREAMS: dict[str, int]             # the streams of random numbers of the whole instrument (1.3)
def checked_seed(seed: Any) -> int
def generator(seed: Any, stream: str, *key: int) -> np.random.Generator
@dataclass(frozen=True)
class Acquisition: ...              # the settings of one scan (section 5.1); Acquisition() is the nominal scan
QUIET: Acquisition                  # no noise, speckle, motion, tails or processing
POPULATIONS = ("healthy", "clinic")
PARAMS: dict[str, Any]; EVIDENCE: dict[str, str]
def parameters(params: Mapping[str, Any] | None = None) -> dict[str, Any]
def draw(preset: Preset, seed: int, amount: float = 1.0, population: str = "healthy",
         only: Sequence[str] | None = None, params: Mapping[str, Any] | None = None) -> Acquisition

# acquire.py (built; `Acquisition` and `QUIET` can be imported from here too)
CELL_KEY = 1000; FAST_AXES = ("x", "y")
@dataclass(frozen=True)
class Shot:
    images: dict[str, np.ndarray]   # slab -> uint8 picture on the export grid
    linear: dict[str, np.ndarray]   # slab -> float32 on the export grid, in units of V, before the display curve
    clean: dict[str, np.ndarray]    # slab -> float32 on the export grid: the noise-free signal C_S of 3.7
                                    # (1 = free flow), in the acquired geometry, merged and smoothed as the picture
    raw: dict[str, np.ndarray]      # slab with removal -> the same slab before removal, uint8
    record: dict[str, Any]          # 3.12
class Sampled(NamedTuple): cells; signal; lumen; looks          # the cells as the A-scans of one volume read them
class Projection(NamedTuple): flow; clean; looks; lumen; unseen # one volume, slab by slab
def beam_um(preset: Preset, acquisition: Acquisition) -> float
def beam_sigmas_px(preset: Preset, beam_fwhm_um: float) -> tuple[float, float]
def cell_under_beam(cell: Cell, sigma_px: tuple[float, float], overlap_b: float
                    ) -> tuple[np.ndarray, np.ndarray, np.ndarray]                   # s, o, l of 3.4
def cells_at_a_scans(scene: Scene, beam_fwhm_um: float, volume: int,
                     shifts: np.ndarray | None = None) -> Sampled                    # 7: shifts (3.6)
def looks_seen(lumen, looks, above, looks_max: float) -> np.ndarray
def speckle_normals(seed: int, stream: str, volume: int, cell: int, shape: tuple[int, int], corr: float,
                    depth_um: float = 0.0) -> np.ndarray
def largest_look(normals, looks, speckle_cv: float, law: str = "lognormal", pairs: int = 1) -> np.ndarray   # C
def project(scene: Scene, sampled: Sampled, seed: int, volume: int, speckle_cv: float, slabs: Sequence[str],
            looks_max: float | None = None, stream: str = "speckle", above: bool = False) -> Projection      # 6: above
def merged(volumes: Sequence[np.ndarray], smooth_px: float) -> np.ndarray
def processed(picture_v, display: Display, processing: float, pitch_um: float) -> np.ndarray
def white_of_shot(display: Display, black: float, superficial_v: np.ndarray | None = None) -> float
def grey_levels(picture_v, black: float, white: float, gamma: float = 1.0, levels: int = 256) -> np.ndarray
def exported(grey: np.ndarray, export_pixels: int, jpeg_quality: int | None) -> np.ndarray
def acquire(scene: Scene, seed: int, acquisition: Acquisition | None = None,
            slabs: Sequence[str] | None = None) -> Shot

# compose.py (package 6; signatures in 10.2)        motion.py (package 7; signatures in 10.2)

# labels.py (package 8)
LABELS: dict[str, dict[str, str]]           # name -> dtype, unit, definition, slabs
@dataclass(frozen=True)
class Policy: ...                           # one rule of a public label set, as data (6.5)
POLICIES: dict[str, Policy]                 # policy_all, policy_large, policy_thick, policy_thin, policy_deep
POLICY_EVIDENCE: dict[str, dict[str, str]]  # policy -> number -> kind, value, data set and part, citation, count, tag
def labels(scene: Scene, shot: Shot, slabs: Sequence[str] | None = None, fine: bool = False,
           policies: Mapping[str, Policy] | bool = True) -> dict[str, np.ndarray]

# dataset.py (package 10)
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
                  flow: bool = False, harness: bool = True, fine_labels: bool = False,
                  png_labels: bool = False, fixation: bool = True, mirror: bool = True,
                  eye_digits: int | None = None, params: dict[str, Any] | None = None,
                  finish: bool = True) -> None
def finish_dataset(out: Path) -> None       # the closing step: tables, harness folders, README, check
```

`preset(name, **changes)` returns the named preset with the given fields replaced and raises `ValueError`,
naming the entry, for a name that `PRESETS` does not have, for a second name among the changes (a preset
keeps the name of the one it was made from; `dataclasses.replace(made, name=...)` gives it another), for a
field that `Preset` does not have, for a value of another kind than the field holds, for a form that is
not one of its words and for a pair of another length. A record field takes its record, not a dict: one
number of a record is changed with `display=dataclasses.replace(PRESETS[name].display, white=1.2)`; the
data set command translates the nested dicts of a params file itself (7.1). `Acquisition` is a frozen
dataclass that checks its values, so a misspelt setting cannot pass (`TypeError`) and a value of another
kind raises `ValueError` by the name of the setting.

**Doors.** What comes from outside is checked where it comes in, with a `ValueError` that names the entry:
`presets.preset` and the records of a preset, `surfaces.from_layer_grid` and `flat`, the functions of the
raster that draw, `check_network` and `build_scene`, `randomise.draw` and `parameters`, `acquire`, and in
the measures `valid_mask`, `measure_picture`, `measure_scan` and the phantoms. A function behind a door
trusts its caller: the steps of the chain, `border_um`, `plateau_gain` and `slab_bounds`. Such a function
checks by itself only what would otherwise give a wrong array without a word (`flow_weight`: a speed
below 0, a radius not above 0; `beam_sigmas_px`: a width below 0; `cell_under_beam`: a constant below 0;
`project`: a slab that the preset lacks). Every new function that takes something from outside the
package (`labels`, `write_dataset`, the commands, the fit's readers) is a door.
