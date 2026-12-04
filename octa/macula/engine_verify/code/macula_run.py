"""Measure the node tables of eyes near the macula with code/macula.py.

    pyv.sh code/macula_run.py EYE [EYE ...]   -> work/macula/EYE__{base,best}.json
"""
import json
import sys

import pandas as pd

import macula
from common import WORK

(WORK / "macula").mkdir(exist_ok=True)
for eye in sys.argv[1:]:
    for mode in ("base", "best"):
        nodes = pd.read_pickle(WORK / "nodes" / f"{eye}__{mode}.pkl")
        result = macula.measure(nodes)
        (WORK / "macula" / f"{eye}__{mode}.json").write_text(json.dumps(result))
        print(eye, mode, "across 1.2:", result["across_1.2_all"], "supplying:", result["supplying"], flush=True)
