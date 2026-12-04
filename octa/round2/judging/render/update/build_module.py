"""Make the updated renderer from the snapshot of version 1.

    python -I -B build_module.py     -> update/octa_render.py (and update/octa_render_v2.patch, the difference)

The snapshot (`octa/round3/render_v1/octa_render.py`, md5 11dfbbebc518c225fef8ebeff9a425a6) is read and never
changed. Every change is a replacement of a text that occurs exactly once in it (the script stops otherwise),
so the difference between the two versions is this file. What is replaced leaves the forms "all", "loss",
weighted forms and the mode "experiment" as they were: `test_update.py` holds them pixel for pixel against the
snapshot. The numbers of the new forms are in `vl_numbers.py` beside this file (written by the fits).
"""
from __future__ import annotations

import difflib
import hashlib
import json
import pprint
from pathlib import Path

HERE = Path(__file__).resolve().parent
SNAPSHOT = HERE.parents[3] / "round3" / "render_v1" / "octa_render.py"
MD5 = "11dfbbebc518c225fef8ebeff9a425a6"

CHANGES: list[tuple[str, str]] = []


def change(old: str, new: str) -> None:
    CHANGES.append((old, new))


# ----------------------------------------------------------------------------- the module text

change(
    '''    python octa_render.py PREFIX DEVICE OUT_DIR [--seed 1] [--forms all,loss] [--name NAME] [--no-labels]

''',
    '''    python octa_render.py PREFIX DEVICE OUT_DIR [--seed 1] [--forms all,loss] [--name NAME] [--no-labels]
                          [--drawn-cut-um 15] [--no-nerve-fibre-bed] [--course-rule T6@20] [--export NAME]

Version 2 (3 December 2026, afternoon) adds, and changes nothing of what version 1 gave:

    scene = R.build_scene(net, "angiovue_3mm", trains=True)                  # trains: only the form "vlb" needs them
    shot = R.render(scene, seed=1, form="vl")       # the instrument of the continuity experiment: the looks of a lumen
                                                    # by its height (I1), the law of one look of the estimate (I2), no loss
    shot = R.render(scene, seed=1, form="vlb")      # the same with red cells in single file as trains (I3)
    net2 = R.apply_switches(net, drawn_cut_um=15, nerve_fibre_bed=False)     # network switches, the same for every design
    R.render(scene, 1, "vl", export="giarratano")   # the display of another export of the same device

''',
)
change(
    '''  -> the display of the device (3.11).

''',
    '''  -> the display of the device (3.11).

The forms "vl" and "vlb" (continuity/model/model_answer.md, sections 7 and 8; reference code
continuity/model/code/chainm.py) change two steps of that chain and add one: a lumen has one look per 5 um
of its height and at least one (3.2; a capillary: 1.3 looks instead of 2.3); one look is the mean of P Weibull
variates at the coefficient of variation of the decorrelation estimate (3.7; P pairs of repeats); "vlb":
every lumen under 12 um carries a train of red cells that is new in every volume and moves between the
repeats of a B-scan. Their floor, deep slab and display have numbers of their own (`Device.vl`), and so
have the coefficient of variation of a look and the overlap constant: the verification of that experiment
(continuity/verify/verify_answer.md, 3 December, 16:37 UTC) passed the two changes as start values of a fit
and named both as fitted numbers (update/fit_core.py; update.md says on what). The pairs of repeats per
device and the numbers of the trains are the experiment's start values; for Triton and PLEX Elite nothing
derives them.

''',
)
change(
    "from scipy.special import ndtr, ndtri\n",
    "from scipy.special import gamma as gamma_fn\nfrom scipy.special import ndtr, ndtri\n",
)
change(
    "VISIBLE_QUANTILE = 0.975  # a ridge is visible if it stands above this quantile of the static noise there\n",
    '''VISIBLE_QUANTILE = 0.975  # a ridge is visible if it stands above this quantile of the static noise there
# Version 2: the forms of the continuity experiment and the network switches
NEW_FORMS = ("vl", "vlb")  # "vl": looks by height and the estimate's law of a look; "vlb": the same with trains of red cells
DRAWN_ROLES = ("drawn vessel", "pathway vessel", "kept vessel of the node table", "pathway vessel of the node table")  # roles of the drawn pieces of the trees (as twigs.drawn_role)
DRAWN_CUTS_UM = (None, 12.0, 15.0, 20.0)
COURSE_RULES = (None, "T6@20")  # never T3 or T1: twigs/verify/verify_answer.md
TWIGS_RUN = Path(__file__).resolve().parents[3] / "twigs" / "run.sh"
SPACING_UM, SPACING_SD_UM = 20.0, 8.0  # red cells along a capillary: gamma spacings (continuity/model, I3)
CELL_UM = 9.0
SINGLE_FILE_UM, MANY_FILES_UM = 8.0, 12.0  # single file up to 8 um of lumen, no train from 12 um
TRAIN_SPEED_MM_S = 1.3
TRAIN_RIDGE_LOSS = 0.06  # the expected ridge of a single-file lumen under trains is 0.94 of the value without (24 lone capillaries of 6.5 um, update/smoke_lone.py: 0.940 AngioVue, 0.947 Triton; the reference's one capillary: 0.925)
''',
)
change(
    '''    corr_px: float  # sigma (pixels) of the Gaussian that correlates the field along the rows of the picture (the fast axis)
    corr_slow_px: float | None = None  # the same across the rows; None: as corr_px
''',
    '''    corr_px: float  # sigma (pixels) of the Gaussian that correlates the field along the rows of the picture (the fast axis)
    corr_slow_px: float | None = None  # the same across the rows; None: as corr_px
    scale_per_um: float = 0.0  # version 2: the scale of one cell grows with the tissue of the zone, scale x (1 + this x thickness); 0: one scale (3.9)
''',
)
change(
    '''    e_jpeg: int | None = None

    @property
    def pitch_um(self) -> float:
''',
    '''    e_jpeg: int | None = None
    # version 2: the forms "vl" and "vlb"
    speckle_pairs: int = 0  # pairs of repeats behind one look: the look is the mean of so many Weibull variates (LookLaw); 0: log-normal, as 3.7 stood
    repeats: int = 2  # B-scans per place and volume (trains move between them)
    vl: dict = field(default_factory=dict)  # fields of this device as the forms "vl" and "vlb" have them; "exports": {name: display fields}, "export": the default one

    @property
    def pitch_um(self) -> float:
''',
)
change(
    '''def device(name: str | Device, **changes: Any) -> Device:
''',
    '''# Numbers of the forms "vl" and "vlb" per device: `repeats`, and the fields of the device as these forms have
# them. speckle_pairs: the start values of the continuity experiment (model_answer.md, I2). speckle_cv and
# overlap_b (the overlap constant of these forms; without it they have the device's): fitted together by
# fit_core.py after the verification of that experiment, on the grain of wide vessels and the beading and
# brightness of capillary ridges. Floor, deep slab and display: fitted by fit_vl.py under these forms (LOG.md
# and update.md say on which pictures and statistics; out/fit_core_DEVICE.json and out/fit_vl_DEVICE.json hold
# them). Written into this text by build_module.py.
VL_NUMBERS: dict = @VL_NUMBERS@

for _name, _numbers in VL_NUMBERS.items():
    _numbers = dict(_numbers)
    for _zone in ("noise_inner", "noise_outer"):
        if isinstance(_numbers.get(_zone), dict):
            _numbers[_zone] = replace(getattr(DEVICES[_name], _zone), **_numbers[_zone])
    DEVICES[_name] = replace(DEVICES[_name], repeats=_numbers.pop("repeats"), vl=_numbers)


def form_parts(form: str) -> tuple[str | None, str]:
    """(instrument variant, form of the signal): ("vl", "all") for "vl", ("vl", "x") for "vl:x" (the new
    instrument on the weighted form x of the scene), (None, form) for a form of version 1."""
    variant, _, rest = form.partition(":")
    if variant in NEW_FORMS:
        return variant, rest or "all"
    return None, form


def form_device(dev: Device, form: str = "vl", export: str | None = None) -> Device:
    """The device with the numbers of a form. For a form of version 1 ("all", "loss", a weighted form): the
    device itself. For "vl" and "vlb": its fields as `Device.vl` has them (the look of the estimate, and
    the floor, the deep slab and the display fitted under it), with the display of `export` if one is named
    (None: the default export of the device)."""
    variant, _ = form_parts(form)
    if variant is None:
        if export is not None:
            raise ValueError("Exports are displays of the forms 'vl' and 'vlb'; a form of version 1 has the one display it was fitted with.")
        return dev
    if not dev.vl:  # already the device of the new forms (or a device without numbers for them)
        if export is not None:
            raise ValueError(f"{dev.name}: this device carries no exports (it is already the device of a form, or has no numbers for the new forms).")
        return dev
    numbers = dict(dev.vl)
    exports = numbers.pop("exports", {})
    numbers.pop("export", None)
    if export is not None:
        if export not in exports:
            raise ValueError(f"{dev.name} has no export {export!r}; it has {', '.join(exports) or 'none'}.")
        numbers.update(exports[export])
    return replace(dev, vl={}, **numbers)


def weibull_shape(cv: float) -> float:
    """Shape of the Weibull law whose coefficient of variation is `cv` (copy of chainm.weibull_shape)."""
    lo, hi = 0.3, 50.0
    for _ in range(80):
        k = 0.5 * (lo + hi)
        c = np.sqrt(gamma_fn(1.0 + 2.0 / k) / gamma_fn(1.0 + 1.0 / k) ** 2 - 1.0)
        lo, hi = (k, hi) if c > cv else (lo, k)
    return 0.5 * (lo + hi)


class LookLaw:
    """The distribution of one look as a table of quantiles (copy of chainm.LookLaw): the mean of `pairs`
    independent Weibull variates, scaled to mean 1 and to the coefficient of variation `cv` of the look (each
    variate has cv x sqrt(pairs)). It has the low values of the decorrelation estimate of one pair of
    repeats, which a log-normal law of the same spread has not (continuity/model, experiments 6 and 8).
    The same table in every process: the draws are seeded."""

    def __init__(self, cv: float, pairs: int, samples: int = 2_000_000):
        self.cv, self.pairs = cv, pairs
        self.shape = weibull_shape(cv * np.sqrt(pairs))
        rng = np.random.default_rng([20261203, pairs, int(round(1000 * cv))])
        x = rng.weibull(self.shape, size=(samples, pairs)).mean(axis=1)
        x.sort()
        self.table = (x / x.mean()).astype(np.float64)

    def quantile(self, u: np.ndarray) -> np.ndarray:
        return np.interp(u * (len(self.table) - 1), np.arange(len(self.table)), self.table)

    def gain(self, looks: float, points: int = 200001) -> float:
        """Expected largest of `looks` looks (looks may be fractional)."""
        u = (np.arange(points) + 0.5) / points
        return float(np.mean(self.quantile(u ** (1.0 / looks))))


_LOOK_LAWS: dict = {}


def look_law(cv: float, pairs: int) -> LookLaw:
    key = (round(float(cv), 6), int(pairs))
    if key not in _LOOK_LAWS:
        _LOOK_LAWS[key] = LookLaw(float(cv), int(pairs))
    return _LOOK_LAWS[key]


def device(name: str | Device, **changes: Any) -> Device:
''',
)
change(
    '''def looks_gain(cv: float, looks: float | np.ndarray) -> float | np.ndarray:
    """Expected largest of `looks` independent log-normal looks of mean 1 (specification 3.7); looks may be
    fractional. For an array of looks: from a table in steps of an eighth of a look, up to 16."""
    if cv <= 0:
        return 1.0 if np.isscalar(looks) else np.ones_like(np.asarray(looks, dtype=float))
''',
    '''def looks_gain(cv: float, looks: float | np.ndarray, pairs: int = 0) -> float | np.ndarray:
    """Expected largest of `looks` independent looks of mean 1 (specification 3.7); looks may be fractional.
    pairs 0: log-normal looks; from 1 on: the estimate's law (LookLaw). For an array of looks: from a table
    in steps of an eighth of a look, up to 16."""
    if cv <= 0:
        return 1.0 if np.isscalar(looks) else np.ones_like(np.asarray(looks, dtype=float))
    if pairs > 0:
        law = look_law(cv, pairs)
        if np.isscalar(looks):
            return law.gain(float(looks))
        key = (round(float(cv), 6), int(pairs))
        if key not in _GAIN_TABLES:
            steps = np.arange(1, 129) / 8.0
            _GAIN_TABLES[key] = (steps, np.array([law.gain(n, 10001) for n in steps]))
        steps, table = _GAIN_TABLES[key]
        return np.interp(np.asarray(looks, dtype=float), steps, table, left=table[0])
''',
)
change(
    '''def plateau_gain(cv: float = 0.45, cells: float = 8.0) -> float:
    """The signal of a vessel with at least `cells` looks after the maximum over its cells: the unit "V"
    of noise and display (specification 3.7)."""
    return float(looks_gain(cv, float(cells)))
''',
    '''def plateau_gain(cv: float = 0.45, cells: float = 8.0, pairs: int = 0) -> float:
    """The signal of a vessel with at least `cells` looks after the maximum over its cells: the unit "V"
    of noise and display (specification 3.7)."""
    return float(looks_gain(cv, float(cells), pairs))
''',
)
change(
    '''    coded: bool  # the depths are already bed-coded (a copy of the measuring judge's cache)
''',
    '''    coded: bool  # the depths are already bed-coded (a copy of the measuring judge's cache)
    kept: np.ndarray | None = None  # version 2: rows of the delivered segment table that this copy holds (apply_switches)
    switches: dict = field(default_factory=dict)  # the network switches applied to this copy
''',
)

# ----------------------------------------------------------------------------- network switches (new functions before the strands)

change(
    '''# ----------------------------------------------------------------------------- strands and the loss
''',
    '''# ----------------------------------------------------------------------------- network switches (version 2)


def switch_record(drawn_cut_um: float | None = None, nerve_fibre_bed: bool = True, course_rule: str | None = None) -> dict:
    """The switches as they are written into the record of every picture; refuses what is not a switch.
    "drawn" names them as the continuity experiment does (run_models.py: "no_nfl+drawnlt15")."""
    if drawn_cut_um is not None:
        if isinstance(drawn_cut_um, bool) or float(drawn_cut_um) not in DRAWN_CUTS_UM:
            raise ValueError("drawn_cut_um is None, 12, 15 or 20.")
        drawn_cut_um = float(drawn_cut_um)
    if not isinstance(nerve_fibre_bed, (bool, np.bool_)):
        raise ValueError("nerve_fibre_bed is True or False.")
    if course_rule not in COURSE_RULES:
        raise ValueError("course_rule is None or 'T6@20' (the dive T3 and the taper T1 are not to be applied: twigs/verify/verify_answer.md).")
    parts = ([] if nerve_fibre_bed else ["no_nfl"]) + ([f"drawnlt{drawn_cut_um:g}"] if drawn_cut_um is not None else []) + ([course_rule] if course_rule else [])
    return {"drawn_cut_um": drawn_cut_um, "nerve_fibre_bed": bool(nerve_fibre_bed), "course_rule": course_rule, "drawn": "+".join(parts) or None}


def switch_tag(switches: dict | None) -> str:
    """Part of a file name for a network with switches ("" for the network as delivered)."""
    if not switches or not switches.get("drawn"):
        return ""
    return "~" + switches["drawn"].replace("@", "at")


def drawn_pieces(net: Network) -> np.ndarray:
    """Which rows of the segment table are drawn pieces of the trees of the eye: those whose role the
    description of the network calls a drawn vessel. The one place where a column that the designs add is
    read; every design of round 2 and round 1 "units" carry it in the same form."""
    roles = net.meta.get("roles")
    if "role" not in net.segments.columns or not roles:
        raise ValueError(f"{net.prefix}: the network does not say which pieces are drawn vessels of the trees (column role, description roles); the switches need that.")
    index = [k for k, name in enumerate(roles) if name in DRAWN_ROLES]
    if not index:
        raise ValueError(f"{net.prefix}: none of the roles of the network is a drawn vessel ({', '.join(DRAWN_ROLES[:2])}).")
    return np.isin(net.segments["role"].to_numpy(), index)


def average_lumen_um(net: Network) -> np.ndarray:
    """Lumen diameter of every piece in an eye of average calibre: its own over the calibre trait of the eye
    (and, for a vein, over the trait vein_to_artery), as twigs.average_lumen_um has it for the node table."""
    eye = net.meta.get("anat", {}).get("eye", {})
    caliber, vein = float(eye.get("caliber", 1.0)), float(eye.get("vein_to_artery", 1.0))
    trait = np.where(net.segments["kind"].to_numpy() == VEIN, caliber * vein, caliber)
    return 2000.0 * net.segments["radius"].to_numpy(float) / trait


def _course_rule(net: Network, rule: str) -> Network:
    """The course rule of the thin-twigs experiment, applied by its own code (octa/twigs/code/twigs.py)
    through its own interpreter (octa/twigs/run.sh): the network is written to a temporary folder beside
    the output, twigs.apply moves the nodes of the drawn pieces under the cut, and the result is read back.
    The rows of both tables and their order stay."""
    import subprocess
    import tempfile

    if net.coded:
        raise ValueError(f"{net.prefix}: a bed-coded copy cannot take a course rule; give the network as its design wrote it.")
    driver = Path(__file__).resolve().parent / "course_rule_driver.py"
    if not TWIGS_RUN.exists() or not driver.exists():
        raise ValueError(f"The course rule needs {TWIGS_RUN} and {driver}.")
    with tempfile.TemporaryDirectory(prefix="course_rule_", dir=str(Path(__file__).resolve().parent / "work")) as folder:
        target = str(Path(folder) / "net")
        done = subprocess.run([str(TWIGS_RUN), "-B", str(driver), net.prefix, rule, target, str(Path(__file__).resolve().parent / "work" / "eyes")], capture_output=True, text=True)
        if done.returncode != 0:
            raise ValueError(f"{net.prefix}: the course rule {rule} could not be applied: {done.stderr.strip()[-400:]}")
        out = load_network(target)
    return Network(out.nodes, out.segments, out.meta, out.layers, net.prefix, out.coded)


def apply_switches(net: Network, drawn_cut_um: float | None = None, nerve_fibre_bed: bool = True, course_rule: str | None = None) -> Network:
    """A copy of the network with the switches applied; the network itself is not changed. The same rule
    for every design; the default of every switch is the network as delivered.

    drawn_cut_um     None, 12, 15 or 20: drawn pieces of the trees whose lumen, in an eye of average calibre,
                     is under the cut are left out of the picture. A probe and not a design: what is left
                     out carries blood, and a wide vessel then ends where its thin continuation was taken.
    nerve_fibre_bed  False: the bed of the nerve fibre layer is left out (every piece of bed 0 that is no
                     drawn vessel of the trees).
    course_rule      None or "T6@20": the meander of the thin-twigs experiment on drawn pieces under 20 um
                     (applied first, to the network as delivered).
    The copy records the switches (`switches`, with what was left out) and the rows of the delivered
    segment table that it holds (`kept`); nodes are not renumbered."""
    record = switch_record(drawn_cut_um, nerve_fibre_bed, course_rule)
    if net.switches and net.switches.get("drawn"):
        raise ValueError(f"{net.prefix}: switches are applied once, to the network as delivered (this copy has {net.switches['drawn']}).")
    source = _course_rule(net, course_rule) if course_rule else net
    segments = source.segments
    keep = np.ones(len(segments), dtype=bool)
    left: dict = {}
    if drawn_cut_um is not None or not nerve_fibre_bed:
        if source.coded:
            raise ValueError(f"{net.prefix}: a bed-coded copy has no roles; give the network as its design wrote it.")
        drawn = drawn_pieces(source)
        a, b = segments["a"].to_numpy(), segments["b"].to_numpy()
        x, y = source.nodes["x"].to_numpy(float), source.nodes["y"].to_numpy(float)
        length = np.hypot(x[a] - x[b], y[a] - y[b])
        if drawn_cut_um is not None:
            out = drawn & (average_lumen_um(source) < drawn_cut_um)
            left.update({"drawn_pieces": int(out.sum()), "drawn_pieces_of": int(drawn.sum()), "drawn_mm": float(length[out].sum()), "drawn_mm_of": float(length[drawn].sum())})
            keep &= ~out
        if not nerve_fibre_bed:
            out = (segments["bed"].to_numpy() == 0) & ~drawn
            left.update({"nerve_fibre_bed_pieces": int(out.sum()), "nerve_fibre_bed_mm": float(length[out].sum())})
            keep &= ~out
    record["left_out"] = left
    if not keep.all():
        segments = segments[keep].reset_index(drop=True)
    copy = Network(source.nodes, segments, source.meta, source.layers, net.prefix, source.coded, kept=np.nonzero(keep)[0], switches=record)
    check_network(copy)
    return copy


# ----------------------------------------------------------------------------- strands and the loss
''',
)

# ----------------------------------------------------------------------------- scene

change(
    '''    cache: dict = field(default_factory=dict)  # looks seen, expected signals, speckle and projections of the last seeds
''',
    '''    cache: dict = field(default_factory=dict)  # looks seen, expected signals, speckle and projections of the last seeds
    looks_height: list | None = None  # version 2, judging: per volume, looks of the lumen in every cell by the rule of "vl" (one per 5 um of height, at least one)
    switches: dict = field(default_factory=dict)  # the network switches the scene was built with (in every record)
    trains: dict | None = None  # what the form "vlb" needs: the lumens that carry a train as painted entries, the cover of all others
''',
)
change(
    '''def _occupancy(ax, ay, az, bx, by, bz, radius_um, f_um: float, n: int, weights: list, final: bool = False, groups=None, parts=None, kept=None, dia_code=None):
''',
    '''def _occupancy(ax, ay, az, bx, by, bz, radius_um, f_um: float, n: int, weights: list, final: bool = False, groups=None, parts=None, kept=None, dia_code=None, train=None):
''',
)
change(
    '''    looks = np.zeros((CELLS, n, n), dtype=np.uint8) if final else None
    layer = calibre = None
''',
    '''    looks = np.zeros((CELLS, n, n), dtype=np.uint8) if final else None
    looks_h = np.zeros((CELLS, n, n), dtype=np.uint8) if final else None  # version 2: the looks by the height of the lumen (I1)
    static = np.zeros((CELLS, n, n), dtype=np.uint8) if train is not None else None  # version 2: cover of the lumens without a train
    e_idx, e_cov, e_t, e_seg = [], [], [], []  # version 2: painted entries of the lumens with a train
    layer = calibre = None
''',
)
change(
    '''        if final:
            per_um = 1.0 / DZ_UM + 1.0 / np.maximum(2.0 * h, 1e-9)
        for k in range(max(k_first, 0), min(k_last, CELLS - 1) + 1):
            m = mask & (klo <= k) & (khi >= k)
            if m.any():
                sub = cover[k, y0:y1, x0:x1]
                np.maximum(sub, value * m, out=sub)
''',
    '''        if final:
            per_um = 1.0 / DZ_UM + 1.0 / np.maximum(2.0 * h, 1e-9)
            per_um_h = np.maximum(1.0 / DZ_UM, 1.0 / np.maximum(2.0 * h, 1e-9))  # one look per 5 um of height and at least one
        on_train = train is not None and bool(train[i])
        if on_train:
            tq = np.round(np.broadcast_to(t, mask.shape) * 255.0).astype(np.uint8)
            base = np.arange(y0, y1)[:, None] * n + np.arange(x0, x1)[None, :]
        for k in range(max(k_first, 0), min(k_last, CELLS - 1) + 1):
            m = mask & (klo <= k) & (khi >= k)
            if m.any():
                sub = cover[k, y0:y1, x0:x1]
                np.maximum(sub, value * m, out=sub)
                if on_train:
                    e_idx.append((k * n * n + base[m]).astype(np.int32))
                    e_cov.append(value[m])
                    e_t.append(tq[m])
                    e_seg.append(np.full(int(m.sum()), i, dtype=np.int32))
                elif static is not None:
                    sub = static[k, y0:y1, x0:x1]
                    np.maximum(sub, value * m, out=sub)
''',
)
change(
    '''                    sub = looks[k, y0:y1, x0:x1]
                    np.maximum(sub, np.clip(np.round(100.0 * phi), 0, 255).astype(np.uint8) * m, out=sub)
''',
    '''                    sub = looks[k, y0:y1, x0:x1]
                    np.maximum(sub, np.clip(np.round(100.0 * phi), 0, 255).astype(np.uint8) * m, out=sub)
                    phi = np.where(h > 1e-6, hk * per_um_h, 1.0)
                    sub = looks_h[k, y0:y1, x0:x1]
                    np.maximum(sub, np.clip(np.round(100.0 * phi), 0, 255).astype(np.uint8) * m, out=sub)
''',
)
change(
    '''    return cover, moving, looks, layer, calibre, {"drawn": drawn, "outside_depth_axis": outside}
''',
    '''    entries = None
    if train is not None:
        idx = np.concatenate(e_idx) if e_idx else np.zeros(0, dtype=np.int32)
        order = np.argsort(idx, kind="stable")
        entries = {"static": static, "idx": idx[order], "cov": (np.concatenate(e_cov) if e_cov else np.zeros(0, dtype=np.uint8))[order],
                   "t": (np.concatenate(e_t) if e_t else np.zeros(0, dtype=np.uint8))[order], "seg": (np.concatenate(e_seg) if e_seg else np.zeros(0, dtype=np.int32))[order]}  # fmt: skip
    return cover, moving, looks, layer, calibre, {"drawn": drawn, "outside_depth_axis": outside, "looks_height": looks_h, "entries": entries}
''',
)
change(
    '''def _signals(cover: np.ndarray, moving: list, looks: np.ndarray | None, dev: Device, overlap_b: float) -> tuple[list, list, list]:
''',
    '''def _signals(cover: np.ndarray, moving: list, looks: np.ndarray | None, dev: Device, overlap_b: float, looks_h: np.ndarray | None = None) -> tuple[list, list, list, list]:
''',
)
change(
    '''    shares, seen = [], []
    for fast_axis in (1, 0)[: dev.volumes]:
''',
    '''    shares, seen, seen_h = [], [], []
    for fast_axis in (1, 0)[: dev.volumes]:
''',
)
change(
    '''        look = np.zeros((CELLS, dev.pixels, dev.pixels), dtype=np.float32) if looks is not None else None
''',
    '''        look = np.zeros((CELLS, dev.pixels, dev.pixels), dtype=np.float32) if looks is not None else None
        look_h = np.zeros((CELLS, dev.pixels, dev.pixels), dtype=np.float32) if looks_h is not None else None
''',
)
change(
    '''                look[k] = np.where(share[k] > 1e-6, lf / np.maximum(share[k], 1e-6), 0.0)
        for form, stack in zip(out, stacks):
            form.append(stack)
        shares.append(share)
        seen.append(look)
    return out, shares, seen
''',
    '''                look[k] = np.where(share[k] > 1e-6, lf / np.maximum(share[k], 1e-6), 0.0)
                if looks_h is not None:
                    lf = _sample(ndi.gaussian_filter(c * (looks_h[k].astype(np.float32) / 100.0), sig, mode="constant"))
                    look_h[k] = np.where(share[k] > 1e-6, lf / np.maximum(share[k], 1e-6), 0.0)
        for form, stack in zip(out, stacks):
            form.append(stack)
        shares.append(share)
        seen.append(look)
        seen_h.append(look_h)
    return out, shares, seen, seen_h
''',
)
change(
    '''    label_layers: bool = True,
    name: str | None = None,
    mode: str = "judging",
) -> Scene:
''',
    '''    label_layers: bool = True,
    name: str | None = None,
    mode: str = "judging",
    drawn_cut_um: float | None = None,
    nerve_fibre_bed: bool = True,
    course_rule: str | None = None,
    trains: bool = False,
) -> Scene:
''',
)
change(
    '''    "experiment" those of E3 / E6 (no looks; B 0.32; no loss unless a number is given). A scene is rendered
    in the mode it was built for."""
    dev = device(dev)
    if mode not in ("judging", "experiment"):
        raise ValueError("mode must be 'judging' or 'experiment'.")
    start = time.time()
''',
    '''    "experiment" those of E3 / E6 (no looks; B 0.32; no loss unless a number is given). A scene is rendered
    in the mode it was built for.
    Version 2. A scene in mode "judging" also serves the form "vl" (render(scene, seed, "vl")), and with
    trains=True the form "vlb" (the lumens under 12 um are kept as painted entries: more memory and time).
    drawn_cut_um, nerve_fibre_bed, course_rule: the network switches (apply_switches), applied to a copy of
    the network before anything is built; weights are then given for the rows of the network as delivered."""
    dev = device(dev)
    if mode not in ("judging", "experiment"):
        raise ValueError("mode must be 'judging' or 'experiment'.")
    if trains and mode != "judging":
        raise ValueError("trains belong to the form 'vlb' of the mode 'judging'.")
    start = time.time()
    if drawn_cut_um is not None or not nerve_fibre_bed or course_rule is not None:
        rows = len(net.segments)
        net = apply_switches(net, drawn_cut_um, nerve_fibre_bed, course_rule)
        if weights is not None:
            weights = {key: (np.asarray(value)[net.kept] if np.shape(value) == (rows,) else value) for key, value in weights.items()}
    switches = dict(net.switches) if net.switches else dict(switch_record(), left_out={})
''',
)
change(
    '''    dia_code = np.clip(np.round(4.0 * radius_um[index]), 1, 255).astype(np.uint8)  # lumen diameter in steps of 0.5 um
    cover, moving, looks, layer, calibre, info = _occupancy(
        ax[index], ay[index], za[index], bx[index], by[index], zb[index], radius_um[index], f_um, n,
        [value[index] for _, value in weighted], mode == "judging",
        groups if label_layers else None, parts, kept, dia_code,
    )  # fmt: skip
    t_occupancy = time.time() - start
    stacks, lumen_share, seen = _signals(cover, moving, looks, dev, dev.overlap_b if mode == "judging" else E3_OVERLAP_B)
''',
    '''    dia_code = np.clip(np.round(4.0 * radius_um[index]), 1, 255).astype(np.uint8)  # lumen diameter in steps of 0.5 um
    on_train = (single_file_weight(2.0 * radius_um[index]) > 0) if trains else None
    cover, moving, looks, layer, calibre, info = _occupancy(
        ax[index], ay[index], za[index], bx[index], by[index], zb[index], radius_um[index], f_um, n,
        [value[index] for _, value in weighted], mode == "judging",
        groups if label_layers else None, parts, kept, dia_code, train=on_train,
    )  # fmt: skip
    looks_h, entries = info.pop("looks_height"), info.pop("entries")
    t_occupancy = time.time() - start
    stacks, lumen_share, seen, seen_h = _signals(cover, moving, looks, dev, dev.overlap_b if mode == "judging" else E3_OVERLAP_B, looks_h)
''',
)
change(
    '''    del cover, moving, looks
    layer_maps: dict = {}
''',
    '''    del cover, moving, looks, looks_h
    train_data = None
    if trains:
        train_data = _train_setup(entries, a[index], b[index], x, y, za[index], zb[index], radius_um[index], len(nodes), a, b, n)
    layer_maps: dict = {}
''',
)
change(
    '''        "network_reaches_mm": have, "grid_reaches_mm": reach, "loss_rule": rule, "loss_number": number,
        "pitch_um": pitch,
    }  # fmt: skip
''',
    '''        "network_reaches_mm": have, "grid_reaches_mm": reach, "loss_rule": rule, "loss_number": number,
        "pitch_um": pitch, "switches": switches,
    }  # fmt: skip
    if train_data is not None:
        counts["trains"] = {"pieces": int(on_train.sum()), "vessels": int(len(train_data["vessel_length_um"])), "entries": int(len(train_data["idx"])), "places": int(len(train_data["place_phase"]))}
''',
)
change(
    '''    return Scene(dev, mode, name or Path(net.prefix).name, meta, centre, signals, lumen_share, seen, thickness, pieces, layer_maps, counts, seconds)
''',
    '''    return Scene(dev, mode, name or Path(net.prefix).name, meta, centre, signals, lumen_share, seen, thickness, pieces, layer_maps, counts, seconds,
                 looks_height=seen_h if mode == "judging" else None, switches=switches, trains=train_data)  # fmt: skip


# ----------------------------------------------------------------------------- red cells in single file (version 2, the form "vlb")


def single_file_weight(d_um: np.ndarray) -> np.ndarray:
    """How much of a lumen's moving share follows its train: 1 up to 8 um of lumen, 0 from 12 um."""
    return np.clip((MANY_FILES_UM - np.asarray(d_um, dtype=float)) / (MANY_FILES_UM - SINGLE_FILE_UM), 0.0, 1.0)


def mean_fill() -> float:
    """Share of the length of a vessel that the cells of a train occupy: E[min(cell, spacing)] / E[spacing]
    for gamma spacings of mean SPACING_UM and SD SPACING_SD_UM (copy of chainm.mean_fill; 0.4455)."""
    from scipy.stats import gamma as gamma_law

    k = (SPACING_UM / SPACING_SD_UM) ** 2
    x = np.linspace(0.0, CELL_UM, 400)
    cdf = gamma_law(k, scale=SPACING_UM / k).cdf(x)
    return float((CELL_UM - np.sum(0.5 * (cdf[1:] + cdf[:-1]) * np.diff(x))) / SPACING_UM)


def _train_setup(entries: dict, a: np.ndarray, b: np.ndarray, x: np.ndarray, y: np.ndarray, za: np.ndarray, zb: np.ndarray, radius_um: np.ndarray, n_nodes: int, all_a: np.ndarray, all_b: np.ndarray, n: int) -> dict:
    """Lay the pieces that carry a train on vessels and every painted entry on its place along them.
    A vessel is a chain of train pieces through nodes at which exactly two pieces of the network meet (found
    from the graph alone); the vessels follow each other on one axis, 60 um apart. a, b, za, zb, radius_um:
    the pieces near the field (as painted); all_a, all_b: every piece of the network (for the degree)."""
    weight = single_file_weight(2.0 * radius_um)
    on = np.nonzero(weight > 0)[0]
    m = len(on)
    degree = np.bincount(np.concatenate([all_a, all_b]), minlength=n_nodes)
    pa, pb = a[on], b[on]
    length = np.sqrt((1000.0 * (x[pa] - x[pb])) ** 2 + (1000.0 * (y[pa] - y[pb])) ** 2 + (za[on] - zb[on]) ** 2)
    ends = np.concatenate([pa, pb])
    piece = np.concatenate([np.arange(m), np.arange(m)])
    side = np.concatenate([np.zeros(m, dtype=np.int8), np.ones(m, dtype=np.int8)])
    order = np.argsort(ends, kind="stable")
    ends, piece, side = ends[order], piece[order], side[order]
    count_here = np.bincount(ends, minlength=n_nodes)
    first = np.nonzero((ends[1:] == ends[:-1]) & (degree[ends[1:]] == 2) & (count_here[ends[1:]] == 2))[0]
    neighbour = np.full((m, 2), -1, dtype=np.int64)  # the piece that follows through end a (0) and through end b (1)
    neighbour[piece[first], side[first]] = piece[first + 1]
    neighbour[piece[first + 1], side[first + 1]] = piece[first]
    vessel = np.full(m, -1, dtype=np.int64)
    arc0 = np.zeros(m)
    forward = np.ones(m, dtype=bool)
    lengths = []
    nb = neighbour.tolist()
    seg_length = length.tolist()
    starts = np.nonzero((neighbour[:, 0] < 0) | (neighbour[:, 1] < 0))[0].tolist()
    for pass_number in (0, 1):  # chains from a free end first; what is left are closed rings
        for p0 in starts if pass_number == 0 else np.nonzero(vessel < 0)[0].tolist():
            if vessel[p0] >= 0:
                continue
            v = len(lengths)
            walked = 0.0
            here, enter = p0, (0 if nb[p0][0] < 0 else 1)
            while here >= 0 and vessel[here] < 0:
                vessel[here] = v
                forward[here] = enter == 0
                arc0[here] = walked
                walked += seg_length[here]
                nxt = nb[here][1 - enter]
                if nxt >= 0:
                    enter = 0 if nb[nxt][0] == here else 1
                here = nxt
            lengths.append(walked)
    vessel_length = np.array(lengths)
    offset = np.concatenate([[0.0], np.cumsum(vessel_length + 3.0 * SPACING_UM)])
    local = np.full(len(a), -1, dtype=np.int64)
    local[on] = np.arange(m)
    seg = local[entries["seg"]]
    t = entries["t"].astype(np.float64) / 255.0
    key = seg * 256 + entries["t"].astype(np.int64)
    unique, inverse = np.unique(key, return_inverse=True)
    useg = unique // 256
    ut = (unique % 256) / 255.0
    place = offset[vessel[useg]] + arc0[useg] + np.where(forward[useg], ut, 1.0 - ut) * length[useg]
    idx = entries["idx"]
    cell_start = np.searchsorted(idx, np.arange(CELLS + 1, dtype=np.int64) * n * n)
    del t
    return {
        "static": entries["static"], "idx": idx, "cov": entries["cov"], "place_of_entry": inverse.astype(np.int32), "cell_start": cell_start,
        "place_phase": place / SPACING_UM, "place_weight": weight[on][useg].astype(np.float32), "vessel_length_um": vessel_length, "axis_phase": float(offset[-1] / SPACING_UM),
        "fill": mean_fill(), "n": n,
    }  # fmt: skip


def _lattice_matrix(sd: float, n: int, pixels: int):
    """Rows of the Gaussian filter of ndimage (truncated at 4 sd, weights that sum to 1, nought outside the
    grid) at the two fine pixels round every A-scan centre: (2 x pixels, n), sparse."""
    from scipy.sparse import csr_matrix

    reach = int(4.0 * sd + 0.5)
    offsets = np.arange(-reach, reach + 1)
    kernel = np.exp(-0.5 * (offsets / sd) ** 2)
    kernel /= kernel.sum()
    centres = (MARGIN + FINE * np.arange(pixels)[:, None] + np.array([1, 2])[None, :]).ravel()
    cols = centres[:, None] + offsets[None, :]
    ok = (cols >= 0) & (cols < n)
    rows = np.broadcast_to(np.arange(len(centres))[:, None], cols.shape)
    data = np.broadcast_to(kernel[None, :], cols.shape)
    return csr_matrix((data[ok].astype(np.float32), (rows[ok], cols[ok])), shape=(len(centres), n))


def _train_signals(scene: Scene, seed: int, dev: Device) -> list[np.ndarray]:
    """The noise-free signal of every cell with red cells in single file (continuity/model, I3; reference:
    chainm.Scene.train_factors, .moving and the pair lines of .signals). Per volume a new train on every
    vessel: cell centres a renewal process with gamma spacings, each cell CELL_UM long; at repeat r of a
    B-scan the train has moved by r x speed x interscan time. The moving share of a fine pixel of a lumen at
    a repeat is its cover x (1 - w + w [a cell covers the place] / fill); a pair of repeats sees the mean
    of its two times, and the signal of the cell is the mean over the pairs of c / (B (1 - o) + c).
    The law is evaluated at the four fine pixels round every A-scan centre, as `_signals` does."""
    tr = scene.trains
    key = ("train_signals", seed)
    if key in scene.cache:
        return scene.cache[key]
    for old in [k for k in scene.cache if k[0] == "train_signals"]:
        scene.cache.pop(old)
    n, p = tr["n"], dev.pixels
    f_um = dev.fine_um
    sigma = BEAM_FWHM_UM / 2.3548 / f_um
    fast = float(np.hypot(sigma, SCAN_DUTY * FINE / np.sqrt(12.0)))
    if "matrices" not in tr:
        tr["matrices"] = {"sigma": _lattice_matrix(sigma, n, p), "fast": _lattice_matrix(fast, n, p)}
        tr["lumen"] = {}
    shape_k = (SPACING_UM / SPACING_SD_UM) ** 2
    half_cell = 0.5 * CELL_UM / SPACING_UM
    step = TRAIN_SPEED_MM_S * dev.interscan_ms / SPACING_UM  # movement between two repeats, in spacings
    idx, cov, place_of = tr["idx"], tr["cov"], tr["place_of_entry"]
    weight = tr["place_weight"]
    out = []
    for volume, fast_axis in enumerate((1, 0)[: dev.volumes]):
        along_rows, along_cols = (tr["matrices"]["sigma"], tr["matrices"]["fast"]) if fast_axis == 1 else (tr["matrices"]["fast"], tr["matrices"]["sigma"])

        def blur(fine: np.ndarray) -> np.ndarray:
            return np.asarray(along_cols @ np.asarray(along_rows @ fine).T).T

        rng = np.random.default_rng([seed, 31, volume])
        total = tr["axis_phase"]
        centres = np.cumsum(rng.gamma(shape_k, 1.0 / shape_k, size=int(total * 1.2 + 50))) - rng.random()
        while centres[-1] < total + 5:
            centres = np.concatenate([centres, centres[-1] + np.cumsum(rng.gamma(shape_k, 1.0 / shape_k, size=1000))])
        factors = []
        for r in range(dev.repeats):
            q = tr["place_phase"] - r * step
            j = np.searchsorted(centres, q)
            nearest = np.minimum(np.abs(q - centres[np.maximum(j - 1, 0)]), np.abs(centres[np.minimum(j, len(centres) - 1)] - q))
            factors.append((1.0 - weight + weight * (nearest <= half_cell) / tr["fill"]).astype(np.float32))
        stack = scene.signals["all"][volume].copy()
        lumen = tr["lumen"].setdefault(volume, {})
        for k in range(CELLS):
            e0, e1 = int(tr["cell_start"][k]), int(tr["cell_start"][k + 1])
            if e1 <= e0:
                continue
            where = idx[e0:e1].astype(np.int64) - k * n * n
            starts = np.nonzero(np.concatenate([[True], where[1:] != where[:-1]]))[0]
            voxels = where[starts]
            share = cov[e0:e1].astype(np.float32) / 255.0
            ground = tr["static"][k].astype(np.float32).ravel() / 255.0
            if k not in lumen:  # the share of the beam over lumen at the fine pixels round the A-scan centres: once per scene
                full = ground.copy()
                full[voxels] = np.maximum(full[voxels], np.maximum.reduceat(share, starts))
                lumen[k] = blur(full.reshape(n, n))
            moving = []
            for factor in factors:
                fine = ground.copy()
                fine[voxels] = np.maximum(fine[voxels], np.maximum.reduceat(share * factor[place_of[e0:e1]], starts))
                moving.append(fine.reshape(n, n))
            pairs = [moving[0]] if len(moving) == 1 else [0.5 * (moving[r] + moving[r + 1]) for r in range(len(moving) - 1)]
            static_part = dev.overlap_b * (1.0 - lumen[k])
            law = np.zeros_like(lumen[k])
            for pair in pairs:
                c = blur(pair)
                law += c / (static_part + c + 1e-12)
            law /= len(pairs)
            stack[k] = law.reshape(p, 2, p, 2).mean(axis=(1, 3))
        out.append(stack)
    scene.cache[key] = out
    return out
''',
)

# ----------------------------------------------------------------------------- noise scale with the tissue

change(
    '''def _noise_level(noise: Noise, cells: np.ndarray, u: np.ndarray | float) -> np.ndarray:
    """max(0, offset + scale Q(u^(1 / K))) in units of V: the largest of K values of the family."""
    k = np.maximum(np.asarray(cells, dtype=float), 1e-3)
    p = np.asarray(u, dtype=float) ** (1.0 / k)
    x = _laplace_quantile(p) if noise.family == "laplace" else ndtri(np.clip(p, 1e-300, 1.0 - 1e-16))
    return np.maximum(0.0, noise.offset + noise.scale * x)
''',
    '''def _noise_level(noise: Noise, cells: np.ndarray, u: np.ndarray | float, thickness: np.ndarray | None = None) -> np.ndarray:
    """max(0, offset + scale Q(u^(1 / K))) in units of V: the largest of K values of the family."""
    k = np.maximum(np.asarray(cells, dtype=float), 1e-3)
    p = np.asarray(u, dtype=float) ** (1.0 / k)
    x = _laplace_quantile(p) if noise.family == "laplace" else ndtri(np.clip(p, 1e-300, 1.0 - 1e-16))
    if noise.scale_per_um and thickness is not None:  # version 2: the scale of one cell grows with the tissue of the zone
        return np.maximum(0.0, noise.offset + noise.scale * (1.0 + noise.scale_per_um * thickness) * x)
    return np.maximum(0.0, noise.offset + noise.scale * x)
''',
)
change(
    '''    u = np.clip(ndtr(z), 1e-9, 1.0 - 1e-9)
    return _noise_level(noise, _noise_cells(noise, thickness), u)
''',
    '''    u = np.clip(ndtr(z), 1e-9, 1.0 - 1e-9)
    return _noise_level(noise, _noise_cells(noise, thickness), u, thickness)
''',
)

# ----------------------------------------------------------------------------- acquisition

change(
    '''def _seen_looks(scene: Scene) -> list[np.ndarray]:
    """n of 3.7 per volume: the looks of every cell that the A-scan sees, the first `looks_max` looks of
    blood counted from the top (port of chain2.seen_looks). The same for every form and seed."""
    if "seen" not in scene.cache:
        limit = scene.device.looks_max
        out = []
        for share, look in zip(scene.lumen_share, scene.looks):
''',
    '''def _seen_looks(scene: Scene, rule: str = "spec") -> list[np.ndarray]:
    """n of 3.7 per volume: the looks of every cell that the A-scan sees, the first `looks_max` looks of
    blood counted from the top (port of chain2.seen_looks). The same for every form and seed.
    rule "height" (version 2): with the looks of a lumen by its height (the forms "vl" and "vlb")."""
    if rule == "height":
        if "seen_height" not in scene.cache:
            limit = scene.device.looks_max
            out = []
            for share, look in zip(scene.lumen_share, scene.looks_height):
                blood = share.astype(np.float64) * look
                above = np.cumsum(blood, axis=0) - blood
                part = np.clip((limit - above) / np.maximum(blood, 1e-9), 0.0, 1.0)
                part = np.where(blood > 0, part, (above < limit).astype(float))
                out.append((look * part).astype(np.float32))
            scene.cache["seen_height"] = out
        return scene.cache["seen_height"]
    if "seen" not in scene.cache:
        limit = scene.device.looks_max
        out = []
        for share, look in zip(scene.lumen_share, scene.looks):
''',
)
change(
    '''def render(
    scene: Scene,
    seed: int = 1,
    form: str = "all",
    floor: bool = True,
    tails: bool = True,
    removal: bool = True,
    speckle: bool = True,
    dev: Device | None = None,
) -> Shot:
''',
    '''def _law_speckle(scene: Scene, seed: int, stream: int, dev: Device, cv: float) -> list[np.ndarray]:
    """xi of 3.7 for the forms "vl" and "vlb" (continuity/model, I2; reference: chainm.project_law): per
    volume the largest of n looks of the estimate's law, as its quantile at N(z)^(1 / n); n the looks that
    the A-scan sees by the rule of I1; the normals z, their streams and their correlation along the fast
    axis are those of `_looks_speckle`. Kept for the last seed."""
    pairs = dev.speckle_pairs
    key = ("speckle_vl", seed, stream, cv, pairs)
    if key not in scene.cache:
        for old in [k for k in scene.cache if k[0] == "speckle_vl" and (k[1] != seed or k[3:] != (cv, pairs))]:
            scene.cache.pop(old)
        out = []
        for volume, n in enumerate(_seen_looks(scene, "height")):
            rng = np.random.default_rng([seed, volume] if stream == 0 else [seed, volume, stream])
            fast_axis = 2 if volume == 0 else 1
            xi = np.ones(n.shape, dtype=np.float32)
            if cv > 0:
                zf = _normal_field(n.shape, dev.speckle_corr, rng, fast_axis, stationary=True)
                seen = n > 0
                u = np.clip(ndtr(zf[seen].astype(np.float64)), 1e-300, 1.0)
                if pairs > 0:
                    xi[seen] = look_law(cv, pairs).quantile(u ** (1.0 / n[seen].astype(np.float64)))
                else:  # log-normal looks on the looks by height (the colleague's model "L")
                    sd = np.sqrt(np.log(1.0 + cv * cv))
                    xi[seen] = np.exp(sd * ndtri(np.clip(u ** (1.0 / n[seen].astype(np.float64)), 1e-300, 1.0 - 1e-16)) - 0.5 * sd * sd)
            out.append(xi)
        scene.cache[key] = out
    return scene.cache[key]


def _project_new(scene: Scene, variant: str, signal_form: str, seed: int, cv: float, tails: bool, dev: Device) -> dict:
    """`_project` for the forms "vl" and "vlb": the looks seen by the rule of I1, the law of I2 and, for
    "vlb", the signals of an acquisition with trains. C (the noise-free signal of the labels) is without
    trains: a train is part of what one acquisition adds."""
    ranges = _cell_ranges(dev)
    p = dev.pixels
    out = {key: {name: np.zeros((p, p), dtype=np.float64) for name in SLABS} for key in ("F", "C")}
    out["T"] = np.zeros((p, p), dtype=np.float64)
    calm_sig = scene.signals[signal_form]
    sig = _train_signals(scene, seed, dev) if variant == "vlb" else calm_sig
    seen = _seen_looks(scene, "height")
    speckle = _law_speckle(scene, seed, 0, dev, cv)
    second = _law_speckle(scene, seed, 7, dev, cv) if tails else None
    above = slice(0, ranges["deep"][0])
    for volume, s in enumerate(sig):
        clean = np.where(seen[volume] > 0, s.astype(np.float64), 0.0)
        calm = clean if variant != "vlb" else np.where(seen[volume] > 0, calm_sig[volume].astype(np.float64), 0.0)
        value = clean * speckle[volume]
        for name, pick in ranges["pick"].items():
            out["F"][name] += value[pick].max(axis=0) / len(sig)
            out["C"][name] += calm[pick].max(axis=0) / len(sig)
        if tails:
            out["T"] += (clean[above] * second[volume][above]).max(axis=0) / len(sig)
    return out


def _expected_new(scene: Scene, signal_form: str, dev: Device) -> dict:
    """`_expected` for the forms "vl" and "vlb": the looks of I1 and the gain of the law of I2."""
    key = ("expected_vl", signal_form, dev.speckle_cv, dev.speckle_pairs)
    if key not in scene.cache:
        ranges = _cell_ranges(dev)
        sig = scene.signals[signal_form]
        picks = dict(ranges["pick"])
        picks["above"] = np.arange(CELLS) < ranges["deep"][0]
        out = {}
        for name, pick in picks.items():
            total = 0.0
            for volume, s in enumerate(sig):
                n = _seen_looks(scene, "height")[volume][pick]
                clean = np.where(n > 0, s[pick], 0.0).max(axis=0)
                looks = np.minimum(dev.looks_max, n.sum(axis=0))
                total = total + clean * looks_gain(dev.speckle_cv, np.maximum(looks, 0.125), dev.speckle_pairs) / len(sig)
            out[name] = total
        scene.cache[key] = out
    return scene.cache[key]


def forms_of(scene: Scene) -> list[str]:
    """The forms a scene can be rendered in."""
    return list(scene.signals) + (["vl"] if scene.looks_height is not None else []) + (["vlb"] if scene.trains is not None else [])


def _core(dev: Device) -> tuple:
    return (dev.pixels, dev.field_mm, dev.volumes, dev.slabs, dev.overlap_b, dev.speckle_cv, dev.speckle_pairs, dev.speckle_corr, dev.looks_max)


def render(
    scene: Scene,
    seed: int = 1,
    form: str = "all",
    floor: bool = True,
    tails: bool = True,
    removal: bool = True,
    speckle: bool = True,
    dev: Device | None = None,
    export: str | None = None,
) -> Shot:
''',
)
change(
    '''    dev: the scene's device with other numbers of floor or display (the fits use it); its grid, slabs and
    core numbers must be those of the scene."""
    if form not in scene.signals:
        raise ValueError(f"The scene has no form {form!r}; it has {', '.join(scene.signals)}.")
    if int(seed) != seed or seed < 0:
        raise ValueError("A seed is a whole number from 0 up.")
    seed = int(seed)
    base = scene.device
    if dev is None:
        dev = base
    elif (dev.pixels, dev.field_mm, dev.volumes, dev.slabs, dev.overlap_b, dev.speckle_cv, dev.speckle_corr, dev.looks_max) != (base.pixels, base.field_mm, base.volumes, base.slabs, base.overlap_b, base.speckle_cv, base.speckle_corr, base.looks_max):
        raise ValueError("render(dev=...) may change numbers of the floor and the display, not the grid, the slabs or the core of the scene.")
    start = time.time()
    experiment = scene.mode == "experiment"
    cv = (E3_SPECKLE_CV if experiment else dev.speckle_cv) if speckle else 0.0
    gain_v = plateau_gain(E3_SPECKLE_CV, 8.0) if experiment else plateau_gain(dev.speckle_cv, dev.looks_max)
    key = ("projection", form, seed, bool(speckle), bool(tails))
    if key not in scene.cache:
        old = [k for k in scene.cache if k[0] == "projection"]
        if len(old) >= 6:
            scene.cache.pop(old[0])
        scene.cache[key] = _project_experiment(scene, form, seed, speckle) if experiment else _project(scene, form, seed, cv, tails)
    proj = scene.cache[key]
    smooth = lambda v: ndi.gaussian_filter(v, dev.smooth_px, mode="nearest")  # noqa: E731
    flow = {name: smooth(v) for name, v in proj["F"].items()}
    clean = {name: smooth(v).astype(np.float32) for name, v in proj["C"].items()}
    raw_expected = {name: smooth(v) for name, v in _expected(scene, form).items()}
    expected = {name: (raw_expected[name] * (1.0 if experiment else dev.gain[name])).astype(np.float32) for name in SLABS}
    record: dict = {"device": dev.name, "scene": scene.name, "form": form, "seed": seed, "mode": scene.mode, "plateau_gain": gain_v}
''',
    '''    dev: the scene's device with other numbers of floor or display (the fits use it); its grid, slabs and
    core numbers must be those of the scene (for "vl" and "vlb": those of form_device(scene.device, "vl")).
    Version 2. form "vl": the looks of a lumen by its height and the estimate's law of a look, every
    capillary (no loss), with the floor, deep slab and display fitted under it; "vlb": the same with trains
    of red cells (a scene built with trains=True); "vl:NAME": the instrument of "vl" on the weighted form
    NAME of the scene. export: the display of another export of the device (forms "vl" and "vlb")."""
    variant, signal_form = form_parts(form)
    if variant is not None and scene.looks_height is None:
        raise ValueError(f"The form {form!r} needs a scene built in the mode 'judging'.")
    if signal_form not in scene.signals:
        raise ValueError(f"The scene has no form {form!r}; it has {', '.join(forms_of(scene))}.")
    if variant == "vlb" and (scene.trains is None or signal_form != "all"):
        raise ValueError("The form 'vlb' needs a scene built with trains=True and takes every capillary (no weights).")
    if int(seed) != seed or seed < 0:
        raise ValueError("A seed is a whole number from 0 up.")
    seed = int(seed)
    base = form_device(scene.device, form, export)
    if dev is None:
        dev = base
    elif _core(dev) != _core(base):
        raise ValueError("render(dev=...) may change numbers of the floor and the display, not the grid, the slabs or the core of the scene.")
    start = time.time()
    experiment = scene.mode == "experiment"
    cv = (E3_SPECKLE_CV if experiment else dev.speckle_cv) if speckle else 0.0
    gain_v = plateau_gain(E3_SPECKLE_CV, 8.0) if experiment else plateau_gain(dev.speckle_cv, dev.looks_max, dev.speckle_pairs)
    key = ("projection", form, seed, bool(speckle), bool(tails))
    if key not in scene.cache:
        old = [k for k in scene.cache if k[0] == "projection"]
        if len(old) >= 6:
            scene.cache.pop(old[0])
        if variant is not None:
            scene.cache[key] = _project_new(scene, variant, signal_form, seed, cv, tails, dev)
        else:
            scene.cache[key] = _project_experiment(scene, form, seed, speckle) if experiment else _project(scene, form, seed, cv, tails)
    proj = scene.cache[key]
    smooth = lambda v: ndi.gaussian_filter(v, dev.smooth_px, mode="nearest")  # noqa: E731
    flow = {name: smooth(v) for name, v in proj["F"].items()}
    clean = {name: smooth(v).astype(np.float32) for name, v in proj["C"].items()}
    raw_expected = {name: smooth(v) for name, v in (_expected_new(scene, signal_form, dev) if variant is not None else _expected(scene, form)).items()}
    expected = {name: (raw_expected[name] * (1.0 if experiment else dev.gain[name])).astype(np.float32) for name in SLABS}
    record: dict = {"device": dev.name, "scene": scene.name, "form": form, "seed": seed, "mode": scene.mode, "plateau_gain": gain_v, "switches": scene.switches}
    if variant is not None:
        record["instrument"] = {
            "looks": "one look per 5 um of the height of a lumen and at least one", "look_law": "mean of Weibull variates" if dev.speckle_pairs else "log-normal",
            "speckle_pairs": dev.speckle_pairs, "speckle_cv": dev.speckle_cv, "trains": variant == "vlb", "export": export or scene.device.vl.get("export"),
            "note": "start values of an experiment that is not verified yet (continuity/model)",
        }  # fmt: skip
''',
)
change(
    '''                noise[zone] = gain_v * _noise_field(spec, scene.thickness[zone], np.random.default_rng([seed, 200 + index]))
                level[zone] = gain_v * _noise_level(spec, _noise_cells(spec, scene.thickness[zone]), VISIBLE_QUANTILE)
''',
    '''                noise[zone] = gain_v * _noise_field(spec, scene.thickness[zone], np.random.default_rng([seed, 200 + index]))
                level[zone] = gain_v * _noise_level(spec, _noise_cells(spec, scene.thickness[zone]), VISIBLE_QUANTILE, scene.thickness[zone])
''',
)
change(
    '''        record.update({"white_v": white, "floor": floor, "tails": tails, "removal": removal, "loss_rule": scene.counts["loss_rule"], "loss_number": scene.counts["loss_number"] if form == "loss" else 0.0})
''',
    '''        record.update({"white_v": white, "floor": floor, "tails": tails, "removal": removal, "loss_rule": scene.counts["loss_rule"], "loss_number": scene.counts["loss_number"] if signal_form == "loss" else 0.0})
''',
)

# ----------------------------------------------------------------------------- labels

change(
    '''    form = shot.form
    weight = pieces["weight"][form]
    label_form = next((key for key in pieces["weight"] if key not in ("all", "flow")), None)
''',
    '''    form = shot.form
    variant, form = form_parts(form)  # version 2: the labels of "vl" and "vlb" are those of the form of their signal
    weight = pieces["weight"][form]
    if variant == "vlb":  # the expected ridge of a lumen in single file is lower under trains (continuity/model, I3)
        weight = weight * (1.0 - TRAIN_RIDGE_LOSS * single_file_weight(2.0 * pieces["radius_um"]))
    label_form = next((key for key in pieces["weight"] if key not in ("all", "flow")), None)
''',
)
change(
    '''        full = _expected(scene, "all")
''',
    '''        full = _expected_new(scene, "all", dev) if variant is not None else _expected(scene, "all")
''',
)

# ----------------------------------------------------------------------------- files and command line

change(
    '''def save(shot: Shot, out_dir: str | Path, name: str, label_arrays: dict | None = None) -> list[Path]:
    """NAME__DEVICE__FORM__sSEED__SLAB.png, NAME__DEVICE__FORM__sSEED__labels.npz and ...__record.json."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = f"{name}__{shot.device.name}__{shot.form}__s{shot.seed}"
''',
    '''def file_stem(name: str, device_name: str, form: str, seed: int, switches: dict | None = None, export: str | None = None) -> str:
    """First part of the file names of a render: NAME__DEVICE__FORM__sSEED, as version 1 wrote it. Version 2:
    a network with switches has them after its name (NAME~no_nfl+drawnlt15__...), another export than the
    device's default after the form (vl-giarratano); "vl:x" is written vl-x."""
    default = DEVICES[device_name].vl.get("export") if device_name in DEVICES else None
    tail = f"-{export}" if export and export != default else ""
    return f"{name}{switch_tag(switches)}__{device_name}__{form.replace(':', '-')}{tail}__s{seed}"


def save(shot: Shot, out_dir: str | Path, name: str, label_arrays: dict | None = None) -> list[Path]:
    """NAME__DEVICE__FORM__sSEED__SLAB.png, NAME__DEVICE__FORM__sSEED__labels.npz and ...__record.json
    (the first part of the names: file_stem)."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = file_stem(name, shot.device.name, shot.form, shot.seed, shot.record.get("switches"), shot.record.get("instrument", {}).get("export"))
''',
)
change(
    '''    parser.add_argument("--no-labels", action="store_true")
    args = parser.parse_args(argv)
    net = load_network(args.prefix)
    scene = build_scene(net, args.device, label_layers=not args.no_labels)
    name = args.name or Path(args.prefix).name
    for form in args.forms.split(","):
        shot = render(scene, args.seed, form)
''',
    '''    parser.add_argument("--no-labels", action="store_true")
    parser.add_argument("--drawn-cut-um", type=float, default=None, help="12, 15 or 20: drawn pieces of the trees under this lumen (in an eye of average calibre) are left out")
    parser.add_argument("--no-nerve-fibre-bed", action="store_true", help="the bed of the nerve fibre layer is left out")
    parser.add_argument("--course-rule", default=None, help="T6@20: the course rule of the thin-twigs experiment")
    parser.add_argument("--export", default=None, help="forms vl and vlb: the display of another export of the device")
    args = parser.parse_args(argv)
    net = load_network(args.prefix)
    forms = args.forms.split(",")
    scene = build_scene(net, args.device, label_layers=not args.no_labels, drawn_cut_um=args.drawn_cut_um, nerve_fibre_bed=not args.no_nerve_fibre_bed, course_rule=args.course_rule, trains="vlb" in forms)
    name = args.name or Path(args.prefix).name
    for form in forms:
        shot = render(scene, args.seed, form, export=args.export if form_parts(form)[0] else None)
''',
)
change(
    '''    parser.add_argument("--forms", default="all,loss", help="all: every capillary; loss: after the stand-in loss")
''',
    '''    parser.add_argument("--forms", default="all,loss", help="all: every capillary; loss: after the stand-in loss; vl, vlb: the instrument of the continuity experiment (vlb with trains of red cells)")
''',
)

# ----------------------------------------------------------------------------- after the verification (16:40 UTC)
# continuity/verify/verify_answer.md: the overlap constant is a fitted number once a capillary has one look
# (fault 4), so the forms "vl" and "vlb" get an overlap constant of their own (Device.vl["overlap_b"]) and the
# scene keeps their signals beside those of version 1; and the gain of the plateau can be asked for a device,
# so that no caller gets the log-normal gain for a device of the new forms without a word (fault 13).

change(
    '''def _signals(cover: np.ndarray, moving: list, looks: np.ndarray | None, dev: Device, overlap_b: float, looks_h: np.ndarray | None = None) -> tuple[list, list, list, list]:
''',
    '''def _signals(cover: np.ndarray, moving: list, looks: np.ndarray | None, dev: Device, overlap_b: float, looks_h: np.ndarray | None = None,
             second_b: float | None = None, second: dict | None = None) -> tuple[list, list, list, list]:  # fmt: skip
''',
)
change(
    '''    Returns (signals[form][volume], lumen_share[volume], looks[volume])."""
''',
    '''    Returns (signals[form][volume], lumen_share[volume], looks[volume]).
    second_b (version 2): a second overlap constant; the signals under it are put into second["signals"]."""
''',
)
change(
    '''    out = [[] for _ in range(1 + len(moving))]
    shares, seen, seen_h = [], [], []
    for fast_axis in (1, 0)[: dev.volumes]:
        stacks = [np.zeros((CELLS, dev.pixels, dev.pixels), dtype=np.float32) for _ in out]
''',
    '''    out = [[] for _ in range(1 + len(moving))]
    out2 = [[] for _ in out] if second_b is not None else None
    shares, seen, seen_h = [], [], []
    for fast_axis in (1, 0)[: dev.volumes]:
        stacks = [np.zeros((CELLS, dev.pixels, dev.pixels), dtype=np.float32) for _ in out]
        stacks2 = [np.zeros((CELLS, dev.pixels, dev.pixels), dtype=np.float32) for _ in out] if out2 is not None else None
''',
)
change(
    '''            denominator = overlap_b * (1.0 - o) + o + 1e-12
            stacks[0][k] = _sample(o / denominator)
            for j, stack in enumerate(moving):
                og = ndi.gaussian_filter(stack[k].astype(np.float32) / 255.0, sig, mode="constant")
                stacks[j + 1][k] = _sample(og / denominator)
''',
    '''            denominator = overlap_b * (1.0 - o) + o + 1e-12
            stacks[0][k] = _sample(o / denominator)
            if stacks2 is not None:
                denominator2 = second_b * (1.0 - o) + o + 1e-12
                stacks2[0][k] = _sample(o / denominator2)
            for j, stack in enumerate(moving):
                og = ndi.gaussian_filter(stack[k].astype(np.float32) / 255.0, sig, mode="constant")
                stacks[j + 1][k] = _sample(og / denominator)
                if stacks2 is not None:
                    stacks2[j + 1][k] = _sample(og / denominator2)
''',
)
change(
    '''        for form, stack in zip(out, stacks):
            form.append(stack)
        shares.append(share)
''',
    '''        for form, stack in zip(out, stacks):
            form.append(stack)
        if out2 is not None:
            for form, stack in zip(out2, stacks2):
                form.append(stack)
        shares.append(share)
''',
)
change(
    '''    return out, shares, seen, seen_h
''',
    '''    if out2 is not None and second is not None:
        second["signals"] = out2
    return out, shares, seen, seen_h
''',
)
change(
    '''    stacks, lumen_share, seen, seen_h = _signals(cover, moving, looks, dev, dev.overlap_b if mode == "judging" else E3_OVERLAP_B, looks_h)
    signals = {"all": stacks[0]}
    for j, (key, _) in enumerate(weighted):
        signals[key] = stacks[j + 1]
    for key, value in forms.items():
        if value is None and key != "all":
            signals[key] = signals["all"]
''',
    '''    new_b = dev.vl.get("overlap_b") if mode == "judging" else None
    if new_b is not None and float(new_b) == float(dev.overlap_b):
        new_b = None
    second: dict = {}
    stacks, lumen_share, seen, seen_h = _signals(cover, moving, looks, dev, dev.overlap_b if mode == "judging" else E3_OVERLAP_B, looks_h, new_b, second)
    signals = {"all": stacks[0]}
    for j, (key, _) in enumerate(weighted):
        signals[key] = stacks[j + 1]
    for key, value in forms.items():
        if value is None and key != "all":
            signals[key] = signals["all"]
    signals_vl = None
    if new_b is not None:  # the forms "vl" and "vlb" have an overlap constant of their own: their signals beside the others
        signals_vl = {"all": second["signals"][0]}
        for j, (key, _) in enumerate(weighted):
            signals_vl[key] = second["signals"][j + 1]
        for key, value in forms.items():
            if value is None and key != "all":
                signals_vl[key] = signals_vl["all"]
''',
)
change(
    '''looks_height=seen_h if mode == "judging" else None, switches=switches, trains=train_data)  # fmt: skip''',
    '''looks_height=seen_h if mode == "judging" else None, switches=switches, trains=train_data, signals_vl=signals_vl)  # fmt: skip''',
)
change(
    '''    trains: dict | None = None  # what the form "vlb" needs: the lumens that carry a train as painted entries, the cover of all others
''',
    '''    trains: dict | None = None  # what the form "vlb" needs: the lumens that carry a train as painted entries, the cover of all others
    signals_vl: dict | None = None  # the signals of the forms "vl" and "vlb" where their overlap constant is not the device's (Device.vl["overlap_b"]); None: `signals`
''',
)
change(
    '''        stack = scene.signals["all"][volume].copy()
''',
    '''        stack = (scene.signals_vl or scene.signals)["all"][volume].copy()
''',
)
change(
    '''    calm_sig = scene.signals[signal_form]
''',
    '''    calm_sig = (scene.signals_vl or scene.signals)[signal_form]
''',
)
change(
    '''        ranges = _cell_ranges(dev)
        sig = scene.signals[signal_form]
        picks = dict(ranges["pick"])
        picks["above"] = np.arange(CELLS) < ranges["deep"][0]
''',
    '''        ranges = _cell_ranges(dev)
        sig = (scene.signals_vl or scene.signals)[signal_form]
        picks = dict(ranges["pick"])
        picks["above"] = np.arange(CELLS) < ranges["deep"][0]
''',
)
change(
    '''def plateau_gain(cv: float = 0.45, cells: float = 8.0, pairs: int = 0) -> float:
    """The signal of a vessel with at least `cells` looks after the maximum over its cells: the unit "V"
    of noise and display (specification 3.7)."""
    return float(looks_gain(cv, float(cells), pairs))
''',
    '''def plateau_gain(cv: float | Device = 0.45, cells: float = 8.0, pairs: int = 0) -> float:
    """The signal of a vessel with at least `cells` looks after the maximum over its cells: the unit "V"
    of noise and display (specification 3.7). Without `pairs` the looks are log-normal, as in version 1.
    With a Device in place of `cv`: the gain of that device (its speckle, its limit of looks and the law of
    its look); for a device of the forms "vl" and "vlb" call it so: plateau_gain(form_device(dev, "vl"))."""
    if isinstance(cv, Device):
        return float(looks_gain(cv.speckle_cv, float(cv.looks_max), cv.speckle_pairs))
    return float(looks_gain(cv, float(cells), pairs))
''',
)
change(
    '''"speckle_pairs": dev.speckle_pairs, "speckle_cv": dev.speckle_cv, "trains": variant == "vlb",''',
    '''"speckle_pairs": dev.speckle_pairs, "speckle_cv": dev.speckle_cv, "overlap_b": dev.overlap_b, "looks_max": dev.looks_max, "trains": variant == "vlb",''',
)
change(
    '''            "note": "start values of an experiment that is not verified yet (continuity/model)",
''',
    '''            "note": "the instrument of the continuity experiment (continuity/model; I1, I2 and for vlb I3); after its verification speckle_cv and overlap_b are fitted numbers (render/update.md)",
''',
)


def main() -> None:
    text = SNAPSHOT.read_text()
    assert hashlib.md5(text.encode()).hexdigest() == MD5, "the snapshot is not the one this script was written for"
    new = text
    numbers = json.loads((HERE / "vl_numbers.json").read_text())
    literal = pprint.pformat(numbers, width=180, sort_dicts=False)
    for number, (old, replacement) in enumerate(CHANGES):
        replacement = replacement.replace("@VL_NUMBERS@", literal)
        found = new.count(old)
        if found != 1:
            raise SystemExit(f"change {number}: its text occurs {found} times in the module (must be once):\n{old[:200]}")
        new = new.replace(old, replacement)
    (HERE / "octa_render.py").write_text(new)
    diff = difflib.unified_diff(text.splitlines(keepends=True), new.splitlines(keepends=True), "octa_render.py (version 1, round3/render_v1)", "octa_render.py (version 2)")
    (HERE / "octa_render_v2.patch").write_text("".join(diff))
    print(f"{len(CHANGES)} changes; {len(text.splitlines())} -> {len(new.splitlines())} lines; md5 {hashlib.md5(new.encode()).hexdigest()}")


if __name__ == "__main__":
    main()
