"""The table of where the network as specified stands: start_table.md, from the results under out/.

    ./py.sh start_table.py          (after work/start_queue.sh, work/cv_queue.sh and work/overlap_queue.sh)

Every number of the file, in the tables and in the sentences before them, is read here from the result files
of `measure.py` and from `real_reference.json`; none is typed in. The words between the numbers were
written for the results of 3 December 2026 and have to be read again when the results change. No row is
added to another.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mh_paths as P  # noqa: E402
import mh_pictures as MP  # noqa: E402
import mh_real as MR  # noqa: E402
import mh_table as MT  # noqa: E402

OUT = P.HARNESS / "out"
COLUMNS = (("sprouts_6001", "sprouts 6001 as delivered"), ("sprouts_6001__probe", "its probe"), ("bed_generator_6001", "bed generator, eye 6001"), ("bed_generator_6001__probe", "its probe"))
CVS = (0.41, 0.86)
OVERLAPS = ("0.24", "0.40")  # as work/overlap_queue.sh names the results
ROWS = [name for name, _, _ in MP.PICTURE_ROWS]
SHORT = dict(zip(ROWS, ("rater's closed share", "closed share at 15 mm/mm2", "the cut that leaves 15 mm/mm2", "links at 14 mm/mm2", "largest piece", "length of line at 0.5 W", "alignment", "beading", "floor level", "grain", "tracer's free ends")))
DIGITS = {name: digits for name, _, digits in MP.PICTURE_ROWS}
RATER, CLOSED, CUT, LINKS, PIECE, BRIGHT, ALIGN, BEAD, FLOOR, GRAIN, ENDS = ROWS
A, T = MP.DEVICES
INNER, OUTER = MP.CIRCLES[:3], MP.CIRCLES[3]
REF = MR.reference()


def load(name: str) -> dict:
    return json.loads((OUT / f"{name}.json").read_text())


def values(column: dict, device: str, form: str, row: str) -> list:
    return [s["rows"][row] for s in column["pictures"]["devices"][device][form] if s["rows"][row] is not None]


def mean(column: dict, device: str, form: str, row: str) -> float:
    return float(np.mean(values(column, device, form, row)))


def pooled_sd(columns: list, device: str, form: str, row: str) -> float:
    return float(np.sqrt(np.mean([np.var(values(c, device, form, row), ddof=1) for c in columns])))


def real(device: str, row: str) -> tuple[float, float]:
    r = REF["pictures"][device]["rows"][row]
    return r["median"], r["sd"]


def f(value: float, row: str) -> str:
    return f"{value:.{DIGITS[row]}f}"


def both(column: dict, row: str, form: str = "VL") -> str:
    """A row on the AngioVue and on Triton."""
    return " and ".join(f(mean(column, d, form, row), row) for d in MP.DEVICES)


def reals(row: str) -> str:
    return " and ".join(f"{f(real(d, row)[0], row)} ({f(real(d, row)[1], row)})" for d in MP.DEVICES)


def z(column: dict, device: str, row: str, form: str = "VL") -> float:
    """How far a cell lies from the real median, in SDs between real eyes."""
    return (mean(column, device, form, row) - real(device, row)[0]) / real(device, row)[1]


def sds(column: dict, row: str, form: str = "VL") -> str:
    return " and ".join(f"{z(column, d, row, form):+.1f}" for d in MP.DEVICES)


def count(column: dict, device: str, counter: str, key: str, c: str, form: str = "VL") -> float:
    return float(np.mean([s[counter][key][c] for s in column["pictures"]["devices"][device][form]]))


def per_circle(column: dict, device: str, counter: str, key: str, form: str = "VL") -> str:
    return " / ".join(f"{count(column, device, counter, key, c, form):.1f}" for c in MP.CIRCLES)


def real_count(device: str, counter: str, key: str, c: str) -> tuple[float, float]:
    r = REF[counter][device][key][c]
    return r["mean"], r["sd"]


def real_circles(device: str, counter: str, key: str) -> str:
    return " / ".join(f"{real_count(device, counter, key, c)[0]:.1f}" for c in MP.CIRCLES)


def zc(column: dict, device: str, counter: str, key: str, c: str, form: str = "VL") -> float:
    m, s = real_count(device, counter, key, c)
    return (count(column, device, counter, key, c, form) - m) / s


def apart(a: dict, b: dict, form: str) -> list:
    """Rows in which two networks differ by more than twice the SD of one acquisition, on both devices and
    in the same direction."""
    names = []
    for row in ROWS:
        d = [(mean(a, dev, form, row) - mean(b, dev, form, row)) / max(pooled_sd([a, b], dev, form, row), 1e-9) for dev in MP.DEVICES]
        if all(abs(v) > 2.0 for v in d) and d[0] * d[1] > 0:
            names.append(f"{SHORT[row]} ({both(a, row, form)} against {both(b, row, form)})")
    return names


def main() -> None:
    cols = [load(name) for name, _ in COLUMNS]
    titles = [title for _, title in COLUMNS]
    sprouts, sprouts_probe, bed, bed_probe = cols
    net = MT._net
    stand, spokes, lines = ("spokes", "stand_out"), ("spokes", "spokes"), ("mycount", "T 0.50")

    def flow(c: dict, key: str) -> float:
        return c["flow"]["rows"][key]

    def slab(c: dict) -> str:
        return " / ".join(f"{net(c, 'slab', 'drawn_by_lumen_mm_per_mm2', n):.2f}" for n in ("under 12", "12 to 15", "15 to 20", "20 to 25", "25 and more"))

    def crossing(c: dict, key: str) -> str:
        return " / ".join(str(net(c, "circles", r, key)) for r in MP.CIRCLES)

    def art(c: dict, key: str) -> float:
        return net(c, "branching", "arterial", key)

    def rng(columns: list, row: str, form: str = "VL") -> str:
        """The least and the largest cell of a row over some columns and both devices."""
        v = [mean(c, d, form, row) for c in columns for d in MP.DEVICES]
        return f"{f(min(v), row)} to {f(max(v), row)}"

    def inner_z(columns: list, counter: tuple) -> float:
        return max(abs(zc(c, d, *counter, r)) for c in columns for d in MP.DEVICES for r in INNER)

    def cos2(v: float) -> float:
        return float(np.sign(v) * v * v)

    same_trees = net(sprouts, "slab", "drawn_by_lumen_mm_per_mm2") == net(bed, "slab", "drawn_by_lumen_mm_per_mm2") and net(sprouts, "circles") == net(bed, "circles") and net(sprouts, "labels") == net(bed, "labels")
    probes_z = max(abs(z(c, d, row)) for c in (sprouts_probe, bed_probe) for d in MP.DEVICES for row in (CUT, RATER, BEAD, ENDS))
    piece_sd = [pooled_sd(cols, d, form, PIECE) for d in MP.DEVICES for form in ("VL", "VLB")]
    need, has, top, below = "F7 pressure the solve needs at the arterial roots (mmHg, weighted by inflow): mean", "F7 pressure the arterial tree has there (mmHg, weighted by inflow): mean", "F7 the same: highest", "F7 share of arterial roots whose tree pressure lies below the solved one"
    field = "pieces of the 3 mm field proper (3 mm at the fovea in 4 mm about (0.5, 0))"
    worst = "largest count of differing pieces in a field proper, over all comparisons"
    seconds = {name: load(name)["seconds"] for name, _ in COLUMNS}
    whole = "this run"

    cv_cols, cv_titles = [], []
    for name, label in (("sprouts_6001", "sprouts 6001"), ("bed_generator_6001", "bed generator 6001")):
        cv_cols.append(load(name))
        cv_titles.append(f"{label}, CV 0.35")
        for cv in CVS:
            cv_cols.append(load(f"{name}__triton_cv_{cv}"))
            cv_titles.append(f"the same, CV {cv}")

    b_cols, b_titles = [], []
    for name, label in (("sprouts_6001", "sprouts 6001"), ("bed_generator_6001", "bed generator 6001")):
        b_cols += [load(f"{name}__angiovue_overlap_{OVERLAPS[0]}"), load(name), load(f"{name}__angiovue_overlap_{OVERLAPS[1]}")]
        b_titles += [f"{label}, overlap constant {OVERLAPS[0]}", "the same, 0.32", f"the same, {OVERLAPS[1]}"]

    def moved(columns: list, device: str, start: int, k: int, form: str) -> tuple[list, list]:
        """Rows that another number of the instrument moves by more than twice the SD of one acquisition, in
        both networks and in the same direction, and the rows it leaves (`columns`: three per network;
        `start`: the place of the experiment's value among the three, `k`: that of the other value). A row
        that one of the pictures does not give is in neither list."""
        yes, no = [], []
        for row in ROWS:
            d = []
            for base in (0, 3):
                pair = [columns[base + start], columns[base + k]]
                if not all(len(values(c, device, form, row)) > 1 for c in pair):
                    break
                d.append((mean(pair[1], device, form, row) - mean(pair[0], device, form, row)) / max(pooled_sd(pair, device, form, row), 1e-9))
            if len(d) < 2:
                continue
            if all(abs(v) > 2.0 for v in d) and d[0] * d[1] > 0:
                yes.append(f"{SHORT[row]} ({f(mean(columns[start], device, form, row), row)} -> {f(mean(columns[k], device, form, row), row)} in sprouts, {f(mean(columns[3 + start], device, form, row), row)} -> {f(mean(columns[3 + k], device, form, row), row)} in the bed generator; real {f(real(device, row)[0], row)})")
            else:
                no.append(SHORT[row])
        return yes, no

    def not_given(columns: list, device: str, form: str) -> list:
        return [SHORT[row] for row in ROWS if any(len(values(c, device, form, row)) < 2 for c in columns)]

    apart_vl, apart_vlb = apart(sprouts, bed, "VL"), apart(sprouts, bed, "VLB")
    moved_b = [moved(b_cols, A, 1, k, "VL") for k in (0, 2)]
    moved_cv = [moved(cv_cols, T, 0, k, "VL") for k in (1, 2)]
    out_ratio = [count(c, d, *stand, OUTER) / real_count(d, *stand, OUTER)[0] for c in (sprouts_probe, bed_probe) for d in MP.DEVICES]
    f4, f5 = "F4 SD over mean of capillary speed per vessel, {} bed", "F5 share of the capillary length below a tenth of the mean speed, {} bed"
    # the words of this file were written for the results of 3 December 2026: they are refused when the numbers no longer bear them
    claims = {
        "both networks lie more than 3 SDs above the real closed share at equal length": all(z(c, d, CLOSED) > 3.0 for c in (sprouts, bed) for d in MP.DEVICES),
        "the cut of both networks lies above the real one": all(z(c, d, CUT) > 1.0 for c in (sprouts, bed) for d in MP.DEVICES),
        "the links of both networks lie more than 2 SDs above the real ones": all(z(c, d, LINKS) > 2.0 for c in (sprouts, bed) for d in MP.DEVICES),
        "alignment is negative in both networks and positive in real pictures": all(mean(c, d, form, ALIGN) < -0.1 for c in (sprouts, bed) for d in MP.DEVICES for form in ("VL", "VLB")) and all(real(d, ALIGN)[0] > 0 for d in MP.DEVICES),
        "no continuity measure separates the two networks on both devices": not apart_vl and not apart_vlb,
        "the probe of sprouts lies within 1 SD of the real closed share, that of the bed generator within 2": all(abs(z(sprouts_probe, d, CLOSED)) <= 1.0 for d in MP.DEVICES) and all(abs(z(bed_probe, d, CLOSED)) <= 2.05 for d in MP.DEVICES),
        "the links of the probe of sprouts lie more than 2 SDs below the real ones": all(z(sprouts_probe, d, LINKS) < -2.0 for d in MP.DEVICES),
        "the probe of the bed generator keeps a negative alignment": all(mean(bed_probe, d, form, ALIGN) < -0.1 for d in MP.DEVICES for form in ("VL", "VLB")),
        "the alignment of the probe of sprouts lies near zero, above it in VL and below it with trains": all(0 < mean(sprouts_probe, d, "VL", ALIGN) < 0.1 for d in MP.DEVICES) and all(-0.1 < mean(sprouts_probe, d, "VLB", ALIGN) < 0 for d in MP.DEVICES),
        "the probes have more than 1.5 times the real number of vessels that stand out on the 1.2 mm circle": min(out_ratio) > 1.5,
        "more than 80 % of the arterial places lie on arteries under 15 um": all(net(c, "places", "arterial", "share_on_drawn_vessels_under_15um") > 0.8 for c in (sprouts, bed)),
        "F4 of the superficial and the intermediate bed, F5 of every bed and F8 lie outside the tolerances": all(flow(c, f4.format(b)) > 0.90 for c in (sprouts, bed) for b in ("superficial", "intermediate"))
        and all(flow(c, f5.format(b)) > 0.06 for c in (sprouts, bed) for b in ("superficial", "intermediate", "deep")) and all(flow(c, "F8 share of venous roots that give blood to the beds") > 0.01 for c in (sprouts, bed)),
        "the solve needs more pressure than the tree has, and the two trees have the same": all(flow(c, need) > flow(c, has) + 5.0 for c in (sprouts, bed)) and abs(flow(sprouts, has) - flow(bed, has)) < 0.5,
        "neither builder gives a differing piece": sprouts["rules"]["rows"][worst] == 0 and bed["rules"]["rows"][worst] == 0,
        "the overlap constant leaves the rows at equal length and the alignment on the AngioVue": all(SHORT[row] in not_moved for _, not_moved in moved_b for row in (CLOSED, LINKS, PIECE, ALIGN)),
        "the overlap constant moves the rater's share, the cut, the length at 0.5 W, the floor and the tracer": all(any(text.startswith(SHORT[row]) for text in yes) for yes, _ in moved_b for row in (RATER, CUT, BRIGHT, FLOOR, ENDS)),
        "Triton's closed share at equal length holds at a CV of 0.41 and gives way at 0.86": SHORT[CLOSED] in moved_cv[0][1] and any(text.startswith(SHORT[CLOSED]) for text in moved_cv[1][0]),
        "the alignment on Triton moves with neither CV": all(SHORT[ALIGN] in not_moved for _, not_moved in moved_cv),
    }
    fallen = [name for name, holds in claims.items() if not holds]
    if fallen:
        raise SystemExit("start_table.py: the sentences of sections 'In short' and 3 no longer fit the results; read them again. Not borne by the numbers: " + "; ".join(fallen))
    t = []
    t += [
        "# Where the network as specified stands: the starting line of the macula study",
        "",
        f"Written by `./py.sh start_table.py` on {time.strftime('%d %B %Y, %H:%M UTC', time.gmtime())} from the results of `measure.py --final` under",
        "`harness/out/`. Every number here, in the sentences and in the tables, is read from those files and from",
        "`real_reference.json`; the words between the numbers were written for these results. Rows, definitions, the",
        "file behind every real value and what a row cannot say: `README.md`, section 4. One eye (seed 6001), one",
        "field (3 x 3 mm at the fovea), superficial slab. There is no score: each quantity stands by itself, the",
        "real value beside the network's, measured by one code.",
        "",
        "## In short",
        "",
        "Each line is rows of the table below, none a score; form VL, two acquisitions.",
        "",
        f"1. Both networks are closed where real pictures are open: closed share at the cut that leaves 15 mm/mm2 of",
        f"   line {rng([sprouts, bed], CLOSED)} against {reals(CLOSED)} real (AngioVue and Triton). The bed generator stands",
        "   where sprouts stands: no continuity measure separates the two on both devices.",
        f"2. The probe (no drawn vessel under 15 um, no bed of the nerve fibre layer) brings that share to {rng([sprouts_probe, bed_probe], CLOSED)}.",
        f"   It leaves {min(count(c, d, *stand, OUTER) for c in (sprouts_probe, bed_probe) for d in MP.DEVICES):.1f} to {max(count(c, d, *stand, OUTER) for c in (sprouts_probe, bed_probe) for d in MP.DEVICES):.1f} vessels that stand out on the 1.2 mm circle where real pictures have {real_count(A, *stand, OUTER)[0]:.1f} and {real_count(T, *stand, OUTER)[0]:.1f},",
        f"   {min(count(c, d, *spokes, OUTER) for c in (sprouts_probe, bed_probe) for d in MP.DEVICES):.1f} to {max(count(c, d, *spokes, OUTER) for c in (sprouts_probe, bed_probe) for d in MP.DEVICES):.1f} spokes there against {real_count(A, *spokes, OUTER)[0]:.1f} and {real_count(T, *spokes, OUTER)[0]:.1f}, and in sprouts fewer links than real ({both(sprouts_probe, LINKS)} against",
        f"   {reals(LINKS)}).",
        f"3. Alignment between strands is negative in both networks ({rng([sprouts, bed], ALIGN)}) and positive in real pictures",
        f"   ({reals(ALIGN)}); the probe of the bed generator keeps it negative. This row moved with neither of the",
        "   two open numbers of the instrument (sections 5 and 6).",
        f"4. Flow by the specification's solver: the solve needs {flow(sprouts, need):.0f} and {flow(bed, need):.0f} mmHg at the arterial roots where the tree",
        f"   has {flow(sprouts, has):.0f}; the spread of capillary speed in the superficial and the intermediate bed (F4), the share of slow",
        "   capillaries in every bed (F5) and the venous roots that give blood (F8) lie outside the specification's",
        "   tolerances in both networks.",
        f"5. Rules: both builders give the same tissue in three fields ({sprouts['rules']['rows'][worst]} and {bed['rules']['rows'][worst]} differing pieces).",
        "6. The instrument: rows read at a fixed share of white (rater's closed share, the cut, length of line at",
        "   0.5 W, floor, tracer) move with the overlap constant that is to be fitted again; the rows at equal",
        "   length of line, the alignment and the spokes did not, on the AngioVue. On Triton the closed share at",
        f"   equal length holds at a coefficient of variation of a look of 0.41 and gives way at 0.86 ({f(mean(cv_cols[0], T, 'VL', CLOSED), CLOSED)} -> {f(mean(cv_cols[1], T, 'VL', CLOSED), CLOSED)} -> {f(mean(cv_cols[2], T, 'VL', CLOSED), CLOSED)}",
        "   in sprouts), the two values the verification derives for a number that nobody has fitted.",
        "",
        "## 1. The columns",
        "",
        "- **real, or what is published.** For the continuity measures the median over the real scans with the SD",
        "  between eyes in brackets; for the two counters the mean +- SD between pictures. AngioVue: ROSE-1, the 30",
        "  scans of the training folders (numbers only; Ma et al. 2021). Triton: OCTAGON, 36 healthy eyes. For",
        "  network and flow: what is published or what the specification asks, as README section 4 names it.",
        "- **sprouts 6001 as delivered**: `octa/round2/sprouts/networks/eye6001_3mm_fovea`, the design of round 2",
        f"  as it was delivered ({sprouts['what']['pieces']:,} pieces, {sprouts['what']['drawn_pieces']:,} of them rows of the node table).",
        "- **bed generator, eye 6001**: the bed generator this study builds on (`octa/macula/bed_proto_snapshot`:",
        f"  round 3's combined pattern as delivered at 15:14), built here for the same eye ({bed['what']['pieces']:,} pieces; piece",
        "  for piece the network its builder delivered as `octa/round3/combined/networks/eye6001_3mm_fovea`).",
        "- **its probe** (after each): the same network drawn without the drawn vessels under 15 um of lumen and",
        f"  without the bed of the nerve fibre layer (`--probe {MP.PROBE_OF_THE_STUDY}`). A probe is no design: a wide vessel",
        "  ends where its thin continuation was taken, and what is left out carries no blood. Pictures only.",
        "- **SD of one acquisition**: what two pictures of one network differ by, pooled over the four columns (two",
        "  acquisitions each: four degrees of freedom, so the SD itself is known to about a third). A cell is the",
        "  mean of two acquisitions, so two cells differ by about one such SD by chance alone; less than twice that",
        "  between two columns is nothing. In quick mode (one acquisition each) less than three times is nothing.",
        "",
        "## 2. How to read it",
        "",
        "1. The instrument is the chain of the continuity experiment in its two proposed forms (VL: looks by the",
        "   height of the lumen and the law of the decorrelation estimate; VLB: the same with red cells as trains).",
        "   The verification of that experiment (`octa/continuity/verify/verify_answer.md`, 16:46) lets both changes",
        '   stand "as start values of a fit" and finds that the overlap constant has to be fitted again with them: a',
        "   lone capillary is now 22 % (AngioVue) and 13 % (Triton) dimmer against a wide vessel than was fitted.",
        "   Until then **a design is to be held first to the rows read at equal length of line** (closed share at the",
        "   cut that leaves 15 mm/mm2, links at 14 mm/mm2, largest piece at 15 mm/mm2), to the alignment and to the",
        "   spokes. The rater's closed share, the cut itself, the length of line at 0.5 W, the tracer, floor and",
        "   grain and the counts of bright lines at a share of the plateau read brightness against white and move",
        "   with that constant.",
        "2. Triton's coefficient of variation of a look (0.35) has no derivation; section 5 gives the Triton rows at",
        "   0.41 and at 0.86, the two values the verification derives for a device with four repeats, and they move",
        "   far. The AngioVue's 0.60 holds on a real volume; section 6 gives its rows at two other overlap constants.",
        "   Of the two devices the AngioVue is the one whose rows stand on firmer numbers of the instrument.",
        "3. This is one eye, and by the experiment's own account (not checked here) the most closed of its four.",
        "   The SD between real eyes (in brackets in the real column) is the measure of what one eye may differ by.",
        "4. Nobody looked at a picture for this table, no person and no model: the harness keeps numbers.",
        "",
        "## 3. What the table says, quantity by quantity",
        "",
        'Form VL unless said; of two numbers the first is the AngioVue, the second Triton; "SDs" are SDs between',
        "real eyes (or pictures) from the real median (or mean).",
        "",
        "**Pictures of the two networks as they are**",
        "",
        f"- Closed share at the cut that leaves 15 mm/mm2 of line: real {reals(CLOSED)}; sprouts {both(sprouts, CLOSED)}",
        f"  ({sds(sprouts, CLOSED)} SDs); the bed generator {both(bed, CLOSED)} ({sds(bed, CLOSED)} SDs). With trains (VLB):",
        f"  {both(sprouts, CLOSED, 'VLB')}; {both(bed, CLOSED, 'VLB')}. Both networks are closed where real pictures are open.",
        f"- The cut that leaves 15 mm/mm2: real {reals(CUT)}; sprouts {both(sprouts, CUT)} ({sds(sprouts, CUT)} SDs), the bed generator",
        f"  {both(bed, CUT)} ({sds(bed, CUT)} SDs): 15 mm/mm2 of line are left at a higher cut than in real pictures.",
        f"- Links at 14 mm/mm2: real {reals(LINKS)}; sprouts {both(sprouts, LINKS)} ({sds(sprouts, LINKS)} SDs), the bed generator",
        f"  {both(bed, LINKS)} ({sds(bed, LINKS)} SDs): more of the bright line lies between two forks than in real pictures.",
        f"- Largest piece at 15 mm/mm2: real {reals(PIECE)}; sprouts {both(sprouts, PIECE)} ({sds(sprouts, PIECE)} SDs), the bed generator",
        f"  {both(bed, PIECE)} ({sds(bed, PIECE)} SDs). One acquisition alone scatters by {min(piece_sd):.3f} to {max(piece_sd):.3f} (the four tables below):",
        "  on one eye this row decides little.",
        f"- Alignment between strands: real {reals(ALIGN)}; sprouts {both(sprouts, ALIGN)} ({sds(sprouts, ALIGN)} SDs), the bed generator",
        f"  {both(bed, ALIGN)} ({sds(bed, ALIGN)} SDs). The number is the signed root of the mean of cos 2(angle between",
        f"  two strands of a block): as a mean, real {cos2(real(A, ALIGN)[0]):+.3f} and {cos2(real(T, ALIGN)[0]):+.3f}, sprouts {cos2(mean(sprouts, A, 'VL', ALIGN)):+.3f} and {cos2(mean(sprouts, T, 'VL', ALIGN)):+.3f}, the bed",
        f"  generator {cos2(mean(bed, A, 'VL', ALIGN)):+.3f} and {cos2(mean(bed, T, 'VL', ALIGN)):+.3f}. Real strands of a block run a little more along each other than",
        "  chance would have it, the networks' a little more across each other.",
        f"- Rater's closed share: real {reals(RATER)}; sprouts {both(sprouts, RATER)}, the bed generator {both(bed, RATER)}. This number",
        '  is a switch (README 3, item 3): it says "closed" and not how far.',
        f"- Length of line at 0.5 W: real {reals(BRIGHT)}; sprouts {both(sprouts, BRIGHT)}, the bed generator {both(bed, BRIGHT)} mm/mm2.",
        f"  Beading: real {reals(BEAD)}; {both(sprouts, BEAD)}; {both(bed, BEAD)}. Floor level: real {reals(FLOOR)}; {both(sprouts, FLOOR)};",
        f"  {both(bed, FLOOR)}. Tracer's free ends per mm: real {reals(ENDS)}; {both(sprouts, ENDS)}; {both(bed, ENDS)} (with trains",
        f"  {both(sprouts, ENDS, 'VLB')}; {both(bed, ENDS, 'VLB')}).",
        f"- Vessels that stand out on the circles of 0.6 / 0.8 / 1.0 / 1.2 mm (`spokes.py`): real {real_circles(A, *stand)} and",
        f"  {real_circles(T, *stand)}; sprouts {per_circle(sprouts, A, *stand)} and {per_circle(sprouts, T, *stand)}; the bed generator",
        f"  {per_circle(bed, A, *stand)} and {per_circle(bed, T, *stand)}. On the three inner circles the largest distance from the real mean is",
        f"  {inner_z([sprouts, bed], stand):.1f} SDs between pictures; on the 1.2 mm circle sprouts stands {zc(sprouts, A, *stand, OUTER):+.1f} and {zc(sprouts, T, *stand, OUTER):+.1f} SDs and the bed generator",
        f"  {zc(bed, A, *stand, OUTER):+.1f} and {zc(bed, T, *stand, OUTER):+.1f} SDs above it (with trains {zc(sprouts, A, *stand, OUTER, 'VLB'):+.1f} and {zc(sprouts, T, *stand, OUTER, 'VLB'):+.1f}; {zc(bed, A, *stand, OUTER, 'VLB'):+.1f} and {zc(bed, T, *stand, OUTER, 'VLB'):+.1f}).",
        f"- Spokes among all crossings: real {real_circles(A, *spokes)} and {real_circles(T, *spokes)}; sprouts {per_circle(sprouts, A, *spokes)} and",
        f"  {per_circle(sprouts, T, *spokes)}; the bed generator {per_circle(bed, A, *spokes)} and {per_circle(bed, T, *spokes)}. On the 1.2 mm circle that is",
        f"  {count(sprouts, A, *spokes, OUTER) / real_count(A, *spokes, OUTER)[0]:.1f} and {count(sprouts, T, *spokes, OUTER) / real_count(T, *spokes, OUTER)[0]:.1f} times the real number in sprouts and {count(bed, A, *spokes, OUTER) / real_count(A, *spokes, OUTER)[0]:.1f} and {count(bed, T, *spokes, OUTER) / real_count(T, *spokes, OUTER)[0]:.1f} times in the bed generator",
        f"  ({zc(sprouts, A, *spokes, OUTER):+.1f} and {zc(sprouts, T, *spokes, OUTER):+.1f}; {zc(bed, A, *spokes, OUTER):+.1f} and {zc(bed, T, *spokes, OUTER):+.1f} SDs between pictures).",
        f"- Bright lines at or above half the plateau (`mycount.py`, T 0.50): real {real_circles(A, *lines)} and",
        f"  {real_circles(T, *lines)}; sprouts {per_circle(sprouts, A, *lines)} and {per_circle(sprouts, T, *lines)}; the bed generator",
        f"  {per_circle(bed, A, *lines)} and {per_circle(bed, T, *lines)}: on the 1.2 mm circle {count(sprouts, A, *lines, OUTER) / real_count(A, *lines, OUTER)[0]:.1f} and {count(sprouts, T, *lines, OUTER) / real_count(T, *lines, OUTER)[0]:.1f} times the real number in sprouts,",
        f"  {count(bed, A, *lines, OUTER) / real_count(A, *lines, OUTER)[0]:.1f} and {count(bed, T, *lines, OUTER) / real_count(T, *lines, OUTER)[0]:.1f} times in the bed generator.",
        "- The two networks against each other. Continuity measures in which they differ by more than twice the SD",
        f"  of one acquisition on both devices and in the same direction: in form VL {'; '.join(apart_vl) or 'none'}; in form VLB",
        f"  {'; '.join(apart_vlb) or 'none'}.",
        "",
        "**Pictures of the probes** (no drawn vessel under 15 um, no bed of the nerve fibre layer)",
        "",
        f"- Closed share at equal length: the probe of sprouts {both(sprouts_probe, CLOSED)} ({sds(sprouts_probe, CLOSED)} SDs), that of the bed",
        f"  generator {both(bed_probe, CLOSED)} ({sds(bed_probe, CLOSED)} SDs); with trains {both(sprouts_probe, CLOSED, 'VLB')} ({sds(sprouts_probe, CLOSED, 'VLB')} SDs) and",
        f"  {both(bed_probe, CLOSED, 'VLB')} ({sds(bed_probe, CLOSED, 'VLB')} SDs). Real: {reals(CLOSED)}.",
        f"- The cut: {both(sprouts_probe, CUT)}; {both(bed_probe, CUT)} (real {reals(CUT)}). Rater's share: {both(sprouts_probe, RATER)}; {both(bed_probe, RATER)}.",
        f"  Beading: {both(sprouts_probe, BEAD)}; {both(bed_probe, BEAD)}. Tracer's free ends: {both(sprouts_probe, ENDS)}; {both(bed_probe, ENDS)}. In these four",
        f"  rows the largest distance of a probe from the real median is {probes_z:.1f} SDs between eyes.",
        f"- Links at 14 mm/mm2: {both(sprouts_probe, LINKS)} in the probe of sprouts ({sds(sprouts_probe, LINKS)} SDs: fewer than real now) and",
        f"  {both(bed_probe, LINKS)} in that of the bed generator ({sds(bed_probe, LINKS)} SDs). Largest piece: {both(sprouts_probe, PIECE)}; {both(bed_probe, PIECE)}",
        f"  ({sds(sprouts_probe, PIECE)}; {sds(bed_probe, PIECE)} SDs). Length of line at 0.5 W: {both(sprouts_probe, BRIGHT)}; {both(bed_probe, BRIGHT)} ({sds(sprouts_probe, BRIGHT)}; {sds(bed_probe, BRIGHT)} SDs).",
        f"- Alignment: {both(sprouts_probe, ALIGN)} in the probe of sprouts ({sds(sprouts_probe, ALIGN)} SDs), {both(bed_probe, ALIGN)} in that of the bed",
        f"  generator ({sds(bed_probe, ALIGN)} SDs); with trains {both(sprouts_probe, ALIGN, 'VLB')} and {both(bed_probe, ALIGN, 'VLB')}. What is left of the bed generator keeps",
        "  its strands across each other; what is left of sprouts lies near no order, above it in form VL and",
        "  below it with trains. Real pictures lie above it on both devices.",
        f"- Vessels that stand out on the 1.2 mm circle: {count(sprouts_probe, A, *stand, OUTER):.1f} and {count(sprouts_probe, T, *stand, OUTER):.1f} in the probe of sprouts, {count(bed_probe, A, *stand, OUTER):.1f} and {count(bed_probe, T, *stand, OUTER):.1f} in",
        f"  that of the bed generator, against {real_count(A, *stand, OUTER)[0]:.1f} and {real_count(T, *stand, OUTER)[0]:.1f} real ({zc(sprouts_probe, A, *stand, OUTER):+.1f} and {zc(sprouts_probe, T, *stand, OUTER):+.1f}; {zc(bed_probe, A, *stand, OUTER):+.1f} and {zc(bed_probe, T, *stand, OUTER):+.1f} SDs between",
        f"  pictures). The node table has {net(sprouts, 'circles', OUTER, 'of 15 um and more')} drawn pieces of 15 um and more across that circle and {net(sprouts, 'circles', OUTER, 'of 20 um and more')} of 20 um",
        f"  and more. Spokes there: {count(sprouts_probe, A, *spokes, OUTER):.1f} and {count(sprouts_probe, T, *spokes, OUTER):.1f}; {count(bed_probe, A, *spokes, OUTER):.1f} and {count(bed_probe, T, *spokes, OUTER):.1f} (real {real_count(A, *spokes, OUTER)[0]:.1f} and {real_count(T, *spokes, OUTER)[0]:.1f}). So the probe brings the",
        "  closed share to within two SDs between eyes of the real median (within one in sprouts) and leaves the",
        f"  number of vessels that stand out on the outer circle at {min(out_ratio):.1f} to {max(out_ratio):.1f} times the real one. (Whether the",
        "  crossings the counter marks are those drawn pieces was not checked crossing by crossing.)",
        "",
        f"**Network** (the two networks hang on one node table: {'their drawn rows and labels are the same' if same_trees else 'BUT THEIR DRAWN ROWS DIFFER'})",
        "",
        f"- Drawn length in the slab by lumen (under 12 / 12 to 15 / 15 to 20 / 20 to 25 / 25 um and more): {slab(sprouts)}",
        f"  mm/mm2; {net(sprouts, 'slab', 'drawn_under_15_mm_per_mm2'):.2f} of {net(sprouts, 'slab', 'drawn_mm_per_mm2'):.2f} mm/mm2 are under 15 um. Beside them {net(sprouts, 'slab', 'capillaries_mm_per_mm2'):.1f} (sprouts) and {net(bed, 'slab', 'capillaries_mm_per_mm2'):.1f} (bed generator)",
        f"  mm/mm2 of capillaries of the three beds within the slab and {net(sprouts, 'slab', 'nerve_fibre_bed_mm_per_mm2'):.1f} and {net(bed, 'slab', 'nerve_fibre_bed_mm_per_mm2'):.1f} of the bed of the nerve fibre layer.",
        f"- Drawn pieces across the circles of 0.6 / 0.8 / 1.0 / 1.2 mm: {crossing(sprouts, 'all')}; of 15 um and more",
        f"  {crossing(sprouts, 'of 15 um and more')}; of 20 um and more {crossing(sprouts, 'of 20 um and more')}; of 25 um and more {crossing(sprouts, 'of 25 um and more')}.",
        f"- Supplying vessels of 20 um and more into the field: {net(sprouts, 'branching', 'both', 'vessels_of_20um_and_more_into_the_field')}, of them {art(sprouts, 'vessels_of_20um_and_more_into_the_field')} arterial (published: about 9 pairs supply",
        f"  the parafovea, 7 pairs are obvious on a scan; from abstracts). Along 1.2 mm of a supplying arteriole: {art(sprouts, 'drawn_side_branches_per_mm'):.1f}",
        f"  drawn side branches per mm; {art(sprouts, 'all_that_leaves_per_mm'):.1f} (sprouts) and {art(bed, 'all_that_leaves_per_mm'):.1f} (bed generator) vessels of any kind that leave it per mm;",
        f"  {art(sprouts, 'generations_per_1.2mm_drawn_forks'):.1f} forks with a drawn branch and {art(sprouts, 'generations_per_1.2mm_any_fork'):.1f} / {art(bed, 'generations_per_1.2mm_any_fork'):.1f} forks of any kind per 1.2 mm (Yu 2010: about 10",
        f"  generations; what a generation is there is assumed, README 4.3); Strahler order dropped along the course {art(sprouts, 'orders_dropped_drawn_mean'):.1f},",
        f"  order at entry {art(sprouts, 'order_at_entry_drawn_mean'):.1f} among drawn vessels and {art(sprouts, 'order_at_entry_all_of_the_kind_mean'):.1f} / {art(bed, 'order_at_entry_all_of_the_kind_mean'):.1f} with the networks' own arterioles (Yu 2010: 3.5",
        "  orders).",
        f"- Labels at the cut of 15 um of average lumen: kept length {net(sprouts, 'labels', 'kept_length_mm_per_mm2'):.2f} mm/mm2 (ROSE-O 4.4), {net(sprouts, 'labels', 'crossings_among_kept')} artery-vein",
        f"  crossings among kept vessels (ROSE-O 17.2 +- 8.4), {net(sprouts, 'labels', 'bifurcations_all_branches_kept')} bifurcations with every branch kept and {net(sprouts, 'labels', 'bifurcations_parent_kept')} with the",
        "  parent kept (ROSE-O 80.5 +- 18.5 marked).",
        f"- Places where the beds hang on drawn arteries: {net(sprouts, 'places', 'arterial', 'per_mm2'):.1f} and {net(bed, 'places', 'arterial', 'per_mm2'):.1f} per mm2, {100 * net(sprouts, 'places', 'arterial', 'share_on_drawn_vessels_under_15um'):.0f} % and {100 * net(bed, 'places', 'arterial', 'share_on_drawn_vessels_under_15um'):.0f} % of them on arteries",
        "  under 15 um of average lumen: both networks are fed through the thin drawn vessels that the probe takes",
        "  away.",
        "",
        "**Flow** (the judge's solve, case A; sprouts first, then the bed generator)",
        "",
        f"- F3 flow per capillary {flow(sprouts, 'F3 flow per capillary within 0.75 mm of the fovea (pL/s, mean per vessel)'):.1f} and {flow(bed, 'F3 flow per capillary within 0.75 mm of the fovea (pL/s, mean per vessel)'):.1f} pL/s (19.9 +- 25 %); mean speed of red cells {flow(sprouts, 'F3 speed of red cells there (mm/s): mean'):.2f} and {flow(bed, 'F3 speed of red cells there (mm/s): mean'):.2f} mm/s",
        "  (tolerance 1.0 to 1.6).",
        f"- F4 SD over mean of capillary speed in the superficial bed {flow(sprouts, 'F4 SD over mean of capillary speed per vessel, superficial bed'):.2f} and {flow(bed, 'F4 SD over mean of capillary speed per vessel, superficial bed'):.2f} (measured 0.50; at most 0.90). F5",
        f"  share of the superficial capillary length below a tenth of the mean speed {flow(sprouts, 'F5 share of the capillary length below a tenth of the mean speed, superficial bed'):.3f} and {flow(bed, 'F5 share of the capillary length below a tenth of the mean speed, superficial bed'):.3f} (at most 0.06).",
        f"  F6 {flow(sprouts, 'F6 speed in the deep bed over that in the two beds above'):.2f} and {flow(bed, 'F6 speed in the deep bed over that in the two beds above'):.2f} (0.7 +- 0.15). F8 {flow(sprouts, 'F8 share of venous roots that give blood to the beds'):.3f} and {flow(bed, 'F8 share of venous roots that give blood to the beds'):.3f} (at most 0.01).",
        f"- F7: the solve needs {flow(sprouts, need):.1f} and {flow(bed, need):.1f} mmHg at the arterial roots (weighted by inflow) where the tree has {flow(sprouts, has):.1f}",
        f"  and {flow(bed, has):.1f}; at {100 * flow(sprouts, below):.0f} % and {100 * flow(bed, below):.0f} % of the roots the tree has less than the solve needs; the highest root needs",
        f"  {flow(sprouts, top):.0f} and {flow(bed, top):.0f} mmHg.",
        f"- The way of the blood from the drawn artery it leaves to the drawn vein it enters: median {sprouts['flow']['ways']['median_mm']:.2f} and {bed['flow']['ways']['median_mm']:.2f} mm,",
        f"  95 % of the blood within {sprouts['flow']['ways']['p95_mm']:.2f} and {bed['flow']['ways']['p95_mm']:.2f} mm, the longest way that carries a millionth of the inflow {sprouts['flow']['ways']['longest_mm']:.2f} and",
        f"  {bed['flow']['ways']['longest_mm']:.2f} mm.",
        "",
        f"**Rules**: three fields of eye 6001 by each builder, a process each: {sprouts['rules']['rows'][field]:,} and {bed['rules']['rows'][field]:,} pieces in the 3 mm",
        f"field proper; differing pieces in a field proper over all comparisons: {sprouts['rules']['rows'][worst]} and {bed['rules']['rows'][worst]}.",
        "",
        "## 4. The table",
        "",
        "Cells of the picture rows: mean of two acquisitions (seeds 1 and 2).",
        "",
        MT.table(cols, titles, brackets=False, spread=True),
        "## 5. The Triton rows at other coefficients of variation of a look",
        "",
        "The experiment's 0.35 takes Triton's three pairs of repeats as independent. The verification derives 0.41",
        "for three pairs of four scans (they share scans) when the spectrum is split in four, and about 0.86 without",
        "a split; what the device does between voxel and export is not known, and the number is to be fitted",
        "together with the overlap constant. Until it is, these columns say which Triton rows hang on it (the same",
        "networks, the same two acquisition seeds; `--cv triton_3mm=VALUE`). At 0.86 the law of a look is still the",
        "chain's (the mean of three independent Weibull variates of that joint CV): a stand-in, not a model of a",
        "device without a split spectrum.",
        "",
        "Continuity measures that the other value moves by more than twice the SD of one acquisition in both",
        "networks and in the same direction, form VL:",
        "",
        f"- 0.35 -> {CVS[0]}: {'; '.join(moved(cv_cols, T, 0, 1, 'VL')[0]) or 'none'}. Not moved so: {', '.join(moved(cv_cols, T, 0, 1, 'VL')[1]) or 'none'}.",
        f"- 0.35 -> {CVS[1]}: {'; '.join(moved(cv_cols, T, 0, 2, 'VL')[0]) or 'none'}. Not moved so: {', '.join(moved(cv_cols, T, 0, 2, 'VL')[1]) or 'none'}.",
        f"  Not given by every picture: {', '.join(not_given(cv_cols, T, 'VL')) or 'none'} (the cut that leaves 14 mm/mm2 then lies below 0.3 W).",
        "",
        MT.table(cv_cols, cv_titles, parts=("pictures",), devices=(T,), brackets=False, spread=True),
        "## 6. The AngioVue rows at other overlap constants",
        "",
        "The AngioVue's coefficient of variation of a look (0.60) holds on a real complex volume (0.61 to 0.64 with",
        "four bands), so its rows do not hang on that number as Triton's do. Its overlap constant (0.32, the chain's",
        "start value) is the number the verification asks to be fitted again. These columns are a sensitivity and no",
        "fit: the same networks and acquisition seeds, form VL, at a quarter less and a quarter more",
        "(`--overlap angiovue_3mm=VALUE`). A smaller constant makes a lone capillary brighter against a wide vessel.",
        "",
        "Continuity measures that the other value moves by more than twice the SD of one acquisition in both",
        "networks and in the same direction:",
        "",
        f"- 0.32 -> {OVERLAPS[0]}: {'; '.join(moved(b_cols, A, 1, 0, 'VL')[0]) or 'none'}. Not moved so: {', '.join(moved(b_cols, A, 1, 0, 'VL')[1]) or 'none'}.",
        f"- 0.32 -> {OVERLAPS[1]}: {'; '.join(moved(b_cols, A, 1, 2, 'VL')[0]) or 'none'}. Not moved so: {', '.join(moved(b_cols, A, 1, 2, 'VL')[1]) or 'none'}.",
        "",
        MT.table(b_cols, b_titles, parts=("pictures",), devices=(A,), brackets=False, spread=True).split("### Pictures: superficial slab, AngioVue 3 mm, form VLB")[0],
        "## 7. What this table cost",
        "",
        "Seconds of the four runs of section 4 (`--final`: two acquisitions per device and form; one process, one",
        f"thread, nice 15, load average about 4): {'; '.join(f'{label} {seconds[name][whole]:.0f}' for (name, _), label in zip(COLUMNS, ('sprouts 6001', 'its probe', 'the bed generator', 'its probe')))}.",
        f"Of the first: pictures {seconds['sprouts_6001']['pictures angiovue_3mm']:.0f} (AngioVue) and {seconds['sprouts_6001']['pictures triton_3mm']:.0f} (Triton), network {seconds['sprouts_6001']['network']:.0f}, flow {seconds['sprouts_6001']['flow']:.0f}, rule test {seconds['sprouts_6001']['rules']:.0f}.",
        f"Peak memory {max(load(name)['peak_memory_mb'] for name, _ in COLUMNS)} MB.",
    ]
    text = "\n".join(t) + "\n"
    (P.HARNESS / "start_table.md").write_text(text)
    print(f"{P.HARNESS / 'start_table.md'}: {len(text.splitlines())} lines")


if __name__ == "__main__":
    main()
