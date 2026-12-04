import sys, numpy as np
import assemble as A, look
seed = int(sys.argv[1]) if len(sys.argv) > 1 else 2001
res = A.make(seed, (0.0, 0.0), 3.0, 0.6)
sheet, _ = look.slabs(res["nodes"], res["segments"], (0, 0), 3.0, 304, scale=2)
sheet.save(f"cache/quick3_{seed}.png")
print(len(res["segments"]), res["meta"]["seconds"])
