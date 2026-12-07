"""The coordinator's hold of the frozen files after the scores were printed (amendment A25, point 2).

Reads the runs folder of stage S of experiment 3D-1 and changes nothing in it: computes the SHA-256 of every file
that runs/freeze.json names, counts those that have the digest of the freeze, and for each that differs says
whether the freeze's digest is that of the file's first bytes up to the end of a line (a log that gained lines
after the freeze took its digest). Writes its answer as JSON to the file named as the second argument.
"""
import datetime
import hashlib
import json
import pathlib
import sys

runs, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
freeze_bytes = (runs / "freeze.json").read_bytes()
freeze = json.loads(freeze_bytes)
same, differ, missing = 0, [], []
for name, digest in sorted(freeze["files"].items()):
    path = runs / name
    if not path.is_file():
        missing.append(name)
        continue
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() == digest:
        same += 1
        continue
    ends = [0] + [i + 1 for i, byte in enumerate(data) if byte == 10]
    prefix = [end for end in ends if hashlib.sha256(data[:end]).hexdigest() == digest]
    differ.append(
        {
            "file": name,
            "bytes_now": len(data),
            "the_digest_of_the_freeze_is_that_of_its_first_bytes": prefix[0] if prefix else None,
            "lines_after_them": data[prefix[0] :].decode().splitlines() if prefix else None,
        }
    )
named = ("scores.json", "scores_second.json", "scores_second_threshold.json", "trained_out.json", "test_eyes_begun.json")
answer = {
    "what": "the coordinator's hold of the frozen files after the scores were printed (amendment A25, point 2)",
    "held_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    "freeze_json_sha256": hashlib.sha256(freeze_bytes).hexdigest(),
    "freeze_written": freeze.get("written"),
    "files_named_by_the_freeze": len(freeze["files"]),
    "with_the_digest_of_the_freeze": same,
    "missing": missing,
    "differ": differ,
    "named_files": {
        name: {"sha256_now": hashlib.sha256((runs / name).read_bytes()).hexdigest(), "sha256_in_the_freeze": freeze["files"].get(name)}
        for name in named
        if (runs / name).is_file()
    },
    "step_11": {name: (runs / name).exists() for name in ("step_11.json", "scores_step_11.json")},
    "makings": {
        name: hashlib.sha256((runs / "makings" / name).read_bytes()).hexdigest()
        for name in ("making_1.json", "making_2.json")
        if (runs / "makings" / name).is_file()
    },
    "two_scorers": {key: freeze["two_scorers"].get(key) for key in ("numbers_compared", "largest_difference", "agree_to_1e-6", "disagreements", "agree")},
}
out.write_text(json.dumps(answer, indent=1) + "\n")
print(json.dumps({key: answer[key] for key in ("held_utc", "files_named_by_the_freeze", "with_the_digest_of_the_freeze", "missing")}))
for one in differ:
    print(one["file"], one["bytes_now"], one["the_digest_of_the_freeze_is_that_of_its_first_bytes"], one["lines_after_them"])
