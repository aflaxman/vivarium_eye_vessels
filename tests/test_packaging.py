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

# Directories of the package with files that are not Python modules: what the package
# reads at run time, and beside the modules of the OCTA instrument the text file with the
# notice that three of its presets carry.
DATA_DIRECTORIES = ["model_specifications", "octa", "vnv/data"]
# The module of the presets that carry a notice, and the text file with that notice.
MODULE_UNDER_THE_NOTICE = "octa/presets_noncommercial.py"
NOTICE_FILE = "octa/presets_noncommercial_notice.txt"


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


def test_every_data_file_lies_in_a_directory_that_is_checked() -> None:
    """A file of the package that is no Python module lies in one of the data
    directories, where the test above holds that it is packaged. The subpackages that
    hold code alone have no such file, and the OCTA instrument has one: the notice of
    three of its presets."""
    checked = {path for directory in DATA_DIRECTORIES for path in data_files(directory)}
    elsewhere = sorted(
        path.relative_to(SOURCE).as_posix()
        for path in data_files("")
        if path not in checked
        and "__pycache__" not in path.parts
        and not path.name.startswith(".")
    )

    assert not elsewhere, (
        f"files of the package that no packaging check sees: {elsewhere}. A directory "
        "with files that the package reads is named in DATA_DIRECTORIES of this test, in "
        "PACKAGE_DATA of setup.py and in MANIFEST.in."
    )


def test_the_notice_of_the_presets_is_shipped_beside_their_module() -> None:
    """The presets that carry a notice are held in a module of their own, and the notice
    stands a second time in a text file beside it. Both go where the package goes: into
    the sdist, into the wheel, and into the package under test, which may be an
    installed copy."""
    module, notice = SOURCE / MODULE_UNDER_THE_NOTICE, SOURCE / NOTICE_FILE
    assert module.is_file() and notice.is_file() and module.parent == notice.parent
    assert notice in data_files("octa")

    assert in_source_distribution(module) and in_source_distribution(notice)
    assert in_wheel(notice)
    # a module goes into the wheel with its package, which setup.py finds by its
    # directory: the file is a module of a package that has its __init__.py
    assert (module.parent / "__init__.py").is_file()
    assert SETUP["PACKAGE_DATA"]["vivarium_eye_vessels.octa"] == [notice.name]
    for shipped in (MODULE_UNDER_THE_NOTICE, NOTICE_FILE):
        assert (PACKAGE / shipped).is_file(), shipped
    # the checks do not take the file for packaged by its kind: another text file
    # beside it is in neither
    other = notice.with_name("another_notice.txt")
    assert not in_source_distribution(other) and not in_wheel(other)


def test_the_checks_tell_a_packaged_file_from_one_that_is_not() -> None:
    assert in_source_distribution(REPOSITORY / "python_versions.json")
    assert in_source_distribution(SOURCE / "vnv" / "data" / "new_reference.json")
    assert not in_source_distribution(SOURCE / "vnv" / "data" / "measurements.npz")
    assert not in_source_distribution(REPOSITORY / "docs" / "vnv" / "contact_sheet.json")
    assert in_wheel(SOURCE / "vnv" / "data" / "new_reference.json")
    assert not in_wheel(SOURCE / "vnv" / "data" / "measurements.npz")
    assert not in_wheel(SOURCE / "vnv" / "new_reference.json")


def test_the_command_of_the_octa_data_sets_is_declared() -> None:
    """The module that writes OCTA data sets is a command of the package, and what it
    imports from outside the package is declared: the test of the console scripts
    starts it, and the test of the imports reads it, with every other module."""
    assert (
        SETUP["CONSOLE_SCRIPTS"]["octa_dataset"] == "vivarium_eye_vessels.octa.dataset:main"
    )
    module = PACKAGE / "octa" / "dataset.py"
    assert module in sorted(PACKAGE.rglob("*.py"))
    needed = third_party_imports(module)
    assert {"click", "numpy", "pandas", "pillow", "pyarrow", "pyyaml"} <= needed
    assert needed <= distribution_names(SETUP["INSTALL_REQUIREMENTS"])
    # the command says what it writes and how a data set is closed
    result = CliRunner().invoke(
        getattr(importlib.import_module("vivarium_eye_vessels.octa.dataset"), "main"),
        ["--help"],
    )
    assert result.exit_code == 0, result.output
    for option in (
        "--eyes",
        "--presets",
        "--fields",
        "--networks",
        "--no-finish",
        "--finish",
    ):
        assert option in result.output, option
    assert "OUTPUT_DIRECTORY" in result.output
    # every data set holds the networks of its scenes: there is no option to keep them
    assert "--keep-networks" not in result.output


def test_the_truth_in_depth_adds_no_requirement_no_script_and_no_data_file() -> None:
    """The two modules of the truth in depth of an OCTA data set compute with what the
    package required before them, and the command of the data sets writes it: the
    package has no requirement, no console script and no data file more for it. The
    rule of the tubes computes with numpy alone; the truth of a scene reads tables with
    pandas and counts the vessels that lie through each other on the graph of a network
    with the search trees and the shortest ways of scipy, with which the instrument
    computed before."""
    rule, of_a_scene = SOURCE / "octa" / "tubes.py", SOURCE / "octa" / "truth.py"
    assert rule.is_file() and of_a_scene.is_file()
    assert third_party_imports(rule) == {"numpy"}
    assert third_party_imports(of_a_scene) == {"numpy", "pandas", "scipy"}
    declared = distribution_names(SETUP["INSTALL_REQUIREMENTS"])
    assert {"numpy", "pandas", "scipy"} <= declared
    before = [SOURCE / "octa" / f"{module}.py" for module in ("acquire", "randomise")]
    assert all("scipy" in third_party_imports(module) for module in before)
    writing = (SOURCE / "octa" / "dataset.py").read_text(encoding="utf-8")
    assert "truth.volume(" in writing and "truth.shown(" in writing
    of_the_instrument = [
        script
        for script, entry in SETUP["CONSOLE_SCRIPTS"].items()
        if entry.startswith("vivarium_eye_vessels.octa.")
    ]
    assert of_the_instrument == ["octa_dataset", "octa_depth_scan"]
    assert data_files("octa") == [SOURCE / NOTICE_FILE]


# The commands that the package installs, as the documents name them, and where each
# writes when it is not told where: stated here a second time.
THE_COMMANDS = (
    "octa_dataset",
    "octa_depth_scan",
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
    """Seven commands, each a line of ``CONSOLE_SCRIPTS`` and each named in the README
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
