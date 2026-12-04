"""Where the code and the records of the experiments are, and how the harness loads a colleague's module.

Nothing of a colleague is copied or edited: a module is loaded from its own file under its own name
(`colleague("spokes")`), in an order that puts what it imports into `sys.modules` first. Loading by file,
not by `sys.path`, because the folders hold modules of the same name (`tables.py` three times, `eyes.py`,
`same_tissue.py`, `synth.py`, `pictures.py`): with the folders on the path the first one found would win.
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

HARNESS = Path(__file__).resolve().parent
OCTA = HARNESS.parents[2]  # .../scratchpad/octa (judge: this copy lies under octa/macula/judge/harness)
SCRATCH = OCTA.parent
ENGINE = SCRATCH / "wt" / "engine_pin" / "src"
KIT = OCTA / "design" / "kit"
PYTHON = "/opt/vev/bin/python"

MODEL_CODE = OCTA / "continuity" / "model" / "code"  # the instrument of this study: chainm.py, rbc.py, run_models.py, tables_m.py
REAL_CODE = OCTA / "continuity" / "real" / "code"  # the measures: cont_measures.py, tracer.py, spread.py, run_measure.py, run_beads.py, tables.py
JUDGE_INSTRUMENT = OCTA / "design" / "judging_instrument" / "measure_code"  # measures.py (plateau, wide vessels, zone), realdata.py
TWIGS_CODE = OCTA / "twigs" / "code"  # spokes.py, twigs.py, labels.py, treestats.py
VERIFY_CODE = OCTA / "twigs" / "verify" / "code"  # mycount.py, tree_count.py, tree_tables.py
JUDGE_ANATOMY = OCTA / "round2" / "judging" / "anatomy" / "code"  # flow_solve.py, same_tissue.py, netlib.py, wiring.py, r2graph.py

# records that hold the real values (development parts only; ROSE-1: the 30 scans of the training folders, numbers only)
REAL_RECORDS = {
    "angiovue_3mm": OCTA / "continuity" / "real" / "out" / "measured__real__rose1.jsonl",
    "triton_3mm": OCTA / "continuity" / "real" / "out" / "measured__real__triton_3mm.jsonl",
}
REAL_SPOKES = OCTA / "twigs" / "work" / "real_spokes.json"  # spokes.measure on OCTAGON (36), AROMA Good (109), ROSE-1 training (30)
REAL_BOTH_COUNTERS = OCTA / "twigs" / "verify" / "work" / "measured.jsonl"  # both counters on OCTAGON (36), every third AROMA (37), ROSE-1 training (30)
REAL_SET_NAME = {"angiovue_3mm": "ROSE-1, training folders (30 scans, AngioVue 3 mm; numbers only)", "triton_3mm": "OCTAGON (36 healthy eyes, Triton 3 mm)"}

_FILES = {
    # name: (folder, modules that have to be loaded before it)
    "measures": (JUDGE_INSTRUMENT, ()),
    "realdata": (JUDGE_INSTRUMENT, ()),
    "cont_measures": (REAL_CODE, ("measures",)),
    "tracer": (REAL_CODE, ("cont_measures",)),
    "spread": (REAL_CODE, ("cont_measures",)),
    "pictures": (REAL_CODE, ("measures", "realdata")),
    "run_measure": (REAL_CODE, ("cont_measures", "pictures", "tracer")),
    "run_beads": (REAL_CODE, ("cont_measures", "pictures", "run_measure", "spread")),
    "tables": (REAL_CODE, ()),
    "tables_m": (MODEL_CODE, ("tables",)),
    "chainm": (MODEL_CODE, ()),
    "rbc": (MODEL_CODE, ()),
    "spokes": (TWIGS_CODE, ("measures",)),
    "twigs": (TWIGS_CODE, ()),
    "labels": (TWIGS_CODE, ("twigs",)),
    "mycount": (VERIFY_CODE, ()),
    "same_tissue": (JUDGE_ANATOMY, ()),
}


def colleague(name: str):
    """The module `name` of a colleague, loaded from its own file (once)."""
    if name in sys.modules and getattr(sys.modules[name], "__file__", None):
        loaded = Path(sys.modules[name].__file__).resolve()
        wanted = (_FILES[name][0] / f"{name}.py").resolve()
        if loaded != wanted:
            raise ImportError(f"a module called {name} is loaded from {loaded}, not from {wanted}")
        return sys.modules[name]
    folder, before = _FILES[name]
    for other in before:
        colleague(other)
    spec = importlib.util.spec_from_file_location(name, folder / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    try:
        spec.loader.exec_module(module)
    except BaseException:
        sys.modules.pop(name, None)
        raise
    return module
