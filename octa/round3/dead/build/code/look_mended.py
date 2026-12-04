"""What the mend did in a saved network, and (with --flow) how blood runs in it by the second judge's solve.
    python look_mended.py PREFIX OUT.png [--flow] [--box x0 y0 x1 y1]
Prints every join (from where to where, kind, bed, role, length) and every group of made-live vessels (pieces of
`mended` 1 that hang together): length, the speed of red cells by length (mean, quartiles), the share at rest."""
import argparse, json, os, subprocess, sys, tempfile
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
ap = argparse.ArgumentParser(); ap.add_argument("prefix"); ap.add_argument("png"); ap.add_argument("--flow", action="store_true"); ap.add_argument("--box", type=float, nargs=4, default=None); ap.add_argument("--pad", type=float, default=0.25); ap.add_argument("--json", default=None)
args = ap.parse_args()
nodes = pd.read_parquet(f"{args.prefix}_nodes.parquet"); seg = pd.read_parquet(f"{args.prefix}_segments.parquet"); meta = json.loads(Path(f"{args.prefix}.json").read_text())
x, y, z = nodes["x"].to_numpy(), nodes["y"].to_numpy(), nodes["depth"].to_numpy()
a, b = seg["a"].to_numpy(), seg["b"].to_numpy()
bed, role, kind, mended, radius = (seg[c].to_numpy() for c in ("bed", "role", "kind", "mended", "radius"))
len3 = np.sqrt((x[a]-x[b])**2 + (y[a]-y[b])**2 + (z[a]-z[b])**2)
speed = np.full(len(seg), np.nan)
if args.flow:
    tmp = tempfile.mkdtemp(prefix="look_", dir=os.environ["B"] + "/work")
    env = dict(os.environ); env["PYTHONPATH"] = os.pathsep.join([os.environ["ENGINE"], os.environ["KIT"], os.environ["JB"]])
    done = subprocess.run([sys.executable, os.path.join(os.environ["JB"], "flow_solve.py"), "dead", "x", args.prefix, tmp + "/f.json", "--eye-cache", os.environ["B"] + "/cache", "--save-flow", tmp + "/f.npz"], env=env, capture_output=True, text=True)
    if done.returncode: print(done.stderr[-1500:]); sys.exit(1)
    f = np.load(tmp + "/f.npz"); q = np.full(len(seg), np.nan); q[f["segment"]] = f["flow"]
    speed = np.abs(q) / (np.pi * np.maximum(radius - 0.0009, 0.25 * radius) ** 2)
    for name in os.listdir(tmp): os.unlink(os.path.join(tmp, name))
    os.rmdir(tmp)
ROLE = meta["roles"]
j = np.flatnonzero(mended == 2)
# joins: the pieces of one join hang together
if len(j):
    n = len(x); _, lab = connected_components(coo_matrix((np.ones(len(j)), (a[j], b[j])), shape=(n, n)), directed=False)
    for g in np.unique(lab[a[j]]):
        k = j[lab[a[j]] == g]
        ends = np.unique(np.r_[a[k], b[k]]); deg = np.bincount(np.r_[a[k], b[k]], minlength=n)[ends]; e = ends[deg == 1]
        print(f"join: {len(k)} pieces, {1e3*len3[k].sum():.0f} um, kind {int(kind[k[0]])}, bed {int(bed[k[0]])}, role '{ROLE[int(role[k[0]])]}', lumen {2e3*radius[k[0]]:.1f} um, ends " + " -> ".join(f"({x[i]:.4f}, {y[i]:.4f}, depth {1e3*z[i]:.0f} um)" for i in e) + (f", red cells {np.nanmean(speed[k]):.2f} mm/s" if args.flow else ""))
m1 = np.flatnonzero(mended == 1)
groups = []
if len(m1):
    n = len(x); k_all = np.flatnonzero(mended >= 1)
    _, lab = connected_components(coo_matrix((np.ones(len(k_all)), (a[k_all], b[k_all])), shape=(n, n)), directed=False)
    for g in np.unique(lab[a[m1]]):
        k = m1[lab[a[m1]] == g]
        bx = (min(x[a[k]].min(), x[b[k]].min()), min(y[a[k]].min(), y[b[k]].min()), max(x[a[k]].max(), x[b[k]].max()), max(y[a[k]].max(), y[b[k]].max()))
        row = dict(pieces=int(len(k)), mm=round(float(len3[k].sum()), 3), box=[round(float(v), 3) for v in bx], by_bed={int(v): round(float(len3[k][bed[k] == v].sum()), 3) for v in np.unique(bed[k])})
        if args.flow:
            v_, w_ = speed[k], len3[k]; o = np.argsort(v_); cw = np.cumsum(w_[o]) / w_.sum()
            row.update(mean_speed=round(float(np.average(v_, weights=w_)), 3), quartiles=[round(float(v_[o][np.searchsorted(cw, s)]), 4) for s in (0.25, 0.5, 0.75)], share_at_zero=round(float(w_[v_ < 1e-6].sum() / w_.sum()), 3), share_below_0p2=round(float(w_[v_ < 0.2].sum() / w_.sum()), 3), share_above_6=round(float(w_[v_ > 6].sum() / w_.sum()), 3))
        if args.flow:  # the other vessels in the box of the group, by bed: what the beds around and below it do
            mxs, mys = 0.5 * (x[a] + x[b]), 0.5 * (y[a] + y[b])
            inbox = (mxs >= bx[0]) & (mxs <= bx[2]) & (mys >= bx[1]) & (mys <= bx[3]) & (mended == 0) & (role != 0) & np.isfinite(speed)
            near = (mxs >= bx[0] - 0.3) & (mxs <= bx[2] + 0.3) & (mys >= bx[1] - 0.3) & (mys <= bx[3] + 0.3) & (mended == 0) & (role != 0) & np.isfinite(speed)
            field_mean = {v: float(np.average(speed[(bed == v) & (role != 0) & np.isfinite(speed)], weights=len3[(bed == v) & (role != 0) & np.isfinite(speed)])) for v in (1, 2, 3)}
            row["mean_speed_of_the_bed_in_what_is_saved"] = {v: round(field_mean[v], 3) for v in (1, 2, 3)}
            row["share_of_it_below_a_tenth_of_its_bed"] = round(float(w_[v_ < 0.1 * field_mean[int(max(row["by_bed"], key=row["by_bed"].get))]].sum() / w_.sum()), 3)
            for label, m_ in (("other_vessels_in_its_box", inbox), ("other_vessels_within_0.3_mm_of_its_box", near)):
                row[label] = {int(v): dict(mm=round(float(len3[m_ & (bed == v)].sum()), 2), mean_speed=round(float(np.average(speed[m_ & (bed == v)], weights=len3[m_ & (bed == v)])), 3),
                                           share_below_a_tenth_of_the_bed=round(float(len3[m_ & (bed == v) & (speed < 0.1 * field_mean[v])].sum() / len3[m_ & (bed == v)].sum()), 3))
                              for v in (1, 2, 3) if (m_ & (bed == v)).sum() > 5}
        groups.append(row); print("made live:", row)
if args.json: Path(args.json).write_text(json.dumps(groups, indent=1) + "\n")
box = args.box or ((min(g["box"][0] for g in groups) - args.pad, min(g["box"][1] for g in groups) - args.pad, max(g["box"][2] for g in groups) + args.pad, max(g["box"][3] for g in groups) + args.pad) if groups else None)
if box:
    mx, my = 0.5 * (x[a] + x[b]), 0.5 * (y[a] + y[b]); w = (mx >= box[0]) & (mx <= box[2]) & (my >= box[1]) & (my <= box[3])
    fig, ax = plt.subplots(figsize=(11, 11 * (box[3] - box[1]) / (box[2] - box[0]) + 0.5), dpi=110)
    def lines(mask, **kw):
        k = np.flatnonzero(mask & w)
        if len(k): return ax.add_collection(LineCollection(np.stack([np.column_stack([x[a[k]], y[a[k]]]), np.column_stack([x[b[k]], y[b[k]]])], axis=1), **kw))
    for bed_no, col in ((3, "#7570b3"), (2, "#1b9e77"), (1, "#d95f02"), (4, "#e7298a")):
        lines((role != 0) & (bed == bed_no) & (mended == 0), colors=col, linewidths=0.5, alpha=0.4, zorder=2)
    k = np.flatnonzero((role == 0) & w)
    ax.add_collection(LineCollection(np.stack([np.column_stack([x[a[k]], y[a[k]]]), np.column_stack([x[b[k]], y[b[k]]])], axis=1), colors=np.where(kind[k] == 1, "#b2182b", "#2166ac"), linewidths=np.clip(2e3 * radius[k] / 6, 1.0, 9), zorder=3, alpha=0.8))
    k = np.flatnonzero((mended == 1) & w)
    if len(k):
        if args.flow:
            lc = LineCollection(np.stack([np.column_stack([x[a[k]], y[a[k]]]), np.column_stack([x[b[k]], y[b[k]]])], axis=1), array=np.log10(np.maximum(speed[k], 1e-3)), cmap="viridis", linewidths=2.2, zorder=5, clim=(-2, 1))
            ax.add_collection(lc); fig.colorbar(lc, ax=ax, shrink=0.6, label="log10 red-cell speed (mm/s) in what was made live")
        else:
            lines(mended == 1, colors="k", linewidths=1.8, zorder=5)
    lines(mended == 2, colors="magenta", linewidths=3.0, zorder=6)
    ax.set_xlim(box[0], box[2]); ax.set_ylim(box[1], box[3]); ax.set_aspect("equal")
    ax.set_title(f"eye {meta['seed']}, field {meta['field']['side']:g} mm about {tuple(meta['field']['centre'])}: what the mend made live (thick), its joins (magenta); red artery, blue vein; pale: the beds as they were", fontsize=8)
    fig.savefig(args.png, bbox_inches="tight"); plt.close(fig); print("drawing", args.png)
