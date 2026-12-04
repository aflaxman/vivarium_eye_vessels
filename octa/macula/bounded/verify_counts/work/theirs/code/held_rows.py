"""The rows of the node table that ARE the photographed channels: do they keep place and lumen?

    py.sh code/held_rows.py     -> work/held_rows.json, tables/dev_c_held_rows.md, tables/judge_c_held_rows.md

A row of a tissue site whose channel carries 0.485 mm2 or more in the STATE of the unchanged eye, within 2.4 mm
of the fovea, both systems. For each variant: how many of these rows the variant's table still has (a row is
lost when the channel falls below 0.07 mm2); of those it has: lumen equal to within 1e-9, off by more than
1 %, 5 %, 10 %, the largest change; moved by more than 1 um, 10 um, the largest move.

The lumen of a row is the geometry's function of the flow THE NODE TABLE gives the row. In every eye, the
unchanged one included, about one site row in twenty carries another flow in the node table than its site has
in the state: the geometry lets a side branch leave its trunk a little beside the site of the plexus where it
forks, so the pieces of trunk between carry more or less by the flow of that branch. So a held channel whose
flow in the state is what it was can have a row whose lumen is not, when a thin branch beside it leaves
elsewhere. This table counts that.
"""
import gzip
import json
import pickle

import numpy as np

from common import DEV, HERE, JUDGE, LABEL, WORK

PHOTO, REACH = 0.485, 2.4
NAMES = ["S", "S0", "Bm", "B0", "Bs"]


def table(seed: int, name: str):
    with gzip.open(WORK / "nodes" / f"{seed}__{name}.pkl.gz", "rb") as handle:
        return pickle.load(handle)


def by_site(nodes):
    t = nodes[nodes["site"] >= 0][["vtype", "site", "x", "y", "radius", "flow"]]
    return t.set_index(["vtype", "site"])


def one(seed: int) -> dict:
    static = np.load(WORK / "eyes" / f"{seed}__static.npz")
    u_state = np.load(WORK / "eyes" / f"{seed}__U.npz")
    r_site = np.hypot(*static["pts"].T)
    tu = by_site(table(seed, "U"))
    kind = tu.index.get_level_values(0).to_numpy()
    site = tu.index.get_level_values(1).to_numpy()
    state_flow = np.where(kind == 1, u_state["flow_a"][site], u_state["flow_v"][site])
    held = (state_flow >= PHOTO) & (r_site[site] < REACH)
    hu = tu[held]
    out = {"U": dict(held_rows=int(held.sum()), held_rows_with_another_flow_in_the_table_than_in_the_state=int((hu["flow"].to_numpy() != state_flow[held]).sum()),
                     all_site_rows=int(len(tu)), all_site_rows_with_another_flow=int((tu["flow"].to_numpy() != state_flow).sum()))}  # fmt: skip
    for name in NAMES:
        path = WORK / "nodes" / f"{seed}__{name}.pkl.gz"
        if not path.exists():
            continue
        tv = by_site(table(seed, name))
        common = hu.index.intersection(tv.index)
        a, b = hu.loc[common], tv.loc[common]
        lumen = np.abs(b["radius"].to_numpy() / a["radius"].to_numpy() - 1.0)
        shift = np.hypot(b["x"].to_numpy() - a["x"].to_numpy(), b["y"].to_numpy() - a["y"].to_numpy())
        out[name] = dict(
            held_rows=int(len(hu)), still_rows=int(len(common)), lost=int(len(hu) - len(common)),
            lumen_within_1e9=int((lumen <= 1e-9).sum()), lumen_off_1pct=int((lumen > 0.01).sum()), lumen_off_5pct=int((lumen > 0.05).sum()),
            lumen_off_10pct=int((lumen > 0.10).sum()), largest_lumen_change=float(lumen.max()) if len(lumen) else 0.0,
            moved_1um=int((shift > 0.001).sum()), moved_10um=int((shift > 0.010).sum()), largest_move_um=float(shift.max() * 1000) if len(shift) else 0.0,
        )  # fmt: skip
    return out


result = {}
for which, seeds in (("dev", DEV), ("judge", JUDGE)):
    result[which] = {str(s): one(s) for s in seeds if (WORK / "nodes" / f"{s}__U.pkl.gz").exists()}
    lines = [
        "**The rows of the node table that are the photographed channels** (rows of sites whose channel carries 0.485 mm2 or more in the state of the unchanged eye, within 2.4 mm; all eyes pooled; the worst eye in brackets)",
        "",
        "| | rows in U | no row in the variant | lumen as in U (to 1e-9) | lumen off by over 1 % | over 5 % | over 10 % | largest lumen change | moved over 1 um | over 10 um | largest move (um) |",
        "|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    eyes = result[which]
    for name in NAMES:
        rows = [(s, e[name]) for s, e in eyes.items() if name in e]
        if not rows:
            continue
        total = lambda key: sum(e[key] for _, e in rows)  # noqa: E731
        worst = lambda key: max(rows, key=lambda r: r[1][key])  # noqa: E731
        n = total("still_rows")
        lines.append(
            f"| {LABEL.get(name, name).split(' ')[0]} | {total('held_rows')} | {total('lost')} ({100 * total('lost') / total('held_rows'):.1f} %; worst {worst('lost')[1]['lost']} in eye {worst('lost')[0]}) | "
            f"{total('lumen_within_1e9')} ({100 * total('lumen_within_1e9') / n:.1f} %) | {total('lumen_off_1pct')} ({100 * total('lumen_off_1pct') / n:.1f} %) | {total('lumen_off_5pct')} ({100 * total('lumen_off_5pct') / n:.1f} %) | "
            f"{total('lumen_off_10pct')} ({100 * total('lumen_off_10pct') / n:.1f} %; worst {worst('lumen_off_10pct')[1]['lumen_off_10pct']} in eye {worst('lumen_off_10pct')[0]}) | "
            f"{100 * worst('largest_lumen_change')[1]['largest_lumen_change']:.0f} % (eye {worst('largest_lumen_change')[0]}) | {total('moved_1um')} ({100 * total('moved_1um') / n:.1f} %) | {total('moved_10um')} ({100 * total('moved_10um') / n:.1f} %) | "
            f"{worst('largest_move_um')[1]['largest_move_um']:.0f} (eye {worst('largest_move_um')[0]}) |"
        )
    u_rows = sum(e["U"]["all_site_rows"] for e in eyes.values())
    u_off = sum(e["U"]["all_site_rows_with_another_flow"] for e in eyes.values())
    h_rows = sum(e["U"]["held_rows"] for e in eyes.values())
    h_off = sum(e["U"]["held_rows_with_another_flow_in_the_table_than_in_the_state"] for e in eyes.values())
    lines += ["", f"In the unchanged eyes themselves {u_off} of {u_rows} site rows ({100 * u_off / u_rows:.1f} %) carry another flow in the node table than the site has in the state, and {h_off} of these {h_rows} photographed rows ({100 * h_off / h_rows:.1f} %)."]
    (HERE / "tables" / f"{which}_c_held_rows.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
(WORK / "held_rows.json").write_text(json.dumps(result, indent=1))
