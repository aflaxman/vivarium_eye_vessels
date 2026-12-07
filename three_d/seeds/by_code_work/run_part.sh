#!/bin/bash
# runs one part script and the check of all parts
W=$(dirname "$(readlink -f "$0")")
/opt/vev/bin/python -I -B -c "import sys; sys.path.insert(0, '$W'); import runpy; runpy.run_path('$W/$1', run_name='__main__')" && /opt/vev/bin/python -I -B "$W/build.py" "${@:2}"
