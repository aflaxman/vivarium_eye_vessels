"""What setup.py declares must match what the package needs and provides.

An install that lacks a dependency, or that registers a console script whose
module cannot be imported, fails only for the person who reaches that code path;
these tests fail for everyone instead.
"""

import ast
import importlib
import re
import runpy
import sys
from pathlib import Path
from typing import Dict, Iterable, List, Set

import pytest
from click.testing import CliRunner

import vivarium_eye_vessels

REPOSITORY = Path(__file__).resolve().parent.parent
PACKAGE = Path(vivarium_eye_vessels.__file__).parent

# setup.py calls setup() only when run as a script: this reads its constants.
SETUP = runpy.run_path(str(REPOSITORY / "setup.py"), run_name="setup_constants")

# Import names that differ from the name of the distribution providing them.
DISTRIBUTION_OF = {"PIL": "pillow", "skimage": "scikit-image", "yaml": "pyyaml"}

# Modules that may import from an extra instead of the core requirements.
OPTIONAL_IMPORTS = {"components/visualizer.py": "visualizer"}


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


def test_every_import_is_a_declared_dependency() -> None:
    core = distribution_names(SETUP["INSTALL_REQUIREMENTS"])
    undeclared: Dict[str, List[str]] = {}
    for source_file in sorted(PACKAGE.rglob("*.py")):
        module = source_file.relative_to(PACKAGE).as_posix()
        allowed = set(core)
        if module in OPTIONAL_IMPORTS:
            extra = SETUP["EXTRA_REQUIREMENTS"][OPTIONAL_IMPORTS[module]]
            allowed |= distribution_names(extra)
        missing = third_party_imports(source_file) - allowed
        if missing:
            undeclared[module] = sorted(missing)

    assert not undeclared, (
        f"imports that setup.py does not declare: {undeclared}. Add them to "
        "INSTALL_REQUIREMENTS, or to an extra that OPTIONAL_IMPORTS grants the module."
    )


@pytest.mark.parametrize("script", sorted(SETUP["CONSOLE_SCRIPTS"]))
def test_console_script_starts(script: str) -> None:
    module_name, _, attribute = SETUP["CONSOLE_SCRIPTS"][script].partition(":")
    command = getattr(importlib.import_module(module_name), attribute)

    result = CliRunner().invoke(command, ["--help"])

    assert result.exit_code == 0, result.output
    assert "Usage:" in result.output
