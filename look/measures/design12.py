"""Runs of a design over the camera on kept networks: python design12.py DESIGN.json FOLDER FIRST LAST WORKER WORKERS"""
import gc, json, pickle, sys, time, traceback
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parent / "probe")]
import chain  # noqa: E402
from design_port6 import draw, settings_of  # noqa: E402
from make_tiles import grey  # noqa: E402
from numbers12 import numbers12  # noqa: E402
design = json.loads(Path(sys.argv[1]).read_text()); folder = Path(sys.argv[2]); folder.mkdir(exist_ok=True)
first, last, worker, workers = (int(v) for v in sys.argv[3:7])
reference = grey(str(HERE.parent.parent / "controls_19" / "terheyden.png")); held = {}
for k in range(first, last):
    if k % workers != worker or (folder / f"{k}.json").exists():
        continue
    x, eye, began = draw(design, k), design["eyes"][(k // workers + worker) % len(design["eyes"])], time.time()
    try:
        s = settings_of(design["base"], x)
        if eye not in held:
            held[eye] = pickle.loads((HERE / design["nets"] / f"e{eye}_net.pkl").read_bytes())
        chain.VIA = int(round(s.get("via", 512))); raw = chain.as_print(chain.scanned(held[eye], s, 1000 + k))
        (folder / f"{k}.json").write_text(json.dumps({"eye": eye, "numbers": numbers12(raw, reference), "k": k, "x": x, "seconds": round(time.time() - began, 1)}))
    except Exception:  # noqa: BLE001
        (folder / f"{k}.failed.txt").write_text(traceback.format_exc()[-1500:])
    gc.collect()
