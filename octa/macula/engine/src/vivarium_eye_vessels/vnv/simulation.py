"""Headless construction and execution of the retinal vasculature model.

A model specification is built as an :class:`~vivarium.InteractiveContext` without its
viewer, which is of no use to batch V&V runs. :func:`build_vasculature_simulation`
builds one (``DEFAULT_SPEC`` unless told otherwise), :func:`run_development` steps it
until the network is complete, and :func:`get_vasculature` and :func:`get_vessel_nodes`
reach the model (:mod:`vivarium_eye_vessels.components.vasculature`) and its vessels.
:func:`grow_eye` does all of it for one seed, and :func:`seed_list` reads the seeds that
a command was given.
"""

import copy
import importlib
import re
from pathlib import Path

import pandas as pd
import yaml
from vivarium import InteractiveContext

from vivarium_eye_vessels.components.vasculature import RetinalVasculature

SPECIFICATION_DIRECTORY = Path(__file__).resolve().parents[1] / "model_specifications"
DEFAULT_SPEC = SPECIFICATION_DIRECTORY / "model_spec.yaml"

# Components of modules with one of these words in their name are left out
SKIPPED_MODULES = ("visualizer",)
# What a batch run lays over a specification: it wants the finished eye only, so the
# vessel geometry is not computed on the way.
FINISHED_EYE_ONLY = {"retinal_vasculature": {"geometry_interval": 0}}


def build_vasculature_simulation(
    spec_path: str | Path = DEFAULT_SPEC,
    seed: int | None = None,
    overrides: dict | None = None,
    logging_verbosity: int = 0,
) -> InteractiveContext:
    """Build the retinal vasculature model headless.

    ``seed`` replaces the spec's random seed and ``overrides``, a nested
    dict such as ``{"retinal_vasculature": {"plexus": {"h": 0.4}}}``, is laid
    over its configuration. The state table is empty until the first step;
    :func:`get_vasculature` reaches the model at any time.
    """
    with open(spec_path) as f:
        spec = yaml.safe_load(f)
    if seed is not None:
        spec = with_seed(spec, seed)
    if overrides:
        spec["configuration"] = _overlaid(spec.get("configuration", {}), overrides)
    return _build_headless(spec, logging_verbosity)


def grow_eye(spec_path: str | Path = DEFAULT_SPEC, seed: int | None = None) -> pd.DataFrame:
    """The node table of one eye of a model specification, grown to completion.

    The vessel geometry is computed before the first step and for the finished eye
    only, whatever the specification says of ``geometry_interval``: calibers and
    courses on the way cost a fifth of the time and do not change the eye.
    """
    sim = build_vasculature_simulation(spec_path, seed=seed, overrides=FINISHED_EYE_ONLY)
    run_development(sim)
    return get_vessel_nodes(sim)


def seed_list(text: str) -> list[int]:
    """The seeds of a comma-separated list such as "101, 102,103": whole numbers from
    0 up, blanks skipped."""
    seeds = []
    for entry in text.split(","):
        entry = entry.strip()
        if not entry:
            continue
        if not entry.isdigit():
            raise ValueError(
                f"A seed is a whole number from 0 up, got {entry!r} in {text!r}."
            )
        seeds.append(int(entry))
    return seeds


def with_seed(spec: dict, seed: int) -> dict:
    """A deep copy of ``spec`` with ``seed`` as its random seed, whether it names one
    or leaves the seed to Vivarium's default."""
    candidate = copy.deepcopy(spec)
    candidate["configuration"] = _overlaid(
        candidate.get("configuration", {}), {"randomness": {"random_seed": seed}}
    )
    return candidate


def _overlaid(base: dict, overrides: dict) -> dict:
    """``base`` with ``overrides`` laid over it, nested sections merged key by key."""
    merged = dict(base)
    for key, value in overrides.items():
        if isinstance(value, dict) and isinstance(merged.get(key), dict):
            merged[key] = _overlaid(merged[key], value)
        else:
            merged[key] = copy.deepcopy(value)
    return merged


def _build_headless(spec: dict, logging_verbosity: int) -> InteractiveContext:
    components = []
    left_out = []
    for package, entries in spec.get("components", {}).items():
        for entry in entries:
            entry = entry.strip()
            if not entry.endswith("()"):
                raise NotImplementedError(
                    f"Only no-argument component constructors are supported, got: {entry}"
                )
            module_name, class_name = entry[:-2].rsplit(".", 1)
            if any(word in module_name.split(".")[0] for word in SKIPPED_MODULES):
                left_out.append(_component_name(class_name))
                continue
            module = importlib.import_module(f"{package}.{module_name}")
            components.append(getattr(module, class_name)())

    # the settings of a component that is left out would be reported as unused
    configuration = {
        section: settings
        for section, settings in spec.get("configuration", {}).items()
        if section not in left_out
    }
    return InteractiveContext(
        components=components,
        configuration=configuration,
        logging_verbosity=logging_verbosity,
    )


def _component_name(class_name: str) -> str:
    """The name Vivarium gives a component without arguments: its class name in snake
    case, which by convention is also the name of its configuration section."""
    name = re.sub("(.)([A-Z][a-z]+)", r"\1_\2", class_name)
    return re.sub("([a-z0-9])([A-Z])", r"\1_\2", name).lower()


def get_vasculature(sim: InteractiveContext) -> RetinalVasculature:
    """The component that grows the vessels and owns their state."""
    for component in sim.list_components().values():
        if isinstance(component, RetinalVasculature):
            return component
    raise ValueError("The simulation has no RetinalVasculature component.")


def run_development(sim: InteractiveContext, max_steps: int | None = None) -> int:
    """Step the simulation until development is complete; returns the steps taken.

    With ``max_steps`` it stops after that many steps at the latest, complete or not.
    """
    vasculature = get_vasculature(sim)
    steps = 0
    while not vasculature.development_complete and (max_steps is None or steps < max_steps):
        sim.step()
        steps += 1
    return steps


def get_vessel_nodes(sim: InteractiveContext) -> pd.DataFrame:
    """The node table (mm) of the vessels as they are now: one row per vessel node
    with x, y, z, parent, radius, vtype, layer, link, flow and site."""
    return get_vasculature(sim).vessel_nodes()
