"""Make three_d/seeds/register.json from the two readers' lists and the merge plan beside this file.

Reads by_texts.json, by_code.json, plan_eyes.py, plan_rest.py, plan_notes.py and, where it exists, free_ranges.json;
holds every source against its file (the quoted words on the quoted line, or the named file or folder exists) and
stops at the first that fails; writes register.json with the time of the clock.  It changes nothing else."""

import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import plan_eyes  # noqa: E402
import plan_notes  # noqa: E402
import plan_rest  # noqa: E402
from plan_eyes import DRAWN, PROPOSED, RESERVED, SEEN, SPENT, TEST  # noqa: E402

S = plan_eyes.S
R = plan_eyes.R
SEEDS = S + "three_d/seeds/"
KINDS = ("eye", "scan", "tube field", "training", "draw", "other")
STATUSES = (SPENT, SEEN, RESERVED, PROPOSED, DRAWN, TEST)
SET2 = [5319, 5527, 8141, 8272, 9647, 12768, 14008, 17859, 18916, 21465, 22607, 22663, 24183, 24716, 26429, 26793, 28109,
        31763, 31891, 34697, 35979, 38932, 45017, 45234, 45273, 45341, 47912, 48858, 52057, 54240, 54395, 54476, 56196,
        57464, 57555, 58467, 64778, 66388, 67091, 68584, 68968, 71668, 74233, 77236, 78393, 78802, 79899, 80871, 81042,
        84372, 86927, 88136, 88975, 92462, 93211, 93709, 94001, 94112, 94586, 95847]

texts = json.load(open(SEEDS + "by_texts.json"))
code = json.load(open(SEEDS + "by_code.json"))
LISTS = {"T": texts["entries"], "C": code["entries"]}
NAMES = {"T": "by_texts", "C": "by_code"}
file_rows: dict[str, list[str]] = {}


def rows_of(path: str) -> list[str]:
    if path not in file_rows:
        with open(path, encoding="utf-8", errors="replace") as handle:
            file_rows[path] = handle.read().split("\n")
    return file_rows[path]


def squeeze(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def full(path: str) -> str:
    if path.startswith("$R/"):
        return R + path[3:]
    return path if path.startswith("/") else S + path


def checked(source: dict, where: str) -> dict:
    """The source, if its words stand on its line or its name exists."""
    path, line, words = source["path"], source.get("line", 0), source.get("words", "")
    if not line:
        if not os.path.exists(path):
            raise SystemExit(f"{where}: no such file or folder: {path}")
        return {"path": path, "line": 0, "words": words or os.path.basename(path), "is": "a name of a file or folder"}
    rows = rows_of(path)
    if line > len(rows) or squeeze(words) not in squeeze(rows[line - 1]):
        raise SystemExit(f"{where}: the words are not on line {line} of {path}: {words!r}")
    return {"path": path, "line": line, "words": words}


def added(path: str, words: str | None, where: str) -> dict:
    """A source that the register's maker adds: the first line of the file that holds the words."""
    path = full(path)
    if words is None:
        return checked({"path": path, "line": 0}, where)
    rows = rows_of(path)
    for number, row in enumerate(rows, 1):
        if squeeze(words) in squeeze(row):
            return {"path": path, "line": number, "words": words}
    raise SystemExit(f"{where}: no line of {path} holds {words!r}")


def merged_runs(runs: list[list[int]]) -> list[list[int]]:
    out: list[list[int]] = []
    for a, b in sorted([int(a), int(b)] for a, b in runs):
        if out and a <= out[-1][1] + 1:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return out


def parsed(numbers: str) -> list[list[int]]:
    """The runs of a text that holds only numbers, 'to', commas and semicolons."""
    if not re.fullmatch(r"[\d\s,;to]+", numbers):
        raise ValueError(numbers)
    runs = []
    for part in re.split(r"[,;]", numbers):
        part = part.strip()
        if not part:
            continue
        ends = [int(x) for x in part.split("to")]
        runs.append([ends[0], ends[-1]])
    return merged_runs(runs)


def references(plan: dict) -> list[tuple[str, int, list[int] | None]]:
    out = []
    for tag in ("T", "C"):
        for ref in plan.get(tag, []):
            out.append((tag, ref, None) if isinstance(ref, int) else (tag, ref[0], list(ref[1])))
    return out


NEGATIONS = ("not grown", "nothing grown", "no eye is grown", "no eye of these seeds was grown", "not trained", "never trained",
             "not made", "not run", "no source says that it was run", "no source says that these lines were run",
             "no source says that the lines of the documents were run as written", "not grown to the end", "no eye of the model",
             "no eye and no picture", "nothing kept")


def what_was_done(entry: dict) -> list[str]:
    """The words of the task for what was done, read off the text of the entry; the plan may give them itself."""
    text = entry["done"].lower()
    plain = text
    for phrase in NEGATIONS:
        plain = plain.replace(phrase, " ")
    kind, status = entry["kind"], entry["status_for_a_new_test"]
    did = []
    only_named = status == PROPOSED or (status == RESERVED and "grown" not in plain)
    if kind == "eye":
        if "anatomy only" in entry.get("maker", "") or ("not grown" in text and not re.search(r"\bgrown\b|\bgrew\b", plain)):
            did.append("anatomy drawn, not grown")
        elif re.search(r"\bgrown\b|\bgrew\b", plain) and not only_named:
            did.append("grown")
    elif kind == "tube field" and not only_named:
        did.append("made")
    elif not only_named and status != TEST:
        did.append("used")
    if re.search(r"looked at|shown|sent to the owner|sheets? of|drawn as|drawn in|pictures? of|drawings? of|rendered", plain) and not only_named:
        did.append("looked at")
    if re.search(r"trained on|\btrained\b", plain) and not only_named:
        did.append("trained on")
    if re.search(r"threshold|development|validation|measur|judg|calibrat|shaping|shape|check|statistic|evaluat|screen|compar|scorecard|fit ", plain) \
            and not only_named and status != SPENT:
        did.append("used for development or validation")
    if status == SPENT:
        did.append("scored as a test eye")
    if status == TEST or re.search(r"held in (a )?tests?|held in the tests|in tests of the", plain):
        did.append("held in a test of the package")
    if re.search(r"published|default seeds|default eye|the readme|the deck", plain):
        did.append("published")
    if status == RESERVED or re.search(r"reserved in writing|set aside", plain):
        did.append("reserved")
    if status == PROPOSED or re.search(r"\bproposed\b", plain):
        did.append("proposed")
    return did or ["named"]


def built(plan: dict, number: int) -> dict:
    where = f"entry {number} ({plan['n'][:40]})"
    refs = references(plan)
    sources, seen, in_lists = [], set(), []
    for tag, index, picks in refs:
        entry = LISTS[tag][index]
        in_lists.append(f"{NAMES[tag]} #{index}" + ("" if picks is None else " (in part)"))
        for k, source in enumerate(entry["sources"]):
            if picks is not None and k not in picks:
                continue
            key = (source["path"], source.get("line", 0))
            if key in seen:
                continue
            seen.add(key)
            sources.append(dict(checked(source, where), by=NAMES[tag]))
    for path, words in plan.get("extra", []):
        source = added(path, words, where)
        if (source["path"], source["line"]) not in seen:
            seen.add((source["path"], source["line"]))
            sources.append(dict(source, by="the register"))
    if not sources:
        raise SystemExit(f"{where}: no source")
    first = None
    for tag, index, picks in refs:
        if picks is None:
            first = LISTS[tag][index]
            break
    if first is None and refs:
        first = LISTS[refs[0][0]][refs[0][1]]
    done = plan.get("done") or (first["done"] if first else None)
    use = plan.get("use") or (first["use"] if first else None)
    if not done or not use:
        raise SystemExit(f"{where}: no words for what was done or for the use")
    if "runs" in plan:
        runs = [[n, n] for n in SET2] if plan["runs"] == "SET2" else merged_runs(plan["runs"])
        runs_are = plan.get("runs_are", "exact")
    else:
        whole = [(tag, index) for tag, index, picks in refs if tag == "T" and picks is None]
        if whole and (plan.get("runs_of_T") or plan["n"] == LISTS["T"][whole[0][1]]["numbers"]):
            source_entry = LISTS["T"][whole[0][1]]
            runs, runs_are = merged_runs(source_entry["runs"]), plan.get("runs_are", source_entry.get("runs_are", "exact"))
        else:
            try:
                runs, runs_are = parsed(plan["n"]), plan.get("runs_are", "exact")
            except ValueError:
                raise SystemExit(f"{where}: the numbers need runs of their own") from None
    if plan["st"] not in STATUSES or plan["k"] not in KINDS:
        raise SystemExit(f"{where}: status or kind")
    notes = []
    other_notes = [LISTS[tag][index].get("note", "") for tag, index, picks in refs if picks is None]
    if plan.get("note"):
        notes.append(plan["note"])
    if plan.get("keep_notes", True):
        for note in other_notes:
            if note and note not in notes:
                notes.append(note)
    entry = {
        "numbers": plan["n"],
        "from": runs[0][0] if runs else None,
        "to": runs[-1][1] if runs else None,
        "runs": runs,
        "runs_are": runs_are,
        "kind": plan["k"],
        "done": done,
        "use": use,
        "status_for_a_new_test": plan["st"],
        "sources": sources,
        "in_the_lists": in_lists or [plan.get("from_note") or "neither: found by the hunt"],
        "note": " | ".join(notes),
    }
    if plan.get("maker"):
        entry["maker"] = plan["maker"]
    if plan.get("found"):
        entry["found_by_the_hunt"] = True
    entry["what_was_done"] = plan.get("did") or what_was_done(entry)
    return entry


def side_sources(item: dict, where: str) -> list[dict]:
    sources = []
    for tag, key in (("T", "T"), ("C", "C")):
        if key in item:
            their = (texts if tag == "T" else code)["not_seeds_but_look_like_them"][item[key]]
            for source in their.get("sources", []):
                sources.append(dict(checked(source, where), by=NAMES[tag]))
    for path, words in item.get("extra", []):
        sources.append(dict(added(path, words, where), by="the register"))
    return sources


def main() -> None:
    plans = plan_eyes.EYES + plan_rest.SCANS + plan_rest.TUBES + plan_rest.TRAININGS + plan_rest.DRAWS
    entries = [built(plan, number) for number, plan in enumerate(plans)]
    order = {kind: place for place, kind in enumerate(KINDS)}
    big = 10**30
    entries.sort(key=lambda e: (order[e["kind"]], e["from"] if e["from"] is not None else big,
                                e["to"] if e["to"] is not None else big, e["use"]))
    counters: dict[str, int] = {}
    short = {"eye": "E", "scan": "S", "tube field": "F", "training": "T", "draw": "D", "other": "O"}
    for entry in entries:
        counters[entry["kind"]] = counters.get(entry["kind"], 0) + 1
        entry["id"] = f"{short[entry['kind']]}{counters[entry['kind']]:03d}"
    entries = [{"id": e["id"], **{k: v for k, v in e.items() if k != "id"}} for e in entries]
    unused = dict(plan_notes.DID)
    for entry in entries:
        for (numbers, start), did in plan_notes.DID.items():
            if entry["numbers"] == numbers and entry["use"].startswith(start):
                entry["what_was_done"] = list(did)
                unused.pop((numbers, start), None)
    if unused:
        raise SystemExit(f"words for what was done that meet no entry: {list(unused)}")
    by_kind: dict[str, list] = {kind: [] for kind in KINDS}
    for entry in entries:
        for a, b in entry["runs"]:
            by_kind[entry["kind"]].append([a, b, f"{entry['use']} [{entry['id']}: {entry['status_for_a_new_test'].split(':')[0]}]"])
    for kind in by_kind:
        by_kind[kind].sort(key=lambda row: (row[0], row[1], row[2]))
    not_seeds = []
    for place, item in enumerate(plan_rest.NOT_SEEDS):
        not_seeds.append({"numbers": item["numbers"], "what": item["what"], "sources": side_sources(item, f"not a seed {place}")})
    used_refs = {"T": set(), "C": set()}
    for plan in plans:
        for tag, index, _ in references(plan):
            used_refs[tag].add(index)
    missing = {tag: sorted(set(range(len(LISTS[tag]))) - used_refs[tag]) for tag in ("T", "C")}
    if missing["T"] or missing["C"]:
        raise SystemExit(f"entries of the lists that the plan does not use: {missing}")
    stamp = subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()
    found = [
        {"what": "an entry that neither list had", "id": e["id"], "kind": e["kind"], "numbers": e["numbers"], "use": e["use"],
         "source": f"{e['sources'][0]['path']}:{e['sources'][0]['line']}"}
        for e in entries if e.get("found_by_the_hunt")
    ]
    new_entries = len(found)
    found += [{"what": "added to an entry of the lists", "text": text} for text in plan_notes.ADDED_TO_ENTRIES]
    register = {
        "written_utc": stamp,
        "what_this_is": plan_notes.WHAT_THIS_IS,
        "in_short": plan_notes.IN_SHORT,
        "how_to_read": plan_notes.HOW_TO_READ,
        "lists_used": [
            {"file": SEEDS + "by_texts.json", "written_utc": texts.get("written_utc"), "entries": len(LISTS["T"]),
             "sources": sum(len(e["sources"]) for e in LISTS["T"])},
            {"file": SEEDS + "by_code.json", "written_utc": code.get("written_utc"), "entries": len(LISTS["C"]),
             "sources": sum(len(e["sources"]) for e in LISTS["C"])},
        ],
        "counts": {
            "entries": len(entries),
            "by_kind": {kind: sum(1 for e in entries if e["kind"] == kind) for kind in KINDS},
            "by_status": {status: sum(1 for e in entries if e["status_for_a_new_test"] == status) for status in STATUSES},
            "sources": sum(len(e["sources"]) for e in entries),
            "entries_found_by_the_hunt": new_entries,
            "additions_of_the_hunt_to_entries_of_the_lists": len(plan_notes.ADDED_TO_ENTRIES),
            "corrected_or_struck": sum(1 for item in plan_notes.CORRECTED_OR_STRUCK if item["counted"]),
        },
        "entries": entries,
        "by_kind": by_kind,
        "not_seeds_but_look_like_them": not_seeds,
        "heard_of_not_found": plan_rest.HEARD_OF_NOT_FOUND,
        "heard_of_and_found_since": plan_rest.RESOLVED,
        "corrected_or_struck": plan_notes.CORRECTED_OR_STRUCK,
        "found_by_the_hunt": found,
        "how_it_was_hunted": plan_notes.HUNTS,
        "the_starting_points": plan_notes.STARTING_POINTS,
        "checked": plan_notes.CHECKED,
        "one_seed_is_not_one_eye": plan_notes.ONE_SEED_IS_NOT_ONE_EYE,
        "what_the_register_cannot_know": plan_notes.CANNOT_KNOW,
        "for_the_coordinator": plan_notes.FOR_THE_COORDINATOR,
        "disclosures": plan_notes.DISCLOSURES,
        "made_with": {
            "folder": HERE,
            "files": "make_register.py (this build), plan_eyes.py, plan_rest.py, plan_notes.py (the merge plan and the words), "
                     "check_sources.py, open_sources.py, context.py (the checks), hunt_a.py, hunt_a_long.py, hunt_a_residue.py, "
                     "hunt_a_map.py, hunt_b.py, hunt_d.py, show.py (the hunts), free_search.py, search_range.sh, "
                     "make_free_ranges.py, search_results.txt (the free ranges); ../build_register.py writes the page",
            "tools": "No tool refused a file name or a command; the files were written by the file tool, by shell and by these scripts.",
        },
    }
    ranges_file = os.path.join(HERE, "free_ranges.json")
    if os.path.exists(ranges_file):
        register["free_for_a_new_experiment"] = json.load(open(ranges_file))
    with open(SEEDS + "register.json", "w", encoding="utf-8") as handle:
        json.dump(register, handle, indent=1, ensure_ascii=False)
        handle.write("\n")
    print("written", stamp, "entries", len(entries), register["counts"])


if __name__ == "__main__":
    main()
