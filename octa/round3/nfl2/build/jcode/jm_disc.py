import sys, grow
for s in sys.argv[1:]:
    state, _ = grow.grown(int(s)); a = state["anat"]
    print(s, round(float(a["disc"][0]), 3), round(float(a["disc"][1]), 3), "radius", round(float(a["disc_radius"]), 3), "faz radius", round(float(a["faz"]["radius"]), 3))
