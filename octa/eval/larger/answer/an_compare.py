"""E35, the answer stage: THE TWO COMPUTATIONS HELD AGAINST EACH OTHER, number by number and word by word.

    /opt/vev/bin/python -I -B an_compare.py [tables.json] [second.json]      (writes compare.json, prints a summary)

`tables.json` is the build's results.json (written by code/lg_tables.py), `second.json` the output of an_second.py.
Every leaf of the table maker's output is either held against the second computation here or listed as 'not compared'
with the reason (texts that carry no number, the clock, timings). Nothing is rounded before it is compared; a number
'agrees' when the two differ by at most 1e-12 (the two codes add the same ten or six numbers in another order), and
the largest difference is printed.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BUILD = HERE.parent / "build"
TOL = 1e-12
SMALL, WIDER = "unet", "unet_w32"
PROJECT = ["U_s0", "U_s1", "N_s0", "N_s1"]
CURVES = ["C1_s0", "C1_s1", "C2_s0", "C2_s1"]


class Holder:
    def __init__(self, tables: dict, second: dict) -> None:
        self.t, self.s = tables, second
        self.seen: set[str] = set()
        self.numbers: list[tuple[str, float, float, float]] = []
        self.words: list[tuple[str, str, str, bool]] = []
        self.flags: list[tuple[str, object, object, bool]] = []
        self.notes: list[str] = []

    def get(self, path: str):  # noqa: ANN201
        """A value of the table maker's output by its path ('R1/unet/mean'); marks every leaf under it as seen."""
        x = self.t
        for part in path.split("/"):
            x = x[int(part)] if isinstance(x, list) else x[part]
        self._mark(path, x)
        return x

    def _mark(self, path: str, x) -> None:  # noqa: ANN001
        if isinstance(x, dict):
            for k, v in x.items():
                self._mark(f"{path}/{k}", v)
        elif isinstance(x, list):
            for i, v in enumerate(x):
                self._mark(f"{path}/{i}", v)
        else:
            self.seen.add(path)

    def num(self, path: str, mine: float) -> None:
        theirs = self.get(path)
        if theirs is None or mine is None:
            self.flags.append((path, theirs, mine, theirs is None and mine is None))
            return
        self.numbers.append((path, float(theirs), float(mine), abs(float(theirs) - float(mine))))

    def nums(self, path: str, mine: list[float]) -> None:
        theirs = self.get(path)
        if len(theirs) != len(mine):
            self.flags.append((path + " (length)", len(theirs), len(mine), False))
            return
        for i, (a, b) in enumerate(zip(theirs, mine)):
            self.numbers.append((f"{path}/{i}", float(a), float(b), abs(float(a) - float(b))))

    def word(self, path: str, mine: str, theirs: str | None = None) -> None:
        theirs = self.get(path) if theirs is None else theirs
        self.words.append((path, theirs, mine, theirs == mine))

    def flag(self, path: str, mine) -> None:  # noqa: ANN001
        theirs = self.get(path)
        self.flags.append((path, theirs, mine, theirs == mine))

    def interval(self, path: str, st: dict) -> None:
        """The table maker's interval dict against my msh() dict."""
        self.nums(f"{path}/values", st["values"])
        for theirs, mine in (("mean", "m"), ("sd", "s"), ("half_width", "h"), ("low", "lo"), ("high", "hi"), ("t", "t")):
            self.num(f"{path}/{theirs}", st[mine])
        self.flag(f"{path}/n", st["n"])


def strip_e(word: str) -> str:
    """The carried sentence of R6 without its number (the table maker prints the value of E inside the word)."""
    return re.sub(r"MOVE BY [+-]\d+\.\d+$", "MOVE BY E", word)


def my_five(word: str) -> str:
    return "the kinds differ" if word.startswith("the kinds differ") else word


def marks_block(h: Holder, path: str, key: str, strip=lambda w: w, mine_map=lambda w: w) -> None:  # noqa: ANN001
    """The marks beside one word: the word on the wider grid, at the best thresholds, the ten words without one eye, the marks themselves."""
    mk = h.s["marks"][key]
    h.word(f"{path}/word_on_the_wider_grid", mine_map(mk["on_the_wider_grid"]), strip(h.get(f"{path}/word_on_the_wider_grid")))
    h.word(f"{path}/word_at_each_runs_best_threshold", mine_map(mk["at_each_runs_best_threshold"]), strip(h.get(f"{path}/word_at_each_runs_best_threshold")))
    theirs = [strip(w) for w in h.get(f"{path}/words_without_one_validation_eye")]
    for i, (a, b) in enumerate(zip(theirs, mk["without_one_eye"])):
        h.word(f"{path}/words_without_one_validation_eye/{i}", mine_map(b), a)
    nu = h.s["numbers_under_other_readings"]
    for theirs_key, mine_key in (("mean_on_the_wider_grid", "on the wider grid"), ("mean_at_each_runs_best_threshold", "at each run's best threshold")):
        mine = nu[mine_key][key]
        h.num(f"{path}/{theirs_key}", mine.get("m", mine.get("D", mine.get("E"))))
    t_marks, m_marks = sorted(h.get(f"{path}/marks")), sorted(mk["marks"])
    h.flags.append((f"{path}/marks", t_marks, m_marks, t_marks == m_marks))


def main() -> int:
    tables = json.loads(Path(sys.argv[1] if len(sys.argv) > 1 else BUILD / "results.json").read_text())
    second = json.loads(Path(sys.argv[2] if len(sys.argv) > 2 else HERE / "second.json").read_text())
    h = Holder(tables, second)
    s = second

    # ---- R6
    for n in (SMALL, WIDER):
        p, m = f"R6/{n}", s["R6"][n]
        h.num(f"{p}/E", m["E"])
        h.nums(f"{p}/per_draw", m["per_draw"])
        h.word(f"{p}/word", m["word"], strip_e(h.get(f"{p}/word")))
        h.flag(f"{p}/trained_out", m["trained_out"])
        h.flag(f"{p}/draws", [0, 1, 2])
        marks_block(h, p, f"R6 {n}", strip=strip_e)
        # the number that the table maker prints inside the word is E to four decimals
        raw = h.get(f"{p}/word")
        if "MOVE BY" in raw:
            h.flags.append((f"{p}/word: the number inside it", raw.rsplit(" ", 1)[1], f"{m['E']:+.4f}", raw.rsplit(" ", 1)[1] == f"{m['E']:+.4f}"))

    # ---- R1
    for n in (SMALL, WIDER):
        p, m = f"R1/{n}", s["R1"][n]
        h.interval(p, m["G"])
        h.flag(f"{p}/draws", [0, 1, 2, 3, 4, 5])
        h.word(f"{p}/word", m["word"])
        h.num(f"{p}/G2_against_scratch_with_twice_the_steps", m["G2"])
        h.flag(f"{p}/G2_draws", [0, 1, 2])
        carries = h.get(f"{p}/carries")
        h.words.append((f"{p}/carries", None if carries is None else strip_e(carries), m["carries"], (None if carries is None else strip_e(carries)) == m["carries"]))
        cur = f"{p}/the_curves_gain_against_the_same_from_scratch_runs_printed_and_no_second_finding"
        h.nums(f"{cur}/per_draw", m["curves_gain_draws_0_to_2"]["values"])
        h.num(f"{cur}/mean", m["curves_gain_draws_0_to_2"]["m"])
        h.flag(f"{cur}/draws", [0, 1, 2])
        marks_block(h, p, f"R1 {n}")

    # ---- R2
    p, m = "R2", s["R2"]
    h.interval(p, m["DD"])
    h.flag(f"{p}/draws", [0, 1, 2, 3, 4, 5])
    h.word(f"{p}/word", m["word"])
    h.num(f"{p}/E_wider_minus_E_small", m["E_difference"])
    if "sentence" in tables["R2"]:
        h.word(f"{p}/sentence", f"this design could tell a change of {m['could_tell']:.4f} from none")
        h.flag(f"{p}/a_change_of_a_point_or_more_is_excluded", m["a_point_or_more_excluded"])
    b = f"{p}/printed_beside_and_deciding_nothing"
    h.interval(f"{b}/draws 0 to 2 alone", m["beside"]["draws_0_to_2"])
    h.interval(f"{b}/draws 3 to 5 alone (the labelled images no experiment has used)", m["beside"]["draws_3_to_5"])
    for a in PROJECT:
        h.num(f"{b}/each start by itself (agreeing counts are not confirmations)/{a}", m["beside"]["by_start"][a]["m"])
    for a in ("scratch", "scratch_b"):
        h.num(f"{b}/each initialisation by itself (agreeing counts are not confirmations)/{a}", m["beside"]["by_initialisation"][a]["m"])
    slow = f"{b}/DD at 0.0003 on draws 0 to 2 (no word)"
    h.interval(f"{slow}/interval", m["beside"]["slow_draws_0_to_2"])
    h.flag(f"{slow}/draws", [0, 1, 2])
    marks_block(h, p, "R2")

    # ---- R3
    for key_t in tables["R3"]:
        kind, n, v, dr = [x.strip() for x in key_t.split(",")]
        a, b_ = re.match(r"draws (\d) to (\d)", dr).groups()
        key_m = f"{kind} {n} {v} draws {a}-{b_}"
        p, m = f"R3/{key_t}", s["R3"][key_m]
        h.interval(p, m["x"])
        h.flag(f"{p}/draws", list(range(int(a), int(b_) + 1)))
        h.word(f"{p}/word", m["word"])
        h.nums(f"{p}/seed_by_seed", m["by_seed"])
        if "resolves" in tables["R3"][key_t]:
            h.num(f"{p}/resolves", m["beside"])
        marks_block(h, p, f"R3 {key_m}")
    h.flags.append(("R3: the same ten entries", sorted(tables["R3"]), len(s["R3"]), len(tables["R3"]) == len(s["R3"]) == 10))

    # ---- R4
    for n in (SMALL, WIDER):
        for v in ("fast", "slow"):
            p, m = f"R4/{n}/{v}", s["R4"][f"{n} {v}"]
            for x in ("U", "N", "C1", "C2"):
                h.num(f"{p}/set_means/{x}", m["m"][x])
            h.num(f"{p}/w_P", m["w_P"])
            h.num(f"{p}/w_C", m["w_C"])
            for mine_key, theirs_key in (("U-C1", "U minus C1"), ("U-C2", "U minus C2"), ("N-C1", "N minus C1"), ("N-C2", "N minus C2")):
                h.num(f"{p}/across/{theirs_key}", m["across"][mine_key])
            h.num(f"{p}/D", m["D"])
            h.num(f"{p}/h_K", m["h_K"])
            h.nums(f"{p}/P_minus_C_per_draw", m["P_minus_C"]["values"])
            h.num(f"{p}/D_with_seed_0_alone", m["D_seed0"])
            h.num(f"{p}/D_with_seed_1_alone", m["D_seed1"])
            conds = h.get(f"{p}/conditions")
            for k, val in conds.items():
                h.flags.append((f"{p}/conditions/{k}", val, m["conditions"][k.split(" ")[0]], val == m["conditions"][k.split(" ")[0]]))
            h.word(f"{p}/word", m["word"])
            h.flag(f"{p}/draws", [0, 1, 2])
            h.flag(f"{p}/differ", m["word"].startswith("the kinds differ"))
            h.flag(f"{p}/sign", 1 if m["D"] > 0 else -1)
            if "resolves" in tables["R4"][n][v]:
                h.num(f"{p}/resolves", m["beside"])
            marks_block(h, p, f"R4 {n} {v}")
        p, m = f"R4/{n}/after_five_labels", s["R4_after_five_labels"][n]
        h.word(f"{p}/word", my_five(m["word"]))
        h.num(f"{p}/D_at_0.002", m["D_fast"])
        h.num(f"{p}/D_at_0.0003", m["D_slow"])
    for v in ("fast", "slow"):
        p, m = f"R4/wider_minus_small/{v}", s["R4_size"][v]
        h.interval(p, m["x"])
        h.flag(f"{p}/draws", [0, 1, 2])
        h.word(f"{p}/word", m["word"])
        theirs_inside = sorted(h.get(f"{p}/the_four_differences_inside_a_kind_at_the_two_sizes"))
        mine_inside = sorted(abs(x) for x in m["inside"].values())
        for i, (a, b_) in enumerate(zip(theirs_inside, mine_inside)):
            h.numbers.append((f"{p}/the_four_differences_inside_a_kind_at_the_two_sizes (sorted)/{i}", a, b_, abs(a - b_)))
        if "resolves" in tables["R4"]["wider_minus_small"][v]:
            h.num(f"{p}/resolves", m["beside"])
        marks_block(h, p, f"R4 size {v}")

    # ---- R5
    for n in (SMALL, WIDER):
        p, m = f"R5/{n}", s["R5"][n]
        for a in PROJECT:
            h.num(f"{p}/own_threshold/{a}", m["reading_1"]["project"][a])
            h.num(f"{p}/threshold_from_the_140_training_eyes/{a}", m["reading_2"]["project"][a])
        for a in CURVES:
            h.num(f"{p}/own_threshold/{a}", m["reading_1"]["curves"][a])
            h.num(f"{p}/threshold_from_the_140_training_eyes/{a}", m["reading_2"]["curves"][a])
        for a in PROJECT + CURVES:
            h.nums(f"{p}/thresholds/{a}", [m["thresholds"][a]["own"], m["thresholds"][a]["from_the_140"]])
        g = f"{p}/lowest_of_this_projects_four_minus_highest_of_the_curves_four"
        h.num(f"{g}/own_threshold", m["reading_1"]["gap"])
        h.num(f"{g}/threshold_from_the_140_training_eyes", m["reading_2"]["gap"])
        h.nums(f"{p}/that_gap_without_one_validation_eye_own_threshold", [m["gap_at_own_thresholds_without_one_eye"]["lowest"], m["gap_at_own_thresholds_without_one_eye"]["highest"]])
        h.word(f"{p}/word", m["word"])
    p, m = "R5/wider_minus_small", s["R5_size"]
    h.interval(f"{p}/own_threshold", m["reading_1"])
    h.interval(f"{p}/threshold_from_the_140_training_eyes", m["reading_2"])
    h.word(f"{p}/word", m["word"])

    # ---- the spreads
    for key_t in tables["spreads"]["initialisations"]:
        n, v, _ = [x.strip() for x in key_t.split(",")]
        nd = h.get(f"spreads/initialisations/{key_t}/draws")
        m = s["apart"]["two_initialisations"][f"{n} {v} draws 0-{nd - 1}"]
        h.num(f"spreads/initialisations/{key_t}/root_mean_square", m["rms"])
        h.num(f"spreads/initialisations/{key_t}/mean", m["mean"])
    for key_t in tables["spreads"]["seeds_of_a_pretraining"]:
        n, v, what = [x.strip() for x in key_t.split(",")]
        x = what.split("_")[0]
        nd = h.get(f"spreads/seeds_of_a_pretraining/{key_t}/draws")
        m = s["apart"]["two_seeds_of_a_pre_training"][f"{x} {n} {v} draws 0-{nd - 1}"]
        h.num(f"spreads/seeds_of_a_pretraining/{key_t}/root_mean_square", m["rms"])
        h.num(f"spreads/seeds_of_a_pretraining/{key_t}/mean", m["mean"])

    # ---- every cell
    rows = tables["cells"]
    for i, row in enumerate(rows):
        key = f"{row['net']}|{row['init']}|{row['variant']}|{row['draw']}"
        m = s["per_cell"][key]
        p = f"cells/{i}"
        for name in ("net", "init", "variant", "draw"):
            h.get(f"{p}/{name}")
        h.num(f"{p}/S", m["S"])
        h.num(f"{p}/threshold", m["threshold"])
        h.num(f"{p}/S_on_the_wider_grid", m["S_wider_grid"])
        h.num(f"{p}/threshold_on_the_wider_grid", m["threshold_wider_grid"])
        h.num(f"{p}/S_at_that_threshold", m["S_best"])
        h.num(f"{p}/lost_to_the_threshold_rule", m["loses_to_its_threshold"])
        # two thresholds can give one best score: the thresholds are compared only where the score is no tie
        bt = h.get(f"{p}/best_threshold_of_the_kept_ones_on_the_scored_eyes")
        h.flags.append((f"{p}/best_threshold_of_the_kept_ones_on_the_scored_eyes", bt, m["best_threshold"], bt == m["best_threshold"]))
        h.num(f"{p}/loss_last", m["loss_last_of_the_record"])
        kept = abs(h.get(f"{p}/loss_last") - m["loss_end_mean_last_50"])  # the records keep each loss rounded to six decimals
        h.end_loss_from_kept = max(getattr(h, "end_loss_from_kept", 0.0), kept)
        for name in ("steps", "lr", "wall_s", "s_per_step"):
            h.num(f"{p}/{name}", m[name])
        h.flag(f"{p}/loss_not_finite", m["loss_not_finite"])
        h.num(f"{p}/labelled_share_of_the_five_trained_images", m["labelled_share_of_the_five"])
        h.num(f"{p}/share_marked_on_the_five_trained_images", m["marked_share_of_the_five"])
        h.num(f"{p}/share_marked_on_the_validation_eyes", m["marked_share_of_the_ten"])
        h.flag(f"{p}/ceiling", m["ceiling"])
        again = h.get(f"{p}/made_again")
        mine = "new" if m["made_again"] is None else ("made again: equal" if m["made_again"] else "MADE AGAIN: NOT EQUAL")
        h.words.append((f"{p}/made_again", again, mine, again == mine))
        h.flag(f"{p}/S_is_the_records_mean", abs(m["S"] - m["S_summary"]) <= 1e-12)
    h.flags.append(("cells: rows of the table maker and cells of the second computation", len(rows), len(s["per_cell"]), len(rows) == len(s["per_cell"])))

    # ---- the head of the tables
    h.flag("records/cells", s["cells"])
    h.flag("records/cells_with_a_ceiling", [f"{k.split('|')[0]} {k.split('|')[2]} d{k.split('|')[3]} {k.split('|')[1]}" for k in s["checks"]["ceilings"]])
    h.flag("records/cells_made_again_that_are_not_equal", s["checks"]["made_again_not_equal"])
    h.flag("records/every_S_is_its_records_mean", s["checks"]["largest_difference_of_S_to_the_summary_of_the_record"] <= 1e-12)
    h.flag("addendum_sha256", s["addendum_sha256"])

    # ---- what was not compared
    all_leaves: list[str] = []

    def walk(x, path: str) -> None:  # noqa: ANN001
        if isinstance(x, dict):
            for k, v in x.items():
                walk(v, f"{path}/{k}" if path else k)
        elif isinstance(x, list):
            for i, v in enumerate(x):
                walk(v, f"{path}/{i}")
        else:
            all_leaves.append(path)

    walk(tables, "")
    not_seen = [p for p in all_leaves if p not in h.seen]
    groups: dict[str, int] = {}
    for p in not_seen:
        g = re.sub(r"/\d+(/|$)", r"/*\1", p)
        g = re.sub(r"^(R3)/[^/]+/", r"\1/*/", g)
        g = re.sub(r"/(unet_w32|unet)(/|$)", r"/<net>\2", g)
        g = re.sub(r"/(fast|slow)(/|$)", r"/<rate>\2", g)
        groups[g] = groups.get(g, 0) + 1

    worst = max(h.numbers, key=lambda r: r[3])
    exact = sum(1 for r in h.numbers if r[1] == r[2])
    bad_numbers = [r for r in h.numbers if r[3] > TOL]
    bad_words = [w for w in h.words if not w[3]]
    bad_flags = [f for f in h.flags if not f[3]]
    out = dict(largest_difference_of_an_end_loss_formed_from_the_50_kept_losses=getattr(h, "end_loss_from_kept", None), leaves_of_the_tables=len(all_leaves), leaves_held_against_the_second_computation=len(h.seen), numbers_compared=len(h.numbers), numbers_equal_to_the_last_bit=exact,
               numbers_within_1e_12=len(h.numbers) - len(bad_numbers), largest_difference=dict(path=worst[0], tables=worst[1], second=worst[2], difference=worst[3]),
               numbers_that_differ=[dict(path=r[0], tables=r[1], second=r[2], difference=r[3]) for r in bad_numbers],
               words_compared=len(h.words), words_equal=len(h.words) - len(bad_words), words_that_differ=[dict(path=w[0], tables=w[1], second=w[2]) for w in bad_words],
               flags_compared=len(h.flags), flags_equal=len(h.flags) - len(bad_flags), flags_that_differ=[dict(path=f[0], tables=f[1], second=f[2]) for f in bad_flags],
               not_compared=groups)
    (HERE / "compare.json").write_text(json.dumps(out, indent=1))
    print(f"leaves of the table maker's output: {len(all_leaves)}; held against the second computation: {len(h.seen)}; not compared: {len(not_seen)}")
    print(f"NUMBERS compared: {len(h.numbers)}; equal to the last bit: {exact}; within 1e-12: {len(h.numbers) - len(bad_numbers)}; largest difference {worst[3]:.3e} at {worst[0]}")
    for r in bad_numbers[:40]:
        print(f"   DIFFERS {r[0]}: tables {r[1]!r}, second {r[2]!r}")
    print(f"   (the end loss formed from the 50 kept losses, which the records round to six decimals, differs from the record's own by at most {getattr(h, 'end_loss_from_kept', 0.0):.2e})")
    print(f"WORDS compared: {len(h.words)}; equal: {len(h.words) - len(bad_words)}")
    for w in bad_words[:60]:
        print(f"   DIFFERS {w[0]}: tables {w[1]!r} | second {w[2]!r}")
    print(f"FLAGS, lists and marks compared: {len(h.flags)}; equal: {len(h.flags) - len(bad_flags)}")
    for f in bad_flags[:60]:
        print(f"   DIFFERS {f[0]}: tables {f[1]!r} | second {f[2]!r}")
    print("NOT COMPARED (leaves of the tables by kind):")
    for g, c in sorted(groups.items()):
        print(f"   {c:5d}  {g}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
