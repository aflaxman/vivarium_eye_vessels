"""pilot/results.md from pilot/results.json and the text of results_template.md.

    python -I write_report.py [--check]

The template is prose with places {{ ... }} that are filled in from results.json when the report
is written: a number in the report is never typed. A place holds a Python expression over the
helpers below (P: a set's primary score, D: its difference to a row of the bar on the same images,
E: one set minus another on the same images, X: a number of a diagnosis, V: a number of the reverse
test, T: a table of tables.py). --check also fails if a place could not be filled.
"""
from __future__ import annotations

import argparse
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tables as tb  # noqa: E402

WORK = Path(__file__).resolve().parent
PARTS = WORK / "template_parts"  # the text, in the order of the file names
OUT = tb.OCTA / "pilot" / "results.md"
SVC6 = ["units_export_svc", "trees_export_svc", "units_physics_svc", "trees_physics_svc", "mesh_physics_svc", "meshnotwigs_physics_svc"]
CAP = ["units_export_svc", "units_physics_svc", "mesh_physics_svc", "meshnotwigs_physics_svc"]  # sets with capillaries
TREES = ["trees_export_svc", "trees_physics_svc"]
EXPECTED = {"i": 12, "ii": 2, "iii": 2, "iv": 4, "v": 2}


class Helpers:
    def __init__(self, doc: dict) -> None:
        self.doc = doc

    # --- rows
    def row(self, name: str, test: str) -> dict:
        for r in self.doc["tests"][test]["rows"]:
            if r["set"] == name:
                return r
        raise KeyError(f"no row of {name} on {test}")

    def bar(self, key: str, test: str) -> dict:
        b = self.doc["tests"][test]["bar"].get(key)
        if b is None:
            raise KeyError(f"no bar row {key} on {test}")
        return b

    def p(self, name: str, test: str, part: str = "all") -> float:
        return self.row(name, test)["by_part"][part]["mean"]

    def P(self, name: str, test: str, part: str = "all") -> str:
        return f"{self.p(name, test, part):.3f}"

    def p0(self, name: str, test: str, part: str = "all", seed: int = 0) -> float:
        r = self.row(name, test)
        return r["by_part"][part]["per_seed"][r["seeds"].index(seed)]

    def P0(self, name: str, test: str, part: str = "all", seed: int = 0) -> str:
        return f"{self.p0(name, test, part, seed):.3f}"

    def R0(self, test: str, names: list[str] | None = None, part: str = "all") -> str:
        v = [self.p0(n, test, part) for n in (names or self.sets(test))]
        return f"{min(v):.3f} to {max(v):.3f}"

    def RD0(self, test: str, key: str, names: list[str] | None = None) -> str:
        """Range of the seed-0 differences to a row of the bar (its seed 0 where it has seeds), in points."""
        v = sorted(self.row(n, test)["against"][key]["seed0_all"]["mean"] for n in (names or self.sets(test)))
        return f"{v[0] * 100:+.1f} to {v[-1] * 100:+.1f}"

    def best0(self, test: str, names: list[str] | None = None) -> str:
        return max(names or self.sets(test), key=lambda n: self.p0(n, test))

    def worst0(self, test: str, names: list[str] | None = None) -> str:
        return min(names or self.sets(test), key=lambda n: self.p0(n, test))

    def S0(self, name: str, test: str, score: str, seed: int = 0) -> str:
        r = self.row(name, test)
        return f"{r['scores'][score]['per_seed'][r['seeds'].index(seed)]:.3f}"

    def RS0(self, test: str, score: str, names: list[str] | None = None) -> str:
        v = [self.row(n, test)["scores"][score]["per_seed"][0] for n in (names or self.sets(test))]
        return f"{min(v):.3f} to {max(v):.3f}"

    def LF(self, test: str, part: str = "all") -> str:
        return f"{self.doc['tests'][test]['real_label_fraction_by_part'][part]:.3f}"

    def NIMG(self, test: str, part: str = "all") -> int:
        n = self.doc["tests"][test]["n_images"]
        return n["train"] + n["val"] if part == "all" else n[part]

    def REC(self, name: str, test: str, key: str):
        return self.row(name, test)[key]

    def STAGE(self, stage: str) -> str:
        done = [j for j in self.doc["compute"]["jobs"] if j["stage"] == stage and j["exit"] == 0 and j["record_written"]]
        cut = [j for j in self.doc["compute"]["jobs"] if j["stage"] == stage and not (j["exit"] == 0 and j["record_written"])]
        text = f"done, {len(done)} of {EXPECTED[stage]}" if len(done) >= EXPECTED[stage] else f"{len(done)} of {EXPECTED[stage]} done"
        return text + (f"; {len(cut)} start(s) cut off and run again" if cut else "")

    def NROWS(self, seeds: int | None = None) -> int:
        """Rows (a set on a test) of the pilot; with seeds: those with exactly that many trainings."""
        rows = [r for t in self.doc["tests"].values() for r in t["rows"]]
        return len(rows) if seeds is None else sum(1 for r in rows if len(r["seeds"]) == seeds)

    def SEEDR(self, name: str, test: str) -> float:
        """Largest minus smallest primary score of the seeds of a set (whole development part)."""
        return self.row(name, test)["by_part"]["all"]["range_between_seeds"]

    def BSEEDR(self, key: str, test: str) -> float:
        ps = self.bar(key, test)["by_part"]["all"]["per_seed"]
        return max(ps) - min(ps)

    def REVERSE_SAME(self) -> str:
        """Is each network of the reverse test the network of the harness's row "all real labels"? In words, from the two records."""
        parts = []
        for real, name in (("octa500_3m", "OCTA-500"), ("giarratano", "Giarratano")):
            t = self.doc["reverse_test"]["trainings"].get(real)
            if t is None:
                parts.append(f"the {name} network: not trained")
                continue
            h = t["harness_record_of_the_same_training"]
            if h is None:
                parts.append(f"the {name} network: no record of the harness to compare with")
            elif h["same_threshold"] and abs(h["select_score_difference"]) < 5e-7 and h["same_losses"]:
                parts.append(f"the {name} network has the threshold ({t['threshold']}), the validation Dice ({t['select_score']:.4f}) and the losses of the harness's own record `{h['record']}` to the last digit")
            else:
                thr = "the same threshold" if h["same_threshold"] else f"threshold {t['threshold']} against {h['threshold']}"
                parts.append(f"the {name} network is near the harness's own record `{h['record']}` and not identical with it: {thr}, validation Dice {t['select_score']:.4f} against "
                             f"{h['select_score']:.4f}" + ("" if h.get("threads") else " (that record is from the first session and does not say with how many threads it was trained; this one had one)"))
        return "; ".join(parts)

    def RACE_NOTE(self) -> str:
        st = self.doc["checks"]["results_dev_state"]
        a = st.get("after_queue")
        if a is None:
            return "Not looked at."
        if a["complete"]:
            text = (f"It did not happen here: after the last job the harness's table held all {a['rows_in_table']} rows of the pilot with the seeds of the {a['records']} records")
        else:
            text = (f"It happened here: after the last job the harness's table lacked {len(a['missing_rows'])} row(s) and held {len(a['rows_with_other_seeds'])} with other seeds than the records"
                    + ("" if a["readable"] else "; the file could not be read as JSON"))
        f = st.get("final")
        return text + ("; `report_dev.py` was run once after the last job all the same, and the table is complete." if f and f["complete"] else "; `report_dev.py` was run once after the last job.")

    def CHECK_PROTOCOL(self) -> str:
        c = self.doc["checks"].get("check_protocol")
        if not c:
            return "not run."
        if c["failed"] == 0:
            return (f"`eval/code/check_protocol.py` (which compares the harness's tables and protocol with its records; it writes nothing) passes with the pilot's {self.doc['records']['pilot_dev_records']} "
                    f"records in `runs_dev/` and the pilot's rows in `results_dev.*`: {c['passed']} checks passed, none failed.")
        return (f"`eval/code/check_protocol.py` (which compares the harness's tables and protocol with its records; it writes nothing) reports {c['failed']} failed of {c['passed'] + c['failed']} checks with the "
                f"pilot's records in `runs_dev/`: " + "; ".join(c["failed_lines"][:5]))

    def NULL_RANGE(self) -> str:
        v = max(s["range"] for s in self.doc["seed_spread"] if s["set"] == "null_set")
        return f"{v * 100:.1f}"

    def REPRO(self) -> str:
        v = max(d["reproduce_max_abs_difference"] for k, d in self.doc["diagnosis"].items() if d["tag"].startswith("pilot_"))
        return f"{v:.4f}"

    def PS(self, name: str, test: str, part: str = "all") -> str:
        return " and ".join(f"{v:.3f}" for v in self.row(name, test)["by_part"][part]["per_seed"])

    def b(self, key: str, test: str, part: str = "all") -> float:
        return self.bar(key, test)["by_part"][part]["mean"]

    def B(self, key: str, test: str, part: str = "all") -> str:
        return f"{self.b(key, test, part):.3f}"

    def BS(self, key: str, test: str, score: str) -> str:
        return f"{self.bar(key, test)['scores'][score]['mean']:.3f}"

    def SUP(self, test: str) -> str:
        return f"{self.doc['tests'][test]['all_real_labels_validation_part']:.3f}"

    def s(self, name: str, test: str, score: str) -> float:
        return self.row(name, test)["scores"][score]["mean"]

    def S(self, name: str, test: str, score: str) -> str:
        return f"{self.s(name, test, score):.3f}"

    def OWN(self, name: str, test: str) -> str:
        return f"{self.row(name, test)['sim_label_fraction']:.3f}"

    def d(self, name: str, test: str, key: str, part: str = "all") -> dict:
        return self.row(name, test)["against"][key][part]

    def D(self, name: str, test: str, key: str, part: str = "all") -> str:
        return f"{self.d(name, test, key, part)['mean']:+.3f}"

    def DN(self, name: str, test: str, key: str, part: str = "all") -> str:
        x = self.d(name, test, key, part)
        return f"{x['a_better_on']} of {x['n']}"

    def pts(self, x: float) -> str:
        """A difference of scores in points (hundredths), one decimal, unsigned."""
        return f"{abs(x) * 100:.1f}"

    def DP(self, name: str, test: str, key: str, part: str = "all") -> str:
        return self.pts(self.d(name, test, key, part)["mean"])

    def sets(self, test: str) -> list[str]:
        return [r["set"] for r in self.doc["tests"][test]["rows"]]

    def rng(self, test: str, names: list[str] | None = None, part: str = "all") -> tuple[float, float]:
        v = [self.p(n, test, part) for n in (names or self.sets(test))]
        return min(v), max(v)

    def R(self, test: str, names: list[str] | None = None, part: str = "all") -> str:
        lo, hi = self.rng(test, names, part)
        return f"{lo:.3f} to {hi:.3f}"

    def RD(self, test: str, key: str, names: list[str] | None = None, part: str = "all", points: bool = True) -> str:
        """Range of the differences to a row of the bar, in points, with the sign of each end."""
        v = sorted(self.d(n, test, key, part)["mean"] for n in (names or self.sets(test)))
        if points:
            return f"{v[0] * 100:+.1f} to {v[-1] * 100:+.1f}"
        return f"{v[0]:+.3f} to {v[-1]:+.3f}"

    def RDU(self, test: str, key: str, names: list[str] | None = None, part: str = "all") -> str:
        """Range of the sizes of the differences to a row of the bar, in points, smallest first (for differences of one sign)."""
        v = [self.d(n, test, key, part)["mean"] for n in (names or self.sets(test))]
        if min(v) < 0 < max(v):
            raise ValueError(f"the differences to {key} on {test} have both signs: use RD")
        v = sorted(abs(x) for x in v)
        return f"{v[0] * 100:.1f} to {v[-1] * 100:.1f}"

    def RS(self, test: str, score: str, names: list[str] | None = None) -> str:
        v = [self.s(n, test, score) for n in (names or self.sets(test))]
        return f"{min(v):.3f} to {max(v):.3f}"

    def best(self, test: str, names: list[str] | None = None) -> str:
        return max(names or self.sets(test), key=lambda n: self.p(n, test))

    def worst(self, test: str, names: list[str] | None = None) -> str:
        return min(names or self.sets(test), key=lambda n: self.p(n, test))

    # --- set against set
    def pair(self, a: str, b: str, test: str) -> dict:
        for x in self.doc["set_against_set"]:
            if (x["a"], x["b"], x["test"]) == (a, b, test):
                return x
        raise KeyError(f"no pair {a} minus {b} on {test}")

    def e(self, a: str, b: str, test: str, seed: int | None = None, part: str = "all") -> dict:
        x = self.pair(a, b, test)
        y = x["mean_over_common_seeds"] if seed is None else next(s for s in x["per_seed"] if s["seed"] == seed)
        return y if part == "all" else y["validation_part"]

    def E(self, a: str, b: str, test: str, seed: int | None = None, part: str = "all") -> str:
        return f"{self.e(a, b, test, seed, part)['mean']:+.3f}"

    def EP(self, a: str, b: str, test: str, seed: int | None = None, part: str = "all") -> str:
        return f"{self.e(a, b, test, seed, part)['mean'] * 100:+.1f}"

    def EN(self, a: str, b: str, test: str, seed: int | None = None) -> str:
        x = self.e(a, b, test, seed)
        return f"{x['a_better_on']} of {x['n']}"

    # --- diagnosis
    def dia(self, name: str, test: str, seed: int = 0) -> dict:
        tag = name if name in ("kreitner", "nullcurves", "kreitnerstroke") else f"pilot_{name}"
        return self.doc["diagnosis"][f"dev__sim__{tag}__{test}__unet__s{seed}"]

    def x(self, name: str, test: str, key: str, seed: int = 0) -> float:
        d = self.dia(name, test, seed)
        return d[key] if key in d else d["summary"][key]["mean"]

    def X(self, name: str, test: str, key: str, seed: int = 0, digits: int = 3) -> str:
        return f"{self.x(name, test, key, seed):.{digits}f}"

    def XR(self, names: list[str], test: str, key: str, seed: int = 0, digits: int = 3) -> str:
        v = [self.x(n, test, key, seed) for n in names]
        return f"{min(v):.{digits}f} to {max(v):.{digits}f}"

    def XPC(self, name: str, test: str, key: str, seed: int = 0, digits: int = 0) -> str:
        return f"{100 * self.x(name, test, key, seed):.{digits}f} %"

    def XRPC(self, names: list[str], test: str, key: str, seed: int = 0, digits: int = 0) -> str:
        v = [100 * self.x(n, test, key, seed) for n in names]
        return f"{min(v):.{digits}f} to {max(v):.{digits}f} %"

    # --- reverse test
    def v(self, real: str, name: str, key: str, place: str = "all_nine") -> float:
        a = self.doc["reverse_test"]["applications"][f"{real}__{name}"]
        if real == "octa500_3m":
            return a["summary"][key]["mean"]
        if place == "whole":
            return a["whole_pictures"][key]["mean"]
        return a["tiles_by_place"][place][key]["mean"]

    def V(self, real: str, name: str, key: str, place: str = "all_nine", digits: int = 3) -> str:
        return f"{self.v(real, name, key, place):.{digits}f}"

    def VR(self, real: str, names: list[str], key: str, place: str = "all_nine", digits: int = 3) -> str:
        v = [self.v(real, n, key, place) for n in names]
        return f"{min(v):.{digits}f} to {max(v):.{digits}f}"

    def rt(self, real: str) -> dict:
        return self.doc["reverse_test"]["trainings"][real]

    def RT(self, real: str, key: str, digits: int = 3) -> str:
        t = self.rt(real)
        v = t[key] if key in t else t["validation_part_summary"][key]["mean"]
        return f"{v:.{digits}f}" if isinstance(v, float) else str(v)

    # --- compute
    def C(self, key: str, digits: int = 0) -> str:
        v = self.doc["compute"][key]
        return f"{v:.{digits}f}" if isinstance(v, float) else str(v)

    def minutes(self, seconds: float) -> str:
        return f"{seconds / 60:.0f}"

    # --- tables
    def T(self, what: str, *args) -> str:
        if what == "main":
            return "\n".join(tb.main_table(self.doc, *args))
        if what == "differences":
            return "\n".join(tb.difference_table(self.doc, *args))
        if what == "pairs":
            return "\n".join(tb.pair_table(self.doc, list(args) or None))
        if what == "seeds":
            return "\n".join(tb.seed_table(self.doc))
        if what == "diagnosis":
            return "\n".join(tb.diagnosis_table(self.doc, *args))
        if what == "marks":
            return "\n".join(tb.marks_table(self.doc, *args))
        if what == "reverse_octa500":
            return "\n".join(tb.reverse_tables(self.doc)[0])
        if what == "reverse_giarratano":
            return "\n".join(tb.reverse_tables(self.doc)[1])
        if what == "not_run":
            return "\n".join(f"- {x['what']}: {x['reason']}." for x in self.doc["not_run"])
        if what == "jobs":
            lines = ["| stage | job | started | wall, s | of it paused, s | CPU, s | peak memory, MB | load average at start |", "|---|---|---|---|---|---|---|---|"]
            for j in self.doc["compute"]["jobs"]:
                if j["exit"] == 0 and j["record_written"]:
                    what_ = f"{j['set']} on {j['test']}, seed {j['seed']}" if j["kind"] == "simulated" else f"U-Net on the real {j['set']} training labels"
                    lines.append(f"| {j['stage']} | {what_} | {j['started'][11:]} | {j['wall_s']:.0f} | {j['paused_s']:.0f} | {j['cpu_user_s'] + j['cpu_sys_s']:.0f} | {j['peak_rss_mb']:.0f} | {j['load_at_start']:.2f} |")
            return "\n".join(lines)
        raise KeyError(what)


def fill(template: str, doc: dict) -> tuple[str, list[str]]:
    h = Helpers(doc)
    names = {k: getattr(h, k) for k in dir(h) if not k.startswith("_")}
    names.update(doc=doc, now=time.strftime("%Y-%m-%d %H:%M"), END=time.strftime("%H:%M"), ROSE_NOTE=tb.ROSE_NOTE, SVC6=SVC6, CAP=CAP, TREES=TREES,
                 N_RECORDS=doc["records"]["pilot_dev_records"], len=len, min=min, max=max, abs=abs, round=round, sorted=sorted, sum=sum, float=float, int=int, str=str)
    names["f3"] = tb.f3
    scope = {"__builtins__": {}, **names}  # one scope: a lambda or a generator inside a place sees the helpers only as globals
    problems: list[str] = []

    def one(m: re.Match) -> str:
        expr = m.group(1).strip()
        try:
            return str(eval(expr, scope))  # noqa: S307 - the template is this pilot's own text
        except Exception as exc:  # noqa: BLE001
            problems.append(f"{expr}: {type(exc).__name__}: {exc}")
            return f"[NOT FILLED: {expr}]"

    return re.sub(r"\{\{(.+?)\}\}", one, template, flags=re.S), problems


def rewrap(text: str, width: int = 104) -> str:
    """Wrap the prose again after the places were filled (tables, headings and indented code are left as they are)."""
    import textwrap

    out: list[str] = []
    block: list[str] = []

    def flush() -> None:
        if not block:
            return
        first = block[0]
        m = re.match(r"^(\s*)(- |\d+\. |\*\*[^*]+\*\*$)?", first)
        indent = m.group(1) if m else ""
        marker = m.group(2) if m and m.group(2) and not m.group(2).startswith("**") else ""
        body = " ".join(line.strip() for line in block).replace(" %", "\x00%")  # a number and its per cent sign stay on one line
        if marker:
            body = body[len(marker):] if body.startswith(marker) else body
            out.extend(textwrap.wrap(body, width=width, initial_indent=indent + marker, subsequent_indent=indent + " " * len(marker), break_long_words=False, break_on_hyphens=False))
        else:
            out.extend(textwrap.wrap(body, width=width, initial_indent=indent, subsequent_indent=indent, break_long_words=False, break_on_hyphens=False))
        block.clear()

    for line in text.split("\n"):
        stripped = line.strip()
        plain = not stripped or stripped.startswith(("|", "#"))  # the text has no indented code blocks
        starts_item = bool(re.match(r"^\s*(- |\d+\. )", line))
        if plain:
            flush()
            out.append(line)
        elif starts_item:
            flush()
            block.append(line)
        else:
            block.append(line)
    flush()
    return "\n".join(out).replace("\x00%", " %")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    doc = tb.load()
    template = "".join(p.read_text() for p in sorted(PARTS.glob("*.md")))
    text, problems = fill(template, doc)
    text = rewrap(text)
    OUT.write_text(text)
    print("wrote", OUT, f"({len(text.splitlines())} lines)")
    for p in problems:
        print("NOT FILLED:", p)
    return 1 if (problems and args.check) else 0


if __name__ == "__main__":
    sys.exit(main())
