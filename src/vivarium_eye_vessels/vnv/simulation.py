"""Headless construction and execution of model specifications.

This module builds an :class:`~vivarium.InteractiveContext` from a model
specification YAML while skipping visualization components, which are unhelpful
for batch V&V runs.

Two models ship with the package. ``DEFAULT_SPEC`` is the retinal vasculature
model (:mod:`vivarium_eye_vessels.components.vasculature`); its helpers are
:func:`build_vasculature_simulation`, :func:`run_development`,
:func:`get_vasculature` and :func:`get_vessel_nodes`. ``LEGACY_SPEC`` is the
force-steered particle model; the particle-table helpers (``get_geometry``,
``get_network``, ``tree_edges``) belong to it.
"""

import copy
import importlib
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

import pandas as pd
import yaml
from vivarium import InteractiveContext

from vivarium_eye_vessels.components.vasculature import RetinalVasculature

SPECIFICATION_DIRECTORY = Path(__file__).resolve().parents[1] / "model_specifications"
DEFAULT_SPEC = SPECIFICATION_DIRECTORY / "model_spec.yaml"
LEGACY_SPEC = SPECIFICATION_DIRECTORY / "legacy_model_spec.yaml"

# Components of modules with one of these words in their name are left out
SKIPPED_MODULES = ("visualizer",)

TREE_ATTRIBUTES = [
    "x",
    "y",
    "z",
    "vx",
    "vy",
    "vz",
    "frozen",
    "path_id",
    "parent_id",
    "depth",
    "radius",
    "vessel_type",
    "anastomosis_id",
    "layer_id",
]


def build_headless_simulation(spec_path: str | Path) -> InteractiveContext:
    """Build an InteractiveContext from a model spec, skipping the visualizer."""
    with open(spec_path) as f:
        spec = yaml.safe_load(f)
    return _build_headless(spec)


def _build_headless(spec: dict, logging_verbosity: int = 1) -> InteractiveContext:
    components = []
    for package, entries in spec.get("components", {}).items():
        for entry in entries:
            entry = entry.strip()
            if not entry.endswith("()"):
                raise NotImplementedError(
                    f"Only no-argument component constructors are supported, got: {entry}"
                )
            module_name, class_name = entry[:-2].rsplit(".", 1)
            if any(word in module_name.split(".")[0] for word in SKIPPED_MODULES):
                continue
            module = importlib.import_module(f"{package}.{module_name}")
            components.append(getattr(module, class_name)())

    configuration = spec.get("configuration", {})
    return InteractiveContext(
        components=components,
        configuration=configuration,
        logging_verbosity=logging_verbosity,
    )


def with_seed(spec: dict, seed: int) -> dict:
    """A deep copy of ``spec`` with its random seed replaced."""
    candidate = copy.deepcopy(spec)
    candidate["configuration"]["randomness"]["random_seed"] = seed
    return candidate


def build_from_spec(spec: dict, spec_path: str | Path) -> InteractiveContext:
    """Write ``spec`` to ``spec_path`` (a record of the run) and build it headless."""
    with open(spec_path, "w") as f:
        yaml.safe_dump(spec, f)
    return build_headless_simulation(spec_path)


def get_ellipsoid_bounds(sim: InteractiveContext) -> tuple[float, float]:
    """Get the (a, b) semi-axes of the containment ellipsoid, if configured."""
    a, b, _ = get_ellipsoid_semi_axes(sim)
    return a, b


def get_ellipsoid_semi_axes(sim: InteractiveContext) -> tuple[float, float, float]:
    """Get the (a, b, c) semi-axes of the containment ellipsoid, if configured."""
    try:
        config = sim.configuration.ellipsoid_containment
        return float(config.a), float(config.b), float(config.c)
    except AttributeError:
        return 2.0, 2.0, 2.0


def get_perfusion_params(sim: InteractiveContext) -> tuple[float, float]:
    """The (site_spacing, perfusion_radius) the PerfusionDemand component runs with.

    The perfused-fraction metric mirrors that component's site lattice, so
    it must read the same numbers the model does rather than assume them.
    """
    try:
        config = sim.configuration.perfusion_demand
        return float(config.site_spacing), float(config.perfusion_radius)
    except AttributeError:
        return 0.1, 0.15


def get_disc_center(sim: InteractiveContext) -> tuple[float, float]:
    """The (x, y) of the optic disc: the center of the root circle."""
    try:
        center = sim.configuration.particles.initial_circle.center
        return float(center[0]), float(center[1])
    except (AttributeError, IndexError, TypeError):
        return 0.0, 0.0


def get_fovea_center(sim: InteractiveContext) -> tuple[float, float]:
    """The (x, y) of the fovea: the axis of the foveal exclusion cylinder."""
    try:
        center = sim.configuration.cylinder_exclusion.center
        return float(center[0]), float(center[1])
    except (AttributeError, IndexError, TypeError):
        return 0.0, 0.0


@dataclass(frozen=True)
class Geometry:
    """The spatial facts of a model the V&V metrics have to agree with.

    Read from the built simulation (:func:`get_geometry`) rather than
    assumed, so a spec change moves the metrics with it.
    """

    semi_axes: tuple[float, float, float]  # containment ellipsoid (a, b, c)
    perfusion: tuple[float, float]  # PerfusionDemand (site_spacing, perfusion_radius)
    disc_center: tuple[float, float]  # optic disc (x, y): the root circle's center
    fovea_center: tuple[float, float] = (0.0, 0.0)  # the foveal exclusion's axis (x, y)

    @property
    def bounds(self) -> tuple[float, float]:
        """The (a, b) semi-axes the x-y raster spans."""
        return self.semi_axes[0], self.semi_axes[1]


def get_geometry(sim: InteractiveContext) -> Geometry:
    return Geometry(
        semi_axes=get_ellipsoid_semi_axes(sim),
        perfusion=get_perfusion_params(sim),
        disc_center=get_disc_center(sim),
        fovea_center=get_fovea_center(sim),
    )


def get_network(sim: InteractiveContext) -> pd.DataFrame:
    """Get the particle table attributes needed for network analysis."""
    return sim.get_population(TREE_ATTRIBUTES)


def tree_edges(pop: pd.DataFrame) -> pd.DataFrame:
    """Get vessel segments as a frame of parent/child coordinate pairs.

    Segments connect each particle with a valid parent to that parent's
    position; particles whose parent has left the table are skipped.
    Anastomoses (tips fused onto the other tree) contribute one extra
    segment each, from the tip to its ``anastomosis_id`` target, flagged
    in the ``anastomosis`` column.
    """

    def edge_frame(
        children: pd.DataFrame, other_ids: pd.Series, anastomosis: bool
    ) -> pd.DataFrame:
        others = pop.loc[other_ids]
        return pd.DataFrame(
            {
                "x0": others.x.values,
                "y0": others.y.values,
                "z0": others.z.values,
                "x1": children.x.values,
                "y1": children.y.values,
                "z1": children.z.values,
                "child": children.index.values,
                "parent": other_ids.values,
                # A segment ending at a growth tip is not yet a vessel: the
                # V&V rasters draw frozen children only
                "frozen": children.frozen.values,
                "radius": children.radius.values,
                "vessel_type": children.vessel_type.values,
                "layer_id": children.layer_id.values,
                "anastomosis": anastomosis,
            }
        )

    children = pop[pop.parent_id >= 0]
    children = children[children.parent_id.isin(pop.index)]
    frames = [edge_frame(children, children.parent_id, anastomosis=False)]

    if "anastomosis_id" in pop.columns:
        joined = pop[pop.anastomosis_id >= 0]
        joined = joined[joined.anastomosis_id.isin(pop.index)]
        if not joined.empty:
            frames.append(edge_frame(joined, joined.anastomosis_id, anastomosis=True))

    return pd.concat(frames, ignore_index=True) if len(frames) > 1 else frames[0]


def run_steps(
    sim: InteractiveContext,
    n_steps: int,
    callback: Callable[[int], None] | None = None,
    every: int = 1,
) -> None:
    """Step the simulation, optionally invoking a callback every ``every`` steps."""
    for step in range(n_steps):
        sim.step()
        if callback is not None and (step + 1) % every == 0:
            callback(step + 1)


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


def _overlaid(base: dict, overrides: dict) -> dict:
    """``base`` with ``overrides`` laid over it, nested sections merged key by key."""
    merged = dict(base)
    for key, value in overrides.items():
        if isinstance(value, dict) and isinstance(merged.get(key), dict):
            merged[key] = _overlaid(merged[key], value)
        else:
            merged[key] = copy.deepcopy(value)
    return merged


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
