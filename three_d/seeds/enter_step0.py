"""Enter the seeds of step 0 of the second 3D experiment into the register, on the day its text is fixed.

usage: enter_step0.py [--write]
Reads the entries from the record of the text (step0/final2/settled.json, seeds_for_the_register), the digest of
the fixed text from its digest file, and the commit of the grower from its worktree. Adds one entry for each use
to register.json (a copy of the register before it is kept beside it) and a section to seeds_register.md. Every
time is read from the clock. Nothing of the step is opened but those three things.
"""
import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRATCH = HERE.parent.parent
STEP = SCRATCH / "three_d" / "exp2" / "step0"
GROWER = SCRATCH / "wt" / "eyes_8afc4d2"
PREFIX = {"eye": "E", "scan": "S", "training": "T"}
STATUS = {
    "seen: grown and trained on": "seen: grown or looked at, cannot be a test eye",
    "seen: grown, and a network's cuts were set on them": "seen: grown or looked at, cannot be a test eye",
    "seen: grown and scored; they served the choice of the form": "seen: grown or looked at, cannot be a test eye",
    "reserved": "reserved",
    "seen": "seen: grown or looked at, cannot be a test eye",
    "used by this step; the later test uses neither": "a training or draw seed: may be used again, say so in the new text",
}


def main() -> int:
    write = "--write" in sys.argv[1:]
    line = (STEP / "text_of_step_0.sha256").read_text().split()
    digest = line[0]
    text = STEP / "text_of_step_0.md"
    if hashlib.sha256(text.read_bytes()).hexdigest() != digest:
        raise SystemExit("The text does not have the digest of its digest file.")
    commit = subprocess.run(
        ["git", "--no-optional-locks", "-C", str(GROWER), "rev-parse", "HEAD"], capture_output=True, text=True, check=True
    ).stdout.strip()
    if not commit.startswith("8afc4d2"):
        raise SystemExit(f"The grower stands at {commit}, not at 8afc4d2.")
    record = json.loads((STEP / "final2" / "settled.json").read_text())
    if record["sha256_of_the_text"] != digest:
        raise SystemExit("The record of the text names another digest than the fixed text has.")
    register_path = HERE / "register.json"
    register = json.loads(register_path.read_text())
    entries = register["entries"]
    now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    held = {(low, high): entry["id"] for entry in entries for low, high in entry["runs"]}
    lines_of_the_text = text.read_text().split("\n")
    at = next(n for n, row in enumerate(lines_of_the_text, 1) if row.startswith("### 3.2 "))
    added = []
    for given in record["seeds_for_the_register"]:
        if given["kind"] not in PREFIX:
            continue
        runs = [list(run) for run in given["runs"]]
        if given["kind"] != "training":
            for low, high in runs:
                for (a, b), other in held.items():
                    if not (high < a or b < low):
                        raise SystemExit(f"{low} to {high} meets the entry {other} of the register.")
        letter = PREFIX[given["kind"]]
        number = 1 + max(int(entry["id"][1:]) for entry in entries if entry["id"][0] == letter)
        use = given["use"].split(" (if the text is changed")[0]
        if digest not in use:
            raise SystemExit("An entry does not name the digest of the fixed text.")
        entry = {
            "id": f"{letter}{number:03d}",
            "numbers": given["numbers"],
            "from": min(low for low, _ in runs),
            "to": max(high for _, high in runs),
            "runs": runs,
            "runs_are": "exact",
            "kind": given["kind"],
            "done": given["what_the_entry_says"] + ". More exactly: " + given["more_exactly"],
            "use": use,
            "status_for_a_new_test": STATUS[given["for_a_new_test"]],
            "maker": given["maker"]
            if commit in given["maker"]
            else given["maker"] + f"; on eyes grown by the package at commit {commit} (the grower, wt/eyes_8afc4d2)",
            "sources": [
                {
                    "path": str(text),
                    "line": at,
                    "words": "3.2 Every seed that the step takes",
                    "by": "entered by the coordinator on the day the text was fixed",
                }
            ],
            "note": (
                f"Entered at {now}, when the text of step 0 was fixed (SHA-256 {digest}) and before anything of the "
                "step was built, grown, made, trained or scored: the entry says what the text has the step do with "
                f"these numbers, not what has been done. In the words of the text for a new test: {given['for_a_new_test']}."
            ),
            "what_was_done": ["entered from a fixed text before the step ran"],
            "entered_utc": now,
        }
        entries.append(entry)
        added.append(entry)
    print(json.dumps([{k: e[k] for k in ("id", "kind", "numbers", "status_for_a_new_test")} for e in added], indent=1)[:2500])
    if not write:
        print("not written: call with --write")
        return 0
    before = HERE / "register.before_step0.json"
    if before.exists():
        raise SystemExit("The entries of step 0 were entered before: register.before_step0.json stands.")
    before.write_bytes(register_path.read_bytes())
    counts = register["counts"]
    counts["entries"] = len(entries)
    for entry in added:
        counts["by_kind"][entry["kind"]] += 1
        counts["by_status"][entry["status_for_a_new_test"]] = counts["by_status"].get(entry["status_for_a_new_test"], 0) + 1
        counts["sources"] += len(entry["sources"])
        register["by_kind"][entry["kind"]].append(
            [entry["from"], entry["to"], f"{entry['use'].split(';')[0]} [{entry['id']}: {entry['status_for_a_new_test'].split(':')[0]}]"]
        )
    register.setdefault("entered_after_the_register_was_made", []).append(
        {
            "entered_utc": now,
            "what": "the seeds of step 0 of the second 3D experiment, entered when its text was fixed",
            "text": str(text),
            "sha256_of_the_text": digest,
            "commit_of_the_grower": commit,
            "entries": [entry["id"] for entry in added],
            "by": "three_d/seeds/enter_step0.py",
        }
    )
    register_path.write_text(json.dumps(register, indent=1, ensure_ascii=False) + "\n")
    section = [
        "",
        f"## Entered after the register was made: step 0 of the second 3D experiment ({now})",
        "",
        f"The text of step 0 was fixed with the SHA-256 `{digest}`; its grower is the package at commit `{commit}`.",
        "These entries were made on that day, before anything of the step was built or grown. Each says what the text",
        "has the step do with its numbers.",
        "",
        "| entry | kind | numbers | what the step does with them | for a new test |",
        "|---|---|---|---|---|",
    ]
    for entry in added:
        section.append(
            f"| {entry['id']} | {entry['kind']} | {entry['numbers']} | {entry['done'].split('. More exactly')[0]} | {entry['status_for_a_new_test']} |"
        )
    section += [
        "",
        "Of the ranges that the register kept free, the step takes the training eyes 558001 to 558020 (four of them set",
        "aside) and the development eyes 385001 to 385010 (four of them set aside). It touches no number of the range",
        "of the test eyes, no tube field, and not the two numbers that the development range leaves out.",
        "",
    ]
    with open(HERE / "seeds_register.md", "a") as file:
        file.write("\n".join(section))
    print("written:", len(added), "entries;", counts["entries"], "in the register")
    return 0


if __name__ == "__main__":
    sys.exit(main())
