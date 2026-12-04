"""The retinal layers of one eye, and what follows from them for the capillary beds.

All positions are mm in the frame of the engine (fovea at the origin, disc at positive x,
+y superior). Thicknesses and depths are returned in mm; the parameters are written in um
where the literature states them in um. Depth is measured below the inner limiting membrane.

The model needs the landmarks and the outline of the avascular zone of the engine
(``state["anat"]``) and the seed. It does not need a grown eye.
"""

from __future__ import annotations

from typing import Any

import numpy as np

import hashing

FAZ_LOBE_ORDERS = (3, 4)  # as plexus.FAZ_LOBE_ORDERS
BEDS = ("rpc", "svp", "icp", "dcp")

PARAMS: dict[str, Any] = {
    # --- cellular layers: P (um), a (mm), b (mm), p, f_inf; fitted to Najeeb 2022 Table 2 (under 30 y)
    # and, beyond 3 mm, to the plexus separations of Lavia 2020 (temporal meridian)
    "gamma": 1.7,  # exponent of the pit, Scheibe 2014 (1.69)
    "gcl": (90.0, 0.823, 1.821, 2.108, 0.062),
    "ipl": (44.09, 0.412, 1.716, 8.0, 0.628),
    "inl": (43.84, 0.386, 6.527, 1.259, 0.0),
    "opl": (38.90, 0.684, 1.859, 8.0, 0.598),
    "stretch_h": 0.112,  # horizontal elongation of the profiles (fit)
    "stretch_nasal": 0.034,  # slower decline nasally (fit)
    "onl": (44.0, 22.0, 3.5, 60.0, 0.28, 1.5),  # floor, wide part and its length, foveal bulge, its radius, power
    "pr": (80.0, 9.0, 0.5),  # photoreceptor segments and pigment epithelium: floor, foveal rise, radius
    "central_per_log_width": 70.0,  # um of central thickness per unit of log pit width
    "shape_fade": 0.7,  # mm: within it the pit has the shape of the avascular zone of the eye
    # --- nerve fibre layer
    "nfl_ring": (72.0, 128.0, 79.0, 133.0),  # um, quadrant means (temporal, superior, nasal, inferior) at 1.7 mm from the disc centre: Gabriele 2007 (Stratus)
    "nfl_hump_deg": (75.0, 24.0),  # where the humps enter the disc (from temporal) and their width
    "nfl_ring_radius": 1.7,  # mm, Gabriele 2007
    "nfl_peak_radius": 1.45,  # mm: inside it the layer does not thicken further
    "nfl_onset": (0.8, 1.7),  # mm and power: the layer builds up from the fovea outwards
    "nfl_raphe": (0.30, 1.0),  # deficit at the temporal raphe and its width (mm)
    "nfl_floor": 0.0,
    "disc_rim": 0.35,  # mm over which the cellular layers end at the disc margin
    # --- the avascular zone of the capillaries
    "faz_scale": 0.69,  # mean radius of the capillary zone over the radius of the engine's zone
    "faz_scale_sd": 0.145,  # log sd of that ratio between eyes
    "faz_scale_max": 0.90,  # the capillary zone stays inside the engine's zone
    "t_crit": (67.0, 9.0),  # um, inner retina at the edge of the zone: Chui 2014
    # --- depth of the beds within their layers
    "svp_fraction": (0.50, 0.92, 12.0, 30.0),  # share of the GCL above the sheet where it is thin / thick (um limits)
    "icp_fraction": 0.08,  # of the INL below the IPL/INL border
    "dcp_offset": 2.0,  # um below the INL/OPL border
    "rpc_roof": 10.0,  # um below the ILM that the radial capillaries leave free (macaque: 10 to 20)
    "rpc_floor": 5.0,  # um above the NFL/GCL border
    "vessel_fraction": 0.30,  # arteries and veins: share of the GCL above their axis
    "vessel_cover": 6.0,  # um of tissue between the ILM and the lumen of a large vessel
    "av_offset": 6.0,  # um: arterioles above, venules below the reference depth
    # --- where each bed exists: thresholds on the layers (um)
    "rpc_threshold": 17.9,  # Jia 2017
    "rpc_density": (30.0, 35.0),  # mm per mm^2 ceiling and the NFL thickness scale of its rise
    "rpc_sheet_step": 68.0,  # um of NFL per stacked sheet (Jia 2017, resolution corrected)
    "pit_reach": (0.8, 1.3),  # mm: inside, the beds follow the rise of their layers; outside, their decline
    "svp_gcl": (16.0, 45.0),  # GCL thickness at which the superficial bed starts and is complete (pit)
    "ring_inset": 0.02,  # mm
    "svp_ring": (1.0, 0.07),  # share of the plateau at the outline and the width (mm) over which it fades: the terminal ring is of this bed
    "svp_pit_floor": 0.45,  # share of the plateau that the bed keeps on the foveal slope
    "svp_far": (0.20, 36.0, 0.8),  # periphery: share that does not depend on the GCL, GCL that saturates, power
    "icp_inl": (20.0, 36.0),  # INL thickness at which the intermediate bed starts and is complete (pit)
    "icp_oval": (1.1825, 0.295, 0.09, 0.1125),  # its reach by direction relative to temporal: nasal 1.59, superior 1.16, inferior 0.98 (Lavia 2020: 5 % at 8.9, 6.5, 5.5 against 5.6 mm)
    "icp_fall": (4.55, 4.6),  # mm on the temporal meridian at which the bed has half its plateau, and the power of its fall (Lavia 2020 Table 1: 1, 0.63, 0.26, 0.10, 0.02 at 2, 4, 5.6, 7.9, 10 mm)
    "dcp_inl": (26.0, 38.0),  # INL thickness at which the deep bed starts and is complete (pit)
    "dcp_far": (0.25, 31.0),  # periphery: share that does not depend on the INL, INL that saturates
    "density": {"svp": 26.9, "icp": 23.6, "dcp": 21.7},  # mm per mm^2 at 2 mm nasal: Chan 2012 area fraction over diameter
}


def smoothstep(t: np.ndarray) -> np.ndarray:
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def traits(seed: int, anat: dict[str, Any], p: dict[str, Any] = PARAMS) -> dict[str, float]:
    """The traits of the eye that the capillaries and the layers add. They come from a
    stream of their own (seed, TRAITS), cut off at two standard deviations like the traits
    of the engine, and from the engine's avascular zone; no existing eye changes."""
    n = np.clip(hashing.normal(seed, hashing.TRAITS, np.arange(16)), -2.0, 2.0)
    engine_radius = float(anat["faz"]["radius"])
    ratio = min(p["faz_scale"] * float(np.exp(p["faz_scale_sd"] * n[0])), p["faz_scale_max"])
    return {
        "faz_radius_cap": engine_radius * ratio,  # mm, mean radius of the capillary zone
        "t_crit": p["t_crit"][0] + p["t_crit"][1] * n[1],  # um
        "thickness": float(np.exp(0.045 * n[2])),  # all cellular layers
        "nfl": float(np.exp(0.10 * n[3])),
        "density": float(np.exp(0.10 * n[4])),  # capillary length per area, all beds: Pinhas 2014
        "density_svp": float(np.exp(0.04 * n[5])),
        "density_icp": float(np.exp(0.06 * n[6])),
        "density_dcp": float(np.exp(0.06 * n[7])),
        "lumen": float(np.exp(0.06 * n[8])),  # mean capillary lumen of the eye
        "cfz": float(np.exp(0.20 * n[9])),  # width of the capillary-free zone: Arthur 2019
        "vortex": float(np.exp(0.10 * n[10])),  # spacing of the collecting venules
        "icp_reach": float(np.exp(0.08 * n[13])),  # size of the oval on which the intermediate bed ends
        "central": 13.0 * n[11],  # um, foveal bulge of the outer nuclear layer; the pit adds its part
        "outer": float(np.exp(0.10 * n[12])),  # outer nuclear layer
    }


class Layers:
    """Layer thicknesses, boundary depths, fibre courses and the bed rules of one eye."""

    def __init__(self, seed: int, anat: dict[str, Any], params: dict[str, Any] | None = None) -> None:
        self.p = dict(PARAMS, **(params or {}))
        self.seed = int(seed)
        self.disc = np.asarray(anat["disc"], dtype=float)
        self.disc_radius = float(anat["disc_radius"])
        self.faz = {
            "radius": float(anat["faz"]["radius"]),
            "oval": float(anat["faz"]["oval"]),
            "axis": float(anat["faz"]["axis"]),
            "lobes": [(float(a), float(b)) for a, b in anat["faz"]["lobes"]],
        }
        self.eye = traits(seed, anat, self.p)
        self._zeta_disc = np.sqrt(complex(self.disc[0], self.disc[1]))
        self._humps = self._solve_ring()
        # width of the pit: the inner retina is t_crit thick on the outline of the capillary zone
        reference = self._reference_radius(self.eye["t_crit"])
        fade = np.exp(-((self.eye["faz_radius_cap"] / self.p["shape_fade"]) ** 2))
        self.pit = float((self.eye["faz_radius_cap"] / reference) ** (1.0 / fade))
        # a wide pit is a deep pit: central thickness against the size of the zone, r = -0.80 (Chui 2014)
        self.eye["central"] = float(self.eye["central"] - self.p["central_per_log_width"] * np.log(self.pit))

    # ------------------------------------------------------------------ shape of the pit
    def zone_shape(self, theta: np.ndarray) -> np.ndarray:
        """Outline of the avascular zone of the engine over its mean radius, by direction."""
        shape = 1.0 + self.faz["oval"] * np.cos(2 * (theta - self.faz["axis"]))
        for order, (amplitude, phase) in zip(FAZ_LOBE_ORDERS, self.faz["lobes"]):
            shape = shape + amplitude * np.cos(order * theta + phase)
        return shape

    def _stretch(self, theta: np.ndarray) -> np.ndarray:
        c = np.cos(theta)
        return (1.0 + self.p["stretch_h"] * np.cos(2 * theta)) * (
            1.0 + self.p["stretch_nasal"] * np.clip(c, 0.0, None) ** 2
        )

    def _eccentricities(self, xy: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """Distance from the fovea, the eccentricity that the pit sees and the one that the
        decline of the layers sees."""
        xy = np.atleast_2d(np.asarray(xy, dtype=float))
        e = np.hypot(xy[:, 0], xy[:, 1])
        theta = np.arctan2(xy[:, 1], xy[:, 0])
        fade = np.exp(-((e / self.p["shape_fade"]) ** 2))
        stretch = self._stretch(theta)
        e_pit = e / (self.pit**fade * self.zone_shape(theta) ** fade * stretch ** (1.0 - fade))
        return e, e_pit, e / stretch

    def _profile(self, name: str, e_pit: np.ndarray, e_far: np.ndarray) -> np.ndarray:
        peak, a, b, power, floor = self.p[name]
        rise = 1.0 - np.exp(-((e_pit / a) ** self.p["gamma"]))
        fall = floor + (1.0 - floor) / (1.0 + (e_far / b) ** power)
        return peak * rise * fall

    def _reference_inner(self, e: np.ndarray) -> np.ndarray:
        """Inner retina (um) of the reference pit along a meridian without stretch."""
        total = sum(self._profile(name, e, e) for name in ("gcl", "ipl", "inl", "opl"))
        onset, power = self.p["nfl_onset"]
        return total + 5.0 * (1.0 - np.exp(-((e / onset) ** power)))

    def _reference_radius(self, t_crit: float) -> float:
        e = np.linspace(0.02, 1.0, 981)
        return float(np.interp(t_crit, self._reference_inner(e), e))

    # ------------------------------------------------------------------ nerve fibres
    def _fibre_coordinates(self, xy: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """For each point: the angle (radians from temporal, superior positive) at which its
        fibre enters the disc, its distance from the disc centre, and the unit vector of
        the fibre towards the disc. Fibres are the pre-images of straight lines to the disc
        in the plane zeta = sqrt(z), whose cut is the temporal raphe."""
        xy = np.atleast_2d(np.asarray(xy, dtype=float))
        z = xy[:, 0] + 1j * xy[:, 1]
        zeta = np.sqrt(z)
        zeta = np.where(zeta.real < 0, -zeta, zeta)
        towards = self._zeta_disc - zeta
        angle = -np.angle(-towards / -self._zeta_disc)
        distance = np.abs(z - (self.disc[0] + 1j * self.disc[1]))
        direction = zeta * towards
        norm = np.maximum(np.abs(direction), 1e-12)
        unit = np.column_stack([direction.real / norm, direction.imag / norm])
        return angle, distance, unit

    def fibre_direction(self, xy: np.ndarray) -> np.ndarray:
        return self._fibre_coordinates(xy)[2]

    def _ring(self, angle: np.ndarray, humps: tuple[float, float, float, float]) -> np.ndarray:
        temporal, nasal, superior, inferior = humps
        centre, width = np.deg2rad(self.p["nfl_hump_deg"])
        base = temporal + (nasal - temporal) * 0.5 * (1.0 - np.cos(angle))
        wrap = lambda d: np.angle(np.exp(1j * d))
        return (
            base
            + superior * np.exp(-0.5 * (wrap(angle - centre) / width) ** 2)
            + inferior * np.exp(-0.5 * (wrap(angle + centre) / width) ** 2)
        )

    def _solve_ring(self) -> tuple[float, float, float, float]:
        """Amplitudes of the ring profile whose quadrant means are ``nfl_ring``
        (temporal, superior, nasal, inferior; um at ``nfl_ring_radius``)."""
        angle = np.deg2rad(np.arange(-180.0, 180.0, 0.5))
        quadrant = {
            "t": np.abs(angle) < np.pi / 4,
            "s": (angle > np.pi / 4) & (angle < 3 * np.pi / 4),
            "n": np.abs(angle) > 3 * np.pi / 4,
            "i": (angle < -np.pi / 4) & (angle > -3 * np.pi / 4),
        }
        basis = [self._ring(angle, unit) for unit in np.eye(4)]
        matrix = np.array([[b[quadrant[q]].mean() for b in basis] for q in "tsni"])
        return tuple(float(v) for v in np.linalg.solve(matrix, np.asarray(self.p["nfl_ring"], dtype=float)))

    def nfl(self, xy: np.ndarray) -> np.ndarray:
        """Thickness of the nerve fibre layer, um."""
        xy = np.atleast_2d(np.asarray(xy, dtype=float))
        angle, distance, _ = self._fibre_coordinates(xy)
        ring = self._ring(angle, self._humps)
        spread = self.p["nfl_ring_radius"] / np.maximum(distance, self.p["nfl_peak_radius"])
        e, e_pit, _ = self._eccentricities(xy)
        onset, power = self.p["nfl_onset"]
        fade = np.exp(-((e / self.p["shape_fade"]) ** 2))
        built = 1.0 - np.exp(-((e / (onset * self.pit**fade)) ** power))
        deficit, width = self.p["nfl_raphe"]
        temporal = smoothstep(-xy[:, 0] / 0.5)
        raphe = 1.0 - deficit * temporal * np.exp(-np.abs(xy[:, 1]) / width)
        return self.eye["nfl"] * ring * spread * built * raphe + self.p["nfl_floor"]

    # ------------------------------------------------------------------ thicknesses and boundaries
    def thickness(self, xy: np.ndarray) -> dict[str, np.ndarray]:
        """Thickness (um) of every layer at the points."""
        xy = np.atleast_2d(np.asarray(xy, dtype=float))
        e, e_pit, e_far = self._eccentricities(xy)
        from_disc = np.hypot(xy[:, 0] - self.disc[0], xy[:, 1] - self.disc[1])
        rim = smoothstep((from_disc - self.disc_radius) / self.p["disc_rim"])
        out = {"nfl": self.nfl(xy)}
        for name in ("gcl", "ipl", "inl", "opl"):
            out[name] = self.eye["thickness"] * rim * self._profile(name, e_pit, e_far)
        floor, wide, length, bulge, radius, power = self.p["onl"]
        fade = np.exp(-((e / self.p["shape_fade"]) ** 2))
        out["onl"] = rim * (
            self.eye["outer"] * (floor + wide * np.exp(-((e_far / length) ** 2)))
            + max(bulge + self.eye["central"], 5.0) * np.exp(-((e / (radius * self.pit**fade)) ** power))
        )
        base, rise, width = self.p["pr"]
        out["pr"] = base + rise * np.exp(-((e / width) ** 2))
        return out

    def boundaries(self, xy: np.ndarray) -> dict[str, np.ndarray]:
        """Depth (mm below the ILM) of the outer boundary of every layer."""
        t = self.thickness(xy)
        depth, out = 0.0, {}
        for name in ("nfl", "gcl", "ipl", "inl", "opl", "onl", "pr"):
            depth = depth + t[name] / 1000.0
            out[name] = depth
        out["thickness_um"] = t
        return out

    def inner_retina(self, xy: np.ndarray) -> np.ndarray:
        """ILM to the OPL/ONL border, um (the definition of Chui 2014)."""
        t = self.thickness(xy)
        return t["nfl"] + t["gcl"] + t["ipl"] + t["inl"] + t["opl"]

    # ------------------------------------------------------------------ the avascular zone
    def faz_radius(self, theta: np.ndarray) -> np.ndarray:
        """Radius (mm) of the outline of the capillary avascular zone in each direction: the
        contour on which the inner retina is ``t_crit`` thick."""
        return self.eye["faz_radius_cap"] * self.zone_shape(np.asarray(theta, dtype=float))

    def engine_zone_radius(self, theta: np.ndarray) -> np.ndarray:
        return self.faz["radius"] * self.zone_shape(np.asarray(theta, dtype=float))

    def beyond_faz(self, xy: np.ndarray) -> np.ndarray:
        """Distance (mm) of each point beyond the outline along its own radius; negative inside."""
        xy = np.atleast_2d(np.asarray(xy, dtype=float))
        return np.hypot(xy[:, 0], xy[:, 1]) - self.faz_radius(np.arctan2(xy[:, 1], xy[:, 0]))

    def on_disc(self, xy: np.ndarray, factor: float = 1.0) -> np.ndarray:
        xy = np.atleast_2d(np.asarray(xy, dtype=float))
        return np.hypot(xy[:, 0] - self.disc[0], xy[:, 1] - self.disc[1]) < factor * self.disc_radius

    # ------------------------------------------------------------------ the beds
    def bed_density(self, bed: str, xy: np.ndarray, thickness: dict[str, np.ndarray] | None = None) -> np.ndarray:
        """Capillary length per area (mm per mm^2) that the bed has at each point; zero where
        it does not exist. For the radial peripapillary bed the sum over its sheets."""
        xy = np.atleast_2d(np.asarray(xy, dtype=float))
        t = thickness or self.thickness(xy)
        # the superficial bed makes the terminal ring: its seeds start a little inside the outline,
        # so that the ring itself, which lies between them and the void, comes to lie on it
        inset = self.p["ring_inset"] if bed == "svp" else 0.0
        outside = (self.beyond_faz(xy) > -inset) & ~self.on_disc(xy, 1.0)
        eye = self.eye["density"]
        if bed == "rpc":
            ceiling, scale = self.p["rpc_density"]
            over = np.clip(t["nfl"] - self.p["rpc_threshold"], 0.0, None)
            return np.where(outside, eye * ceiling * (1.0 - np.exp(-over / scale)), 0.0)
        e = np.hypot(xy[:, 0], xy[:, 1])
        in_pit = smoothstep((self.p["pit_reach"][1] - e) / (self.p["pit_reach"][1] - self.p["pit_reach"][0]))
        plateau = eye * self.eye["density_" + bed] * self.p["density"][bed]
        if bed == "svp":
            start, full = self.p["svp_gcl"]
            share, saturate, power = self.p["svp_far"]
            # the terminal ring belongs to this bed: it does not thin out before the outline
            ring_share, width = self.p["svp_ring"]
            ring = ring_share * np.exp(-((np.clip(self.beyond_faz(xy), 0.0, None) / width) ** 2))
            foveal = np.maximum(smoothstep((t["gcl"] - start) / (full - start)), np.maximum(ring, self.p["svp_pit_floor"]))
            far = share + (1.0 - share) * np.clip(t["gcl"] / saturate, 0.0, 1.0) ** power
        elif bed == "icp":
            start, full = self.p["icp_inl"]
            foveal = smoothstep((t["inl"] - start) / (full - start))
            far = self.icp_extent(xy)
        elif bed == "dcp":
            start, full = self.p["dcp_inl"]
            share, saturate = self.p["dcp_far"]
            foveal = smoothstep((t["inl"] - start) / (full - start))
            far = np.clip(share + (1.0 - share) * t["inl"] / saturate, 0.0, 1.0)
        else:
            raise ValueError(bed)
        return np.where(outside, plateau * (in_pit * foveal + (1.0 - in_pit) * far), 0.0)

    def icp_extent(self, xy: np.ndarray) -> np.ndarray:
        """Share of its plateau that the intermediate bed has by position: it ends on an oval
        about the fovea that reaches furthest nasally (Lavia 2020)."""
        xy = np.atleast_2d(np.asarray(xy, dtype=float))
        theta = np.arctan2(xy[:, 1], xy[:, 0])
        a, b, c, d = self.p["icp_oval"]
        reach = a + b * np.cos(theta) + c * np.sin(theta) + d * np.cos(2 * theta)
        half, power = self.p["icp_fall"]
        e = np.hypot(xy[:, 0], xy[:, 1]) / (reach * self.eye["icp_reach"])
        return 1.0 / (1.0 + (e / half) ** power)

    def rpc_sheets(self, nfl_um: np.ndarray) -> np.ndarray:
        """Number of stacked sheets of radial capillaries for a thickness of the NFL."""
        return np.clip(np.ceil(nfl_um / self.p["rpc_sheet_step"]), 1, 3).astype(int)

    def bed_depth(
        self, bed: str, xy: np.ndarray, sheet: np.ndarray | int = 0, wave: np.ndarray | float = 0.0
    ) -> np.ndarray:
        """Depth (mm) of the bed at each point. ``wave`` in [-1, 1] undulates the sheets that
        are not flat (superficial, intermediate); ``sheet`` is the sheet of the radial bed."""
        t = self.thickness(xy)
        nfl, gcl, ipl, inl = t["nfl"], t["gcl"], t["ipl"], t["inl"]
        if bed == "rpc":
            sheets = self.rpc_sheets(nfl)
            room = np.clip(nfl - self.p["rpc_roof"] - self.p["rpc_floor"], 2.0, None)
            k = np.minimum(np.asarray(sheet), sheets - 1)
            depth = self.p["rpc_roof"] + room * (k + 0.5 + 0.25 * np.asarray(wave)) / sheets
            return np.minimum(depth, np.maximum(nfl - 2.0, 3.0)) / 1000.0
        if bed == "svp":
            thin, thick, lo, hi = self.p["svp_fraction"]
            fraction = thin + (thick - thin) * smoothstep((gcl - lo) / (hi - lo))
            fraction = np.clip(fraction + 0.12 * np.asarray(wave), 0.1, 1.0)
            return (nfl + fraction * gcl) / 1000.0
        if bed == "icp":
            fraction = np.clip(self.p["icp_fraction"] + 0.10 * np.asarray(wave), -0.05, 0.35)
            return (nfl + gcl + ipl + fraction * inl) / 1000.0
        if bed == "dcp":
            return (nfl + gcl + ipl + inl + self.p["dcp_offset"]) / 1000.0
        raise ValueError(bed)

    def vessel_depth(self, xy: np.ndarray, radius_mm: np.ndarray, artery: np.ndarray) -> np.ndarray:
        """Depth (mm) of the axis of an arteriole or venule of this lumen radius: in the inner
        ganglion cell layer, arterioles above venules, and never closer to the ILM than its
        own radius and a cover."""
        t = self.thickness(xy)
        reference = t["nfl"] + self.p["vessel_fraction"] * t["gcl"]
        offset = np.where(artery, -self.p["av_offset"], self.p["av_offset"])
        return np.maximum(reference + offset, 1000.0 * np.asarray(radius_mm) + self.p["vessel_cover"]) / 1000.0

    def describe(self) -> dict[str, Any]:
        return {"traits": dict(self.eye), "pit_width_factor": self.pit, "faz": dict(self.faz)}
