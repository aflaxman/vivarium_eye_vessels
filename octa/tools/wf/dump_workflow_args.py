"""Dump the arguments of the last Workflow launches from the session transcript.

After a restart of the session the journals of the workflows say which stages finished, but
not with which arguments a run was launched; a resume needs the same arguments. Usage:
    python dump_workflow_args.py [N_LAST]
Writes one JSON file per launch into args/ beside this file and prints a table.
"""
import json
import os
import re
import sys

TRANSCRIPT = "/root/.claude/projects/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b.jsonl"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "args")
n_last = int(sys.argv[1]) if len(sys.argv) > 1 else 12
os.makedirs(OUT, exist_ok=True)
calls = []
with open(TRANSCRIPT, "rb") as handle:
    for line in handle:
        if b'"Workflow"' not in line:
            continue
        try:
            record = json.loads(line)
        except Exception:
            continue
        content = (record.get("message") or {}).get("content")
        if not isinstance(content, list):
            continue
        for part in content:
            if isinstance(part, dict) and part.get("type") == "tool_use" and part.get("name") == "Workflow":
                calls.append((record.get("timestamp"), part.get("input")))
for stamp, given in calls[-n_last:]:
    script = given.get("script") or ""
    found = re.search(r"name:\s*'([^']+)'", script)
    name = found.group(1) if found else os.path.basename(given.get("scriptPath") or "x").replace(".js", "")
    resume = given.get("resumeFromRunId")
    path = os.path.join(OUT, f"call_{stamp.replace(':', '').replace('-', '')[:15]}_{name}.json")
    with open(path, "w") as handle:
        json.dump({"timestamp": stamp, "scriptPath": given.get("scriptPath"), "resumeFromRunId": resume, "args": given.get("args")}, handle)
    print(stamp, name, "resume" if resume else "fresh", resume or "", os.path.basename(path))
