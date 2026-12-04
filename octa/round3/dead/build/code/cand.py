"""Stage "dead": one field built with the mended copy (proto on the path) and measured.

    python cand.py SEED CX CY SIDE OUT.json [--params JSON] [--halo H] [--flow] [--keep PREFIX] [--disc] [--ref-speeds]

Built with ``assemble.make`` and the given changes of parameters. Measured on the saved files: the second judge's
wiring rows (r2wiring.both_sides, ends_and_islands; field proper, and what is saved less a rim of 50 um), and with
``--flow`` the second judge's solve (flow_solve.py, run as it is): red-cell speed per vessel between junctions, by
bed in the field proper, and for the vessels that only a join made live (column ``mended`` 1) and the joins (2):
mean speed, and the share of their length below a tenth of the mean speed of their bed, beside the same share of
the bed around them (the bed's vessels within 0.3 mm of the box of what was made live, itself left out).
"""

from __future__ import annotations

import argparse
import json
import os
import resource
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import numpy as np

import assemble as A

parser = argparse.ArgumentParser()
parser.add_argument("seed", type=int)
parser.add_argument("cx", type=float)
parser.add_argument("cy", type=float)
parser.add_argument("side", type=float)
parser.add_argument("out")
parser.add_argument("--params", default="{}")
parser.add_argument("--halo", type=float, default=None)
parser.add_argument("--flow", action="store_true")
parser.add_argument("--keep", default=None)
parser.add_argument("--disc", action="store_true")
parser.add_argument("--no-judge", action="store_true")
parser.add_argument("--mark-missing-in", default=None, help="JSON of parameters: the pieces of this network that the network built with them lacks are marked, and the solve reports them by themselves")
args = parser.parse_args()
if args.disc:
    from plan import eye_plan

    disc = eye_plan(args.seed)["traits"]["disc"]
    args.cx, args.cy = round(float(disc[0]), 3), round(float(disc[1]), 3)


def tuples(value):
    """JSON has no tuples; the parameters of the prototype do not mind lists, but inf is written as a word."""
    if isinstance(value, dict):
        return {k: tuples(v) for k, v in value.items()}
    if value == "inf":
        return float("inf")
    return value


params = tuples(json.loads(args.params))
tmp = Path(tempfile.mkdtemp(prefix="cand_", dir=os.environ.get("B", ".") + "/work"))
prefix = args.keep or str(tmp / "net")
t0 = time.time()
res = A.make(args.seed, (args.cx, args.cy), args.side, 0.4, prefix=prefix, params=params or None, halo=args.halo)
t_build = time.time() - t0
segments, nodes = res["segments"], res["nodes"]
record: dict = dict(seed=args.seed, centre=[args.cx, args.cy], side=args.side, params=json.loads(args.params), halo=float(res["out"]["halo"]),
                    seconds_build=round(t_build, 1), peak_mb_after_build=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 1),
                    segments=int(len(segments)), wiring=res["meta"]["growth"]["wiring"])
xa, ya = nodes["x"].to_numpy()[segments["a"].to_numpy()], nodes["y"].to_numpy()[segments["a"].to_numpy()]
xb, yb = nodes["x"].to_numpy()[segments["b"].to_numpy()], nodes["y"].to_numpy()[segments["b"].to_numpy()]
za, zb = nodes["depth"].to_numpy()[segments["a"].to_numpy()], nodes["depth"].to_numpy()[segments["b"].to_numpy()]
len3 = np.sqrt((xa - xb) ** 2 + (ya - yb) ** 2 + (za - zb) ** 2)
mx, my = 0.5 * (xa + xb), 0.5 * (ya + yb)
half = args.side / 2
in_field = (np.abs(mx - args.cx) <= half) & (np.abs(my - args.cy) <= half)
bed, role = segments["bed"].to_numpy(), segments["role"].to_numpy()
mended = segments["mended"].to_numpy() if "mended" in segments else np.zeros(len(segments), np.int8)
if args.mark_missing_in:
    # (11:17) which pieces of this network are gone in the network built with other parameters: by the places of their two ends, to 10 nm
    other = A.make(args.seed, (args.cx, args.cy), args.side, 0.4, prefix=None, params=tuples(json.loads(args.mark_missing_in)), halo=args.halo)

    def keys(nodes_, segs_):
        x_, y_ = nodes_["x"].to_numpy(), nodes_["y"].to_numpy()
        a_, b_ = segs_["a"].to_numpy(), segs_["b"].to_numpy()
        k1 = np.floor(np.column_stack([x_[a_], y_[a_], x_[b_], y_[b_]]) * 1e5 + 0.5).astype(np.int64)
        k2 = k1[:, [2, 3, 0, 1]]
        first = (k1[:, 0] < k2[:, 0]) | ((k1[:, 0] == k2[:, 0]) & (k1[:, 1] <= k2[:, 1]))
        return np.where(first[:, None], k1, k2)

    have = set(map(tuple, keys(other["nodes"], other["segments"]).tolist()))
    missing = np.fromiter((tuple(r) not in have for r in keys(nodes, segments).tolist()), bool, len(segments))
    mended = np.where(missing & (role != 0) & (bed != 0), 1, 0).astype(np.int8)
    record["marked"] = dict(what="pieces of this network, not drawn and not of bed 0, that the network built with the other parameters does not have", other_params=json.loads(args.mark_missing_in),
                            pieces=int(mended.sum()), mm_in_the_field_proper_by_bed={str(k): round(float(len3[(mended == 1) & (bed == k) & in_field].sum()), 3) for k in range(1, 5)})
    del other
record["length_mm_in_what_is_saved"] = {str(k): round(float(len3[(bed == k) & (role != 0)].sum()), 3) for k in range(5)}
record["length_mm_in_the_field_proper"] = {str(k): round(float(len3[(bed == k) & (role != 0) & in_field].sum()), 3) for k in range(5)}
record["mended_in_the_files"] = dict(made_live_pieces=int((mended == 1).sum()), made_live_mm=round(float(len3[mended == 1].sum()), 3), made_live_mm_field=round(float(len3[(mended == 1) & in_field].sum()), 3),
                                     made_live_by_bed_mm={str(k): round(float(len3[(mended == 1) & (bed == k)].sum()), 3) for k in range(5) if ((mended == 1) & (bed == k)).any()},
                                     join_pieces=int((mended == 2).sum()), join_mm=round(float(len3[mended == 2].sum()), 3), joins_by_bed_mm={str(k): round(float(len3[(mended == 2) & (bed == k)].sum()), 3) for k in range(5) if ((mended == 2) & (bed == k)).any()})
del res
sys.path.insert(0, os.environ["JB"])
import netlib as nl
import r2graph as rg
import r2wiring as rw
import wiring as wr

if not args.no_judge:
    t = time.time()
    jn = nl.load("dead", "x", prefix)
    st = rg.strand_table(jn, wr.read(jn))
    record["judge"] = dict(both_sides=rw.both_sides(jn, st), ends_and_islands=rw.ends_and_islands(jn))
    field0 = dict(jn.meta["field"])
    jn.meta["field"] = {**field0, "side": float(field0["side"]) + 2 * (float(field0["margin"]) - 0.05), "margin": 0.05}
    st50 = rg.strand_table(jn, wr.read(jn))
    record["judge"]["both_sides_saved_less_50um"] = {k: v for k, v in rw.both_sides(jn, st50).items() if k in ("on_no_way_from_an_artery_to_a_vein", "their_length_mm", "by_bed_mm", "examples_xy_mm_bed_um")}
    jn.meta["field"] = field0
    record["judge"]["seconds"] = round(time.time() - t, 1)
if args.flow:
    t = time.time()
    flow_json, flow_npz = str(tmp / "flow.json"), str(tmp / "flow.npz")
    env = dict(os.environ)
    env["PYTHONPATH"] = os.pathsep.join([os.environ["ENGINE"], os.environ["KIT"], os.environ["JB"]])
    done = subprocess.run([sys.executable, os.path.join(os.environ["JB"], "flow_solve.py"), "dead", "x", prefix, flow_json, "--eye-cache", os.path.join(os.environ["B"], "cache"), "--save-flow", flow_npz],
                          env=env, capture_output=True, text=True)
    if done.returncode != 0:
        record["flow"] = dict(error=done.stderr[-2000:])
    else:
        solved = json.loads(Path(flow_json).read_text())
        case_a = next(v for k, v in solved["cases"].items() if k.startswith("A"))
        jn = nl.load("dead", "x", prefix)
        st = rg.strand_table(jn, wr.read(jn))
        f = np.load(flow_npz)
        q = np.full(jn.n_segments, np.nan)
        q[f["segment"]] = f["flow"]
        seg = np.flatnonzero(~jn.tree)
        row = st.row_of_segment[seg]
        count = len(st.ids)
        radius = jn.radius[seg]
        ok = np.isfinite(q[seg])
        v_rbc = np.abs(np.nan_to_num(q[seg])) / (np.pi * np.maximum(radius - 0.0009, 0.25 * radius) ** 2)
        w = np.where(ok, jn.length3[seg], 0.0)
        s_len = np.bincount(row, w, count)
        s_v = np.bincount(row, v_rbc * w, count) / np.maximum(s_len, 1e-12)
        s_solved = s_len >= 0.999 * st.len3
        s_mended = np.bincount(row, (mended[seg] == 1) * jn.length3[seg], count) > 0.5 * st.len3
        s_join = np.bincount(row, (mended[seg] == 2) * jn.length3[seg], count) > 0.5 * st.len3
        cxy = jn.centre
        s_field = (np.abs(st.x - cxy[0]) <= half) & (np.abs(st.y - cxy[1]) <= half)
        cap = (st.lumen_um < 10.0) & st.whole
        flow_rec: dict = dict(seconds=round(time.time() - t, 1), not_solved=case_a["not_solved"],
                              ring_three_beds_below_a_tenth=case_a["capillaries"]["ring 0.5 to 1.4 mm"].get("three beds of the inner retina", {}).get("share_of_length_below_a_tenth_of_the_mean_speed"))
        beds = {}
        for bed_no, name in ((1, "superficial"), (2, "intermediate"), (3, "deep")):
            sel = cap & s_solved & s_field & (st.bed == bed_no)
            if sel.sum() < 20:
                continue
            mean = float(np.average(s_v[sel], weights=st.len3[sel]))
            beds[name] = dict(vessels=int(sel.sum()), mean_speed_mm_s=round(mean, 4), share_of_length_below_a_tenth_of_the_mean=round(float(st.len3[sel][s_v[sel] < 0.1 * mean].sum() / st.len3[sel].sum()), 4),
                              share_of_length_at_rest_below_a_thousandth=round(float(st.len3[sel][s_v[sel] < 1e-3 * mean].sum() / st.len3[sel].sum()), 5))
            for label, pick in (("made_live", s_mended), ("joins", s_join)):
                m_ = pick & (st.bed == bed_no if label == "made_live" else np.ones(count, bool))
                if args.mark_missing_in:
                    m_ = m_ & s_field & cap
                if label == "joins" and bed_no != 1:
                    continue
                if not m_.any():
                    continue
                L = st.len3[m_]
                entry = dict(vessels=int(m_.sum()), mm=round(float(L.sum()), 3), not_solved_mm=round(float(L[~s_solved[m_]].sum()), 3),
                             mean_speed_mm_s=round(float(np.average(s_v[m_], weights=L)), 4), median_speed_mm_s=round(float(np.median(s_v[m_])), 4),
                             share_of_length_below_a_tenth_of_the_bed_mean=round(float(L[s_v[m_] < 0.1 * mean].sum() / L.sum()), 4),
                             share_of_length_below_a_hundredth=round(float(L[s_v[m_] < 0.01 * mean].sum() / L.sum()), 4))
                if label == "made_live":
                    x0, x1, y0, y1 = st.x[m_].min() - 0.3, st.x[m_].max() + 0.3, st.y[m_].min() - 0.3, st.y[m_].max() + 0.3
                    around = cap & s_solved & (st.bed == bed_no) & ~s_mended & (st.x >= x0) & (st.x <= x1) & (st.y >= y0) & (st.y <= y1)
                    if around.sum() >= 10:
                        mean_a = float(np.average(s_v[around], weights=st.len3[around]))
                        entry["the_bed_around_it"] = dict(vessels=int(around.sum()), mean_speed_mm_s=round(mean_a, 4),
                                                          share_of_length_below_a_tenth_of_the_bed_mean=round(float(st.len3[around][s_v[around] < 0.1 * mean].sum() / st.len3[around].sum()), 4))
                beds[name][label] = entry
        flow_rec["field_proper"] = beds
        # every group of made-live vessels by itself (a group: made-live vessels whose boxes touch): for the cases of the report
        record["flow"] = flow_rec
record["peak_mb"] = round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 1)
record["seconds_all"] = round(time.time() - t0, 1)
Path(args.out).parent.mkdir(parents=True, exist_ok=True)
Path(args.out).write_text(json.dumps(record, indent=1, default=float) + "\n")
if not args.keep:
    for f_ in tmp.iterdir():
        f_.unlink()
    tmp.rmdir()
else:
    for f_ in tmp.iterdir():
        f_.unlink()
    tmp.rmdir()
w = record["wiring"]
j = record.get("judge", {}).get("both_sides", {})
print(f"eye {args.seed} {args.side:g} mm about ({args.cx:g}, {args.cy:g}) {args.params}: build {record['seconds_build']} s, {record['peak_mb']} MB; left saved {w.get('left_standing_on_no_way_in_what_is_saved')}; joins {w.get('joins')}; made live {w.get('made_live_by_a_join')}; "
      f"wide taken saved {w.get('taken_out_of_what_is_saved_on_a_branch_wider_than_the_reach')}; judge field: {j.get('on_no_way_from_an_artery_to_a_vein')} vessels {round(j.get('their_length_mm', 0), 3)} mm; check {w.get('what_is_saved_decided_otherwise_with_a_box_smaller_by_mm')}")
if "flow" in record:
    print("  flow:", json.dumps(record["flow"])[:1500])
