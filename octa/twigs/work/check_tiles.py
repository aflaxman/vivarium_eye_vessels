"""The tiles of the panel as they lie on disk: format, what the folders hold, where the zone stands, and the
counter of part 1 on every tile, per group (the key is read here: this is the maker's check, not a judgement).

    run.sh work/check_tiles.py   -> work/panel_check.json
"""
import json, struct, sys, zlib
from pathlib import Path

import numpy as np
from PIL import Image

import spokes

ROOT = Path(__file__).resolve().parents[1]
TILES, KEY = ROOT / "tiles", ROOT / "key"
UM = 9.375


def chunks(path: Path) -> list[str]:
    data = path.read_bytes()
    assert data[:8] == b"\x89PNG\r\n\x1a\n"
    out, at = [], 8
    while at < len(data):
        (length,), name = struct.unpack(">I", data[at : at + 4]), data[at + 4 : at + 8].decode()
        out.append(name)
        at += 12 + length
    return out


key = json.loads((KEY / "key.json").read_text())
manifest = json.loads((TILES / "manifest.json").read_text())
report = {"tiles_folder": sorted(p.name for p in TILES.iterdir()), "key_folder": sorted(p.name for p in KEY.iterdir()), "manifest_keys": sorted(manifest), "manifest_tiles": len(manifest["tiles"])}
print("tiles/ holds", len(report["tiles_folder"]), "files:", report["tiles_folder"][:2], "...", report["tiles_folder"][-2:])
print("key/ holds", report["key_folder"], "| manifest keys", report["manifest_keys"], "names", report["manifest_tiles"])
assert set(report["tiles_folder"]) == set(manifest["tiles"]) | {"manifest.json"} and report["key_folder"] == ["key.json"]
rows = []
for name in manifest["tiles"]:
    path = TILES / name
    with Image.open(path) as im:
        info = {"mode": im.mode, "size": list(im.size), "format": im.format, "text": dict(getattr(im, "text", {})), "info_keys": sorted(im.info)}
        img = np.asarray(im).astype(float)
    entry = key["tiles"][name]
    res = spokes.plain(spokes.measure(img, UM), with_crossings=False)
    pic = res["picture"]
    dx, dy = (pic["centre_col"] - 159.5) * UM, (pic["centre_row"] - 159.5) * UM
    row = {"file": name, "group": entry["group"], **info, "chunks": chunks(path), "bytes": path.stat().st_size, "zone_dx_um": dx, "zone_dy_um": dy,
           "mean": float(img.mean()), "sd": float(img.std()), "p01": float(np.percentile(img, 1)), "p50": float(np.median(img)), "p99": float(np.percentile(img, 99)),
           "share_0": float((img == 0).mean()), "share_255": float((img == 255).mean()), "grey_levels": int(len(np.unique(img)))}
    if "field_centre_mm" in entry:
        row["asked_dx_um"], row["asked_dy_um"] = -1000.0 * entry["field_centre_mm"][0], 1000.0 * entry["field_centre_mm"][1]
    else:
        row["asked_dx_um"], row["asked_dy_um"] = entry["zone_offset_um"]
    for r in ("0.60", "0.80", "1.00", "1.20"):
        c = res["circles"][r]
        row[f"stand_out_{r}"] = c["stand_out"] if c["counted"] else None
        row[f"spokes_{r}"] = c["spokes_all_crossings"] if c["counted"] else None
        row[f"straight_{r}"] = c.get("stand_out_share_straight") if c["counted"] else None
        row[f"width_{r}"] = c.get("stand_out_width_um_median") if c["counted"] else None
    rows.append(row)
report["rows"] = rows
formats = {(r["mode"], tuple(r["size"]), r["format"], tuple(r["chunks"]), tuple(sorted(r["text"])), tuple(r["info_keys"])) for r in rows}
print("formats (mode, size, format, chunks, text keys, info keys):", formats)


def ms(v):
    v = np.array([x for x in v if x is not None], dtype=float)
    return f"{v.mean():.1f} ± {v.std(ddof=1):.1f}" if len(v) > 1 else "-"


print("\n| group | tiles | file bytes | mean grey | SD of grey | median | 1st / 99th percentile | share of 0 / of 255 | grey levels used | zone off the middle (um) | zone found off the asked place (um) |\n|---|---|---|---|---|---|---|---|---|---|---|")
summary = {}
for group in ("real", "T0", "rule A", "rule B"):
    mine = [r for r in rows if r["group"] == group]
    off = [np.hypot(r["zone_dx_um"], r["zone_dy_um"]) for r in mine]
    miss = [np.hypot(r["zone_dx_um"] - r["asked_dx_um"], r["zone_dy_um"] - r["asked_dy_um"]) for r in mine]
    print(f"| {group} | {len(mine)} | {ms([r['bytes'] for r in mine])} | {ms([r['mean'] for r in mine])} | {ms([r['sd'] for r in mine])} | {ms([r['p50'] for r in mine])} | {ms([r['p01'] for r in mine])} / {ms([r['p99'] for r in mine])} | {np.mean([r['share_0'] for r in mine]):.4f} / {np.mean([r['share_255'] for r in mine]):.4f} | {ms([r['grey_levels'] for r in mine])} | {ms(off)} | {ms(miss)} |")
    summary[group] = {"bytes": [r["bytes"] for r in mine], "mean": [r["mean"] for r in mine]}
print("\n| group | vessels that stand out on 0.6 / 0.8 / 1.0 / 1.2 mm | spokes among all crossings | share straight | apparent width (um) |\n|---|---|---|---|---|")
for group in ("real", "T0", "rule A", "rule B"):
    mine = [r for r in rows if r["group"] == group]
    cells = [" / ".join(ms([r[f"{q}_{c}"] for r in mine]) for c in ("0.60", "0.80", "1.00", "1.20")) for q in ("stand_out", "spokes", "straight", "width")]
    print(f"| {group} | " + " | ".join(cells) + " |")
print("\nmean of the four circles per tile, per group:")
for group in ("real", "T0", "rule A", "rule B"):
    mine = [r for r in rows if r["group"] == group]
    for q in ("stand_out", "spokes"):
        per = [np.mean([r[f"{q}_{c}"] for c in ("0.60", "0.80", "1.00", "1.20") if r[f"{q}_{c}"] is not None]) for r in mine]
        print(f"  {group:7s} {q:9s} {np.mean(per):.2f} ± {np.std(per, ddof=1) / np.sqrt(len(per)):.2f} (standard error, {len(per)} tiles)")
json.dump(report, open(ROOT / "work" / "panel_check.json", "w"), indent=1, default=float)
