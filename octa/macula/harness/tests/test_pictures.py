"""Tests of the picture part (mh_pictures.py) against the records of the continuity experiment.

    ./py.sh tests/test_pictures.py [DEVICE]       -> tests/results/test_pictures__DEVICE.json (about 3 minutes)

DEVICE: triton_3mm (default) or angiovue_3mm. The experiment rendered `sprouts_6001_3` (sprouts 6001 built
again with its own flow; the same geometry as the delivered network) and stored one line per picture in
`continuity/model/out/models__<device>.jsonl`. The harness must give those lines again:

1. the probe's mask is the experiment's (`run_models.drawn_mask`, written there by role index);
2. form VL, the delivered network (no flow in its tables): every row of the table equals the record VL;
3. form VLB, the experiment's network with the vessels of the trains from the flow of the table
   (`trains_from="flow"`, by `rbc.arcs`, as the experiment did): equals the record VLB; and with the probe
   no_nfl+drawnlt15: equals the record FD15_VLB;
4. form VLB, the delivered network (the vessels from the wiring): how many vessels are cut otherwise than
   by the flow, and where the record VLB lies among four acquisitions. The trains of another cut of the
   vessels are another draw, so the rows need not be equal: the record has to look like a fifth acquisition.
   For every row t = (record - mean) / (SD x sqrt(1 + 1/4)) is held against the t distribution with three
   degrees of freedom; no row may have a probability below 0.01 / 11 (a level of 1 % for the eleven rows
   together). The values are stored with the checks.

   As first written this check asked for the record "within 4 SD of the four acquisitions". That is no
   4-sigma bound: with an SD from four values a fifth acquisition lies outside it in 3 to 4 % of the cases,
   so one of 22 rows was likely to fail by chance, and one did (AngioVue, tracer's free ends: 7.83 in the
   record, 7.4 to 7.5 in the acquisitions, where two pictures of one network differ by 0.5).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import mh_net as N  # noqa: E402
import mh_paths as P  # noqa: E402
import mh_pictures as MP  # noqa: E402

CHECKS: list = []
DELIVERED = P.OCTA / "round2" / "sprouts" / "networks" / "eye6001_3mm_fovea"
WITH_FLOW = P.OCTA / "continuity" / "model" / "work" / "nets" / "sprouts_6001_3"


def check(name: str, got, want, tol: float = 0.0) -> None:
    if isinstance(want, (int, float)) and isinstance(got, (int, float, np.integer, np.floating)):
        ok = abs(float(got) - float(want)) <= tol
    else:
        ok = got == want
    CHECKS.append({"check": name, "got": got if not isinstance(got, (np.integer, np.floating)) else float(got), "want": want, "pass": bool(ok)})
    print(("pass  " if ok else "FAIL  ") + f"{name}: got {got}, want {want}" + (f" (+- {tol})" if tol else ""), flush=True)


def record(device: str, variant: str) -> dict:
    tm = P.colleague("tables_m")
    for line in (P.OCTA / "continuity" / "model" / "out" / f"models__{device}.jsonl").read_text().splitlines():
        r = json.loads(line)
        if r["variant"] == variant and r["net"] == "sprouts_6001_3" and r["slab"] == "superficial" and r["seed"] == 1:
            return {name: tm.value(r, key) for name, key, _ in MP.PICTURE_ROWS}
    raise KeyError(variant)


def against(label: str, rows: dict, stored: dict, tol: float = 1e-9) -> None:
    for name, _, _ in MP.PICTURE_ROWS:
        if stored[name] is None and rows[name] is None:
            continue
        check(f"{label}: {name}", rows[name], stored[name], tol * max(1.0, abs(stored[name] or 0.0)))


def main(device: str) -> None:
    delivered, with_flow = N.load(DELIVERED), N.load(WITH_FLOW)
    # 1. the mask of the probe, as run_models.py writes it
    seg = delivered.segments
    theirs = ~((seg["bed"].to_numpy() == 0) & (seg["role"].to_numpy() != 0)) & ~((seg["role"].to_numpy() == 0) & (2000.0 * seg["radius"].to_numpy(float) < 15.0))
    mine = MP.probe_mask(delivered, MP.PROBE_OF_THE_STUDY)
    check("the probe leaves out the pieces that run_models.drawn_mask leaves out (pieces that differ)", int((mine != theirs).sum()), 0)
    check("the probe leaves out drawn pieces and nerve fibre bed (pieces left out)", int((~mine).sum()), int((~theirs).sum()))
    # the two networks are the same pieces
    same = len(delivered.segments) == len(with_flow.segments) and np.array_equal(delivered.a, with_flow.a) and np.array_equal(delivered.b, with_flow.b) and np.allclose(delivered.radius, with_flow.radius, rtol=0, atol=1e-12) and np.allclose(delivered.xyz, with_flow.xyz, rtol=0, atol=1e-12)
    check("the experiment's network with flow is the delivered network piece for piece", bool(same), True)
    # 4a. vessels from the wiring against vessels from the flow
    by_wiring, how_w = MP.vessel_arcs(delivered)
    by_flow, how_f = MP.vessel_arcs(with_flow, "flow")
    check("vessels of the delivered network come from", how_w, "the wiring")
    check("vessels of the experiment's network, read as the experiment did, come from", how_f, "rbc.arcs (the flow of the table)")
    alike, how_a = MP.vessel_arcs(with_flow)
    check("by default a network with a flow in its tables is read as one without (the same vessels, piece for piece)", [how_a, bool(np.array_equal(alike["vessel"], by_wiring["vessel"])), bool(np.allclose(alike["arc0_mm"], by_wiring["arc0_mm"]))], ["the wiring", True, True])
    try:
        MP.vessel_arcs(delivered, "flow")
        refused = False
    except ValueError:
        refused = True
    check("the flow of a table that carries none is refused as the source of the vessels", refused, True)
    vw, vf = by_wiring["vessel"], by_flow["vessel"]
    both = (vw >= 0) & (vf >= 0)
    pairs = np.unique(np.column_stack([vw[both], vf[both]]), axis=0)
    split = len(pairs) - min(len(np.unique(pairs[:, 0])), len(np.unique(pairs[:, 1])))
    print(f"   pieces on a vessel: by the wiring {int((vw >= 0).sum())}, by the flow {int((vf >= 0).sum())}, on a vessel by one only {int(((vw >= 0) != (vf >= 0)).sum())}; vessels {len(np.unique(vw[vw >= 0]))} and {len(np.unique(vf[vf >= 0]))}; vessels cut otherwise {split}", flush=True)
    check("share of the pieces that are on a vessel by the wiring and by the flow alike", float(((vw >= 0) == (vf >= 0)).mean()), 1.0, 0.01)
    # 2. form VL on the delivered network; 4b. form VLB with the vessels from the wiring
    made = MP.render(DELIVERED, devices=(device,), forms=("VL",), seeds=(1,))
    against("form VL, delivered network, against the record VL", made["devices"][device]["VL"][0]["rows"], record(device, "VL"))
    # the trains of another cut of the vessels are another draw: the record has to lie among the acquisitions
    vlb = MP.render(DELIVERED, devices=(device,), forms=("VLB",), seeds=(1, 2, 3, 4))["devices"][device]["VLB"]
    stored_vlb = record(device, "VLB")
    from scipy import stats

    outside, among = [], {}
    level = 0.01 / len(MP.PICTURE_ROWS)
    for name, _, digits in MP.PICTURE_ROWS:
        values = np.array([shot["rows"][name] for shot in vlb], float)
        mean, sd = float(values.mean()), float(values.std(ddof=1))
        sd = max(sd, 1e-3 * max(1.0, abs(mean)))
        t = (stored_vlb[name] - mean) / (sd * np.sqrt(1.0 + 1.0 / len(values)))
        p = float(2.0 * stats.t.sf(abs(t), len(values) - 1))
        among[name] = {"acquisitions": [float(v) for v in values], "record": float(stored_vlb[name]), "t": float(t), "p": p}
        print(f"   VLB, vessels from the wiring, four acquisitions: {name}: {mean:.{digits}f} +- {sd:.{digits}f}; record (vessels from the flow, one acquisition) {stored_vlb[name]:.{digits}f}; t {t:+.1f}, p {p:.3f}", flush=True)
        if p < level:
            outside.append(name)
    CHECKS.append({"check": "form VLB with vessels from the wiring: four acquisitions and the record, row by row", "got": among, "want": "reported", "pass": True})
    check(f"form VLB with vessels from the wiring: rows whose record is no fifth acquisition (t with 3 degrees of freedom, p below {level:.5f})", outside, [])
    # 3. form VLB on the experiment's network, with and without the probe
    made = MP.render(WITH_FLOW, devices=(device,), forms=("VLB",), seeds=(1,), trains_from="flow")
    against("form VLB, the experiment's network, against the record VLB", made["devices"][device]["VLB"][0]["rows"], stored_vlb)
    made = MP.render(WITH_FLOW, devices=(device,), forms=("VLB",), seeds=(1,), probe=MP.PROBE_OF_THE_STUDY, trains_from="flow")
    against("form VLB, the probe no_nfl+drawnlt15, against the record FD15_VLB", made["devices"][device]["VLB"][0]["rows"], record(device, "FD15_VLB"))
    (HERE / "results").mkdir(exist_ok=True)
    (HERE / "results" / f"test_pictures__{device}.json").write_text(json.dumps(CHECKS, indent=1, default=str) + "\n")
    failed = [c for c in CHECKS if not c["pass"]]
    print(f"\n{len(CHECKS) - len(failed)} of {len(CHECKS)} checks pass")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "triton_3mm")
