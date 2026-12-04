"""The two tables of the closing entry that are made from the results of the cells trained again. No PyTorch."""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import v_common as vc  # noqa: E402

TEST = {"octa500_3m": "OCTA-500", "giarratano": "Giarratano", "rose1_svc": "ROSE-1 superficial"}
RATE = {"fast": "0.002", "slow": "0.0003"}


def main() -> int:
    jobs = json.loads((vc.VERIFY / "queue_jobs.json").read_text())
    L = ["| # | cell | by | steps at rate | Dice in the record | Dice now | the record again | files opened below the real sets: training / validation / test / other |", "|---|---|---|---|---|---|---|---|"]
    n = same = 0
    strict = 0
    for j in jobs:
        if j["mode"] == "zero":
            continue
        p = vc.OUT / f"retrain__{j['mode']}__{j['variant']}__{j['test']}__k{j['k']}__d{j['draw']}__{j['init']}.json"
        if not p.exists():
            L.append(f"| | {TEST[j['test']]}, k = {j['k']}, draw {j['draw']}, {j['init']} at {RATE[j['variant']]} | | | | NOT TRAINED AGAIN | | |")
            continue
        r = json.loads(p.read_text())
        n += 1
        if j["mode"] == "own":
            a = r["against_the_record"]
            ident, rec_d = a["identical"], a["dice_in_the_record"]
            how = "my loop"
            note = "" if a.get("identical_also_in_the_last_digit_of_the_mean_on_the_k_images", True) else " (the mean on the 20 trained images differs by 2e-16; all else exact)"
            strict += a.get("identical_also_in_the_last_digit_of_the_mean_on_the_k_images", True) and ident
        else:
            ident, rec_d = r["identical"], r["dice_in_the_record"]
            how = "the colleague's function, my watch"
            note = f" ({r['n_fields_that_differ']} fields differ)"
            strict += bool(ident)
        same += bool(ident)
        w = r["watch"]
        L.append(f"| {n} | {TEST[j['test']]}, k = {j['k']}, draw {j['draw']}, `{j['init']}` | {how} | {r['steps']} at {RATE[j['variant']]} | {rec_d!r} | {r['dice']!r} | {'IDENTICAL' if ident else 'NOT IDENTICAL'}{note} | "
                 f"{w['training_files']} / {w['validation_files']} / {w['test_files']} / {w['other_files']} |")
    L.append("")
    L.append(f"{same} of {n} cells are their records again ({strict} to the last digit of every compared number).")
    L += ["", "| arm (my loop) | Dice at the threshold the k images chose | best Dice over every threshold of the wider grid (a diagnostic: it uses validation labels) | soft Dice (no threshold) | marked share (labelled) | highest output |",
          "|---|---|---|---|---|---|"]
    for j in jobs:
        if j["mode"] != "own":
            continue
        p = vc.OUT / f"retrain__own__{j['variant']}__{j['test']}__k{j['k']}__d{j['draw']}__{j['init']}.json"
        if not p.exists():
            continue
        r = json.loads(p.read_text())
        d = r["diagnostics"]
        L.append(f"| {TEST[j['test']]}, k = {j['k']}, draw {j['draw']}, `{j['init']}` at {RATE[j['variant']]} | {r['dice']:.4f} (at {r['threshold']}) | {d['dice_at_that_threshold']:.4f} (at {d['best_threshold_on_validation_DIAGNOSTIC_ONLY']}) | "
                 f"{d['soft_dice']:.3f} | {d['marked_share']:.4f} ({d['labelled_share']:.4f}) | {d['highest_output']:.4f} |")
    (vc.OUT / "closing_tables.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))
    return 0


if __name__ == "__main__":
    sys.exit(main())
