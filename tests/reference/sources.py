"""Where the reference of the capillary beds lies, that it is what was copied, and the
prototype as code that runs.

The reference files lie in ``capillary_reference/`` of the data directory of the package
(``~/.cache/vivarium_eye_vessels``, or ``VEV_DATA_DIR``)::

    proto/        the eleven files of the prototype: the ten of the pattern and grow.py
    kit/          interchange.py, with which the prototype writes its files
    cache/        eye6001.pkl to eye6003.pkl: growth state and node table of three eyes
    networks/     eye6001 to eye6008 as fields of 3 mm at the fovea and eye6001 as a
                  field of 6 mm, four files each, as the prototype saved them
    measurement/  report.json of the measurement of these networks, and under flow/ the
                  flow that it solved in the networks of the three eyes
    drawn_table/  dissolve.py, the prototype of the rule for what a network draws of the
                  node table
    stages/       the stage records of the three eyes (reference.record_stages)

``checksums.json`` beside this module records the SHA-256 of every one of them. A file
is used only through :func:`read` or :func:`verified`, which hold its bytes against the
record: a file that is not there raises :class:`Missing`, so that a test can be skipped
with the name of what it lacks, and a file with other bytes raises :class:`Changed`.
``params.json`` beside it holds the parameters of the beds with which the networks were
built (:func:`pinned_parameters`), ``layer_params.json`` those of the layer model
(:func:`pinned_layer_parameters`), and ``GROWTH_PARAMETERS`` the numbers of the growth engine
that were others when the eyes were grown.

The prototype's code is run from these files and from nowhere else. :func:`prototype`
compiles each module from the bytes that were checked, never from a compiled file beside
them, and gives it the eye of a seed from the checked cache, so that nothing is unpickled
and nothing is run that the record does not name; a run writes nothing into the
directory. :func:`substituted` is such a run with functions of the package in the place
of functions of the prototype.

**What is fed in.** The pattern of the beds is the prototype's hash for hash, but three
things around it draw their numbers otherwise in the prototype: from random generators
that are seeded with the eye, and from a sine of a place. A build of the package that
is held against a reference network is given those numbers through the three objects
that a build is given anyway, so that the code under test is the code of the package:

- :func:`reference_layers`, the layer model of the package with the prototype's traits
  of the eye and its two noises (:class:`ReferenceLayers`);
- :class:`ReferencePlan`, the plan of the package with the prototype's numbers for the
  kinds of the pathways and the beginnings of the collecting venules, for the vessel
  on top at a crossing, for the course of a vessel and for the waviness of the tissue;
- :func:`reference_nerve_fibre_bed`, the prototype's own bed of the nerve fibre layer
  as a generator of that bed, or :func:`reference_radial_capillaries`, the rule of the
  package for that bed with the prototype's numbers for the candidates of a box, for
  the length, the level and the lumen of a capillary and for its swing
  (:func:`nerve_fibre_draws_of_the_prototype`).

Each replaces numbers and no rule, and each is made of the checked files of the
prototype, of all its modules but the one that needs ``networkx``.

A run of the prototype is the saved network only where numpy computes as it did when the
networks were made: grown from a noise that differs in its sixteenth digit, a bed comes
out as another bed, and numpy computes an exponential or a cosine with other
instructions on another processor. :func:`in_reference_environment` says whether this is
that environment, by a probe (:func:`environment`), so that a test which holds a run to
the saved bytes can be skipped elsewhere with that reason.

The files were copied once, with ``python -m reference.sources`` from the directory
``tests`` (see :func:`collect`).
"""

from __future__ import annotations

import argparse
import functools
import hashlib
import importlib
import importlib.abc
import importlib.machinery
import importlib.util
import json
import linecache
import operator
import pickle
import shutil
import sys
import types
from collections.abc import Callable, Iterable, Iterator, Sequence
from contextlib import contextmanager
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from reference import convert
from scipy.spatial import cKDTree

from vivarium_eye_vessels.retina import (
    ARTERY,
    VEIN,
    bed_params,
    nerve_fibre,
    tissue,
    whatever_numpy_reports,
)
from vivarium_eye_vessels.retina.layers import TRAITS, Layers
from vivarium_eye_vessels.retina.nerve_fibre import NerveFibreBed, NerveFibreRequest
from vivarium_eye_vessels.retina.wiring import DrawnRule, EyePlan
from vivarium_eye_vessels.vnv import reference_data

DIRECTORY = "capillary_reference"
CHECKSUMS = Path(__file__).with_name("checksums.json")
PARAMETERS = Path(__file__).with_name("params.json")
LAYER_PARAMETERS = Path(__file__).with_name("layer_params.json")

# The numbers of the growth engine with which it grows the eyes of the reference, where its
# defaults have become others since: the template round the fovea pointed straight at it, and
# the watersheds of the two systems lay twice as far apart.
GROWTH_PARAMETERS: dict[str, Any] = dict(
    foveal_gain=0.45,
    foveal_lean=(0.0, 0.0),
    foveal_lean_temporal=0.0,
    foveal_reach=(1.5, 2.4),
    foveal_reach_nasal=(1.5, 2.4),
    raphe_sep=0.70,
)
# The eyes whose networks the prototype saved, and those of them whose growth state and
# node table are cached: the eyes of the reference test.
EYES = tuple(range(6001, 6009))
REFERENCE_EYES = (6001, 6002, 6003)
# The field of the reference networks: 3 mm at the fovea with a margin of 0.4 mm. One eye
# is there as a field of 6 mm as well.
FIELD, WIDE_FIELD, WIDE_EYE = "3mm_fovea", "6mm_fovea", 6001
CENTRE, SIDE, MARGIN = (0.0, 0.0), 3.0, 0.4
NETWORK_ENDINGS = ("_nodes.parquet", "_segments.parquet", ".json", "_layers.npz")

# The probe of the numerical environment: one noise of the pattern, the six orientations
# of the tissue of eye 6001 (the stream of that use by its number, the two wavelengths
# in mm, the waves of a component and the components), and the SHA-256 of its wave
# vectors as numpy computed them where the reference networks were made: numpy 2.4.6
# with its AVX-512 code paths, without which eight of these 144 vectors differ in their
# last digit.
PROBE_EYE, PROBE_STREAM, PROBE_LENGTHS, PROBE_WAVES, PROBE_COMPONENTS = (
    6001,
    51020,
    (0.4, 1.0),
    24,
    6,
)
ENVIRONMENT = "0bd97386fda32fdb3d68f83b52cef665292455ad9a0e70902412f279fecee606"

# What the prototype draws otherwise than the package, as its code has it. The
# wavelengths (mm) of its noise of the lines about the fovea and of its noise of the
# depth of a bed, which has a component for each of the three beds. The salt of its
# sine of a place for the vessel that lies on top at a crossing, and those for the bow
# of a vessel and for the turns, the size and the phase of its swing.
RING_NOISE_LENGTHS = (0.10, 0.40)
DEPTH_NOISE_LENGTHS = (0.06, 0.25)
CROSSING_SALT = 3.0
COURSE_SALTS = (31.0, 32.0, 33.0, 34.0)
# Numbers that stand in the prototype's rule of the bed of the nerve fibre layer: the
# two factors between which it holds the lumen of a capillary, and the share of
# rpc_length that the ellipse of a candidate is long, of which the reach of the bed is
# made.
LUMEN_CLIP = (0.62, 1.45)
ELLIPSE_ALONG = 0.55
# What that rule draws: the candidates of a box, so many per mm^2, from generators that
# are seeded tile by tile under its stream of that bed; the length, the level and the
# lumen of a capillary from its sine of the place of the candidate, with these salts;
# and the waves of the noise by which a capillary swings, with these wavelengths (mm),
# from a generator seeded under the stream after.
CANDIDATES_PER_MM2 = 520.0
CAPILLARY_SALTS = (21.0, 22.0, 23.0)
SWING_LENGTHS = (0.12, 0.5)
# The prototype's rule of that bed numbers what it lays from 0 in a graph of its own;
# the nodes that stand in the field are given to it with numbers from here on, so that
# what it ties to them can be told from what it lays.
_STANDING = 1 << 40

# The modules of the prototype by the names under which they import each other, each
# with its file below the directory.
MODULE_FILES: dict[str, str] = {
    **{
        name: f"proto/{name}.py"
        for name in (
            "hashing",
            "tissue",
            "layers",
            "grow",
            "plan",
            "beds",
            "sprout",
            "bedgrow",
            "wire",
            "field",
            "assemble",
        )
    },
    "interchange": "kit/interchange.py",
}


class Missing(FileNotFoundError):
    """A file of the reference that is not in the data directory."""


class Changed(Exception):
    """A file of the reference whose bytes are not those that were copied."""


def directory() -> Path:
    """The directory of the reference files in the data directory of the package."""
    return reference_data.get_cache_dir() / DIRECTORY


def checksums() -> dict[str, str]:
    """The SHA-256 of every reference file, by its path below the directory."""
    return dict(json.loads(CHECKSUMS.read_text(encoding="utf-8"))["sha256"])


def pinned_parameters() -> dict[str, Any]:
    """The parameters of the capillary beds with which the reference networks were
    built, every one of them by its name (``params.json``): what a build that is held
    against the reference is given, whatever the defaults have become. Every row of the
    node table is drawn (``stems`` is 0)."""
    return dict(json.loads(PARAMETERS.read_text(encoding="utf-8")))


def pinned_layer_parameters() -> dict[str, Any]:
    """The parameters of the layer model with which the package is held against the
    reference networks, every one of them by its name (``layer_params.json``): the
    defaults as they stood when the pattern of the beds was carried into the package,
    whatever they have become."""
    return dict(json.loads(LAYER_PARAMETERS.read_text(encoding="utf-8")))


def read(name: str) -> bytes:
    """The bytes of a reference file, which are the bytes that were copied.

    ``name`` is the path of the file below the directory, as ``checksums.json`` has it.
    A file that is not there raises :class:`Missing`, one with another checksum
    :class:`Changed`, and a name that the record does not have ``ValueError``.
    """
    recorded = checksums()
    if name not in recorded:
        raise ValueError(
            f"{name!r} is no file of the reference: {CHECKSUMS.name} records "
            f"{len(recorded)} files, and this is none of them."
        )
    path = directory() / name
    if not path.is_file():
        raise Missing(
            f"{path} is not there. The reference of the capillary beds is data that is "
            f"not distributed with the package; it belongs in {directory()}."
        )
    data = path.read_bytes()
    found = hashlib.sha256(data).hexdigest()
    if found != recorded[name]:
        raise Changed(
            f"{path} is not the file that was copied: its SHA-256 is {found}, and "
            f"{CHECKSUMS.name} records {recorded[name]}."
        )
    return data


def verified(name: str) -> Path:
    """The path of a reference file whose bytes were held against their checksum."""
    read(name)
    return directory() / name


def missing(names: Iterable[str] | None = None) -> list[str]:
    """Those of the named reference files, or of all, that are not in the directory."""
    names = checksums() if names is None else names
    return [name for name in names if not (directory() / name).is_file()]


def network_files(seed: int, field: str = FIELD) -> list[str]:
    """The four files of a network that the prototype saved, by their names below the
    directory."""
    return [f"networks/eye{seed}_{field}{ending}" for ending in NETWORK_ENDINGS]


def network_prefix(seed: int, field: str = FIELD) -> Path:
    """The beginning of the names of the four files of a network that the prototype
    saved, each of them checked."""
    for name in network_files(seed, field):
        read(name)
    return directory() / "networks" / f"eye{seed}_{field}"


def cached_eye(seed: int) -> tuple[dict[str, Any], pd.DataFrame]:
    """Growth state and node table of an eye of the reference, as the prototype cached
    them: the eye that its network was built on."""
    _check_eye(seed)
    state, nodes = pickle.loads(read(f"cache/eye{seed}.pkl"))
    return state, nodes


def _check_eye(seed: int) -> None:
    """Refuse a seed whose grown eye the reference does not hold."""
    if seed not in REFERENCE_EYES:
        raise ValueError(
            f"The reference holds the grown eyes of the seeds {REFERENCE_EYES}; "
            f"{seed!r} is none of them."
        )


# ----------------------------------------------------------------------------
# the numerical environment
# ----------------------------------------------------------------------------
def environment() -> str:
    """How numpy computes here, as far as the pattern of the beds reads it: the SHA-256
    of the wave vectors of the noise of the probe, x and then y of every component.

    The vectors are computed here as the prototype computes those of a noise, operation
    for operation and by nothing of the package but its hashes, which are whole-number
    arithmetic and the same everywhere: with the share s and the turn t of a wave, two
    hashes, the wavelength is exp(ln a + (ln b - ln a) s) between the lengths a and b,
    and the vector 2 pi / wavelength times the cosine and the sine of 2 pi t. Their last
    digits are those of numpy's exponential, cosine and sine, which it computes with
    other instructions on another processor.
    """
    key = tissue.seed_key(PROBE_EYE)
    shortest, longest = PROBE_LENGTHS
    number = np.arange(PROBE_WAVES, dtype=np.int64)
    digest = hashlib.sha256()
    for component in range(PROBE_COMPONENTS):
        share = tissue.hash01(key, PROBE_STREAM, component, number, 0, any_stream=True)
        turn = tissue.hash01(key, PROBE_STREAM, component, number, 1, any_stream=True)
        length = np.exp(np.log(shortest) + (np.log(longest) - np.log(shortest)) * share)
        angle = 2 * np.pi * turn
        for along in (np.cos(angle), np.sin(angle)):
            digest.update((2 * np.pi / length * along).astype("<f8").tobytes())
    return digest.hexdigest()


def in_reference_environment() -> bool:
    """Whether numpy computes here as it did where the reference networks were made
    (``ENVIRONMENT``). Only there is a run of the prototype its saved network, and the
    eye that the package grows with ``GROWTH_PARAMETERS`` the cached eye in every digit of its
    node table."""
    return environment() == ENVIRONMENT


# ----------------------------------------------------------------------------
# the prototype as modules
# ----------------------------------------------------------------------------
class _Prototype(importlib.abc.MetaPathFinder, importlib.abc.Loader):
    """Gives the interpreter the modules of the prototype by their names, each compiled
    from the text that it is handed and from nothing that lies beside a file."""

    def __init__(self, texts: dict[str, tuple[str, str]]) -> None:
        self._texts = texts

    def find_spec(
        self,
        fullname: str,
        path: Sequence[str] | None,
        target: types.ModuleType | None = None,
    ) -> importlib.machinery.ModuleSpec | None:
        """The module of that name, if the prototype has one."""
        if fullname not in self._texts:
            return None
        origin = self._texts[fullname][0]
        return importlib.util.spec_from_loader(fullname, self, origin=origin)

    def create_module(self, spec: importlib.machinery.ModuleSpec) -> None:
        """Nothing of its own: the module is made as any other."""
        return None

    def exec_module(self, module: types.ModuleType) -> None:
        """Run the text of the module in it."""
        origin, text = self._texts[module.__name__]
        module.__file__ = origin
        lines = text.splitlines(keepends=True)
        linecache.cache[origin] = (len(text), None, lines, origin)
        exec(compile(text, origin, "exec", dont_inherit=True), module.__dict__)


@contextmanager
def prototype(
    changed: dict[str, str] | None = None, only: Iterable[str] | None = None
) -> Iterator[dict[str, types.ModuleType]]:
    """The modules of the prototype by their names, for as long as the block runs.

    Each is compiled anew from its checked file. ``changed`` gives, for the modules it
    names, another text to compile, for a copy with something added. ``only`` names the
    modules that are wanted: they are loaded with those that they import themselves,
    and the block is given these and no others. The modules find each other by their
    plain names (``import sprout``) while the block runs; whatever else has such a name
    is put back afterwards, and a module that the block gave can be used after it. The
    eye of a seed comes from :func:`cached_eye`. The prototype's ``wire`` imports
    ``networkx``, which the package does not require: without it a block that asks for
    every module, or for that one, raises ``ModuleNotFoundError``.
    """
    changed = changed or {}
    wanted = list(MODULE_FILES) if only is None else list(only)
    unknown = sorted((set(changed) | set(wanted)) - set(MODULE_FILES))
    if unknown:
        raise ValueError(
            f"The prototype has no module {unknown}; its modules are {list(MODULE_FILES)}."
        )
    texts = {}
    for name, file in MODULE_FILES.items():
        original = read(file).decode("utf-8")
        origin = str(directory() / file)
        texts[name] = (
            (f"{origin} (changed)", changed[name]) if name in changed else (origin, original)
        )
    finder = _Prototype(texts)
    shadowed = {name: sys.modules.pop(name) for name in texts if name in sys.modules}
    sys.meta_path.insert(0, finder)
    try:
        with np.errstate(all="ignore"):
            for name in wanted:
                importlib.import_module(name)
        modules = {name: sys.modules[name] for name in texts if name in sys.modules}
        for name in ("grow", "plan"):
            if name in modules:
                modules[name].grown = cached_eye
        yield modules
    finally:
        sys.meta_path.remove(finder)
        for name in texts:
            sys.modules.pop(name, None)
        sys.modules.update(shadowed)


def run(
    modules: dict[str, types.ModuleType], seed: int, prefix: Path | None = None
) -> dict[str, Any]:
    """What the prototype makes of the reference field of an eye: its ``assemble.make``,
    which with a ``prefix`` also writes the four files.

    The prototype was written and run with numpy's own settings; a simulation has numpy
    raise where it warned or said nothing, which changes no number, so the run is made
    with numpy reporting nothing.
    """
    with np.errstate(all="ignore"):
        return modules["assemble"].make(seed, CENTRE, SIDE, MARGIN, prefix=prefix)


def substituted(
    seed: int, changed: dict[str, str] | None = None, **functions: Callable[..., Any]
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Nodes and segments of the network that the prototype builds for an eye of the
    reference with functions replaced, as the prototype's own tables.

    A function is named by the module of the prototype that calls it and by its name
    there, as in ``substituted(6001, **{"sprout.chains": chains_of_the_package})``; a
    name that a module imported from another (``field.grow_bed``) is replaced where it
    is called. What is put in the place is an adapter: it translates arguments and
    results and holds no rule. With no function named this is the prototype as it is.

    ``changed`` gives other text for the modules it names, as :func:`prototype` takes
    it: for what the prototype does not call through a module and a name, such as the
    functions that its build of a field defines inside itself. The text then calls a
    name of its module that stands for what the package gives, and that name is
    replaced like any other.

    Raises ``ValueError`` for a seed without a cached eye, for a name that the prototype
    does not have and for a replacement that cannot be called, and ``RuntimeError``
    when a replacement was never called: a run that did not use it has judged nothing.
    """
    _check_eye(seed)
    calls: dict[str, int] = {}
    with prototype(changed) as modules:
        for name, function in functions.items():
            module, _, attribute = name.partition(".")
            if module not in modules or not hasattr(modules[module], attribute):
                raise ValueError(
                    f"The prototype has no {name!r}: a function is named by its module, "
                    f"one of {list(modules)}, and its name there, like 'sprout.chains'."
                )
            if not callable(function):
                raise ValueError(f"What is to stand for {name!r} cannot be called.")
            calls[name] = 0
            setattr(modules[module], attribute, _counted(function, name, calls))
        made = run(modules, seed)
    unused = [name for name, count in calls.items() if count == 0]
    if unused:
        raise RuntimeError(
            f"The run never called what stood for {unused}: the prototype calls these "
            "functions under another name or not at all, and the run has judged nothing "
            "of them."
        )
    return made["nodes"], made["segments"]


def _counted(
    function: Callable[..., Any], name: str, calls: dict[str, int]
) -> Callable[..., Any]:
    """The function, counting under its name how often it is called."""

    @functools.wraps(function)
    def counting(*args: Any, **kwargs: Any) -> Any:
        """Call the function and count the call."""
        calls[name] += 1
        return function(*args, **kwargs)

    return counting


# ----------------------------------------------------------------------------
# what is fed in: the numbers of the prototype where the package draws its own
# ----------------------------------------------------------------------------
def _traits_by_the_names_of_the_package(eye: dict[str, Any]) -> dict[str, float]:
    """The traits that the prototype gave an eye, under the names and in the order of
    ``layers.TRAITS``."""
    superior, inferior = eye["hump_shift"]
    traits = {
        "pit_width": eye["pit_width"],
        "t_crit": eye["t_crit"],
        "pit_floor": eye["pit_floor"],
        "outer_centre": eye["outer_centre"],
        "layer_scale": eye["layer_scale"],
        "nfl_scale": eye["nfl_scale"],
        "hump_shift_superior": superior,
        "hump_shift_inferior": inferior,
        "density": eye["density"],
        **{f"density_bed_{bed}": value for bed, value in enumerate(eye["density_bed"])},
        "lumen": eye["lumen_um"],
        "free_zone": eye["free_zone_um"],
        "blood_flow": eye["blood_flow_ul_min"],
        "ring_phase": eye["outline_phase"],
    }
    if list(traits) != list(TRAITS):
        raise ValueError(
            f"The layer model of the package gives an eye the traits {list(TRAITS)}, and "
            f"the prototype gave its eyes {list(traits)}: the layers of the reference "
            "cannot be made of the one for the other."
        )
    return {name: float(value) for name, value in traits.items()}


class ReferenceLayers(Layers):
    """The layer model of the package for an eye of the reference, with the numbers of
    the prototype where the package draws its own: the traits of the eye, which the
    prototype took from a random generator seeded with the eye, and the two noises, of
    the lines about the fovea and of the depth of a bed, whose waves it took from two
    more. Every rule is the package's; :func:`reference_layers` makes one of a cached
    eye.

    ``prototype_traits`` holds the traits as the prototype has them, with its names:
    what its own functions are given (:func:`reference_nerve_fibre_bed`).
    """

    def __init__(
        self,
        seed: int,
        anat: dict[str, Any],
        engine_params: dict[str, Any],
        params: dict[str, Any] | None = None,
        *,
        any_anatomy: bool = False,
    ) -> None:
        super().__init__(seed, anat, engine_params, params, any_anatomy=any_anatomy)
        with prototype(only=("layers", "tissue", "beds")) as modules:
            noise, streams = modules["tissue"].Noise, modules["beds"].STREAMS
            eye = modules["layers"].eye_traits(self.seed, anat)
        self.prototype_traits = eye
        self.traits = _traits_by_the_names_of_the_package(eye)
        self._noise_streams = {name: int(streams[name]) for name in ("ring", "depth")}
        self._ring = noise(self.seed, streams["ring"], RING_NOISE_LENGTHS)
        self._depth = noise(self.seed, streams["depth"], DEPTH_NOISE_LENGTHS, components=3)

    @whatever_numpy_reports
    def ring_noise(self, x: np.ndarray | float, y: np.ndarray | float) -> np.ndarray:
        """The prototype's noise of the lines about the fovea, at places."""
        x, y = np.broadcast_arrays(np.asarray(x, dtype=float), np.asarray(y, dtype=float))
        return self._ring(x, y)

    @whatever_numpy_reports
    def depth_noise(
        self, bed: int, x: np.ndarray | float, y: np.ndarray | float
    ) -> np.ndarray:
        """The prototype's noise of the depth of the superficial (1), the intermediate
        (2) or the deep bed (3), at places."""
        super().depth_noise(bed, 0.0, 0.0)  # refuses what is no such bed
        x, y = np.broadcast_arrays(np.asarray(x, dtype=float), np.asarray(y, dtype=float))
        return self._depth(x, y, operator.index(bed) - 1)

    def describe(self) -> dict[str, Any]:
        """What tells this model from every other: what the layer model of the package
        says of itself, with the traits that were fed in, and the seeded streams and
        the wavelengths of the two noises that stand for those of the package."""
        described = super().describe()
        described["noises_of_the_prototype"] = {
            "ring": [self._noise_streams["ring"], *RING_NOISE_LENGTHS],
            "depth": [self._noise_streams["depth"], *DEPTH_NOISE_LENGTHS],
        }
        return described


def reference_layers(seed: int, state: dict[str, Any]) -> ReferenceLayers:
    """The layer model with which the package is held against the reference network of
    an eye: that of the package, made of the growth state of the eye with the pinned
    parameters of the layer model, with the prototype's traits and noises in the place
    of its own (:class:`ReferenceLayers`)."""
    try:
        anat, engine = state["anat"], state["params"]
    except (KeyError, IndexError, TypeError):
        raise ValueError(
            "The layers of the reference are made of the growth state of an eye, as "
            f"cached_eye gives it; got {type(state).__name__} without the anatomy and the "
            "parameters of an eye."
        ) from None
    return ReferenceLayers(seed, anat, engine, pinned_layer_parameters())


class ReferencePlan(EyePlan):
    """The plan of the package for an eye of the reference, with the numbers of the
    prototype where the package draws its own. Every rule is the package's.

    The prototype drew the kind of a pathway and the beginning of its collecting venule
    from random generators seeded with the eye, one number per tissue site, and read
    them at the site of the terminal, or, for a terminal without a site, at its row
    number counted round the sites. It took the vessel that lies on top at a crossing
    and the four numbers of the course of a vessel from a sine of the place, and the
    waviness of the tissue from a noise whose waves a seeded generator gave. The first
    two enter through :meth:`_kind_draw` and :meth:`_begin_draws`; the three draws of
    the tissue are replaced whole, and are functions of the last digit of the place at
    which they are asked.

    ``state`` and ``nodes`` are the growth state and the node table of the eye
    (:func:`cached_eye`). Without ``params`` the plan is made with the pinned
    parameters of the beds, and without ``layers`` with :func:`reference_layers` of
    the eye; layers that are no :class:`ReferenceLayers` are refused, because the flow
    of the eye and the edge of its deep bed are traits.
    """

    def __init__(
        self,
        state: dict[str, Any],
        nodes: pd.DataFrame,
        params: dict[str, Any] | None = None,
        layers: Layers | None = None,
        drawn_rule: DrawnRule | None = None,
    ) -> None:
        try:
            seed, sites = operator.index(state["seed"]), len(state["pts"])
        except (KeyError, IndexError, TypeError):
            raise ValueError(
                "A plan of the reference is made of the growth state of an eye, as "
                f"cached_eye gives it; got {type(state).__name__} without the seed and "
                "the tissue sites of an eye."
            ) from None
        if layers is None:
            layers = reference_layers(seed, state)
        if not isinstance(layers, ReferenceLayers):
            raise ValueError(
                "A plan of the reference is made with the layers of the reference "
                f"(reference_layers); got {type(layers).__name__}."
            )
        in_force = bed_params.parameters(pinned_parameters() if params is None else params)
        with prototype(only=("plan", "beds", "tissue")) as modules:
            theirs, beds, noise = modules["plan"], modules["beds"], modules["tissue"].Noise
        self._sites = sites
        self._kind_of_site = {
            ARTERY: np.random.default_rng([seed, theirs.STREAM_FEED]).random(sites),
            VEIN: np.random.default_rng([seed, theirs.STREAM_DRAIN]).random(sites),
        }
        beginnings = np.random.default_rng([seed, theirs.STREAM_VORTEX])
        self._direction_of_site = beginnings.uniform(0, 2 * np.pi, sites)
        self._share_of_site = beginnings.uniform(0.25, 1.0, sites)
        self._sine_of_the_place = beds._hash01
        self._waviness = noise(
            seed, beds.STREAMS["warp"], in_force["warp_lengths"], components=2
        )
        super().__init__(state, nodes, in_force, layers, drawn_rule)

    def _of_site(self, site: np.ndarray, row: np.ndarray) -> np.ndarray:
        """The tissue site at which the prototype reads the numbers of a terminal: its
        own, or for a terminal without one its row number counted round the sites."""
        site, row = np.asarray(site, dtype=np.int64), np.asarray(row, dtype=np.int64)
        return np.where(site >= 0, site, row % self._sites)

    def _kind_draw(self, vtype: np.ndarray, site: np.ndarray, row: np.ndarray) -> np.ndarray:
        """The prototype's number for the kind of each pathway, one per terminal."""
        at = self._of_site(site, row)
        of_arteries, of_veins = self._kind_of_site[ARTERY][at], self._kind_of_site[VEIN][at]
        return np.where(np.asarray(vtype) == ARTERY, of_arteries, of_veins)

    def _begin_draws(
        self, vtype: np.ndarray, site: np.ndarray, row: np.ndarray
    ) -> tuple[np.ndarray, np.ndarray]:
        """The prototype's share and direction of the beginning of the collecting venule
        of each pathway, one pair per terminal; the share as it was drawn."""
        at = self._of_site(site, row)
        return self._share_of_site[at], self._direction_of_site[at]

    def artery_on_top(self, x: np.ndarray, y: np.ndarray) -> np.ndarray:
        """Whether the artery lies above the vein at crossings, as the prototype has
        it: by its sine of the crossing point, which is given as it was computed."""
        x, y = np.broadcast_arrays(np.asarray(x, dtype=float), np.asarray(y, dtype=float))
        temporal, nasal = self.params["artery_on_top"]
        share = np.where(x > self._disc[0], nasal, temporal)
        return self._sine_of_the_place(x, y, CROSSING_SALT) < share

    def warp(self, x: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """The prototype's waviness of the tissue at places: the two components of its
        noise, by which a node is displaced in x and in y."""
        x, y = np.broadcast_arrays(np.asarray(x, dtype=float), np.asarray(y, dtype=float))
        return self._waviness(x, y, 0), self._waviness(x, y, 1)

    def course_draws(self, x: np.ndarray, y: np.ndarray) -> np.ndarray:
        """The prototype's four numbers of the course of a vessel, along the last axis:
        its sine of the middle of the vessel, which is given as it was computed, for
        the bow and for the turns, the size and the phase of the swing."""
        x, y = np.broadcast_arrays(np.asarray(x, dtype=float), np.asarray(y, dtype=float))
        return np.stack(
            [self._sine_of_the_place(x, y, salt) for salt in COURSE_SALTS], axis=-1
        )


def reference_nerve_fibre_bed(request: NerveFibreRequest) -> NerveFibreBed:
    """The bed of the nerve fibre layer that the prototype lays in what a request says
    stands in a field: a generator of that bed, for a build that is held against a
    reference network.

    The prototype's own function is called as its field calls it, with a graph of its
    own to write into, and what it adds to that graph is returned as a bed: the nodes
    and the pieces of its capillaries in the order in which it lays them, and for each
    capillary the tie of its end away from the disc and then that of its end towards
    it, to a node of the superficial bed (role 10), from a feeding node (an arteriole,
    role 2, of the pathway of that node) or to a draining node (a venule, role 3). So
    the rule of ``nerve_fibre.radial_capillaries`` is not what is laid here.

    The request has to be of the reference: its layers :class:`ReferenceLayers`, whose
    traits the prototype's rule reads under its own names, and its ``lumen_clip`` the
    two factors that stand in that rule. The names of the pieces and of the joins are
    new, since the prototype has none: hashes of the 1 um cells of the two ends of
    their capillary and of the number of the piece (from 10) or of the end (4 and 5).
    """
    if not isinstance(request, NerveFibreRequest):
        raise TypeError(
            "reference_nerve_fibre_bed takes what stands in a field as a "
            f"NerveFibreRequest; got {type(request).__name__}."
        )
    layers, params = request.layers, request.params
    if not isinstance(layers, ReferenceLayers):
        raise ValueError(
            "The prototype lays its bed of the nerve fibre layer in the layers of the "
            f"reference (reference_layers); the request has {type(layers).__name__}."
        )
    if tuple(params["lumen_clip"]) != LUMEN_CLIP:
        raise ValueError(
            f"The prototype holds the lumen of a capillary within the factors {LUMEN_CLIP}; "
            f"the request asks for {tuple(params['lumen_clip'])}."
        )
    its_parameters = {
        "rpc_length": (params["rpc_length"], None),
        "rpc_length_range": tuple(params["rpc_length_range"]),
        "rpc_spacing_um": tuple(params["rpc_spacing_um"]),
        "rpc_from_um": layers.params["rpc_from"],
        "rpc_full_um": params["rpc_full_um"],
        "rpc_more": params["rpc_more"],
        "rpc_depth": tuple(params["rpc_depth"]),
        "rpc_join": params["rpc_join"],
        "rpc_reach": params["rpc_reach"],
        "lumen_sd": params["vessel_lumen_sd"],
        "a1": params["a1"],
        "v1": params["v1"],
    }
    reach = (
        0.5 * params["rpc_length_range"][1]
        + params["rpc_join"]
        + ELLIPSE_ALONG * params["rpc_length"]
    )
    x0, x1, y0, y1 = request.box
    feeding, draining, mesh, drawn = (
        request.feeding,
        request.draining,
        request.nodes,
        request.drawn,
    )
    # The prototype's rule reads the feeding and the draining nodes as rows of the node
    # table of the eye and the feeding ones through the twigs of the pathways: here the
    # rows of one table, the feeding nodes first, each the twig of a pathway of its own
    # that has the number of its row.
    fed = len(feeding)
    standing = {
        name: np.r_[feeding[name].to_numpy(kind), draining[name].to_numpy(kind)]
        for name, kind in (("x", float), ("y", float), ("node", np.int64))
    }
    radius = np.asarray(drawn.radius, dtype=float)
    with prototype(only=("field",)) as modules:
        field, beds = modules["field"], modules["beds"]
        pathways = [{"vtype": beds.ARTERY, "twig": [row], "index": row} for row in range(fed)]
        of_the_bed = np.column_stack([mesh["x"].to_numpy(float), mesh["y"].to_numpy(float)])
        superficial = {
            "xy": of_the_bed,
            "lean": mesh["lean"].to_numpy(float),
            "id": _STANDING + mesh["node"].to_numpy(np.int64),
        }
        graph = beds.Net()
        with np.errstate(all="ignore"):
            capillaries = field._radial_capillaries(
                graph,
                layers.seed,
                layers.prototype_traits,
                its_parameters,
                (x0, y0, x1, y1),
                pathways,
                {"x": standing["x"], "y": standing["y"]},
                _STANDING + standing["node"],
                np.asarray(drawn.x, dtype=float),
                np.asarray(drawn.y, dtype=float),
                radius,
                2e3 * radius,
                {"svp": superficial},
                {"svp": cKDTree(of_the_bed) if len(of_the_bed) else None},
                request.lumen,
                fed + np.arange(len(draining), dtype=np.int64),
            )
        arteriole, venule, radial = beds.A1, beds.V1, beds.RPC
    record: dict[str, Any] = {
        "rule": "radial capillaries, as the prototype lays them",
        "capillaries": int(capillaries),
        "nodes": int(graph.count),
        "pieces": 0,
        "joined_ends": 0,
        "fed_ends": 0,
        "drained_ends": 0,
    }
    if graph.count == 0:
        return NerveFibreBed(reach=reach, record=record)

    x, y, depth = (np.concatenate(parts) for parts in (graph.x, graph.y, graph.z))
    laid = {name: np.concatenate(parts) for name, parts in graph.links.items()}
    a, b, role = laid["a"], laid["b"], laid["role"]
    own_a, own_b = a < _STANDING, b < _STANDING
    piece, tie = own_a & own_b, own_a != own_b
    known = np.where(piece, role == radial, np.isin(role, (radial, arteriole, venule)))
    if not ((piece | tie) & known).all():
        raise ValueError(
            "The prototype laid a vessel of its bed of the nerve fibre layer that is "
            "neither a piece of a capillary nor a tie of one to a node that stands."
        )
    # a capillary is laid piece after piece from its end away from the disc, then the
    # tie of that end and the tie of the other
    first = np.flatnonzero(laid["before"][piece] < 0)
    of_piece = np.cumsum(laid["before"][piece] < 0) - 1
    number = np.arange(int(piece.sum())) - first[of_piece]
    last = np.r_[first[1:], int(piece.sum())] - 1
    ends = a[piece][first], b[piece][last]
    of_node = np.empty(graph.count, dtype=np.int64)
    of_node[a[piece]] = of_node[b[piece]] = of_piece
    own = np.where(own_a, a, b)[tie]
    of_tie = of_node[own]
    end = (own == ends[1][of_tie]).astype(np.int64)
    cells = [
        *tissue.cell_names(x[ends[0]], y[ends[0]]),
        *tissue.cell_names(x[ends[1]], y[ends[1]]),
    ]
    stream = tissue.STREAMS["nfl_capillary"]
    piece_names = tissue.hash_u64(
        request.key, stream, *(cell[of_piece] for cell in cells), 10 + number
    )
    tie_names = tissue.hash_u64(
        request.key, stream, *(cell[of_tie] for cell in cells), 4 + end
    )
    if len(np.unique(np.r_[piece_names, tie_names])) != len(piece_names) + len(tie_names):
        raise ValueError(
            "Two capillaries that the prototype laid have both their ends in the same 1 um "
            "cells: their pieces cannot be named apart by the ends of their capillary."
        )
    unit = laid["unit"][tie]
    pathway = np.where(
        unit >= 0, feeding["pathway"].to_numpy(np.int64)[np.maximum(unit, 0)], -1
    )
    tie_role = convert.ROLE_OF[role[tie]].astype(np.int64)
    joins = pd.DataFrame(
        {
            "own": own,
            "node": np.where(own_a, b, a)[tie] - _STANDING,
            "piece": np.full(len(own), -1, dtype=np.int64),
            "share": np.full(len(own), np.nan),
            "first": pd.Series(np.where(own_a[tie], "own", "node"), dtype=object),
            "radius": laid["radius"][tie],
            "role": tie_role,
            "pathway": pathway,
            "name": tie_names,
        }
    )
    record.update(
        pieces=int(piece.sum()),
        joined_ends=int((role[tie] == radial).sum()),
        fed_ends=int((role[tie] == arteriole).sum()),
        drained_ends=int((role[tie] == venule).sum()),
    )
    return NerveFibreBed(
        x=x,
        y=y,
        depth=depth,
        a=a[piece],
        b=b[piece],
        radius=laid["radius"][piece],
        name=piece_names,
        before=laid["before"][piece],
        after=laid["after"][piece],
        joins=joins,
        reach=reach,
        record=record,
    )


@contextmanager
def nerve_fibre_draws_of_the_prototype(seed: int) -> Iterator[dict[str, int]]:
    """For as long as the block runs, the rule of the package for the bed of the nerve
    fibre layer (``nerve_fibre.radial_capillaries``) draws for the eye of ``seed`` the
    numbers of the prototype where it draws its own. The block is given a count: how
    often the rule has asked for each of its three draws so far, under the name of the
    function of ``nerve_fibre`` through which it asks. A rule that no longer draws
    through one of these names would lay a bed of its own numbers without a word, and
    the count of that name stays 0.

    The rule draws through three functions of its module, and each is given the
    prototype's numbers: the candidates of a box with their marks, which the prototype
    took from random generators seeded tile by tile; the length, the level and the
    lumen of a capillary, which it took from its sine of the place of the candidate;
    and the waves of the noise by which a capillary swings, which a seeded generator
    gave. A candidate is then named by its number among those of the box, (0, 0, k),
    where the package names it by its tile: the names of pieces and joins that are made
    in the block are not those of a bed of the package. After the block the rule draws
    as the package has it.
    """
    seed = operator.index(seed)
    key = tissue.seed_key(seed)
    with prototype(only=("tissue", "beds")) as modules:
        its_tissue, its_beds = modules["tissue"], modules["beds"]
    stream = int(its_beds.STREAMS["rpc"])
    asked_last: list[np.ndarray] = []
    asked = {"_candidates": 0, "_capillary_draws": 0, "_swing_waves": 0}

    def refuse_another(eye: np.uint64) -> None:
        """Raise ``ValueError`` where the rule draws for another eye than this one."""
        if eye != key:
            raise ValueError(
                f"The draws of the prototype stand for those of the eye of seed {seed}, "
                "and the rule draws for another eye."
            )

    def candidates(
        eye: np.uint64, box: tissue.Box
    ) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """The prototype's candidates of a box, each named by its number there."""
        refuse_another(eye)
        asked["_candidates"] += 1
        x0, x1, y0, y1 = box
        with np.errstate(all="ignore"):
            places, marks = its_tissue.candidates(
                seed, stream, (x0, y0, x1, y1), CANDIDATES_PER_MM2
            )
        asked_last[:] = [places]
        number = np.arange(len(marks), dtype=np.int64)
        nothing = np.zeros(len(marks), dtype=np.int64)
        return np.column_stack([nothing, nothing, number]), places.copy(), marks.copy()

    def capillary_draws(
        eye: np.uint64, names: np.ndarray
    ) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """The prototype's three numbers of the capillaries of candidates, which are
        named by their number among the candidates that were asked for last."""
        refuse_another(eye)
        asked["_capillary_draws"] += 1
        (places,) = asked_last
        at = places[names[:, 2]]
        with np.errstate(all="ignore"):
            length, level, lumen = (
                its_beds._hash01(at[:, 0], at[:, 1], salt) for salt in CAPILLARY_SALTS
            )
        return length, level, lumen

    def swing_waves(eye: np.uint64) -> tuple[np.ndarray, np.ndarray]:
        """The waves of the prototype's noise of the swing, as the package holds the
        waves of a noise: their vectors (n, 2) and their phases."""
        refuse_another(eye)
        asked["_swing_waves"] += 1
        with np.errstate(all="ignore"):
            ((along_x, along_y, phase),) = its_tissue.Noise(
                seed, stream + 1, SWING_LENGTHS
            ).fields
        return np.column_stack([along_x, along_y]), np.asarray(phase)

    fed = {
        "_candidates": candidates,
        "_capillary_draws": capillary_draws,
        "_swing_waves": swing_waves,
    }
    own = {name: getattr(nerve_fibre, name) for name in fed}
    for name, function in fed.items():
        setattr(nerve_fibre, name, function)
    try:
        yield asked
    finally:
        for name, function in own.items():
            setattr(nerve_fibre, name, function)


def reference_radial_capillaries(request: NerveFibreRequest) -> NerveFibreBed:
    """The bed of the nerve fibre layer that the rule of the package lays in what a
    request says stands in a field, with the prototype's numbers where the rule draws
    its own (:func:`nerve_fibre_draws_of_the_prototype`): a generator of that bed, for a
    build that is held against a reference network with the rule of the package at
    work, where :func:`reference_nerve_fibre_bed` has the prototype's.

    The request has to be of the reference: its layers :class:`ReferenceLayers`, which
    have the traits of the prototype's eye. In the reference fields the two generators
    lay the same capillaries, node for node, and give them other names.
    """
    if not isinstance(request, NerveFibreRequest):
        raise TypeError(
            "reference_radial_capillaries takes what stands in a field as a "
            f"NerveFibreRequest; got {type(request).__name__}."
        )
    if not isinstance(request.layers, ReferenceLayers):
        raise ValueError(
            "The draws of the prototype belong to the layers of the reference "
            f"(reference_layers); the request has {type(request.layers).__name__}."
        )
    with nerve_fibre_draws_of_the_prototype(request.layers.seed) as asked:
        bed = nerve_fibre.radial_capillaries(request)
    # a rule that lays capillaries draws their numbers and the waves of their swing
    drawn = asked["_candidates"] == 1 and (
        bed.record["asked_for"] == 0 or min(asked.values()) == 1
    )
    if not drawn:
        raise RuntimeError(
            "The rule of the bed of the nerve fibre layer did not ask for its draws "
            f"through the three functions that are fed the prototype's numbers: {asked}. "
            "The bed that it laid is not the prototype's."
        )
    return bed


# ----------------------------------------------------------------------------
# the copy
# ----------------------------------------------------------------------------
def copies(
    prototype_directory: Path, kit: Path, measurement: Path, drawn_table: Path
) -> dict[str, Path]:
    """Every reference file that is a copy, by its name below the directory, with the
    file that it is a copy of.

    ``prototype_directory`` holds the prototype's ``proto``, ``networks`` and ``cache``;
    ``kit`` its ``interchange.py``; ``measurement`` the ``report.json`` of the
    measurement of its networks and the solved flows under ``work/flow``;
    ``drawn_table`` is the file ``dissolve.py``.
    """
    origin: dict[str, Path] = {}
    for name, file in MODULE_FILES.items():
        source = kit if name == "interchange" else prototype_directory / "proto"
        origin[file] = source / Path(file).name
    for seed in REFERENCE_EYES:
        origin[f"cache/eye{seed}.pkl"] = prototype_directory / "cache" / f"eye{seed}.pkl"
        for ending in ("_flow.npz", ".json"):
            file = f"combined_{seed}_fovea3{ending}"
            origin[f"measurement/flow/{file}"] = measurement / "work" / "flow" / file
    for seed, field in [(seed, FIELD) for seed in EYES] + [(WIDE_EYE, WIDE_FIELD)]:
        for name in network_files(seed, field):
            origin[name] = prototype_directory / name
    origin["measurement/report.json"] = measurement / "report.json"
    origin["drawn_table/dissolve.py"] = drawn_table
    return origin


def collect(origin: dict[str, Path]) -> None:
    """Copy the reference files into the data directory and record their checksums.

    A file that is there already is left when it has the bytes of its origin, and
    refused when it has others: the reference is copied once and not written over.
    """
    absent = [str(path) for path in origin.values() if not path.is_file()]
    if absent:
        raise FileNotFoundError(f"Not there to be copied: {absent}")
    for name, path in origin.items():
        target = directory() / name
        if target.is_file():
            if target.read_bytes() != path.read_bytes():
                raise Changed(f"{target} is there with other bytes than {path}.")
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, target)
    record_checksums(origin)


def record_checksums(names: Iterable[str]) -> None:
    """Write the SHA-256 of the named files of the directory into ``checksums.json``,
    beside those that it holds of other files."""
    recorded = checksums() if CHECKSUMS.is_file() else {}
    for name in names:
        recorded[name] = hashlib.sha256((directory() / name).read_bytes()).hexdigest()
    text = json.dumps({"sha256": dict(sorted(recorded.items()))}, indent=1)
    CHECKSUMS.write_text(text + "\n", encoding="utf-8")


def main(arguments: Sequence[str] | None = None) -> None:
    """Copy the reference files from where the prototype left them."""
    parser = argparse.ArgumentParser(description=main.__doc__)
    parser.add_argument("prototype", type=Path, help="holds proto/, networks/ and cache/")
    parser.add_argument("kit", type=Path, help="holds the prototype's interchange.py")
    parser.add_argument("measurement", type=Path, help="holds report.json and work/flow/")
    parser.add_argument("drawn_table", type=Path, help="the file dissolve.py")
    given = parser.parse_args(arguments)
    origin = copies(given.prototype, given.kit, given.measurement, given.drawn_table)
    collect(origin)
    print(f"{len(origin)} files in {directory()}; checksums in {CHECKSUMS}")


if __name__ == "__main__":
    main()
