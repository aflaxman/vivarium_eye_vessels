"""E35 scout: the tables of section 4 of facts.md from the m_*.json files of the measurements (numbers only)."""
from __future__ import annotations

import json
from pathlib import Path

S = Path(__file__).resolve().parent
M = {p.stem[2:]: json.loads(p.read_text()) for p in sorted(S.glob("m_*.json"))}
WHAT = {(16, 32, 64): "as it is, widths 16, 32, 64", (32, 64, 128): "widths 32, 64, 128", (48, 96, 192): "widths 48, 96, 192", (52, 104, 208): "widths 52, 104, 208",
        (80, 160, 320): "widths 80, 160, 320", (16, 32, 64, 128): "one more level: 16, 32, 64, 128"}
ORDER = ["p96_w16", "p96_w32", "p96_w48", "p96_w80", "t64_w16", "t64_w16_long", "t64_w32", "t64_w32_long", "t64_w48", "t64_w48_long", "t64_w80", "t64_w80_long",
         "t96_w48_1thr_b", "t96_w48_2thr_b", "t64_w48_1thr_b", "t64_w48_2thr_b", "t96_w48_2thr", "t64_w48_2thr",
         "t96_w48_c", "t96_w52_c", "t96_w48_d", "t96_w52_d", "t96_w52", "t64_w52", "t96_d16", "t64_d16"]


def row(name: str) -> str:
    m = M[name]
    s = m["seconds_per_step"]
    return (f"| `{name}` | {WHAT[tuple(m['channels'])]} | {m['parameters']:,} ({m['times_the_harness_network']:.2f} x) | {m['crop']} | {m['threads']} | {s['n']} | "
            f"**{s['mean']:.3f}** | {s['median']:.3f} | {s['sd']:.3f} | {s['p10']:.3f} to {s['p90']:.3f} | {s['min']:.3f} to {s['max']:.3f} | {m['peak_rss_mb']:.0f} | "
            f"{m['load_average_before'][0]:.2f} to {m['load_average_after'][0]:.2f} | {m['utc'][11:]} |")


print("| run | network | parameters | window px | threads | steps timed | s per step: mean | median | SD | 10th to 90th percentile | fastest to slowest | peak MB | load average before to after | ended UTC |")
print("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
for n in ORDER:
    if n in M:
        print(row(n))
left = [n for n in M if n not in ORDER]
for n in left:
    print(row(n))

print("\nPROBES (the first steps of the pre-training recipe: 2,000 steps planned, peak 0.002 reached at step 100)")
print("| network | steps run | mean loss of steps 1-20 | 21-40 | 41-60 | 61-80 | 81-100 | 101-120 | 121-140 | 141-160 | 161-180 | 181-200 | 201-220 | 221-240 | 241-260 | 261-280 | 281-300 | largest gradient norm | not finite |")
print("|---|---|" + "---|" * 17)
for n in ("p96_w16", "p96_w32", "p96_w48", "p96_w80"):
    m = M[n]
    b = [f"{x:.3f}" for x in m["loss_by_20_steps"]]
    if n == "p96_w80":
        tail = m["losses"][140:]
        b.append(f"{sum(tail) / len(tail):.3f} (13 steps)")
    b += [""] * (15 - len(b))
    print(f"| {WHAT[tuple(m['channels'])]} | {m['steps_run']} | " + " | ".join(b) + f" | {m['grad_norm_max']:.1f} | {m['loss_not_finite']} |")

print("\nPRODUCTS (mean s per step of the probes at 96 px and of the timing runs at 64 px)")
for w, p96, t64 in (("16", "p96_w16", "t64_w16_long"), ("32", "p96_w32", "t64_w32_long"), ("48", "p96_w48", "t64_w48_long"), ("80", "p96_w80", "t64_w80_long")):
    if p96 in M and t64 in M:
        a, b = M[p96]["seconds_per_step"]["mean"], M[t64]["seconds_per_step"]["mean"]
        a10, b10 = M[p96]["seconds_per_step"]["p10"], M[t64]["seconds_per_step"]["p10"]
        print(f"width {w}: pre-training 2000 x {a:.3f} = {2000 * a / 60:.1f} min (at the fastest tenth {2000 * a10 / 60:.1f}); cell k1 500 x {b:.3f} = {500 * b:.0f} s, k5 600: {600 * b:.0f} s, k20 1000: {1000 * b:.0f} s "
              f"(fastest tenth: {500 * b10:.0f}, {600 * b10:.0f}, {1000 * b10:.0f} s)")
