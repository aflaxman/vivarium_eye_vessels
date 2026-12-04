"""(second agent) the same field built by a queue of the first agent and by a job of mine, in fresh processes with different PYTHONHASHSEED: the md5 of the three files"""
import glob, json, os
from pathlib import Path
J = Path(__file__).resolve().parent.parent
pairs = [("rec/mnet/A_e6803_m4.build.json", "rec/build/A_e6803_m4.json"), ("rec/mnet/F_e6803_m4.build.json", "rec/build/F_e6803_m4.json"), ("rec/mnet/G_e6803_m4.build.json", "rec/build/G_e6803_m4.json"),
         ("rec/mnet/A_e7115_m4.build.json", "rec/build/A_e7115_m4.json"), ("rec/mnet/F_e7115_m4.build.json", "rec/build/F_e7115_m4.json"), ("rec/mnet/G_e7115_m4.build.json", "rec/build/G_e7115_m4.json"),
         ("rec/break/A_e6803_f6c.build.json", "rec/build/A_e6803_f6.json"), ("rec/break/G_e6701_f6.build.json", "rec/build/G_e6701_f6.json")]
out = []
for a, b in pairs:
    if (J / a).exists() and (J / b).exists():
        ra, rb = json.load(open(J / a)), json.load(open(J / b))
        out.append(f"{os.path.basename(b)[:-5]} (hash seeds {ra.get('pythonhashseed')} and {rb.get('pythonhashseed')}): " + ("the same md5 of all three files" if ra["md5"] == rb["md5"] else "NOT THE SAME md5: " + json.dumps([ra["md5"], rb["md5"]])))
print("  " + ("; ".join(out) if out else "no such pair yet") + ".")
