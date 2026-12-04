"""The layer model of one eye: thickness of the retinal layers at any place, the depth of
their boundaries below the inner limiting membrane, the traits that differ between eyes and
the outline of the avascular zone of the capillaries.

Positions are in mm (fovea at the origin, disc at positive x, +y superior); thicknesses and
depths that this module returns are in mm, its constants are written in um.

Every function is a closed form of the position and of the eye: nothing here depends on a
field of view.
"""

from __future__ import annotations

from typing import Any

import numpy as np

TRAIT_STREAM = 41001  # numbers this stream of traits among the streams keyed by the seed
VARIATION_LIMIT = 2.0

# ---------------------------------------------------------------------------------------
# Constants of the mean eye (um, mm). Fitted by fit_layers.py to Najeeb 2022 (ETDRS ring
# means of every layer), Gabriele 2007 (nerve fibre layer at 1.7 mm from the disc centre and
# its slope), Jia 2017 (48 um along the arcades at 5.0 to 5.5 mm), Lavia 2020 (separations of
# the beds out to 8 mm), Chui 2014 (inner retina of 66 to 68 um at the edge of the zone).
# ---------------------------------------------------------------------------------------
LAYERS = ("gcl", "ipl", "inl", "opl")
# per layer: bump A (um), plateau B (um), radius scale rho (mm), steepness gamma,
# far fraction, where the far decline is centred (mm), how wide it is (mm),
# first and second harmonic of the plateau about the fovea (nasal = 0 degrees)
MACULA = {
    "gcl": dict(a=25.8, b=44.4, rho=0.840, gamma=1.79, far=0.30, mid=3.6, width=1.3, h1=0.055, h2=0.007),
    "ipl": dict(a=28.5, b=24.4, rho=0.999, gamma=1.55, far=0.62, mid=5.0, width=1.6, h1=-0.005, h2=0.073),
    "inl": dict(a=17.6, b=33.2, rho=0.659, gamma=1.68, far=0.45, mid=7.3, width=0.7, h1=0.036, h2=0.006),
    "opl": dict(a=14.9, b=27.7, rho=0.604, gamma=1.67, far=0.65, mid=6.0, width=1.5, h1=-0.022, h2=-0.019),
}
PIT_FLOOR_REACH = 0.33  # mm: how far a residue of inner layers at the centre extends
PIT_SCALE_REACH = 1.0  # mm: beyond it the size of the pit no longer scales the layers
# nerve fibre layer
NFL = dict(
    d_ref=1.7,  # mm from the disc centre at which the profile round the disc is given
    base=70.5,  # um, all round the disc
    nasal=9.2,  # um more on the nasal side
    hump=(91.9, 109.0),  # um, the superior and the inferior arcuate bundle
    hump_angle=(88.3, 88.3),  # degrees from the temporal direction at d_ref
    hump_kappa=8.0,  # concentration of a hump (von Mises)
    bend=15.0,  # degrees per mm: the humps lean to the temporal side with distance
    bend_floor=43.8,  # degrees: the angle of the arcades far from the disc
    fall=(1.106, 1.539),  # exponent of the fall with distance: on the humps and temporal, nasal
    fovea_reach=0.932,  # mm: the layer builds up over this distance from the fovea
    fovea_power=1.6,
    floor=9.0,  # um: thinnest layer of fibres far from the disc
    taper_from=5.5,  # mm from the disc centre: beyond it the bundles thin out faster
    taper_reach=4.0,  # mm
)
OUTER = dict(centre=222.0, ring=150.0, far=128.0, reach=0.62, far_reach=3.0)  # um, mm
T_CRIT = 67.0  # um: inner retina (ILM to OPL-ONL) at the edge of the avascular zone
T_CRIT_SD = 9.0
PIT_WIDTH_SD = 0.085  # of the logarithm of the new trait of pit width
ENGINE_FAZ_RADIUS = 0.42  # mm: the median radius of the zone that the growth engine plans
ZONE_CAP = 0.93  # largest radius of the capillary zone, as a share of the engine's outline


def _variates(rng: np.random.Generator, count: int) -> np.ndarray:
    return np.clip(rng.normal(0.0, 1.0, count), -VARIATION_LIMIT, VARIATION_LIMIT)


def eye_traits(seed: int, anat: dict[str, Any]) -> dict[str, Any]:
    """The traits that this model adds to the eye of ``seed``.

    They are drawn from a stream of their own, ``default_rng([seed, TRAIT_STREAM])``, in a
    fixed order (new traits are appended, none is ever removed), so no eye of the growth
    engine changes. ``anat`` is ``state["anat"]`` of the eye or ``plexus.anatomy`` of its
    seed: the outline that the engine plans for its avascular zone sets the width of the pit.
    """
    rng = np.random.default_rng([int(seed), TRAIT_STREAM])
    z = _variates(rng, 24)
    faz = anat["faz"]
    # how large the pit of this eye is for an eye of the model, in standard deviations: the zone
    # that growth kept free (a trait of the engine) and the new trait together
    size = (np.log(faz["radius"] / ENGINE_FAZ_RADIUS) + PIT_WIDTH_SD * z[0]) / np.hypot(0.12, PIT_WIDTH_SD)
    # a small pit keeps a residue of inner layers at its centre and a thicker outer retina
    floor = float(np.clip(8.0 - 8.0 * size + 4.0 * z[2], 0.0, 40.0))
    traits = dict(
        seed=int(seed),
        disc=[float(anat["disc"][0]), float(anat["disc"][1])],
        disc_radius=float(anat["disc_radius"]),
        engine_faz=dict(
            radius=float(faz["radius"]),
            oval=float(faz["oval"]),
            axis=float(faz["axis"]),
            lobes=[[float(a), float(b)] for a, b in faz["lobes"]],
        ),
        # the foveal pit
        pit_width=float(np.exp(PIT_WIDTH_SD * z[0])),  # factor on the radial scale of the inner layers
        t_crit=float(T_CRIT + T_CRIT_SD * z[1]),  # um
        pit_floor=floor,  # um of inner layers left at the centre of the pit
        outer_centre=float(OUTER["centre"] - 9.0 * size + 8.0 * z[3]),  # um, ONL to RPE at the centre
        # layers
        layer_scale=float(np.exp(0.05 * z[4])),
        nfl_scale=float(np.exp(0.10 * z[5])),
        hump_shift=[float(9.0 * z[6]), float(9.0 * z[7])],  # degrees
        # capillaries
        density=float(np.exp(0.08 * z[8])),
        density_bed=[float(np.exp(0.05 * v)) for v in z[9:13]],  # NFL, SVP, ICP, DCP
        lumen_um=float(6.6 * np.exp(0.06 * z[13])),
        free_zone_um=float(30.0 * np.exp(0.20 * z[14])),
        # flow
        blood_flow_ul_min=float(46.0 * np.exp(0.18 * z[15]) * anat["eye"]["caliber"] ** 2.8),
        vortex_bias=float(z[16]),
        outline_phase=float(rng.uniform(0.0, 1.0)),
    )
    return traits


def _engine_outline(theta: np.ndarray, faz: dict[str, Any]) -> np.ndarray:
    """Radius (mm) of the zone that the growth engine keeps free of sites (its
    ``_faz_outline``), from the trait record."""
    shape = 1.0 + faz["oval"] * np.cos(2 * (theta - faz["axis"]))
    for order, (amplitude, phase) in zip((3, 4), faz["lobes"]):
        shape = shape + amplitude * np.cos(order * theta + phase)
    return faz["radius"] * shape


def pit_scale(theta: np.ndarray, eye: dict[str, Any], r: np.ndarray | float = 0.0) -> np.ndarray:
    """Factor on the radial scale of the inner layers in the direction theta at the distance
    r (mm) from the fovea: the floor of the pit of an eye is as wide and as oval as the zone
    that its growth kept free of vessels, and the factor fades to 1 beyond the rim."""
    centre = eye["pit_width"] * _engine_outline(theta, eye["engine_faz"]) / ENGINE_FAZ_RADIUS
    return 1.0 + (centre - 1.0) * np.exp(-((np.asarray(r, float) / PIT_SCALE_REACH) ** 2))


def _decline(r: np.ndarray, far: float, mid: float, width: float) -> np.ndarray:
    return far + (1.0 - far) / (1.0 + np.exp((r - mid) / width))


def nfl_thickness(x: np.ndarray, y: np.ndarray, eye: dict[str, Any]) -> np.ndarray:
    """Thickness of the nerve fibre layer (mm)."""
    p = NFL
    x, y = np.asarray(x, float), np.asarray(y, float)
    disc = np.asarray(eye["disc"])
    to_fovea = -disc / np.hypot(*disc)
    vx, vy = x - disc[0], y - disc[1]
    d = np.maximum(np.hypot(vx, vy), 1e-6)
    along = (vx * to_fovea[0] + vy * to_fovea[1]) / d
    across = -(to_fovea[0] * vy - to_fovea[1] * vx) / d  # positive on the superior side
    phi = np.arctan2(across, along)  # 0 temporal, +90 degrees superior
    d_eff = np.maximum(d, 0.85 * eye["disc_radius"])
    lean = p["bend"] * np.clip(d_eff - p["d_ref"], 0.0, None)
    profile = p["base"] + p["nasal"] * 0.5 * (1.0 - np.cos(phi))
    hump_weight = np.zeros_like(d)
    for side, (height, angle, shift) in enumerate(zip(p["hump"], p["hump_angle"], eye["hump_shift"])):
        centre = np.deg2rad(np.maximum(angle + shift - lean, p["bend_floor"]))
        centre = centre if side == 0 else -centre
        bell = np.exp(p["hump_kappa"] * (np.cos(phi - centre) - 1.0))
        profile = profile + height * bell
        hump_weight = hump_weight + bell
    nasal_side = 0.5 * (1.0 - np.cos(phi)) * (1.0 - np.clip(hump_weight, 0.0, 1.0))
    power = p["fall"][0] + (p["fall"][1] - p["fall"][0]) * nasal_side
    thickness = profile * (p["d_ref"] / d_eff) ** power
    thickness = thickness * np.exp(-((np.clip(d - p["taper_from"], 0.0, None) / p["taper_reach"]) ** 2))
    r = np.hypot(x, y)
    theta = np.arctan2(y, x)
    built = 1.0 - np.exp(-((r / (p["fovea_reach"] * pit_scale(theta, eye, r))) ** p["fovea_power"]))
    thickness = np.maximum(thickness, p["floor"]) * built
    return 1e-3 * eye["nfl_scale"] * thickness


def macular_layers(x: np.ndarray, y: np.ndarray, eye: dict[str, Any]) -> dict[str, np.ndarray]:
    """Thickness (mm) of the ganglion cell, inner plexiform, inner nuclear and outer
    plexiform layer."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    r = np.hypot(x, y)
    theta = np.arctan2(y, x)
    scale = pit_scale(theta, eye, r)
    residue = eye["pit_floor"] * np.exp(-((r / (PIT_FLOOR_REACH * scale)) ** 2))
    shares = {"gcl": 0.30, "ipl": 0.25, "inl": 0.25, "opl": 0.20}
    out = {}
    for name in LAYERS:
        p = MACULA[name]
        u = (r / (p["rho"] * scale)) ** p["gamma"]
        angular = 1.0 + p["h1"] * np.cos(theta) + p["h2"] * np.cos(2 * theta)
        plateau = p["b"] * angular * _decline(r, p["far"], p["mid"], p["width"])
        thickness = p["a"] * u * np.exp(1.0 - u) + plateau * (1.0 - np.exp(-u))
        out[name] = 1e-3 * (eye["layer_scale"] * thickness + shares[name] * residue)
    return out


def outer_thickness(x: np.ndarray, y: np.ndarray, eye: dict[str, Any]) -> np.ndarray:
    """Thickness (mm) from the outer edge of the outer plexiform layer to Bruch's membrane."""
    r = np.hypot(np.asarray(x, float), np.asarray(y, float))
    theta = np.arctan2(y, x)
    scale = pit_scale(theta, eye, r)
    near = np.exp(-((r / (OUTER["reach"] * scale)) ** 1.6))
    far = 1.0 - np.exp(-((r / OUTER["far_reach"]) ** 2))
    ring = OUTER["ring"] + (OUTER["far"] - OUTER["ring"]) * far
    return 1e-3 * (ring + (eye["outer_centre"] - OUTER["ring"]) * near)


def layers(x: np.ndarray, y: np.ndarray, eye: dict[str, Any]) -> dict[str, np.ndarray]:
    """Thickness of every layer and the depth of every boundary below the inner limiting
    membrane, all in mm: ``nfl, gcl, ipl, inl, opl, outer`` and ``z_nfl_gcl, z_gcl_ipl,
    z_ipl_inl, z_inl_opl, z_opl_onl, z_rpe``; ``inner`` is the thickness from the inner
    limiting membrane to the outer edge of the outer plexiform layer."""
    out = dict(macular_layers(x, y, eye))
    out["nfl"] = nfl_thickness(x, y, eye)
    out["outer"] = outer_thickness(x, y, eye)
    out["z_nfl_gcl"] = out["nfl"]
    out["z_gcl_ipl"] = out["z_nfl_gcl"] + out["gcl"]
    out["z_ipl_inl"] = out["z_gcl_ipl"] + out["ipl"]
    out["z_inl_opl"] = out["z_ipl_inl"] + out["inl"]
    out["z_opl_onl"] = out["z_inl_opl"] + out["opl"]
    out["inner"] = out["z_opl_onl"]
    out["z_rpe"] = out["inner"] + out["outer"]
    return out


def inner_thickness(x: np.ndarray, y: np.ndarray, eye: dict[str, Any]) -> np.ndarray:
    return layers(x, y, eye)["inner"]


def zone_radius(theta: np.ndarray, eye: dict[str, Any], t_crit_um: np.ndarray | float | None = None, capped: bool = True) -> np.ndarray:
    """Radius (mm) in the direction theta at which the inner retina reaches the critical
    thickness of the eye: the smooth outline of the avascular zone of the capillaries."""
    theta = np.asarray(theta, float)
    target = 1e-3 * (eye["t_crit"] if t_crit_um is None else np.asarray(t_crit_um, float))
    lo, hi = np.zeros_like(theta), np.full_like(theta, 1.2)
    for _ in range(34):
        mid = 0.5 * (lo + hi)
        thick = inner_thickness(mid * np.cos(theta), mid * np.sin(theta), eye)
        inside = thick < target
        lo, hi = np.where(inside, mid, lo), np.where(inside, hi, mid)
    if not capped:
        return 0.5 * (lo + hi)
    # the capillaries never leave the zone that growth kept free of arterioles and venules
    return np.minimum(0.5 * (lo + hi), ZONE_CAP * _engine_outline(theta, eye["engine_faz"]))


def pit_metrics(eye: dict[str, Any]) -> dict[str, float]:
    """Depth, rim-to-rim diameter and volume of the foveal pit of the total thickness
    profile, its central thickness and its largest slope, as OCT studies measure them."""
    r = np.linspace(0.0, 2.0, 801)
    angles = np.deg2rad(np.arange(0, 360, 15))
    depth, radius, volume, slope = [], [], 0.0, []
    for angle in angles:
        total = layers(r * np.cos(angle), r * np.sin(angle), eye)["z_rpe"]
        rim = int(np.argmax(total))
        depth.append(total[rim] - total[0])
        radius.append(r[rim])
        volume += np.trapezoid((total[rim] - total[: rim + 1]) * r[: rim + 1], r[: rim + 1]) * np.deg2rad(15)
        slope.append(np.degrees(np.arctan(np.max(np.gradient(total[: rim + 1], r[: rim + 1])))))
    centre = float(layers(np.zeros(1), np.zeros(1), eye)["z_rpe"][0])
    return dict(
        central_thickness_um=1e3 * centre,
        pit_depth_um=1e3 * float(np.mean(depth)),
        pit_diameter_mm=2.0 * float(np.mean(radius)),
        pit_volume_mm3=float(volume),
        pit_slope_deg=float(np.mean(slope)),
    )
