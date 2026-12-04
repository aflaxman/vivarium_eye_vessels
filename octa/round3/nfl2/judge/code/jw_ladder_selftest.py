"""Self-test of jw_ladder.measure on beds drawn by hand: a perfect ladder, a ladder bent as a whole, and a tangle."""
import numpy as np
import jw_ladder as LD

LD.B.fibre_axis = lambda x, y, disc: (np.ones_like(np.asarray(x, float)), np.zeros_like(np.asarray(x, float)))  # for the test the fibre axis is the x axis

def bed(lines):
    xs, ys, a, b = [], [], [], []
    for pts in lines:
        k = len(xs)
        xs += [p[0] for p in pts]; ys += [p[1] for p in pts]
        a += list(range(k, k + len(pts) - 1)); b += list(range(k + 1, k + len(pts)))
    m = len(a)
    return dict(x=np.array(xs), y=np.array(ys), z=np.zeros(len(xs)), a=np.array(a), b=np.array(b), radius=np.full(m, 0.003), kind=np.full(m, 3), bed=np.zeros(m, int), role=np.full(m, 9),
                meta={"field": {"centre": [0.0, 0.0], "side": 1.0, "margin": 0.2}, "anat": {"disc": [1000.0, 0.0]}})  # the disc far away: the fibre axis is the x axis

t = np.arange(-0.5, 0.5001, 0.01)
ladder = [[(x, y0) for x in t] for y0 in np.arange(-0.42, 0.43, 0.035)]
r = LD.measure(bed(ladder))["field proper"]
assert r["share_of_length_within_10_deg_of_the_fibre_axis"] > 0.999 and r["angle_between_neighbours_deg"]["median"] < 0.01, r
assert abs(r["distance_across_to_the_neighbour_um"]["median"] - 35) < 0.5 and r["distance_across_to_the_neighbour_um"]["sd_over_mean"] < 0.01, r
assert r["turn_over_50_um_deg"]["median"] < 0.01
# the same ladder bent as a whole (every line moved by one wave): far from the axis, neighbours still parallel at an even pitch
bent = [[(x, y0 + 0.015 * np.sin(2 * np.pi * x / 0.25)) for x in t] for y0 in np.arange(-0.42, 0.43, 0.035)]
r2 = LD.measure(bed(bent))["field proper"]
assert r2["share_of_length_within_10_deg_of_the_fibre_axis"] < 0.5, r2
assert r2["angle_between_neighbours_deg"]["median"] < 3.0 and r2["angle_between_neighbours_deg"]["share_below_5"] > 0.8, r2
assert r2["distance_across_to_the_neighbour_um"]["sd_over_mean"] < 0.25, r2
assert r2["turn_over_50_um_deg"]["median"] > 5, r2
# a tangle: every line with its own wave
rng = np.random.default_rng(3)
tangle = [[(x, y0 + 0.03 * np.sin(2 * np.pi * x / w + ph)) for x in t] for y0, w, ph in zip(np.arange(-0.42, 0.43, 0.035), rng.uniform(0.12, 0.3, 30), rng.uniform(0, 6.28, 30))]
r3 = LD.measure(bed(tangle))["field proper"]
assert r3["angle_between_neighbours_deg"]["median"] > 8 and r3["distance_across_to_the_neighbour_um"]["sd_over_mean"] > 0.3, r3
# rungs at right angles on the perfect ladder
rungs = ladder + [[(x0, y0 + 0.005 * i) for i in range(8)] for x0 in (-0.3, 0.0, 0.3) for y0 in np.arange(-0.42, 0.39, 0.035)]
r4 = LD.measure(bed(rungs))["field proper"]
assert r4["rungs"]["pieces"] > 0 and r4["rungs"]["angle_to_the_capillary_beside_deg_median"] > 89, r4["rungs"]
print("jw_ladder self-test passed | ladder", round(r["angle_between_neighbours_deg"]["median"], 3), round(r["distance_across_to_the_neighbour_um"]["sd_over_mean"], 3),
      "| bent", round(r2["share_of_length_within_10_deg_of_the_fibre_axis"], 3), round(r2["angle_between_neighbours_deg"]["median"], 3), round(r2["distance_across_to_the_neighbour_um"]["sd_over_mean"], 3), round(r2["turn_over_50_um_deg"]["median"], 2),
      "| tangle", round(r3["angle_between_neighbours_deg"]["median"], 2), round(r3["distance_across_to_the_neighbour_um"]["sd_over_mean"], 3))
