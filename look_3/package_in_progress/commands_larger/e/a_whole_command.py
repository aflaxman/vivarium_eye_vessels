"""The whole command, octa_dataset OUT --eyes 12, once and a second time: seconds by the clock, the peak of its process, the megabytes of its files and the
seconds that it notes itself.   a_whole_command.py"""
import json
import os
import resource
import shutil
import subprocess
import sys
import time
from pathlib import Path

out = Path("/dev/shm/larger_f/camera/a_run")
shutil.rmtree(out, ignore_errors=True)
script = "import sys; from vivarium_eye_vessels.octa.dataset import main; main(sys.argv[1:])"
for time_no in (1, 2):
    before = {path: path.stat().st_mtime_ns for path in out.rglob("*") if path.is_file()}
    began = time.time()
    ran = subprocess.run([sys.executable, "-B", "-c", script, str(out), "--eyes", "12"], capture_output=True, text=True, env=os.environ)
    files = [path for path in out.rglob("*") if path.is_file()]
    changed = sum(before.get(path) != path.stat().st_mtime_ns for path in files)
    print(
        f"run {time_no}: exit {ran.returncode}, {time.time() - began:.0f} s, load {os.getloadavg()[0]:.1f}, peak of a child so far "
        f"{resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss / 1024:.0f} MB, {sum(path.stat().st_size for path in files) / 1e6:.1f} MB in {len(files)} files, {changed} written",
        flush=True,
    )
    if ran.returncode:
        print(ran.stderr[-1500:])
for path in sorted((out / "times").glob("*")):
    print(path.name, json.loads(path.read_text()) if path.suffix == ".json" else path.read_text()[:600])
readme = (out / "README.md").read_text(encoding="utf-8")
print(len(readme), "characters of README")
Path("/dev/shm/larger_f/camera/README_of_a_run.md").write_text(readme, encoding="utf-8")
shutil.rmtree(out)
