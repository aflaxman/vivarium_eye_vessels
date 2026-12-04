"""X6 (fault 14): how far in do drawn vessels come, and what does a lower cap of the zone cost?

Part 1 (grown eyes): the innermost wall and axis of any drawn vessel, as a share of the
engine's zone radius in that direction; where the outline of the ring (R_w of 2.4) lies at
caps 0.93, 0.86, 0.84; drawn vessel inside the outline. Eight eyes on disk and SEEDS grown here.
Part 2 (300 eyes not grown): area of the zone (smooth contour, as D1) for each cap.
Usage: x6_zone.py grown SEED...   |   x6_zone.py caps
"""
import json, pickle, sys, time
import numpy as np
import rig2
from rig2 import sl
import ulayers
from vivarium_eye_vessels.retina import plexus

def measure(seed, source=None):
    eye = sl.Eye(seed, source)
    nodes = eye.nodes
    par = nodes["parent"].to_numpy(); has = par >= 0
    xy = nodes[["x", "y"]].to_numpy(float); rad = nodes["radius"].to_numpy(float)
    pa = nodes.index.get_indexer(par[has]); a, b = xy[pa], xy[has]; rr = rad[has]
    near = (np.hypot(*a.T) < 1.0) | (np.hypot(*b.T) < 1.0)
    a, b, rr = a[near], b[near], rr[near]
    L = np.hypot(*(b - a).T); cnt = np.maximum(np.ceil(L / 0.002).astype(int), 1)
    seg = np.repeat(np.arange(len(a)), cnt); first = np.cumsum(cnt) - cnt
    t = (np.arange(cnt.sum()) - first[seg] + 0.5) / cnt[seg]
    p = a[seg] + (b[seg] - a[seg]) * t[:, None]; w = (L / cnt)[seg]; radius = rr[seg]
    r = np.hypot(*p.T); th = np.arctan2(p[:, 1], p[:, 0])
    Re = plexus.avascular_zone_radius(eye.anat, th)
    row = dict(seed=seed, t_crit=eye.t["t_crit"], faz_radius=float(eye.anat["eye"]["faz_radius"]),
               innermost_axis_over_Re=float((r / Re).min()), innermost_wall_over_Re=float(((r - radius) / Re).min()),
               innermost_wall_um_inside_0_9_Re=float(1e3 * (0.9 * Re - (r - radius)).max()))
    for cap in (0.93, 0.86, 0.84):
        ulayers.ZONE_CAP = cap
        eye._edges = {}
        Rw = eye.edge_radius(th)
        inside = (r - radius) < Rw
        theta = np.linspace(0, 2 * np.pi, 721)
        ring = eye.zone_wobble(theta); re = plexus.avascular_zone_radius(eye.anat, theta)
        row[f"cap {cap}"] = dict(outline_at_cap_share=float((ring >= cap * re - 1e-9).mean()), drawn_mm_inside=float(w[inside].sum()),
                                 deepest_wall_inside_um=float(1e3 * (Rw - (r - radius)).max()),
                                 clear_um=float(1e3 * ((r - radius) - Rw).min()))
    ulayers.ZONE_CAP = 0.93
    return row

if sys.argv[1] == "grown":
    rows = []
    for seed in (3001, 3002, 3003, 3004, 3005, 3006, 3011, 4242):
        rows.append(measure(seed))
    from vivarium_eye_vessels.retina import network
    for seed in [int(s) for s in sys.argv[2:]]:
        t0 = time.time()
        state = plexus.run(seed); nodes = network.vessel_network(state, seed)
        rows.append(measure(seed, dict(anat=state["anat"], nodes=nodes)))
        del state, nodes
        print(seed, round(time.time() - t0, 1), "s", flush=True)
    json.dump(rows, open("x6_zone_grown.json", "w"), indent=1)
    for r in rows:
        print(f"{r['seed']}: t_crit {r['t_crit']:.1f} R {r['faz_radius']:.3f} | innermost axis {r['innermost_axis_over_Re']:.3f} Re, wall {r['innermost_wall_over_Re']:.3f} Re ({r['innermost_wall_um_inside_0_9_Re']:.0f} um inside 0.9 Re) | "
              + " | ".join(f"cap {c}: at cap {100*r[f'cap {c}']['outline_at_cap_share']:.0f} %, clear {r[f'cap {c}']['clear_um']:.0f} um, inside {r[f'cap {c}']['drawn_mm_inside']:.3f} mm" for c in (0.93, 0.86, 0.84)))
    ax = np.array([r["innermost_axis_over_Re"] for r in rows]); wl = np.array([r["innermost_wall_over_Re"] for r in rows])
    print(f"{len(rows)} eyes: innermost axis over Re: min {ax.min():.3f} 5th pct {np.percentile(ax,5):.3f} median {np.median(ax):.3f}; wall: min {wl.min():.3f} median {np.median(wl):.3f}")
else:
    out = {}
    theta = np.linspace(0, 2 * np.pi, 361)[:-1]
    for cap in (0.93, 0.88, 0.86, 0.84, 0.80):
        ulayers.ZONE_CAP = cap
        area, capped_any, capped_quarter, acirc = [], 0, 0, []
        for seed in range(10000, 10300):
            with np.errstate(all="ignore"):
                anat = plexus.anatomy(np.random.default_rng(seed), plexus.parameters(None))
            eye = sl.Eye(seed, dict(anat=anat))
            Rs = eye.zone_smooth(theta); Rw = eye.zone_wobble(theta); re = plexus.avascular_zone_radius(anat, theta)
            area.append(0.5 * float((Rw**2).sum()) * (2 * np.pi / len(theta)))
            at = Rw >= cap * re - 1e-9
            capped_any += bool(at.any()); capped_quarter += bool(at.mean() > 0.25)
            x, y = Rw * np.cos(theta), Rw * np.sin(theta)
            per = np.hypot(np.roll(x, -1) - x, np.roll(y, -1) - y).sum()
            acirc.append(per / (2 * np.sqrt(np.pi * area[-1])))
        out[cap] = dict(area_mean=float(np.mean(area)), area_sd=float(np.std(area)), area_p95=float(np.percentile(area, 95)), eyes_at_cap_somewhere=capped_any / 300, eyes_a_quarter_at_cap=capped_quarter / 300,
                        acircularity_mean=float(np.mean(acirc)))
        print(f"cap {cap}: zone area {out[cap]['area_mean']:.3f} +- {out[cap]['area_sd']:.3f} mm2 (95th pct {out[cap]['area_p95']:.3f}) | eyes with the outline at the cap somewhere {100*out[cap]['eyes_at_cap_somewhere']:.0f} %, on more than a quarter {100*out[cap]['eyes_a_quarter_at_cap']:.0f} % | acircularity of the outline {out[cap]['acircularity_mean']:.3f}")
    json.dump(out, open("x6_zone_caps.json", "w"), indent=1)
