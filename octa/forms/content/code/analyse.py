"""Tables of stage 3 from out/regions.jsonl (and out/networks.jsonl).

    run.sh analyse.py regions     the curve and the other statistics of the real regions beside the fovea and of
                                  their hand layouts with lines added and removed, per instrument; the length of
                                  layout at which each statistic of the renderings equals the real one
    run.sh analyse.py planted     the same reading on the planted truths: what comes back
    run.sh analyse.py networks    the regions of the networks beside the real regions

"The length at which a statistic is met": the mean of the statistic over the regions, as a function of the mean
length of line in the layouts (mm/mm2; -25 % ... +100 %), joined by straight lines; x* is where it equals the mean
of the target pictures. Its interval: the regions drawn again with replacement (the same regions for target and
renderings), 2.5th to 97.5th percentile of x* over 1000 draws. Every statistic stands by itself; there is no sum.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import content as K  # noqa: E402

GRID = ("less25", "less10", "base", "add10", "add25", "add50", "add100")
OTHER = ("tracer_mm", "precision_1px", "precision_2px", "recall_1px", "recall_2px", "tracer_only_mm", "hand_only_mm", "share_away_over_0.25", "level_away_from_lines", "floor_level", "floor_grain", "W")
STATS = K.KEYS + OTHER


def rows_of(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []


def table(rows: list[dict], keys: list[str], **where) -> dict:
    """{stat: array over `keys`} of the rows that match `where` (one row per key, else NaN)."""
    pick = {r["key"]: r for r in rows if all(r.get(k) == v for k, v in where.items())}
    return {s: np.array([pick[k].get(s, np.nan) if k in pick and pick[k].get(s) is not None else np.nan for k in keys], dtype=float) for s in STATS + ("line_mm",)}


def crossing(x: np.ndarray, y: np.ndarray, target: float) -> tuple[float, str]:
    """Where the broken line through (x, y), x rising, equals `target`: (x*, note). If it never does: the end of
    the range on whose side the target lies, with the note "below" or "above" (of the range of x), or NaN with
    "not monotone" when the statistic does not move one way over the range."""
    if not np.isfinite(target) or not np.isfinite(y).all():
        return float("nan"), "missing"
    rising = y[-1] >= y[0]
    d = y - target
    sign = np.sign(d)
    change = np.nonzero(sign[:-1] * sign[1:] <= 0)[0]
    if len(change) == 0:
        low_side = (target < y.min()) if rising else (target > y.max())
        return (float(x[0]), "below") if low_side else (float(x[-1]), "above")
    out = []
    for i in change:
        t = d[i] / (d[i] - d[i + 1]) if d[i] != d[i + 1] else 0.0
        out.append(x[i] + t * (x[i + 1] - x[i]))
    return float(np.mean(out)), ("" if len(out) == 1 or np.ptp(out) < 0.2 * np.ptp(x) else "several")


def met_at(target: dict, grid: dict, stat: str, index: np.ndarray) -> tuple[float, str]:
    x = np.array([np.nanmean(grid[c]["line_mm"][index]) for c in GRID])
    y = np.array([np.nanmean(grid[c][stat][index]) for c in GRID])
    return crossing(x, y, float(np.nanmean(target[stat][index])))


def reading(target: dict, grid: dict, n: int, draws: int = 1000, seed: int = 1) -> dict:
    """Per statistic: x* with its interval, and the means behind it."""
    rng = np.random.default_rng(seed)
    everyone = np.arange(n)
    index = rng.integers(0, n, (draws, n))
    xb = np.stack([np.nanmean(grid[c]["line_mm"][index], axis=1) for c in GRID], axis=1)  # draws x cases
    out = {}
    for stat in STATS:
        x_star, note = met_at(target, grid, stat, everyone)
        yb = np.stack([np.nanmean(grid[c][stat][index], axis=1) for c in GRID], axis=1)
        tb = np.nanmean(target[stat][index], axis=1)
        boot = np.array([crossing(xb[i], yb[i], float(tb[i]))[0] for i in range(draws)])
        y = [float(np.nanmean(grid[c][stat])) for c in GRID]
        paired = grid["base"][stat] - target[stat]
        out[stat] = {"target": float(np.nanmean(target[stat])), "rendered": dict(zip(GRID, y)), "x_star": x_star, "note": note, "interval": [float(np.nanpercentile(boot, 2.5)), float(np.nanpercentile(boot, 97.5))],
                     "base_minus_target": float(np.nanmean(paired)), "se": float(np.nanstd(paired, ddof=1) / np.sqrt(np.isfinite(paired).sum()))}  # fmt: skip
    return out


def beside(rows: list[dict], part: str | None = None) -> list[str]:
    keys = sorted({r["key"] for r in rows if not r["on_fovea"] and (part is None or r["part"] == part)}, key=int)
    return keys


def fmt(v: float, digits: int = 2) -> str:
    return "n/a" if v is None or not np.isfinite(v) else f"{v:.{digits}f}"


def show(read: dict, x: list[float], title: str, stats: tuple = STATS) -> list[str]:
    lines = [f"### {title}", "", "| statistic | target | " + " | ".join(f"{c} ({v:.1f})" for c, v in zip(GRID, x)) + " | met at mm/mm2 [95 %] | base - target (SE) |", "|---|---|" + "---|" * len(GRID) + "---|---|"]
    for s in stats:
        r = read[s]
        d = 3 if s.startswith(("precision", "recall", "share", "level", "floor")) else 2
        note = f" ({r['note']} the range)" if r["note"] in ("below", "above") else (f" ({r['note']})" if r["note"] else "")
        lines.append(f"| {s} | {fmt(r['target'], d)} | " + " | ".join(fmt(r["rendered"][c], d) for c in GRID) + f" | {fmt(r['x_star'], 1)}{note} [{fmt(r['interval'][0], 1)}, {fmt(r['interval'][1], 1)}] | {r['base_minus_target']:+.{d}f} ({r['se']:.{d}f}) |")
    return lines + [""]


def regions() -> None:
    rows = rows_of(K.OUT / "regions.jsonl")
    result, text = {}, []
    for part in (None, "fit", "check"):
        keys = beside(rows, part)
        real = table(rows, keys, role="real")
        name = {None: "all 24 regions beside the fovea", "fit": "fit part (regions 1 to 21 beside the fovea)", "check": "check part (regions 22 to 30 beside the fovea)"}[part]
        for inst in K.INSTRUMENT:
            grid = {c: table(rows, keys, role="render", kind="hand_w", case=c, instrument=inst, floor="export", rep=0) for c in GRID}
            if not np.isfinite(grid["add100"]["L0.20"]).all():
                continue
            read = reading(real, grid, len(keys))
            x = [float(np.nanmean(grid[c]["line_mm"])) for c in GRID]
            result[f"{name} | {inst}"] = {"regions": keys, "layout_mm_per_mm2": dict(zip(GRID, x)), "statistics": read}
            text += show(read, x, f"real pictures against their hand layouts with lines removed and added: {name}, instrument {inst} ({len(keys)} regions)")
    (K.OUT / "analysis_regions.json").write_text(json.dumps(result, indent=1) + "\n")
    (K.OUT / "analysis_regions.md").write_text("\n".join(text) + "\n")
    print("\n".join(text))


def planted() -> None:
    rows = rows_of(K.OUT / "regions.jsonl")
    keys = beside(rows)
    result, text = {}, []
    names = sorted({r["case"] for r in rows if r["role"] == "truth"})
    short = ("L0.20", "L0.30", "L0.40", "L0.50", "L0.60", "tracer_mm", "precision_1px", "precision_2px", "recall_1px", "tracer_only_mm", "hand_only_mm", "share_away_over_0.25", "level_away_from_lines", "floor_level")
    for name in names:
        truth = table(rows, keys, role="truth", case=name)
        planted_mm = float(np.nanmean(truth["line_mm"]))
        text += [f"### planted: {name}; its layouts hold {planted_mm:.1f} mm/mm2", "", "| statistic | " + " | ".join(f"read with {i}" for i in K.INSTRUMENT) + " |", "|---|" + "---|" * len(K.INSTRUMENT)]
        per = {}
        for inst in K.INSTRUMENT:
            grid = {c: table(rows, keys, role="render", kind="hand_w", case=c, instrument=inst, floor="export", rep=0) for c in GRID}
            per[inst] = reading(truth, grid, len(keys), draws=400)
        for s in short:
            cells = []
            for inst in K.INSTRUMENT:
                r = per[inst][s]
                note = {"below": "<", "above": ">"}.get(r["note"], "")
                inside = r["interval"][0] - 1e-9 <= planted_mm <= r["interval"][1] + 1e-9
                cells.append(f"{note}{fmt(r['x_star'], 1)} [{fmt(r['interval'][0], 1)}, {fmt(r['interval'][1], 1)}]{'' if inside else ' MISS'}")
            text.append(f"| {s} | " + " | ".join(cells) + " |")
        text.append("")
        result[name] = {"planted_mm_per_mm2": planted_mm, "read": per}
    (K.OUT / "analysis_planted.json").write_text(json.dumps(result, indent=1) + "\n")
    (K.OUT / "analysis_planted.md").write_text("\n".join(text) + "\n")
    print("\n".join(text))




# ----------------------------------------------------------------------------- networks

NET_STATS = K.KEYS + ("tracer_mm", "tracer_ends_per_mm", "floor_level", "floor_grain", "W")
# family -> (members in the order of what they hold, eyes): every member is read on the same eyes
FAMILIES = {"with the nerve-fibre bed, four eyes": (("thin20", "thin25", "thin30", "as_is"), ("6001", "6002", "6003", "6004")),
            "with the nerve-fibre bed, eyes 6001 and 6002": (("thin10", "thin15", "thin20", "thin25", "thin30", "as_is"), ("6001", "6002")),
            "without the nerve-fibre bed, eyes 6001 and 6002": (("thin10_no_nfl", "thin15_no_nfl", "thin20_no_nfl", "thin25_no_nfl", "thin30_no_nfl", "no_nfl"), ("6001", "6002"))}


def networks() -> None:
    rows = rows_of(K.OUT / "networks.jsonl")
    reg = rows_of(K.OUT / "regions.jsonl")
    keys = beside(reg)
    real = {s: np.array([r[s] for r in reg if r["role"] == "real" and r["key"] in keys], dtype=float) for s in NET_STATS}
    base = {inst: {s: np.array([r[s] for r in reg if r["role"] == "render" and r["kind"] == "hand_w" and r["case"] == "base" and r["instrument"] == inst and r["floor"] == "export" and r["rep"] == 0 and r["key"] in keys], dtype=float)
                   for s in NET_STATS} for inst in K.INSTRUMENT}  # fmt: skip
    variants = list(dict.fromkeys(r["variant"] for r in rows))
    result, text = {"real": {s: [float(real[s].mean()), float(real[s].std(ddof=1) / np.sqrt(len(real[s])))] for s in NET_STATS}}, []
    held_keys = ("all", "superficial_capillaries", "superficial_capillaries_3d", "nerve_fibre_capillaries", "drawn_vessels", "other")
    text += ["### what the regions of the networks hold (mm/mm2, projected; mean of the regions)", "", "| variant | regions | all in the slab | superficial capillaries (in three dimensions) | nerve-fibre capillaries | drawn vessels | other | chains taken | new blind ends |", "|---|---|---|---|---|---|---|---|---|"]
    held = {}
    for v in variants:
        sel = [r for r in rows if r["variant"] == v and r["instrument"] == rows[0]["instrument"]]
        held[v] = {k: float(np.mean([r["held"][k] for r in sel])) for k in held_keys}
        thin = [r["thinning"] for r in sel if r["thinning"]]
        chains_taken = int(np.mean([t["chains_taken"] for t in thin])) if thin else 0
        blind = int(np.sum([t["new_blind_ends"] for t in thin]) / 4) if thin else 0
        text.append(f"| {v} | {len(sel)} | {held[v]['all']:.1f} | {held[v]['superficial_capillaries']:.1f} ({held[v]['superficial_capillaries_3d']:.1f}) | {held[v]['nerve_fibre_capillaries']:.1f} | {held[v]['drawn_vessels']:.1f} | {held[v]['other']:.1f} | {chains_taken} | {blind} |")
    text.append("")
    result["held"] = held
    rng = np.random.default_rng(3)
    for inst in K.INSTRUMENT:
        per = {v: {s: np.array([r[s] for r in rows if r["variant"] == v and r["instrument"] == inst], dtype=float) for s in NET_STATS} for v in variants}
        per = {v: d for v, d in per.items() if len(d["W"])}
        if not per:
            continue
        cols = list(per)
        text += [f"### regions of the networks beside the real regions, instrument {inst} (mean; in brackets the difference to real over its standard error)", "",
                 "| statistic | real (24) | hand layout rendered | " + " | ".join(f"{v} ({held[v]['all']:.0f})" for v in cols) + " |", "|---|---|---|" + "---|" * len(cols)]  # fmt: skip
        result[inst] = {}
        for s in NET_STATS:
            d = 3 if s.startswith("floor") else (1 if s == "W" else 2)
            m_real, se_real = real[s].mean(), real[s].std(ddof=1) / np.sqrt(len(real[s]))
            cells = []
            result[inst][s] = {}
            for v in cols:
                y = per[v][s]
                se = y.std(ddof=1) / np.sqrt(len(y))
                z = (y.mean() - m_real) / np.hypot(se, se_real)
                cells.append(f"{y.mean():.{d}f} ({z:+.1f})")
                result[inst][s][v] = {"mean": float(y.mean()), "se": float(se), "z": float(z), "n": int(len(y))}
            b = base[inst][s]
            text.append(f"| {s} | {m_real:.{d}f} | {b.mean():.{d}f} | " + " | ".join(cells) + " |")
        text.append("")
        # at what held length each statistic of a family equals the real one
        for fam, (members, eyes) in FAMILIES.items():
            fam_rows = {m: [r for r in rows if r["variant"] == m and r["instrument"] == inst and r["eye"] in eyes] for m in members}
            if not all(fam_rows.values()):
                continue
            x = np.array([np.mean([r["held"]["all"] for r in fam_rows[m]]) for m in members])
            fam_stat = {m: {s: np.array([r[s] for r in fam_rows[m]], dtype=float) for s in NET_STATS} for m in members}
            result[inst][f"met_at | {fam}"] = {"held": dict(zip(members, x.tolist()))}
            cells = []
            for s in NET_STATS:
                xs, n = crossing(x, np.array([fam_stat[m][s].mean() for m in members]), float(real[s].mean()))
                boot = []
                for _ in range(600):
                    ir = rng.integers(0, len(real[s]), len(real[s]))
                    ys = [fam_stat[m][s][rng.integers(0, len(fam_stat[m][s]), len(fam_stat[m][s]))].mean() for m in members]
                    boot.append(crossing(x, np.array(ys), float(real[s][ir].mean()))[0])
                lo, hi = float(np.nanpercentile(boot, 2.5)), float(np.nanpercentile(boot, 97.5))
                result[inst][f"met_at | {fam}"][s] = {"x_star": xs, "note": n, "interval": [lo, hi]}
                if s in ("L0.20", "L0.30", "L0.40", "L0.50", "L0.60", "tracer_mm", "floor_level", "floor_grain"):
                    cells.append(f"{s} {('<' if n == 'below' else '>' if n == 'above' else '')}{xs:.1f} [{lo:.1f}, {hi:.1f}]")
            text += [f"met at (mm/mm2 of everything in the slab; members hold {', '.join(f'{v:.1f}' for v in x)}), family {fam}, instrument {inst}: " + "; ".join(cells), ""]
    (K.OUT / "analysis_networks.json").write_text(json.dumps(result, indent=1) + "\n")
    (K.OUT / "analysis_networks.md").write_text("\n".join(text) + "\n")
    print("\n".join(text))


def extras() -> None:
    """The variations (thin lumens shifted, added lines of other lumens and lengths, doubled lines, other floors,
    a second seed, one lumen for every thin line) on the regions beside the fovea that have every row: means, and
    the length that each counter reads on the grid of the same instrument."""
    rows = rows_of(K.OUT / "regions.jsonl")
    inst = "D17 fitted"
    cases = [("hand_w", "base", "export", 0, "hand layout"), ("hand_w", "base+1um", "export", 0, "thin lumens + 1 um"), ("hand_w", "base-1um", "export", 0, "thin lumens - 1 um"),
             ("hand_w", "add25", "export", 0, "+25 % at 6.5 um"), ("hand_w", "add50", "export", 0, "+50 % at 6.5 um"), ("hand_w", "add100", "export", 0, "+100 % at 6.5 um"),
             ("hand_w", "add50@4.5", "export", 0, "+50 % at 4.5 um"), ("hand_w", "add100@4.5", "export", 0, "+100 % at 4.5 um"),
             ("hand_w", "add50@3.5", "export", 0, "+50 % at 3.5 um"), ("hand_w", "add100@3.5", "export", 0, "+100 % at 3.5 um"), ("hand_w", "dup50", "export", 0, "a second capillary under 50 % of the lines"),
             ("hand_w", "dup100", "export", 0, "a second capillary under every line"), ("hand_w", "base", "flat", 0, "hand layout, floor without growth"), ("hand_w", "base", "none", 0, "hand layout, no floor"),
             ("hand_w", "add25", "flat", 0, "+25 %, floor without growth"), ("hand_w", "add25", "none", 0, "+25 %, no floor")]  # fmt: skip
    keys = beside(rows)
    have = [k for k in keys if all(any(r["key"] == k and r["role"] == "render" and r["kind"] == kind and r["case"] == case and r["instrument"] == inst and r["floor"] == floor and r["rep"] == rep for r in rows) for kind, case, floor, rep, _ in cases)]
    if not have:
        print("no region has every extra row yet")
        return
    real = table(rows, have, role="real")
    grid = {c: table(rows, have, role="render", kind="hand_w", case=c, instrument=inst, floor="export", rep=0) for c in GRID}
    everyone = np.arange(len(have))
    show_stats = ("L0.20", "L0.40", "L0.50", "tracer_mm", "precision_1px", "tracer_only_mm", "hand_only_mm", "share_away_over_0.25", "floor_level", "floor_grain", "W")
    read_stats = ("L0.20", "tracer_only_mm", "precision_1px", "share_away_over_0.25", "floor_level", "L0.40")
    text = [f"### variations on {len(have)} regions beside the fovea, instrument {inst}: means, and (last columns) the length in mm/mm2 that a counter reads on the grid of the same instrument", "",
            "| case | line in the layout | " + " | ".join(show_stats) + " | " + " | ".join("reads: " + s for s in read_stats) + " |", "|---|---|" + "---|" * (len(show_stats) + len(read_stats))]  # fmt: skip
    result = {"regions": have, "cases": {}}

    def line(name: str, t: dict, held: float | None) -> None:
        cells = [fmt(float(np.nanmean(t[s])), 3 if s.startswith(("precision", "share", "floor")) else 2) for s in show_stats]
        reads = []
        for s in read_stats:
            xs, note = met_at(t, grid, s, everyone)
            reads.append(("<" if note == "below" else ">" if note == "above" else "") + fmt(xs, 1))
        text.append(f"| {name} | {fmt(held, 1) if held is not None else ''} | " + " | ".join(cells) + " | " + " | ".join(reads) + " |")
        result["cases"][name] = {"line_mm": held, **{s: float(np.nanmean(t[s])) for s in show_stats}, "reads": dict(zip(read_stats, reads))}

    line("real pictures", real, None)
    for kind, case, floor, rep, name in cases:
        t = table(rows, have, role="render", kind=kind, case=case, instrument=inst, floor=floor, rep=rep)
        line(name, t, float(np.nanmean(t["line_mm"])))
    # the real pictures read on a grid rendered with 0.2 px more smoothing after the merge
    blur_keys = [k for k in keys if all(any(r["key"] == k and r["role"] == "render" and r["kind"] == "hand_w" and r["case"] == c and r["instrument"] == inst and r["floor"] == "blur" for r in rows) for c in GRID)]
    if blur_keys:
        real_b = table(rows, blur_keys, role="real")
        sharp = reading(real_b, {c: table(rows, blur_keys, role="render", kind="hand_w", case=c, instrument=inst, floor="export", rep=0) for c in GRID}, len(blur_keys))
        blurred = reading(real_b, {c: table(rows, blur_keys, role="render", kind="hand_w", case=c, instrument=inst, floor="blur", rep=0) for c in GRID}, len(blur_keys))
        text += ["", f"### the real pictures of {len(blur_keys)} regions read on the grid of {inst} as fitted and with 0.2 px more smoothing after the merge", "",
                 "| statistic | real | hand layout rendered, as fitted | with more smoothing | met at, as fitted [95 %] | met at, with more smoothing [95 %] |", "|---|---|---|---|---|---|"]  # fmt: skip
        for s_ in ("L0.20", "L0.30", "L0.40", "L0.50", "tracer_mm", "precision_1px", "tracer_only_mm", "hand_only_mm", "share_away_over_0.25", "floor_level", "floor_grain"):
            d = 3 if s_.startswith(("precision", "share", "floor")) else 2
            a, b = sharp[s_], blurred[s_]
            mark = lambda r: ("<" if r["note"] == "below" else ">" if r["note"] == "above" else "") + f"{fmt(r['x_star'], 1)} [{fmt(r['interval'][0], 1)}, {fmt(r['interval'][1], 1)}]"  # noqa: E731
            text.append(f"| {s_} | {fmt(a['target'], d)} | {fmt(a['rendered']['base'], d)} | {fmt(b['rendered']['base'], d)} | {mark(a)} | {mark(b)} |")
        result["more_smoothing"] = {"regions": blur_keys, "as_fitted": sharp, "with_0.2_px_more": blurred}
    (K.OUT / "analysis_extras.json").write_text(json.dumps(result, indent=1) + "\n")
    (K.OUT / "analysis_extras.md").write_text("\n".join(text) + "\n")
    print("\n".join(text))


if __name__ == "__main__":
    {"regions": regions, "planted": planted, "networks": networks, "extras": extras}[sys.argv[1]]()
