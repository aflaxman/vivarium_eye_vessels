"""The planted test of the table maker of E35: MADE-UP records with a known truth, in a root of its own; no PyTorch, no real record.

    python -I -B lg_tests_tables.py        writes the section `tables` of tests_out/results.json

Every cell of the plan gets a made-up record whose kept counts give a chosen Dice per validation eye (1,000 labelled and
1,000 marked pixels per eye, so that Dice is the count of pixels both mark over 1,000). Two cases:
  A  the small network gains 0.0205 on average and the wider one 0.0065 (the same from draw to draw but for what a draw
     adds to both); twice the steps give training from scratch
     0.001 at both sizes; the curves end 0.001 below this project's kind everywhere but for the small network at the low
     rate, where they end 0.014 to 0.017 below; with no label the wider network scores 0.012 higher.
     The words must be: R1 `gain` (small) and `no gain or cost shown` (wider); R2 `worth less with the wider network`; R6
     `trained out to within half a point`; R4 small `it depends on the rate`, wider `no difference shown between the kinds`;
     the difference between the kinds `smaller with the wider network` at the low rate and no word at 0.002; R3 `no
     difference shown between the draws`; R5 `stands apart` and `scores higher with no label`.
  B  as A, but the wider network's loss of gain sits in ONE validation eye, and at the wider grid's threshold its
     pre-trained runs score what the small network's do. The word of R2 must carry THIN, OTHER WORD ON THE WIDER GRID
     and OTHER WORD AT EACH RUN'S BEST THRESHOLD.
  C  as A with twice the steps giving the wider network's from-scratch arm 0.012: R2 must say `not told apart`.
  E  as A with twice the steps giving the from-scratch arm 0.012 at both sizes: R1 of the small network must be `a gain
     over training from scratch at the same steps that twice the steps close`.
  Then: one cell missing (the draw does not count for either size), a record of another addendum (refused), no record.
The tables' output must carry the SHA-256 of lg_tables.py.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REAL_ADDENDUM = HERE.parent / "addendum.md"
TEST_ROOT = HERE.parent / "tests_out" / "tables"
os.environ["LARGER_ROOT"] = str(TEST_ROOT)
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
import fd_paths  # noqa: E402
import fd_plan  # noqa: E402
import lg_counts  # noqa: E402
import lg_tables  # noqa: E402
from lg_tests import Section  # noqa: E402

TEST = "octa500_3m"
THR = list(lg_counts.ALL_THRESHOLDS)
DRAW = [0, -4, 3, 2, -1, 1]  # thousandths of Dice: what a draw of the labelled images adds to every arm
VAR = [2, -2, 0, 1, -1, 0]  # thousandths: what a draw adds to the gain, the same at both sizes
EYE = [5, -5, 3, -3, 2, -2, 1, -1, 4, -4]  # thousandths: what a validation eye adds; sums to zero


def record(name: str, sha: str, eyes: list[str], per_eye: list[int], wider_per_eye: list[int] | None = None, extra: dict | None = None) -> None:
    """A made-up record whose counts give per_eye / 1000 as the Dice of each eye at every threshold (and wider_per_eye at the threshold 0.02)."""
    i02 = THR.index(0.02)
    scored = []
    for sid, b in zip(eyes, per_eye):
        both = [b] * len(THR)
        if wider_per_eye is not None:
            both[i02] = wider_per_eye[eyes.index(sid)]
        scored.append({"sid": sid, "pixels": 92416, "labelled": 1000, "marked": [1000] * len(THR), "both": both})
    trained = [{"sid": f"t{i}", "pixels": 92416, "labelled": 1000, "marked": [1000] * len(THR), "both": [900] * len(THR)} for i in range(5)]
    rec = {"name": name, "addendum_sha256": sha, "threshold": 0.5, "wider_grid": {"threshold": 0.02 if wider_per_eye is not None else 0.5},
           "summary": {"dice": {"mean": sum(per_eye) / 1000.0 / len(per_eye)}, "pred_fraction": {"mean": 1000 / 92416}}, "counts": {"thresholds": THR, "scored": scored, "trained": trained},
           "loss_last": 0.25, "loss_not_finite": False, "steps": 600, "lr": 0.002, "output_check": {"ceiling": False}, "made_again": None, "wall_s": 1.0, "s_per_step": 0.1, "scored_ids": eyes,
           **(extra or {})}
    (fd_paths.RUNS / f"{name}.json").write_text(json.dumps(rec))


def write_case(plan: dict, sha: str, case: str) -> None:
    for p in fd_paths.RUNS.glob("*.json"):
        p.unlink()
    eyes = plan["scored_ids"][TEST]
    rd = plan["reading"]
    for job in fd_plan.jobs(plan):
        if job["kind"] != "few":
            continue
        net, init, variant, d = job["net"], job["init"], job["variant"], job["draw"]
        wide = net == rd["wider"]
        base = 880 + DRAW[d]  # training from scratch, both initialisations
        wider_grid = None
        shift = [0] * 10
        if init in fd_plan.FROM_SCRATCH:
            longer = {"C": (1, 12), "E": (12, 12)}.get(case, (1, 1))[1 if wide else 0]  # what twice the steps give, in thousandths (small, wider)
            value = base + (longer if variant == "fastlong" else 0)
        else:
            set_, kind = init.split("_s")[0], ("project" if init[0] in "UN" else "curves")
            gain = (6 if wide else 20) + VAR[d]
            value = base + gain + (1 if set_ == "N" else 0)
            if kind == "curves":
                low = variant == "slow" and not wide
                value = base + gain + (-16 if set_ == "C1" else -14) if low else base + gain + (-1 if set_ == "C1" else 0)
            if case == "B" and wide and kind == "project" and variant == "fast":
                value = base + 20 + VAR[d] + (1 if set_ == "N" else 0)  # the gain of the small network on nine eyes ...
                shift = [-105] + [0] * 9  # ... and the whole loss in the first validation eye (a mean of -0.0105)
                wider_grid = [value + e for e in EYE]  # at the wider grid's threshold the loss is not there
        per_eye = [value + e + s for e, s in zip(EYE, shift)]
        record(job["name"], sha, eyes, per_eye, wider_grid)
    for net in plan["net_order"]:
        for init in plan["inits"][2:]:
            own = (866 if init[0] == "U" else 871 if init[0] == "N" else 800 if init.endswith("s0") else 810) + (12 if net == rd["wider"] and init[0] in "UN" else 0)
            record(fd_plan.zero_name(TEST, net, init), sha, eyes, [own + e for e in EYE],
                   extra={"reading_2": {"threshold": 0.4, "summary": {"dice": {"mean": (own + 3) / 1000.0}}}})


def main() -> int:
    assert not fd_paths.STRICT and fd_paths.ROOT == TEST_ROOT.resolve()
    fd_paths.RUNS.mkdir(parents=True, exist_ok=True)
    fd_paths.ADDENDUM.write_text(REAL_ADDENDUM.read_text())
    plan, sha = fd_plan.load()
    rd = plan["reading"]
    small, wider = rd["small"], rd["wider"]
    s = Section("tables")
    write_case(plan, sha, "A")
    a = lg_tables.build(plan, sha)
    own = fd_plan.sha256_of(HERE / "lg_tables.py")
    s.check(f"the table maker writes its own SHA-256 into its output ({own[:12]}...), with the addendum's", a["table_maker_sha256"] == own and a["addendum_sha256"] == sha)
    s.check("case A: 163 cells read, every S is its record's own mean", a["records"]["cells"] == 163 and a["records"]["every_S_is_its_records_mean"])
    s.check("case A, R6: trained out to within half a point at both sizes (E = +0.0010)", all(a["R6"][n]["word"] == "trained out to within half a point" and abs(a["R6"][n]["E"] - 0.001) < 1e-9 for n in (small, wider)))
    s.check("case A, R1: `gain` for the small network (+0.0205 on six draws; against scratch with twice the steps +0.0195), `no gain or cost shown` for the wider (+0.0065, under the floor)",
            a["R1"][small]["word"] == "gain" and abs(a["R1"][small]["mean"] - 0.0205) < 1e-9 and a["R1"][small]["n"] == 6 and a["R1"][wider]["word"] == "no gain or cost shown"
            and abs(a["R1"][wider]["mean"] - 0.0065) < 1e-9 and abs(a["R1"][small]["G2_against_scratch_with_twice_the_steps"] - 0.0195) < 1e-9
            and abs(a["R1"][small]["half_width"] - 2.571 * (2 ** 0.5) / 1000 / (6 ** 0.5)) < 1e-9, f"{a['R1'][small].get('word')}, {a['R1'][wider].get('word')}")
    s.check("case A, R2: `worth less with the wider network` (DD = -0.0140 on every one of six draws), no mark",
            a["R2"]["word"] == "worth less with the wider network" and abs(a["R2"]["mean"] + 0.014) < 1e-9 and a["R2"]["n"] == 6 and a["R2"]["marks"] == [], f"{a['R2'].get('word')} {a['R2'].get('marks')}")
    s.check("case A, R2 beside: draws 0 to 2 alone and 3 to 5 alone both -0.0140; each start and each initialisation by itself -0.0140",
            all(abs(v["mean"] + 0.014) < 1e-9 for k, v in a["R2"]["printed_beside_and_deciding_nothing"].items() if k.startswith("draws"))
            and all(abs(x + 0.014) < 1e-9 for k, v in a["R2"]["printed_beside_and_deciding_nothing"].items() if k.startswith("each") for x in v.values()))
    r4 = a["R4"]
    s.check("case A, R4, small network: no difference shown at 0.002 (D = +0.0010), `the kinds differ at that rate (this project's above)` at 0.0003 (D = +0.0155): `it depends on the rate`",
            r4[small]["fast"]["word"] == "no difference shown between the kinds at that rate" and r4[small]["slow"]["word"] == "the kinds differ at that rate (this project's above)"
            and abs(r4[small]["slow"]["D"] - 0.0155) < 1e-9 and r4[small]["after_five_labels"]["word"] == "it depends on the rate", str(r4[small]["after_five_labels"]))
    s.check("case A, R4, small network at 0.0003: w_P +0.0010, w_C +0.0020, the four across +0.0140 to +0.0170, all five conditions hold",
            abs(r4[small]["slow"]["w_P"] - 0.001) < 1e-9 and abs(r4[small]["slow"]["w_C"] - 0.002) < 1e-9 and all(r4[small]["slow"]["conditions"].values())
            and abs(min(r4[small]["slow"]["across"].values()) - 0.014) < 1e-9 and abs(max(r4[small]["slow"]["across"].values()) - 0.017) < 1e-9)
    s.check("case A, R4, small network at 0.002: the resolution beside 'no difference shown' is the floor 0.010; conditions (2) and (3) fail",
            abs(r4[small]["fast"]["resolves"] - 0.010) < 1e-12 and not r4[small]["fast"]["conditions"]["3 |D| >= 0.010"])
    s.check("case A, R4, wider network: `no difference shown between the kinds` (neither rate)", r4[wider]["after_five_labels"]["word"] == "no difference shown between the kinds")
    s.check("case A: the difference between the kinds is `smaller with the wider network` at 0.0003 (-0.0145); at 0.002 `no change of the difference between the kinds shown`, with the floor as what it resolves",
            r4["wider_minus_small"]["slow"]["word"] == "the difference between the kinds is smaller with the wider network at that rate" and abs(r4["wider_minus_small"]["slow"]["mean"] + 0.0145) < 1e-9
            and r4["wider_minus_small"]["fast"]["word"] == "no change of the difference between the kinds shown with the wider network at that rate"
            and abs(r4["wider_minus_small"]["fast"]["resolves"] - 0.010) < 1e-12)
    s.check("case A, R3: `no difference shown between the draws` in all ten readings, each with the floor as its resolution; this project's kind at 0.002 is read on three and on six draws",
            len(a["R3"]) == 10 and all(r["word"] == "no difference shown between the draws" and abs(r["resolves"] - 0.010) < 1e-12 for r in a["R3"].values())
            and sorted(r["n"] for k, r in a["R3"].items() if k.startswith(f"project, {small}, fast")) == [3, 6])
    r5 = a["R5"]
    s.check("case A, R5: this project's four stand apart from the curves' four with no label at both sizes; the wider network `scores higher with no label` (+0.0120 in both readings)",
            all(r5[n]["word"] == "stands apart from random curves with no label at that size" for n in (small, wider)) and r5["wider_minus_small"]["word"] == "scores higher with no label"
            and abs(r5["wider_minus_small"]["own_threshold"]["mean"] - 0.012) < 1e-9)
    md = lg_tables.markdown(a, plan)
    s.check("case A: the tables as text name the table maker's SHA-256, print the sentence every reading carries and one row per cell",
            own in md and rd["every_sentence"] in md and md.count("| unet") == 163 and "worth less with the wider network" in md)
    write_case(plan, sha, "B")
    b = lg_tables.build(plan, sha)
    s.check("case B: R2 is `worth less with the wider network` (-0.0105) and carries THIN (without the first validation eye the word is another)",
            b["R2"]["word"] == "worth less with the wider network" and abs(b["R2"]["mean"] + 0.0105) < 1e-9 and "THIN" in b["R2"]["marks"]
            and b["R2"]["words_without_one_validation_eye"][0] == "no change of the gain shown" and b["R2"]["words_without_one_validation_eye"][1:] == ["worth less with the wider network"] * 9,
            f"{b['R2'].get('word')} {b['R2'].get('mean')} {b['R2'].get('marks')}")
    s.check("case B: R2 carries OTHER WORD ON THE WIDER GRID and OTHER WORD AT EACH RUN'S BEST THRESHOLD (there the loss is not in the counts)",
            "OTHER WORD ON THE WIDER GRID" in b["R2"]["marks"] and "OTHER WORD AT EACH RUN'S BEST THRESHOLD" in b["R2"]["marks"] and b["R2"]["word_on_the_wider_grid"] == "no change of the gain shown")
    s.check("case B: the sentence beside 'no change of the gain shown' gives what the design could tell (here on the wider grid: the floor)",
            lg_tables.r2(lg_tables.Records(plan, sha).getter("wider"), rd)["sentence"] == "this design could tell a change of 0.0100 from none")
    write_case(plan, sha, "C")
    c = lg_tables.build(plan, sha)
    s.check("case C: twice the steps move the wider from-scratch arm by +0.0120 and the small one by +0.0010; R6 says so for the wider network",
            c["R6"][wider]["word"] == "AGAINST A FROM-SCRATCH ARM THAT TWICE THE STEPS MOVE BY +0.0120" and c["R6"][small]["word"] == "trained out to within half a point")
    s.check("case C: R2 is replaced by `the gain changes with the size, and so does what twice the steps give training from scratch: not told apart`",
            c["R2"]["word"] == "the gain changes with the size, and so does what twice the steps give training from scratch: not told apart", str(c["R2"].get("word")))
    write_case(plan, sha, "E")
    e2 = lg_tables.build(plan, sha)
    s.check("case E: twice the steps give training from scratch +0.0120 at both sizes; R1 of the small network is `a gain over training from scratch at the same steps that twice the steps close` "
            "(+0.0205 against +0.0085) and carries the sentence of R6; R2 stays `worth less with the wider network`",
            e2["R1"][small]["word"] == "a gain over training from scratch at the same steps that twice the steps close" and abs(e2["R1"][small]["G2_against_scratch_with_twice_the_steps"] - 0.0085) < 1e-9
            and e2["R1"][small]["carries"] == "AGAINST A FROM-SCRATCH ARM THAT TWICE THE STEPS MOVE BY +0.0120" and e2["R2"]["word"] == "worth less with the wider network", str(e2["R1"][small].get("word")))
    write_case(plan, sha, "C")
    for p in list(fd_paths.RUNS.glob(f"{fd_plan.PREFIX}fast__*__{small}__*")):  # one cell of the small network missing on draw 4
        if "__d4__U_s1" in p.name:
            p.unlink()
    d = lg_tables.build(plan, sha)
    s.check("a draw with a missing cell does not count for either size: without one cell of draw 4 the rules R1 and R2 read five draws (0, 1, 2, 3, 5) with t = 2.776",
            d["R2"]["draws"] == [0, 1, 2, 3, 5] and d["R2"]["t"] == 2.776 and d["R1"][wider]["draws"] == [0, 1, 2, 3, 5])
    write_case(plan, sha, "A")
    gate_cells = {j["name"] for j in fd_plan.jobs(plan) if j["kind"] == "few" and j["block"] == plan["blocks"][0]["name"]}
    for p in list(fd_paths.RUNS.glob("*.json")):  # the state after the gate: its four cells and nothing else
        if p.stem not in gate_cells:
            p.unlink()
    part = lg_tables.build(plan, sha)
    s.check("with the gate's four cells alone (the state after the gate) the table maker writes its tables, lists the four cells and gives no word for any rule",
            part["records"]["cells"] == 4 and part["R2"]["word"] is None and all(part["R1"][n]["word"] is None and part["R6"][n]["word"] is None for n in (small, wider))
            and all(r["word"] is None for r in part["R3"].values()) and part["R4"][small]["after_five_labels"]["word"] is None and lg_tables.markdown(part, plan).count("| unet") == 4)
    (fd_paths.RUNS / "larger__planted.json").write_text(json.dumps({"addendum_sha256": "0" * 64}))
    s.refused("a record of another addendum in runs/ is refused by the table maker, not pooled", lambda: lg_tables.build(plan, sha), ValueError)
    for p in fd_paths.RUNS.glob("*.json"):
        p.unlink()
    e = lg_tables.build(plan, sha)
    s.check("with no record at all the table maker gives no word for any rule and says why", e["R2"]["word"] is None and e["R1"][small]["word"] is None and e["records"]["cells"] == 0
            and lg_tables.NOT_READ in lg_tables.markdown(e, plan))
    src = (HERE / "lg_tables.py").read_text()
    s.check("no word of the table maker says 'does not': where a rule gives nothing the words are 'no ... shown' or 'not shown'", "does not differ" not in src and "does not stand" not in src
            and "washed out" not in src and "is enough" not in src)
    return 0 if s.save() else 1


if __name__ == "__main__":
    sys.exit(main())
