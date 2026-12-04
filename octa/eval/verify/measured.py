"""Run a command, write its output to a log, and print exit status, wall time and peak memory of the process.

    python -I measured.py LOG COMMAND [ARGS...]
"""
import resource
import subprocess
import sys
import time

log, cmd = sys.argv[1], sys.argv[2:]
t0 = time.time()
with open(log, "w") as fh:
    code = subprocess.run(cmd, stdout=fh, stderr=subprocess.STDOUT).returncode
peak = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss / 1024
print(f"exit {code}; {time.time() - t0:.0f} s; peak {peak:.0f} MB; log {log}", flush=True)
sys.exit(code)
