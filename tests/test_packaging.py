"""What setup.py declares must match what the package needs and provides.

An install that lacks a dependency or a data file, or that registers a console script
whose module cannot be imported, fails only for the person who reaches that code path;
these tests fail for everyone instead.
"""

import ast
import importlib
import re
import runpy
import sys
from fnmatch import fnmatch
from pathlib import Path
from typing import Any, Dict, Iterable, List, Set

import click
import pytest
from click.testing import CliRunner

import vivarium_eye_vessels
from vivarium_eye_vessels.vnv import capillary_report

REPOSITORY = Path(__file__).resolve().parent.parent
PACKAGE = Path(vivarium_eye_vessels.__file__).parent
# The package as the repository holds it, which an installed copy is built from.
SOURCE = REPOSITORY / "src" / "vivarium_eye_vessels"

# setup.py calls setup() only when run as a script: this reads its constants.
SETUP = runpy.run_path(str(REPOSITORY / "setup.py"), run_name="setup_constants")

# Import names that differ from the name of the distribution providing them.
DISTRIBUTION_OF = {"PIL": "pillow", "skimage": "scikit-image", "yaml": "pyyaml"}

# Directories of the package whose files are read at run time and are not Python modules.
DATA_DIRECTORIES = ["model_specifications", "vnv/data"]


def normalized(distribution: str) -> str:
    return distribution.lower().replace("_", "-")


def distribution_names(requirements: Iterable[str]) -> Set[str]:
    """Requirement strings such as 'vivarium>=4.1.0' reduced to distribution names."""
    return {
        normalized(re.split(r"[\s<>=!~\[;]", requirement, maxsplit=1)[0])
        for requirement in requirements
    }


def third_party_imports(source_file: Path) -> Set[str]:
    """Distributions a module imports, at any nesting level."""
    modules: Set[str] = set()
    for node in ast.walk(ast.parse(source_file.read_text())):
        if isinstance(node, ast.Import):
            modules.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            modules.add(node.module.split(".")[0])
    modules -= set(sys.stdlib_module_names) | {"vivarium_eye_vessels"}
    return {normalized(DISTRIBUTION_OF.get(module, module)) for module in modules}


def data_files(directory: str) -> List[Path]:
    """The files of a directory of the package source, at any depth, that are not Python's."""
    return sorted(
        path
        for path in (SOURCE / directory).rglob("*")
        if path.is_file() and path.suffix not in (".py", ".pyc")
    )


def in_source_distribution(path: Path) -> bool:
    """Whether MANIFEST.in puts a file of the repository into the sdist."""
    relative = path.relative_to(REPOSITORY).as_posix()
    included = False
    for line in (REPOSITORY / "MANIFEST.in").read_text().splitlines():
        command, *arguments = line.split("#")[0].split() or [""]
        if command == "include":
            included |= any(fnmatch(relative, pattern) for pattern in arguments)
        elif command == "recursive-include":
            within = relative.startswith(f"{arguments[0]}/")
            included |= within and any(fnmatch(path.name, name) for name in arguments[1:])
        elif command == "prune":
            included &= not relative.startswith(f"{arguments[0]}/")
        elif command == "global-exclude":
            included &= not any(fnmatch(path.name, name) for name in arguments)
        elif command:
            raise NotImplementedError(f"MANIFEST.in command this test cannot follow: {line}")
    return included


def in_wheel(path: Path) -> bool:
    """Whether setup.py lists a file of the package source as data of the package that
    holds it."""
    package = ".".join(path.parent.relative_to(SOURCE.parent).parts)
    return any(fnmatch(path.name, name) for name in SETUP["PACKAGE_DATA"].get(package, []))


def test_every_import_is_a_declared_dependency() -> None:
    declared = distribution_names(SETUP["INSTALL_REQUIREMENTS"])
    undeclared: Dict[str, List[str]] = {}
    for source_file in sorted(PACKAGE.rglob("*.py")):
        missing = third_party_imports(source_file) - declared
        if missing:
            undeclared[source_file.relative_to(PACKAGE).as_posix()] = sorted(missing)

    assert not undeclared, (
        f"imports that setup.py does not declare: {undeclared}. "
        "Add them to INSTALL_REQUIREMENTS."
    )


@pytest.mark.parametrize("directory", DATA_DIRECTORIES)
def test_every_data_file_is_packaged(directory: str) -> None:
    files = {path.relative_to(SOURCE).as_posix(): path for path in data_files(directory)}
    assert files, f"{directory} holds no data file"
    left_out = {
        name: [
            where
            for where, packaged in (("sdist", in_source_distribution), ("wheel", in_wheel))
            if not packaged(path)
        ]
        for name, path in files.items()
    }
    left_out = {name: where for name, where in left_out.items() if where}
    assert not left_out, (
        f"data files that are not packaged: {left_out}. The sdist takes what MANIFEST.in "
        "includes, the wheel what PACKAGE_DATA in setup.py lists."
    )
    # the package under test, which may be an installed copy, has them too
    absent = [name for name in files if not (PACKAGE / name).is_file()]
    assert not absent, f"data files that the package under test lacks: {absent}"


def test_the_checks_tell_a_packaged_file_from_one_that_is_not() -> None:
    assert in_source_distribution(REPOSITORY / "python_versions.json")
    assert in_source_distribution(SOURCE / "vnv" / "data" / "new_reference.json")
    assert not in_source_distribution(SOURCE / "vnv" / "data" / "measurements.npz")
    assert not in_source_distribution(REPOSITORY / "docs" / "vnv" / "contact_sheet.json")
    assert in_wheel(SOURCE / "vnv" / "data" / "new_reference.json")
    assert not in_wheel(SOURCE / "vnv" / "data" / "measurements.npz")
    assert not in_wheel(SOURCE / "vnv" / "new_reference.json")


# The commands that the package installs, as the documents name them, and where each
# writes when it is not told where: stated here a second time.
THE_COMMANDS = (
    "vessel_dataset",
    "vnv_blind_panel",
    "vnv_capillary_report",
    "vnv_contact_sheet",
    "vnv_growth_gif",
    "vnv_report",
)
WRITTEN_BY_DEFAULT = {
    "vnv_blind_panel tiles": {"tiles_dir": "blind_panel/tiles", "key_dir": "blind_panel_key"},
    "vnv_capillary_report": {"output_dir": "vnv_capillary_report"},
    "vnv_contact_sheet": {"output_dir": "docs/vnv"},
    "vnv_growth_gif": {"output": "docs/vnv/growth.gif"},
    "vnv_report": {"output_dir": "vnv_report"},
}
# The figures of the documents, which the two commands that draw them write over.
FIGURES = "docs/vnv"


def places_written_by_default(command: Any, name: str) -> Dict[str, Dict[str, str]]:
    """Of a command and of the commands below it: the options that say where it writes
    and that have a default, each with that default."""
    found: Dict[str, Dict[str, str]] = {}
    places = {
        option.name: option.default
        for option in command.params
        if isinstance(option, click.Option)
        and isinstance(option.default, str)
        and ("dir" in option.name or "output" in option.name)
    }
    if places:
        found[name] = places
    for below_name, below in getattr(command, "commands", {}).items():
        found.update(places_written_by_default(below, f"{name} {below_name}"))
    return found


def test_the_commands_are_those_that_the_documents_name() -> None:
    """Six commands, each a line of ``CONSOLE_SCRIPTS`` and each named in the README
    and in the notes for whoever works on the code: one that is left out of
    ``setup.py`` is installed for nobody, and no other test would miss it."""
    assert sorted(SETUP["CONSOLE_SCRIPTS"]) == sorted(THE_COMMANDS)
    for document in ("README.rst", "CLAUDE.md"):
        text = (REPOSITORY / document).read_text(encoding="utf-8")
        for command in THE_COMMANDS:
            assert re.search(rf"(?<![\w.]){command}(?![\w.])", text), (document, command)
    for command, target in SETUP["CONSOLE_SCRIPTS"].items():
        module_name, _, attribute = target.partition(":")
        assert module_name.startswith("vivarium_eye_vessels.") and attribute == "main"
        assert (SOURCE / Path(*module_name.split(".")[1:])).with_suffix(".py").is_file()


def test_a_command_writes_by_default_where_the_repository_does_not_keep_it() -> None:
    """Run from the root of the repository without a word on where to write, a command
    writes into a directory that ``.gitignore`` names, so that a report or the answer
    key of a panel is not committed by mistake. The two commands that draw the figures
    of the documents are the exception, and they alone: they write over ``docs/vnv``."""
    found: Dict[str, Dict[str, str]] = {}
    for script, target in SETUP["CONSOLE_SCRIPTS"].items():
        module_name, _, attribute = target.partition(":")
        command = getattr(importlib.import_module(module_name), attribute)
        found.update(places_written_by_default(command, script))
    assert found == WRITTEN_BY_DEFAULT

    ignored = {
        line.strip()
        for line in (REPOSITORY / ".gitignore").read_text(encoding="utf-8").splitlines()
    }
    of_the_figures = {"vnv_contact_sheet", "vnv_growth_gif"}
    for command, places in found.items():
        for place in places.values():
            if command in of_the_figures:
                assert place == FIGURES or place.startswith(FIGURES + "/"), command
            else:
                assert not place.startswith("docs"), (command, place)
                assert place.split("/")[0] + "/" in ignored, (command, place)
    assert capillary_report.DEFAULT_DIRECTORY == "vnv_capillary_report"
    assert f"{capillary_report.DEFAULT_DIRECTORY}/" in ignored


@pytest.mark.parametrize("script", sorted(SETUP["CONSOLE_SCRIPTS"]))
def test_console_script_starts(script: str) -> None:
    module_name, _, attribute = SETUP["CONSOLE_SCRIPTS"][script].partition(":")
    command = getattr(importlib.import_module(module_name), attribute)

    result = CliRunner().invoke(command, ["--help"])

    assert result.exit_code == 0, result.output
    assert "Usage:" in result.output
