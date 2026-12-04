#!/bin/bash
# After the measures: cost of the forms, tests of version 2, version 1's tests on version 2, the experiments' tables.
cd "$(dirname "$0")"
WAIT_MINUTES=3 ./run.sh direct_closed direct_closed.py real angiovue_3mm triton_3mm plex_3mm
WAIT_MINUTES=3 ./run.sh cost cost_update.py
WAIT_MINUTES=3 ./run.sh test_v2 test_v2.py
WAIT_MINUTES=3 ./run.sh test_v1_on_v2 run_v1_tests.py
WAIT_MINUTES=3 ./run.sh experiments run_v1_experiments.py
WAIT_MINUTES=3 ./run.sh test_update_final test_update.py
