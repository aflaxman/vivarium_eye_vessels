"""Make the patched copy of the common renderer (looks by height, I1; the estimate's law of a look, I2)
from the snapshot octa/round3/render_v1/octa_render.py, and the patch that turns the one into the other.

    python3 make_patch.py     -> octa_render.py (patched copy), octa_render_vl.patch (diff -u)

Every replacement must match exactly once; the script stops otherwise (the renderer has changed)."""
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[3] / "round3" / "render_v1" / "octa_render.py"
text = SOURCE.read_text()


def swap(old: str, new: str) -> None:
    global text
    if text.count(old) != 1:
        raise SystemExit(f"{text.count(old)} matches of: {old[:80]!r}")
    text = text.replace(old, new)


swap("from scipy.special import ndtr, ndtri\n", "from scipy.special import gamma as gamma_fn\nfrom scipy.special import ndtr, ndtri\n")
swap(
    "    speckle_cv: float = 0.45\n",
    "    speckle_cv: float = 0.45\n"
    "    speckle_pairs: int = 0  # pairs of repeats behind one look: the look is the estimate's (mean of so many Weibull variates); 0: log-normal, as chapter 3 stood\n",
)
swap("overlap_b=0.32, speckle_cv=0.45, speckle_corr=0.15, looks_max=8.0,", "overlap_b=0.32, speckle_cv=0.60, speckle_pairs=1, speckle_corr=0.15, looks_max=8.0,")
swap("overlap_b=0.50, speckle_cv=0.30, speckle_corr=0.15, looks_max=8.0,", "overlap_b=0.50, speckle_cv=0.35, speckle_pairs=3, speckle_corr=0.15, looks_max=8.0,")
swap("overlap_b=0.55, speckle_cv=0.30, speckle_corr=0.5, looks_max=8.0,", "overlap_b=0.55, speckle_cv=0.35, speckle_pairs=3, speckle_corr=0.5, looks_max=8.0,")
swap(
    '''def looks_gain(cv: float, looks: float | np.ndarray) -> float | np.ndarray:
    """Expected largest of `looks` independent log-normal looks of mean 1 (specification 3.7); looks may be
    fractional. For an array of looks: from a table in steps of an eighth of a look, up to 16."""
    if cv <= 0:
        return 1.0 if np.isscalar(looks) else np.ones_like(np.asarray(looks, dtype=float))
''',
    '''def weibull_shape(cv: float) -> float:
    """Shape of the Weibull law whose coefficient of variation is `cv`."""
    lo, hi = 0.3, 50.0
    for _ in range(80):
        k = 0.5 * (lo + hi)
        c = np.sqrt(gamma_fn(1.0 + 2.0 / k) / gamma_fn(1.0 + 1.0 / k) ** 2 - 1.0)
        lo, hi = (k, hi) if c > cv else (lo, k)
    return 0.5 * (lo + hi)


class LookLaw:
    """The distribution of one look as a table of quantiles: the mean of `pairs` independent Weibull variates,
    scaled to mean 1 and to the coefficient of variation `cv` of the look (each variate has cv x sqrt(pairs)).
    It has the low values of the decorrelation estimate of one pair of repeats, which a log-normal law of
    the same spread has not (continuity/model: experiments 6 and 8). The same table on every machine."""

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


def looks_gain(cv: float, looks: float | np.ndarray, pairs: int = 0) -> float | np.ndarray:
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
swap(
    '''def plateau_gain(cv: float = 0.45, cells: float = 8.0) -> float:''',
    '''def plateau_gain(cv: float = 0.45, cells: float = 8.0, pairs: int = 0) -> float:''',
)
swap("    return float(looks_gain(cv, float(cells)))\n", "    return float(looks_gain(cv, float(cells), pairs))\n")
swap(
    "            per_um = 1.0 / DZ_UM + 1.0 / np.maximum(2.0 * h, 1e-9)\n",
    "            per_um = np.maximum(1.0 / DZ_UM, 1.0 / np.maximum(2.0 * h, 1e-9))  # one look per 5 um of height and at least one\n",
)
swap(
    '''    key = ("speckle", seed, stream, cv)
    if key not in scene.cache:''',
    '''    pairs = scene.device.speckle_pairs
    key = ("speckle", seed, stream, cv, pairs)
    if key not in scene.cache:''',
)
swap(
    '''            zf = _normal_field(n.shape, dev.speckle_corr, rng, fast_axis, stationary=True).astype(np.float64)
''',
    '''            zf = _normal_field(n.shape, dev.speckle_corr, rng, fast_axis, stationary=True).astype(np.float64)
            if pairs > 0:  # the largest of n looks of the estimate's law: its quantile at N(z)^(1/n)
                xi = np.ones(n.shape, dtype=np.float32)
                seen = n > 0
                u = np.clip(ndtr(zf[seen]), 1e-300, 1.0)
                xi[seen] = look_law(cv, pairs).quantile(u ** (1.0 / n[seen].astype(np.float64)))
                out.append(xi)
                continue
''',
)
swap(
    "total = total + clean * looks_gain(dev.speckle_cv, np.maximum(looks, 0.125)) / len(sig)",
    "total = total + clean * looks_gain(dev.speckle_cv, np.maximum(looks, 0.125), dev.speckle_pairs) / len(sig)",
)
swap(
    "(dev.pixels, dev.field_mm, dev.volumes, dev.slabs, dev.overlap_b, dev.speckle_cv, dev.speckle_corr, dev.looks_max) != (base.pixels, base.field_mm, base.volumes, base.slabs, base.overlap_b, base.speckle_cv, base.speckle_corr, base.looks_max)",
    "(dev.pixels, dev.field_mm, dev.volumes, dev.slabs, dev.overlap_b, dev.speckle_cv, dev.speckle_pairs, dev.speckle_corr, dev.looks_max) != (base.pixels, base.field_mm, base.volumes, base.slabs, base.overlap_b, base.speckle_cv, base.speckle_pairs, base.speckle_corr, base.looks_max)",
)
swap(
    "gain_v = plateau_gain(E3_SPECKLE_CV, 8.0) if experiment else plateau_gain(dev.speckle_cv, dev.looks_max)",
    "gain_v = plateau_gain(E3_SPECKLE_CV, 8.0) if experiment else plateau_gain(dev.speckle_cv, dev.looks_max, dev.speckle_pairs)",
)
(HERE / "octa_render.py").write_text(text)
diff = subprocess.run(["diff", "-u", "--label", "octa_render.py (round3/render_v1)", "--label", "octa_render.py (looks by height; the estimate's law)", str(SOURCE), str(HERE / "octa_render.py")], capture_output=True, text=True).stdout
(HERE / "octa_render_vl.patch").write_text(diff)
print(f"octa_render.py: {len(text.splitlines())} lines; patch: {len(diff.splitlines())} lines, {sum(1 for l in diff.splitlines() if l.startswith('+') and not l.startswith('+++'))} added, {sum(1 for l in diff.splitlines() if l.startswith('-') and not l.startswith('---'))} removed")
