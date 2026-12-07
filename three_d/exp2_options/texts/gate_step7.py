"""Print step 7 of the gate (tube fields beside the training eyes) and the timing block. Reads JSON only."""
import json
import sys

with open(sys.argv[1]) as handle:
    gate = json.load(handle)

step = gate["steps"]["7 tube fields beside the training eyes"]
for key, value in step.items():
    if key in ("table",):
        print(key, "->", {k: (v if not isinstance(v, (dict, list)) else type(v).__name__) for k, v in value.items()})
        continue
    print(key, "->", json.dumps(value)[:1500])

print("----- timing")
for key, value in gate["one_training_step_and_one_evaluation_timed"].items():
    print(key, "->", json.dumps(value)[:400])

print("----- step 9, top keys")
nine = gate["steps"]["9 printed for the report"]
for key, value in nine.items():
    if isinstance(value, dict):
        print(key, "->", list(value.keys())[:40])
    else:
        print(key, "->", value)
