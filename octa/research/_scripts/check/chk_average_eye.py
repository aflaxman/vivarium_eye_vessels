"""The six eyes of the report against 24 further eyes (seeds 3001 to 3024) and against the
fourteen cached eyes: headline numbers of the four fields."""
import json
import numpy as np

more = json.load(open("out/more_eyes.json"))
seeds = sorted(more)
M = {s: json.load(open(f"out/eye_{s}.json")) for s in range(2001, 2015)}
SIX = list(range(2001, 2007))
print(len(seeds), "further eyes")


def six(field, key):
    lookup = {
        "terminals_artery": ("fields", field, "terminals_artery"),
        "terminals_vein": ("fields", field, "terminals_vein"),
        "terminals_per_mm2": ("fields", field, "terminals_per_mm2"),
        "artery_terminal_to_vein_terminal_um_median": ("fields", field, "artery_terminal_to_other_terminal_um", "median"),
        "tissue_median": ("fields", field, "distance_um", "tissue", "any", "median"),
        "tissue_p90": ("fields", field, "distance_um", "tissue", "any", "p90"),
        "tissue_p99": ("fields", field, "distance_um", "tissue", "any", "p99"),
        "tissue_max": ("fields", field, "distance_um", "tissue", "any", "max"),
        "share_gt50": ("fields", field, "distance_um", "tissue", "share_farther_than_um", "50"),
        "share_gt100": ("fields", field, "distance_um", "tissue", "share_farther_than_um", "100"),
        "length_all": ("fields", field, "length_mm_per_mm2", "total", "all"),
        "length_lt15": ("fields", field, "length_mm_per_mm2", "as_drawn", "lt15", "all"),
        "length_15to30": ("fields", field, "length_mm_per_mm2", "as_drawn", "15to30", "all"),
        "length_30to60": ("fields", field, "length_mm_per_mm2", "as_drawn", "30to60", "all"),
        "length_gt60": ("fields", field, "length_mm_per_mm2", "as_drawn", "gt60", "all"),
        "sites_per_mm2_outside_faz": ("state", "fields", field, "sites_per_mm2_outside_faz"),
    }
    out = []
    for s in SIX:
        d = M[s]
        for k in lookup[key]:
            d = d[k]
        out.append(d)
    return np.array(out, float)


rows = []
for field in ("fovea_3mm", "fovea_6mm", "disc_4p5mm", "temporal_superior_3mm"):
    for key in more[seeds[0]][field]:
        v = np.array([more[s][field][key] for s in seeds], float)
        a = six(field, key)
        scale = 100.0 if key.startswith("share") else 1.0
        se = np.hypot(v.std(ddof=1) / np.sqrt(len(v)), a.std(ddof=1) / np.sqrt(len(a)))
        rows.append((field, key, a.mean() * scale, v.mean() * scale, v.std(ddof=1) * scale, v.min() * scale, v.max() * scale, (a.mean() - v.mean()) / se if se > 0 else 0.0, 100 * (a.mean() / v.mean() - 1) if v.mean() else 0.0))
for r in rows:
    print(f"{r[0]:22s} {r[1]:44s} six {r[2]:8.2f} | 24 eyes {r[3]:8.2f} +/- {r[4]:6.2f} ({r[5]:.2f} to {r[6]:.2f}) | six - 24: {r[8]:+5.1f} %  t = {r[7]:+.1f}")
for key in ("nodes", "length_mm", "thinnest_um", "sites", "steps", "fovea_to_nearest_um", "faz_area_mm2", "shared_edges_left"):
    v = np.array([more[s][key] for s in seeds], float)
    print(f"{key}: {v.mean():.3f} +/- {v.std(ddof=1):.3f} ({v.min():.3f} to {v.max():.3f})")
for trait in ("caliber", "faz_radius", "h_macula", "vein_to_artery"):
    v = np.array([more[s]["eye"][trait] for s in seeds], float)
    print(f"trait {trait}: {v.mean():.4f} +/- {v.std(ddof=1):.4f} ({v.min():.4f} to {v.max():.4f})")
json.dump([dict(field=r[0], quantity=r[1], six=r[2], further_mean=r[3], further_sd=r[4], further_min=r[5], further_max=r[6], t=r[7], percent=r[8]) for r in rows], open("out/average_eye_table.json", "w"), indent=1)
