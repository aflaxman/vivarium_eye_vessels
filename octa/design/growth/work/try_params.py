"""Build one field with parameter overrides given as a JSON object: python try_params.py SEED CX CY SIDE OUT 'JSON'"""
import json, sys
from make_network import make
seed, cx, cy, side, out = int(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), sys.argv[5]
params = json.loads(sys.argv[6]) if len(sys.argv) > 6 else {}
meta = make(seed, (cx, cy), side, out, sys.argv[7] if len(sys.argv) > 7 else "../cache", verbose=False, params=params)
print(meta["cost"], meta["notes"]["remodelling"]["share_of_primitive_length_removed"])
