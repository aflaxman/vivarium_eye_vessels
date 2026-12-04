"""State of workflow runs from their journals: which agents run, which were cut by a restart, which failed.

Usage: journal_state.py RUN_ID [RUN_ID ...]
A 'started' row that a later 'started' row of the same label follows was cut (a restart); a row 'failed' is an
agent that ended on an error: it is neither a result nor running, and its script goes on with nothing.
"""
import json
import sys

JOURNALS = "/root/.claude/projects/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/subagents/workflows"

for run in sys.argv[1:]:
    labels, kinds, order = {}, {}, []
    try:
        lines = open(f"{JOURNALS}/{run}/journal.jsonl").read().splitlines()
    except OSError as error:
        print(run, "no journal:", error)
        continue
    for line in lines:
        try:
            row = json.loads(line)
        except ValueError:
            continue
        kind = row.get("type")
        key = row.get("agentId") or row.get("key")
        if kind == "started":
            labels[key] = row.get("label")
            kinds[key] = "running"
            order.append(key)
        elif kind in ("result", "failed", "skipped", "error"):
            kinds[key] = kind
    last_of = {labels[key]: key for key in order}
    state: dict[str, list[str]] = {}
    for key in order:
        kind = kinds[key]
        if kind == "running" and last_of[labels[key]] != key:
            kind = "cut"
        state.setdefault(kind, []).append(labels[key])
    done = state.get("result", [])
    print(run, {k: v[-4:] for k, v in state.items() if k != "result"}, "| results:", len(done), done[-3:])
