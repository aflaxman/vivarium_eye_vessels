"""Several cameras on one eye: python cams_on.py SETTINGS EYE SEED PREFIX '{"name": {changes}}'"""
import json, sys
import chain
s, eye, seed, prefix, changes = json.load(open(sys.argv[1])), sys.argv[2], int(sys.argv[3]), sys.argv[4], json.loads(sys.argv[5])
chain.variants(eye, s, changes, prefix, seed)
