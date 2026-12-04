"""The retinal layers of one eye: thickness of each inner layer at any place, the foveal
pit, the nerve fibre layer toward the disc and along the arcades, the course of the nerve
fibres, the outline of the avascular zone of the capillaries, and from these the depth of
every vascular bed below the inner limiting membrane.

All lengths in the plane are mm (fovea at the origin, disc at positive x, +y superior);
thicknesses and depths are returned in mm, parameters are written in um where anatomy is.

The eye is the eye of the growth engine: its landmarks and its planned avascular zone come
from ``state["anat"]`` (or from ``plexus.anatomy`` without growing anything). The traits
that are new here come from a stream of their own (tissue.TRAITS), so no existing eye
changes.
"""

from __future__ import annotations

from typing import Any

import numpy as np

import tissue
from vivarium_eye_vessels.retina import plexus

UM = 1e-3

LAYER_PARAMS: dict[str, Any] = dict(
    # --- the avascular zone of the capillaries -------------------------------------------
    # relative: radius of the capillary outline over the radius of the zone that the
    # engine keeps free of arterioles and venules, and its spread between eyes (log)
    zone_ratio=0.683,
    zone_ratio_sd=0.135,
    # relative: amplitude of the outline's own harmonics 3 to 10 (harmonic n has this times
    # 0.4 to 1 over n; the oval is the engine's), and the spread of that amplitude between
    # eyes (log). The pit follows the harmonics up to zone_pit_orders; the finer ones are
    # the capillaries' own
    zone_lobes=0.36,
    zone_lobes_sd=0.45,
    zone_pit_orders=4,
    # um: thickness of the inner retina (ILM to the OPL/ONL border) at the outline, and
    # its spread between eyes (Chui 2014: 68 +- 9 horizontal, 66 +- 9 vertical)
    edge_inner=67.0,
    edge_inner_sd=9.0,
    # --- the pit ---------------------------------------------------------------------------
    # exponent of the rise of the inner layers out of the pit, 1 - exp(-(r / r_h) ** p),
    # and its spread between eyes (log)
    pit_power=1.8,
    pit_power_sd=0.12,
    # relative: where each layer rises, in units of r_h (the outer layers reach nearer
    # the centre)
    rise_scale=dict(gcl=0.92, ipl=0.97, inl=1.06, opl=1.25),
    # um: thickness of the outer retina (OPL/ONL border to RPE) at the centre, spread, the
    # level far out and a broad parafoveal excess
    outer_centre=228.0,
    outer_centre_sd=17.0,
    outer_far=130.0,
    outer_para=25.0,
    # --- plateau of each inner layer against eccentricity: (far, peak, r_peak mm, width mm)
    gcl=(12.0, 58.0, 0.90, 1.80),
    ipl=(28.5, 44.5, 1.00, 0.95),
    inl=(30.0, 40.5, 0.90, 1.50),
    opl=(26.0, 33.5, 0.80, 1.20),
    # relative: the INL thins again in the periphery by this share between these radii
    inl_far_drop=(0.42, 6.0, 8.6),
    # relative: vertical radii count as this much longer (the layers reach further
    # horizontally, as the ganglion cells do)
    vertical_stretch=1.10,
    # relative spread between eyes of the thickness of the inner layers (log)
    inner_sd=0.05,
    # --- nerve fibre layer ----------------------------------------------------------------
    # mm: where the fibres are taken to meet temporally (the raphe end of the dipole)
    raphe_anchor=(-8.0, 0.0),
    # um: thickness on the circle of 1.7 mm about the disc centre: level and the two humps
    nfl_ring=(75.0, 90.0),
    # degrees: fibre label of the humps (the arcades) and their width
    nfl_hump=(70.0, 28.0),
    # um, mm: the part that fades slowly along the bundle: level off the arcades, excess on
    # them, floor, decay length; and the decay length of the rest
    nfl_far=(42.0, 14.0, 10.0, 12.0),
    nfl_near_length=1.0,
    # mm from the disc centre at which the slowly fading part has fallen to half, and the
    # width of that fall: where the bundles have thinned to the floor (Mase 2016: radial
    # capillaries to 7.6 mm from the disc edge along the arcades)
    nfl_reach=(8.2, 1.0),
    # mm, exponent: the layer rises from nothing at the fovea as 1 - exp(-(r / this) ** q)
    nfl_fovea=(1.40, 1.27),
    # relative, degrees: thinning along the temporal raphe and its width in fibre label
    nfl_raphe=(0.50, 22.0),
    nfl_sd=0.10,
    # --- where beds exist and lie ---------------------------------------------------------
    # um: no capillaries of the nerve fibre layer below this thickness (Jia 2017)
    rpc_threshold=17.9,
    # um: thickness from which the layer holds two and three sheets of them
    rpc_sheets=(62.0, 125.0),
    # relative: depth of the superficial bed in the ganglion cell layer (0 inner, 1 outer
    # boundary) where that layer is thick, where it is a single row of cells, the
    # thicknesses (um) between which the level changes, and the amplitude of its waviness
    svp_level=(0.93, 0.50, 12.0, 24.0, 0.22),
    # um: the ganglion cell layer from which the superficial bed exists / is complete
    svp_gcl=(11.0, 42.0),
    # um: the inner nuclear layer from which the intermediate bed is a bed of its own
    icp_inl=(13.0, 33.0),
    # um: waviness in depth of the intermediate and of the deep bed
    icp_wave=5.0,
    dcp_wave=1.5,
)


def _smoothstep(t: np.ndarray) -> np.ndarray:
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def ramp(x: np.ndarray, lo: float, hi: float) -> np.ndarray:
    """0 below ``lo``, 1 above ``hi``, smooth between."""
    return _smoothstep((np.asarray(x, dtype=float) - lo) / (hi - lo))


class Layers:
    """The layer model of one eye."""

    def __init__(self, anat: dict[str, Any], seed: int, params: dict[str, Any] | None = None):
        p = {**LAYER_PARAMS, **(params or {})}
        self.p = p
        self.seed = int(seed)
        self.disc = np.asarray(anat["disc"], dtype=float)
        self.disc_radius = float(anat["disc_radius"])
        self.faz = anat["faz"]
        z = tissue.traits(seed)
        self.z = z
        self.traits = dict(
            zone_ratio=float(p["zone_ratio"] * np.exp(p["zone_ratio_sd"] * z[0])),
            edge_inner_um=float(np.clip(p["edge_inner"] + p["edge_inner_sd"] * z[1], 45.0, 92.0)),
            inner_factor=float(np.exp(p["inner_sd"] * z[2])),
            outer_centre_um=float(p["outer_centre"] + p["outer_centre_sd"] * z[3]),
            nfl_factor=float(np.exp(p["nfl_sd"] * z[4])),
            pit_power=float(p["pit_power"] * np.exp(p["pit_power_sd"] * z[5])),
        )
        u = tissue.uniforms(seed, tissue.OUTLINE, 16)
        orders = np.arange(3, 11)
        self.traits["outline_lobes"] = float(np.exp(p["zone_lobes_sd"] * z[11]))
        self._lobe_amp = p["zone_lobes"] * self.traits["outline_lobes"] * (0.4 + 0.6 * u[:8]) / orders
        self._lobe_phase = 2.0 * np.pi * u[8:16]
        self._lobe_order = orders
        self._svp_field = tissue.waves(seed, tissue.DEPTH + 1, (0.06, 0.15))
        self._icp_field = tissue.waves(seed, tissue.DEPTH + 2, (0.05, 0.12))
        self._dcp_field = tissue.waves(seed, tissue.DEPTH + 3, (0.10, 0.30))
        # the pit follows the outline: solve the scale r_h of each direction so that the
        # inner retina has the thickness of this eye's margin exactly on the outline
        theta = np.linspace(-np.pi, np.pi, 721)
        self._theta = theta
        self._r_cap = self.outline(theta, pit=True)
        lo, hi = np.full_like(theta, 0.03), np.full_like(theta, 4.0)
        x, y = self._r_cap * np.cos(theta), self._r_cap * np.sin(theta)
        target = self.traits["edge_inner_um"] * UM
        for _ in range(50):
            mid = 0.5 * (lo + hi)
            thick = self._inner(x, y, mid)
            too_thin = thick < target  # a wider pit is thinner at the outline
            hi = np.where(too_thin, mid, hi)
            lo = np.where(too_thin, lo, mid)
        self._r_h = 0.5 * (lo + hi)

    # ------------------------------------------------------------------ the outline
    def engine_outline(self, theta: np.ndarray) -> np.ndarray:
        q = np.column_stack([np.cos(theta), np.sin(theta)])
        return plexus._faz_outline(q, {"faz": self.faz})

    def outline(self, theta: np.ndarray, pit: bool = False) -> np.ndarray:
        """Radius (mm) of the avascular zone of the capillaries in direction ``theta``;
        with ``pit`` the smoother outline that the foveal pit follows."""
        theta = np.asarray(theta, dtype=float)
        use = self._lobe_order <= (self.p["zone_pit_orders"] if pit else self._lobe_order.max())
        shape = 1.0 + (
            self._lobe_amp[use, None]
            * np.cos(self._lobe_order[use, None] * theta[None, :] + self._lobe_phase[use, None])
        ).sum(axis=0)
        # never beyond 0.93 of the engine's zone: the capillaries have their own outline
        # inside it
        ratio = np.minimum(self.traits["zone_ratio"] * shape, 0.93)
        return ratio * self.engine_outline(theta)

    def outside_zone(self, x: np.ndarray, y: np.ndarray) -> np.ndarray:
        return np.hypot(x, y) - self.outline(np.arctan2(y, x))

    # ------------------------------------------------------------------ nerve fibres
    def fibre_label(self, x: np.ndarray, y: np.ndarray) -> np.ndarray:
        """Degrees from the temporal direction at which the bundle through a point leaves
        the disc (0 papillomacular, about 70 the arcades, 180 nasal), unsigned."""
        d, t = self.disc, np.asarray(self.p["raphe_anchor"], dtype=float)
        axis = (t - d) / np.hypot(*(t - d))
        px, py = x - d[0], y - d[1]
        alpha = np.arctan2(np.abs(px * axis[1] - py * axis[0]), px * axis[0] + py * axis[1])
        qx, qy = x - t[0], y - t[1]
        beta = np.arctan2(np.abs(qx * axis[1] - qy * axis[0]), -(qx * axis[0] + qy * axis[1]))
        return np.degrees(alpha + beta)

    def fibre_axis(self, x: np.ndarray, y: np.ndarray) -> np.ndarray:
        """Direction (radians, modulo pi) of the nerve fibres at a point: the field lines
        of a source at the disc and a sink far along the temporal raphe, pushed round the
        fovea, and radial from the disc on its nasal side."""
        d, t = self.disc, np.asarray(self.p["raphe_anchor"], dtype=float)
        px, py = x - d[0], y - d[1]
        qx, qy = x - t[0], y - t[1]
        rd, rt, rf = px * px + py * py + 1e-9, qx * qx + qy * qy + 1e-9, x * x + y * y + 1e-9
        w = 1.0 - ramp(x, d[0] - 2.0, d[0] + 1.0)
        ex = px / rd - w * qx / rt - 0.08 * x / rf
        ey = py / rd - w * qy / rt - 0.08 * y / rf
        return np.arctan2(ey, ex)

    def nfl(self, x: np.ndarray, y: np.ndarray) -> np.ndarray:
        """Thickness (mm) of the nerve fibre layer."""
        p = self.p
        s = np.maximum(np.hypot(x - self.disc[0], y - self.disc[1]), self.disc_radius)
        psi = self.fibre_label(x, y)
        level, hump = p["nfl_ring"]
        at, width = p["nfl_hump"]
        on_arcade = np.exp(-(((psi - at) / width) ** 2))
        ring = level + hump * on_arcade
        far_level, far_hump, floor, far_length = p["nfl_far"]
        far = far_level + far_hump * on_arcade
        along = s - 1.7
        reach, fall = p["nfl_reach"]
        thick = (
            floor
            + (far - floor) * np.exp(-np.maximum(along, -1.0) / far_length) / (1.0 + np.exp((s - reach) / fall))
            + (ring - far) * np.exp(-along / p["nfl_near_length"])
        )
        scale, power = p["nfl_fovea"]
        from_fovea = np.hypot(x, y)
        thick = thick * (1.0 - np.exp(-((from_fovea / scale) ** power)))
        drop, raphe_width = p["nfl_raphe"]
        thick = thick * (1.0 - drop * np.exp(-((psi / raphe_width) ** 2)) * ramp(-x, 0.3, 1.5))
        return thick * self.traits["nfl_factor"] * UM

    # ------------------------------------------------------------------ the other layers
    def _plateau(self, name: str, r: np.ndarray) -> np.ndarray:
        far, peak, r_peak, width = self.p[name]
        out = far + (peak - far) * np.exp(-((np.maximum(r - r_peak, 0.0) / width) ** 2))
        if name == "inl":
            drop, lo, hi = self.p["inl_far_drop"]
            out = out * (1.0 - drop * ramp(r, lo, hi))
        return out

    def _pit_scale(self, x: np.ndarray, y: np.ndarray) -> np.ndarray:
        return np.interp(np.arctan2(y, x), self._theta, self._r_h, period=2.0 * np.pi)

    def _layer(self, name: str, x: np.ndarray, y: np.ndarray, r_h: np.ndarray) -> np.ndarray:
        r = np.hypot(x, y)
        r_e = np.hypot(x, y * self.p["vertical_stretch"])
        rise = 1.0 - np.exp(
            -((self.p["rise_scale"][name] * r / r_h) ** self.traits["pit_power"])
        )
        return self._plateau(name, r_e) * rise * self.traits["inner_factor"] * UM

    def _inner(self, x: np.ndarray, y: np.ndarray, r_h: np.ndarray) -> np.ndarray:
        return self.nfl(x, y) + sum(self._layer(n, x, y, r_h) for n in ("gcl", "ipl", "inl", "opl"))

    def thickness(self, x: np.ndarray, y: np.ndarray) -> dict[str, np.ndarray]:
        """Thickness (mm) of every layer at the points: nfl, gcl, ipl, inl, opl, outer
        (OPL/ONL border to the pigment epithelium)."""
        x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
        r_h = self._pit_scale(x, y)
        out = {"nfl": self.nfl(x, y)}
        for name in ("gcl", "ipl", "inl", "opl"):
            out[name] = self._layer(name, x, y, r_h)
        p = self.p
        r = np.hypot(x, y)
        centre = self.traits["outer_centre_um"] - p["outer_far"] - p["outer_para"]
        out["outer"] = UM * (
            p["outer_far"]
            + p["outer_para"] * np.exp(-((r / 2.0) ** 2))
            + centre * np.exp(-((r / (0.87 * r_h)) ** 1.6))
        )
        return out

    def boundaries(self, x: np.ndarray, y: np.ndarray) -> dict[str, np.ndarray]:
        """Depth (mm below the inner limiting membrane) of the outer boundary of each
        layer: nfl (NFL/GCL), gcl (GCL/IPL), ipl (IPL/INL), inl (INL/OPL), opl (OPL/ONL),
        rpe; and the thickness of each layer under ``"thickness"``."""
        t = self.thickness(x, y)
        depth, out = 0.0, {}
        for name in ("nfl", "gcl", "ipl", "inl", "opl"):
            depth = depth + t[name]
            out[name] = depth
        out["rpe"] = depth + t["outer"]
        out["thickness"] = t
        return out

    # ------------------------------------------------------------------ the beds
    def bed_presence(self, x: np.ndarray, y: np.ndarray) -> dict[str, np.ndarray]:
        """How far each bed exists at a point, 0 to 1, from the layers alone: the bed of
        the nerve fibre layer by its thickness (and the number of its sheets), the
        superficial bed by the ganglion cell layer, the intermediate bed by the inner
        nuclear layer. (The oval on which the intermediate bed ends and the fall of the
        beds with eccentricity are in the bed model.)"""
        t = self.thickness(x, y)
        p = self.p
        nfl_um, gcl_um, inl_um = t["nfl"] / UM, t["gcl"] / UM, t["inl"] / UM
        sheets = (
            (nfl_um > p["rpc_threshold"]).astype(int)
            + (nfl_um > p["rpc_sheets"][0])
            + (nfl_um > p["rpc_sheets"][1])
        )
        return dict(
            nfl_um=nfl_um,
            rpc_sheets=sheets,
            svp=ramp(gcl_um, *p["svp_gcl"]),
            icp=ramp(inl_um, *p["icp_inl"]),
        )

    def bed_depth(
        self, bed: str, x: np.ndarray, y: np.ndarray, sheet: int = 0, of: int = 1
    ) -> np.ndarray:
        """Depth (mm below the ILM) of a bed at the points. ``bed`` is nfl, svp, icp or dcp;
        a sheet of the nerve fibre layer is ``sheet`` of ``of``."""
        b = self.boundaries(x, y)
        t = b["thickness"]
        xy = np.column_stack([np.asarray(x, dtype=float), np.asarray(y, dtype=float)])
        p = self.p
        if bed == "nfl":
            # not in the innermost part of the layer
            share = {1: (0.62,), 2: (0.38, 0.78), 3: (0.27, 0.55, 0.83)}[max(of, 1)][sheet]
            return np.maximum(share * t["nfl"], 0.006)
        if bed == "svp":
            thick, thin, lo, hi, wave = p["svp_level"]
            mean = thin + (thick - thin) * ramp(t["gcl"] / UM, lo, hi)
            level = np.clip(mean + wave * tissue.noise(xy, self._svp_field), 0.3, 1.2)
            return np.maximum(b["nfl"] + level * t["gcl"], 0.006)
        if bed == "icp":
            wave = p["icp_wave"] * UM * tissue.noise(xy, self._icp_field)
            wave = np.clip(wave, -0.35 * t["ipl"], 0.35 * t["inl"])
            return b["ipl"] + wave
        if bed == "dcp":
            wave = p["dcp_wave"] * UM * tissue.noise(xy, self._dcp_field)
            return b["inl"] + np.clip(wave, -0.2 * t["inl"], 0.2 * t["opl"])
        raise ValueError(bed)

    def describe(self) -> dict[str, Any]:
        theta = np.deg2rad(np.arange(0, 360, 2))
        radius = self.outline(theta)
        return dict(
            traits=self.traits,
            outline_deg_mm=[[float(np.rad2deg(a)), float(r)] for a, r in zip(theta, radius)],
            pit_scale_mm=float(np.mean(self._r_h)),
        )
