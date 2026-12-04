"""Experiment only (not a panel tile): one rendering with another fraction in the Zeiss slab rule.

    python [-I -B] render_variant.py PROTOTYPE FRACTION DESIGN EYE DEVICE SLAB SEED OUT_PREFIX

Used to show what the rule that both prototypes state (0.7) gives on these networks, beside the 0.6 of the panel."""
import importlib
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
prototype, fraction = sys.argv[1], float(sys.argv[2])
sys.argv = [sys.argv[0]] + sys.argv[3:]
import design_layers as dl  # noqa: E402

dl.ZEISS_FRACTION = fraction
dl.SLAB_RULE_TEXT["zeiss"] = f"EXPERIMENT: superficial ILM to {fraction} x (RPE - 110 um); deep from there to RPE - 110 um"
importlib.import_module("render_" + prototype).main()
