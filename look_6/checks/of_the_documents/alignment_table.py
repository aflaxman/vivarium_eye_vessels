import ast, re, sys, numpy as np
for f in sys.argv[1:]:
    rows = [ast.literal_eval(l) for l in open(f) if l.startswith("{")]
    print(f, len(rows))
    for run in dict.fromkeys(r["run"] for r in rows):
        x = [r for r in rows if r["run"] == run]
        print("  %-30s" % run, "strands %+.3f" % np.mean([r["strands"] for r in x]), "stretches %+.3f" % np.mean([r["stretches"] for r in x]), " ".join("%+.2f/%+.2f" % (r["strands"], r["stretches"]) for r in x))
