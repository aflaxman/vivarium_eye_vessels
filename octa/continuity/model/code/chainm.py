"""The final chain of the instrument specification (chapter 3 as revised) as a library, with the candidate
mechanisms of the continuity work as switches.

What is the specification's and comes unchanged from its own scripts (`answer_work/scripts/chain2.py` on
`chain_attack.py`, read only): the looks an A-scan sees, speckle per cell, the maximum over the cells of a
slab (`project_looks`), the zone noise, the tail, the composition and the display. This module builds the
scene another way (the occupancy as a list of painted entries, so that the moving share of a lumen can be
painted again for every repeat without walking the segments again) and is checked against the
specification's own arrays and pictures in `test_chainm.py`.

Start values of the final specification (3.4, 3.7): speckle 0.45 / 0.30 / 0.30 and overlap constant 0.32 /
0.50 / 0.55 on AngioVue / Triton / PLEX Elite at 3 mm; 8 looks seen; slabs cut from the layer file.

What is new here (each a switch of `Scene.acquire`):

  trains   red cells in single file. Every vessel of the capillary model carries a train of cells:
           centres a renewal process with gamma spacings (mean `SPACING_UM` 20 um, SD `SPACING_SD_UM` 8 um:
           Bedggood 2024, Neriyanuri 2023, Ding 2025), each cell `CELL_UM` 9 um long (the published share of
           the length that cells occupy, 0.41 to 0.48, times the spacing). Between the repeats of a B-scan
           the train moves by speed x interscan time. The moving share of a lumen at a repeat is the lumen
           where a cell is, over the mean share `F_REF` of a train of the published spacing, so that a
           capillary keeps on average the signal the chain was calibrated with. A pair of repeats sees the
           mean of its two times; the signal of a cell of the volume is the mean over the pairs of
               s = W c / (B (1 - o) + c),   c = (m_r + m_r+1) / 2,   m_r = G(moving share at repeat r)
           (o the share of the beam over lumen, W the flow weight of the lumen under the beam). Plasma
           between two cells scatters nothing: it is neither in c nor in the static part. Vessels wider
           than `SINGLE_FILE_UM` 8 um lose the modulation linearly up to `MANY_FILES_UM` 12 um.
  density  cells per length of every vessel relative to the mean capillary, from a solved haematocrit
           (rbc.py): the spacing of its train is 20 um over that number (or, without trains, its moving
           share is the mean share of such a train over `F_REF`).
  speed    red-cell speed of every vessel (mm/s) for the flow weight of 3.3 and for the movement of the
           train; without it every vessel is saturated and trains move at `V_PUBLISHED` 1.3 mm/s.
  drawn    which segments are drawn at all (a slab with less in it).
  noise    the static noise of 3.9 on or off.
"""
from __future__ import annotations

import json
import sys
from dataclasses import replace
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import ndimage as ndi
from scipy.interpolate import RegularGridInterpolator
from scipy.special import gamma as gamma_fn, ndtr
from scipy.signal import lfilter
from scipy.stats import gamma as gamma_law

OCTA = Path(__file__).resolve().parents[3]
ANSWER = OCTA / "design" / "judging_instrument" / "answer_work" / "scripts"
sys.path.insert(0, str(ANSWER))
import chain2 as c2  # noqa: E402
from chain2 import ch  # noqa: E402

_names: dict = {}
exec(compile((ANSWER / "x4_presets.py").read_text(), "x4_presets.py", "exec"), _names)
PRESETS = _names["PRESETS"]

START = {"angiovue_3mm": {"cv": 0.45, "b": 0.32}, "triton_3mm": {"cv": 0.30, "b": 0.50}, "plex_3mm": {"cv": 0.30, "b": 0.55}}
REPEATS = {"angiovue_3mm": 2, "triton_3mm": 4, "plex_3mm": 4}  # B-scans per place and volume (imaging table: instrument parameters)
LOOKS_MAX = 8.0
FINE, MARGIN, DZ = ch.FINE, ch.MARGIN, ch.DZ_UM

SPACING_UM, SPACING_SD_UM = 20.0, 8.0
CELL_UM = 9.0
SINGLE_FILE_UM, MANY_FILES_UM = 8.0, 12.0
V_PUBLISHED = 1.3  # mm/s
ALPHA_PER_MS, V_REF = ch.ALPHA_PER_MS, ch.V_REF
MOVING_SCALE = 100.0  # the moving share is stored as uint8 in hundredths, so that it can pass 1
_LAWS: dict = {}


def mean_fill(relative_density: np.ndarray | float = 1.0) -> np.ndarray:
    """Share of the length of a vessel that cells occupy, for a train whose cells per length are
    `relative_density` times the published ones: E[min(cell, spacing)] / E[spacing]."""
    rel = np.atleast_1d(np.asarray(relative_density, float))
    k = (SPACING_UM / SPACING_SD_UM) ** 2
    out = np.zeros(len(rel))
    for i, r in enumerate(rel):
        if r <= 0:
            continue
        law = gamma_law(k, scale=SPACING_UM / r / k)
        # E[min(c, S)] = c - E[(c - S)+] = c - integral of the distribution function from 0 to c
        x = np.linspace(0.0, CELL_UM, 400)
        out[i] = (CELL_UM - np.trapezoid(law.cdf(x), x)) / (SPACING_UM / r)
    return out if np.ndim(relative_density) else float(out[0])


F_REF = float(mean_fill(1.0))


PAIRS = {"angiovue_3mm": 1, "triton_3mm": 3, "plex_3mm": 3}  # pairs of repeats per place and volume


def weibull_shape(cv: float) -> float:
    """Shape of the Weibull law whose coefficient of variation is `cv`."""
    lo, hi = 0.3, 50.0
    for _ in range(80):
        k = 0.5 * (lo + hi)
        c = np.sqrt(gamma_fn(1.0 + 2.0 / k) / gamma_fn(1.0 + 1.0 / k) ** 2 - 1.0)
        lo, hi = (k, hi) if c > cv else (lo, k)
    return 0.5 * (lo + hi)


class LookLaw:
    """The distribution of one look, as a table of quantiles: the mean of `pairs` independent Weibull
    variates, scaled to mean 1 and to the coefficient of variation `cv` of the look (each variate then has
    cv x sqrt(pairs)). The Weibull law has the low values and the skewness of the amplitude-decorrelation
    estimate of one pair of repeats (mc_family.py), which a log-normal law of the same CV does not."""

    def __init__(self, cv: float, pairs: int, samples: int = 2_000_000):
        self.cv, self.pairs = cv, pairs
        k = weibull_shape(cv * np.sqrt(pairs))
        rng = np.random.default_rng([20261203, pairs, int(round(1000 * cv))])
        x = rng.weibull(k, size=(samples, pairs)).mean(axis=1)
        x.sort()
        self.table = (x / x.mean()).astype(np.float64)
        self.shape = k

    def quantile(self, u: np.ndarray) -> np.ndarray:
        return np.interp(u * (len(self.table) - 1), np.arange(len(self.table)), self.table)

    def gain(self, looks: float) -> float:
        """Expected largest of `looks` looks."""
        u = (np.arange(200001) + 0.5) / 200001.0
        return float(np.mean(self.quantile(u ** (1.0 / looks))))


def project_law(sig3, dev, law: LookLaw, seed: int, slabs: dict, looks_max: float, stream: int = 0) -> dict:
    """`chain2.project_looks` with another law of the look: the same normals (stream, correlation along the
    fast axis), the same looks seen, the largest of n looks as the quantile at N(z)^(1/n)."""
    centre = (dev.z0_um + DZ * (np.arange(dev.cells) + 0.5))[:, None, None]
    out = {name: np.zeros((dev.pixels, dev.pixels)) for name in slabs}
    for volume, (s, o, lk) in enumerate(sig3):
        rng = np.random.default_rng([seed, volume] if stream == 0 else [seed, volume, stream])
        fast_axis = 2 if volume == 0 else 1
        phi, _ = c2.seen_looks(o, lk, looks_max)
        clean = np.where(phi > 0, s.astype(np.float64), 0.0)
        zf = rng.standard_normal(s.shape).astype(np.float32)
        if dev.speckle_corr > 0:
            rho = dev.speckle_corr
            zf = lfilter([np.sqrt(1.0 - rho * rho)], [1.0, -rho], zf, axis=fast_axis).astype(np.float32)
            zf /= zf.std()
        seen = phi > 0
        u = np.clip(ndtr(zf[seen].astype(np.float64)), 1e-300, 1.0)
        value = np.zeros(s.shape)
        value[seen] = clean[seen] * law.quantile(u ** (1.0 / phi[seen]))
        for name, (top, bottom) in slabs.items():
            pick = (centre >= np.asarray(top)[None]) & (centre < np.asarray(bottom)[None])
            out[name] += np.where(pick, value, 0.0).max(axis=0) / len(sig3)
    return out


def single_file_weight(d_um: np.ndarray) -> np.ndarray:
    return np.clip((MANY_FILES_UM - np.asarray(d_um, float)) / (MANY_FILES_UM - SINGLE_FILE_UM), 0.0, 1.0)


def load_net(net: str, folder: Path):
    nodes = pd.read_parquet(folder / f"{net}_nodes.parquet").reset_index(drop=True)
    segments = pd.read_parquet(folder / f"{net}_segments.parquet").reset_index(drop=True)
    meta = json.loads((folder / f"{net}.json").read_text())
    layers = dict(np.load(folder / f"{net}_layers.npz"))
    return nodes, segments, meta, layers


class Scene:
    """One network seen by one preset: surfaces and slabs, depth axis, the painted entries."""

    def __init__(self, net: str, device: str, folder: Path, verbose: bool = False):
        self.net, self.device = net, device
        self.nodes, self.segments, self.meta, layers = load_net(net, folder)
        self.preset = dict(PRESETS[device])
        dev = replace(ch.DEVICES[device], b=START[device]["b"])
        self.cv = START[device]["cv"]
        self.gain = ch.plateau_gain(self.cv, LOOKS_MAX)
        self.repeats = REPEATS[device]
        cx, cy = self.meta["field"]["centre"]
        self.centre = (cx, cy)
        P, p = dev.pixels, dev.pitch_um / 1000.0
        half = dev.field_mm / 2
        gx, gy = np.meshgrid(cx - half + (np.arange(P) + 0.5) * p, cy + half - (np.arange(P) + 0.5) * p)
        self.gx, self.gy = gx, gy

        def surface(key):
            f = RegularGridInterpolator((layers["y"], layers["x"]), 1000.0 * layers[key].astype(float), bounds_error=False, fill_value=None)
            return f(np.stack([gy, gx], axis=-1))

        ipl_inl, opl_onl, bm = surface("z_ipl_inl"), surface("z_opl_onl"), surface("z_rpe")
        rpe = bm - 0.25 * (80.0 + 9.0 * np.exp(-((np.hypot(gx, gy) / 0.5) ** 2)))  # capillary specification, version 2, 2.1 (as A4)
        if device.startswith("plex"):
            cut, bottom = 0.7 * (rpe - 110.0), rpe - 110.0
        else:
            cut, bottom = ipl_inl - 9.0, opl_onl + 9.0
        bottom = np.maximum(bottom, cut)
        self.cut, self.bottom = cut, bottom
        self.NEG = np.full((P, P), -1e9)
        self.bounds = {"superficial": (self.NEG, cut), "deep": (cut, bottom), "all": (self.NEG, bottom)}
        self.layers = layers
        z_um = 1000.0 * self.nodes["depth"].to_numpy(float)
        r_um = 1000.0 * self.segments["radius"].to_numpy(float)
        za, zb = z_um[self.segments["a"].to_numpy()], z_um[self.segments["b"].to_numpy()]
        z_top = min(-10.0, float(np.nanmin(np.minimum(za, zb) - r_um)))
        z_bottom = max(float(opl_onl.max()) + 20.0, float(bottom.max()), float(np.nanmax(np.maximum(za, zb) + r_um)))
        z0 = 5.0 * np.floor(z_top / 5.0)
        self.dev = replace(dev, z0_um=float(z0), cells=int(np.ceil((z_bottom - z0) / 5.0)))
        self.thick = {"inner": np.maximum(cut, 0.0), "outer": np.maximum(bottom - np.maximum(cut, 0.0), 0.0)}
        self._paint_entries()
        self.drawn = None
        self.cover, self.looks = self._static(None)
        if verbose:
            print(f"{net} {device}: {self.dev.cells} cells from {z0:.0f} um, {len(self.e_idx)} entries, {len(self.u_idx)} painted voxels", flush=True)

    # ------------------------------------------------------------------ occupancy as entries
    def _paint_entries(self) -> None:
        dev, nodes, segments = self.dev, self.nodes, self.segments
        f_um = dev.fine_um
        n = dev.pixels * FINE + 2 * MARGIN
        self.n = n
        cells = dev.cells
        a, b = segments["a"].to_numpy(), segments["b"].to_numpy()
        x, y, z = (nodes[c].to_numpy(float) for c in ("x", "y", "depth"))
        half = dev.field_mm / 2.0
        cx, cy = self.centre
        ax, bx = (x[a] - cx + half) * 1000.0 / f_um + MARGIN, (x[b] - cx + half) * 1000.0 / f_um + MARGIN
        ay, by = (half - (y[a] - cy)) * 1000.0 / f_um + MARGIN, (half - (y[b] - cy)) * 1000.0 / f_um + MARGIN
        az, bz = z[a] * 1000.0, z[b] * 1000.0
        radius_um = segments["radius"].to_numpy(float) * 1000.0
        idx_parts, cov_parts, look_parts, t_parts, seg_parts, alt_parts = [], [], [], [], [], []
        for i in range(len(a)):
            r_um = radius_um[i]
            if not np.isfinite(r_um) or r_um <= 0.2:
                continue
            r = r_um / f_um
            x0, x1 = int(np.floor(min(ax[i], bx[i]) - r - 1)), int(np.ceil(max(ax[i], bx[i]) + r + 1))
            y0, y1 = int(np.floor(min(ay[i], by[i]) - r - 1)), int(np.ceil(max(ay[i], by[i]) + r + 1))
            x0, x1, y0, y1 = max(x0, 0), min(x1, n), max(y0, 0), min(y1, n)
            if x1 <= x0 or y1 <= y0:
                continue
            px = np.arange(x0, x1) + 0.5 - ax[i]
            py = (np.arange(y0, y1) + 0.5 - ay[i])[:, None]
            dx, dy = bx[i] - ax[i], by[i] - ay[i]
            l2 = dx * dx + dy * dy
            t = np.clip((px * dx + py * dy) / l2, 0.0, 1.0) if l2 > 1e-9 else np.zeros((y1 - y0, x1 - x0))
            dist = np.hypot(px - t * dx, py - t * dy)
            cov = np.clip(r - dist + 0.5, 0.0, 1.0)
            mask = cov > 0
            if not mask.any():
                continue
            zc = az[i] + t * (bz[i] - az[i])
            h = np.sqrt(np.maximum(r_um * r_um - (dist * f_um) ** 2, 0.0))
            klo = np.floor((zc - h - dev.z0_um) / DZ).astype(int)
            khi = np.floor((zc + h - dev.z0_um) / DZ).astype(int)
            value = np.round(cov * 255.0).astype(np.uint8)
            tq = np.round(t * 255.0).astype(np.uint8)
            per_um = 1.0 / DZ + 1.0 / np.maximum(2.0 * h, 1e-9)
            base = np.arange(y0, y1)[:, None] * n + np.arange(x0, x1)[None, :]
            for k in range(max(int(klo[mask].min()), 0), min(int(khi[mask].max()), cells - 1) + 1):
                m = mask & (klo <= k) & (khi >= k)
                if not m.any():
                    continue
                top = dev.z0_um + DZ * k
                hk = np.clip(np.minimum(zc + h, top + DZ) - np.maximum(zc - h, top), 0.0, DZ)
                phi = np.where(h > 1e-6, hk * per_um, 1.0)
                idx_parts.append((k * n * n + base[m]).astype(np.int32))
                cov_parts.append(value[m])
                look_parts.append(np.clip(np.round(100.0 * phi[m]), 0, 255).astype(np.uint8))
                # the other rule: one look per 5 um of height and at least one in all (no "one more")
                alt = np.where(h > 1e-6, hk * np.maximum(1.0 / DZ, 1.0 / np.maximum(2.0 * h, 1e-9)), 1.0)
                alt_parts.append(np.clip(np.round(100.0 * alt[m]), 0, 255).astype(np.uint8))
                t_parts.append(tq[m])
                seg_parts.append(np.full(int(m.sum()), i, np.int32))
        idx = np.concatenate(idx_parts)
        order = np.argsort(idx, kind="stable")
        self.e_idx = idx[order]
        self.e_cov = np.concatenate(cov_parts)[order]
        self.e_look = np.concatenate(look_parts)[order]
        self.e_look_height = np.concatenate(alt_parts)[order]
        self.looks_rule = "spec"
        self.e_t = np.concatenate(t_parts)[order]
        self.e_seg = np.concatenate(seg_parts)[order]
        self.starts = np.flatnonzero(np.r_[True, self.e_idx[1:] != self.e_idx[:-1]])
        self.u_idx = self.e_idx[self.starts]

    def _dense(self, values: np.ndarray) -> np.ndarray:
        out = np.zeros(self.dev.cells * self.n * self.n, np.uint8)
        out[self.u_idx] = np.maximum.reduceat(values, self.starts)
        return out.reshape(self.dev.cells, self.n, self.n)

    def _static(self, drawn: np.ndarray | None):
        look = self.e_look if self.looks_rule == "spec" else self.e_look_height
        if drawn is None:
            return self._dense(self.e_cov), self._dense(look)
        keep = drawn[self.e_seg]
        return self._dense(self.e_cov * keep), self._dense(look * keep)

    def set_drawn(self, drawn: np.ndarray | None) -> None:
        """Draw only the segments of the mask (None: all)."""
        same = (drawn is None and self.drawn is None) or (drawn is not None and self.drawn is not None and np.array_equal(drawn, self.drawn))
        if not same:
            self.drawn = None if drawn is None else drawn.copy()
            self.cover, self.looks = self._static(self.drawn)

    def set_looks(self, rule: str) -> None:
        """"spec": a lumen has one look and one more for every 5 um of its height (3.2 of the specification).
        "height": one look for every 5 um of its height and at least one."""
        assert rule in ("spec", "height")
        if rule != self.looks_rule:
            self.looks_rule = rule
            self.cover, self.looks = self._static(self.drawn)

    def moving(self, factor: np.ndarray) -> np.ndarray:
        """The moving share of every painted voxel in hundredths: the lumen share times a factor per entry."""
        v = self.e_cov.astype(np.float32) * (MOVING_SCALE / 255.0) * factor
        if self.drawn is not None:
            v = v * self.drawn[self.e_seg]
        return self._dense(np.minimum(np.round(v), 255.0).astype(np.uint8))

    # ------------------------------------------------------------------ red cells
    def set_vessels(self, arcs: dict) -> None:
        """Where every piece lies on its vessel (rbc.arcs)."""
        vessel = arcs["vessel"]
        vlen = arcs["vessel_length_mm"] * 1000.0
        offset = np.r_[0.0, np.cumsum(vlen + 3.0 * SPACING_UM)]  # vessels one after the other on one axis, um
        self.v_of_seg = vessel
        self.v_offset = offset[:-1]
        self.v_length = vlen
        seg_start = np.where(vessel >= 0, offset[np.maximum(vessel, 0)] + arcs["arc0_mm"] * 1000.0, 0.0)
        self.seg_arc0 = seg_start
        self.seg_len = arcs["length_mm"] * 1000.0
        self.seg_forward = arcs["forward"]
        self.axis_length = float(offset[-1])

    def _entry_axis(self) -> np.ndarray:
        """Place of every entry on the axis of all vessels (um)."""
        t = self.e_t.astype(np.float32) / 255.0
        fwd = self.seg_forward[self.e_seg]
        along = np.where(fwd, t, 1.0 - t) * self.seg_len[self.e_seg].astype(np.float32)
        return self.seg_arc0[self.e_seg] + along

    def train_factors(self, rng, weight_seg: np.ndarray, density_vessel: np.ndarray | None, speed_vessel_um_ms: np.ndarray | None, tau_ms: float, repeats: int) -> list[np.ndarray]:
        """Factor of the moving share of every entry at each repeat of one volume.

        weight_seg: the single-file weight of every segment (0: no train: factor 1). density_vessel: cells
        per length relative to the published mean (None: 1). speed_vessel_um_ms: signed along the walk
        of the vessel (None: `V_PUBLISHED` forward)."""
        nv = len(self.v_length)
        rel = np.ones(nv) if density_vessel is None else np.clip(density_vessel, 0.0, 6.0)
        rho = rel / SPACING_UM  # cells per um
        # the phase of a place: expected number of cells before it along the axis of all vessels
        phase0 = np.r_[0.0, np.cumsum(rho * (self.v_length + 3.0 * SPACING_UM))]
        total = phase0[-1]
        k = (SPACING_UM / SPACING_SD_UM) ** 2
        count = int(total * 1.2 + 50)
        centres = np.cumsum(rng.gamma(k, 1.0 / k, size=count)) - rng.random()
        while centres[-1] < total + 5:
            centres = np.r_[centres, centres[-1] + np.cumsum(rng.gamma(k, 1.0 / k, size=1000))]
        v = self.v_of_seg[self.e_seg]
        on = (v >= 0) & (weight_seg[self.e_seg] > 0)
        vv = v[on]
        place = self._entry_axis()[on].astype(np.float64)
        phase = phase0[vv] + (place - self.v_offset[vv]) * rho[vv]
        half_cell = 0.5 * CELL_UM * rho[vv]
        step = (V_PUBLISHED if speed_vessel_um_ms is None else speed_vessel_um_ms[vv]) * tau_ms * rho[vv]
        w = weight_seg[self.e_seg][on].astype(np.float32)
        out = []
        for r in range(repeats):
            q = phase - r * step
            j = np.searchsorted(centres, q)
            nearest = np.minimum(np.abs(q - centres[np.maximum(j - 1, 0)]), np.abs(centres[np.minimum(j, len(centres) - 1)] - q))
            cell = (nearest <= half_cell).astype(np.float32)
            factor = np.ones(len(self.e_seg), np.float32)
            factor[on] = 1.0 - w + w * cell / F_REF
            out.append(factor)
        return out

    # ------------------------------------------------------------------ signals
    def signals(self, moving_of_volume=None, flow_cover: np.ndarray | None = None) -> list:
        """Per volume (s, o, lk) on the A-scan grid. `moving_of_volume(volume)` returns the dense moving
        shares (hundredths) of the repeats of that volume (one array: no pairs); None: every lumen moves
        as a whole (the chain as specified, saturated). `flow_cover`: the lumen share times the flow weight
        (0..255), for W; None: W = 1."""
        dev = self.dev
        sigma, fast = ch.beam_sigmas(dev)
        out = []
        for volume, fast_axis in enumerate((1, 0)[: dev.volumes]):
            sig = (sigma, fast) if fast_axis == 1 else (fast, sigma)
            s = np.zeros((dev.cells, dev.pixels, dev.pixels), dtype=np.float32)
            o = np.zeros_like(s)
            lk = np.zeros_like(s)
            mov = None if moving_of_volume is None else moving_of_volume(volume)
            for k in range(dev.cells):
                if not self.cover[k].any():
                    continue
                c = self.cover[k].astype(np.float32) / 255.0
                of = ndi.gaussian_filter(c, sig, mode="constant")
                static = dev.overlap * (1.0 - of)
                if mov is None:
                    sf = of / (static + of + 1e-12)
                else:
                    mfs = [ndi.gaussian_filter(m[k].astype(np.float32) / MOVING_SCALE, sig, mode="constant") for m in mov]
                    pairs = [mfs[0]] if len(mfs) == 1 else [0.5 * (mfs[r] + mfs[r + 1]) for r in range(len(mfs) - 1)]
                    sf = sum(cb / (static + cb + 1e-12) for cb in pairs) / len(pairs)
                if flow_cover is not None:
                    wf = ndi.gaussian_filter(flow_cover[k].astype(np.float32) / 255.0, sig, mode="constant")
                    sf = sf * np.where(of > 1e-6, np.clip(wf / np.maximum(of, 1e-6), 0.0, 1.0), 1.0)
                s[k] = ch.sample(sf)
                o[k] = ch.sample(of)
                lf = ch.sample(ndi.gaussian_filter(c * (self.looks[k].astype(np.float32) / 100.0), sig, mode="constant"))
                lk[k] = np.where(o[k] > 1e-6, lf / np.maximum(o[k], 1e-6), 0.0)
            out.append((s, o, lk))
        return out

    # ------------------------------------------------------------------ one acquisition
    def compose(self, sig3: list, seed: int, noise: bool = True, law: LookLaw | None = None) -> tuple[dict, dict]:
        """Speckle, projection, tail, zone noise, composition and display as A4 ran them (final chain).
        `law`: another distribution of a look than the specification's log-normal one.
        Returns the pictures (uint8) and what the display was given."""
        dev, preset, P = self.dev, self.preset, self.dev.pixels
        cut = self.cut
        if law is None:
            G = self.gain
            F, _ = c2.project_looks(sig3, dev, self.cv, seed, slabs=self.bounds, looks_max=LOOKS_MAX)
            T = preset["tail"] * c2.project_looks(sig3, dev, self.cv, seed, slabs={"above": (self.NEG, cut)}, looks_max=LOOKS_MAX, stream=7)[0]["above"]
        else:
            G = law.gain(LOOKS_MAX)
            F = project_law(sig3, dev, law, seed, self.bounds, LOOKS_MAX)
            T = preset["tail"] * project_law(sig3, dev, law, seed, {"above": (self.NEG, cut)}, LOOKS_MAX, stream=7)["above"]
        F = {k: ch.smooth(v, dev) for k, v in F.items()}
        T = ch.smooth(T, dev)
        rng = np.random.default_rng([seed, 200])
        zone = {}
        for name in ("inner", "outer"):
            family, scale, offset, kmin, kper, cfast, cslow = preset[name]
            field = ch.zone_field((P, P), cslow, cfast, rng)
            zone[name] = G * ch.zone_noise(field, family, scale, offset, kmin + kper * self.thick[name]) if noise else np.zeros((P, P))
        N = {"superficial": zone["inner"], "deep": zone["outer"], "all": np.maximum(zone["inner"], zone["outer"])}
        rho = preset["rho"]
        gd, ga = preset["gains"]["deep"], preset["gains"]["all"]
        kept = np.where(F["deep"] > rho * T, F["deep"], 0.0)
        # residue_adds (a probe of 3.9, second agent): what removal leaves of the projection adds to the flow in situ
        deep_flow = gd * kept + (rho * T if getattr(self, "residue_adds", False) else 0.0)
        L = {"superficial": np.maximum(F["superficial"], N["superficial"]), "all": np.maximum(ga * F["all"], N["all"]), "deep": np.maximum(np.maximum(deep_flow, rho * T), N["deep"])}
        if self.device.startswith("triton"):
            white = float(np.percentile(L["superficial"] / G, 99.0)) * 255.0 / 240.0
            ceiling = 255
        else:
            white, ceiling = preset["white"], preset["ceiling"]
        pics = {name: ch.display_spec(value / G, white, preset["black"], preset["levels"], ceiling, preset["jpeg"], 1.0, preset["local"], preset["rows"]) for name, value in L.items()}
        return pics, {"white_v": white, "linear_v": {name: value / G for name, value in L.items()}}

    def acquire(self, seed: int, trains: bool = False, density_vessel: np.ndarray | None = None, speed_vessel: np.ndarray | None = None, noise: bool = True, fill_reference: float | None = None,
                looks: str = "spec", overlap_b: float | None = None, speckle_cv: float | None = None, family: str = "lognormal") -> tuple[dict, dict]:
        """One acquisition. speed_vessel: red-cell speed (mm/s) signed along the walk of each vessel.
        looks: the rule of `set_looks`. overlap_b, speckle_cv: in place of the start values of the preset.
        family: "lognormal" (the specification) or "estimator" (`LookLaw`: the law of the estimate of the
        device's pairs of repeats, at the same CV)."""
        self.set_looks(looks)
        self._law = None
        if family == "estimator":
            key = (speckle_cv or self.cv, PAIRS[self.device])
            if key not in _LAWS:
                _LAWS[key] = LookLaw(*key)
            self._law = _LAWS[key]
        start_dev, start_cv, start_gain = self.dev, self.cv, self.gain
        if overlap_b is not None:
            self.dev = replace(self.dev, b=overlap_b)
        if speckle_cv is not None:
            self.cv, self.gain = speckle_cv, ch.plateau_gain(speckle_cv, LOOKS_MAX)
        try:
            return self._acquire(seed, trains, density_vessel, speed_vessel, noise, fill_reference)
        finally:
            self.dev, self.cv, self.gain = start_dev, start_cv, start_gain

    def _acquire(self, seed: int, trains: bool, density_vessel, speed_vessel, noise: bool, fill_reference) -> tuple[dict, dict]:
        dev = self.dev
        d_um = 2000.0 * self.segments["radius"].to_numpy(float)
        in_vessel = self.v_of_seg >= 0
        weight = np.where(in_vessel, single_file_weight(d_um), 0.0)
        vsafe = np.maximum(self.v_of_seg, 0)
        flow_cover = None
        if speed_vessel is not None:
            w_flow = np.where(in_vessel, 1.0 - np.exp(-ALPHA_PER_MS * dev.tau_ms * np.abs(speed_vessel[vsafe]) / V_REF), 1.0)
            v = self.e_cov.astype(np.float32) * w_flow[self.e_seg].astype(np.float32)
            if self.drawn is not None:
                v = v * self.drawn[self.e_seg]
            flow_cover = self._dense(np.round(v).astype(np.uint8))
        scale = 1.0 if fill_reference is None else F_REF / fill_reference
        if not trains and density_vessel is None and scale == 1.0:
            sig3 = self.signals(None, flow_cover)
        elif not trains:
            rel = np.ones(len(self.v_length)) if density_vessel is None else np.clip(density_vessel, 0.0, 6.0)
            fill = mean_fill(rel) / F_REF * scale
            factor = (1.0 - weight + weight * np.where(in_vessel, fill[vsafe], 1.0)).astype(np.float32)
            dense = self.moving(factor[self.e_seg])
            sig3 = self.signals(lambda volume: [dense], flow_cover)
        else:
            def moving_of_volume(volume: int) -> list:
                rng = np.random.default_rng([seed, 31, volume])
                factors = self.train_factors(rng, weight, density_vessel, None if speed_vessel is None else speed_vessel, dev.tau_ms, self.repeats)
                if scale != 1.0:
                    factors = [1.0 - weight[self.e_seg] + (f - (1.0 - weight[self.e_seg])) * scale for f in factors]
                return [self.moving(f) for f in factors]

            sig3 = self.signals(moving_of_volume, flow_cover)
        return self.compose(sig3, seed, noise, getattr(self, "_law", None))
