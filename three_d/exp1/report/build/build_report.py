"""Builds report.md of stage S of experiment 3D-1 from the parts of report/build/parts.

The prose stands in the parts.  This script fills in three kinds of places:

    [[Q:name]]   a quote of a fixed text, of the format, of the coordinator's amendments or of the
                 disclosures.  Every quote is searched in its file before it is used (white space
                 collapsed, the marks of bold type and of quoted blocks taken away); the build stops
                 if one is not found.
    [[T:name]]   a table.  A table is either cut out of report/tables/tables.md, which was made from
                 the frozen files and checked there, or made here from a frozen file (the guard,
                 the gate), with exact decimal arithmetic on the digits that the file holds.
    [[V:name]]   one value read from a frozen file, or the time of the build.

It reads files only.  It runs no file of the harness, of the reading, of the protocol or of the
gate, and it writes nothing outside report/.
"""

from __future__ import annotations

import datetime
import hashlib
import json
import re
import sys
from decimal import ROUND_HALF_EVEN, Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPORT = HERE.parent
EXP = REPORT.parent
PARTS = HERE / "parts"
RUNS = EXP / "harness" / "runs"

FILES = {
    "P": EXP / "protocol" / "protocol.md",
    "A1": EXP / "protocol" / "addendum_1.md",
    "A2": EXP / "protocol" / "addendum_2.md",
    "F": EXP / "reading" / "records" / "FORMAT.md",
    "S": EXP / "reading" / "SILENCES.md",
    "C": EXP / "COORDINATOR.md",
    "D": EXP / "DISCLOSURES.md",
}
FIXED_DIGESTS = {
    "P": "6350e1276309ecc5f6e6af3c09d350fd52dddf910607eca6fa13faa300df6ba4",
    "A1": "be3203b755e4ecc4ba641551928ba8ef0b916cd0947114415d1069a1d71b578e",
    "A2": "afba01c66815823c2ad83b110c808fabd3af0ae383c7bc6da8fe045ff21c2007",
}

ARMS = ["R", "H", "N", "Z", "X", "R0", "2D-V", "2D-P"]
ROWS = ["S1", "S2", "S2x", "S3", "S4", "S4-K", "S5"]
ARMS_OF_A_ROW = {
    "S1": ["R", "H"],
    "S2": ["H", "R"],
    "S2x": ["R", "X"],
    "S3": ["R", "Z", "X"],
    "S4": ["R", "N"],
    "S4-K": ["R", "N", "2D-V"],
    "S5": ["R", "2D-V"],
}
TAUGHT_ON = {
    "R": "the random family, eyes 6001 to 6005 (the main arm)",
    "H": "the held family, the family of the test, eyes 6001 to 6005",
    "N": "the random family, tube fields 7001 to 7005",
    "Z": "the stack as built (the control family), eyes 6001 to 6005",
    "X": "the fixed family (one physics), eyes 6001 to 6005",
    "R0": "as R, with no tail in half of its scans",
    "2D-V": "2D: the largest value over the 16 samples of R's volumes",
    "2D-P": "2D: the instrument's own picture of the same scans",
}


def normal(text: str) -> str:
    text = text.replace("**", "")
    text = re.sub(r"(?m)^\s*>\s?", "", text)
    return re.sub(r"\s+", " ", text).strip()


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path: Path):
    with open(path) as handle:
        return json.load(handle)


def digits(value: float) -> Decimal:
    return Decimal(repr(value))


def fixed(value: Decimal, places: int) -> str:
    return str(value.quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_EVEN))


def signed(value: Decimal, places: int) -> str:
    text = fixed(value, places)
    return text if text.startswith("-") else "+" + text


# ----------------------------------------------------------------------------- quotes


def read_quotes() -> dict:
    book = load(HERE / "quotes.json")
    texts = {key: normal(path.read_text()) for key, path in FILES.items()}
    for key, digest in FIXED_DIGESTS.items():
        found = sha256(FILES[key])
        if found != digest:
            sys.exit(f"the fixed text {FILES[key]} has the digest {found}, not {digest}")
    quotes = {}
    missing = []
    for name, entry in book.items():
        source, text = entry["file"], entry["text"]
        if normal(text) not in texts[source]:
            missing.append(name)
        quotes[name] = text
    if missing:
        sys.exit("quotes that do not stand in their file: " + ", ".join(missing))
    return quotes


# ----------------------------------------------------------------------------- tables.md


class Tables:
    def __init__(self) -> None:
        self.lines = (REPORT / "tables" / "tables.md").read_text().split("\n")

    def index(self, start: str, after: int = 0) -> int:
        for number in range(after, len(self.lines)):
            if self.lines[number].startswith(start):
                return number
        sys.exit(f"no line of tables.md begins with {start!r}")

    def between(self, start: str, end: str, keep_start: bool = True) -> list[str]:
        first = self.index(start)
        last = self.index(end, first + 1)
        chosen = self.lines[first if keep_start else first + 1 : last]
        while chosen and not chosen[-1].strip():
            chosen.pop()
        while chosen and not chosen[0].strip():
            chosen.pop(0)
        return chosen

    def table_after(self, start: str) -> list[str]:
        first = self.index(start)
        number = first
        while not self.lines[number].startswith("|"):
            number += 1
        chosen = []
        while number < len(self.lines) and self.lines[number].startswith("|"):
            chosen.append(self.lines[number])
            number += 1
        return chosen


REPLACED_IN_A_CUT = [
    ("Differences of the rate e (part 3.7)", "Differences of the rate e (Annex 3.7)"),
    ("stand in part 2 (row S4)", "stand in section C (row S4)"),
    ("stand in part 2 (rows S4-K and S5)", "stand in section C (rows S4-K and S5)"),
    ("see part 5)", "see Annex 5)"),
    ("stands in 3.7.", "stands in Annex 3.7."),
]

# How the reads of the test eyes are told (amendment A29, point 1; DISCLOSURES.md, item 28): each of
# these sentences of the tables must stand exactly once in the cut annex, and is replaced there.
RETOLD_IN_THE_ANNEX = [
    (
        "| on the answers of the threshold fields, before the test eyes were read |",
        "| on the answers of the threshold fields, before the queue's first job on the test eyes |",
    ),
    (
        "were held against both scorers before any test eye was read (",
        "were held against both scorers before the queue's first job on the test eyes (",
    ),
    (
        "| cuts in force when the test eyes were first read |",
        "| cuts in force when the queue's first job on the test eyes started |",
    ),
    (
        "| the test eyes were first read |",
        "| the queue's first job on the test eyes started |",
    ),
]


def moved(lines: list[str]) -> list[str]:
    text = "\n".join(lines)
    for old, new in REPLACED_IN_A_CUT:
        text = text.replace(old, new)
    return text.split("\n")


def row_cut(tables: Tables, number: str, following: str) -> str:
    whole = tables.between(f"### {number} Row", following)
    for place, line in enumerate(whole):
        if line.startswith("The guard for the arms of the row"):
            return "\n".join(moved(whole[place:]))
    sys.exit(f"the row {number} has no line on its guard")


def annex(tables: Tables) -> str:
    chosen = tables.between("## 3. The scores of every run", "<!-- END OF THE TABLES FOR THE REPORT")
    out = []
    for line in moved(chosen):
        if line.startswith("### "):
            line = "#### Annex " + line[4:]
        elif line.startswith("## "):
            line = "### Annex " + line[3:]
        out.append(line)
    text = "\n".join(out)
    for old, new in RETOLD_IN_THE_ANNEX:
        if text.count(old) != 1:
            sys.exit(f"the annex has {text.count(old)} times, not once: {old!r}")
        text = text.replace(old, new)
    return text


# ----------------------------------------------------------------------------- the guard


def guard_entries(trained: dict) -> list[dict]:
    line = digits(trained["line"])
    rows = []
    for part, n in (("at_2000", 2000), ("at_4000", 4000)):
        for arm in ARMS:
            if arm not in trained[part]:
                continue
            entry = trained[part][arm]
            first = digits(entry[f"loss_at_{n}"])
            second = digits(entry[f"loss_at_{2 * n}"])
            ratio = digits(entry["ratio"])
            if abs(second / first - ratio) > Decimal("1e-12"):
                sys.exit(f"the ratio of {arm} at {n} is not the second loss over the first")
            word = entry["word"]
            if (ratio >= line) != (word == "trained out"):
                sys.exit(f"the word of {arm} at {n} is not the side of the line of its ratio")
            turn = (line * first - second) / second * 100
            rows.append(
                {
                    "arm": arm,
                    "n": n,
                    "first": first,
                    "second": second,
                    "ratio": ratio,
                    "less": ratio - line,
                    "fall": (1 - ratio) * 100,
                    "turn": turn,
                    "word": word,
                }
            )
    return rows


def guard_table(trained: dict) -> str:
    head = (
        "| arm | steps: n to 2 n | loss after n steps | loss after 2 n steps | ratio | line | "
        "ratio less line (computed) | the loss fell by (computed: 1 less the ratio) | "
        "for the word to turn, the loss after 2 n steps would have had to be (computed) | word |"
    )
    out = [head, "|---|---|---|---|---|---|---|---|---|---|"]
    for row in guard_entries(trained):
        turn = row["turn"]
        turned = f"{fixed(abs(turn), 2)} % {'higher' if turn > 0 else 'lower'}"
        out.append(
            f"| {row['arm']} | {row['n']:,} to {2 * row['n']:,} | {fixed(row['first'], 6)} | "
            f"{fixed(row['second'], 6)} | {fixed(row['ratio'], 6)} | 0.95 | "
            f"{signed(row['less'], 6)} | {fixed(row['fall'], 2)} % | {turned} | `{row['word']}` |"
        )
    return "\n".join(out)


def arms_table(trained: dict) -> str:
    out = [
        "| arm | what it was taught on | rows that read it | word at 2,000 steps | "
        "trained again with 4,000 steps on three seeds | word at 4,000 steps |",
        "|---|---|---|---|---|---|",
    ]
    for arm in ARMS:
        rows = [row for row in ROWS if arm in ARMS_OF_A_ROW[row]]
        if arm == "R0":
            reads = "none (its scores stand beside R's)"
        elif arm == "2D-P":
            reads = "none (it stands beside S4-K and S5)"
        elif len(rows) == len(ROWS):
            reads = "all seven: " + ", ".join(rows)
        else:
            reads = ", ".join(rows)
        again = arm in trained["at_4000"]
        second = f"`{trained['at_4000'][arm]['word']}`" if again else "no entry"
        out.append(
            f"| {arm} | {TAUGHT_ON[arm]} | {reads} | `{trained['at_2000'][arm]['word']}` | "
            f"{'yes' if again else 'no'} | {second} |"
        )
    return "\n".join(out)


def rows_table(making: dict) -> str:
    out = [
        "| row | its arms | of them `not trained out` at 2,000 steps | read at | "
        "of them `not trained out` at 4,000 steps | `word` |",
        "|---|---|---|---|---|---|",
    ]
    for row in ROWS:
        entry = making[row]
        arms = ARMS_OF_A_ROW[row]
        held = [arm for arm in entry["trained_out"] if arm != "2D-P"]
        if held != arms:
            sys.exit(f"the arms of {row} in making 1 are {held}, not {arms}")
        first = [arm for arm in arms if entry["trained_out"][arm]["at_2000"] == "not trained out"]
        second = [arm for arm in arms if entry["trained_out"][arm]["at_4000"] == "not trained out"]
        if entry["word"] != "not decided: not trained out" or not second:
            sys.exit(f"the row {row} is not as this report was written for")
        out.append(
            f"| {row} | {', '.join(arms)} | {', '.join(first)} | {entry['read_at_steps']:,} steps | "
            f"{', '.join(second)} | `{entry['word']}` |"
        )
    return "\n".join(out)


def seeds_table(trained: dict) -> tuple[str, Decimal, Decimal]:
    line = digits(trained["line"])
    out = [
        "| arm | seed | loss after 2,000 steps (run of that seed) | loss after 4,000 steps "
        "(run of that seed with 4,000 steps) | ratio (computed) | read by the guard |",
        "|---|---|---|---|---|---|",
    ]
    spans = []
    for arm in ARMS:
        if arm not in trained["at_4000"]:
            continue
        ratios = []
        for seed in (0, 1, 2):
            first = digits(load(RUNS / f"{arm}_s{seed}" / "record.json")["fixed_windows_lumen_loss"])
            second = digits(
                load(RUNS / f"{arm}_s{seed}_4000" / "record.json")["fixed_windows_lumen_loss"]
            )
            ratio = second / first
            if seed == 0:
                entry = trained["at_2000"][arm]
                if first != digits(entry["loss_at_2000"]) or second != digits(entry["loss_at_4000"]):
                    sys.exit(f"the record of {arm}, seed 0, is not as trained_out.json has it")
            ratios.append(ratio)
            out.append(
                f"| {arm} | {seed} | {fixed(first, 6)} | {fixed(second, 6)} | {fixed(ratio, 6)} | "
                f"{'yes' if seed == 0 else 'no'} |"
            )
        spans.append(max(ratios) - min(ratios))
    return "\n".join(out), min(spans), max(spans)


# ----------------------------------------------------------------------------- the making


def caught(making: dict, row: str) -> str:
    out = []
    for key, steps in (("comparisons", "4,000"), ("comparisons_at_2000_steps", "2,000")):
        given = [
            f"`{name}` {entry['caught_nine_in_ten']}"
            for name, entry in making[row][key].items()
            if entry["caught_nine_in_ten"] is not None
        ]
        if given:
            out.append(f"From the runs of {steps} steps: " + "; ".join(given) + ".")
    return " ".join(out)


def disagree(making: dict, row: str) -> dict:
    found = {}
    for key in ("comparisons", "comparisons_at_2000_steps"):
        found[key] = [
            name
            for name, entry in making[row][key].items()
            if entry.get("rows_disagree_in_sign") is True
        ]
    return found


# ----------------------------------------------------------------------------- the gate


def c2c_grid(gate: dict) -> str:
    rows = gate["steps"]["9 printed for the report"]["by_the_maker"][
        "C1_to_C4_of_the_training_scans_printed_and_not_asked"
    ]["rows"]
    grid = {}
    for row in rows:
        if 7001 <= row["field"] <= 7006:
            zones = {name: (mean, sd) for name, mean, sd in row["C2c"]}
            grid[(row["field"], row["q"])] = (zones["zone1"][0], row["C2c_within_its_bound"])
    if len(grid) != 36:
        sys.exit("the gate does not hold 36 scans of the tube fields")
    out = [
        "| tube field | scan 0 | scan 1 | scan 2 | scan 3 | scan 4 | scan 5 |",
        "|---|---|---|---|---|---|---|",
    ]
    outside = []
    for field in range(7001, 7007):
        cells = []
        for q in range(6):
            value, inside = grid[(field, q)]
            cells.append(f"{value}" if inside else f"**{value}** (outside)")
            if not inside:
                outside.append((field, q, value))
        out.append(f"| {field} | " + " | ".join(cells) + " |")
    if outside != [(7001, 1, 0.8975)]:
        sys.exit(f"the scans outside the bound are {outside}")
    return "\n".join(out)


# ----------------------------------------------------------------------------- from the fixed text


def families_table() -> str:
    """The table of addendum 1, E.2, for the three formed families, as the fixed text has it."""
    lines = FILES["A1"].read_text().split("\n")
    heads = [n for n, line in enumerate(lines) if line.startswith("### E.2 To 12.3 (the families)")]
    if len(heads) != 1:
        sys.exit("addendum 1 does not have one section E.2")
    number = heads[0] + 1
    while not lines[number].startswith("|"):
        number += 1
    chosen = []
    while lines[number].startswith("|"):
        chosen.append(lines[number])
        number += 1
    if chosen[0] != "| | fixed | random | held |" or len(chosen) != 12:
        sys.exit(f"the table of E.2 is not as this report was written for: {len(chosen)} lines")
    if not chosen[-1].startswith("| composition |"):
        sys.exit("the table of E.2 does not end with the composition")
    chosen[0] = "| (addendum 1, E.2) | fixed | random | held |"
    return "\n".join(chosen)


# ----------------------------------------------------------------------------- the queue's log


def training_times() -> str:
    """How long the trainings took, counted from the lines of the queue's log."""
    pattern = re.compile(r"^(\S+) end\s+train (\S+?)_s(\d)(?:_(\d+))? after (\d+) s \(exit 0,")
    found: dict[tuple[str, int], list[int]] = {}
    count = 0
    for line in (RUNS / "queue.log").read_text().split("\n"):
        match = pattern.match(line)
        if not match:
            continue
        arm, steps = match.group(2), int(match.group(4) or 2000)
        kind = "2D" if arm.startswith("2D") else "3D"
        found.setdefault((kind, steps), []).append(int(match.group(5)))
        count += 1
    expected = {
        ("3D", 2000): 18,
        ("3D", 4000): 16,
        ("3D", 8000): 5,
        ("2D", 2000): 6,
        ("2D", 4000): 4,
        ("2D", 8000): 1,
    }
    if count != 50 or {key: len(value) for key, value in found.items()} != expected:
        sys.exit(f"the trainings of the queue's log are not the 50 of this report: {count}")

    def span(kind: str, steps: int) -> str:
        seconds = found[(kind, steps)]
        if len(seconds) == 1:
            return f"{seconds[0]:,} s (1 run)"
        return f"{min(seconds):,} to {max(seconds):,} s ({len(seconds)} runs)"

    total = sum(sum(value) for value in found.values())
    lines = [line for line in (RUNS / "queue.log").read_text().split("\n") if line.strip()]
    if " queue started" not in lines[0] or not lines[-1].endswith("queue ended: every job is done"):
        sys.exit("the queue's log does not begin with its start and end with its end")
    start, end = (
        datetime.datetime.strptime(line.split(" ")[0], "%Y-%m-%dT%H:%M:%SZ") for line in (lines[0], lines[-1])
    )
    hours = (end - start).total_seconds() / 3600
    return (
        f"A 3D training of 2,000 steps took {span('3D', 2000)}, one of 4,000 steps {span('3D', 4000)} "
        f"and one of 8,000 steps {span('3D', 8000)}. A 2D training took {span('2D', 2000)}, "
        f"{span('2D', 4000)} and {span('2D', 8000)}, in the same order of steps. The 50 trainings took "
        f"{total / 3600:.1f} hours together; the queue ran for {hours:.1f} hours, from "
        f"{start.strftime('%H:%M:%S')} to {end.strftime('%H:%M:%S')} UTC."
    )


def items_told(disclosures: str, part: str) -> int:
    """Every item of DISCLOSURES.md stands in section F, once, under its number."""
    numbers = [int(n) for n in re.findall(r"(?m)^(\d+)\. \*\*", disclosures)]
    if numbers != list(range(1, len(numbers) + 1)):
        sys.exit(f"the items of DISCLOSURES.md are not numbered 1 to n: {numbers}")
    for number in numbers:
        told = len(re.findall(rf"\*\*Item {number}\. ", part))
        if told != 1:
            sys.exit(f"item {number} of DISCLOSURES.md stands {told} times in section F")
    said = re.search(r"It has (\d+) items\. All (\d+) stand here", part)
    if not said or {int(said.group(1)), int(said.group(2))} != {len(numbers)}:
        sys.exit("section F does not say how many items the list has")
    return len(numbers)


# ----------------------------------------------------------------------------- the build


def main() -> None:
    quotes = read_quotes()
    tables = Tables()
    trained = load(RUNS / "trained_out.json")
    making = load(RUNS / "makings" / "making_1.json")
    gate = load(EXP / "gate" / "gate.json")
    scores = load(RUNS / "scores.json")

    if sha256(RUNS / "makings" / "making_1.json") != sha256(RUNS / "makings" / "making_2.json"):
        sys.exit("the two makings are not the same bytes")

    main_scores = scores["runs"]["R_s0_4000"]["own"]["main"]
    bands = [
        digits(main_scores[f"U.{name}.positives"]) for name in ("10_15", "15_25", "25_up")
    ]
    shares = [fixed(band / sum(bands) * 100, 1) for band in bands]

    seeds, least_span, greatest_span = seeds_table(trained)
    now = datetime.datetime.now(datetime.timezone.utc)

    step_6b = gate["steps"]["6b every read of a test eye in the record of processes"]
    freeze = load(RUNS / "freeze.json")
    twins = sorted(name for name in freeze["files"] if name.endswith("_8000/weights.pt"))
    if twins != [f"{arm}_s0_8000/weights.pt" for arm in sorted(trained["at_4000"])]:
        sys.exit(f"the weights of the twins of 8,000 steps in the freeze are {twins}")
    if any("8000" in run for run in scores["runs"]):
        sys.exit("a twin of 8,000 steps has scores")
    records = {
        steps: load(RUNS / f"R_s0{suffix}" / "record.json")["generator_seed"]
        for steps, suffix in ((2000, ""), (4000, "_4000"), (8000, "_8000"))
    }
    if records != {2000: [0, 0], 4000: [0, 0, 4000], 8000: [0, 0, 8000]}:
        sys.exit(f"the generators of the runs of R, seed 0, are {records}")
    if load(RUNS / "2D-V_s0" / "record.json")["parameters"] != 118356:
        sys.exit("the 2D network does not have 118,356 weights")
    items = items_told(FILES["D"].read_text(), (PARTS / "70_not_as_planned.md").read_text())

    made = {
        "T:guard": guard_table(trained),
        "T:arms": arms_table(trained),
        "T:rows": rows_table(making),
        "T:seeds": seeds,
        "T:words": "\n".join(tables.table_after("### 2.0 All seven rows")),
        "T:runs": "\n".join(tables.table_after("### 1.2 The runs whose scores stand")),
        "T:row:S1": row_cut(tables, "2.1", "### 2.2 Row"),
        "T:row:S2": row_cut(tables, "2.2", "### 2.3 Row"),
        "T:row:S2x": row_cut(tables, "2.3", "### 2.4 Row"),
        "T:row:S3": row_cut(tables, "2.4", "### 2.5 Row"),
        "T:row:S4": row_cut(tables, "2.5", "### 2.6 Row"),
        "T:row:S4-K": row_cut(tables, "2.6", "### 2.7 Row"),
        "T:row:S5": row_cut(tables, "2.7", "## 3. The scores of every run"),
        "T:anatomy": "\n".join(tables.table_after("### 6.1 The word on 'anatomy'")),
        "T:tubes": "\n".join(tables.table_after("### 6.3 The tubes of every tube field")),
        "T:room": "\n".join(tables.table_after("### 6.5 The least room of each check")),
        "T:c2c": c2c_grid(gate),
        "T:annex": annex(tables),
        "T:families": families_table(),
        "V:gate_6b": step_6b["what_this_step_reads"],
        "V:times": training_times(),
        "V:now": now.strftime("%H:%M UTC on %-d %B %Y"),
        "V:share_10_15": shares[0],
        "V:share_15_25": shares[1],
        "V:share_25_up": shares[2],
        "V:least_span": fixed(least_span, 3),
        "V:greatest_span": fixed(greatest_span, 3),
    }
    if shares != ["46.1", "26.0", "27.9"]:
        sys.exit(f"the shares of the bands of U are {shares}")
    for row in ROWS:
        made[f"T:caught:{row}"] = caught(making, row)
    expected = {
        "S1": {"comparisons": ["R-rule.U.all"], "comparisons_at_2000_steps": ["R-rule.U.all"]},
        "S2": {"comparisons": [], "comparisons_at_2000_steps": []},
        "S2x": {"comparisons": [], "comparisons_at_2000_steps": []},
        "S3": {"comparisons": ["X-Z.L.all", "X-Z.U.all"], "comparisons_at_2000_steps": []},
        "S4": {
            "comparisons": ["R-N.L.all", "R-N.L.all.eye6006"],
            "comparisons_at_2000_steps": ["R-N.L.all", "R-N.L.all.eye6006"],
        },
        "S4-K": {"comparisons": [], "comparisons_at_2000_steps": []},
        "S5": {"comparisons": [], "comparisons_at_2000_steps": []},
    }
    for row in ROWS:
        if disagree(making, row) != expected[row]:
            sys.exit(f"rows_disagree_in_sign of {row} is {disagree(making, row)}")

    text = "\n\n".join(
        part.read_text().strip("\n") for part in sorted(PARTS.glob("*.md"))
    )

    def fill(match: re.Match) -> str:
        kind, name = match.group(1), match.group(2)
        if kind == "Q":
            if name not in quotes:
                sys.exit(f"no quote named {name}")
            return "“" + normal(quotes[name]) + "”"
        key = f"{kind}:{name}"
        if key not in made:
            sys.exit(f"nothing is made for {key}")
        return made[key]

    text = re.sub(r"\[\[([QTV]):([^\]]+)\]\]", fill, text)
    if "[[" in text:
        sys.exit("a place of the parts was not filled")
    (REPORT / "report.md").write_text(text + "\n")
    used = set(re.findall(r"\[\[Q:([^\]]+)\]\]", "\n".join(p.read_text() for p in PARTS.glob("*.md"))))
    unused = sorted(set(quotes) - used)
    print("report.md written:", len(text.split("\n")), "lines,", len(text.encode()), "bytes")
    print("quotes held against their files:", len(quotes), "; used:", len(used))
    print("items of DISCLOSURES.md told in section F:", items)
    if unused:
        print("quotes not used:", ", ".join(unused))


if __name__ == "__main__":
    main()
