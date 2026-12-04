"""Table of the run matrix (out/matrix/runs.jsonl): one line per run."""
import json, sys
from pathlib import Path
rows = [json.loads(l) for l in open(sys.argv[1])]
print(f"{'proto':8}{'network':18}{'preset':16}{'lay':7}{'ok':3}{'seg/1000':>9}{'scene':>7}{'render':>8}{'cpu':>7}{'labels':>8}{'cpu':>7}{'peakMB':>8}{'load':>6}  pictures (mean grey; share 0)")
for r in rows:
    if not r["ok"]:
        print(f"{r['prototype']:8}{r['network']:18}{r['preset']:16}{r['layers']:7}NO  {r['error'][:120]}")
        continue
    pics = "; ".join(f"{k[:9]} {v['mean']:.0f} {v['share_0']:.2f}" for k, v in r["pictures"].items())
    scene = r.get("scene_s", 0.0)
    print(f"{r['prototype']:8}{r['network']:18}{r['preset']:16}{r['layers']:7}{'y':3}{r['segments_in_field']/1000:9.0f}{scene:7.1f}{r['render_s']:8.1f}{r['render_cpu_s']:7.1f}{r['labels_s']:8.1f}{r['labels_cpu_s']:7.1f}{r['peak_mb']:8.0f}{r['load_start']:6.1f}  {pics}")
