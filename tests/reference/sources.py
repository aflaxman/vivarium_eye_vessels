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
built (:func:`pinned_parameters`).

The prototype's code is run from these files and from nowhere else. :func:`prototype`
compiles each module from the bytes that were checked, never from a compiled file beside
them, and gives it the eye of a seed from the checked cache, so that nothing is unpickled
and nothing is run that the record does not name; a run writes nothing into the
directory. :func:`substituted` is such a run with functions of the package in the place
of functions of the prototype.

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

from vivarium_eye_vessels.retina import tissue
from vivarium_eye_vessels.vnv import reference_data

DIRECTORY = "capillary_reference"
CHECKSUMS = Path(__file__).with_name("checksums.json")
PARAMETERS = Path(__file__).with_name("params.json")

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
    eye that the package grows the cached eye in every digit of its node table."""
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
def prototype(changed: dict[str, str] | None = None) -> Iterator[dict[str, types.ModuleType]]:
    """The modules of the prototype by their names, for as long as the block runs.

    Each is compiled anew from its checked file. ``changed`` gives, for the modules it
    names, another text to compile, for a copy with something added. The modules find
    each other by their plain names (``import sprout``) while the block runs; whatever
    else has such a name is put back afterwards. The eye of a seed comes from
    :func:`cached_eye`. The prototype imports ``networkx``, which the package does not
    require: without it the block raises ``ModuleNotFoundError``.
    """
    changed = changed or {}
    unknown = sorted(set(changed) - set(MODULE_FILES))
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
            modules = {name: importlib.import_module(name) for name in texts}
        modules["grow"].grown = modules["plan"].grown = cached_eye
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
    seed: int, **functions: Callable[..., Any]
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Nodes and segments of the network that the prototype builds for an eye of the
    reference with functions replaced, as the prototype's own tables.

    A function is named by the module of the prototype that calls it and by its name
    there, as in ``substituted(6001, **{"sprout.chains": chains_of_the_package})``; a
    name that a module imported from another (``field.grow_bed``) is replaced where it
    is called. What is put in the place is an adapter: it translates arguments and
    results and holds no rule. With no function named this is the prototype as it is.

    Raises ``ValueError`` for a seed without a cached eye, for a name that the prototype
    does not have and for a replacement that cannot be called, and ``RuntimeError``
    when a replacement was never called: a run that did not use it has judged nothing.
    """
    _check_eye(seed)
    calls: dict[str, int] = {}
    with prototype() as modules:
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
