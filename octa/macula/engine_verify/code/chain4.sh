#!/bin/bash
# after the reports: the OCTA step, then the tests of the development branch against its patched copy
V=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/engine_verify
$V/code/octa_step.sh
$V/code/chain3.sh
