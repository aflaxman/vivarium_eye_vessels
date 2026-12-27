"""Make the reference again from the source files of the generator.

The reference lies in a data directory, and a data directory can be lost. Of its files
the thirteen source files are the ones that nothing makes: the eleven modules of the
generator (``proto/``), its ``kit/interchange.py`` and ``drawn_table/dissolve.py``
(``reference/__init__.py`` says where they are kept). With them in the data directory,
and the package installed, this module makes again what is not there of the rest::

    python -m reference.remake

run from ``tests``, where ``networkx`` is installed (the generator needs it). In this
order, because each step reads what the one before it made:

``cache/``
    the three eyes of the reference, grown by the package and kept as the generator
    keeps an eye: growth state without its random generator, and node table;
``networks/``
    the generator's own run for the eyes 6001 to 6008 as fields of 3 mm at the fovea
    and for eye 6001 as a field of 6 mm, four files each; the eyes that are not cached
    are grown by the package for the run;
``stages/``
    the stage records of the three eyes (:mod:`~reference.record_stages`).

A file that is there is left as it is and never written over, and a network of which
some of the four files are there and others not is refused. The SHA-256 of every file
that is made is written into ``checksums.json``, and the module says of each whether
that is the checksum that was recorded before. The eyes, the tables of the networks and
the stage records have the recorded bytes where numpy computes as it did when the
reference was made (``sources.in_reference_environment``) and the libraries that write
the files are those of that time; elsewhere growth turns a last digit into another
course of a capillary, the networks are other networks, and the reference is another
one, whose checksums are then the record. The description of a network holds the
seconds and the memory that its run took and has other bytes after every run.

What this module cannot make is the measurement of the networks:
``measurement/report.json`` and the flows under ``measurement/flow/`` were made by code
that is not among the source files, and the tests that read them are skipped without
them.
"""

from __future__ import annotations

import argparse
import pickle
from collections.abc import Callable, Sequence
from typing import Any

import numpy as np
import pandas as pd
from reference import record_stages, sources

from vivarium_eye_vessels.retina import network, plexus

Eye = tuple[dict[str, Any], pd.DataFrame]

# The fields of the reference networks by their names in the files: the side in mm of
# each, and the eyes that have it.
FIELDS: dict[str, tuple[float, tuple[int, ...]]] = {
    sources.FIELD: (sources.SIDE, sources.EYES),
    sources.WIDE_FIELD: (6.0, (sources.WIDE_EYE,)),
}


def source_files() -> list[str]:
    """The files of the reference that nothing makes again, by their names below the
    directory: the modules of the generator and the rule for what a network draws."""
    return [*sources.MODULE_FILES.values(), "drawn_table/dissolve.py"]


def grown_as_the_generator_keeps_it(seed: int) -> Eye:
    """The eye of a seed, grown by the package with the numbers of the engine that the
    reference was grown with: its growth state without the random generator of the engine, and
    its node table, as the generator caches an eye."""
    state = plexus.run(seed, sources.GROWTH_PARAMETERS)
    table = network.vessel_network(state, seed)
    state = dict(state)
    state.pop("rng", None)
    return state, table


def _said(name: str, before: str | None, after: str) -> str:
    """What is said of a file that was made: whether its checksum is the one that was
    recorded before."""
    if before is None:
        return f"made {name}: no checksum was recorded for it before"
    if before == after:
        return f"made {name}: the bytes that were recorded"
    return f"made {name}: other bytes than were recorded: its checksum is recorded anew"


def _made(names: Sequence[str], say: Callable[[str], None]) -> None:
    """Record the checksums of files that were made and say whether each is the one
    that was recorded before."""
    before = sources.checksums()
    sources.record_checksums(names)
    after = sources.checksums()
    for name in names:
        say(_said(name, before.get(name), after[name]))


def remake(say: Callable[[str], None] = print) -> list[str]:
    """Make the files of ``cache/``, ``networks/`` and ``stages/`` that are not in the
    data directory, record their checksums, and return their names. Nothing that is
    there is written over.

    Raises ``reference.sources.Missing`` when a source file is not there and
    ``reference.sources.Changed`` when one has other bytes than were recorded, and
    ``ValueError`` for a network of which only some files are there.
    """
    for name in source_files():
        sources.read(name)
    here = "as" if sources.in_reference_environment() else "otherwise than"
    say(f"numpy computes here {here} where the reference was made")
    made: list[str] = []

    for seed in sources.REFERENCE_EYES:
        name = f"cache/eye{seed}.pkl"
        target = sources.directory() / name
        if target.is_file():
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        with open(target, "wb") as file:
            pickle.dump(grown_as_the_generator_keeps_it(seed), file)
        _made([name], say)
        made.append(name)

    eyes: dict[int, Eye] = {}

    def eye_of(seed: int) -> Eye:
        """The cached eye where the reference caches one, and else the eye that the
        package grows, grown once."""
        if seed in sources.REFERENCE_EYES:
            return sources.cached_eye(seed)
        if seed not in eyes:
            eyes[seed] = grown_as_the_generator_keeps_it(seed)
        return eyes[seed]

    absent = []
    for field, (side, seeds) in FIELDS.items():
        for seed in seeds:
            names = sources.network_files(seed, field)
            there = [(sources.directory() / name).is_file() for name in names]
            if any(there) and not all(there):
                raise ValueError(
                    f"Of the four files of the network of eye {seed}, {field}, some are in "
                    f"{sources.directory() / 'networks'} and others are not; a network is "
                    "made whole or not at all."
                )
            if not any(there):
                absent.append((seed, field, side, names))
    if absent:
        (sources.directory() / "networks").mkdir(parents=True, exist_ok=True)
        with sources.prototype() as generator:
            for module in ("grow", "plan"):
                generator[module].grown = eye_of
            for seed, field, side, names in absent:
                prefix = sources.directory() / "networks" / f"eye{seed}_{field}"
                with np.errstate(all="ignore"):
                    generator["assemble"].make(
                        seed, sources.CENTRE, side, sources.MARGIN, prefix=prefix
                    )
                _made(names, say)
                made += names

    for seed in sources.REFERENCE_EYES:
        name = record_stages.record_name(seed)
        if not (sources.directory() / name).is_file():
            before = sources.checksums().get(name)
            record_stages.main([str(seed)])
            say(_said(name, before, sources.checksums()[name]))
            made.append(name)
    return made


def main(arguments: Sequence[str] | None = None) -> None:
    """Make what is absent of the reference from the source files of the generator."""
    argparse.ArgumentParser(description=main.__doc__).parse_args(arguments)
    made = remake()
    print(
        f"{len(made)} files made in {sources.directory()}; checksums in {sources.CHECKSUMS}"
    )


if __name__ == "__main__":
    main()
