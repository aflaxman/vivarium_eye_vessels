"""End-to-end test of flow_solve.py on a network with a known answer.

One drawn artery, one drawn vein, two capillaries in parallel between them (0.2 mm and 0.8 mm), one
tissue site whose demand is the blood flow of the "eye". Expected: the artery root receives the
whole demand; the two capillaries share it 4 : 1; the venous root has the pressure of the venous
tree (18 mmHg plus the fall along the drawn vein); the arterial root stands above it by flow over
the conductance of the two capillaries. Run: run1.sh selftest_flow.py
"""

from __future__ import annotations

import json
import pickle
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

import flow_solve as fs

HERE = Path(__file__).resolve().parent


def main() -> None:
    hemo = fs.load_hemo()
    blood_ul_min = 0.6
    q_total = blood_ul_min / 60.0
    with tempfile.TemporaryDirectory(dir=str(HERE.parent / "work")) as tmp:
        tmp = Path(tmp)
        table = pd.DataFrame(
            {
                "x": [-1.0, 0.0, -1.0, 0.0],
                "y": [0.1, 0.1, -0.1, -0.1],
                "z": 0.0,
                "parent": [-1, 0, -1, 2],
                "radius": 0.02,
                "vtype": [1, 1, 2, 2],
                "layer": 0,
                "link": -1,
                "flow": 1.0,
                "site": -1,
            }
        )
        state = {"pts": np.array([[0.0, 0.0]]), "mesh": {"weight": np.array([1.0])}, "anat": {"eye": {"caliber": 1.0}}}
        with open(tmp / "eye77.pkl", "wb") as handle:
            pickle.dump((state, table), handle)
        # the network
        pts = [(-1.0, 0.1), (0.0, 0.1), (-1.0, -0.1), (0.0, -0.1)]
        a, b, role, kind = [0, 2], [1, 3], [0, 0], [1, 2]
        radius = [0.02, 0.02]

        def chain(points: list[tuple[float, float]], start: int, end: int, step: float = 0.01) -> None:
            previous = start
            for p, q in zip(points[:-1], points[1:]):
                n = int(round(np.hypot(q[0] - p[0], q[1] - p[1]) / step))
                for k in range(1, n + 1):
                    last = (q == points[-1]) and k == n
                    if last:
                        node = end
                    else:
                        pts.append((p[0] + (q[0] - p[0]) * k / n, p[1] + (q[1] - p[1]) * k / n))
                        node = len(pts) - 1
                    a.append(previous)
                    b.append(node)
                    role.append(3)
                    kind.append(3)
                    radius.append(0.00325)
                    previous = node

        chain([(0.0, 0.1), (0.0, -0.1)], 1, 3)
        chain([(0.0, 0.1), (0.3, 0.1), (0.3, -0.1), (0.0, -0.1)], 1, 3)
        nodes = pd.DataFrame({"x": [p[0] for p in pts], "y": [p[1] for p in pts], "depth": 0.05})
        nodes.index.name = "node"
        segments = pd.DataFrame({"a": a, "b": b, "radius": radius, "kind": np.array(kind, np.int8), "bed": np.int8(1), "flow": np.nan, "speed": np.nan, "role": np.array(role, np.int8)})
        prefix = tmp / "net"
        nodes.to_parquet(f"{prefix}_nodes.parquet")
        segments.to_parquet(f"{prefix}_segments.parquet")
        meta = {"seed": 77, "field": {"centre": [0.0, 0.0], "side": 3.0, "margin": 0.4}, "traits": {"blood_flow_ul_min": blood_ul_min}, "roles": ["drawn vessel", "a", "b", "capillary"]}
        Path(f"{prefix}.json").write_text(json.dumps(meta))
        done = subprocess.run([sys.executable, str(HERE / "flow_solve.py"), "synthetic", "two", str(prefix), str(tmp / "out.json"), "--eye-cache", str(tmp), "--save-flow", str(tmp / "flow.npz")], capture_output=True, text=True)
        if done.returncode != 0:
            raise SystemExit(done.stderr[-2000:])
        out = json.loads((tmp / "out.json").read_text())
        flow = np.load(tmp / "flow.npz")
        seg, q = flow["segment"], flow["flow"]
        pressure = flow["pressure"]
    assert out["roots"]["arterial"] == 1 and out["roots"]["venous"] == 1, out["roots"]
    inflow = out["demand"]["total_inflow_ul_min"] / 60.0
    assert abs(inflow / q_total - 1) < 0.01, (inflow, q_total)
    # the first capillary is the 20 pieces after the two drawn pieces, the second the next 80
    q1 = np.abs(q[:20]).mean()
    q2 = np.abs(q[20:]).mean()
    assert np.allclose(np.abs(q[:20]), q1, rtol=1e-9) and np.allclose(np.abs(q[20:]), q2, rtol=1e-9), "flow is constant along a vessel"
    assert abs(q1 / q2 - 4.0) < 1e-6 and abs((q1 + q2) / inflow - 1) < 1e-4, (q1, q2, inflow)  # the file rounds the inflow to five digits
    g1 = hemo.conductance(np.array([0.00325]), np.array([0.2]), 0.36)[0] * hemo.MMHG
    g2 = hemo.conductance(np.array([0.00325]), np.array([0.8]), 0.36)[0] * hemo.MMHG
    venous = 18.0 + (q_total / hemo.conductance(np.array([0.02]), np.array([1.0]), 0.42)[0]) / hemo.MMHG
    assert abs(pressure[3] - venous) < 1e-6, (pressure[3], venous)
    expect = venous + (q1 + q2) / (g1 + g2)
    assert abs(pressure[1] - expect) < 1e-6 * expect, (pressure[1], expect)
    speed = q1 / (np.pi * (0.00325 - 0.0009) ** 2)
    print(f"flow test: inflow {60 * inflow:.4f} uL/min of {blood_ul_min}; capillaries share it {q1 / q2:.3f} : 1; venous root {pressure[3]:.3f} mmHg (expected {venous:.3f}); arterial root {pressure[1]:.2f} mmHg (expected {expect:.2f}); red cells in the short capillary {speed:.1f} mm/s")
    print("ok")


if __name__ == "__main__":
    main()
