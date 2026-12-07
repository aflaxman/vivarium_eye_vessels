"""The tables of the report of stage S of experiment 3D-1, made from the frozen files.

    nice -n 15 /opt/vev/bin/python -B make_tables.py [--out DIRECTORY]

It reads, and changes nothing of, these files under ``three_d/exp1``:

    harness/runs/makings/making_1.json   the reading that holds: words, sentence names, differences
    harness/runs/scores.json             every score of the first freeze
    harness/runs/scores_step_11.json     the scores of seeds 3 and 4, only where STEP_11_ENDED stands
    harness/runs/trained_out.json        the guard 'trained out'
    harness/runs/test_eyes_begun.json    the cut
    harness/runs/freeze.json             the two scorers, the digests
    harness/runs/rules/rules.json        the search of the seven rules, the best rule
    gate/gate.json                       the word on 'anatomy', the tube fields, the checks

and, for a few lines each, ``queue_start.json``, ``QUEUE_ENDED``,
``scorers_on_the_threshold_fields.json`` and ``rules_against_the_scorers.json`` of
``harness/runs``; the sentences of ``protocol/protocol.md`` that give the three gates of R2 and
the sentence of ``COORDINATOR.md`` (A26, point 7) that says what an edge is; and the bytes of
every file that ``freeze.json`` names, to take their SHA-256; and the lines of
``harness/runs/queue.log``, to count the jobs of the queue; and, for their digests and a
few lines, the three fixed texts with their digest files, ``harness/reading.sha256`` and
what the printing command left (``report_printed_0248.*``); and, where it stands, the
coordinator's own hold of the frozen files (``followup/hold_after_printing/hold.json``).

It writes ``numbers.json`` and ``tables.md`` into its own folder (or into ``--out``). The same
files give the same bytes: nothing of the clock, of the machine or of a random draw is written.

It computes no test and no word. The words, the sentence names, the differences (d_i, mean,
standard deviation), the outcome of every test and what a "no" would have caught are those of
making 1, copied. What it works out itself is marked ``computed`` in ``numbers.json``, each
with how and from which numbers: how far a ratio of the guard lies from the line; the share of
each band of U; how near a difference lies to an edge of a test (amendment A26, point 7); in
how many volumes a score was no number; counts of runs, sentences and files; the SHA-256 of
files.

``numbers.json``: one entry for every value, with the file (below ``three_d/exp1``) and the key
path it came from. A number is written with the digits that the file holds: it is never turned
into a floating-point number on its way. An index of a list is written ``[i]`` in a key path, so
every JSON number of the file is the ``value`` of an entry.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from dataclasses import dataclass, field
from decimal import Decimal, getcontext
from pathlib import Path
from typing import Any, Iterable, Sequence

EXP = Path(__file__).resolve().parents[2]

FILES = {
    "making": "harness/runs/makings/making_1.json",
    "scores": "harness/runs/scores.json",
    "step11": "harness/runs/scores_step_11.json",
    "trained": "harness/runs/trained_out.json",
    "begun": "harness/runs/test_eyes_begun.json",
    "freeze": "harness/runs/freeze.json",
    "rules": "harness/runs/rules/rules.json",
    "gate": "gate/gate.json",
    "start": "harness/runs/queue_start.json",
    "threshold_fields": "harness/runs/scorers_on_the_threshold_fields.json",
    "rules_scorers": "harness/runs/rules_against_the_scorers.json",
    "hold": "followup/hold_after_printing/hold.json",
}
OTHER_MAKING = "harness/runs/makings/making_2.json"
RUNS = "harness/runs"
PROTOCOL = "protocol/protocol.md"
COORDINATOR = "COORDINATOR.md"

ROWS = ("S1", "S2", "S2x", "S3", "S4", "S4-K", "S5")
SHOWN = (
    "L.all",
    "L.capillary",
    "U.all",
    "U.capillary",
    "K3",
    "K2",
    "P.lumen",
    "P.large",
    "P.capillary",
)
NUMBERS_OF_A_RULE = ("L.all", "L.capillary", "U.all", "U.capillary")
TESTS = (
    "counts_at_plus_margin",
    "counts_at_minus_margin",
    "stays_at_or_below_bound",
    "within_bound_of_0",
    "not_decided",
)
# The keys of 'extra' that hold the guard's word or no outcome of a test. Every other key of
# 'extra' is read from the differences; under a word of the guard the report does not carry
# it (COORDINATOR.md, A26, points 14 and 18), and it stands in the annex alone.
EXTRA_BESIDE_THE_WORD = {
    "S1": ("best_rule",),
    "S2": (),
    "S2x": ("x_was_cut",),
    "S3": ("x_was_cut",),
    "S4": ("word_with_thresholds_from_eye_6006",),
    "S4-K": ("wiring", "depth", "runs", "largest_run_share"),
    "S5": ("every_pixel_marked", "runs", "largest_run_share"),
}
EDGE = Decimal("0.00001")
EDGE_SENTENCE = "at most 0.00001 (1e-5"
GATES_OF_R2 = {
    "R2 (i)": ("0.293", "Gate: at most 0.293."),
    "R2 (ii)": ("0.02", "at most 0.02 (assumed;"),
    "R2 (iii), from": ("0.7", "Gate: between 0.7 and 1.5"),
    "R2 (iii), to": ("1.5", "Gate: between 0.7 and 1.5"),
}
NO_WORD = "The guard 'trained out' gives these numbers no word."
DASH = "-"

getcontext().prec = 40


class Lit(str):
    """A number of a file, kept as the digits that the file holds."""

    __slots__ = ()

    @property
    def is_a_number(self) -> bool:
        return self not in ("NaN", "Infinity", "-Infinity")


def read_json(path: Path) -> Any:
    """A JSON file with every number left as its text."""
    return json.loads(path.read_text(), parse_float=Lit, parse_int=Lit, parse_constant=Lit)


def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def path_of(key: Iterable[str | int]) -> list[str]:
    return [f"[{part}]" if isinstance(part, int) else str(part) for part in key]


def look(tree: Any, key: Sequence[str]) -> Any:
    node = tree
    for part in key:
        if isinstance(node, list):
            node = node[int(part[1:-1])]
        else:
            node = node[part]
    return node


@dataclass
class Entry:
    """One value of numbers.json: where it came from, or how it was worked out."""

    ident: str
    value: Any
    file: str | None = None
    key: list[str] | None = None
    computed: str | None = None
    sources: list[dict[str, Any]] = field(default_factory=list)
    text: str | None = None

    @property
    def is_a_number(self) -> bool:
        if isinstance(self.value, Lit):
            return self.value.is_a_number
        return isinstance(self.value, (int, Decimal)) and not isinstance(self.value, bool)


class Book:
    """Every value that the tables use, each with its file and key path."""

    def __init__(self, trees: dict[str, Any]) -> None:
        self.trees = trees
        self.entries: dict[str, Entry] = {}

    def has(self, tag: str, *key: str | int) -> bool:
        try:
            look(self.trees[tag], path_of(key))
        except (KeyError, IndexError, TypeError):
            return False
        return True

    def take(self, tag: str, *key: str | int) -> Entry:
        parts = path_of(key)
        ident = tag + ": " + " -> ".join(parts)
        if ident not in self.entries:
            value = look(self.trees[tag], parts)
            if isinstance(value, (dict, list)):
                raise TypeError(f"{ident} is no single value")
            self.entries[ident] = Entry(ident, value, FILES[tag], parts)
        return self.entries[ident]

    def maybe(self, tag: str, *key: str | int) -> Entry | None:
        return self.take(tag, *key) if self.has(tag, *key) else None

    def take_all(self, tag: str, *key: str | int) -> None:
        """Every single value below a key; an empty list or object gives its length, 0."""
        node = look(self.trees[tag], path_of(key))
        if isinstance(node, dict):
            if not node:
                self.length(tag, *key)
            for name in node:
                self.take_all(tag, *key, name)
        elif isinstance(node, list):
            if not node:
                self.length(tag, *key)
            for index in range(len(node)):
                self.take_all(tag, *key, index)
        else:
            self.take(tag, *key)

    def length(self, tag: str, *key: str | int) -> Entry:
        parts = path_of(key)
        node = look(self.trees[tag], parts)
        return self.made(
            "length of " + tag + ": " + " -> ".join(parts),
            len(node),
            "the number of entries of the list or object under this key",
            [{"file": FILES[tag], "key": parts}],
        )

    def made(
        self, ident: str, value: Any, how: str, sources: Sequence[Entry | dict[str, Any]]
    ) -> Entry:
        ident = "computed: " + ident
        if ident not in self.entries:
            found = [
                (
                    {"file": source.file, "key": source.key}
                    if isinstance(source, Entry) and source.file is not None
                    else {"computed": source.ident} if isinstance(source, Entry) else source
                )
                for source in sources
            ]
            self.entries[ident] = Entry(ident, value, computed=how, sources=found)
        return self.entries[ident]

    def of_a_text(self, ident: str, value: str, file: str, where: str, words: str) -> Entry:
        """A number of a fixed text, typed into this script; the words stand in the file."""
        ident = "text: " + ident
        if ident not in self.entries:
            self.entries[ident] = Entry(ident, Lit(value), file, [where], text=words)
        return self.entries[ident]


def dec(value: Any) -> Decimal:
    if isinstance(value, Entry):
        value = value.value
    return Decimal(str(value))


def fixed(entry: Entry | None, places: int = 4) -> str:
    """A value for a table: a number with so many decimals, anything else as it stands."""
    if entry is None:
        return DASH
    value = entry.value
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, Lit):
        return f"{float(value):.{places}f}" if value.is_a_number else "no number"
    if isinstance(value, (int, Decimal)):
        return f"{float(value):.{places}f}"
    return f"`{value}`"


def whole(entry: Entry | None) -> str:
    if entry is None:
        return DASH
    if entry.value is None:
        return "null"
    number = dec(entry)
    return f"{int(number):,}" if number == number.to_integral_value() else str(entry.value)


def as_held(entry: Entry | None) -> str:
    """A value with the digits that the file holds."""
    if entry is None:
        return DASH
    value = entry.value
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (Lit, int, Decimal)):
        return str(value)
    return f"`{value}`"


def steps_text(steps: int) -> str:
    return f"{steps:,}"


class Page:
    """The lines of tables.md."""

    def __init__(self) -> None:
        self.lines: list[str] = []

    def say(self, *paragraphs: str) -> None:
        for paragraph in paragraphs:
            self.lines += [paragraph, ""]

    def head(self, level: int, title: str) -> None:
        self.say("#" * level + " " + title)

    def table(self, head: Sequence[str], rows: Sequence[Sequence[str]]) -> None:
        self.lines.append("| " + " | ".join(head) + " |")
        self.lines.append("|" + "---|" * len(head))
        for row in rows:
            if len(row) != len(head):
                raise ValueError(f"a row of {len(row)} cells under a head of {len(head)}")
            self.lines.append("| " + " | ".join(row) + " |")
        self.lines.append("")


# ---------------------------------------------------------------------------------------
# The runs


@dataclass(frozen=True)
class Run:
    arm: str
    seed: int
    steps: int
    name: str
    tag: str


def runs_of(book: Book, arms: Sequence[str]) -> list[Run]:
    """The runs of the scores, in a fixed order that is no order by a score: the arms as
    trained_out.json names them, the runs of 2,000 steps before those of 4,000, by seed."""
    found: list[Run] = []
    for tag in ("scores", "step11"):
        if tag not in book.trees:
            continue
        for name in book.trees[tag]["runs"]:
            match = re.fullmatch(r"(.+)_s(\d+)(?:_(\d+))?", name)
            if match is None:
                raise ValueError(f"a run with a name of another form: {name}")
            steps = int(match.group(3) or 2000)
            found.append(Run(match.group(1), int(match.group(2)), steps, name, tag))
    order = list(arms) + sorted({run.arm for run in found} - set(arms))
    return sorted(found, key=lambda run: (order.index(run.arm), run.steps, run.seed))


def sets_of(book: Book, run: Run) -> list[str]:
    return list(book.trees[run.tag]["runs"][run.name])


def score(
    book: Book, run: Run, part: Sequence[str], name: str, tset: str = "own"
) -> Entry | None:
    return book.maybe(run.tag, "runs", run.name, tset, *part, name)


Column = tuple[str, str, str]


def cell(entry: Entry | None, kind: str) -> str:
    if kind == "whole":
        return whole(entry)
    if kind == "held":
        return as_held(entry)
    return fixed(entry, int(kind))


def run_table(
    page: Page,
    book: Book,
    runs: Sequence[Run],
    columns: Sequence[Column],
    steps: int | None = None,
    arms: Sequence[str] | None = None,
    part: Sequence[str] = ("main",),
    sets: Sequence[str] | None = None,
    eyes: Sequence[str] = (),
) -> int:
    """One line for every run and threshold set that has at least one of the scores named.
    Returns the number of lines."""
    head = ["arm", "seed", "steps", "thresholds"] + (["eye"] if eyes else [])
    head += [title for title, _, _ in columns]
    rows: list[list[str]] = []
    for run in runs:
        if steps is not None and run.steps != steps:
            continue
        if arms is not None and run.arm not in arms:
            continue
        for tset in sets_of(book, run):
            if sets is not None and tset not in sets:
                continue
            for eye in eyes or ("",):
                where = list(part) + ([eye] if eye else [])
                found = [score(book, run, where, name, tset) for _, name, _ in columns]
                if all(entry is None for entry in found):
                    continue
                row = [run.arm, str(run.seed), steps_text(run.steps), set_text(tset)]
                row += [eye] if eyes else []
                row += [cell(entry, kind) for entry, (_, _, kind) in zip(found, columns)]
                rows.append(row)
    if rows:
        page.table(head, rows)
    return len(rows)


def set_text(tset: str) -> str:
    return {"own": "own", "eye6006": "of eye 6006"}.get(tset, tset)


def named(names: Sequence[str], kind: str = "4") -> list[Column]:
    return [(f"`{name}`", name, kind) for name in names]


# ---------------------------------------------------------------------------------------
# Part 1: the guard


def guard(page: Page, book: Book) -> list[str]:
    trained = book.trees["trained"]
    arms = list(trained["at_2000"])
    line = book.take("trained", "line")
    page.head(2, "1. The guard 'trained out'")
    page.say(
        "File: `harness/runs/trained_out.json` (written "
        + as_held(book.take("trained", "written"))
        + "). For every arm the file holds the loss of seed 0 after n steps and the loss of "
        "its twin, the run of seed 0 with 2 n steps, each on the fixed set of 64 windows of "
        "the arm's own training volumes (protocol, 4.2), their ratio and the word. The line is "
        + as_held(line)
        + " (key `line`): by the protocol (4.2) an arm is trained out when the twin's loss is "
        "not below that share of the loss of seed 0. The column 'ratio less line' is computed "
        "here from the two numbers of the file; below 0 the ratio lies below the line. "
        "Every number of this table has six decimals, so that no ratio reads as lying on the "
        "line or on its other side and two ratios that differ do not read as one. "
        "No score of a threshold field or of a test eye enters these numbers (protocol, 4.2)."
    )
    rows = []
    for at, first, second in (
        ("at_2000", "loss_at_2000", "loss_at_4000"),
        ("at_4000", "loss_at_4000", "loss_at_8000"),
    ):
        if at not in trained:
            continue
        for arm in trained[at]:
            ratio = book.take("trained", at, arm, "ratio")
            less = book.made(
                f"trained_out: {at} -> {arm} -> ratio less line",
                dec(ratio) - dec(line),
                "the ratio less the line, in exact decimal arithmetic on the digits of the file",
                [ratio, line],
            )
            rows.append(
                [
                    arm,
                    f"{steps_text(int(first[-4:]))} to {steps_text(int(second[-4:]))}",
                    fixed(book.maybe("trained", at, arm, first), 6),
                    fixed(book.maybe("trained", at, arm, second), 6),
                    fixed(ratio, 6),
                    as_held(line),
                    f"{float(less.value):+.6f}",
                    as_held(book.take("trained", at, arm, "word")),
                ]
            )
    page.head(3, "1.1 The losses, the ratios and the words of every arm at both steps")
    page.table(
        [
            "arm",
            "steps: n to 2 n",
            "loss after n steps",
            "loss after 2 n steps",
            "ratio",
            "line",
            "ratio less line (computed)",
            "word",
        ],
        rows,
    )
    without = [arm for arm in arms if arm not in trained.get("at_4000", {})]
    page.say(
        "Keys: `at_2000` and `at_4000` -> arm -> `loss_at_2000`, `loss_at_4000`, "
        "`loss_at_8000`, `ratio`, `word`. "
        + (
            "No entry under `at_4000` for: " + ", ".join(without) + "."
            if without
            else "Every arm has an entry under `at_4000`."
        )
    )
    return arms


def runs_that_stand(page: Page, book: Book, runs: Sequence[Run], arms: Sequence[str]) -> None:
    page.head(3, "1.2 The runs whose scores stand in the frozen scores")
    page.say(
        "File: `harness/runs/scores.json`, key `runs` (the names `{arm}_s{seed}` for 2,000 "
        "steps and `{arm}_s{seed}_4000` for 4,000). The counts are computed here from the "
        "names. A twin of 8,000 steps has no scores. The words are those of table 1.1."
    )
    rows = []
    for arm in arms:
        cells = [arm]
        for steps in (2000, 4000):
            seeds = [run.seed for run in runs if run.arm == arm and run.steps == steps]
            count = book.made(
                f"scores: runs of {arm} with {steps} steps",
                len(seeds),
                "the number of runs of this arm and these steps under the key runs",
                [{"file": FILES["scores"], "key": ["runs", "{run}"]}],
            )
            cells.append(
                f"{whole(count)}"
                + (" (seeds " + ", ".join(map(str, seeds)) + ")" if seeds else "")
            )
        for at in ("at_2000", "at_4000"):
            cells.append(as_held(book.maybe("trained", at, arm, "word")))
        rows.append(cells)
    total = {
        steps: book.made(
            f"scores: runs with {steps} steps",
            sum(1 for run in runs if run.steps == steps),
            "the number of runs of these steps under the key runs",
            [{"file": FILES["scores"], "key": ["runs", "{run}"]}],
        )
        for steps in sorted({run.steps for run in runs})
    }
    page.table(
        [
            "arm",
            "runs of 2,000 steps",
            "runs of 4,000 steps",
            "word at 2,000 steps",
            "word at 4,000 steps",
        ],
        rows,
    )
    page.say(
        "In all: "
        + "; ".join(
            f"{whole(count)} runs of {steps_text(steps)} steps"
            for steps, count in total.items()
        )
        + ". A dash in the last column: the file has no entry for the arm at 4,000 steps."
    )


# ---------------------------------------------------------------------------------------
# Part 2: the rows of the reading


def edge_distances(comparison: dict[str, Any]) -> list[tuple[str, Decimal]]:
    """How far the numbers of a difference lie from the edges of the tests, as amendment
    A26, point 7, lists them. Exact decimal arithmetic on the numbers that the making gives.
    """
    numbers = [Decimal(d) for d in comparison["d"] if d is not None]
    margin = Decimal(comparison["margin"])
    bound = None if comparison["bound"] is None else Decimal(comparison["bound"])
    found = [(f"d_i number {i + 1} and 0", abs(d)) for i, d in enumerate(numbers)]
    if bound is not None:
        for i, d in enumerate(numbers):
            found.append((f"d_i number {i + 1} and +b", abs(d - bound)))
            found.append((f"d_i number {i + 1} and -b", abs(d + bound)))
    if comparison["mean"] is not None:
        mean = Decimal(comparison["mean"])
        found.append(("the mean and +m", abs(mean - margin)))
        found.append(("the mean and -m", abs(mean + margin)))
        if comparison["sd"] is not None:
            twice = 2 * Decimal(comparison["sd"])
            found.append(("the mean less twice the standard deviation", abs(mean - twice)))
            found.append(
                ("minus the mean less twice the standard deviation", abs(-mean - twice))
            )
            if bound is not None:
                found.append(
                    (
                        "b less (the mean plus twice the standard deviation)",
                        abs(bound - (mean + twice)),
                    )
                )
                found.append(
                    (
                        "b less (the size of the mean plus twice the standard deviation)",
                        abs(bound - (abs(mean) + twice)),
                    )
                )
    return found


def nearest_edge(book: Book, row: str, part: str, name: str) -> Entry | None:
    comparison = book.trees["making"][row][part][name]
    found = edge_distances(comparison)
    if not found:
        return None
    which, least = min(found, key=lambda pair: pair[1])
    keys = ["d", "mean", "sd", "margin", "bound"]
    return book.made(
        f"making: {row} -> {part} -> {name} -> least distance from an edge",
        least,
        "the least of the distances that amendment A26, point 7, lists (a d_i and 0; a d_i "
        "and +b or -b; the mean and +m or -m; the mean, or minus the mean, less twice the "
        "standard deviation; b less the mean plus twice the standard deviation; b less the "
        "size of the mean plus twice the standard deviation), in exact decimal arithmetic "
        "on the numbers of the making; here it is: " + which,
        [{"file": FILES["making"], "key": [row, part, name, key]} for key in keys],
    )


def places_of(least: Entry | None) -> int:
    """Decimals with which a difference is printed, so that no test reads otherwise from
    the printed numbers than from the numbers of the file."""
    if least is None:
        return 4
    for places in (4, 6, 8, 10, 12, 14):
        if dec(least) >= Decimal(5) / Decimal(10) ** places:
            return places
    return 16


def places_for_the_sign(entry: Entry | None) -> int:
    """Decimals with which a number that is not 0 does not print as 0."""
    if entry is None or entry.value is None or dec(entry) == 0:
        return 4
    for places in (4, 6, 8, 10, 12, 14):
        if abs(dec(entry)) >= Decimal(5) / Decimal(10) ** places:
            return places
    return 16


def comparisons_table(page: Page, book: Book, row: str, part: str) -> None:
    comparisons = book.trees["making"][row][part]
    three = all(len(comparison["d"]) == 3 for comparison in comparisons.values())
    head = ["difference", "first", "second", "score", "n"]
    head += (
        ["d, seed 0", "d, seed 1", "d, seed 2"] if three else ["d, in the order of the seeds"]
    )
    head += ["mean", "sd", "m", "b", "caught nine times in ten"]
    rows, finer = [], []
    for name, comparison in comparisons.items():
        places = places_of(nearest_edge(book, row, part, name))
        if places != 4:
            finer.append(f"`{name}` ({places})")
        got = lambda *key: book.take("making", row, part, name, *key)  # noqa: E731
        ds = [fixed(got("d", i), places) for i in range(len(comparison["d"]))]
        rows.append(
            [
                f"`{name}`",
                as_held(got("first")),
                as_held(got("second")),
                as_held(got("score")),
            ]
            + [whole(got("n"))]
            + (ds if three else ["; ".join(ds) or DASH])
            + [fixed(got("mean"), places), fixed(got("sd"), places)]
            + [
                as_held(got("margin")),
                as_held(got("bound")),
                as_held(got("caught_nine_in_ten")),
            ]
        )
    page.say(NO_WORD)
    page.table(head, rows)
    notes = [
        f"Keys: `{row}` -> `{part}` -> difference -> `first`, `second`, `score`, `n`, `d`, "
        "`mean`, `sd`, `margin`, `bound`, `caught_nine_in_ten`. `null` is the making's own "
        "value."
    ]
    if finer:
        notes.append(
            "Printed with more than four decimals (their number in brackets), because a "
            "number that a test reads lies within 0.0005 of an edge of that test: "
            + ", ".join(finer)
            + "."
        )
    beside = [
        f"`{name}`"
        for name in comparisons
        if name == "R-N.area_under_precision_recall.once"
        or name.startswith(("R-2D-P.", "R.own_family-2D-P."))
    ]
    if beside:
        notes.append(
            "No rule reads these; their margins and bounds are the format's own "
            "(`reading/records/FORMAT.md`, 2.4): " + ", ".join(beside) + "."
        )
    other_set = [f"`{name}`" for name in comparisons if name.endswith(".eye6006")]
    if other_set:
        notes.append(
            "Read with the thresholds of eye 6006 for N (the set `eye6006`), beside the row: "
            + ", ".join(other_set)
            + "."
        )
    if row == "S4-K":
        notes.append(
            "The wiring half reads `R-N.K2` and `R-N.K2.without_largest`, the depth half "
            "`R-2D-V.K2` and `R-2D-V.K2.without_largest` (`reading/records/FORMAT.md`, 2.4)."
        )
    rates = [
        f"`{name}`"
        for name, comparison in comparisons.items()
        if comparison["score"].startswith("e.")
    ]
    if rates:
        notes.append(
            "Differences of the rate e (part 3.7), with the margin 0 and no bound: "
            + ", ".join(rates)
            + "."
        )
    page.say(" ".join(notes))
    with_rows = [name for name, comparison in comparisons.items() if "rows" in comparison]
    if not with_rows:
        return
    lines = []
    for name in with_rows:
        got = lambda *key: book.take("making", row, part, name, *key)  # noqa: E731
        places = places_of(nearest_edge(book, row, part, name))
        for which in ("all", "wide", "capillary"):
            mean = got("mean") if which == "all" else got("rows", which, "mean")
            lines.append(
                [
                    f"`{name}`" if which == "all" else "",
                    which,
                    fixed(mean, places if which == "all" else places_for_the_sign(mean)),
                    fixed(got("rows", which, "recall_first")),
                    fixed(got("rows", which, "recall_second")),
                    as_held(got("rows_disagree_in_sign")) if which == "all" else "",
                ]
            )
    page.say(
        "The rows beside (`rows`): the mean of the d_i of the row's own score from the same "
        "runs, and the mean recall of each side. " + NO_WORD
    )
    page.table(
        [
            "difference",
            "row",
            "mean of the d_i",
            "recall of the first",
            "recall of the second",
            "`rows_disagree_in_sign`",
        ],
        lines,
    )


def the_rows(page: Page, book: Book) -> None:
    making = book.trees["making"]
    trained = book.trees["trained"]
    for row in making:
        book.take_all("making", row)
    page.head(2, "2. The rows of the reading, as making 1 gives them")
    page.say(
        "File: `harness/runs/makings/making_1.json`. Every word, sentence name, difference "
        "and number of this part is copied from it; nothing is tested or worded here. "
        "A difference is the score of the first less the score of the second, seed by seed "
        "(against a rule: less the rule's one score); `mean` and `sd` are of the d_i "
        "(n - 1); `m` and `b` are the margin and the bound of the row's tests; 'caught nine "
        "times in ten' is the making's `caught_nine_in_ten`, the smallest true difference "
        "that the test 'counts' would have caught nine times in ten at that spread, found by "
        "simulating the test with a normal form that is assumed (protocol, section 5). "
        "The outcome of the tests, and the keys of `extra` that the making fills from the "
        "differences, stand in the annex alone: under a word of the guard no key of a row "
        "holds a word of the reading, and the report gives the differences as numbers only "
        "(`COORDINATOR.md`, A26, points 14 and 18)."
    )
    page.head(3, "2.0 All seven rows")
    lines = []
    all_names: list[str] = []
    for row in making:
        entry = making[row]
        names = entry.get("sentences", [])
        all_names += names
        lines.append(
            [
                row,
                as_held(book.take("making", row, "word")),
                as_held(book.take("making", row, "word_on_three_seeds")),
                as_held(book.take("making", row, "word_on_five_seeds")),
                whole(book.take("making", row, "read_at_steps")),
                as_held(book.take("making", row, "cut")),
                as_held(book.take("making", row, "seeds_3_and_4", "called")),
                as_held(book.take("making", row, "seeds_3_and_4", "trained")),
                whole(book.length("making", row, "two_readings")),
                whole(book.length("making", row, "sentences")),
                "null" if entry["comparisons_on_five_seeds"] is None else "given",
            ]
        )
    page.table(
        [
            "row",
            "`word`",
            "`word_on_three_seeds`",
            "`word_on_five_seeds`",
            "`read_at_steps`",
            "`cut`",
            "seeds 3 and 4: `called`",
            "`trained`",
            "entries of `two_readings`",
            "sentence names",
            "`comparisons_on_five_seeds`",
        ],
        lines,
    )
    total = book.made(
        "making: sentence names in all rows",
        len(all_names),
        "the number of names under the key sentences, summed over the rows",
        [{"file": FILES["making"], "key": ["{row}", "sentences"]}],
    )
    different = book.made(
        "making: different sentence names",
        len(set(all_names)),
        "the number of different names under the key sentences of all rows",
        [{"file": FILES["making"], "key": ["{row}", "sentences"]}],
    )
    keys = sorted({key for row in making for key in making[row]})
    page.say(
        f"Sentence names in all rows: {whole(total)}, of which {whole(different)} different. "
        "No row has the key `not_read_because`: "
        + ("true" if "not_read_because" not in keys else "false")
        + " (the keys of the rows: "
        + ", ".join(f"`{key}`" for key in keys)
        + ")."
    )
    for number, row in enumerate(making, start=1):
        entry = making[row]
        page.head(3, f"2.{number} Row {row}")
        facts = [
            ["`word`", as_held(book.take("making", row, "word"))],
            [
                "`word_on_three_seeds`",
                as_held(book.take("making", row, "word_on_three_seeds")),
            ],
            ["`word_on_five_seeds`", as_held(book.take("making", row, "word_on_five_seeds"))],
            ["`read_at_steps`", whole(book.take("making", row, "read_at_steps"))],
            ["`cut`", as_held(book.take("making", row, "cut"))],
            [
                "`two_readings`",
                (
                    "empty"
                    if not entry["two_readings"]
                    else "; ".join(
                        as_held(book.take("making", row, "two_readings", i, "place"))
                        + ": "
                        + as_held(book.take("making", row, "two_readings", i, "word"))
                        for i in range(len(entry["two_readings"]))
                    )
                ),
            ],
            [
                "`seeds_3_and_4`",
                "`called`: "
                + as_held(book.take("making", row, "seeds_3_and_4", "called"))
                + "; `arms`: "
                + (
                    ", ".join(
                        as_held(book.take("making", row, "seeds_3_and_4", "arms", i))
                        for i in range(len(entry["seeds_3_and_4"]["arms"]))
                    )
                    or "none"
                )
                + "; `trained`: "
                + as_held(book.take("making", row, "seeds_3_and_4", "trained")),
            ],
            [
                "`sentences`",
                "; ".join(
                    as_held(book.take("making", row, "sentences", i))
                    for i in range(len(entry["sentences"]))
                )
                or "none",
            ],
            [
                "`comparisons_on_five_seeds`",
                "null" if entry["comparisons_on_five_seeds"] is None else "given",
            ],
        ]
        for key in EXTRA_BESIDE_THE_WORD.get(row, ()):
            if key not in entry["extra"]:
                continue
            value = entry["extra"][key]
            if isinstance(value, dict):
                places = "1" if key == "runs" else "4"
                text = "; ".join(
                    f"`{name}`: "
                    + (
                        cell(book.take("making", row, "extra", key, name), places)
                        if isinstance(value[name], Lit)
                        else as_held(book.take("making", row, "extra", key, name))
                    )
                    for name in value
                )
            else:
                text = as_held(book.take("making", row, "extra", key))
            facts.append([f"`extra` -> `{key}`", text])
        others = [
            key for key in entry["extra"] if key not in EXTRA_BESIDE_THE_WORD.get(row, ())
        ]
        facts.append(
            [
                "keys of `extra` that the making fills from the differences (annex)",
                ", ".join(f"`{key}`" for key in others) or "none",
            ]
        )
        page.table(["key", "value"], facts)
        lines = []
        for arm, words in entry["trained_out"].items():
            cells = [arm]
            for at, first, second in (
                ("at_2000", "loss_at_2000", "loss_at_4000"),
                ("at_4000", "loss_at_4000", "loss_at_8000"),
            ):
                cells.append(as_held(book.take("making", row, "trained_out", arm, at)))
                has = at in trained and arm in trained[at]
                for key in (first, second, "ratio"):
                    cells.append(
                        fixed(book.take("trained", at, arm, key), 6) if has else DASH
                    )
            lines.append(cells)
        page.say(
            "The guard for the arms of the row"
            + (
                " (2D-P is an arm of no row and stands after them)"
                if "2D-P" in entry["trained_out"]
                else ""
            )
            + ": the words are the making's (`trained_out`), the losses and "
            "ratios those of `harness/runs/trained_out.json`. The line is "
            + as_held(book.take("trained", "line"))
            + "."
        )
        page.table(
            [
                "arm",
                "word at 2,000 steps",
                "loss after 2,000",
                "loss after 4,000",
                "ratio",
                "word at 4,000 steps",
                "loss after 4,000",
                "loss after 8,000",
                "ratio",
            ],
            lines,
        )
        steps = int(entry["read_at_steps"])
        other = "trained out" == trained["at_2000"].get("2D-P", {}).get("word")
        about_2dp = (
            " In a difference against 2D-P, R is read at the steps of the table and 2D-P at "
            + ("2,000" if other else "4,000")
            + " steps (`reading/records/FORMAT.md`, 2.4)."
            if any("2D-P" in name for name in entry["comparisons"])
            else ""
        )
        page.say(
            f"**Row {row}: the differences from the runs of {steps_text(steps)} steps** "
            "(`comparisons`: the runs that the row is read at)." + about_2dp
        )
        comparisons_table(page, book, row, "comparisons")
        if entry["comparisons_at_2000_steps"] is not None:
            page.say(
                f"**Row {row}: the differences from the runs of 2,000 steps** "
                "(`comparisons_at_2000_steps`)." + about_2dp
            )
            comparisons_table(page, book, row, "comparisons_at_2000_steps")
        if entry["comparisons_on_five_seeds"] is not None:
            page.say(
                f"**Row {row}: the differences on five seeds** (`comparisons_on_five_seeds`)."
            )
            comparisons_table(page, book, row, "comparisons_on_five_seeds")


# ---------------------------------------------------------------------------------------
# Part 3: the scores of every run

L_AND_ITS_ROWS = (
    "L.all",
    "L.all.recall",
    "L.wide",
    "L.wide.recall",
    "L.capillary",
    "L.capillary.recall",
)
U_AND_ITS_ROWS = tuple(name.replace("L.", "U.") for name in L_AND_ITS_ROWS)
EVERY_SCORE = (
    "L.all",
    "L.wide",
    "L.capillary",
    "U.all",
    "U.wide",
    "U.capillary",
    "K3",
    "K3.without_largest",
    "K2",
    "K2.without_largest",
    "Kv",
    "P.lumen",
    "P.large",
    "P.capillary",
)
THREE_D = ("R", "H", "N", "Z", "X", "R0")


def both_steps(
    page: Page, book: Book, runs: Sequence[Run], columns: Sequence[Column], **how: Any
) -> None:
    for steps in sorted({run.steps for run in runs}):
        page.say(f"Runs of {steps_text(steps)} steps. " + NO_WORD)
        if not run_table(page, book, runs, columns, steps=steps, **how):
            page.say("(No run of these steps has one of these scores.)")


def bands_of_u(page: Page, book: Book, run: Run) -> None:
    """The share of each band of U among the class voxels of U, from the three counts."""
    bands = ("U.10_15", "U.15_25", "U.25_up")
    lines = []
    for where, part in (
        ("the mean over the twelve main test volumes", ["main"]),
        ("eye 6007", ["per_eye", "6007"]),
        ("eye 6008", ["per_eye", "6008"]),
    ):
        counts = [score(book, run, part, band + ".positives") for band in bands]
        if any(count is None for count in counts):
            continue
        total = sum(dec(count) for count in counts)
        cells = [where]
        for band, count in zip(bands, counts):
            share = book.made(
                f"share of the band {band} in {' -> '.join(part)} of {run.name}",
                (dec(count) / total).quantize(Decimal("0.000000000001")),
                "the voxels of the band over the voxels of the three bands together, "
                "rounded to twelve decimals",
                counts,
            )
            cells += [as_held(count), fixed(share)]
        lines.append(cells)
    page.table(
        [
            "where",
            "voxels, 10 to under 15 um",
            "share (computed)",
            "voxels, 15 to under 25 um",
            "share (computed)",
            "voxels, 25 um and more",
            "share (computed)",
        ],
        lines,
    )


def the_scores(page: Page, book: Book, runs: Sequence[Run]) -> None:
    for run in runs:
        for tset in sets_of(book, run):
            for part in ("main", "per_eye", "own_family"):
                book.take_all(run.tag, "runs", run.name, tset, part)
    read = next((run for run in runs if run.name == "R_s0_4000"), None) or runs[0]
    order = list(dict.fromkeys(run.arm for run in runs))
    none_at_4000 = [
        arm for arm in order if not any(run.arm == arm and run.steps == 4000 for run in runs)
    ]
    page.head(2, "3. The scores of every run")
    page.say(
        "File: `harness/runs/scores.json`, keys `runs` -> run -> threshold set -> `main` "
        "(the mean over the twelve main test volumes: eyes 6007 and 6008, held family, six "
        "scans each), `per_eye`, `own_family`. Every score is one on simulated volumes of "
        "the two prototype test eyes, with depth physics that is assumed. The arms stand in "
        "the order in which `trained_out.json` names them; that is no order by a score. "
        "Thresholds: `own` is the set that the reading reads; arm N has a second set, with "
        "thresholds from eye 6006 (`eye6006`). A dash stands where a run does not have a "
        "score: a 2D reference has no L, U or K3 (the file printed at 02:48 UTC shows 'nan' "
        "there; no such score is 'no number', see part 5)."
        + (
            " No scores of runs of 4,000 steps stand for: " + ", ".join(none_at_4000) + "."
            if none_at_4000
            else ""
        )
    )
    page.head(3, "3.1 The nine names that the printing command shows")
    both_steps(page, book, runs, named(SHOWN))
    page.head(3, "3.2 L in three rows, each with its recall")
    both_steps(page, book, runs, named(L_AND_ITS_ROWS))
    page.head(3, "3.3 U in three rows, each with its recall")
    page.say(
        "U is the score under another vessel. By the protocol (3.4) it is a score on about a "
        "tenth of the class, four fifths of it capillaries; those two numbers are the "
        "protocol's count on the eight eyes, and no file of the run holds them for the test "
        "volumes. What the frozen scores hold is the number of class voxels of U in each of "
        "the three bands (the calibre of the widest thick voxel above). The share of each "
        f"band, computed here from the three counts of the run `{read.name}` (the counts are "
        "of the truth and the same in every 3D run and rule):"
    )
    bands_of_u(page, book, read)
    both_steps(page, book, runs, named(U_AND_ITS_ROWS))
    page.head(3, "3.4 U in three bands (read by no row)")
    both_steps(
        page,
        book,
        runs,
        named(("U.10_15", "U.10_15.recall", "U.15_25", "U.15_25.recall", "U.25_up"))
        + named(("U.25_up.recall",)),
    )
    page.head(3, "3.5 K: artery against vein")
    eyes = []
    vessels: list[Entry] = []
    for eye in ("6007", "6008"):
        artery = score(book, read, ["per_eye", eye], "runs.artery")
        vein = score(book, read, ["per_eye", eye], "runs.vein")
        if artery is not None and vein is not None:
            vessels += [artery, vein]
            eyes.append(
                f"eye {eye}: {fixed(artery, 0)} artery runs and {fixed(vein, 0)} vein runs"
            )
    together = book.made(
        f"runs of K in both eyes, from per_eye of {read.name}",
        sum((dec(entry) for entry in vessels), Decimal(0)),
        "the artery runs and the vein runs of eye 6007 and of eye 6008, added",
        vessels,
    )
    page.say(
        "K rests on about 32 vessels of two eyes (protocol, section 1). By the frozen scores "
        f"(`per_eye` of the run `{read.name}`; the runs are of the truth and the same in "
        "every run): " + "; ".join(eyes) + f"; together {fixed(together, 0)} (computed). "
        "`K2` is the score at pixels and `K2.without_largest` the same with the largest run "
        "of each kind left out; the rows read these two. `K3` (voxels), "
        "`K3.without_largest`, `Kv` (one vote a vessel) and 'which is on top' "
        "(`on_top.right`, the share right at the `on_top.pixels` pixels with both kinds) are "
        "read by no row. The shares are those of the largest artery run and of the largest "
        "vein run among the voxels of K of their kind."
    )
    both_steps(
        page,
        book,
        runs,
        named(("K2", "K2.without_largest", "K3", "K3.without_largest", "Kv"))
        + named(("largest_run_share.artery", "largest_run_share.vein"))
        + named(("runs.artery", "runs.vein"), "1")
        + named(("on_top.right",))
        + named(("on_top.pixels",), "1"),
    )
    reference = ["rules", "every_voxel_of_the_commoner_kind"]
    book.take_all("scores", *reference)
    kind = book.maybe(
        "gate",
        "steps",
        "9 printed for the report",
        "eye_6006",
        "commoner_kind_among_the_K_voxels",
    )
    kind2 = book.maybe(
        "gate",
        "steps",
        "9 printed for the report",
        "eye_6006",
        "commoner_kind_among_the_K2_pixels",
    )
    names = ("K2", "K2.without_largest", "K3", "K3.without_largest", "Kv", "on_top.right")
    page.say(
        "The reference of K, the rule 'every voxel (K2: every pixel) is of the kind that is "
        "commoner among the K voxels (the K2 pixels) of the truth of eye 6006' "
        "(`scores.json` -> `rules` -> `every_voxel_of_the_commoner_kind`). By the gate "
        "(`gate/gate.json` -> `steps` -> `9 printed for the report` -> `eye_6006`) the "
        f"commoner kind is {as_held(kind)} among the K voxels and {as_held(kind2)} among "
        "the K2 pixels. " + NO_WORD
    )
    page.table(
        [f"`{name}`" for name in names],
        [[fixed(book.maybe("scores", *reference, name)) for name in names]],
    )
    page.head(3, "3.6 P: the projected answers on the three 2D labels, each with its floor")
    page.say(
        "Beside every P stands `every_pixel_marked`: the Dice that a method would have on "
        "that label if it marked every A-scan (addendum 1, A.10). On the label 'lumen' "
        "that floor is high, because the label holds most pixels of a field (protocol, 3.6)."
    )
    both_steps(
        page,
        book,
        runs,
        [
            ("`P.lumen`", "P.lumen", "4"),
            ("every pixel marked", "P.lumen.every_pixel_marked", "4"),
            ("`P.large`", "P.large", "4"),
            ("every pixel marked", "P.large.every_pixel_marked", "4"),
            ("`P.capillary`", "P.capillary", "4"),
            ("every pixel marked", "P.capillary.every_pixel_marked", "4"),
        ],
    )
    page.head(3, "3.7 The rate e with its two parts, for Z, X and R")
    page.say(
        "For an arm and a volume, e is the marked share of the voxels with the tail label "
        "that are away from every vessel (the tail part) less the marked share of the voxels "
        "without the tail label that are away from every vessel (the empty part), sample by "
        "sample, over the samples that hold 500 voxels or more of each part (addendum 2, "
        "6.3); `samples` is the mean number of such samples a volume. For the U marks the "
        "tail part is counted inside the mask of U and the empty part in the whole volume. "
        "Beside, read by no rule: e with both parts pooled over the volume, e as addendum 1 "
        "worded it with its two parts, and the old share of an arm's marks that lie in "
        "voxels with tail and no class voxel. Six decimals."
    )
    for marks, old in (
        ("L", "marks_in_tail_without_class"),
        ("U", "marks_in_tail_without_class.U"),
    ):
        page.say(f"The {marks} marks.")
        both_steps(
            page,
            book,
            runs,
            [
                (f"`e.{marks}`", f"e.{marks}", "6"),
                ("tail part", f"e.{marks}.tail_part", "6"),
                ("empty part", f"e.{marks}.empty_part", "6"),
                ("samples", f"e.{marks}.samples", "2"),
                (f"`e_pooled.{marks}`", f"e_pooled.{marks}", "6"),
                (f"`e_as_addendum_1.{marks}`", f"e_as_addendum_1.{marks}", "6"),
                ("its tail part", f"e_as_addendum_1.{marks}.tail_part", "6"),
                ("its empty part", f"e_as_addendum_1.{marks}.empty_part", "6"),
                (f"`{old}`", old, "6"),
            ],
            arms=("Z", "X", "R"),
        )
    page.head(3, "3.8 The score without a threshold (computed once)")
    page.say(
        "`area_under_precision_recall.once`: the area under precision against recall of the "
        "lumen answer. It is the one score that the harness computed once: the second scorer "
        "did not compute it again (protocol, section 6). For arm N both threshold sets hold "
        "the same number; the set `own` is shown. The rules 1 to 3 have it under their key "
        "for `L.all`."
    )
    both_steps(page, book, runs, named(("area_under_precision_recall.once",)), sets=("own",))
    page.say("The rules 1 to 3 (`scores.json` -> `rules` -> `main`). " + NO_WORD)
    page.table(
        ["rule, with the numbers set for", "`area_under_precision_recall.once`"],
        [
            [
                f"`{key}`",
                fixed(
                    book.maybe(
                        "scores", "rules", "main", key, "area_under_precision_recall.once"
                    )
                ),
            ]
            for key in book.trees["scores"]["rules"]["main"]
            if book.has("scores", "rules", "main", key, "area_under_precision_recall.once")
        ],
    )
    page.head(3, "3.9 N with both sets of thresholds, and R beside")
    page.say(
        "The reading reads N with the thresholds of tube field 7006 (`own`). Beside it stands "
        "N with thresholds set on eye 6006 in the random family (protocol, 4.2). The "
        "differences R less N with either set stand in part 2 (row S4)."
    )
    both_steps(
        page,
        book,
        runs,
        named(("L.all", "L.wide", "L.capillary", "U.all", "U.wide", "U.capillary"))
        + named(("P.lumen", "P.large", "P.capillary", "area_under_precision_recall.once")),
        arms=("R", "N"),
    )
    page.head(3, "3.10 R0 beside R")
    page.say(
        "R0 is R with no tail in half of its scans (addendum 1, A.12). It enters no row of "
        "stage S; its scores stand beside R's."
    )
    both_steps(
        page,
        book,
        runs,
        named(
            ("L.all", "L.wide", "L.capillary", "U.all", "U.wide", "U.capillary", "K3", "K2")
        )
        + named(("K2.without_largest", "P.lumen", "P.large", "P.capillary")),
        arms=("R", "R0"),
    )
    page.head(3, "3.11 2D-P beside 2D-V")
    page.say(
        "2D-V is tested on the largest value over the 16 samples of the held-family test "
        "volumes, 2D-P on the instrument's own pictures of the same twelve scans. The "
        "differences of R against either stand in part 2 (rows S4-K and S5)."
    )
    both_steps(
        page,
        book,
        runs,
        named(("K2", "K2.without_largest", "P.lumen", "P.large", "P.capillary")),
        arms=("2D-V", "2D-P"),
    )
    page.head(3, "3.12 Read by no row: L with a tolerance, the tail label")
    page.say(
        "`L.tolerant`: L with a tolerance of one voxel. `tail.dice`: the Dice of the tail "
        "label. The share of marks in voxels with tail and no class voxel stands in 3.7."
    )
    both_steps(page, book, runs, named(("L.tolerant", "tail.dice")))
    page.head(3, "3.13 The three numbers of R2 on the simulated test eyes")
    gates = {
        name: book.of_a_text(name, number, PROTOCOL, "section 7.3, " + name, words)
        for name, (number, words) in GATES_OF_R2.items()
    }
    page.say(
        "Made from the lumen marks at the L threshold, on the held-family volumes of eyes "
        "6007 and 6008, with the 2D label 'large' in the place of the official label "
        "(protocol, 7.3; addendum 2, 1.5). The gates are the protocol's, for real volumes: "
        f"(i) at most {as_held(gates['R2 (i)'])}; (ii) at most {as_held(gates['R2 (ii)'])}; "
        f"(iii) between {as_held(gates['R2 (iii), from'])} and "
        f"{as_held(gates['R2 (iii), to'])}. Of (ii) only the part that needs no 3D zone is "
        "made; `share_of_a_scans_read` is the share of A-scans that it read, and `places` "
        "the number of places of (iii) a volume."
    )
    r2 = [
        (
            "(i) share below the inner plexiform surface",
            "R2.i.share_below_the_inner_plexiform_surface",
            "4",
        ),
        (
            "(ii) share more than a sample below the outer plexiform",
            "R2.ii.share_more_than_a_sample_below_the_outer_plexiform",
            "6",
        ),
        ("share of A-scans read", "R2.ii.share_of_a_scans_read", "4"),
        ("(iii) depth over width", "R2.iii.depth_over_width", "4"),
        ("places", "R2.iii.places", "1"),
    ]
    both_steps(page, book, runs, r2, sets=("own",))
    page.say("The rules 1 and 4 with the numbers set for `L.all`. " + NO_WORD)
    page.table(
        ["rule"] + [title for title, _, _ in r2],
        [
            [f"`{key}`"]
            + [
                cell(book.maybe("scores", "rules", "main", key, name), kind)
                for _, name, kind in r2
            ]
            for key in book.trees["scores"]["rules"]["main"]
            if book.has("scores", "rules", "main", key, r2[0][1])
        ],
    )
    page.head(3, "3.14 Every score for eye 6007 and for eye 6008 apart (read by no row)")
    page.say("Key `per_eye`: the mean over the six main test volumes of each eye.")
    both_steps(page, book, runs, named(EVERY_SCORE), part=("per_eye",), eyes=("6007", "6008"))
    page.head(3, "3.15 Every arm on the test volumes of its own family (read by no row)")
    without = sorted(
        {
            run.arm
            for run in runs
            if not book.trees[run.tag]["runs"][run.name]["own"]["own_family"]
        }
    )
    page.say(
        "Key `own_family`: the mean over the four test volumes of the family that the arm "
        "was taught on (eyes 6007 and 6008, scans 0 and 1). "
        + (
            "No own-family part (the key is empty) for: " + ", ".join(without) + "."
            if without
            else ""
        )
    )
    both_steps(page, book, runs, named(EVERY_SCORE), part=("own_family",))


# ---------------------------------------------------------------------------------------
# Part 4: the rules


def the_rules(page: Page, book: Book) -> None:
    rules = book.trees["rules"]
    main = book.trees["scores"]["rules"]["main"]
    book.take_all("scores", "rules", "main")
    for key in ("field", "family", "best_rule", "commoner_kind_of_k", "written"):
        book.take_all("rules", key)
    book.take_all("rules", "rules")
    book.take_all("rules", "prior_by_sample")
    same = book.made(
        "rules: the part test of rules.json holds the numbers of scores.json -> rules",
        rules.get("test") == book.trees["scores"]["rules"],
        "whether the two parts are the same, value for value",
        [
            {"file": FILES["rules"], "key": ["test"]},
            {"file": FILES["scores"], "key": ["rules"]},
        ],
    )
    page.head(2, "4. The seven rules without learning")
    page.say(
        "Files: `harness/runs/rules/rules.json` (the search on the six scans of eye "
        f"{as_held(book.take('rules', 'field'))} in the family "
        f"{as_held(book.take('rules', 'family'))}, written "
        f"{as_held(book.take('rules', 'written'))}; the best rule) and "
        "`harness/runs/scores.json` -> `rules` -> `main` (the scores on the test eyes). "
        "A key `rule{r}_{number}` is rule r with the numbers that the search set for that "
        "number. The numbers of the rules were set in the held family, the family of the "
        "test; the thresholds of the networks were not (protocol, 4.2 and 4.4). The best "
        "rule of a number is the one with the highest mean score in the search on eye 6006; "
        "no test eye chose it, so another rule may score higher on the test eyes "
        "(`reading/records/FORMAT.md`, 1.3). The part `test` of `rules.json` holds the same "
        f"numbers as `scores.json` -> `rules`: {as_held(same)}."
    )
    page.head(3, "4.1 The best rule of each number")
    page.table(
        ["number", "best rule (`best_rule`)"],
        [
            [f"`{number}`", as_held(book.take("rules", "best_rule", number))]
            for number in rules["best_rule"]
        ],
    )
    page.head(
        3,
        "4.2 Every rule: the score in the search on eye 6006 and the score on the test eyes",
    )
    page.say(NO_WORD)
    head = ["rule"]
    for number in NUMBERS_OF_A_RULE:
        head += [f"`{number}`: search, eye 6006", "test eyes"]
    lines = []
    for rule in rules["rules"]:
        cells = [rule]
        for number in NUMBERS_OF_A_RULE:
            cells.append(
                fixed(book.maybe("rules", "rules", rule, number, "mean_score_in_the_search"))
            )
            cells.append(
                fixed(book.maybe("scores", "rules", "main", f"{rule}_{number}", number))
            )
        lines.append(cells)
    page.table(head, lines)
    page.say(
        "Keys: `rules.json` -> `rules` -> rule -> number -> `mean_score_in_the_search`; "
        "`scores.json` -> `rules` -> `main` -> `rule{r}_{number}` -> number."
    )
    page.head(3, "4.3 The numbers that the search set")
    lines = []
    for rule in rules["rules"]:
        cells = [rule]
        for number in NUMBERS_OF_A_RULE:
            numbers = rules["rules"][rule][number]["numbers"]
            cells.append(
                "; ".join(
                    f"{name} {as_held(book.take('rules', 'rules', rule, number, 'numbers', name))}"
                    for name in numbers
                )
            )
        cells.append(whole(book.take("rules", "rules", rule, "choices_searched")))
        lines.append(cells)
    page.table(
        ["rule"] + [f"for `{number}`" for number in NUMBERS_OF_A_RULE] + ["choices searched"],
        lines,
    )
    page.head(3, "4.4 The rules on the test eyes: L in three rows with recall, and beside")
    page.say(
        "The floor that reads no volume, the prior by sample (`prior_L.all`), stands with "
        "the rules. " + NO_WORD
    )
    columns = named(L_AND_ITS_ROWS) + named(("L.tolerant", "marks_in_tail_without_class"))
    page.table(
        ["key"] + [title for title, _, _ in columns],
        [
            [f"`{key}`"]
            + [
                cell(book.maybe("scores", "rules", "main", key, name), kind)
                for _, name, kind in columns
            ]
            for key in main
            if "L.all" in main[key]
        ],
    )
    page.head(
        3, "4.5 The rules on the test eyes: U in three rows with recall, and in three bands"
    )
    page.say("With the prior by sample (`prior_U.all`). " + NO_WORD)
    columns = named(U_AND_ITS_ROWS) + named(
        (
            "U.10_15",
            "U.10_15.recall",
            "U.15_25",
            "U.15_25.recall",
            "U.25_up",
            "U.25_up.recall",
        )
    )
    page.table(
        ["key"] + [title for title, _, _ in columns],
        [
            [f"`{key}`"]
            + [
                cell(book.maybe("scores", "rules", "main", key, name), kind)
                for _, name, kind in columns
            ]
            for key in main
            if "U.all" in main[key]
        ],
    )
    page.head(3, "4.6 The prior by sample: how it was set on eye 6006")
    lines = []
    for number in rules["prior_by_sample"]:
        prior = rules["prior_by_sample"][number]
        lines.append(
            [
                f"`{number}`",
                fixed(book.take("rules", "prior_by_sample", number, "level"), 6),
                ", ".join(
                    as_held(
                        book.take("rules", "prior_by_sample", number, "samples_marked", i)
                    )
                    for i in range(len(prior["samples_marked"]))
                ),
                fixed(book.take("rules", "prior_by_sample", number, "score_in_the_search")),
                fixed(book.maybe("scores", "rules", "main", f"prior_{number}", number)),
            ]
        )
    page.say(NO_WORD)
    page.table(
        [
            "number",
            "level",
            "samples marked (0 to 15)",
            "score in the search, eye 6006",
            "score on the test eyes",
        ],
        lines,
    )


# ---------------------------------------------------------------------------------------
# Part 5: in how many volumes a score was no number


def no_number(page: Page, book: Book, runs: Sequence[Run]) -> None:
    read = sorted(
        {
            comparison["score"]
            for row in book.trees["making"].values()
            for part in (
                "comparisons",
                "comparisons_at_2000_steps",
                "comparisons_on_five_seeds",
            )
            if row.get(part)
            for comparison in row[part].values()
        }
    )
    counted: dict[str, list[int]] = {}
    total = [0, 0, 0]
    for run in runs:
        for tset, part in book.trees[run.tag]["runs"][run.name].items():
            volumes = part["per_volume"]
            names = (
                set().union(*(set(scores) for scores in volumes.values()))
                if volumes
                else set()
            )
            for scores in volumes.values():
                for name in names:
                    tally = counted.setdefault(name, [0, 0, 0])
                    if name not in scores:
                        tally[2] += 1
                        total[2] += 1
                        continue
                    tally[0] += 1
                    total[0] += 1
                    value = scores[name]
                    if isinstance(value, Lit) and not value.is_a_number:
                        tally[1] += 1
                        total[1] += 1
    rule_total = [0, 0]
    rule_volumes = book.trees["scores"]["rules"].get("per_volume", {})
    for volumes in rule_volumes.values():
        for scores in volumes.values():
            for value in scores.values():
                rule_total[0] += 1
                if isinstance(value, Lit) and not value.is_a_number:
                    rule_total[1] += 1
    source = [
        {
            "file": FILES["scores"],
            "key": ["runs", "{run}", "{set}", "per_volume", "{volume}", "{score}"],
        }
    ]
    rule_source = [
        {
            "file": FILES["scores"],
            "key": ["rules", "per_volume", "{rule}", "{volume}", "{score}"],
        }
    ]
    page.head(2, "5. In how many volumes a score was no number")
    page.say(
        "A score of a volume whose counts are all 0 is no number; it is left out of the mean "
        "over the volumes (addendum 2, 1.5). Counted here from `per_volume` of "
        "`harness/runs/scores.json`: for every run, threshold set and volume (the twelve "
        "main test volumes and the own-family volumes), how often a score stands as a "
        "number, how often it is no number (`NaN`), and how often a volume lacks a key that "
        "another volume of the same run has. The 'nan' of the file printed at 02:48 UTC are "
        "not such scores: there a run does not have the name at all."
    )
    made = lambda name, value, how, src: book.made(name, value, how, src)  # noqa: E731
    lines = []
    for name in read:
        tally = counted.get(name, [0, 0, 0])
        lines.append(
            [
                f"`{name}`",
                whole(
                    made(
                        f"per_volume: numbers of {name}",
                        tally[0],
                        "the number of volumes of all runs and threshold sets in which the score stands",
                        source,
                    )
                ),
                whole(
                    made(
                        f"per_volume: no number in {name}",
                        tally[1],
                        "the number of those in which it is NaN",
                        source,
                    )
                ),
                whole(
                    made(
                        f"per_volume: absent {name}",
                        tally[2],
                        "the number of volumes that lack the key where another volume of the run has it",
                        source,
                    )
                ),
            ]
        )
    for name in sorted(counted):
        tally = counted[name]
        made(
            f"per_volume: numbers of {name}",
            tally[0],
            "the number of volumes of all runs and threshold sets in which the score stands",
            source,
        )
        made(
            f"per_volume: no number in {name}",
            tally[1],
            "the number of those in which it is NaN",
            source,
        )
        made(
            f"per_volume: absent {name}",
            tally[2],
            "the number of volumes that lack the key where another volume of the run has it",
            source,
        )
    page.say("The scores that a difference of a row reads:")
    page.table(
        ["score", "stands in so many volumes", "of them no number", "key absent"], lines
    )
    names_with_none = [
        name for name in sorted(counted) if counted[name][1] or counted[name][2]
    ]
    all_runs = made(
        "per_volume: all numbers of the runs",
        total[0],
        "the number of scores of a volume under runs, all names",
        source,
    )
    nan_runs = made(
        "per_volume: no number among all of the runs",
        total[1],
        "the number of them that are NaN",
        source,
    )
    absent_runs = made(
        "per_volume: absent among all of the runs",
        total[2],
        "the number of absent keys, as above, all names",
        source,
    )
    all_rules = made(
        "per_volume: all numbers of the rules",
        rule_total[0],
        "the number of scores of a volume under rules",
        rule_source,
    )
    nan_rules = made(
        "per_volume: no number among all of the rules",
        rule_total[1],
        "the number of them that are NaN",
        rule_source,
    )
    page.say(
        f"Over every name of every run: {whole(all_runs)} numbers of a volume, of which "
        f"{whole(nan_runs)} are no number, and {whole(absent_runs)} absent keys. Over the rules "
        f"(`rules` -> `per_volume`): {whole(all_rules)} numbers of a volume, of which "
        f"{whole(nan_rules)} are no number. "
        + (
            "Names with a volume without a number or without the key: "
            + ", ".join(f"`{name}`" for name in names_with_none)
            + "."
            if names_with_none
            else "No name of any run has a volume without a number or without its key."
        )
    )


# ---------------------------------------------------------------------------------------
# Part 6: the gate


def the_gate(page: Page, book: Book) -> None:
    gate = book.trees["gate"]
    seven = ("steps", "7 tube fields beside the training eyes")
    nine = ("steps", "9 printed for the report")
    eight = ("steps", "8 C1 to C5 on eye 6006")
    step7 = look(gate, seven)
    for key in step7:
        if key != "table":
            book.take_all("gate", *seven, key)
    page.head(2, "6. From the gate")
    passes = [book.take("gate", "steps", name, "passes") for name in gate["steps"]]
    count = book.made(
        "gate: steps that pass",
        sum(1 for entry in passes if entry.value is True),
        "the number of steps whose key passes is true",
        passes,
    )
    steps = book.length("gate", "steps")
    page.say(
        "File: `gate/gate.json`, written "
        + as_held(book.take("gate", "written"))
        + ", before the queue was started. `passes`: "
        + as_held(book.take("gate", "passes"))
        + f"; {whole(count)} of its {whole(steps)} steps have `passes` true."
    )
    page.head(3, "6.1 The word on 'anatomy': the tube fields beside the training eyes")
    got = lambda *key: book.take("gate", *seven, *key)  # noqa: E731
    page.say(
        "Step `7 tube fields beside the training eyes`. The bound is the protocol's: the "
        "fields are matched when the mean number of class voxels of the tube fields lies "
        "within 10 % of that of the training eyes, for the six tube fields and for the five "
        "that train arm N (protocol, 2.8; addendum 2, section 3)."
    )
    page.table(
        ["key", "value"],
        [
            ["`fields_are`", as_held(got("fields_are"))],
            [
                "`the_word_anatomy_may_be_used_for_R_against_N`",
                as_held(got("the_word_anatomy_may_be_used_for_R_against_N")),
            ],
            [
                "mean class voxels, training eyes 6001 to 6005",
                as_held(got("mean_class_voxels", "training_eyes_6001_to_6005")),
            ],
            [
                "the same by the count of version 2 of the protocol",
                as_held(got("mean_class_voxels", "training_eyes_by_the_count_of_version_2")),
            ],
            [
                "mean class voxels, tube fields 7001 to 7005 (they train arm N)",
                as_held(got("mean_class_voxels", "tube_fields_7001_to_7005")),
            ],
            [
                "mean class voxels, tube fields 7001 to 7006",
                as_held(got("mean_class_voxels", "tube_fields_7001_to_7006")),
            ],
            [
                "tube fields 7001 to 7005 over the eyes, less 1",
                as_held(
                    got(
                        "mean_class_voxels_of_the_tube_fields_over_the_eyes_less_1",
                        "7001_to_7005",
                    )
                ),
            ],
            [
                "tube fields 7001 to 7006 over the eyes, less 1",
                as_held(
                    got(
                        "mean_class_voxels_of_the_tube_fields_over_the_eyes_less_1",
                        "7001_to_7006",
                    )
                ),
            ],
            [
                "within 10 % of the training eyes, 7001 to 7005",
                as_held(got("within_10_percent_of_the_training_eyes", "7001_to_7005")),
            ],
            [
                "within 10 % of the training eyes, 7001 to 7006",
                as_held(got("within_10_percent_of_the_training_eyes", "7001_to_7006")),
            ],
        ],
    )
    percents = []
    for key, which in (("7001_to_7005", "7001 to 7005"), ("7001_to_7006", "7001 to 7006")):
        share = got("mean_class_voxels_of_the_tube_fields_over_the_eyes_less_1", key)
        percent = book.made(
            f"gate: tube fields {key} over the eyes less 1, as a percentage",
            (dec(share) * 100).quantize(Decimal("0.1")),
            "the number of the gate times 100, rounded to one decimal",
            [share],
        )
        percents.append(
            f"{as_held(percent)} % {'more' if dec(share) > 0 else 'fewer'} class voxels in "
            f"the tube fields {which} than in the training eyes"
        )
    page.say("As percentages with one decimal (computed): " + "; ".join(percents) + ".")
    page.head(3, "6.2 The class voxels of every training eye and of every tube field")
    page.table(
        ["field", "class voxels", "voxels with any lumen"],
        [
            [
                name,
                whole(got("fields", name, "class_voxels")),
                whole(got("fields", name, "voxels_with_any_lumen")),
            ]
            for name in step7["fields"]
        ],
    )
    page.head(3, "6.3 The tubes of every tube field")
    tubes = ("tubes_of_every_tube_field_printed_for_S4", "fields")
    page.say(
        "A drawn length below 30 um was set to 30 um (addendum 2, 1.1), so a share of the "
        "tubes is exactly 30 um long."
    )
    page.table(
        [
            "tube field",
            "tubes",
            "pieces",
            "share of tubes at 30 um",
            "share shorter than 30 um",
            "mean length, um",
        ],
        [
            [
                name,
                whole(got(*tubes, name, "tubes")),
                whole(got(*tubes, name, "pieces")),
                as_held(got(*tubes, name, "share_of_tubes_at_30_um")),
                as_held(got(*tubes, name, "share_of_tubes_shorter_than_30_um")),
                as_held(got(*tubes, name, "mean_length_um")),
            ]
            for name in look(step7, tubes)
        ],
    )
    checks = (*nine, "by_the_maker", "C1_to_C4_of_the_training_scans_printed_and_not_asked")
    printed = look(gate, checks)
    page.head(3, "6.4 The check C2 (c) in the 36 scans of the tube fields")
    page.say(
        "Step `9 printed for the report` -> `by_the_maker` -> "
        "`C1_to_C4_of_the_training_scans_printed_and_not_asked` -> `rows` (the rows of "
        "fields 7001 to 7006) -> `C2c`. For each of the two noise zones the file holds the "
        "largest noise over the samples of the zone as a share of the chain's zone noise: of "
        "its mean and of its standard deviation. Each of the four numbers is to lie within "
        "10 % of 1, from 0.90 to 1.10 (addendum 1, B.6, check C2 (c)); in a tube field the "
        "check is printed and not asked (addendum 2, 8.2). The file calls the zones `zone0` and `zone1`; addendum 2, 8.2, "
        "gives 0.8975 and 0.993 for the outer zone of field 7001, scan 1, which are the "
        "numbers of `zone1` in that row."
    )
    lines = []
    for index, row in enumerate(printed["rows"]):
        if int(row["field"]) < 7001:
            continue
        scan = lambda *key: book.take("gate", *checks, "rows", index, *key)  # noqa: E731
        cells = [
            whole_plain(scan("field")),
            as_held(scan("q")),
            as_held(scan("instrument_seed")),
        ]
        cells += [fixed(scan("noise_r")), fixed(scan("noise_p"))]
        for zone in range(len(row["C2c"])):
            cells += [as_held(scan("C2c", zone, 1)), as_held(scan("C2c", zone, 2))]
        cells.append(as_held(scan("C2c_within_its_bound")))
        lines.append(cells)
    zones = [
        as_held(book.take("gate", *checks, "rows", 0, "C2c", zone, 0)) for zone in range(2)
    ]
    head = ["field", "scan", "instrument seed", "noise r", "noise p"]
    for zone in zones:
        head += [f"{zone}: of the mean", f"{zone}: of the standard deviation"]
    page.table(head + ["`C2c_within_its_bound`"], lines)
    page.head(3, "6.5 The least room of each check over the 126 training scans")
    page.say(
        "`least_room_of_each_bound`: how far the scan that lies nearest to a bound lies "
        "inside it (below 0: outside). The checks are printed for the training scans and "
        "not asked of them (addendum 2, 8.3)."
    )
    lines = []
    for name in printed["least_room_of_each_bound"]:
        room = lambda *key: book.take(
            "gate", *checks, "least_room_of_each_bound", name, *key
        )  # noqa: E731
        lines.append(
            [
                name,
                as_held(room("room")),
                f"field {as_held(room('scan', 0))}, {as_held(room('scan', 1))}, scan {as_held(room('scan', 2))}",
                whole(room("scans_read")),
            ]
        )
    page.table(["check", "least room", "the scan", "scans read"], lines)
    outside = printed["scans_outside_a_bound"]
    book.take_all("gate", *checks, "scans_outside_a_bound")
    page.say(
        f"Scans printed: {whole(book.take('gate', *checks, 'scans'))}. Scans outside a bound "
        f"(`scans_outside_a_bound`): {whole(book.length('gate', *checks, 'scans_outside_a_bound'))}"
        + (
            ": "
            + "; ".join(
                f"field {scan['scan'][0]}, {scan['scan'][1]}, scan {scan['scan'][2]} "
                f"(instrument seed {scan['instrument_seed']}), part "
                + ", ".join(scan["parts"])
                for scan in outside
            )
            + ". A tube field trains arm N."
            if outside
            else "."
        )
    )
    share = (*eight, "share_of_gathered_signal_in_sources_without_a_piece")
    if book.has("gate", *share):
        page.head(3, "6.6 The share of the gathered signal in sources that throw no tail")
        page.say(
            "Step `8 C1 to C5 on eye 6006` -> "
            "`share_of_gathered_signal_in_sources_without_a_piece`: the six scans of eye "
            "6006 in each family (addendum 2, 8.6). `passes` of that step: "
            + as_held(book.take("gate", *eight, "passes"))
            + "."
        )
        families = look(gate, share)
        page.table(
            ["family"] + [f"scan {q}" for q in range(6)],
            [
                [name]
                + [
                    as_held(book.take("gate", *share, name, q))
                    for q in range(len(families[name]))
                ]
                for name in families
            ],
        )
    eye = (*nine, "eye_6006")
    book.take_all("gate", *eye)
    page.head(3, "6.7 Eye 6006: the commoner kind, and the Dice of 'every A-scan marked'")
    page.table(
        ["key", "value"],
        [
            [
                "K voxels, artery and vein",
                f"{whole(book.take('gate', *eye, 'K_voxels_artery_and_vein', 0))} and {whole(book.take('gate', *eye, 'K_voxels_artery_and_vein', 1))}",
            ],
            [
                "`commoner_kind_among_the_K_voxels`",
                as_held(book.take("gate", *eye, "commoner_kind_among_the_K_voxels")),
            ],
            [
                "K2 pixels, artery and vein",
                f"{whole(book.take('gate', *eye, 'K2_pixels_artery_and_vein', 0))} and {whole(book.take('gate', *eye, 'K2_pixels_artery_and_vein', 1))}",
            ],
            [
                "`commoner_kind_among_the_K2_pixels`",
                as_held(book.take("gate", *eye, "commoner_kind_among_the_K2_pixels")),
            ],
            [
                "Dice of every A-scan marked: lumen",
                as_held(book.take("gate", *eye, "dice_of_every_a_scan_marked", "lumen")),
            ],
            [
                "Dice of every A-scan marked: large",
                as_held(book.take("gate", *eye, "dice_of_every_a_scan_marked", "large")),
            ],
            [
                "Dice of every A-scan marked: capillary",
                as_held(book.take("gate", *eye, "dice_of_every_a_scan_marked", "capillary")),
            ],
        ],
    )


def shown(entry: Entry | None) -> str:
    """A whole number with its thousands marked, anything else as the file holds it."""
    if entry is not None and isinstance(entry.value, Lit) and entry.value.isdigit():
        return whole(entry)
    return as_held(entry)


def whole_plain(entry: Entry) -> str:
    return str(entry.value)


# ---------------------------------------------------------------------------------------
# Part 7: the freeze, the two scorers, the digests


def held_against_the_freeze(book: Book) -> tuple[Entry, Entry, list[list[str]]]:
    """Every file that the freeze names, held against its SHA-256 as it stands now."""
    files = book.trees["freeze"]["files"]
    agree, lines = 0, []
    for name, frozen in files.items():
        path = EXP / RUNS / name
        if not path.is_file():
            lines.append([f"`{name}`", "the file does not stand", DASH, DASH])
            continue
        if sha256_of(path) == frozen:
            agree += 1
            continue
        data = path.read_bytes()
        size = book.made(
            f"freeze: bytes now of {name}",
            len(data),
            "the size of the file in bytes as it stands now",
            [{"file": f"{RUNS}/{name}", "key": []}],
        )
        prefix, why = None, "of no beginning of the file that ends with a line"
        digest = hashlib.sha256()
        if digest.hexdigest() == frozen:
            prefix, why = 0, "of the empty file"
        else:
            start = 0
            while True:
                end = data.find(b"\n", start)
                if end < 0:
                    break
                digest.update(data[start : end + 1])
                start = end + 1
                if digest.hexdigest() == frozen:
                    prefix, why = start, "of its first bytes, which end with a line"
                    break
        first = (
            DASH
            if prefix is None
            else whole(
                book.made(
                    f"freeze: bytes of {name} that have the digest of the freeze",
                    prefix,
                    "the length in bytes of the beginning of the file, ending with a line, "
                    "whose SHA-256 is the digest that the freeze holds for the file",
                    [
                        {"file": f"{RUNS}/{name}", "key": []},
                        {"file": FILES["freeze"], "key": ["files", name]},
                    ],
                )
            )
        )
        lines.append([f"`{name}`", whole(size), first, why])
    named = book.made(
        "freeze: files named",
        len(files),
        "the number of entries under the key files",
        [{"file": FILES["freeze"], "key": ["files"]}],
    )
    same = book.made(
        "freeze: files that have the digest of the freeze now",
        agree,
        "the number of files under harness/runs whose SHA-256, taken by this script, is the "
        "one that the freeze holds for them",
        [
            {"file": FILES["freeze"], "key": ["files", "{file}"]},
            {"file": RUNS + "/{file}", "key": []},
        ],
    )
    return named, same, lines


def size_of(book: Book, relative: str) -> Entry:
    return book.made(
        f"bytes of {relative}",
        (EXP / relative).stat().st_size,
        "the size of the file in bytes",
        [{"file": relative, "key": []}],
    )


def the_freeze(page: Page, book: Book, digests: dict[str, str]) -> None:
    freeze = book.trees["freeze"]
    for key in freeze:
        if key != "files":
            book.take_all("freeze", key)
    for tag in ("begun", "start", "rules_scorers"):
        book.take_all(tag)
    book.take_all("threshold_fields", "two_scorers")
    for key in ("written", "agree", "second_scorer_file_sha256"):
        book.take_all("threshold_fields", key)
    page.head(2, "7. The freeze, the two scorers, the digests")
    page.head(3, "7.1 The two scorers held against each other")
    scorers = (
        "numbers_compared",
        "largest_difference",
        "agree_to_1e-6",
        "disagreements",
        "second_scorer_made_what_the_scan_could_show_itself",
        "agree",
    )
    rows = [
        [
            "on the answers of the threshold fields, before the test eyes were read",
            "`harness/runs/scorers_on_the_threshold_fields.json`",
            as_held(book.take("threshold_fields", "written")),
        ]
        + [shown(book.maybe("threshold_fields", "two_scorers", key)) for key in scorers],
        [
            "on all answers, at the freeze",
            "`harness/runs/freeze.json`",
            as_held(book.take("freeze", "written")),
        ]
        + [shown(book.maybe("freeze", "two_scorers", key)) for key in scorers],
    ]
    page.table(
        [
            "when",
            "file (key `two_scorers`)",
            "written",
            "numbers compared",
            "largest difference",
            "agree to 1e-6",
            "disagreements",
            "the second scorer made what the scan could show itself",
            "`agree`",
        ],
        rows,
    )
    page.say(
        "Beside, the rates e that no rule reads (`two_scorers` -> `beside_e_read_by_no_rule`), "
        f"at the freeze: {whole(book.take('freeze', 'two_scorers', 'beside_e_read_by_no_rule', 'numbers_compared'))} "
        f"numbers compared, largest difference {as_held(book.take('freeze', 'two_scorers', 'beside_e_read_by_no_rule', 'largest_difference'))}. "
        "The numbers by which the search of the rules chose were held against both scorers "
        "before any test eye was read (`harness/runs/rules_against_the_scorers.json`, written "
        f"{as_held(book.take('rules_scorers', 'written'))}): "
        f"{whole(book.take('rules_scorers', 'numbers_compared'))} numbers compared, largest "
        f"difference {as_held(book.take('rules_scorers', 'largest_difference'))}, `agree`: "
        f"{as_held(book.take('rules_scorers', 'agree'))}."
    )
    page.head(3, "7.2 The freeze and its digests")
    own = book.made(
        "freeze: SHA-256 of freeze.json",
        digests["freeze"],
        "the SHA-256 of the file as this script read it",
        [{"file": FILES["freeze"], "key": []}],
    )
    named, same, lines = held_against_the_freeze(book)
    page.table(
        ["key", "value"],
        [
            ["SHA-256 of `harness/runs/freeze.json` (computed here)", as_held(own)],
            ["`written`", as_held(book.take("freeze", "written"))],
            ["`queue_ended`", as_held(book.take("freeze", "queue_ended"))],
            ["files named under `files` (counted here)", whole(named)],
            ["`protocol_sha256`", as_held(book.take("freeze", "protocol_sha256"))],
        ]
        + [
            [
                f"`addenda_in_force` -> {as_held(book.take('freeze', 'addenda_in_force', i, 'file'))}",
                as_held(book.take("freeze", "addenda_in_force", i, "sha256")),
            ]
            for i in range(len(freeze["addenda_in_force"]))
        ]
        + [
            [
                "`reading` -> `sha256` (of `harness/reading.sha256`)",
                as_held(book.take("freeze", "reading", "sha256")),
            ],
            [
                "`reading` -> `sha256_when_the_test_eyes_were_first_read`",
                as_held(
                    book.take(
                        "freeze", "reading", "sha256_when_the_test_eyes_were_first_read"
                    )
                ),
            ],
            [
                "`reading` -> `as_when_the_test_eyes_were_first_read`",
                as_held(
                    book.take("freeze", "reading", "as_when_the_test_eyes_were_first_read")
                ),
            ],
            [
                "`cache` -> `list_sha256`",
                as_held(book.take("freeze", "cache", "list_sha256")),
            ],
            [
                "`cache` -> `list_is_the_one_of_the_first_start`",
                as_held(book.take("freeze", "cache", "list_is_the_one_of_the_first_start")),
            ],
        ],
    )
    page.head(3, "7.3 The files that these tables read, and their digests")
    page.say(
        "The SHA-256 is taken by this script from the bytes that it read. Where the freeze "
        "names the file, its digest in the freeze stands beside (`freeze.json` -> `files`)."
    )
    rows = []
    for tag, relative in FILES.items():
        if tag not in digests:
            continue
        mine = book.made(
            f"SHA-256 of {relative}",
            digests[tag],
            "the SHA-256 of the file as this script read it",
            [{"file": relative, "key": []}],
        )
        inside = relative[len(RUNS) + 1 :] if relative.startswith(RUNS + "/") else None
        frozen = book.maybe("freeze", "files", inside) if inside else None
        rows.append(
            [
                f"`{relative}`",
                as_held(mine),
                (
                    DASH
                    if frozen is None
                    else (
                        "the same"
                        if frozen.value == mine.value
                        else "another: " + as_held(frozen)
                    )
                ),
                whole(size_of(book, relative)),
            ]
        )
    other = book.made(
        f"SHA-256 of {OTHER_MAKING}",
        digests["other_making"],
        "the SHA-256 of the file as this script read it",
        [{"file": OTHER_MAKING, "key": []}],
    )
    rows.append(
        [
            f"`{OTHER_MAKING}` (its bytes only)",
            as_held(other),
            DASH,
            whole(size_of(book, OTHER_MAKING)),
        ]
    )
    page.table(["file", "SHA-256 (computed here)", "digest in the freeze", "bytes"], rows)
    same_bytes = book.made(
        "makings: making_1.json and making_2.json have one SHA-256",
        digests["making"] == digests["other_making"],
        "whether the two digests above are the same",
        [{"file": FILES["making"], "key": []}, {"file": OTHER_MAKING, "key": []}],
    )
    unnamed = [row[0] for row in rows if row[2] == DASH and "freeze.json" not in row[0]]
    page.say(
        f"`making_1.json` and `making_2.json` have one SHA-256: {as_held(same_bytes)}. "
        "A dash: the freeze does not name the file ("
        + ", ".join(name.split(" ")[0] for name in unnamed)
        + "; and it cannot name itself)."
    )
    page.head(3, "7.4 Every file that the freeze names, held against its digest again")
    page.say(
        f"Computed here: of the {whole(named)} files that `freeze.json` names, {whole(same)} "
        "have, as they stand under `harness/runs` when this script runs, the SHA-256 that "
        "the freeze holds for them."
        + (
            " The others, each with its size now and, where a beginning of the file that "
            "ends with a line has the digest of the freeze, the length of that beginning:"
            if lines
            else ""
        )
    )
    if lines:
        page.table(
            [
                "file",
                "bytes now",
                "bytes that have the digest of the freeze",
                "the digest of the freeze is that",
            ],
            lines,
        )
    if "hold" in book.trees:
        book.take_all("hold")
        page.say(
            "The coordinator's own hold after the scores were printed stands in "
            "`followup/hold_after_printing/hold.json` (`COORDINATOR.md`, amendment A28): held "
            f"{as_held(book.take('hold', 'held_utc'))}; files named by the freeze "
            f"{whole(book.take('hold', 'files_named_by_the_freeze'))}; with the digest of the "
            f"freeze {whole(book.take('hold', 'with_the_digest_of_the_freeze'))}; missing "
            f"{whole(book.length('hold', 'missing'))}; files that differ "
            f"{whole(book.length('hold', 'differ'))}. It is another script than this one."
        )
    page.head(3, "7.5 Cuts, the test eyes, step 11")
    there = {
        name: book.made(
            f"runs: the file {name} stands",
            (EXP / RUNS / name).exists(),
            "whether the file stands under harness/runs when this script runs",
            [{"file": f"{RUNS}/{name}", "key": []}],
        )
        for name in (
            "QUEUE_ENDED",
            "step_11.json",
            "STEP_11_ENDED",
            "scores_step_11.json",
            "cut.json",
        )
    }
    ended = EXP / RUNS / "QUEUE_ENDED"
    words = (
        book.made(
            "runs: what QUEUE_ENDED holds",
            ended.read_text().strip(),
            "the text of the file",
            [{"file": f"{RUNS}/QUEUE_ENDED", "key": []}],
        )
        if ended.exists()
        else None
    )
    page.table(
        ["what", "file and key", "value"],
        [
            [
                "a budget of hours stood at the first start",
                "`queue_start.json` -> `budget_stood`",
                as_held(book.take("start", "budget_stood")),
            ],
            [
                "the queue was first started",
                "`queue_start.json` -> `written`",
                as_held(book.take("start", "written")),
            ],
            [
                "cuts in force when the test eyes were first read",
                "`test_eyes_begun.json` -> `cut`",
                as_held(book.take("begun", "cut")),
            ],
            [
                "the test eyes were first read",
                "`test_eyes_begun.json` -> `written`",
                as_held(book.take("begun", "written")),
            ],
            [
                "the first job on the test eyes",
                "`test_eyes_begun.json` -> `first_job`",
                as_held(book.take("begun", "first_job")),
            ],
            [
                "the digest of the reading at that time",
                "`test_eyes_begun.json` -> `reading_sha256`",
                as_held(book.take("begun", "reading_sha256")),
            ],
            ["the queue ended", "`QUEUE_ENDED` (its text)", as_held(words)],
        ]
        + [
            [f"the file `{name}` stands", "(looked for here)", as_held(entry)]
            for name, entry in there.items()
            if name != "QUEUE_ENDED"
        ],
    )


def jobs_of_the_queue(page: Page, book: Book) -> None:
    """The jobs that the queue started and ended, counted from the lines of its log."""
    name = f"{RUNS}/queue.log"
    kinds: dict[str, int] = {}
    ended = other = 0
    for line in (EXP / name).read_text().splitlines():
        rest = line.split(" ", 1)[-1]
        if rest.startswith("start  "):
            job = rest[len("start  ") :].split(" (nice")[0]
            for kind in ("train", "thresholds", "test eyes"):
                if job.startswith(kind + " "):
                    job = kind + " of a run"
            kinds[job] = kinds.get(job, 0) + 1
        elif rest.startswith("end    "):
            ended += 1
            other += "(exit 0," not in rest
    source = [{"file": name, "key": ["the lines that hold 'start  ' and a job"]}]
    lines = [
        [
            job,
            whole(
                book.made(
                    f"queue.log: jobs started, {job}",
                    count,
                    "the number of lines of the log that start a job of this kind",
                    source,
                )
            ),
        ]
        for job, count in kinds.items()
    ]
    started = book.made(
        "queue.log: jobs started",
        sum(kinds.values()),
        "the number of lines that start a job",
        source,
    )
    source = [{"file": name, "key": ["the lines that hold 'end    ' and a job"]}]
    ends = book.made(
        "queue.log: jobs ended", ended, "the number of lines that end a job", source
    )
    others = book.made(
        "queue.log: jobs ended with another exit code than 0",
        int(other),
        "the number of lines that end a job and do not hold '(exit 0,'",
        source,
    )
    page.head(3, "7.6 The jobs of the queue, counted from its log")
    page.say(
        "File: `harness/runs/queue.log` (one of the two files of 7.4 that gained lines after "
        "the freeze had taken their digests). Counted here from its lines; a job of a run "
        "is counted under its kind."
    )
    page.table(["job, as the log names it", "started so many times"], lines)
    page.say(
        f"Jobs started: {whole(started)}. Jobs ended: {whole(ends)}, of which with another "
        f"exit code than 0: {whole(others)}."
    )


def the_texts(page: Page, book: Book) -> None:
    """The three fixed texts and the file that fixes the reading, held against their digests."""
    freeze = book.trees["freeze"]
    page.head(3, "7.7 The fixed texts and the file that fixes the reading, and their digests")
    page.say(
        "The SHA-256 is taken here from the bytes of each file as it stands. Beside it: "
        "whether the digest file of the text names the same digest in its first line, the "
        "time that the digest file (for the reading: the file itself) gives for the fixing, "
        "and whether the freeze names the same digest (`freeze.json` -> `protocol_sha256`, "
        "`addenda_in_force`, `reading` -> `sha256`)."
    )
    texts = [("protocol/protocol.md", book.take("freeze", "protocol_sha256"))]
    for index, addendum in enumerate(freeze["addenda_in_force"]):
        texts.append(
            (
                "protocol/" + addendum["file"],
                book.take("freeze", "addenda_in_force", index, "sha256"),
            )
        )
    rows = []
    for name, frozen in texts:
        digest_file = name[: -len(".md")] + ".sha256"
        words = (EXP / digest_file).read_text()
        now = book.made(
            f"SHA-256 of {name}",
            sha256_of(EXP / name),
            "the SHA-256 of the file as it stands when this script runs",
            [{"file": name, "key": []}],
        )
        named = book.made(
            f"the digest that {digest_file} names for its text",
            words.split()[0],
            "the first word of the first line of the digest file",
            [{"file": digest_file, "key": ["line 1"]}],
        )
        found = re.search(
            r"computed (\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ) when the text was fixed", words
        )
        fixed_at = book.made(
            f"the time that {digest_file} gives for the fixing",
            found.group(1) if found else None,
            "the time after the word 'computed' in the digest file",
            [
                {
                    "file": digest_file,
                    "key": ["the line 'SHA-256 of ... computed ... when the text was fixed'"],
                }
            ],
        )
        rows.append(
            [
                f"`{name}`",
                as_held(now),
                "the same" if named.value == now.value else "another: " + as_held(named),
                as_held(fixed_at),
                "the same" if frozen.value == now.value else "another: " + as_held(frozen),
            ]
        )
    name = "harness/reading.sha256"
    words = (EXP / name).read_text()
    now = book.made(
        f"SHA-256 of {name}",
        sha256_of(EXP / name),
        "the SHA-256 of the file as it stands when this script runs",
        [{"file": name, "key": []}],
    )
    found = re.search(r"Written (\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ)", words)
    written = book.made(
        f"the time that {name} gives for its writing",
        found.group(1) if found else None,
        "the time after the word 'Written' in the head of the file",
        [{"file": name, "key": ["the line '# Written ...'"]}],
    )
    frozen = book.take("freeze", "reading", "sha256")
    rows.append(
        [
            f"`{name}`",
            as_held(now),
            DASH,
            as_held(written),
            "the same" if frozen.value == now.value else "another: " + as_held(frozen),
        ]
    )
    page.table(
        [
            "file",
            "SHA-256 (computed here)",
            "its digest file names",
            "fixed or written, by the file",
            "the freeze names",
        ],
        rows,
    )


def the_printing(page: Page, book: Book) -> None:
    """What the command that printed the scores left: its times, its exit code, its lines."""
    stem = "report_printed_0248"
    if not (EXP / f"{stem}.txt").exists():
        return
    printed = (EXP / f"{stem}.txt").read_text().splitlines()
    started = (EXP / f"{stem}.started").read_text().splitlines()
    making = book.trees["making"]

    def made(what: str, value: Any, how: str, file: str) -> Entry:
        return book.made(f"{file}: {what}", value, how, [{"file": file, "key": [what]}])

    agree = sum(1 for line in printed if re.fullmatch(r"  \S+: agree", line))
    words = sum(
        1
        for row in making
        if f"  {row}: {making[row]['word']}"
        in printed[printed.index("the words of the reading:") :]
    )
    page.head(3, "7.8 The command that printed the scores at 02:48 UTC")
    page.say(
        "Files beside the experiment's folders: `report_printed_0248.txt` (what the command "
        "printed), `.started`, `.exit` and `.err`. Read here as text; the counts are "
        "computed here. `check_tables.py` holds every printed score against "
        "`harness/runs/scores.json` (`checks.json`)."
    )
    page.table(
        ["what", "value"],
        [
            [
                "the first line of `.started`",
                as_held(
                    made("line 1", started[0], "the line as it stands", f"{stem}.started")
                ),
            ],
            [
                "its second line",
                as_held(
                    made("line 2", started[1], "the line as it stands", f"{stem}.started")
                ),
            ],
            [
                "the text of `.exit`",
                as_held(
                    made(
                        "the text",
                        (EXP / f"{stem}.exit").read_text().strip(),
                        "the text of the file",
                        f"{stem}.exit",
                    )
                ),
            ],
            [
                "bytes of `.err` (the error stream)",
                whole(
                    made(
                        "bytes",
                        (EXP / f"{stem}.err").stat().st_size,
                        "the size of the file in bytes",
                        f"{stem}.err",
                    )
                ),
            ],
            [
                "lines of `.txt`",
                whole(
                    made(
                        "lines",
                        len(printed),
                        "the number of lines of the file",
                        f"{stem}.txt",
                    )
                ),
            ],
            [
                "rows for which it printed 'agree' for the two makings",
                whole(
                    made(
                        "lines 'agree'",
                        agree,
                        "the number of lines that are a row's name and the word agree",
                        f"{stem}.txt",
                    )
                ),
            ],
            [
                "rows whose printed word is the `word` of making 1",
                whole(
                    made(
                        "words that are those of making 1",
                        words,
                        "the number of rows of making 1 whose line, name and word, stands "
                        "after the line 'the words of the reading:'",
                        f"{stem}.txt",
                    )
                ),
            ],
        ],
    )


# ---------------------------------------------------------------------------------------
# Part 8: the differences at an edge


def the_edges(page: Page, book: Book) -> None:
    making = book.trees["making"]
    where = book.of_a_text(
        "the distance that makes an edge",
        "0.00001",
        COORDINATOR,
        "A26, point 7",
        EDGE_SENTENCE,
    )
    found, least = [], None
    count = 0
    for row in making:
        for part in ("comparisons", "comparisons_at_2000_steps", "comparisons_on_five_seeds"):
            if not making[row].get(part):
                continue
            for name in making[row][part]:
                entry = nearest_edge(book, row, part, name)
                if entry is None:
                    continue
                count += 1
                if least is None or dec(entry) < dec(least[0]):
                    least = (entry, row, part, name)
                if dec(entry) <= EDGE:
                    found.append(f"{row}, `{part}`, `{name}`: {as_held(entry)}")
    counted = book.made(
        "making: differences held against the edges",
        count,
        "the number of differences of all rows, in comparisons, comparisons_at_2000_steps and "
        "comparisons_on_five_seeds, that have at least one d_i",
        [{"file": FILES["making"], "key": ["{row}", "{part}", "{difference}"]}],
    )
    at_edge = book.made(
        "making: differences at an edge",
        len(found),
        "the number of them whose least distance from an edge is at most 0.00001",
        [{"file": FILES["making"], "key": ["{row}", "{part}", "{difference}"]}],
    )
    page.head(2, "8. The differences that lie at an edge of a test")
    page.say(
        "By amendment A26, point 7, a difference lies at an edge where one of these is at "
        f"most {as_held(where)}: a d_i and 0; a d_i and +b or -b; the mean and +m or -m; the "
        "mean (or minus the mean) less twice the standard deviation; b less the mean plus "
        "twice the standard deviation; b less the size of the mean plus twice the standard "
        "deviation. Computed here, in exact decimal arithmetic, from the d_i, the mean, the "
        "standard deviation, the margin and the bound that making 1 gives; `numbers.json` "
        "holds the least distance of every difference. No test is made and no word is read."
    )
    page.say(
        f"Differences held against the edges: {whole(counted)} (the seven rows, both sets of "
        f"runs). At an edge: {whole(at_edge)}"
        + (": " + "; ".join(found) + "." if found else ".")
    )
    if least is not None:
        entry, row, part, name = least
        page.say(
            f"The least distance of all: {fixed(entry, 6)} (row {row}, `{part}`, `{name}`; "
            + entry.computed.rsplit("here it is: ", 1)[-1]
            + "; the d_i are numbered in the order of the seeds)."
        )


# ---------------------------------------------------------------------------------------
# The annex: not for the report


def the_annex(page: Page, book: Book) -> None:
    making = book.trees["making"]
    page.say("<!-- END OF THE TABLES FOR THE REPORT. What follows is not for the report. -->")
    page.head(2, "Annex. Not for the report: what making 1 holds beside the differences")
    page.say(
        "**Every row has a word of the guard 'trained out'. Under such a word no key of a "
        "row holds a word of the reading, and the report gives no summary word of a row, "
        "only its differences as numbers (`COORDINATOR.md`, A26, points 14 and 18). The "
        "report therefore carries nothing of this annex.** It stands here because the order "
        "for these tables asks for it, so that whoever writes or checks the report can see "
        "what the making holds, and so that nothing of the making is left out. The truth "
        "values and words below are copied from `harness/runs/makings/making_1.json` under "
        "the making's own key names. None of them is a word of the reading, and none says "
        "what a word would have been: the guard gives the runs that they were read from no "
        "word."
    )
    page.head(3, "A.1 The keys of `extra` that the making fills from the differences")
    lines = []
    for row in making:
        for key, value in making[row]["extra"].items():
            if key in EXTRA_BESIDE_THE_WORD.get(row, ()):
                continue
            lines.append([row, f"`{key}`", "`" + json.dumps(value) + "`"])
    page.table(["row", "key of `extra`", "value, as the file holds it"], lines)
    page.head(3, "A.2 The outcome of every test of every difference")
    page.say(
        "`null`: the difference has no bound, so the test is not made. The differences "
        "against 2D-P, those of R in its own family and the score without a threshold are "
        "read by no rule; their tests are the format's own (`reading/records/FORMAT.md`, "
        "2.4)."
    )
    for part in ("comparisons", "comparisons_at_2000_steps", "comparisons_on_five_seeds"):
        lines = []
        for row in making:
            if not making[row].get(part):
                continue
            for name in making[row][part]:
                lines.append(
                    [row, f"`{name}`"]
                    + [as_held(book.take("making", row, part, name, test)) for test in TESTS]
                )
        if lines:
            page.say(f"`{part}`:")
            page.table(["row", "difference"] + [f"`{test}`" for test in TESTS], lines)


# ---------------------------------------------------------------------------------------
# Writing


def json_of(value: Any) -> str:
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, Lit):
        return str(value) if value.is_a_number else "null"
    if isinstance(value, Decimal):
        return format(value, "f")
    if isinstance(value, int):
        return str(value)
    if isinstance(value, str):
        return json.dumps(value)
    raise TypeError(f"a value of another kind: {value!r}")


def numbers_text(book: Book, inputs: dict[str, dict[str, Any]]) -> str:
    about = (
        "Every value that the tables of the report of stage S of experiment 3D-1 use. Made by "
        "report/tables/make_tables.py from the frozen files; it computes no test and no word. "
        "Each entry has its value and, beside it, the file (below three_d/exp1) and the key "
        "path it came from; an index of a list is written [i]. A number is written with the "
        "digits that the file holds. An entry with 'computed' was worked out by the script: "
        "'computed' says how and 'from' names the files and key paths of what it was worked "
        "out from ({name} stands for every key of that place). An entry with 'words' is a "
        "number of a fixed text, typed into the script, which holds that the words stand in "
        "the file."
    )
    lines = ["{", ' "about": ' + json.dumps(about) + ",", ' "inputs": {']
    names = list(inputs)
    for name in names:
        comma = "," if name != names[-1] else ""
        lines.append("  " + json.dumps(name) + ": " + json.dumps(inputs[name]) + comma)
    lines += [" },", ' "entries": [']
    entries = list(book.entries.values())
    for entry in entries:
        parts = ['"id": ' + json.dumps(entry.ident), '"value": ' + json_of(entry.value)]
        if isinstance(entry.value, Lit) and not entry.value.is_a_number:
            parts.append('"no_number": ' + json.dumps(str(entry.value)))
        if entry.computed is not None:
            parts.append('"computed": ' + json.dumps(entry.computed))
            parts.append('"from": ' + json.dumps(entry.sources))
        else:
            parts.append('"file": ' + json.dumps(entry.file))
            parts.append('"key": ' + json.dumps(entry.key))
        if entry.text is not None:
            parts.append('"words": ' + json.dumps(entry.text))
        comma = "," if entry is not entries[-1] else ""
        lines.append("  {" + ", ".join(parts) + "}" + comma)
    lines += [" ]", "}", ""]
    return "\n".join(lines)


def held_texts() -> None:
    """The numbers of the fixed texts that this script names stand in their files."""
    protocol = " ".join((EXP / PROTOCOL).read_text().split())
    for name, (_, words) in GATES_OF_R2.items():
        if words not in protocol:
            raise SystemExit(f"{PROTOCOL} does not hold the words of {name}: {words}")
    if EDGE_SENTENCE not in " ".join((EXP / COORDINATOR).read_text().split()):
        raise SystemExit(f"{COORDINATOR} does not hold the words: {EDGE_SENTENCE}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--out", default=str(Path(__file__).resolve().parent))
    out = Path(parser.parse_args().out)
    held_texts()
    step11 = (EXP / RUNS / "STEP_11_ENDED").exists() and (EXP / FILES["step11"]).exists()
    trees: dict[str, Any] = {}
    digests: dict[str, str] = {}
    for tag, relative in FILES.items():
        if tag == "step11" and not step11:
            continue
        if tag == "hold" and not (EXP / relative).exists():
            continue
        trees[tag] = read_json(EXP / relative)
        digests[tag] = sha256_of(EXP / relative)
    digests["other_making"] = sha256_of(EXP / OTHER_MAKING)
    book = Book(trees)
    page = Page()
    page.head(1, "Tables of stage S of experiment 3D-1")
    page.say(
        "Made by `report/tables/make_tables.py` from the frozen files of the queue, the "
        "making of the reading that holds (making 1) and the gate's file. The script "
        "computes no test and no word: the words, the sentence names and the differences "
        "are those of making 1, copied. `report/tables/numbers.json` holds every number of "
        "these tables with the digits that its file holds, and beside it the file and the "
        "key path it came from.",
        "**Every row of the reading has the word `not decided: not trained out`.** The "
        "guard 'trained out' gave it (part 1). The guard gives the scores and the "
        "differences of parts 2 to 4 no word; each table of them stands under a sentence "
        "that says so. No table is ordered by a score, and nothing here holds one arm "
        "against another in words.",
        "What the numbers are: scores on simulated volumes of the prototype eyes 6007 and "
        "6008 (the test eyes), with depth physics that is assumed; the eyes are prototype "
        "networks whose flow is not solved. Nothing here is a number of a real volume.",
        "How numbers are printed: with four decimals, as the printing command did; with six "
        "in the tables of the guard and of the rate e; a difference with six or more where "
        "a number that a test reads lies within 0.0005 of an edge of that test (each table "
        "says which); counts, seeds, margins, bounds and the numbers of the gate with the "
        "digits that the file holds. `null`, `true` and `false` are values of the files. A "
        "dash stands where a run or a rule does not have a score. Columns marked 'computed' "
        "were worked out by the script from the numbers beside them.",
        "The parts: 1 the guard; 2 the rows of the reading; 3 the scores of every run; 4 the "
        "rules; 5 in how many volumes a score was no number; 6 the gate; 7 the freeze, the "
        "two scorers, the digests; 8 the differences at an edge. The annex after the marked "
        "line is not for the report.",
    )
    arms = guard(page, book)
    runs = runs_of(book, arms)
    runs_that_stand(page, book, runs, arms)
    the_rows(page, book)
    the_scores(page, book, runs)
    the_rules(page, book)
    no_number(page, book, runs)
    the_gate(page, book)
    the_freeze(page, book, digests)
    jobs_of_the_queue(page, book)
    the_texts(page, book)
    the_printing(page, book)
    the_edges(page, book)
    the_annex(page, book)
    book.take_all("trained")
    inputs = {
        relative: {"sha256": digests[tag]}
        for tag, relative in FILES.items()
        if tag in digests
    }
    inputs[OTHER_MAKING] = {"sha256": digests["other_making"], "read": "its bytes only"}
    text = numbers_text(book, inputs)
    again = json.loads(text)
    numbers = [entry for entry in book.entries.values() if entry.is_a_number]
    tokens = sum(
        1
        for entry in again["entries"]
        if isinstance(entry["value"], (int, float)) and not isinstance(entry["value"], bool)
    )
    if tokens != len(numbers) or len(again["entries"]) != len(book.entries):
        raise SystemExit("numbers.json does not hold what the book holds")
    out.mkdir(parents=True, exist_ok=True)
    (out / "numbers.json").write_text(text)
    (out / "tables.md").write_text("\n".join(page.lines).rstrip("\n") + "\n")
    kinds = {
        "entries": len(book.entries),
        "numbers": len(numbers),
        "numbers copied from a file": sum(
            1 for e in numbers if e.computed is None and e.text is None
        ),
        "numbers of a fixed text": sum(1 for e in numbers if e.text is not None),
        "numbers computed here": sum(1 for e in numbers if e.computed is not None),
        "words and other texts": sum(
            1
            for e in book.entries.values()
            if isinstance(e.value, str) and not isinstance(e.value, Lit)
        ),
        "truth values": sum(1 for e in book.entries.values() if isinstance(e.value, bool)),
        "null": sum(1 for e in book.entries.values() if e.value is None),
        "no number (NaN)": sum(
            1
            for e in book.entries.values()
            if isinstance(e.value, Lit) and not e.value.is_a_number
        ),
    }
    for name, count in kinds.items():
        print(f"{name}: {count}")
    print(f"written: {out / 'numbers.json'} and {out / 'tables.md'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
