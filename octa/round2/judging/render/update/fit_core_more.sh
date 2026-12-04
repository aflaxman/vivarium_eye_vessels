#!/bin/bash
# The joint fit beyond its first grid: a lower overlap constant (AngioVue), a higher CV (Triton), and one
# Weibull variate behind a look instead of three (Triton, PLEX Elite). One process at a time.
cd "$(dirname "$0")"
WAIT_MINUTES=2 ./run.sh fit_core_angiovue_3mm fit_core.py angiovue_3mm b=0.10 cv=0.53,0.60
WAIT_MINUTES=2 ./run.sh fit_core_triton_3mm fit_core.py triton_3mm b=0.40 cv=0.47
WAIT_MINUTES=2 ./run.sh fit_core_triton_3mm fit_core.py triton_3mm pairs=1 b=0.50,0.40 cv=0.35,0.41,0.47,0.53
WAIT_MINUTES=2 ./run.sh fit_core_plex_3mm fit_core.py plex_3mm pairs=1 b=0.55,0.44 cv=0.24,0.30,0.35,0.41
