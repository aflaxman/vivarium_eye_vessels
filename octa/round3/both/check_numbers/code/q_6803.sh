#!/bin/bash
# task 3a: eye 6803, 4 mm about (0.5, 0), states G and A (the patch about (1.5, 2.0) mm)
source "$(dirname "$0")/qlib.sh"
say "build eye 6803 m4 G, A"
build G 6803 m4; build A 6803 m4
say "build eye 6803 m4 done"
