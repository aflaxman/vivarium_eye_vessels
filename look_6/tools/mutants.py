"""mutants.py TREE MUTANTS.py [JOBS] : takes one rule after another out of a copy of TREE and runs the tests that hold it. MUTANTS.py has a list MUTANTS of (name, file under src/vivarium_eye_vessels, old text, new text, test file(s), more pytest arguments). Prints which tests fail, and SURVIVED where none does."""
import os, runpy, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
tree, jobs = os.path.abspath(sys.argv[1]), int(sys.argv[3]) if len(sys.argv) > 3 else 3
mutants = runpy.run_path(sys.argv[2])["MUTANTS"]
only = os.environ.get("ONLY")


def one(m):
    name, file, old, new, tests, more = m
    at = tempfile.mkdtemp(prefix="mut_", dir="/dev/shm")
    try:
        shutil.copytree(f"{tree}/src", f"{at}/src", ignore=shutil.ignore_patterns("__pycache__", "*.egg-info"))
        os.symlink(f"{tree}/tests", f"{at}/tests_of_the_tree")
        p = f"{at}/src/vivarium_eye_vessels/{file}"
        text = open(p, encoding="utf-8").read()
        if text.count(old) != 1: return name, f"NOT APPLIED: {text.count(old)} times in {file}"
        open(p, "w", encoding="utf-8").write(text.replace(old, new))
        env = {**os.environ, "PYTHONPATH": f"{at}/src", "SDL_VIDEODRIVER": "dummy", "OMP_NUM_THREADS": "1"}
        r = subprocess.run([sys.executable, "-B", "-m", "pytest", "-q", "-x" if os.environ.get("FIRST") else "-q", "-p", "no:cacheprovider", f"--basetemp={at}/pt", *[f"{tree}/tests/{t}" for t in tests.split()], *more], cwd=at, env=env, capture_output=True, text=True, timeout=float(os.environ.get("LIMIT", 900)))
        failed = [l.split("::", 1)[1].split(" - ")[0] for l in r.stdout.splitlines() if l.startswith(("FAILED", "ERROR")) and "::" in l]
        last = r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr[-300:]
        if r.returncode == 0: return name, "SURVIVED: " + last
        return name, f"{len(failed)} fail: " + ", ".join(failed[:4]) + ("" if failed else " ?? " + last)
    except subprocess.TimeoutExpired:
        return name, "killed by the time limit"
    finally:
        shutil.rmtree(at, ignore_errors=True)


with ThreadPoolExecutor(jobs) as pool:
    for name, said in pool.map(one, [m for m in mutants if not only or only in m[0]]): print(f"{name:55s} {said}", flush=True)
