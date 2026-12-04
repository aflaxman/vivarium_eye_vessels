#!/bin/sh
# run one script of this folder with the folder on the path, isolated (-I), at low priority:  sh run.sh SCRIPT.py ARGS
D=$(dirname "$0"); S="$1"; shift
exec nice -n 15 "$D/../venv/bin/python" -I -c "import sys, runpy; sys.path.insert(0, '$D'); sys.argv = ['$S'] + sys.argv[1:]; runpy.run_path('$D/$S', run_name='__main__')" "$@"
