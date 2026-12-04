"""The closing table as rows for the structured answer (from out/final_tables.json): chosen quantities per
device and slab; real, chain as specified (A0), best model (the instrument changed, VLB, on the network as
delivered; and on the slab without its drawn vessels under 20 um, the probe), verdict of the probe against the
first real set as final_tables.py gives it (meets within one SD between real eyes, near within two or within a
tenth of the real value, else misses). In the deep slab the probe changes nothing, so its column is the
instrument's.

    python structured_table.py     -> out/structured_table.json, out/structured_table.md"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
import tables_m as tm  # noqa: E402

data = json.loads((HERE / "out" / "final_tables.json").read_text())
DIGITS = {label: digits for _, label, _, digits in tm.TARGETS}
SUPERFICIAL = [
    "cut that leaves 15 mm/mm2 of line (W)",
    "closed share, the rater's rule (enlarged twice, 0.4 W)",
    "closed share at the rater's cut with the brightness of the lines matched",
    "closed share at the cut that leaves 15 mm/mm2",
    "free ends per mm at the cut that leaves 15 mm/mm2",
    "length in links at 14 mm/mm2",
    "largest piece, share of length, at 15 mm/mm2",
    "beading: SD over the mean brightness",
    "tracer (0.25 W): free ends per mm",
    "tracer: share of the length in links",
    "floor level (W)",
    "grain of the floor (W)",
    "alignment between strands, 300 um blocks, 0.3 W",
]
DEEP = [
    "cut that leaves 15 mm/mm2 of line (W)",
    "closed share, the rater's rule (enlarged twice, 0.4 W)",
    "closed share at the cut that leaves 15 mm/mm2",
    "beading: SD over the mean brightness",
    "SD of the mean brightness between lines (W)",
    "tracer (0.25 W): free ends per mm",
    "alignment between strands, 300 um blocks, 0.3 W",
]
DEVICE = {"angiovue_3mm": "AngioVue 3 mm", "triton_3mm": "Triton 3 mm", "plex_3mm": "PLEX Elite 3 mm"}


def fmt(s: dict | None, digits: int) -> str:
    return f"{s['median']:.{digits}f}" if s and s.get("n") else "-"


rows = []
for key, table in data.items():
    device, slab = key.split("/")
    if device == "plex_3mm":  # one eye, and the chain of this part has not the display of that export
        continue
    for label in SUPERFICIAL if slab == "superficial" else DEEP:
        if label not in table:
            continue
        row, d = table[label], DIGITS[label]
        reals = [(name[6:] if name.startswith("real: ") else name, s) for name, s in row["real"].items() if s.get("n")]
        real = "; ".join(f"{name} {fmt(s, d)}" + (f" (SD {s['sd']:.{d}f}, n {s['n']})" if s["n"] > 1 else f" (n {s['n']})") for name, s in reals)
        a0, vlb, probe, both = row.get("A0"), row.get("VLB"), row.get("D20_VLB"), row.get("FD15_VLB")
        last = both if both and both.get("n") else (probe if probe and probe.get("n") else vlb)
        verdict = row["verdict"]
        if verdict not in ("meets", "near", "misses"):
            verdict = "near" if reals and last and last.get("n") and abs(last["median"] - reals[0][1]["median"]) <= 0.1 * abs(reals[0][1]["median"]) else "misses"
        n = lambda s: s["n"] if s and s.get("n") else 0  # noqa: E731
        if slab == "superficial":
            best = (f"instrument changed (VLB), networks as delivered: {fmt(vlb, d)} (n {n(vlb)}); the same without drawn vessels under 20 um (probe): {fmt(probe, d)} (n {n(probe)}); "
                    f"without the bed of the nerve fibre layer and drawn vessels under 15 um (closest probe; the verdict is its): {fmt(both, d)} (n {n(both)})")
        else:
            best = f"instrument changed (VLB): {fmt(vlb, d)} (n {n(vlb)}); the network probes do not touch the deep slab ({fmt(probe, d)}; {fmt(both, d)})"
        rows.append({"quantity": f"{label} [{DEVICE[device]}, {slab}]", "real": real or "-", "chain_as_specified": f"{fmt(a0, d)} (n {a0['n'] if a0 else 0})", "best_model": best, "verdict": verdict})
(HERE / "out" / "structured_table.json").write_text(json.dumps(rows, indent=1) + "\n")
lines = ["| quantity | real | chain as specified | best model | verdict of the last |", "|---|---|---|---|---|"]
lines += [f"| {r['quantity']} | {r['real']} | {r['chain_as_specified']} | {r['best_model']} | {r['verdict']} |" for r in rows]
(HERE / "out" / "structured_table.md").write_text("\n".join(lines) + "\n")
print(len(rows), "rows")
print("\n".join(lines))
