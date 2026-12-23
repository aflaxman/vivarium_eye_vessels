import json
import sys

for line in open(sys.argv[1], encoding="utf-8"):
    d = json.loads(line)
    print({k: (v if not isinstance(v, (dict, list)) and len(str(v)) < 90 else type(v).__name__) for k, v in d.items()})
