#!/bin/bash
# stop_mine.sh SCRIPT ...: ends my own background runs of these scripts (python processes alone)
for s in "$@"; do for p in $(ps -eo pid,comm,args | awk -v s="$s" '$2 ~ /^python/ && index($0, "-B " s " ") {print $1}'); do echo "stops $p"; kill "$p"; done; done
