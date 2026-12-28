"""numbers_of_documents.py: every number of a built field with side trees that a document gives, measured on the tree that
PYTHONPATH names, beside the number that stands there; with --write it is put in its place.

    run.sh wt numbers_of_documents.py                 measure what is not kept yet, print every place
    run.sh wt numbers_of_documents.py --write         and write them into the documents
    run.sh wt numbers_of_documents.py --only drawn    one step or some (names with a comma between), nothing of the others
    run.sh wt numbers_of_documents.py --again         measure anew what is kept
    run.sh wt numbers_of_documents.py --places        no measurement: only where the numbers stand

Every step is a process of its own, so that its seconds and megabytes are those of what it says. What a step gives is kept in
/dev/shm/larger_f/numbers (or --keep FOLDER) with the digest of the code and of the parameters, and is measured again when they
are others. The steps, with what they take on four cores that other jobs share:

    drawn        the plans of eleven eyes: how far vessels are moved, by the eddies the
                 edges of the avascular zone and of the nerve head, what comes to cross        1.5 min
    field_...    one field of the table of 12.15 each, from the growth state on                1 to 2.5 min each, ten of them
    plain        the field of 3 mm of eye 12 without side trees                                0.5 min
    asked        what is asked of the beds of eye 12 in a ring, and what they hold             1.5 min
    blood        the small field with its blood solved, with side trees and without            2 min
    rows_12, rows_2001   rows of the capillary report on the field of 3 mm, with and without   4 min each
    dataset      octa_dataset OUT --eyes 12                                                    2 min

Only the seeds 11, 12, 2001 to 2008 and 6001 are grown. The numbers that stand in section 13 of docs/model.md and in section 7
of docs/validation.md for scenes, pictures and labels of such fields are of an earlier state and are not among these.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import string
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import vivarium_eye_vessels.retina as retina

HERE = Path(__file__).resolve()
ROOT = Path(retina.__file__).resolve().parents[3]
MODEL, README = ROOT / "docs/model.md", ROOT / "README.rst"
WIDTH = 98  # columns of the documents

EYES = (6001, 11, 12, *range(2001, 2009))

# ---------------------------------------------------------------------------------------------------------------------
# what is measured
# ---------------------------------------------------------------------------------------------------------------------

FIELDS = {
    "field_11": ("eye 11, 3 mm at the fovea", 11, 0.0, 0.0, 3.0),
    "field_12": ("eye 12, 3 mm at the fovea", 12, 0.0, 0.0, 3.0),
    "field_2001": ("eye 2001, 3 mm at the fovea", 2001, 0.0, 0.0, 3.0),
    "field_2006": ("eye 2006, 3 mm at the fovea", 2006, 0.0, 0.0, 3.0),
    "field_2008": ("eye 2008, 3 mm at the fovea", 2008, 0.0, 0.0, 3.0),
    "field_6001": ("eye 6001, 3 mm at the fovea", 6001, 0.0, 0.0, 3.0),
    "field_12_6mm": ("eye 12, 6 mm at the fovea", 12, 0.0, 0.0, 6.0),
    "field_2003": ("eye 2003, 1.5 mm at (-2.4, 1.7)", 2003, -2.4, 1.7, 1.5),
    "field_disc": ("eye 2003, 2 mm at (4.6, 0.4), on the nerve head", 2003, 4.6, 0.4, 2.0),
    "field_small": ("eye 12, 1.5 mm at (0.6137, -0.4051), the small field of the tests", 12, 0.6137, -0.4051, 1.5),
}


def digest() -> str:
    """The code of retina/ and of what measures it, without comments and docstrings, and with it every default."""
    import ast

    held = hashlib.sha256()
    package = Path(retina.__file__).parent
    for path in [*sorted(package.glob("*.py")), package.parent / "vnv/capillary_anatomy.py", package.parent / "vnv/capillary_report.py"]:
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            body = getattr(node, "body", None)
            if isinstance(body, list) and body and isinstance(body[0], ast.Expr) and isinstance(getattr(body[0], "value", None), ast.Constant) and isinstance(body[0].value.value, str):
                node.body = body[1:] or [ast.Pass()]
        held.update(path.name.encode() + ast.dump(tree).encode())
    return held.hexdigest()[:16]


def eye(seed: int, keep: Path):
    """The growth state and the node table of an eye, grown once and kept."""
    import pickle

    from vivarium_eye_vessels.retina import network, plexus

    if seed not in EYES:
        raise SystemExit(f"seed {seed} is not to be grown")
    path = keep / f"eye_{seed}.pkl"
    if not path.exists():
        state = plexus.run(seed)
        table = network.vessel_network(state, seed)
        part = path.with_suffix(".part")
        with open(part, "wb") as f:
            pickle.dump((state, table, dict(table.attrs)), f, protocol=5)
        os.replace(part, path)
    with open(path, "rb") as f:
        state, table, attrs = pickle.load(f)
    table.attrs.update(attrs)
    return state, table


def peak_gb() -> float:
    """The high-water mark of this process."""
    with open("/proc/self/status") as f:
        return next(int(line.split()[1]) for line in f if line.startswith("VmHWM")) / 1024**2


def a_field(keep: Path, seed: int, x: float, y: float, side: float, trees: bool = True, again: bool = False) -> dict:
    """One field from the growth state on: its cost, its counts, and whether it is whole."""
    import numpy as np

    from vivarium_eye_vessels.retina import capillaries, interchange, wiring
    from vivarium_eye_vessels.vnv import capillary_anatomy as ca

    state, table = eye(seed, keep)
    begin = time.time()
    plan = wiring.eye_plan(state, table, {"side_trees": 1} if trees else {})
    of_the_plan = time.time() - begin
    middle = time.time()
    made = capillaries.network(state, table, (x, y), side, plan=plan)
    found = dict(plan_s=of_the_plan, field_s=time.time() - middle, whole_s=time.time() - begin, gb=peak_gb(), load=os.getloadavg()[0])
    if again:
        t = time.time()
        capillaries.network(state, table, (x, y), side, plan=plan)
        found["again_s"] = time.time() - t
    nodes, segments, meta, _ = made
    interchange.validate(*made)
    folder = Path(tempfile.mkdtemp(dir=keep))
    interchange.save(folder / "field", *made)
    found["mb"] = sum(path.stat().st_size for path in folder.iterdir()) / 1e6
    shutil.rmtree(folder)
    found.update(nodes=len(nodes), pieces=len(segments), left_saved=meta["removed"]["left_saved"]["pieces"])
    with np.errstate(all="ignore"):
        net = ca.network(*made)
        way = ca.without_a_way(net)
        by_bed = ca.bed_lengths(net, (x, y), side)["vessels"]
    found.update({name: int(way[name]) for name in ("blind_ends", "on_no_way", "islands")})
    found.update({name: float(by_bed[bed]) for bed, name in enumerate(("nerve_fibre", "superficial", "intermediate", "deep", "between"))})
    # the crowns alone: venules of the deep bed, by the places of the middles of their pieces, which are at most 17 um long
    a, b, role, bed = (segments[c].to_numpy() for c in ("a", "b", "role", "bed"))
    px, py = nodes["x"].to_numpy(), nodes["y"].to_numpy()
    inside = (np.abs(0.5 * (px[a] + px[b]) - x) < side / 2) & (np.abs(0.5 * (py[a] + py[b]) - y) < side / 2)
    crown = inside & (role == next(k for k, name in enumerate(interchange.ROLES) if name == "venule of a bed")) & (bed == interchange.DEEP)
    found["crowns"] = float(np.hypot(px[a] - px[b], py[a] - py[b])[crown].sum() / side**2)
    if trees:
        said = meta["side_trees"]
        found["said"] = {k: v for k, v in said.items() if isinstance(v, dict)}
        found["drawn"] = meta["drawn"]
    return found


def the_drawn(keep: Path) -> dict:
    """The plans of eleven eyes: how far a row is moved, and which vessels cross there that do not in the node table."""
    import numpy as np
    from scipy.spatial import cKDTree

    from vivarium_eye_vessels.retina import ARTERY, VEIN, wiring
    from vivarium_eye_vessels.vnv import capillary_anatomy as ca

    def crossing(x, y, parent, one, other):
        ends = [(x[rows], y[rows], x[parent[rows]], y[parent[rows]]) for rows in (one, other)]
        i, j, _, _, at_x, at_y = ca._cross_points(*ends[0], *ends[1])
        return one[i], other[j], np.column_stack([at_x, at_y])

    def of_one_type(x, y, parent, rows):
        i, j, _ = crossing(x, y, parent, rows, rows)
        common = (parent[i] == j) | (parent[j] == i) | (parent[i] == parent[j]) | (i == j)
        return int(((i < j) & ~common).sum())

    def beside(row, other, parent):
        if row == other:
            return True
        for one, two in ((row, other), (other, row)):
            up = one
            for _ in range(2):
                up = parent[up]
                if up == two or up < 0:
                    break
            if up == two:
                return True
        return parent[row] == parent[other]

    of_eyes = {}
    for seed in EYES:
        state, nodes = eye(seed, keep)
        plan = wiring.eye_plan(state, nodes, {"side_trees": 1})
        table = plan.table
        parent, segment, vtype = (table[c].to_numpy() for c in ("parent", "segment", "vtype"))
        moved = table["x"].to_numpy(), table["y"].to_numpy()
        up = np.maximum(nodes["parent"].to_numpy()[segment], 0)
        step = plan.x[segment] - plan.x[up], plan.y[segment] - plan.y[up]
        long = np.maximum(step[0] ** 2 + step[1] ** 2, 1e-300)
        share = (moved[0] - plan.x[up]) * step[0] + (moved[1] - plan.y[up]) * step[1]
        share = np.where(table["node"].to_numpy() >= 0, 1.0, np.clip(share / long, 0.0, 1.0))
        plain = tuple(of[up] + share * (of[segment] - of[up]) for of in (nodes["x"].to_numpy(), nodes["y"].to_numpy()))
        hangs = np.flatnonzero(parent >= 0)
        rows = {kind: hangs[vtype[hangs] == kind] for kind in (ARTERY, VEIN)}
        of_one = {name: [of_one_type(*at, parent, rows[kind]) for kind in (ARTERY, VEIN)] for name, at in (("before", plain), ("after", moved))}
        a0, v0, at0 = crossing(*plain, parent, rows[ARTERY], rows[VEIN])
        a1, v1, at1 = crossing(*moved, parent, rows[ARTERY], rows[VEIN])
        meander = wiring._meander(nodes, plan.layers, plan.params)
        there = np.column_stack(meander.moved(at0[:, 0], at0[:, 1]))
        # how far the eddies alone move the edge of the avascular zone and that of the nerve head
        angle = np.linspace(-np.pi, np.pi, 3600, endpoint=False)
        zone, (disc_x, disc_y), disc = plan.layers.zone_radius(angle), plan.anat["disc"], plan.anat["disc_radius"]
        by_eddies = {}
        for name, at in (("zone_um", (zone * np.cos(angle), zone * np.sin(angle))), ("head_um", (disc_x + disc * np.cos(angle), disc_y + disc * np.sin(angle)))):
            with_them, without = meander.eddied(*at), meander.turned(*at)
            by_eddies[name] = float(1e3 * np.hypot(with_them[0] - without[0], with_them[1] - without[1]).max())
        left, went = set(range(len(at1))), 0
        found = cKDTree(at1).query_ball_point(there, 0.03) if len(at1) else [[] for _ in at0]
        for k in np.argsort([len(one) for one in found], kind="stable").tolist():
            fits = [m for m in found[k] if m in left and beside(a0[k], a1[m], parent) and beside(v0[k], v1[m], parent)]
            if fits:
                left.discard(fits[int(np.argmin(np.hypot(*(at1[fits] - there[k]).T)))])
            else:
                went += 1
        of_eyes[seed] = dict(of_one, crossings=len(at0), went=went, came=len(left), record=plan.drawn_record, **by_eddies)
    return of_eyes


def the_blood(keep: Path) -> dict:
    """The blood of the small field of the tests, with side trees and without."""
    import numpy as np

    from vivarium_eye_vessels.retina import capillaries, interchange

    kept = interchange.TREE_ROLES[0]  # a kept segment of the node table
    _, seed, x, y, side = FIELDS["field_small"]
    state, table = eye(seed, keep)
    found = {}
    for name, params in (("with", {"side_trees": 1}), ("without", {})):
        nodes, segments, meta, _ = capillaries.network(state, table, (x, y), side, params, flow=True)
        flow = meta["flow"]
        arterial = [r for r in flow["roots"] if r["vessel"] == 1]
        known = [r["solved_mmhg"] for r in arterial if r["solved_mmhg"] is not None]
        a, b, kind, role = (segments[c].to_numpy() for c in ("a", "b", "kind", "role"))
        vein = (role == kept) & (kind == 2)
        lost = ~np.isfinite(segments["flow"].to_numpy())
        px, py = nodes["x"].to_numpy(), nodes["y"].to_numpy()
        inside = np.maximum(np.abs(0.5 * (px[a] + px[b]) - x), np.abs(0.5 * (py[a] + py[b]) - y)) < side / 2
        found[name] = dict(
            roots=len(flow["roots"]),
            arterial=len(arterial),
            median=float(np.median(known)),
            highest=float(max(known)),
            vein=float(np.nanmax(nodes["pressure"].to_numpy()[np.unique(np.r_[a[vein], b[vein]])])),
            unsolved=flow["unsolved"],
            unsolved_pieces=int(lost.sum()),
            unsolved_inside=int((lost & inside).sum()),
        )
        # what the deep bed is given: the blood that goes up through the feet of its venules
        bed, moves = segments["bed"].to_numpy(), np.nan_to_num(segments["flow"].to_numpy())
        deep = np.zeros(len(nodes), dtype=bool)
        deep[a[bed == 3]] = deep[b[bed == 3]] = True
        between = bed == 4
        net = np.zeros(len(nodes))
        np.add.at(net, a[between], -moves[between])
        np.add.at(net, b[between], moves[between])
        found[name].update(deep_gets=float(net[deep & (net > 0)].sum()), deep_gives=float(-net[deep & (net < 0)].sum()), speeds_of_the_deep_bed=float(np.nanmedian(np.abs(segments["speed"].to_numpy()[bed == 3]))))
    return found


def the_rows(keep: Path, seed: int) -> dict:
    """What the capillary report reads on the field of 3 mm at the fovea of an eye, with side trees and without."""
    import numpy as np

    from vivarium_eye_vessels.retina import capillaries
    from vivarium_eye_vessels.vnv import capillary_anatomy as ca
    from vivarium_eye_vessels.vnv import capillary_report as cr

    state, table = eye(seed, keep)
    found = {}
    for name, params in (("with", {"side_trees": 1}), ("without", {})):
        with np.errstate(all="ignore"):
            measured = cr.measure(ca.network(*capillaries.network(state, table, (0.0, 0.0), 3.0, params)), table)
        found[name] = {k: float(v) for k, v in measured.values.items()}
        found[f"refused_{name}"] = {k: str(v) for k, v in measured.refused.items()}
    return found


def the_asked(keep: Path) -> dict:
    """What the layer model asks of the three beds in the ring of 0.7 to 1.4 mm about the fovea of eye 12, and what they hold there."""
    import numpy as np

    from vivarium_eye_vessels.retina import capillaries, interchange, wiring

    state, table = eye(12, keep)
    plan = wiring.eye_plan(state, table, {"side_trees": 1})
    nodes, segments, _, _ = capillaries.network(state, table, (0.0, 0.0), 3.0, plan=plan)
    x, y = nodes["x"].to_numpy(), nodes["y"].to_numpy()
    a, b, bed, role = (segments[c].to_numpy() for c in ("a", "b", "bed", "role"))
    away, long = np.hypot(0.5 * (x[a] + x[b]), 0.5 * (y[a] + y[b])), np.hypot(x[a] - x[b], y[a] - y[b])
    here = (away >= 0.7) & (away < 1.4) & ~np.isin(role, interchange.TREE_ROLES)
    g = np.arange(-1.4, 1.4, 0.01) + 0.005
    gx, gy = (v.ravel() for v in np.meshgrid(g, g))
    ring = (np.hypot(gx, gy) >= 0.7) & (np.hypot(gx, gy) < 1.4)
    return dict(
        asked=[float(plan.layers.bed_length(k, gx[ring], gy[ring]).mean()) for k in (1, 2, 3)],
        held=[float(long[here & (bed == k)].sum() / (np.pi * (1.4**2 - 0.7**2))) for k in (1, 2, 3)],
    )


def the_dataset(keep: Path) -> dict:
    """One eye as the command of the data sets makes it: its seconds, its memory, its files."""
    import resource

    out = Path(tempfile.mkdtemp(dir=keep)) / "scans"
    t = time.time()
    subprocess.run([sys.executable, "-B", "-c", "from vivarium_eye_vessels.octa.dataset import main; main()", str(out), "--eyes", "12"], check=True, stdout=subprocess.DEVNULL)
    seconds = time.time() - t
    size = sum(path.stat().st_size for path in out.rglob("*") if path.is_file()) / 1e6
    times = {path.stem: json.loads(path.read_text()) for path in (out / "times").glob("*.json")}
    shutil.rmtree(out.parent)
    return dict(seconds=seconds, gb=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss / 1024**2, mb=size, times=times, load=os.getloadavg()[0])


STEPS = {
    "drawn": the_drawn,
    **{name: (lambda keep, name=name: a_field(keep, *FIELDS[name][1:], again=name == "field_12")) for name in FIELDS},
    "plain": lambda keep: a_field(keep, 12, 0.0, 0.0, 3.0, trees=False),
    "asked": the_asked,
    "blood": the_blood,
    "rows_12": lambda keep: the_rows(keep, 12),
    "rows_2001": lambda keep: the_rows(keep, 2001),
    "dataset": the_dataset,
}

# ---------------------------------------------------------------------------------------------------------------------
# where it stands
# ---------------------------------------------------------------------------------------------------------------------


def places() -> list[tuple[Path, str, tuple[str, ...], object]]:
    """The sentences that hold the numbers: the document, the sentence with a name and a format for every number, the
    steps that it needs, and what gives the numbers from what these found. A break of a line counts as a space."""
    said = [
        (
            MODEL,
            "With side trees the two fields of eye 12 have {n3:,} nodes and {p3:,} pieces in {mb3:.1f} MB and {n6:,} and "
            "{p6:,} in {mb6:.1f} MB; its field of 3 mm has {n0:,} and {p0:,} without them.",
            ("field_12", "field_12_6mm", "plain"),
            lambda small, large, plain: dict(
                n3=small["nodes"], p3=small["pieces"], mb3=small["mb"], n6=large["nodes"], p6=large["pieces"], mb6=large["mb"], n0=plain["nodes"], p0=plain["pieces"]
            ),
        ),
        (
            MODEL,
            "in which the trees of the eye are grown, with the plan given (eye 12); another on the same plan | {s:.0f} s, {gb:.2f} GB; {again:.0f} s, at a load of {load:.0f} |",
            ("field_12",),
            lambda f: dict(s=f["field_s"], gb=f["gb"], again=f["again_s"], load=f["load"]),
        ),
        (
            MODEL,
            "| The first such field of 6 mm at the fovea (eye 12) | {s:.0f} s, {gb:.2f} GB, at a load of {load:.0f} |",
            ("field_12_6mm",),
            lambda f: dict(s=f["field_s"], gb=f["gb"], load=f["load"]),
        ),
        (
            MODEL,
            "In eye 12, whose node table has {all:,} rows, {kept:,} rows are kept, {of_stems:,} are of {stems:,} stems, and {went:,} ends went: "
            "{met:,} ran into a vessel of the other type, {turned:,} turned round or left their vessel backwards, and {beside:,} ran beside another. "
            "{wider:,} rows are wider for a branch that went.",
            ("field_12",),
            lambda f: dict(
                all=f["drawn"]["rows_of_the_node_table"],
                kept=f["drawn"]["rows_kept"],
                of_stems=f["drawn"]["rows_of_stems"],
                stems=f["drawn"]["stems"],
                went=sum(f["drawn"]["ends_that_went"].values()),
                **f["drawn"]["ends_that_went"],
                wider=f["drawn"]["rows_wider_where_a_branch_went"],
            ),
        ),
        (
            MODEL,
            "With the defaults a row of the same eyes was moved by {least:.2f} to {most:.2f} mm at the most, and the displacement changed by "
            "{least_change:.2f} to {most_change:.2f} at the most. The {eddies_least:.0f} to {eddies_most:.0f} eddies of an eye moved the edge of "
            "the avascular zone by {zone:.0f} um at the most and that of the nerve head by {head:.0f} um; {one_type:,} pairs of arteries or of "
            "veins came to cross, and of {crossings:,} crossings of an artery and a vein {went:,} went and {came:,} came.",
            ("drawn",),
            lambda of: dict(
                least=min(one["record"]["meander"]["farthest_mm"] for one in of.values()),
                most=max(one["record"]["meander"]["farthest_mm"] for one in of.values()),
                least_change=min(one["record"]["meander"]["greatest_change"] for one in of.values()),
                most_change=max(one["record"]["meander"]["greatest_change"] for one in of.values()),
                eddies_least=min(one["record"]["meander"]["eddies"] for one in of.values()),
                eddies_most=max(one["record"]["meander"]["eddies"] for one in of.values()),
                zone=max(one["zone_um"] for one in of.values()),
                head=max(one["head_um"] for one in of.values()),
                one_type=sum(sum(one["after"]) - sum(one["before"]) for one in of.values()),
                crossings=sum(one["crossings"] for one in of.values()),
                went=sum(one["went"] for one in of.values()),
                came=sum(one["came"] for one in of.values()),
            ),
        ),
        (
            MODEL,
            "With side trees, of eye 12 and at loads of {least:.0f} to {most:.0f}, the field of 3 mm took {s:.0f} s and {gb:.2f} GB in such a process, {plan:.0f} s of them for the plan "
            "({s0:.0f} s and {gb0:.2f} GB without side trees), a second field of 3 mm on the same plan {again:.0f} s, and the field of 6 mm "
            "{s6:.0f} s and {gb6:.2f} GB",
            ("field_12", "plain", "field_12_6mm"),
            lambda f, plain, large: dict(
                s=f["whole_s"], gb=f["gb"], plan=f["plan_s"], s0=plain["whole_s"], gb0=plain["gb"], again=f["again_s"], s6=large["whole_s"], gb6=large["gb"],
                least=min(one["load"] for one in (f, plain, large)), most=max(one["load"] for one in (f, plain, large)),
            ),
        ),
        (
            MODEL,
            "With side trees the small field of the tests (eye 12, 1.5 mm) has {roots:,} roots, {arterial:,} of them arterial, where the same field "
            "without them has {roots0:,}. The solve needs {median:.1f} mmHg at the median arterial root and {highest:.0f} at the highest ({highest0:.0f} "
            "without), and the pressure of a kept vein rises to {vein:.1f} mmHg at an end that was made thin. {lost:,} pieces in {parts:,} parts are "
            "not solved, {inside:,} of them in the field proper.",
            ("blood",),
            lambda b: dict(
                roots=b["with"]["roots"],
                arterial=b["with"]["arterial"],
                roots0=b["without"]["roots"],
                median=b["with"]["median"],
                highest=b["with"]["highest"],
                highest0=b["without"]["highest"],
                vein=b["with"]["vein"],
                lost=b["with"]["unsolved_pieces"],
                parts=b["with"]["unsolved"]["parts"] if isinstance(b["with"]["unsolved"], dict) else b["with"]["unsolved"],
                inside=b["with"]["unsolved_inside"],
            ),
        ),
        (
            MODEL,
            "The forest of eye 12 has {nodes:,} nodes in {trees:,} trees and {branches:,} branches, and {arrivals:,} of its vessels arrive at the zone.",
            ("field_12",),
            lambda f: dict(nodes=f["said"]["forest"]["tree_nodes"], trees=f["said"]["forest"]["trees"], branches=f["said"]["forest"]["branches"], arrivals=f["said"]["forest"]["arrivals"]),
        ),
        (
            MODEL,
            "In the ring of 0.7 to 1.4 mm about the fovea of eye 12 the layer model asks {a1:.1f}, {a2:.1f} and {a3:.1f} mm per mm^2 of the "
            "superficial, the intermediate and the deep bed, and they hold {b1:.1f}, {b2:.1f} and {b3:.1f}, the side trees and the crowns with them.",
            ("asked",),
            lambda of: {**{f"a{k + 1}": v for k, v in enumerate(of["asked"])}, **{f"b{k + 1}": v for k, v in enumerate(of["held"])}},
        ),
        (
            README,
            "One eye (``octa_dataset scans --eyes 12``) took {s:.0f} seconds, {network:.0f} of them for its network, and {gb:.1f} GB on a four-core "
            "machine that other jobs shared, and wrote {mb:.1f} MB.",
            ("dataset",),
            lambda d: dict(s=d["seconds"], network=seconds_of_the_network(d["times"]), gb=d["gb"], mb=d["mb"]),
        ),
    ]
    for name, (title, *_) in FIELDS.items():
        said.append(
            (
                MODEL,
                "| " + title + " | {nodes:,} | {pieces:,} | {superficial:.1f} | {intermediate:.1f} | {deep:.1f} | {crowns:.1f} |",
                (name,),
                lambda f: {k: f[k] for k in ("nodes", "pieces", "superficial", "intermediate", "deep", "crowns")},
            )
        )
    for key, what, form in ROWS_IN_THE_MODEL:
        said.append(
            (
                MODEL,
                f"| {what} | {{w12:{form}}} | {{o12:{form}}} | {{w2001:{form}}} | {{o2001:{form}}} |",
                ("rows_12", "rows_2001"),
                lambda one, two, key=key: dict(w12=one["with"][key], o12=one["without"][key], w2001=two["with"][key], o2001=two["without"][key]),
            )
        )
    return said


# rows of the capillary report that 12.15 gives of two eyes: the key, the words of the table, the format
ROWS_IN_THE_MODEL: tuple[tuple[str, str, str], ...] = (
    ("H6.crossings", "H6, places at which two vessels of one bed cross at one depth", ".0f"),
    ("H7.1x2", "H7, the same of a superficial and an intermediate vessel", ".0f"),
    ("H1.inside_mm_per_mm2", "H1, length inside the lumen of a drawn vessel, mm per mm^2", ".3f"),
    ("I1.within_20um", "I1, capillaries within 20 um of arteries of 20 to 70 um, over those farther away", ".2f"),
    ("I2.20-30", "I2, width of the zone beside arteries of 20 to 30 um, um", ".0f"),
    ("I2.30-45", "I2, beside arteries of 30 to 45 um, um", ".0f"),
    ("I3.half_plateau_um", "I3, the same, of half the density, beside arterial twigs under 15 um, um", ".0f"),
    ("I4.half_plateau_um", "I4, beside kept veins under 45 um, um", ".0f"),
    ("D2.area_mm2", "D2, area of the avascular zone, mm^2", ".2f"),
    ("D2.acircularity", "D2, its acircularity", ".2f"),
    ("D3.deepest_um", "D3, the deepest point of a vessel inside its label, um", ".1f"),
    ("D7.ratio", "D7, its area on the graph over that of its label", ".3f"),
    ("D5.bed2", "D5, the largest circle without a vessel of the intermediate bed, um", ".0f"),
    ("D5.bed3", "D5, without one of the deep bed, um", ".0f"),
    ("E4.per_mm2", "E4, collecting venules of 10 um and more, per mm^2", ".1f"),
    ("E6.feeding", "E6, pathways that feed, per mm^2", ".1f"),
    ("E6.draining", "E6, pathways that drain, per mm^2", ".1f"),
)


def seconds_of_the_network(times: dict) -> float:
    """The seconds of the eye and its network in the files times/ of a data set."""
    return max((float(v) for of in times.values() for k, v in of.items() if "network" in k and isinstance(v, (int, float))), default=float("nan"))


def as_a_pattern(sentence: str) -> tuple[re.Pattern, dict[str, str]]:
    """What finds a sentence, whatever numbers it holds and wherever its lines break, and the format of every number."""
    pattern, forms = "", {}
    for words, name, form, _ in string.Formatter().parse(sentence):
        pattern += r"\s+".join(re.escape(word) for word in re.split(r"\s+", words))
        if name is not None:
            pattern += rf"(?P<{name}>-?\d[\d,]*(?:\.\d+)?)"
            forms[name] = form or ""
    return re.compile(pattern), forms


def wrapped_again(text: str, at: int, width: int) -> str:
    """The paragraph about a place, with its lines broken anew where one has become too long; a table stays as it is."""
    import textwrap

    lines = text.split("\n")
    row = text.count("\n", 0, at)
    first = last = row
    while first > 0 and lines[first - 1].strip() and not re.match(r"\s*(?:- |\d+\. )", lines[first]):
        first -= 1
    while last + 1 < len(lines) and lines[last + 1].strip() and not re.match(r"\s*(?:- |\d+\. )", lines[last + 1]):
        last += 1
    part = lines[first : last + 1]
    if part[0].startswith("|") or max(map(len, part)) <= width:
        return text
    mark = re.match(r"\s*(?:- |\d+\. )?", part[0]).group(0)
    hanging = re.match(r"\s*", part[1]).group(0) if len(part) > 1 else " " * len(mark)
    words = " ".join(" ".join(part).split())[len(mark.strip()) :].strip()
    words = re.sub(r"``[^`]{1,60}``|`[^`]{1,60} <[^>`]{1,60}>`__|(?<!`)`[^`]{1,60}`(?!`)", lambda m: m.group(0).replace(" ", "\0"), words)
    new = textwrap.wrap(words, width, initial_indent=mark, subsequent_indent=hanging, break_long_words=False, break_on_hyphens=False)
    lines[first : last + 1] = [line.replace("\0", " ") for line in new]
    return "\n".join(lines)


def main() -> None:
    given = argparse.ArgumentParser()
    given.add_argument("--keep", default="/dev/shm/larger_f/numbers")
    given.add_argument("--only", default="")
    given.add_argument("--again", action="store_true")
    given.add_argument("--write", action="store_true")
    given.add_argument("--places", action="store_true")
    given.add_argument("--step", default="")
    args = given.parse_args()
    keep = Path(args.keep)
    keep.mkdir(parents=True, exist_ok=True)
    if args.step:
        found = STEPS[args.step](keep)
        part = keep / f"{args.step}.part"
        part.write_text(json.dumps({"digest": digest(), "found": found}, default=lambda value: value.item()))
        os.replace(part, keep / f"{args.step}.json")
        return
    wanted = [name for name in args.only.split(",") if name] or list(STEPS)
    unknown = set(wanted) - set(STEPS)
    if unknown:
        raise SystemExit(f"no step {sorted(unknown)}; there are {', '.join(STEPS)}")
    now, found = digest(), {}
    for name in STEPS:
        path = keep / f"{name}.json"
        kept = json.loads(path.read_text()) if path.exists() else None
        good = kept is not None and kept["digest"] == now and not (args.again and name in wanted)
        if not good and name in wanted and not args.places:
            t = time.time()
            subprocess.run([sys.executable, "-B", str(HERE), "--step", name, "--keep", str(keep)], check=True)
            kept = json.loads(path.read_text())
            print(f"measured {name} in {time.time() - t:.0f} s", flush=True)
            good = True
        if good:
            found[name] = kept["found"]
    for name in FIELDS:
        if name in found and any(found[name][k] for k in ("blind_ends", "on_no_way", "islands", "left_saved")):
            print(f"!! {name}: blind ends {found[name]['blind_ends']}, on no way {found[name]['on_no_way']}, islands {found[name]['islands']}, left standing {found[name]['left_saved']}: 12.15 says that there are none")
    for of in found.get("drawn", {}).values():
        if any(map(sum, (of["before"], of["after"]))):
            print("!! vessels of one type cross:", of["before"], of["after"], "(12.6 has their number; more than a few in eleven eyes: the eddies shear too much)")
    texts = {path: path.read_text(encoding="utf-8") for path in (MODEL, README)}
    others = 0
    for path, sentence, steps, numbers in places():
        pattern, forms = as_a_pattern(sentence)
        matches = list(pattern.finditer(texts[path]))
        if len(matches) != 1:
            print(f"!! {path.name}: {len(matches)} places and not one for: {sentence[:110]}")
            continue
        match = matches[0]
        line = texts[path].count("\n", 0, match.start()) + 1
        if not all(step in found for step in steps):
            print(f"{path.name}:{line}: {', '.join(f'{k} {match.group(k)}' for k in forms)}  (not measured: {', '.join(s for s in steps if s not in found)})")
            continue
        new = {k: format(v, forms[k]) for k, v in numbers(*(found[step] for step in steps)).items()}
        said = ", ".join(f"{k} {match.group(k)}" + ("" if match.group(k) == new[k] else f" -> {new[k]}") for k in forms)
        others += sum(match.group(k) != new[k] for k in forms)
        print(f"{path.name}:{line}: {said}")
        text = texts[path]
        for k in sorted(forms, key=match.start, reverse=True):
            text = text[: match.start(k)] + new[k] + text[match.end(k) :]
        texts[path] = wrapped_again(text, match.start(), WIDTH)
    print(f"{others} numbers are others than those that stand there")
    if args.write:
        for path, text in texts.items():
            part = path.with_name(path.name + ".part_of_d")
            part.write_text(text, encoding="utf-8")
            os.replace(part, path)
        print("written")


if __name__ == "__main__":
    main()
