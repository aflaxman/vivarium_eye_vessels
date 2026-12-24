import sys, json, time
sys.path[:0] = ["/dev/shm/look2"]
from search32 import *
design = json.load(open("/dev/shm/look2/design31t.json")); x = {n: v[1] for n, v in design["vary"].items()}; t = time.time(); made, pic = built_and_seen(design, x, "105", 5); print("upper only", round(time.time() - t, 1), "s", len(made[1])); Image.fromarray(pic).save("/dev/shm/look2/try32.png")
