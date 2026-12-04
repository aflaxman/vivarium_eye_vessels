"""One whole run of one eye under one variant in a fresh process (the checker's own code).

    vgrow.py ENGINE SEED VARIANT OUTDIR [--digest-only]

ENGINE is one of the three copies of the package source under verify_counts/eng (pin: commit c632059
from the repository's objects; study: the study's patched copy; bounded: the colleague's copy). The eye
is grown by the engine's own public functions (plexus.run, geometry.vessel_nodes), nothing is copied or
closed by hand. Written: OUTDIR/ENGINE_SEED_VARIANT.json (a digest of every leaf of the growth state and
of the node table, what the run reports, times) and, without --digest-only, OUTDIR/ENGINE_SEED_VARIANT.npz
(the trees of the state and the node table, for the measurements).
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
ENGINES = {name: HERE / "eng" / name / "src" for name in ("pin", "study", "bounded")}

# the variants as the task and the answer state them (held against the colleague's json files by
# check_variants.py); NT and DUR are two of the study's own variants, for the test "option off"
STAGE = dict(fine_gain=1.5, refine_rounds=40, refine_template=-1.0, refine_touch=0.0, refine_hold=1)
VARIANTS = {
    "U": {},
    "S": dict(STAGE),
    "S0": dict(STAGE, refine_template=0.0),
    "Bm": dict(STAGE, refine_bound=2),
    "B0": dict(STAGE, refine_template=0.0, refine_bound=2),
    "Bs": dict(STAGE, refine_bound=2, refine_slack=0.3),
    "NT": dict(fine_gain=1.5, refine_rounds=40, refine_template=-1.0, refine_touch=0.0),
    "DUR": dict(fine_gain=1.5, fine_during=1, template_thin=-1.0),
    # the bound switched on without a stage to bound: must be the unchanged eye
    "B_NOSTAGE": dict(refine_bound=2, refine_slack=0.3),
    # probes of the bound (the checker's; never part of the colleague's judging): other settings of the stage
    # under which the bound must still hold if it is a property of the rule and not of the studied numbers
    "P_nohold": dict(STAGE, refine_hold=0, refine_bound=2),
    "P_touch": dict(STAGE, refine_touch=1.0, refine_bound=2),
    "P_stress": dict(STAGE, fine_gain=6.0, refine_rounds=120, refine_bound=2),
    "P_b1": dict(STAGE, refine_bound=1),
    "P_b1_slack": dict(STAGE, refine_bound=1, refine_slack=0.3),
    "P_slack1": dict(STAGE, refine_bound=2, refine_slack=1.0),
    "P_slack05_t0": dict(STAGE, refine_template=0.0, refine_bound=2, refine_slack=0.05),
    "P_below1": dict(STAGE, refine_bound=2, refine_below=1.0),
    "P_below03": dict(STAGE, refine_bound=2, refine_below=0.3),
    # is the eye of B* (and of B-) a property of the rule or of the round at which the stage is stopped?
    "P_Bs_r80": dict(STAGE, refine_bound=2, refine_slack=0.3, refine_rounds=80),
    "P_Bs_r120": dict(STAGE, refine_bound=2, refine_slack=0.3, refine_rounds=120),
    "P_Bm_r120": dict(STAGE, refine_bound=2, refine_rounds=120),
}


def _h(*parts: bytes | str) -> str:
    m = hashlib.sha256()
    for part in parts:
        m.update(part if isinstance(part, bytes) else part.encode())
        m.update(b"\x00")
    return m.hexdigest()[:24]


def leaves(obj, path: str, out: dict[str, str]) -> None:
    """Every leaf of a nested object as path -> hash; the type of a leaf is part of its hash."""
    import numpy as np
    import pandas as pd

    if isinstance(obj, dict):
        out[path + "/#keys"] = _h(repr(sorted(repr(k) for k in obj)))
        for key in obj:
            leaves(obj[key], f"{path}/{key!r}", out)
    elif isinstance(obj, (list, tuple)):
        out[path + "/#len"] = _h(type(obj).__name__, str(len(obj)))
        for i, item in enumerate(obj):
            leaves(item, f"{path}[{i}]", out)
    elif isinstance(obj, pd.DataFrame):
        out[path + "/#columns"] = _h(repr(list(obj.columns)))
        leaves(obj.index.to_numpy(), path + "/#index", out)
        for column in obj.columns:
            leaves(obj[column].to_numpy(), f"{path}/col:{column}", out)
        leaves(dict(obj.attrs), path + "/#attrs", out)
    elif isinstance(obj, np.ndarray):
        if obj.dtype == object:
            leaves(obj.tolist(), path + "<objarray>", out)
        else:
            out[path] = _h("ndarray", obj.dtype.str, repr(obj.shape), np.ascontiguousarray(obj).tobytes())
    elif isinstance(obj, np.random.Generator):
        leaves(obj.bit_generator.state, path + "<Generator>", out)
    elif isinstance(obj, (bool, np.bool_)):
        out[path] = _h("bool", str(bool(obj)))
    elif isinstance(obj, (int, np.integer)):
        out[path] = _h("int", type(obj).__name__, str(int(obj)))
    elif isinstance(obj, (float, np.floating)):
        out[path] = _h("float", type(obj).__name__, float(obj).hex())
    elif isinstance(obj, str):
        out[path] = _h("str", obj)
    elif obj is None:
        out[path] = _h("None")
    elif hasattr(obj, "__dict__"):
        leaves(vars(obj), f"{path}<{type(obj).__name__}>", out)
    else:
        raise TypeError(f"no digest for {type(obj)} at {path}")


def plain(obj):
    import numpy as np

    if isinstance(obj, dict):
        return {str(k): plain(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [plain(v) for v in obj]
    if isinstance(obj, np.ndarray):
        return obj.tolist()
    if isinstance(obj, (np.bool_,)):
        return bool(obj)
    if isinstance(obj, np.integer):
        return int(obj)
    if isinstance(obj, np.floating):
        return float(obj)
    return obj


def main() -> None:
    engine, seed, variant, outdir = sys.argv[1], int(sys.argv[2]), sys.argv[3], Path(sys.argv[4])
    digest_only = "--digest-only" in sys.argv[5:]
    sys.path.insert(0, str(ENGINES[engine]))
    import numpy as np

    import vivarium_eye_vessels
    from vivarium_eye_vessels.retina import ARTERY, VEIN, geometry, plexus

    assert str(Path(vivarium_eye_vessels.__file__).resolve()).startswith(str(ENGINES[engine])), vivarium_eye_vessels.__file__
    assert "vivarium" not in sys.modules, "Vivarium was imported: numpy would raise for the whole process"
    params = dict(VARIANTS[variant])
    t0 = time.process_time()
    state = plexus.run(seed, params)
    t1 = time.process_time()
    nodes = geometry.vessel_nodes(state)
    t2 = time.process_time()
    digest: dict[str, str] = {}
    leaves(state, "state", digest)
    leaves(nodes, "nodes", digest)
    trees = state["trees"]
    report = dict(
        engine=engine,
        package_file=str(vivarium_eye_vessels.__file__),
        plexus_sha256=hashlib.sha256(Path(plexus.__file__).read_bytes()).hexdigest(),
        seed=seed,
        variant=variant,
        params=params,
        n_params=len(plexus.PARAMS),
        hash_seed=os.environ.get("PYTHONHASHSEED"),
        n_sites=int(len(state["pts"])),
        n_rows=int(len(nodes)),
        step=int(state["step"]),
        time_days=float(state["time_days"]),
        shared_edges_left=int(state["shared_edges_left"]),
        refine_moved=plain(state.get("refine_moved")),
        refine_taken_back=plain(state.get("refine_taken_back")),
        refine_new_vessels_in_shared_edges=plain(state.get("refine_new_vessels_in_shared_edges")),
        cpu_growth_s=t1 - t0,
        cpu_geometry_s=t2 - t1,
        numpy=np.__version__,
        anat=plain(nodes.attrs.get("anat")),
        stats=plain(nodes.attrs.get("stats")),
        node_attrs=sorted(nodes.attrs),
        state_keys=sorted(state),
        digest=digest,
    )
    if "--their-digest" in sys.argv[5:]:
        # the colleague's own digest (a copy of build/code/common.py, unchanged) of MY whole run, to hold it
        # leaf for leaf against the digests the colleague kept of the judging eyes (build/work/digests)
        sys.path.insert(1, str(HERE / "work" / "theirs_code"))
        import common as their_common

        report["their_digest_state"] = their_common.digest(state)
        report["their_digest_nodes"] = their_common.digest(nodes)
    outdir.mkdir(parents=True, exist_ok=True)
    stem = f"{engine}_{seed}_{variant}"
    (outdir / f"{stem}.json").write_text(json.dumps(report))
    if not digest_only:
        mesh = state["mesh"]
        arrays = dict(
            pts=state["pts"],
            weight=mesh["weight"],
            nbr=mesh["nbr"],
            node_index=nodes.index.to_numpy(),
            **{f"n_{c}": nodes[c].to_numpy() for c in nodes.columns},
        )
        for kind, name in ((ARTERY, "a"), (VEIN, "v")):
            tree = trees[kind]
            arrays.update(
                {
                    f"{name}_par": tree.par,
                    f"{name}_pk": tree.pk,
                    f"{name}_flow": tree.flow,
                    f"{name}_attached": tree.attached,
                    f"{name}_fixed": tree.fixed,
                    f"{name}_pressure": tree.pressure,
                    f"{name}_root": np.array(tree.root),
                }
            )
        np.savez_compressed(outdir / f"{stem}.npz", **arrays)
    print(f"{stem}: sites {report['n_sites']} rows {report['n_rows']} step {report['step']} "
          f"shared {report['shared_edges_left']} growth {t1 - t0:.1f}s geometry {t2 - t1:.1f}s leaves {len(digest)}")


if __name__ == "__main__":
    main()
