#!/bin/bash
# the first eye: build its six networks and keep them until the measuring code is there
source "$(dirname "$0")/qlib.sh"
eye=$1
say "build eye $eye"
for st in D A G; do build $st $eye f6; done
for st in D A G; do build $st $eye f3; done
say "build eye $eye done"
