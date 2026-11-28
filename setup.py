#!/usr/bin/env python
import json
from pathlib import Path
from typing import Dict, List, Tuple

BASE_DIR = Path(__file__).resolve().parent
PACKAGE_DIR = BASE_DIR / "src" / "vivarium_eye_vessels"

# The constants below are data: tests/test_packaging.py reads them and checks them
# against the imports under src/ and against the modules the console scripts name.

# Everything the package imports directly, and pyarrow, which pandas needs to write
# and read the vessel network as parquet.
INSTALL_REQUIREMENTS = [
    "vivarium>=4.1.0",
    "click",
    "matplotlib",
    "numpy",
    "pandas",
    "pillow",
    "pyarrow",
    "pyyaml",
    "scikit-image",
    "scipy",
]

# pygame is needed only by components/visualizer.py, the interactive viewer of the
# legacy particle model.
VISUALIZER_REQUIREMENTS = ["pygame"]
TEST_REQUIREMENTS = ["pytest"] + VISUALIZER_REQUIREMENTS
# Pinned, so that the formatting CI checks changes only when these lines do.
LINT_REQUIREMENTS = ["black==26.10.1", "isort==9.0.2"]

EXTRA_REQUIREMENTS = {
    "visualizer": VISUALIZER_REQUIREMENTS,
    "test": TEST_REQUIREMENTS,
    "lint": LINT_REQUIREMENTS,
    "dev": TEST_REQUIREMENTS + LINT_REQUIREMENTS,
}

CONSOLE_SCRIPTS = {
    "vnv_growth_gif": "vivarium_eye_vessels.vnv.animate:main",
    "vnv_compare": "vivarium_eye_vessels.vnv.compare:main",
    "vnv_calibrate": "vivarium_eye_vessels.vnv.calibrate:main",
    "vnv_contact_sheet": "vivarium_eye_vessels.vnv.contact_sheet:main",
}


def supported_python_versions() -> List[Tuple[int, ...]]:
    """The interpreters the CI matrix tests, oldest first (python_versions.json)."""
    versions = json.loads((BASE_DIR / "python_versions.json").read_text(encoding="utf-8"))
    return sorted(tuple(int(part) for part in version.split(".")) for version in versions)


if __name__ == "__main__":
    # Imported here so that the constants above can be read without setuptools.
    from setuptools import find_namespace_packages, setup

    about: Dict[str, str] = {}
    exec((PACKAGE_DIR / "__about__.py").read_text(encoding="utf-8"), about)

    python_versions = supported_python_versions()
    oldest, newest = python_versions[0], python_versions[-1]

    setup(
        name=about["__title__"],
        description=about["__summary__"],
        long_description=(BASE_DIR / "README.rst").read_text(encoding="utf-8"),
        long_description_content_type="text/x-rst",
        license=about["__license__"],
        url=about["__uri__"],
        author=about["__author__"],
        author_email=about["__email__"],
        classifiers=[
            f"Programming Language :: Python :: {major}.{minor}"
            for major, minor in python_versions
        ],
        package_dir={"": "src"},
        # Namespace discovery also ships the directories of YAML specifications,
        # which hold no __init__.py.
        packages=find_namespace_packages(where="src"),
        include_package_data=True,
        python_requires=f">={oldest[0]}.{oldest[1]},<{newest[0]}.{newest[1] + 1}",
        install_requires=INSTALL_REQUIREMENTS,
        extras_require=EXTRA_REQUIREMENTS,
        zip_safe=False,
        # Versions come from git tags and carry the commit. Without git metadata (a
        # source archive that is not an sdist) the build still succeeds, as 0.0.0.
        use_scm_version={
            "version_file": "src/vivarium_eye_vessels/_version.py",
            "tag_regex": r"^(?P<prefix>v)?(?P<version>[^\+]+)(?P<suffix>.*)?$",
            "fallback_version": "0.0.0",
        },
        entry_points={
            "console_scripts": [
                f"{name}={target}" for name, target in CONSOLE_SCRIPTS.items()
            ]
        },
    )
