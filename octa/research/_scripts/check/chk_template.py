"""The template of directions of seed 2001 from the formula of the report (section 4),
written out here, against plexus._direction_field probed with two edges per point."""
import json
import numpy as np
from vivarium_eye_vessels.retina import plexus
import chk_lib as L

state, nodes = L.grow(2001)
anat, p = state["anat"], state["params"]
disc = np.asarray(anat["disc"], float)
R = float(anat["disc_radius"])


def fade(x, lo, hi):
    t = np.clip((x - lo) / (hi - lo), 0.0, 1.0)
    return 1.0 - t * t * (3 - 2 * t)


def template(q):
    """Strength A and axis phi* (radians, modulo pi) from the formula."""
    off_d = q - disc
    r_d = np.hypot(*off_d.T)
    phi_d = np.arctan2(off_d[:, 1], off_d[:, 0])
    bearing = np.degrees(phi_d)
    fibres = fade(np.abs(bearing), *p["fibre_sector"]) * (1.0 - fade(r_d, R, R + plexus.FIBRE_ONSET))
    outside = r_d - R
    rise, full, gone = p["collar_reach"]
    collar = (1.0 - fade(outside, 0.0, rise)) * fade(outside, full, gone)
    g_d = np.maximum(p["fibre_gain"] * fibres, p["collar_gain"] * collar)
    r_f = np.hypot(*q.T)
    phi_f = np.arctan2(q[:, 1], q[:, 0])
    g_f = p["foveal_gain"] * fade(r_f, *p["foveal_reach"])
    # log factor = -g_d cos 2(phi - phi_d) - g_f cos 2(phi - phi_f) = -A cos 2(phi - phi*)
    c = g_d * np.cos(2 * phi_d) + g_f * np.cos(2 * phi_f)
    s = g_d * np.sin(2 * phi_d) + g_f * np.sin(2 * phi_f)
    return np.hypot(c, s), 0.5 * np.arctan2(s, c), phi_d, phi_f, g_d, g_f


def probed(q, eps=1e-6):
    """The same from the private function with probe edges at 0 and 45 degrees."""
    logs = []
    for ang in (0.0, np.pi / 4, np.pi / 2, 3 * np.pi / 4, 0.3, 1.9):
        u = np.array([np.cos(ang), np.sin(ang)]) * eps
        a, b = q - u / 2, q + u / 2
        logs.append(np.log(plexus._direction_field(a, b, np.full(len(q), eps), anat, p)))
    l0, l45 = logs[0], logs[1]
    A = np.hypot(l0, l45)
    phi = 0.5 * np.arctan2(-l45, -l0)
    err = 0.0
    for ang, l in zip((np.pi / 2, 3 * np.pi / 4, 0.3, 1.9), logs[2:]):
        err = max(err, float(np.abs(l - (-A * np.cos(2 * (ang - phi)))).max()))
    return A, phi, err


def axis_diff(a, b):
    d = np.abs(np.mod(a - b + np.pi / 2, np.pi) - np.pi / 2)
    return np.degrees(d)


out = {"fields": {}}
for name, field in L.fields_of(state).items():
    cx, cy, half = field
    n = int(round(2 * half / 0.02))
    ax = (np.arange(n) + 0.5) * 0.02 - half
    gx, gy = np.meshgrid(cx + ax, cy + ax)
    q = np.column_stack([gx.ravel(), gy.ravel()])
    A, phi, phi_d, phi_f, g_d, g_f = template(q)
    A2, phi2, err = probed(q)
    act = A > 0.02
    out["fields"][name] = {
        "share_A_above_0p02": float(act.mean()),
        "share_A_above_0p1": float((A > 0.1).mean()),
        "mean_A": float(A.mean()),
        "max_A": float(A.max()),
        "share_axis_radial_from_disc_within_10deg": float((act & (axis_diff(phi, phi_d) <= 10)).mean()),
        "share_axis_radial_from_fovea_within_10deg": float((act & (axis_diff(phi, phi_f) <= 10)).mean()),
        "formula_vs_private_function_max_abs_dA": float(np.abs(A - A2).max()),
        "formula_vs_private_function_max_axis_deg_where_acting": float(axis_diff(phi, phi2)[act].max()) if act.any() else 0.0,
        "second_harmonic_error_of_probe": err,
    }
# where the template is not zero
r = np.linspace(0, 3, 301)
out["foveal_gain_at_r_mm"] = {str(x): float(p["foveal_gain"] * fade(np.array([x]), *p["foveal_reach"])[0]) for x in (0.5, 1.5, 2.0, 2.4)}
out["collar_gone_mm_outside_rim"] = p["collar_reach"][2]
print(json.dumps(out, indent=1))
