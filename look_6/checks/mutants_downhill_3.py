import os, runpy
ALL = runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "mutants_downhill_2.py"))["MUTANTS"]
AGAIN = ("no turning at the edge", "the edge inward too", "uphill", "far from the edge nothing is held", "more than enough", "upstream straight", "upstream without the smoothing", "reads without the reach", "reads by the number of the edge", "reads by the number of the bed", "the bell is not held")
MUTANTS = [m for m in ALL if m[0] in AGAIN]
