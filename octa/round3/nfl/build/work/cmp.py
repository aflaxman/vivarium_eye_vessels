"""Same tissue, piece by piece, by the judge's same_tissue.py (unchanged): cmp.py A B OUT.json [field|saved]; one line."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "judge" / "code"))
import same_tissue as ST

a, b, out = sys.argv[1], sys.argv[2], Path(sys.argv[3])
region = sys.argv[4] if len(sys.argv) > 4 else "saved"
if out.exists():
    r = json.loads(out.read_text())
else:
    r = ST.compare(a, b, region)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(r, indent=1) + "\n")
line = [out.stem, region]
for way in ("a_in_b", "b_in_a"):
    q = r[way]
    beds = {k.split()[0]: (v["pieces"], v["without"], v["another_lumen"]) for k, v in q.get("by_bed (pieces that are not drawn)", {}).items()}
    line.append(f"{way}: pieces {q['pieces']} without {q.get('without_the_same_piece')} lumen {q.get('with_another_lumen')} label {q.get('with_another_kind_bed_or_role')} drawn {q.get('drawn_vessels', {}).get('without')} beds {beds}")
print(" | ".join(line))
