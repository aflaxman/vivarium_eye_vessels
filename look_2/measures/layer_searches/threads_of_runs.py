"""The threads beside the dark middle (outline.py) of every picture of a search, kept beside the runs: python threads_of_runs.py FOLDER"""
import json, sys
from pathlib import Path
from outline import G, outline
from wander import wander
from voids import voids
if __name__ == "__main__":
    folder = Path(sys.argv[1]); keep = folder / "threads.json"; done = json.loads(keep.read_text()) if keep.exists() else {}
    for p in sorted(folder.glob("*_?.png")):
        if len(done.get(p.stem, [])) != 25 and p.with_suffix(".json").exists():
            try:
                w = wander(G(p)); done[p.stem] = [float(v) for v in [*outline(G(p)), *w['along_px'][:2], *w['across_px'][:3], *voids(G(p))[:8]]]
            except Exception as x:  # noqa: BLE001
                print(p.stem, type(x).__name__, str(x)[:80]); done[p.stem] = [float("nan")] * 25
    keep.write_text(json.dumps(done)); print(len(done), "pictures")
