"""Run the copies of both makings as the harness runs a making (print_scores.run_making):
a process of its own, started in the folder of its file, at nice 15 with two threads,
``-B <file> --runs <runs> --out <out>``. Holds that it ends with exit code 0, that what it
wrote is what the same making gives in memory, and that it left every file of the made-up
runs directory and of its own folder as it was.
"""

import gzip, hashlib, json, os, shutil, subprocess, sys, time
import tools

PATH = tools.HERE / "as_the_harness.json"


def held_so_far():
    return json.loads(PATH.read_text()) if PATH.exists() else {}


CASES = [case for case in sys.argv[1:] if f"{case}.b" not in held_so_far()]
inside = json.load(gzip.open(tools.HERE / "outputs.json.gz", "rt"))


def digests(folder):
    return {
        p.relative_to(folder).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in sorted(folder.rglob("*"))
        if p.is_file()
    }


found = {}
for case in CASES:
    runs = tools.HERE / "work" / case
    subprocess.run(
        [
            "nice",
            "-n",
            "15",
            tools.PYTHON,
            "-B",
            str(tools.RECORDS / "make_records.py"),
            case,
            str(runs),
        ],
        check=True,
        capture_output=True,
        timeout=300,
    )
    for making in ("a", "b"):
        file = tools.HERE / making / "read.py"
        out = tools.HERE / "work" / f"{case}.{making}.json"
        before = digests(runs), digests(file.parent)
        env = dict(os.environ, OMP_NUM_THREADS="2", MKL_NUM_THREADS="2")
        began = time.time()
        code = subprocess.call(
            [
                "nice",
                "-n",
                "15",
                tools.PYTHON,
                "-B",
                str(file),
                "--runs",
                str(runs),
                "--out",
                str(out),
            ],
            cwd=file.parent,
            env=env,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.STDOUT,
            timeout=300,
        )
        after = digests(runs), digests(file.parent)
        given = json.loads(out.read_text()) if out.exists() else None
        found[f"{case}.{making}"] = {
            "exit_code": code,
            "seconds": round(time.time() - began, 1),
            "keys": list(given) if given else None,
            "same_as_in_memory": given is not None
            and not tools.differences(given, inside[making][case]),
            "left_the_records_and_its_folder_as_they_were": before == after,
        }
        out.unlink(missing_ok=True)
    shutil.rmtree(runs)
    kept_now = held_so_far()
    kept_now.update(found)
    PATH.write_text(json.dumps(kept_now, indent=1) + "\n")
held = held_so_far()
print(
    len(held),
    "runs held;",
    sum(
        1
        for v in held.values()
        if v["exit_code"] == 0
        and v["same_as_in_memory"]
        and v["left_the_records_and_its_folder_as_they_were"]
    ),
    "as they should be",
)
