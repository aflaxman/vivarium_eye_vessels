"""Write seeds_register.md, the page of the register of seeds, from register.json beside this file.

    python -I -B build_register.py

It reads register.json and nothing else, and writes seeds_register.md beside it. Every word and number of the
page stands in register.json; the page leaves out what a reader of five minutes does not need (the second and
later sources of an entry, the notes, the makers, the exact runs)."""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRATCH = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/"
REPOSITORY = "/home/user/vivarium_eye_vessels/"
KINDS = (
    ("eye", "Seeds of eyes", "The seed of a grown eye, of an anatomy that was drawn, or of a capillary generator."),
    ("scan", "Seeds of scans", "The seed of an acquisition of the instrument or of the noise of a prototype renderer."),
    ("tube field", "Tube fields", "The number of a field of random tubes."),
    ("training", "Seeds of trainings", "The seed of a network's first weights and of its draws of windows."),
    ("draw", "Seeds of draws", "The seed of a random choice: a split, a panel's order, a sample, a made-up scene of a test."),
)
SHORT_STATUS = {
    "spent: scored as a test eye": "SPENT",
    "seen: grown or looked at, cannot be a test eye": "seen",
    "reserved": "reserved",
    "proposed only": "proposed only",
    "a training or draw seed: may be used again, say so in the new text": "may be used again",
    "held in a test of the package": "held in a test",
}


def place(path: str) -> str:
    """A path as the page shows it: from the repository or from the scratch space."""
    if path.startswith(REPOSITORY):
        return "repository: " + path[len(REPOSITORY):]
    if path.startswith(SCRATCH):
        return path[len(SCRATCH):]
    return path


def cell(text: str, most: int) -> str:
    """A text for a cell of a table: on one line, pipes escaped, cut at a blank where it is too long."""
    text = " ".join(str(text).split())
    if len(text) > most:
        cut = text[: most - 2]
        blank = cut.rfind(" ")
        text = (cut[:blank] if blank > most // 2 else cut).rstrip(" ,;:(") + " …"
    return text.replace("|", "\\|")


def source_cell(source: dict) -> str:
    where = place(source["path"])
    return cell(where if not source["line"] else f"{where}:{source['line']}", 150)


def table(entries: list[dict]) -> list[str]:
    rows = ["| id | numbers | what was done | use | one source |", "|---|---|---|---|---|"]
    for entry in entries:
        done = SHORT_STATUS[entry["status_for_a_new_test"]] + ": " + "; ".join(entry["what_was_done"])
        rows.append(
            f"| {entry['id']} | {cell(entry['numbers'], 120)} | {cell(done, 150)} | {cell(entry['use'], 130)} | "
            f"{source_cell(entry['sources'][0])} |"
        )
    return rows


def bullets(items: list[str]) -> list[str]:
    return [f"- {' '.join(item.split())}" for item in items]


def main() -> None:
    register = json.loads((HERE / "register.json").read_text(encoding="utf-8"))
    counts = register["counts"]
    free = register.get("free_for_a_new_experiment")
    page = ["# Register of seeds", ""]
    page += [register["what_this_is"], ""]
    lists = register["lists_used"]
    page += [
        f"Written {register['written_utc']} (UTC) from two lists: {lists[0]['entries']} entries by the texts and "
        f"{lists[1]['entries']} by the code and the records. It holds {counts['entries']} entries with {counts['sources']} "
        f"sources ({', '.join(str(n) + ' of ' + kind + 's' for kind, n in counts['by_kind'].items() if n)}); "
        f"{counts['corrected_or_struck']} things of the lists were corrected or struck, and the hunt found "
        f"{counts['entries_found_by_the_hunt']} entries that neither list had and added to "
        f"{counts['additions_of_the_hunt_to_entries_of_the_lists']} others. The whole register, with every source, note and "
        "exact run of numbers, is `register.json`; this page is made of it by `build_register.py`.",
        "",
    ]
    page += ["## In short", ""] + bullets(register["in_short"]) + [""]
    page += [
        "## How to read the tables",
        "",
        "- One row is one entry: numbers, kind and use. A number can stand in several rows and in several tables.",
        "- The third column begins with what the entry means for a new test: **SPENT** (scored as a test eye), **seen** (grown, "
        "looked at, or used in a way that rules it out), **held in a test** of the package, **reserved**, **proposed only**, or "
        "**may be used again** (a training or draw seed; say so in the new text). A number has the strongest of its rows.",
        "- 'seen' is used with caution: it also stands for an anatomy that was drawn without growing the eye, for a seed that keyed "
        "a capillary generator on the trees of another eye, and for a seed of a published example command.",
        "- A source is a path from the repository or from the scratch space, and a line; a path without a line is the name of a "
        "file or folder. `register.json` has the words of every line.",
        "",
    ]
    for kind, title, meaning in KINDS:
        entries = [entry for entry in register["entries"] if entry["kind"] == kind]
        page += [f"## {title} ({len(entries)})", "", meaning, ""] + table(entries) + [""]
    page += ["## Not seeds, but numbers that look like them", "", "| numbers | what they are |", "|---|---|"]
    for item in register["not_seeds_but_look_like_them"]:
        page.append(f"| {cell(item['numbers'], 110)} | {cell(item['what'], 330)} |")
    page += ["", "## Heard of, not found", ""]
    page += bullets([f"{item['what']}: {item['why']}" for item in register["heard_of_not_found"]])
    page += ["", "Heard of by one reader and found since:", ""] + bullets(register["heard_of_and_found_since"])
    page += ["", "## Corrected or struck", ""]
    page += bullets(
        [f"{item['entry']}: {item['what']}. Was: {item['was']}. Now: {item['now']}. ({item['source']})" for item in register["corrected_or_struck"]]
    )
    hunt = register["found_by_the_hunt"]
    page += ["", "## Found by the hunt", "", "Entries that neither list had:", ""]
    page += bullets([f"{item['id']} ({item['kind']}): {item['numbers']}. {item['use']}." for item in hunt if "id" in item])
    page += ["", "Added to entries of the lists:", ""] + bullets([item["text"] for item in hunt if "text" in item])
    page += ["", "## The starting points, held against the sources", ""]
    page += bullets([f"\"{item['said']}\": {item['found']} ({item['where']}). {item['more']}" for item in register["the_starting_points"]])
    page += ["", "## One seed is not one eye", ""] + bullets(register["one_seed_is_not_one_eye"])
    page += ["", "## What the register cannot know", ""] + bullets(register["what_the_register_cannot_know"])
    page += ["", "## For the coordinator", ""] + bullets(register["for_the_coordinator"])
    page += ["", "## Free for a new experiment", ""]
    if free is None:
        page += ["No ranges are proposed in this register.", ""]
    else:
        page += [free["in_one_sentence"], "", free["why_six_digits"], "", free["six_digits_in_the_code"], ""]
        page += ["| for | numbers | how many | nearest numbers in the register | last search |", "|---|---|---|---|---|"]
        for item in free["ranges"]:
            near = item["nearest_numbers_in_the_register"]
            page.append(
                f"| {item['for']} | {item['from']} to {item['to']} | {item['how_many']} | below: {near['below']['number']} "
                f"({near['below']['entry']}); above: {near['above']['number']} ({near['above']['entry']}) | "
                f"{item['last_search']['result']} ({item['last_search']['run_utc']}) |"
            )
        page += [""] + bullets([f"{item['for']}: {item['purpose']}" for item in free["ranges"]])
        counted = ", ".join(f"{item['numbers_one_slip_away']} for the {item['for']}" for item in free["ranges"])
        page += ["", free["one_typing_slip"] + f" ({counted}.)", "", free["the_ranges_differ_in_two_digits"], ""]
        rule = free["scan_seed_rule"]
        page += ["**Scan seeds.** " + rule["rule"], ""] + bullets(rule["why_it_cannot_collide"])
        page += ["", "Conditions: " + rule["conditions"], "", "Another rule: " + rule["if_another_rule_is_wanted"], ""]
        page += ["**The last search**, one command for each range and one for the scan seeds (" + free["the_search"]["what_it_is"] + "):", ""]
        page += ["```"]
        for item in free["ranges"] + [{"last_search": rule["last_search"]}]:
            search = item["last_search"]
            page += [search["command"], f"    {search['result']}    ({search['run_utc']})"]
        page += ["```", "", free["the_search"]["tried"], ""]
        page += ["What the checks do not cover:", ""] + bullets(free["what_the_checks_do_not_cover"])
        page += ["", free["to_keep_them_free"], ""]
        page += ["An eye of a seed is another eye under another version of the generator:", ""] + bullets(register["one_seed_is_not_one_eye"][-2:])
        page += [""]
    (HERE / "seeds_register.md").write_text("\n".join(page), encoding="utf-8")
    print("written", HERE / "seeds_register.md", len(page), "lines")


if __name__ == "__main__":
    main()
