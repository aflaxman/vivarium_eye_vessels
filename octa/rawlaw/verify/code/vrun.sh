#!/bin/sh
# run one script of this folder isolated (-I), with this folder (and nothing else of the project) on the path, at low priority
#   sh vrun.sh SCRIPT.py ARGS
D=$(cd "$(dirname "$0")" && pwd); S="$1"; shift
exec nice -n 15 "$D/../../venv/bin/python" -I -c "import sys, runpy; sys.path.insert(0, '$D'); sys.argv = ['$S'] + sys.argv[1:]; runpy.run_path('$D/$S', run_name='__main__')" "$@"
