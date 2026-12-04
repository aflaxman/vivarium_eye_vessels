`setup.py` gets an entry point with the package that builds its module: `octa_dataset` with package 10,
`vnv_octa_fit` with package 9, `vnv_octa_report` with package 11 (none exists in the built core, and
`tests/test_packaging.py` starts every console script that is declared, so none is declared before its
module is there). The package gains no data file (presets and policies are code), so `PACKAGE_DATA` and
`MANIFEST.in` do not change; every dependency of 1.1 is a declared requirement already.
