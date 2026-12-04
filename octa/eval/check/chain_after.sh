#!/bin/bash
# wait until a marker line is in a log, then run a command (keeps the audit to one training process)
log=$1; marker=$2; shift 2
until grep -q "$marker" "$log" 2>/dev/null; do sleep 5; done
exec "$@"
