"""Hold every source of both readers' lists against its file: the quoted words on the quoted line,
or (line 0) the named file or folder exists.  Reads only; prints counts and the failures."""
import json
import os
import re
import sys

S = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/"
SEEDS = S + "three_d/seeds/"
CLOSED = [
    S + "octa/round3", S + "octa/eval", S + "octa/data", S + "three_d/exp1_kept", S + "three_d/depth_forms",
    S + "three_d/exp1/harness/cache", S + "three_d/exp1/harness/cache_few", S + "three_d/exp1/harness/runs_trial",
    S + "three_d/exp1/harness/kept_for_the_record", S + "three_d/exp1/harness/rules_trial.log",
]


def closed(path: str) -> bool:
    if any(path == c or path.startswith(c + "/") for c in CLOSED):
        return True
    parts = path.split("/")
    return "answers_own" in parts or "test_answers_own" in parts


def squeeze(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


cache: dict[str, list[str]] = {}


def lines_of(path: str) -> list[str]:
    if path not in cache:
        with open(path, encoding="utf-8", errors="replace") as handle:
            cache[path] = handle.read().split("\n")
    return cache[path]


def check(source: dict) -> str:
    path, line, words = source["path"], source.get("line", 0), source.get("words", "")
    if closed(path):
        return "CLOSED"
    if not line:
        return "ok-exists" if os.path.exists(path) else "MISSING"
    if not os.path.isfile(path):
        return "MISSING"
    if os.path.getsize(path) > 5_000_000:
        return "TOO-LARGE"
    rows = lines_of(path)
    if line > len(rows):
        return "NO-SUCH-LINE"
    if squeeze(words) in squeeze(rows[line - 1]):
        return "ok-line"
    near = " ".join(rows[max(0, line - 2): line + 1])
    if squeeze(words) in squeeze(near):
        return "ok-near"
    return "WORDS-NOT-ON-LINE"


if __name__ == "__main__":
    total: dict[str, int] = {}
    for name, tag in (("by_texts.json", "T"), ("by_code.json", "C")):
        entries = json.load(open(SEEDS + name))["entries"]
        for i, entry in enumerate(entries):
            for j, source in enumerate(entry["sources"]):
                verdict = check(source)
                total[verdict] = total.get(verdict, 0) + 1
                if not verdict.startswith("ok-line") and not verdict.startswith("ok-exists"):
                    print(f"{tag}{i:03d}.{j} {verdict}: {source['path'].replace(S, '$S/')}:{source.get('line')} | {source.get('words')!r}")
    print(total)
