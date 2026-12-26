"""The retinal vasculature as Vivarium components.

:class:`RetinalVasculature` grows the arteriole and venule trees of one eye with the
growth engine of :mod:`vivarium_eye_vessels.retina` (a capillary plexus that spreads
from the optic disc and is remodelled by flow), one developmental step per simulation
time step, and owns the state table of vessel elements. :class:`VesselNetworkObserver`
writes the resulting vessel network to files and, for the square fields that it is
asked for, the network of each field in depth, with its capillary beds.
"""

from __future__ import annotations

import math
from numbers import Integral
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from vivarium import Component
from vivarium.framework.engine import Builder
from vivarium.framework.event import Event
from vivarium.framework.population import SimulantData

from vivarium_eye_vessels.retina import (
    VESSEL_TYPES,
    bed_params,
    capillaries,
    dataset,
    geometry,
    interchange,
    layers,
    network,
    plexus,
    wiring,
)

NO_PARENT = -1

ELEMENT_DTYPES: dict[str, type] = {
    "x": np.float64,
    "y": np.float64,
    "z": np.float64,
    "vessel_type": np.int64,
    "parent_id": np.int64,
    "perfused": np.bool_,
    "flow": np.float64,
    "pressure": np.float64,
    "radius": np.float64,
    "arrival_day": np.float64,
}
ELEMENT_COLUMNS = list(ELEMENT_DTYPES)

# The front advance per step follows from the simulation's step size, never from a setting.
STEP_PARAMETER = "dt"
FRONT_SPEED_PARAMETER = "front_speed_mm_per_day"
SITE_SPACING_PARAMETER = "h"
STEP_LIMIT_PARAMETER = "max_steps"
# A floating-point number holds every whole number below this, and not every one from
# here on.
EXACT_FLOAT_LIMIT = 2**53
# Characters of a file name that the file systems in common use hold.
LONGEST_FILE_NAME = 255
# The numbers that say one field of the capillary beds: x and y of its centre and its
# side, in mm.
NUMBERS_OF_A_FIELD = 3
# What the names of the four files of a network end in, after the beginning that they
# share (retina/interchange.py): nodes, segments, layer grid and description.
NETWORK_FILE_ENDINGS = ("_nodes.parquet", "_segments.parquet", "_layers.npz", ".json")


def configuration_defaults_of(parameters: dict[str, Any]) -> dict[str, Any]:
    """Engine parameters as configuration defaults.

    Tuples become lists, the only form YAML can give them, so that a parameter reads the
    same whether or not a model specification overrides it.
    """
    return {name: _as_configured(value) for name, value in parameters.items()}


def _as_configured(value: Any) -> Any:
    if isinstance(value, dict):
        return {key: _as_configured(item) for key, item in value.items()}
    if isinstance(value, (tuple, list)):
        return [_as_configured(item) for item in value]
    if isinstance(value, np.ndarray):
        return value.tolist()
    return value


def engine_parameters(
    configured: dict[str, Any],
    defaults: dict[str, Any],
    section: str,
    known: str = "The engine has",
) -> dict[str, Any]:
    """Configured values in the form of the engine's own defaults.

    A list where the default is a tuple becomes a tuple again, at every level of nesting,
    and numbers take the type of the default they replace. Unknown names are an error:
    the engine would ignore them without a word. So is a value of another kind than
    its default: a fraction where the engine counts, and true, false or text where it
    takes a number.

    The same holds for a section that is not the engine's: the layer model and the
    capillary beds have their defaults in dictionaries of the same form, and ``known``
    begins the sentence that lists the names there are.
    """
    unknown = sorted(set(configured) - set(defaults))
    if unknown:
        raise ValueError(
            f"Unknown parameters in retinal_vasculature.{section}: {unknown}. "
            f"{known}: {sorted(defaults)}."
        )
    return {
        name: _like_default(configured[name], default, f"{section}.{name}")
        for name, default in defaults.items()
        if name in configured
    }


def _like_default(value: Any, default: Any, name: str) -> Any:
    if default is None:
        return value
    if isinstance(default, dict):
        return {key: _like_default(value[key], default.get(key), name) for key in value}
    if isinstance(default, np.ndarray):
        return np.asarray(value, dtype=default.dtype)
    if isinstance(default, (tuple, list)):
        if not isinstance(value, (tuple, list)):
            raise ValueError(
                f"retinal_vasculature.{name} must be a list like {_as_configured(default)}, "
                f"got {value!r}."
            )
        if len(value) == len(default):
            patterns = list(default)
        elif len({type(item) for item in default}) > 1:
            # Where the entries of a default differ in kind, a list of another length
            # has no entry that says what one of its own is to be. It is the length
            # that is wrong, and whoever takes the parameter says so.
            patterns = [None] * len(value)
        else:
            patterns = [default[0] if len(default) else None] * len(value)
        return type(default)(
            _like_default(item, pattern, name) for item, pattern in zip(value, patterns)
        )
    if isinstance(default, bool):
        return switch(value, f"retinal_vasculature.{name}")
    if not isinstance(default, (int, float)):
        return value
    number = _as_whole(value) if isinstance(default, int) else _as_number(value)
    if number is None:
        kind = "a whole number" if isinstance(default, int) else "a number"
        hint = _in_digits(value) if isinstance(default, int) else ""
        raise ValueError(
            f"retinal_vasculature.{name} must be {kind} like {default!r}, got {value!r}."
            f"{hint}"
        )
    return number


def _as_whole(value: Any) -> int | None:
    """The whole number that a configured value is, or None if it is not one.

    A whole number is taken as it is, however large, and so is text that is a row of
    digits, as far as Python converts it: 4,300 digits unless the interpreter is set
    otherwise. A value of another kind (a number with a point or an exponent, as a
    number or as text) goes through a floating-point number, which holds every whole
    number below 2^53: from there on it does not say which whole number was written,
    and the value is none.
    """
    if isinstance(value, (bool, np.bool_)):
        return None
    if isinstance(value, Integral):
        return int(value)
    if isinstance(value, str):
        try:
            return int(value)
        except ValueError:
            pass
    number = _as_number(value)
    if number is None or not number.is_integer() or abs(number) >= EXACT_FLOAT_LIMIT:
        return None
    return int(number)


def _in_digits(value: Any) -> str:
    """What to add where a whole number is refused because it came by way of a
    floating-point number that does not hold it exactly; nothing for any other value."""
    number = None if _as_whole(value) is not None else _as_number(value)
    if number is None or not number.is_integer():
        return ""
    return (
        " Write a number of this size in digits: from 2^53 on, a floating-point number, "
        "which is what a point or an exponent makes of it, does not hold every whole "
        "number."
    )


def _as_number(value: Any) -> float | None:
    """The number that a configured value is, or None if it is not one."""
    if isinstance(value, (bool, np.bool_)):
        return None
    try:
        return float(value)
    except (TypeError, ValueError, OverflowError):
        return None


def whole_number(value: Any, name: str, lowest: int, highest: int | None = None) -> int:
    """A configured whole number within its limits, or an error that names it."""
    number = _as_whole(value)
    if number is None or number < lowest or (highest is not None and number > highest):
        limits = f"at least {lowest}" if highest is None else f"from {lowest} to {highest}"
        raise ValueError(
            f"{name} must be a whole number {limits}, got {value!r}.{_in_digits(value)}"
        )
    return number


def switch(value: Any, name: str) -> bool:
    """A configured true or false, or an error that names it."""
    if not isinstance(value, bool):
        raise ValueError(f"{name} must be true or false, got {value!r}.")
    return value


def named_values(value: Any, defaults: dict[str, Any], section: str) -> dict[str, Any]:
    """A configured section as a dict, refusing names that the component does not have."""
    unknown = sorted(set(value) - set(defaults)) if isinstance(value, dict) else None
    if unknown is None or unknown:
        raise ValueError(
            f"{section} takes values for {sorted(defaults)}, got "
            f"{unknown if unknown else value!r}."
        )
    return value


def listed_fields(value: Any, name: str) -> list[tuple[float, float, float]]:
    """The fields of the capillary beds that a configuration lists, each as x and y of
    its centre and its side in mm, or an error that names the entry.

    The fields stand in one flat list, three numbers each. Anything but a list, a list
    that is not made of whole threes, an entry that is no finite number and a side that
    is not above 0 are refused.
    """
    listed = isinstance(value, (list, tuple))
    read = [_as_number(entry) for entry in value] if listed else []
    numbers = [entry for entry in read if entry is not None and math.isfinite(entry)]
    if not listed or len(numbers) != len(read) or len(numbers) % NUMBERS_OF_A_FIELD:
        raise ValueError(
            f"{name} takes the fields of the capillary beds as one flat list of numbers "
            "in threes, x and y of the centre of a field and its side in mm, like "
            f"[0.0, 0.0, 3.0]; got {value!r}."
        )
    fields = [
        (numbers[first], numbers[first + 1], numbers[first + 2])
        for first in range(0, len(numbers), NUMBERS_OF_A_FIELD)
    ]
    for number, (_, _, side) in enumerate(fields):
        if not side > 0.0:
            raise ValueError(
                f"{name}: the side of a field is a length above 0 mm, and that of field "
                f"{number} is {side!r}."
            )
    return fields


class RetinalVasculature(Component):
    """Grows the arteriole and venule trees of one eye and owns their state.

    **Simulants are vessel elements.** Every tissue site of the plexus has two of them:
    the channel through which the arterial system supplies the site and the channel
    through which the venous system drains it. With ``n_sites`` sites, element
    ``site`` is the arterial and element ``n_sites + site`` the venous element of that
    site, in the order of the engine's site arrays (:meth:`element_label`). The number of
    sites follows from the plexus parameters and the seed, so the component creates its
    simulants itself, on the first time step: ``population.population_size`` must be 0
    and the state table is empty until that step. :meth:`elements` gives the same table
    at any time.

    **Columns**, all created and written by this component only:

    ============  =================================================================
    x, y, z       position of the site in mm (fovea at the origin, +y superior;
                  z is 0, the model has one layer)
    vessel_type   1 artery, 2 vein
    parent_id     the next element toward the root of the same system, which is
                  where its central vessel surfaces on the optic disc; -1 for
                  the root itself and for an element that is not perfused yet
    perfused      whether the system has reached the site. The vessels of the
                  nerve head are perfused from the start; the retina follows
                  as the plexus spreads
    flow          demand of the tissue supplied (artery) or drained (vein)
                  through the element, in mm^2 of tissue; 0 until perfused.
                  The vessels of the nerve head carry its demand from the start
    pressure      pressure drop from the root along the channels of the system,
                  in model units; NaN until perfused
    radius        lumen radius in mm of the vessel at the site, as of the last
                  computation of the vessel geometry (before the first step and
                  then every ``geometry_interval`` steps); NaN for an element
                  that the geometry does not draw: one at capillary level, or a
                  root that no vessel leaves. The caliber is that of the flow
                  which the vessel carries at the site: less than ``flow``
                  where the geometry has moved the foot of a side branch to a
                  point before the site
    arrival_day   developmental day on which the element was first perfused,
                  0 for the vessels of the nerve head; NaN before
    ============  =================================================================

    **Time.** One simulation step is one developmental step of the engine. The plexus
    front advances ``front_speed_mm_per_day`` times the step size in days per step, so
    the clock counts days of development. The rules of the engine are calibrated for
    an advance of 0.2 mm per step, the spacing of its tissue sites. At the default
    speed of 0.2 mm per day that is a step of one day, the step of the default model.
    With another step size the eye is another one, which takes about as long to
    develop (a tenth less at half the step). The front cannot enter more than one
    site per step: asked for more, it falls behind the clock, and the component says
    so when it is set up. The engine takes ``max_steps`` steps at most, which at half
    the step is too few for the eyes that develop slowest: the component reports a
    development that ends there. Development is complete when the engine says so;
    from then on the network does not change.

    **Randomness.** The engine is seeded with ``randomness.random_seed``, a whole
    number from 0 up: a model specification and a seed define one eye, the same one
    that :func:`vivarium_eye_vessels.retina.network.generate` grows for that seed and
    those parameters. A seed is that seed when it is written in digits, up to the
    number of digits that Python converts between text and numbers (4,300 unless the
    interpreter is set otherwise; Python itself refuses a longer number). With a
    point or an exponent (``1e30``) it comes as a floating-point number, which from
    2^53 on does not say which whole number was meant: such a seed is refused.

    **The eye.** ``state["anat"]`` holds the landmarks of the eye that the seed has
    made: the centre and the radius of the optic disc, the fovea, and ``cup_radius``,
    the radius in mm of the optic cup, the pit of the nerve head beside which the
    central artery and vein surface. Under ``eye`` it holds the traits of the
    individual: ``caliber`` and ``vein_to_artery``, the factors by which all its
    vessels and its veins are wider or narrower than those of the average eye, and what
    the growth engine has drawn for it besides (the size of its avascular zone, the
    demand of its macula, how far its trunks run as couples, its cup). Landmarks and
    traits travel with every vessel table, in ``attrs["anat"]``, and into the
    description file of a written network.

    **Order within a step.** Elements are created at the start of the first
    ``time_step__prepare`` and development advances at the start of ``time_step``
    (priority 0 in both): every other ``time_step`` listener, and everything after that
    phase, sees the state at the event time whatever its place in the specification.

    **For other components and tools:** :meth:`vessel_nodes` (the vessels as they are
    now), :attr:`state` (the engine state, to read only),
    :attr:`development_complete`, :attr:`developmental_day` and :meth:`elements`;
    and, for whoever builds the vessels of a field in depth, :attr:`layer_params` and
    :attr:`capillary_params`, the two dictionaries in force, each with every
    parameter: ``capillaries.network(state, vessel_nodes(), centre, side,
    capillary_params, capillaries.eye_layers(state, layer_params))`` is the network
    of a field of the finished eye as the observer writes it. The state can be read
    at any step, but a field is built on a finished eye only: while the eye still
    develops, or where the step limit of the engine ended its development, that call
    is refused with ``ValueError`` (``capillaries.unfinished(state)`` says why).

    **Configuration** (section ``retinal_vasculature``): ``plexus`` and ``geometry``
    hold every parameter of the growth engine and of the vessel geometry, with the
    engine's defaults (``plexus.PARAMS`` without the step, ``geometry.GEOMETRY_PARAMS``).
    ``layers`` and ``capillaries`` hold every parameter of the layers of the retina and
    of its capillary beds, with their defaults (``layers.LAYER_PARAMS``,
    ``bed_params.PARAMS``). The growth of the eye reads neither of these two, and no
    column of the state table follows from them: they say how the network of a square
    field of the finished eye is built in depth, capillary beds and all
    (:func:`vivarium_eye_vessels.retina.capillaries.network`), which
    :class:`VesselNetworkObserver` does for the fields that it is asked for.

    The section ``layers`` always holds every name, so it does not say which entries were
    written: **an entry that stands at its default counts as not given**. Without side
    trees that makes no difference. With ``capillaries.side_trees`` 1 the layer model of the
    fields has the parameters that belong to the side trees (``layers.SIDE_TREE_LAYERS``,
    seven of them), and an entry of the section that is not at its default stands over the
    one of its name there; :attr:`layer_params` is what comes of the two. So one of these
    seven cannot be set to the default of the layer model for fields with side trees. The
    configuration does not say it either: the section keeps its defaults, and so does the
    specification that Vivarium writes beside a run (``model_specification.yaml``). The
    component therefore writes the numbers that the side trees put in force into the log
    when it is set up, and the description of every field has all numbers of its layers.

    ``geometry_interval`` is the number of steps between two computations of the vessel
    geometry while the eye develops, a whole number; with 0 it is not computed on the
    way. On the grown network of the default model the geometry costs as much as some
    30 steps of development, so it is not computed at every step: ``radius`` and the
    vessels that a viewer shows are those of the last computation, and
    :meth:`vessel_nodes` computes the table of the present step when it is asked for
    it. The geometry of the eye before its first step and that of the finished network
    are always computed. What the engine could not use is refused when the component
    is set up, with a message that names the entry: a name that the section does not
    have, a list of the wrong length, a value that is not a number, and a fraction for
    a parameter that the engine counts with or for one of the intervals. The same is
    refused in ``layers`` and ``capillaries``, whether or not a field is asked for.
    """

    CONFIGURATION_DEFAULTS = {
        "retinal_vasculature": {
            "geometry_interval": 30,
            "plexus": configuration_defaults_of(
                {
                    name: value
                    for name, value in plexus.PARAMS.items()
                    if name != STEP_PARAMETER
                }
            ),
            "geometry": configuration_defaults_of(geometry.GEOMETRY_PARAMS),
            "layers": configuration_defaults_of(layers.LAYER_PARAMS),
            "capillaries": configuration_defaults_of(bed_params.PARAMS),
        }
    }

    @property
    def time_step_prepare_priority(self) -> int:
        return 0

    @property
    def time_step_priority(self) -> int:
        return 0

    #################
    # Setup methods #
    #################

    def setup(self, builder: Builder) -> None:
        if builder.configuration.population.population_size != 0:
            raise ValueError(
                "RetinalVasculature creates its own simulants, two vessel elements per "
                "tissue site of the plexus: set population.population_size to 0."
            )
        settings = named_values(
            self.configuration.to_dict(), self.CONFIGURATION_DEFAULTS[self.name], self.name
        )
        seed = builder.configuration.randomness.random_seed
        try:
            self.seed = whole_number(seed, "randomness.random_seed", 0)
        except ValueError:
            raise ValueError(
                "randomness.random_seed is the seed of the eye and must be a whole "
                f"number from 0 up, got {seed!r}.{_in_digits(seed)}"
            ) from None
        self._step_size = builder.time.step_size()()
        self.step_days = _in_days(self._step_size)

        configured = settings["plexus"]
        if STEP_PARAMETER in configured:
            raise ValueError(
                f"retinal_vasculature.plexus.{STEP_PARAMETER} cannot be set: the front "
                f"advance per step is {FRONT_SPEED_PARAMETER} times time.step_size."
            )
        defaults = {
            name: value for name, value in plexus.PARAMS.items() if name != STEP_PARAMETER
        }
        self.plexus_params = engine_parameters(configured, defaults, "plexus")
        self.plexus_params[STEP_PARAMETER] = (
            self.plexus_params[FRONT_SPEED_PARAMETER] * self.step_days
        )
        self.geometry_params = engine_parameters(
            settings["geometry"], geometry.GEOMETRY_PARAMS, "geometry"
        )
        geometry.parameters(self.geometry_params)
        self.geometry_interval = whole_number(
            settings["geometry_interval"], f"{self.name}.geometry_interval", 0
        )
        self.capillary_params = bed_params.parameters(
            engine_parameters(
                settings["capillaries"],
                bed_params.PARAMS,
                "capillaries",
                "The capillary beds have",
            )
        )
        of_layers = layers.parameters(
            engine_parameters(
                settings["layers"], layers.LAYER_PARAMS, "layers", "The layer model has"
            )
        )
        given = {
            name: value
            for name, value in of_layers.items()
            if value != layers.LAYER_PARAMS[name]
        }
        self.layer_params = layers.parameters(
            wiring.layer_overrides(given, self.capillary_params)
        )
        of_the_side_trees = {
            name: value
            for name, value in self.layer_params.items()
            if value != of_layers[name]
        }
        if of_the_side_trees:
            said = ", ".join(f"{name} {value}" for name, value in of_the_side_trees.items())
            self.logger.info(
                f"Fields are built with side trees ({self.name}.capillaries), and their "
                f"layers have {said}: the section {self.name}.layers of the configuration, "
                "and of the specification that is written beside the run, has the defaults "
                "of the layer model for these."
            )

        self.state = plexus.init_state(self.seed, self.plexus_params)
        self.n_sites = len(self.state["pts"])
        self.n_elements = len(VESSEL_TYPES) * self.n_sites
        self._index = pd.RangeIndex(self.n_elements)
        self._arrival_day = np.full(self.n_elements, np.nan)
        self._record_arrivals()
        self._published: dict[str, np.ndarray] | None = None
        self._nodes: pd.DataFrame | None = None
        self._nodes_step = -1
        self._radius = self._element_radius(self.vessel_nodes())

        self.create_simulants = builder.population.get_simulant_creator()
        builder.population.register_initializer(
            self.initialize_elements, columns=ELEMENT_COLUMNS
        )
        advance = self.plexus_params[STEP_PARAMETER]
        self.logger.info(
            f"Seed {self.seed}: {self.n_sites} tissue sites, {self.n_elements} vessel "
            f"elements; one step is {self.step_days:g} days of development, "
            f"{advance:g} mm of front advance."
        )
        spacing = self.plexus_params[SITE_SPACING_PARAMETER]
        if advance > spacing * (1 + 1e-9):
            longest = spacing / self.plexus_params[FRONT_SPEED_PARAMETER]
            self.logger.warning(
                f"One step advances the plexus front by {advance:g} mm, more than the "
                f"{spacing:g} mm between tissue sites. The front enters one site per "
                "step at most, so development will fall behind the clock: use a "
                f"time.step_size of at most {longest:g} days."
            )

    ##############
    # Public API #
    ##############

    @property
    def development_complete(self) -> bool:
        """Whether the network has reached its final state."""
        return bool(self.state["done"])

    @property
    def developmental_day(self) -> float:
        """Days of development simulated so far."""
        return float(self.state["step"] * self.step_days)

    def element_label(self, site: int | np.ndarray, vessel_type: int) -> int | np.ndarray:
        """State table label of the element of a tissue site in one vascular system."""
        return VESSEL_TYPES.index(vessel_type) * self.n_sites + site

    def vessel_nodes(self, latest: bool = False) -> pd.DataFrame:
        """The node table of the vessels as they are now.

        One row per vessel node as :func:`vivarium_eye_vessels.retina.geometry.vessel_nodes`
        returns it (mm), with the provenance of the network in ``attrs["metadata"]``.
        The table of a step is computed once, when it is first asked for. Before the
        first step it holds the vessels of the nerve head, and while the eye develops
        it is empty at a later step for which the geometry cannot build a table.

        With ``latest`` the table is the one that was computed last, which costs
        nothing. While the eye develops it may be up to ``geometry_interval`` - 1 steps
        old, and with an interval of 0 it is the table of step 0 until development is
        complete; its ``attrs["metadata"]["step"]`` says of which step it is.
        """
        present = self._nodes_step == self.state["step"]
        if self._nodes is None or not (present or latest):
            self._nodes = self._build_nodes()
            self._nodes_step = self.state["step"]
        return self._nodes.copy(deep=False)

    def elements(self) -> pd.DataFrame:
        """The element table built from the engine state as it is now.

        It has the rows and columns of the state table, and it is there before the
        first step creates the simulants.
        """
        return pd.DataFrame(
            {**self._static_columns(), **self._dynamic_columns()}, index=self._index
        )[ELEMENT_COLUMNS]

    ##################
    # Initialization #
    ##################

    def initialize_elements(self, pop_data: SimulantData) -> None:
        if self.name in pop_data.user_data:
            dynamic = self._dynamic_columns()
            columns = {**self._static_columns(), **dynamic}
            if not pop_data.index.equals(self._index):
                raise RuntimeError(
                    f"Expected the vessel elements to be simulants 0 to "
                    f"{self.n_elements - 1}, got {pop_data.index}."
                )
            self._published = dynamic
        elif len(pop_data.index) == 0:
            columns = {
                name: np.empty(0, dtype=dtype) for name, dtype in ELEMENT_DTYPES.items()
            }
        else:
            raise RuntimeError(
                f"Only {self.name} may create simulants in this model: every simulant "
                "is a vessel element of a tissue site."
            )
        self.population_view.initialize(
            pd.DataFrame(columns, index=pop_data.index)[ELEMENT_COLUMNS]
        )

    ########################
    # Event-driven methods #
    ########################

    def on_time_step_prepare(self, event: Event) -> None:
        if self._published is None:
            self.create_simulants(self.n_elements, {self.name: "vessel elements"})

    def on_time_step(self, event: Event) -> None:
        if self.development_complete:
            return
        if event.step_size != self._step_size:
            raise ValueError(
                f"The growth engine advances {self.step_days:g} days per step, the "
                f"configured time.step_size; this step is {event.step_size}."
            )
        still_growing = plexus.step(self.state)
        self._record_arrivals()
        interval = self.geometry_interval
        if not still_growing or (interval and self.state["step"] % interval == 0):
            self._radius = self._element_radius(self.vessel_nodes())
        self._publish()
        if not still_growing:
            size = network.summary(self.vessel_nodes())
            self.logger.info(
                f"Development complete on day {self.developmental_day:g} "
                f"(step {self.state['step']}): {size['nodes']} vessel nodes, "
                f"{size['length_mm']:.0f} mm of vessels. The network stays as it is "
                "from here on."
            )
            left_shared = int(self.state.get("shared_edges_left", 0))
            if left_shared:
                self.logger.warning(
                    f"{left_shared} plexus edge(s) still hold an artery and a vein of "
                    "the network: the vein could not leave the edge when development "
                    "closed, so the two run along it together, as a rule for a fraction "
                    "of a millimetre on the nerve head (geometry_stats.shared_edges_left "
                    "in the description of the network)."
                )
            if self.state["step"] >= self.plexus_params[STEP_LIMIT_PARAMETER]:
                self.logger.warning(
                    "Development was ended by retinal_vasculature.plexus."
                    f"{STEP_LIMIT_PARAMETER} ({self.plexus_params[STEP_LIMIT_PARAMETER]} "
                    "steps), which with this step size may be before the retina is "
                    "vascularised."
                )

    ##################
    # Helper methods #
    ##################

    def _static_columns(self) -> dict[str, np.ndarray]:
        sites = np.asarray(self.state["pts"], dtype=float)
        copies = len(VESSEL_TYPES)
        return {
            "x": np.tile(sites[:, 0], copies),
            "y": np.tile(sites[:, 1], copies),
            "z": np.zeros(self.n_elements),
            "vessel_type": np.repeat(np.array(VESSEL_TYPES, dtype=np.int64), self.n_sites),
        }

    def _dynamic_columns(self) -> dict[str, np.ndarray]:
        """Fresh arrays of the columns that development changes, arteries first."""
        trees = [self.state["trees"][vessel_type] for vessel_type in VESSEL_TYPES]
        parent, pressure = [], []
        for block, tree in enumerate(trees):
            parent.append(np.where(tree.par >= 0, tree.par + block * self.n_sites, NO_PARENT))
            # the pressure field is an aid of the present engine, not part of its interface
            drop = getattr(tree, "pressure", None)
            pressure.append(
                np.where(tree.attached, drop, np.nan)
                if drop is not None
                else np.full(self.n_sites, np.nan)
            )
        return {
            "parent_id": np.concatenate(parent).astype(np.int64),
            "perfused": np.concatenate([tree.attached for tree in trees]).astype(np.bool_),
            "flow": np.concatenate([tree.flow for tree in trees]).astype(np.float64),
            "pressure": np.concatenate(pressure).astype(np.float64),
            "radius": self._radius,
            "arrival_day": self._arrival_day,
        }

    def _record_arrivals(self) -> None:
        perfused = np.concatenate(
            [self.state["trees"][vessel_type].attached for vessel_type in VESSEL_TYPES]
        )
        arrived = perfused & np.isnan(self._arrival_day)
        self._arrival_day = np.where(arrived, self.developmental_day, self._arrival_day)

    def _build_nodes(self) -> pd.DataFrame:
        try:
            nodes = geometry.vessel_nodes(self.state, self.geometry_params)
        except Exception as error:
            # A step of development that the geometry cannot draw is a step without
            # vessels and no reason to end the run. Before the first step, when the
            # vessels of the nerve head are there to be drawn, and when development is
            # over, a failure is a failure.
            if self.development_complete or self.state["step"] == 0:
                raise
            self.logger.warning(
                f"No vessel table at step {self.state['step']} "
                f"({type(error).__name__}: {error}); taking it that there is no vessel."
            )
            nodes = network.empty_network(self.state["anat"])
        nodes.attrs["metadata"] = network.provenance(
            self.state, self.seed, self.geometry_params
        )
        return nodes

    def _element_radius(self, nodes: pd.DataFrame) -> np.ndarray:
        """Lumen radius of the elements that the node table draws as vessels: those at
        the ends of its segments. A root that no vessel leaves is not one of them."""
        radius = np.full(self.n_elements, np.nan)
        site = nodes["site"].to_numpy()
        parent = nodes["parent"].to_numpy()
        on_a_segment = (parent >= 0) | np.isin(nodes.index.to_numpy(), parent)
        at_site = (site >= 0) & on_a_segment
        block = np.searchsorted(VESSEL_TYPES, nodes["vtype"].to_numpy()[at_site])
        radius[block * self.n_sites + site[at_site]] = nodes["radius"].to_numpy()[at_site]
        return radius

    def _publish(self) -> None:
        """Write the columns that changed in this step to the state table, in one update."""
        current = self._dynamic_columns()
        changed = {
            name: values
            for name, values in current.items()
            if not np.array_equal(
                values, self._published[name], equal_nan=values.dtype.kind == "f"
            )
        }
        if changed:
            update = pd.DataFrame(changed, index=self._index)
            self.population_view.update(list(changed), lambda _: update)
            self._published.update(changed)


def _in_days(step_size: Any) -> float:
    if isinstance(step_size, pd.Timedelta):
        return step_size / pd.Timedelta(days=1)
    return float(step_size)


class VesselNetworkObserver(Component):
    """Writes the vessel network of a :class:`RetinalVasculature` to files.

    At the end of the simulation it writes the network as it then is,
    ``vessel_network_seed<seed>.parquet`` with its description
    ``vessel_network_seed<seed>.json`` (:func:`vivarium_eye_vessels.retina.network.save_network`),
    and with ``write_volume`` the voxel volume ``vessel_volume_seed<seed>.npz``
    (:func:`~vivarium_eye_vessels.retina.network.to_volume`, with ``volume_shape`` voxels
    over ``volume_extent`` in mm). With ``snapshot_interval`` k above 0 it also writes the
    growing network after every k-th step of development, as
    ``vessel_network_seed<seed>_step<step>.parquet`` and ``.json``.

    **Fields in depth.** ``capillary_fields`` lists square fields of the retina in one
    flat list, three numbers each: x and y of the centre of a field and its side, in mm
    (the fovea is the origin and the optic disc lies at positive x). It is empty by
    default, and then nothing of this is built or written. For every field that is
    listed the observer builds, when the simulation ends, the network of that field of
    the finished eye: its drawn vessels, each at its depth, and its four capillary beds
    between them (:func:`vivarium_eye_vessels.retina.capillaries.network`, with the
    parameters of ``retinal_vasculature.layers`` and ``retinal_vasculature.capillaries``
    as :class:`RetinalVasculature` has them in force).
    It writes each as the four files of the exchange format
    (:mod:`vivarium_eye_vessels.retina.interchange`), whose names begin with
    ``capillaries_seed<seed>_field<k>``, where k counts the fields of the list from 0
    and the names end as ``NETWORK_FILE_ENDINGS`` says. The network of a field is the
    same whichever other fields are listed with it, and two fields of the eye hold the
    same vessels where they overlap. The flow of a network is not solved here: its
    columns ``flow``, ``speed`` and ``pressure`` are NaN. The capillary beds are those
    of a finished eye: where the simulation ends before development is complete, or
    development was ended by the step limit of the growth engine, no field is written
    and a warning says why.

    Files go to ``output_directory`` if it is set and otherwise to the results directory
    that ``simulate run`` provides. With neither, as in an interactive simulation that
    configures no directory, nothing is written. Under an ``InteractiveContext`` the
    final files are written by ``sim.finalize()``.

    What cannot be used is refused when the model is set up, before a step is taken. A
    field has to lie on the finely meshed part of the retina of this eye
    (:func:`vivarium_eye_vessels.retina.capillaries.check_field`). The files are named
    by the seed: a seed so long that one of their names would have more than
    ``LONGEST_FILE_NAME`` characters, which file systems do not hold, is refused. A
    seed can have 228 digits, 219 where the growing network is written too, and 215
    where up to ten fields are. What is found only where a field is built is refused
    there, when the eye has been grown and its network written, with the entry
    ``capillary_fields`` in the message: a field beside the fovea for which
    ``retinal_vasculature.capillaries.halo`` is too small, parameters of the beds with
    which a rule of the beds says nothing, and, for fields with side trees, an eye whose
    drawn vessels could come to cross by
    ``retinal_vasculature.capillaries.side_tree_meander_um``.
    """

    CONFIGURATION_DEFAULTS = {
        "vessel_network_observer": {
            "output_directory": None,
            "snapshot_interval": 0,
            "write_volume": False,
            "volume_shape": list(network.DEFAULT_VOLUME_SHAPE),
            "volume_extent": [list(axis) for axis in network.DEFAULT_VOLUME_EXTENT],
            "capillary_fields": [],
        }
    }

    #################
    # Setup methods #
    #################

    def setup(self, builder: Builder) -> None:
        settings = named_values(
            self.configuration.to_dict(), self.CONFIGURATION_DEFAULTS[self.name], self.name
        )
        named = f"{self.name}.{{}}".format
        vasculatures = builder.components.get_components_by_type(RetinalVasculature)
        if len(vasculatures) != 1:
            raise ValueError(
                "VesselNetworkObserver needs exactly one RetinalVasculature component, "
                f"found {len(vasculatures)}."
            )
        self.vasculature = vasculatures[0]
        directory = settings["output_directory"] or builder.configuration.get(
            "output_data", {}
        ).get("results_directory")
        self.output_directory = Path(directory) if directory else None
        self.snapshot_interval = whole_number(
            settings["snapshot_interval"], named("snapshot_interval"), 0
        )
        self.write_volume = switch(settings["write_volume"], named("write_volume"))
        try:
            shape, extent = network.volume_block(
                settings["volume_shape"], settings["volume_extent"]
            )
        except ValueError as error:
            raise ValueError(
                f"{named('volume_shape')} and {named('volume_extent')}: {error}"
            ) from None
        self.volume_shape = shape
        self.volume_extent = tuple((float(low), float(high)) for low, high in extent)
        self.capillary_fields = listed_fields(
            settings["capillary_fields"], named("capillary_fields")
        )
        self.written: list[Path] = []
        self._last_snapshot = 0
        if self.output_directory is None:
            self.logger.info(
                "No output directory (neither vessel_network_observer.output_directory "
                "nor a results directory): the vessel network will not be written."
            )

    @property
    def post_setup_priority(self) -> int:
        # first among the listeners: before a viewer opens its window
        return 0

    ########################
    # Event-driven methods #
    ########################

    def on_post_setup(self, event: Event) -> None:
        """Refuses a field that cannot be built on this eye and a seed whose result
        files could not be named, before the first step and not when the eye has been
        grown."""
        vasculature = self.vasculature
        for number, (x, y, side) in enumerate(self.capillary_fields):
            try:
                capillaries.check_field(
                    vasculature.state, (x, y), side, vasculature.capillary_params
                )
            except ValueError as error:
                raise ValueError(
                    f"{self.name}.capillary_fields, field {number}: {error}"
                ) from None
        if self.output_directory is None:
            return
        names = [f"{self._stem('network')}.parquet"]
        if self.snapshot_interval > 0:
            last_step = vasculature.plexus_params[STEP_LIMIT_PARAMETER]
            names.append(f"{self._stem('network')}_step{last_step:04d}.parquet")
        if self.capillary_fields:
            last_field = self._field_stem(len(self.capillary_fields) - 1)
            names.extend(f"{last_field}{ending}" for ending in NETWORK_FILE_ENDINGS)
        name = max(names, key=len)
        if len(name) > LONGEST_FILE_NAME:
            digits = len(str(self.vasculature.seed))
            raise ValueError(
                f"randomness.random_seed has {digits} digits, and the result files are "
                f"named by the seed: {name[:24]}...{name[-16:]} would have {len(name)} "
                f"characters, where a file system holds names of {LONGEST_FILE_NAME}. "
                f"With these settings a seed has "
                f"{digits - (len(name) - LONGEST_FILE_NAME)} digits at most."
            )

    def on_collect_metrics(self, event: Event) -> None:
        step = int(self.vasculature.state["step"])
        if (
            self.output_directory is None
            or self.snapshot_interval <= 0
            or step == self._last_snapshot
            or step % self.snapshot_interval != 0
        ):
            return
        self._last_snapshot = step
        self._write_network(f"{self._stem('network')}_step{step:04d}")

    def on_simulation_end(self, event: Event) -> None:
        if self.output_directory is None:
            return
        if not self.vasculature.development_complete:
            self.logger.warning(
                f"The simulation ends on day {self.vasculature.developmental_day:g} "
                "before development is complete: the network written is unfinished. "
                "Extend time.end to let it finish."
            )
        nodes = self._write_network(self._stem("network"))
        if self.write_volume:
            volume = network.to_volume(nodes, self.volume_shape, self.volume_extent)
            path = network.save_volume(
                volume,
                self.output_directory / f"{self._stem('volume')}.npz",
                self.volume_extent,
                nodes.attrs["metadata"],
            )
            self.written.append(path)
            self.logger.info(f"Wrote the voxel volume {volume.shape} to {path}.")
        if self.capillary_fields:
            unfinished = dataset.unfinished(self.vasculature.state)
            if unfinished:
                self.logger.warning(
                    f"No network of the {len(self.capillary_fields)} field(s) of "
                    f"{self.name}.capillary_fields is written: the capillary beds are "
                    f"those of a finished eye, and this eye is none: {unfinished}."
                )
            else:
                self._write_fields(nodes)

    ##################
    # Helper methods #
    ##################

    def _stem(self, kind: str) -> str:
        return f"vessel_{kind}_seed{self.vasculature.seed}"

    def _field_stem(self, number: int) -> str:
        return f"capillaries_seed{self.vasculature.seed}_field{number}"

    def _write_fields(self, nodes: pd.DataFrame) -> None:
        """Build the network of every listed field of the finished eye and write its
        four files. The layer model and the plan of the eye are made once and serve
        every field."""
        vasculature = self.vasculature
        state = vasculature.state
        try:
            plan = wiring.eye_plan(
                state,
                nodes,
                vasculature.capillary_params,
                capillaries.eye_layers(state, vasculature.layer_params),
            )
        except ValueError as error:
            # what is found only where an eye is there, such as drawn vessels that could
            # come to cross where they wind
            raise ValueError(f"{self.name}.capillary_fields: {error}") from error
        for number, (x, y, side) in enumerate(self.capillary_fields):
            prefix = self.output_directory / self._field_stem(number)
            try:
                made = capillaries.network(state, nodes, (x, y), side, plan=plan)
            except ValueError as error:
                # what is found only where a field is built, such as a halo that is
                # too small for a field beside the fovea
                raise ValueError(
                    f"{self.name}.capillary_fields, field {number}: {error}"
                ) from error
            interchange.save(prefix, *made)
            paths = [prefix.with_name(prefix.name + end) for end in NETWORK_FILE_ENDINGS]
            self.written.extend(paths)
            self.logger.info(
                f"Wrote the network of field {number}, {side:g} mm at ({x:g}, {y:g}), "
                f"with its capillary beds: {len(made[1])} pieces of vessel between "
                f"{len(made[0])} nodes, to {paths[0]} and three files beside it."
            )

    def _write_network(self, stem: str) -> pd.DataFrame:
        nodes = self.vasculature.vessel_nodes()
        self.output_directory.mkdir(parents=True, exist_ok=True)
        paths = network.save_network(nodes, self.output_directory / f"{stem}.parquet")
        self.written.extend(paths)
        self.logger.info(f"Wrote {len(nodes)} vessel nodes to {paths[0]}.")
        return nodes
