"""Print the top keys of the gate's result file and the step that decides the word 'anatomy'. Reads JSON only."""
import json
import sys

path = sys.argv[1]
with open(path) as handle:
    gate = json.load(handle)

for key, value in gate.items():
    kind = type(value).__name__
    size = len(value) if hasattr(value, "__len__") else ""
    print(f"{key}: {kind} {size}")

print("----- steps")
steps = gate.get("steps")
if isinstance(steps, list):
    for number, step in enumerate(steps):
        if isinstance(step, dict):
            print(number, {k: (v if not isinstance(v, (dict, list)) else type(v).__name__) for k, v in step.items()})
elif isinstance(steps, dict):
    for name, step in steps.items():
        if isinstance(step, dict):
            print(name, {k: (v if not isinstance(v, (dict, list)) else type(v).__name__) for k, v in step.items()})
        else:
            print(name, step)
