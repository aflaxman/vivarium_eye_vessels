"""The switch `course_rule` tested on the module in place (render/octa_render.py).

    python -I -B test_course_rule.py    -> out/test_course_rule.json

`test_v2.py` loads the module from update/, where the path to the interpreter of the thin-twigs experiment
(octa/twigs/run.sh, three folders above the module) does not resolve, and it then skips its two checks of
the course rule without a word. Found at 21:26 UTC on 3 December; these are the two checks, run against the
module where it is delivered, and a picture of the moved network to see that it renders.
"""
import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
RENDER = HERE.parent
OCTA = HERE.parents[3]
sys.path.insert(0, str(RENDER))
import octa_render as R  # noqa: E402

results = []


def check(name: str, ok: bool, detail: str = "") -> None:
    results.append({"check": name, "ok": bool(ok), "detail": detail})
    print(f"{'ok    ' if ok else 'FAILED'} {name}" + (f": {detail}" if detail else ""), flush=True)


assert Path(R.__file__).resolve().parent == RENDER and R.TWIGS_RUN.exists(), R.TWIGS_RUN
prefix = OCTA / "round2/lobules/networks/6001_fovea3mm"
net = R.load_network(prefix)
start = time.time()
moved = R.apply_switches(net, course_rule="T6@20")
dx = np.hypot(moved.nodes["x"].to_numpy() - net.nodes["x"].to_numpy(), moved.nodes["y"].to_numpy() - net.nodes["y"].to_numpy())
check("course rule T6@20 on lobules 6001: the rows of both tables stay, nodes of drawn pieces move by micrometres, the copy can still take the other switches' roles",
      len(moved.segments) == len(net.segments) and len(moved.nodes) == len(net.nodes) and moved.switches["course_rule"] == "T6@20" and 0 < float(dx.max()) < 0.06 and int((dx > 0).sum()) > 100 and int(R.drawn_pieces(moved).sum()) == int(R.drawn_pieces(net).sum()),
      f"{int((dx > 0).sum())} nodes moved, at most {1000 * dx.max():.1f} um, rms {1000 * np.sqrt((dx[dx > 0] ** 2).mean()):.1f} um; {time.time() - start:.0f} s")  # fmt: skip
both = R.apply_switches(net, drawn_cut_um=20, course_rule="T6@20")
check("course rule with a cut: the rule is applied first, then the cut", both.switches["drawn"] == "drawnlt20+T6@20" and len(both.segments) < len(net.segments), f"{both.switches['drawn']}; {len(net.segments) - len(both.segments)} pieces left out")
try:
    R.apply_switches(net, course_rule="T3")
    refused = False
except ValueError:
    refused = True
check("course rule: another rule than T6@20 is refused", refused)
scene = R.build_scene(net, "triton_3mm", course_rule="T6@20", label_layers=False)
plain = R.build_scene(net, "triton_3mm", label_layers=False)
a, b = R.render(scene, 1, "vl"), R.render(plain, 1, "vl")
differ = float(np.mean(a.images["superficial"] != b.images["superficial"]))
check("course rule: the moved network renders, its record names the rule, its picture is another than that of the network as delivered",
      a.record["switches"]["course_rule"] == "T6@20" and b.record["switches"]["course_rule"] is None and 0.0 < differ < 0.9, f"{100 * differ:.1f} % of the superficial pixels differ")
(HERE / "out" / "test_course_rule.json").write_text(json.dumps(results, indent=1) + "\n")
print(f"{sum(r['ok'] for r in results)} of {len(results)} checks pass, {time.time() - start:.0f} s")
sys.exit(0 if all(r["ok"] for r in results) else 1)
