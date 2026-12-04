#!/bin/bash
. "$(dirname "$0")/env.sh"
cd "$REVIEW/work"
F="$REVIEW/work/fields"
date -u
$PY "$REVIEW/run/build_field.py" "$F/halo15_eye6001_3mm" 6001 3.0 --halo 1.5 2>&1
PYTHONHASHSEED=0 $PY "$REVIEW/run/build_field.py" "$F/small_h0" 6001 1.5 0.6137 -0.4051 2>&1
PYTHONHASHSEED=4242 $PY "$REVIEW/run/build_field.py" "$F/small_h4242" 6001 1.5 0.6137 -0.4051 2>&1
$PY "$REVIEW/run/build_flow.py" "$F/flow_eye6001_3mm" 2>&1
cmp "$F/small_h0_nodes.parquet" "$F/small_h4242_nodes.parquet" && cmp "$F/small_h0_segments.parquet" "$F/small_h4242_segments.parquet" && cmp "$F/small_h0_layers.npz" "$F/small_h4242_layers.npz" && echo "small field: nodes, segments and layer file byte for byte the same from the two processes"
$PY "$REVIEW/run/c09_compare.py" 2>&1
date -u
