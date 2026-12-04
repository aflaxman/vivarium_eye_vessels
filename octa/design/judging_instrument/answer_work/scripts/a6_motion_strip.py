"""A6 (copy of the attacker's x6_motion.py with one addition: strips of the merged picture).

On a device that merges two volumes, a strip event displaces a run of picture lines in BOTH volumes (what a
failed registration of the merged picture leaves): along rows with rate STRIP_ROWS, along columns with rate
STRIP_COLS per picture, offsets and hold as the events of 3.5, no line. The one-volume events of 3.5 stay.
Asks (HA5): are the ends of such strips found as breaks by the judge's detector, and at which rates do the
rows and columns of AngioVue 3 mm reach the real 0.23 and 0.18 breaks per picture?

    python a6_motion_strip.py DEVICE N_PICTURES STRIP_ROWS STRIP_COLS

Original head of x6:
X6: the scan plan of 3.5 with the start values of its table, sampled B-scan by B-scan (3.6), with the lines
of 3.8 and 3.10, read by the judge's line detector. Superficial slab, nominal acquisitions.

Asks: (1) what rates of bright lines, dark lines and breaks does the detector find, along rows and columns,
against the real rates that the table names as its targets; (2) is a held offset in one of two merged
volumes found as a break; (3) how many breaks does a picture hold (a held offset has two ends).

    python x6_motion.py DEVICE N_PICTURES
"""
import json
import sys
import time
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chain_attack as ch
import measures as ms
import realdata as rd
import render_lib as rl

device, count = sys.argv[1], int(sys.argv[2])
scale_rate = 1.0
STRIP = (float(sys.argv[3]), float(sys.argv[4]))
dev = ch.DEVICES[device]
exec(compile(Path(__file__).with_name("x4_presets.py").read_text(), "x4_presets.py", "exec"))
PRESET = PRESETS[device]
# table of 3.5: event_rate, bright_share, dark_share, bright_strength, dark_gain, offset_um, hold, raise_share, raise_mean
MOTION = {
    "angiovue_3mm": (0.35, 0.3, 0.0, (0.3, 0.9), (0.6, 0.9), 30.0, (2, 11), 0.0, 0.0),
    "triton_3mm": (1.0, 0.7, 0.15, (0.15, 1.0), (0.6, 0.9), 12.0, (2, 11), 0.3, 0.02),
    "plex_3mm": (0.6, 0.0, 0.0, (0.3, 0.9), (0.6, 0.9), 30.0, (2, 11), 0.0, 0.0),
}[device]
RATE, BRIGHT, DARK, STRENGTH, DGAIN, OFFSET_UM, HOLD, RAISE_SHARE, RAISE_MEAN = MOTION
G = ch.plateau_gain(dev.speckle_cv)
P, FINE, MARGIN = dev.pixels, ch.FINE, ch.MARGIN
t0 = time.time()
nodes, segments, meta = ch.load_cached("mesh_2001_3")
cover, _, info = ch.occupancy(nodes, segments, dev)
centre = dev.z0_um + ch.DZ_UM * (np.arange(dev.cells) + 0.5)
cut = dev.slabs["superficial"][1]
cells = [k for k in range(dev.cells) if centre[k] < cut and cover[k].any()]
fine = []  # per volume: [cell, row, column] noise-free signal on the fine grid
for fast_axis in (1, 0)[: dev.volumes]:
    fine.append(np.stack([ch.cell_signal_fine(cover[k], None, dev, fast_axis).astype(np.float16) for k in cells]))
del cover
base = [np.stack([ch.sample(f[k].astype(np.float32)) for k in range(len(cells))]) for f in fine]
print("built", len(cells), "cells,", round(time.time() - t0, 1), "s", flush=True)

rr, cc = np.indices((P, P))
radius_mm = np.hypot(rr - (P - 1) / 2, cc - (P - 1) / 2) * dev.pitch_um / 1000.0
q = radius_mm / rl.zone_radius(meta)
t = np.where(q <= 0.35, 0.0, np.where(q <= 1.0, 0.78 * (q - 0.35) / 0.65, np.minimum(1.0, 0.78 + 0.22 * (q - 1.0) / 0.5)))
thick = cut * t
tau = np.minimum(1.0, thick / 50.0)
valid = rd.valid_mask(device, (P, P))
JJ = MARGIN + FINE * np.arange(P) + 1


def plan(rng):
    """3.5, one volume, nominal acquisition (M = 1)."""
    n = rng.poisson(RATE * scale_rate)
    offset = np.zeros((P, 2))
    bright, gain = np.zeros(P), np.ones(P)
    events = []
    for _ in range(n):
        line = int(rng.integers(2, P - 2))
        u = rng.random()
        kind = "bright" if u < BRIGHT else ("dark" if u < BRIGHT + DARK else "break")
        s, g = rng.uniform(*STRENGTH), rng.uniform(*DGAIN)
        width = 2 if rng.random() < 1 / 6 else 1
        step = np.array([rng.uniform(-1, 1), rng.uniform(-1, 1)]) * OFFSET_UM
        hold = int(rng.integers(HOLD[0], HOLD[1] + 1))
        offset[line : line + hold] += step
        if kind == "bright":
            bright[line : line + width] = np.maximum(bright[line : line + width], s)
        if kind == "dark":
            gain[line : line + width] *= g
        events.append({"line": line, "kind": kind, "strength": float(s), "gain": float(g), "width": width, "step_um": step.tolist(), "hold": hold})
    raised = np.where(rng.random(P) < RAISE_SHARE, rng.exponential(RAISE_MEAN if RAISE_MEAN > 0 else 1.0, P), 0.0) if RAISE_SHARE > 0 else np.zeros(P)
    fine_offset = np.clip(np.round(offset / dev.fine_um), -24, 24).astype(int)
    return fine_offset, bright, gain, raised, events


def strips(rng):
    """Strips of the merged picture: per axis a list of (line, hold, step in fine pixels)."""
    out = []
    for axis in (0, 1):
        found = []
        for _ in range(rng.poisson(STRIP[axis])):
            line = int(rng.integers(2, P - 2))
            step = np.array([rng.uniform(-1, 1), rng.uniform(-1, 1)]) * OFFSET_UM
            hold = int(rng.integers(HOLD[0], HOLD[1] + 1))
            found.append({"line": line, "hold": hold, "step_um": step.tolist(), "fine": np.clip(np.round(step / dev.fine_um), -24, 24).astype(int)})
        out.append(found)
    return out


def sampled(volume, fine_offset, strip=None):
    """S_v[k, i, j] with the displaced B-scans read at their places (3.6); strips displace picture rows
    (axis 0) or columns (axis 1) in whatever volume."""
    s = base[volume].copy()
    f = fine[volume]
    if strip is not None:
        for ev in strip[0]:
            dx, dy = ev["fine"]
            for line in range(ev["line"], min(ev["line"] + ev["hold"], P)):
                r0, c = MARGIN + FINE * line + 1 + dy, JJ + dx
                s[:, line, :] = 0.25 * (f[:, r0, c].astype(np.float32) + f[:, r0 + 1, c] + f[:, r0, c + 1] + f[:, r0 + 1, c + 1])
        for ev in strip[1]:
            dx, dy = ev["fine"]
            for line in range(ev["line"], min(ev["line"] + ev["hold"], P)):
                c0, r = MARGIN + FINE * line + 1 + dx, JJ + dy
                s[:, :, line] = 0.25 * (f[:, r, c0].astype(np.float32) + f[:, r + 1, c0] + f[:, r, c0 + 1] + f[:, r + 1, c0 + 1])
    for line in np.nonzero(np.any(fine_offset != 0, axis=1))[0]:
        dx, dy = fine_offset[line]
        if volume == 0:  # B-scans are rows
            r0, c = MARGIN + FINE * line + 1 + dy, JJ + dx
            s[:, line, :] = 0.25 * (f[:, r0, c].astype(np.float32) + f[:, r0 + 1, c] + f[:, r0, c + 1] + f[:, r0 + 1, c + 1])
        else:  # B-scans are columns
            c0, r = MARGIN + FINE * line + 1 + dx, JJ + dy
            s[:, :, line] = 0.25 * (f[:, r, c0].astype(np.float32) + f[:, r + 1, c0] + f[:, r, c0 + 1] + f[:, r + 1, c0 + 1])
    return s


def acquire(seed, with_motion=True):
    rng = np.random.default_rng([seed, 7])
    plans = [plan(np.random.default_rng([seed, 50 + v])) for v in range(dev.volumes)]
    strip = strips(np.random.default_rng([seed, 70])) if with_motion else None
    F = np.zeros((P, P))
    rise = np.zeros((P, P))
    for v in range(dev.volumes):
        fine_offset, bright, gain, raised, events = plans[v]
        if not with_motion:
            fine_offset, bright, gain, raised = np.zeros_like(fine_offset), np.zeros(P), np.ones(P), np.zeros(P)
        s = sampled(v, fine_offset, strip)
        xi = ch.speckle_field(s.shape, dev.speckle_cv, dev.speckle_corr, np.random.default_rng([seed, v]), 2 if v == 0 else 1)
        f = (s * xi).max(axis=0)
        texture = np.exp(np.sqrt(np.log(1 + 0.35**2)) * np.random.default_rng([seed, 60 + v]).standard_normal((P, P)) - 0.5 * np.log(1 + 0.35**2))
        line_rise = bright + raised
        if v == 0:
            f = f * gain[:, None]
            rise += np.clip(line_rise[:, None] * texture, 0, 1) / dev.volumes
        else:
            f = f * gain[None, :]
            rise += np.clip(line_rise[None, :] * texture, 0, 1) / dev.volumes
        F += f / dev.volumes
    F = ch.smooth(F, dev)
    family, scale, offset, kmin, kper, cfast, cslow = PRESET["inner"]
    N = G * ch.zone_noise(ch.zone_field((P, P), cslow, cfast, rng), family, scale, offset, kmin + kper * thick)
    L = np.maximum(F, N)
    L = np.where(L < G, L + rise * tau * (G - L), L)
    img = ch.display_spec(L / G, PRESET["white"], PRESET["black"], PRESET["levels"], PRESET["ceiling"], PRESET["jpeg"], 1.0, PRESET["local"], PRESET["rows"])
    return img, plans, strip


def near(lines, target, tol=1):
    return any(abs(x - target) <= tol for x in lines)


first, _, _ = acquire(1, with_motion=False)
V = ms.wide_vessels(first.astype(np.float32), dev.pitch_um, valid)["V"]
totals = {axis: Counter() for axis in ("rows", "cols")}
hist = {axis: Counter() for axis in ("rows", "cols")}
per_event = Counter()
planted = Counter()
quiet = {axis: Counter() for axis in ("rows", "cols")}
for seed in range(1, count + 1):
    img, plans, strip = acquire(seed)
    for axis_name, axis, v in (("rows", 0, 0), ("cols", 1, 1)):
        e = ms.line_events(img.astype(np.float32), valid, V, axis)
        for k in ("bright", "dark", "breaks", "events"):
            totals[axis_name][k] += e[k]
        hist[axis_name][e["breaks"]] += 1
        for ev in strip[axis]:
            big = max(abs(ev["step_um"][0]), abs(ev["step_um"][1])) >= 2 * dev.pitch_um
            key = (axis_name, "strip", "2px+" if big else "under 2px")
            planted[key] += 1
            per_event[key + ("start",)] += near(e["break_lines"], ev["line"] - 1)
            per_event[key + ("end",)] += near(e["break_lines"], ev["line"] + ev["hold"] - 1) if ev["line"] + ev["hold"] < P - 1 else False
        if v < dev.volumes:
            for ev in plans[v][4]:
                big = max(abs(ev["step_um"][0]), abs(ev["step_um"][1])) >= 2 * dev.pitch_um
                key = (axis_name, ev["kind"], "2px+" if big else "under 2px")
                planted[key] += 1
                found_start = near(e["break_lines"], ev["line"] - 1) or near(e["bright_lines"], ev["line"]) or near(e["dark_lines"], ev["line"])
                found_end = near(e["break_lines"], ev["line"] + ev["hold"] - 1) if ev["line"] + ev["hold"] < P - 1 else False
                per_event[key + ("start",)] += found_start
                per_event[key + ("end",)] += found_end
                per_event[key + ("both",)] += found_start and found_end
                if ev["kind"] == "bright":
                    per_event[key + ("bright line",)] += near(e["bright_lines"], ev["line"])
    if seed <= 40:  # the same pictures without motion: what the detector finds anyway
        img0, _, _ = acquire(seed, with_motion=False)
        for axis_name, axis in (("rows", 0), ("cols", 1)):
            e = ms.line_events(img0.astype(np.float32), valid, V, axis)
            for k in ("bright", "dark", "breaks", "events"):
                quiet[axis_name][k] += e[k]
    if seed % 25 == 0:
        print(seed, "pictures", round(time.time() - t0), "s", flush=True)
result = {"device": device, "pictures": count, "strip_rates": STRIP, "V_grey": V,
          "per_picture": {a: {k: totals[a][k] / count for k in ("bright", "dark", "breaks", "events")} for a in totals},
          "breaks_per_picture_histogram": {a: dict(sorted(hist[a].items())) for a in hist},
          "without_motion_per_picture": {a: {k: quiet[a][k] / 40 for k in ("bright", "dark", "breaks", "events")} for a in quiet},
          "planted": {" / ".join(k): v for k, v in sorted(planted.items())},
          "found": {" / ".join(k): v for k, v in sorted(per_event.items())}}
(Path(__file__).resolve().parent.parent / "out" / f"a6_motion_strip_{device}_{STRIP[0]}_{STRIP[1]}.json").write_text(json.dumps(result, indent=1) + "\n")
print(json.dumps(result, indent=1))
