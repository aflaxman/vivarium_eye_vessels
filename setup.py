#!/usr/bin/env python
import json
from pathlib import Path
from typing import Dict, List, Tuple

BASE_DIR = Path(__file__).resolve().parent
PACKAGE_DIR = BASE_DIR / "src" / "vivarium_eye_vessels"

# The constants below are data: tests/test_packaging.py reads them and checks them
# against the imports under src/ and against the modules the console scripts name.

# Everything the package imports directly. pyarrow is needed three times: pandas writes
# and reads the vessel network as parquet with it, and the exchange format of a
# three-dimensional network (retina/interchange.py) and the data set of the OCTA
# instrument (octa/dataset.py) write their tables with it themselves.
# pygame draws the viewer that the default model specification includes; the viewer
# switches itself off where there is no display.
INSTALL_REQUIREMENTS = [
    "vivarium>=4.1.0",
    "click",
    "matplotlib",
    "numpy",
    "pandas",
    "pillow",
    "pyarrow",
    "pygame",
    "pyyaml",
    "scikit-image",
    "scipy",
]

TEST_REQUIREMENTS = ["pytest"]
# Pinned, so that the formatting CI checks changes only when these lines do.
LINT_REQUIREMENTS = ["black==26.10.1", "isort==9.0.2"]

EXTRA_REQUIREMENTS = {
    "test": TEST_REQUIREMENTS,
    "lint": LINT_REQUIREMENTS,
    "dev": TEST_REQUIREMENTS + LINT_REQUIREMENTS,
}

CONSOLE_SCRIPTS = {
    "vessel_dataset": "vivarium_eye_vessels.retina.dataset:main",
    "octa_dataset": "vivarium_eye_vessels.octa.dataset:main",
    "octa_depth_scan": "vivarium_eye_vessels.octa.depth_scan:main",
    "vnv_growth_gif": "vivarium_eye_vessels.vnv.animate:main",
    "vnv_contact_sheet": "vivarium_eye_vessels.vnv.contact_sheet:main",
    "vnv_report": "vivarium_eye_vessels.vnv.report:main",
    "vnv_blind_panel": "vivarium_eye_vessels.vnv.panel:main",
    "vnv_capillary_report": "vivarium_eye_vessels.vnv.capillary_report:main",
}

# The files of the package that are not Python modules, by the package whose directory
# holds them: what it reads at run time, and the text of the notice that goes with the
# presets of octa/presets_noncommercial.py. MANIFEST.in puts the same files into the
# sdist.
PACKAGE_DATA = {
    "vivarium_eye_vessels.model_specifications": ["*.yaml"],
    "vivarium_eye_vessels.octa": ["presets_noncommercial_notice.txt"],
    "vivarium_eye_vessels.vnv.data": ["*.json"],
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
        # Namespace discovery also finds the directories without an __init__.py: the
        # YAML specifications and the JSON reference data of the V&V harness.
        packages=find_namespace_packages(where="src"),
        package_data=PACKAGE_DATA,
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
