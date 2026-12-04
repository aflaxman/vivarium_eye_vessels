#!/bin/bash
# wait for a process number to end, then run a command (queues wait by number, never by name)
pid=$1; shift
while kill -0 $pid 2>/dev/null; do sleep 2; done
exec "$@"
