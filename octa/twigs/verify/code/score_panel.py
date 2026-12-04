"""Verification, part 2: the blind panel scored from the key and the two ratings files, with my own code.

    run.sh verify/code/score_panel.py  -> verify/work/panel_scores.json, printed tables

Scores by group and rater (p_real, vessels, bed), by design inside the simulated groups, exact permutation
tests of every pair of simulated groups (stratified by design), agreement of the raters, the words of the
reasons by group, and what in the files themselves differs between the groups (bytes, PNG chunks, grey
statistics, borders, histogram, noise).
"""
from __future__ import annotations

import itertools
import json
import re
import struct
import zlib
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent.parent
OUT = ROOT / "verify" / "work" / "panel_scores.json"
GROUPS = ("real", "T0", "rule A", "rule B")


def chunks(path: Path) -> list[tuple[str, int]]:
    data = path.read_bytes()
    assert data[:8] == b"\x89PNG\r\n\x1a\n"
    out, pos = [], 8
    while pos < len(data):
        (length,), kind = struct.unpack(">I", data[pos : pos + 4]), data[pos + 4 : pos + 8].decode()
        out.append((kind, length))
        pos += 12 + length
    return out


def idat_settings(path: Path) -> dict:
    """Compression level byte of the zlib stream and the PNG filter types used per row."""
    data = path.read_bytes()
    pos, raw = 8, b""
    while pos < len(data):
        (length,), kind = struct.unpack(">I", data[pos : pos + 4]), data[pos + 4 : pos + 8]
        if kind == b"IDAT":
            raw += data[pos + 8 : pos + 8 + length]
        pos += 12 + length
    plain = zlib.decompress(raw)
    filters = np.frombuffer(plain, dtype=np.uint8).reshape(320, 321)[:, 0]
    return {"zlib_header": raw[:2].hex(), "filters": {int(k): int(v) for k, v in zip(*np.unique(filters, return_counts=True))}}


def picture_stats(img: np.ndarray) -> dict:
    f = img.astype(float)
    hist = np.bincount(img.ravel(), minlength=256)
    lap = f[1:-1, 1:-1] * 4 - f[:-2, 1:-1] - f[2:, 1:-1] - f[1:-1, :-2] - f[1:-1, 2:]
    rows, cols = f.mean(1), f.mean(0)
    # row-to-row and column-to-column jitter of the means (scan structure), and 8 x 8 blockiness (JPEG history)
    dr, dc = np.abs(np.diff(f, axis=0)).mean(1), np.abs(np.diff(f, axis=1)).mean(0)
    block_r = dr[7::8].mean() / np.delete(dr, np.arange(7, len(dr), 8)).mean()
    block_c = dc[7::8].mean() / np.delete(dc, np.arange(7, len(dc), 8)).mean()
    return {
        "mean": float(f.mean()), "sd": float(f.std()), "median": float(np.median(f)), "p01": float(np.percentile(f, 1)), "p99": float(np.percentile(f, 99)),
        "share_0": float(hist[0] / img.size), "share_255": float(hist[255] / img.size), "max": int(img.max()), "min": int(img.min()),
        "empty_levels": int((hist[1:255] == 0).sum()), "odd_over_even": float(hist[1::2].sum() / max(hist[0::2].sum(), 1)),
        "laplacian_sd": float(lap.std()), "row_mean_sd": float(rows.std()), "col_mean_sd": float(cols.std()),
        "row_step_sd": float(np.diff(rows).std()), "col_step_sd": float(np.diff(cols).std()),
        "border_cols_over_next": float((f[:, 0].mean() + f[:, -1].mean()) / (f[:, 1].mean() + f[:, -2].mean())),
        "border_rows_over_next": float((f[0].mean() + f[-1].mean()) / (f[1].mean() + f[-2].mean())),
        "border_col_step": float(0.5 * (np.abs(f[:, 0] - f[:, 1]).mean() + np.abs(f[:, -1] - f[:, -2]).mean()) / np.abs(np.diff(f[:, 2:-2], axis=1)).mean()),
        "border_row_step": float(0.5 * (np.abs(f[0] - f[1]).mean() + np.abs(f[-1] - f[-2]).mean()) / np.abs(np.diff(f[2:-2], axis=0)).mean()),
        "blockiness_rows": float(block_r), "blockiness_cols": float(block_c),
    }


def permutation_p(a: np.ndarray, b: np.ndarray, strata_a: list, strata_b: list) -> float:
    """Two-sided exact permutation test of the difference of means, labels permuted within strata."""
    values = np.r_[a, b]
    strata = list(strata_a) + list(strata_b)
    labels = np.r_[np.ones(len(a), bool), np.zeros(len(b), bool)]
    names = sorted(set(strata))
    index = [np.array([i for i, s in enumerate(strata) if s == n]) for n in names]
    counts = [int(labels[ix].sum()) for ix in index]
    observed = abs(values[labels].mean() - values[~labels].mean())
    hit = total = 0
    for combo in itertools.product(*[itertools.combinations(range(len(ix)), k) for ix, k in zip(index, counts)]):
        lab = np.zeros(len(values), bool)
        for ix, chosen in zip(index, combo):
            lab[ix[list(chosen)]] = True
        total += 1
        hit += abs(values[lab].mean() - values[~lab].mean()) >= observed - 1e-12
    return hit / total


def main() -> None:
    key = json.loads((ROOT / "key" / "key.json").read_text())["tiles"]
    raters = {p.stem: {r["tile"]: r for r in json.loads(p.read_text())} for p in sorted((ROOT / "ratings").glob("rater_*.json"))}
    tiles = sorted(key)
    assert all(set(r) == set(tiles) for r in raters.values()), "a rater did not rate every tile of the key"
    out = {"tiles": len(tiles), "raters": list(raters), "scores": {}, "tests": {}, "files": {}}

    print("== Scores by group and rater: mean (SD) [range]; 8 tiles per group")
    for rater, rows in raters.items():
        for group in GROUPS:
            mine = [t for t in tiles if key[t]["group"] == group]
            entry = {}
            for q in ("p_real", "vessels", "bed"):
                v = np.array([rows[t][q] for t in mine], float)
                entry[q] = {"mean": float(v.mean()), "sd": float(v.std(ddof=1)), "min": float(v.min()), "max": float(v.max()), "values": v.tolist()}
            out["scores"].setdefault(rater, {})[group] = entry
            print(f"  {rater} {group:7s} " + "  ".join(f"{q} {entry[q]['mean']:5.1f} ({entry[q]['sd']:.1f}) [{entry[q]['min']:.0f} to {entry[q]['max']:.0f}]" for q in entry))
    print("== Simulated groups by design (mean of 4 tiles): p_real / vessels / bed")
    for rater, rows in raters.items():
        for group in GROUPS[1:]:
            for design in ("lobules", "fitted"):
                mine = [t for t in tiles if key[t]["group"] == group and key[t]["design"] == design]
                vals = {q: float(np.mean([rows[t][q] for t in mine])) for q in ("p_real", "vessels", "bed")}
                out["scores"][rater][group][design] = vals
                print(f"  {rater} {group:7s} {design:8s} " + " / ".join(f"{vals[q]:.2f}" for q in vals))
    print("== Differences between simulated groups (mean of the first minus mean of the second), exact permutation p within design")
    for rater, rows in raters.items():
        for g1, g2 in (("rule A", "T0"), ("rule B", "T0"), ("rule B", "rule A")):
            t1 = [t for t in tiles if key[t]["group"] == g1]
            t2 = [t for t in tiles if key[t]["group"] == g2]
            for q in ("p_real", "vessels", "bed"):
                a, b = np.array([rows[t][q] for t in t1], float), np.array([rows[t][q] for t in t2], float)
                p = permutation_p(a, b, [key[t]["design"] for t in t1], [key[t]["design"] for t in t2])
                out["tests"][f"{rater}|{g1} - {g2}|{q}"] = {"difference": float(a.mean() - b.mean()), "p": p}
                print(f"  {rater} {g1} - {g2:7s} {q:8s} {a.mean() - b.mean():+6.2f}   p = {p:.3f}")
    # the two raters pooled (mean of the two per tile)
    print("== Mean of the two raters per tile")
    pooled = {t: {q: float(np.mean([rows[t][q] for rows in raters.values()])) for q in ("p_real", "vessels", "bed")} for t in tiles}
    for g1, g2 in (("rule A", "T0"), ("rule B", "T0"), ("rule B", "rule A")):
        t1 = [t for t in tiles if key[t]["group"] == g1]
        t2 = [t for t in tiles if key[t]["group"] == g2]
        for q in ("p_real", "vessels", "bed"):
            a, b = np.array([pooled[t][q] for t in t1]), np.array([pooled[t][q] for t in t2])
            p = permutation_p(a, b, [key[t]["design"] for t in t1], [key[t]["design"] for t in t2])
            out["tests"][f"pooled|{g1} - {g2}|{q}"] = {"difference": float(a.mean() - b.mean()), "p": p}
            print(f"  pooled {g1} - {g2:7s} {q:8s} {a.mean() - b.mean():+6.2f}   p = {p:.3f}")
    # design effect inside the simulated tiles
    sim = [t for t in tiles if key[t]["group"] != "real"]
    for q in ("p_real", "vessels", "bed"):
        a = np.array([pooled[t][q] for t in sim if key[t]["design"] == "lobules"])
        b = np.array([pooled[t][q] for t in sim if key[t]["design"] == "fitted"])
        p = permutation_p(a, b, [key[t]["group"] for t in sim if key[t]["design"] == "lobules"], [key[t]["group"] for t in sim if key[t]["design"] == "fitted"]) if False else float("nan")
        out["tests"][f"pooled|lobules - fitted|{q}"] = {"difference": float(a.mean() - b.mean()), "lobules": float(a.mean()), "fitted": float(b.mean())}
        print(f"  pooled lobules - fitted {q:8s} {a.mean() - b.mean():+6.2f}  ({a.mean():.2f} against {b.mean():.2f}; 12 tiles each)")
    # agreement
    r = list(raters.values())
    for q in ("p_real", "vessels", "bed"):
        a, b = np.array([r[0][t][q] for t in sim], float), np.array([r[1][t][q] for t in sim], float)
        rank = lambda v: np.argsort(np.argsort(v)).astype(float)
        out["tests"][f"agreement|{q}"] = {"pearson_simulated": float(np.corrcoef(a, b)[0, 1]), "spearman_simulated": float(np.corrcoef(rank(a), rank(b))[0, 1])}
        print(f"  agreement of the two raters on the 24 simulated tiles, {q}: r = {np.corrcoef(a, b)[0, 1]:.2f}, rank r = {np.corrcoef(rank(a), rank(b))[0, 1]:.2f}")
    real_min = min(rows[t]["p_real"] for rows in raters.values() for t in tiles if key[t]["group"] == "real")
    sim_max = max(rows[t]["p_real"] for rows in raters.values() for t in sim)
    out["separation"] = {"lowest_p_real_of_a_real_tile": real_min, "highest_p_real_of_a_simulated_tile": sim_max}
    print(f"  lowest p_real of a real tile {real_min}, highest of a simulated tile {sim_max}")

    print("== Words of the reasons, tiles of a group (of 8) in which a rater uses a word of the family")
    families = {
        "spokes, radial, from every side": r"spoke|radial|from (all|every|both) side|aimed at|fan of",
        "too many, crowded, count of vessels": r"too many|about \d+ (of them|thin|spokes|trunks|vessels)|\d+ (trunks|spokes)|crowd|sixteen|population",
        "straight": r"straight",
        "wavy, knobbly, tortuous, worm, wiry, root": r"wav|knobb|tortuous|worm|wiry|root|meander|wobbl|squiggl|kink",
        "loop, ring of vessels, parallel pair, rejoin, hairpin": r"loop|rejoin|parallel|hairpin|double|closed ring",
        "wide vessel at or round the zone": r"skirt|round the|rim at|past its|passes the|at the rim|under it|bends round|close range|touch|near the fovea|through the cent",
        "taper, thin out (as a merit or its lack)": r"taper|thinning|blunt|club",
        "closed mesh, honeycomb, foam, polygon": r"honeycomb|foam|polygon|mesh|closed cell|froth",
        "web, tangle, felt, filament, haze": r"web|tangle|felt|filament|haz|fuzzy",
        "no scan texture, clean": r"no scan|no grain|clean|no trace|no row|no line",
        "scan lines, grain, motion (present)": r"motion line|full-width|grain|streak|band|artefact|artifact|ragged|jagged",
    }
    out["words"] = {}
    for name, pattern in families.items():
        line = {}
        for group in GROUPS:
            mine = [t for t in tiles if key[t]["group"] == group]
            line[group] = [int(sum(bool(re.search(pattern, rows[t]["why"].lower())) for t in mine)) for rows in raters.values()]
        out["words"][name] = line
        print(f"  {name:55s} " + "   ".join(f"{g}: {line[g][0]}, {line[g][1]}" for g in GROUPS))

    print("== The files, by group: mean (SD)")
    per_tile = {}
    for t in tiles:
        path = ROOT / "tiles" / t
        im = Image.open(path)
        img = np.asarray(im)
        st = picture_stats(img)
        st.update({"bytes": path.stat().st_size, "mode": im.mode, "size": list(im.size), "chunks": chunks(path), "info_keys": sorted(im.info.keys())})
        st.update(idat_settings(path))
        per_tile[t] = st
    out["files"]["per_tile"] = per_tile
    summary = {}
    names = [k for k, v in per_tile[tiles[0]].items() if isinstance(v, (int, float)) and not isinstance(v, bool)]
    for q in names:
        line = {}
        for group in GROUPS:
            v = np.array([per_tile[t][q] for t in tiles if key[t]["group"] == group], float)
            line[group] = [float(v.mean()), float(v.std(ddof=1)), float(v.min()), float(v.max())]
        summary[q] = line
        print(f"  {q:24s} " + "   ".join(f"{g}: {line[g][0]:.4g} ({line[g][1]:.3g}) [{line[g][2]:.4g} to {line[g][3]:.4g}]" for g in GROUPS))
    out["files"]["summary"] = summary
    for q in ("mode", "size", "chunks", "info_keys", "zlib_header", "filters"):
        kinds = {}
        for group in GROUPS:
            kinds[group] = sorted({json.dumps(per_tile[t][q]) for t in tiles if key[t]["group"] == group})
        out["files"][q] = kinds
        same = len({json.dumps(v) for v in kinds.values()}) == 1
        print(f"  {q:12s} the same in every group: {same}" + ("" if same else "  " + json.dumps({g: (v if len(v) < 3 else str(len(v)) + " kinds") for g, v in kinds.items()})[:400]))
    # does anything in the files separate the simulated groups from each other? rank separation per statistic
    print("== Which file statistic separates two groups (AUC; 0.5 = none, 1 or 0 = fully)")
    out["files"]["auc"] = {}
    for g1, g2 in (("real", "T0"), ("rule A", "T0"), ("rule B", "T0"), ("rule B", "rule A")):
        best = []
        for q in names:
            a = np.array([per_tile[t][q] for t in tiles if key[t]["group"] == g1], float)
            b = np.array([per_tile[t][q] for t in tiles if key[t]["group"] == g2], float)
            auc = float(np.mean([(x > y) + 0.5 * (x == y) for x in a for y in b]))
            best.append((abs(auc - 0.5), q, auc))
            out["files"]["auc"][f"{g1} vs {g2}|{q}"] = auc
        best.sort(reverse=True)
        print(f"  {g1} against {g2}: " + ", ".join(f"{q} {auc:.2f}" for _, q, auc in best[:6]))
    # order of the tiles: is the group readable from the number of the tile?
    order = [GROUPS.index(key[t]["group"]) for t in tiles]
    runs = 1 + sum(a != b for a, b in zip(order, order[1:]))
    out["files"]["order"] = {"groups_in_tile_order": [key[t]["group"] for t in tiles], "runs": runs}
    print(f"  order of the groups along the tile numbers: {runs} runs in 32 tiles (random order of four groups of 8: about 24.6 expected)")
    OUT.write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
