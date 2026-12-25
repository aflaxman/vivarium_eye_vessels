#!/bin/bash
# after.sh DONE_FILE COMMAND ... : waits for a file, then runs a command
cd /dev/shm/look2; until [ -e "$1" ]; do sleep 3; done; shift; "$@"
