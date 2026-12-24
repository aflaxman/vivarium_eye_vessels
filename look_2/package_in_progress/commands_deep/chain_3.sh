#!/bin/bash
# chain_3.sh: behind chain_2: the test files that were changed since they were run, or never run on the last code
S=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad
W=$S/capillary_look/package_v2/deep/work_d
while pgrep -f "work_d/chain_2.sh" > /dev/null; do sleep 5; done
say() { echo "$(date -u +%H:%M:%S) $1" >> $W/out/chain_3.txt; }
: > $W/out/chain_3.txt
$W/t.sh tests/test_retina_capillaries_side_trees.py tests/test_retina_side_trees.py tests/test_retina_crowns.py tests/test_retina_lines.py --durations=12 > $W/out/tests_field_whole.txt 2>&1; say "the four files of the side trees"
$W/t.sh tests/test_packaging.py tests/test_shipped_specifications.py tests/test_vasculature_component.py tests/test_vessel_visualizer.py tests/test_documents.py tests/test_retina_bed_modules.py tests/test_retina_bed_params.py tests/test_retina_capillaries.py tests/test_retina_places.py tests/test_retina_fields.py tests/test_retina_drawn_table.py tests/test_retina_wiring.py tests/test_retina_tissue.py tests/test_retina_layers.py > $W/out/tests_rest.txt 2>&1; say rest
say END
