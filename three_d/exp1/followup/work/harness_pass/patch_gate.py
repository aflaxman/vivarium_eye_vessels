"""Scratch: the edits of harness/gate.py of the second pass, applied once."""
import sys
from pathlib import Path

p = Path(sys.argv[1])
s = p.read_text()


def swap(old, new, count=1):
    global s
    assert s.count(old) == count, (s.count(old), old[:80])
    s = s.replace(old, new)


swap('''1. the protocol, its helper files and its addenda have the digests that are fixed;
   (1b) the table of the volume maker names every addendum in force by its digest, and
   the cache was made with that table as it stands (addendum 1, E);
''', '''1. the protocol, its helper files and its addenda have the digests that are fixed;
   (1b) the table of the volume maker names every addendum in force by its digest
   (addendum 1, E), and the cache was made by the maker as it stands, code and table:
   the cache's list, every row of its index and the ``physics`` inside every cached
   volume that is not of a test eye hold the maker's digest (first gate, fault 7);
''')
swap('''4. the 3D network and the 2D network train on one eye for 100 steps and their loss falls;
''', '''4. the 3D network (arm R, and arm R0 on a scan with tails and a scan without) and the
   2D network train on one eye for 100 steps and their loss falls;
''')
swap('''7. the tube fields beside the training eyes: class voxels and voxels with any lumen;
8. (the whole gate only) the checks C1 to C4 on the six scans of eye 6006 in each family,
   by ``volumes/run_checks.py``, and C5 in a copy of the directories without ``truth/``;
9. printed for the report, with no rule reading it (addendum 1, E.3): the share of bytes
   equal to 0 in the training volumes of R, the commoner kind among the K voxels and the
   K2 pixels of eye 6006, and the Dice of "every A-scan marked" on the three 2D labels.

The whole gate passes only if every step passes. ``--few`` cannot open the queue: its
file says ``few_volumes_only`` and the queue refuses it.
''', '''7. the tube fields beside the training eyes: class voxels and voxels with any lumen,
   and the count that decides the word "anatomy" (protocol, 2.8): the mean of the tube
   fields 7001 to 7006, and of the five that train arm N, against the mean of the five
   training eyes;
8. the checks C1 to C4 on the six scans of eye 6006 in each family, by the maker's own
   ``volumes/run_checks.py``, as addendum 1 restates them (B.6, E.3): fixed, random and
   held pass C1 to C4; as built fails C1, C2, C3 (by its second half) and C4 in every
   scan; the volume of every scan made here has the bytes of the cached volume of that
   scan (first gate, fault 7); and C5 for every family, in a copy of the maker without
   the truth beside it (``--few``: on the scans of eye 6006 that the few volumes hold);
9. printed for the report, with no rule reading it (addendum 1, E.3): the share of bytes
   equal to 0 in the training volumes of R, the commoner kind among the K voxels and the
   K2 pixels of eye 6006, and the Dice of "every A-scan marked" on the three 2D labels.

The whole gate passes only if every step passes. ``--few`` cannot open the queue: its
file says ``few_volumes_only`` and the queue refuses it. ``gate.json`` names the
addenda in force, the maker's digest and the digests of the cache's list and index; the
queue holds each against what stands when it starts.
''')
swap('''import argparse
import ast
import json
import os
''', '''import argparse
import ast
import csv
import hashlib
import importlib.util
import json
import os
''')
swap('''CHECKS = ("C1", "C2", "C3", "C4")
FORMED = ("fixed", "random", "held")
MOST_FROM_THE_EYES = 0.10
''', '''CHECKS = ("C1", "C2", "C3", "C4")
FORMED = ("fixed", "random", "held")
CONTROL = "as_built"
MOST_FROM_THE_EYES = 0.10
CLASS_VOXELS_BY_THE_COUNT_OF_VERSION_2 = 117774
''')

# ---- step 1b
start = s.index("def step_maker_table() -> dict[str, Any]:")
end = s.index("def step_selftest() -> dict[str, Any]:")
s = s[:start] + '''def index_rows(root: Path) -> dict[str, dict[str, str]]:
    """The rows of a cache's index by the name of their file; none without an index."""
    path = root / "index.csv"
    if not path.exists():
        return {}
    with open(path, newline="") as handle:
        return {row["file"]: row for row in csv.DictReader(handle)}


def step_maker_table() -> dict[str, Any]:
    """The table of the volume maker (``volumes/families.json``) names every addendum in
    force by its digest (addendum 1, E), and the cache was made by the maker as it stands
    now, code and table (first gate, fault 7): the cache's list holds the maker's digest,
    every row of its index holds it and says that the table was the file, and so does the
    ``physics`` inside every cached volume that is not of a test eye. A file of a test
    eye is tied by its row and by the digest of its bytes (step 3): the gate opens none."""
    root = places.cache_root()
    not_named = places.addenda_the_table_does_not_name()
    now = places.maker_digest()
    listed = root / "digests.json"
    of_cache = json.loads(listed.read_text()) if listed.exists() else {}
    rows = index_rows(root)
    by_another = sorted(
        name
        for name, row in rows.items()
        if row.get("maker_sha256") != now["maker_sha256"]
        or row.get("table_is_the_file") != "True"
    )
    says_otherwise = []
    for name, row in sorted(rows.items()):
        if int(row["field"]) in places.EYES_TEST or not (root / name).exists():
            continue
        with np.load(root / name, allow_pickle=False) as held:
            physics = json.loads(str(held["physics"]))
        if (
            physics.get("maker_sha256") != now["maker_sha256"]
            or physics.get("table_is_the_file") is not True
        ):
            says_otherwise.append(name)
    return {
        "passes": not not_named
        and of_cache.get("families_table_sha256") == now["table_sha256"]
        and of_cache.get("maker") == now
        and bool(rows)
        and not by_another
        and not says_otherwise,
        "addenda_in_force_that_the_table_does_not_name": not_named,
        "maker_as_it_stands": now,
        "maker_when_the_cache_was_made": of_cache.get("maker"),
        "table_sha256": now["table_sha256"],
        "table_sha256_when_the_cache_was_made": of_cache.get("families_table_sha256"),
        "volumes_in_the_index": len(rows),
        "rows_of_the_index_by_another_maker": by_another,
        "volumes_whose_physics_names_another_maker": says_otherwise,
    }


''' + s[end:]

# ---- step 3
swap('''    found["passes"] = not wrong and not missing and (few or places.READY.exists())
    found["digests_file_sha256"] = places.sha256_of(path)
    return found
''', '''    rows = index_rows(root)
    not_as_listed = sorted(
        name for name, row in rows.items() if listed["files"].get(name) != row["sha256"]
    )
    found["rows_of_the_index_with_another_digest_than_the_list"] = not_as_listed
    found["passes"] = (
        not wrong and not missing and not not_as_listed and (few or places.READY.exists())
    )
    found["digests_file_sha256"] = places.sha256_of(path)
    found["index_sha256"] = (
        places.sha256_of(root / "index.csv") if (root / "index.csv").exists() else None
    )
    return found
''')

# ---- step 4: arm R0 on a scan with tails and one without
swap('''    for arm in ("R", "2D-V"):
        run = out / f"{arm}_trial"
        code, tail = torch_python(
            ["train.py", arm, "0", "--steps", str(TRIAL_STEPS), "--fields", str(TRIAL_EYE)]
            + ["--scans", ",".join(str(q) for q in cached), "--out", str(run)],
            out / f"opened_train_{arm}.json",
        )
''', '''    without_tails = sorted(
        int(path.stem.split("_q")[1])
        for path in (places.cache_root() / "volumes" / places.NO_TAIL).glob(
            f"field{TRIAL_EYE}_q*.npz"
        )
    )
    scans_of = {"R": cached, "2D-V": cached}
    # arm R0 reads the random scan at an even q and the scan without tails at an odd q
    mix = [q for q in cached if q not in places.NO_TAIL_SCANS][:1] + without_tails[:1]
    if len(mix) == 2:
        scans_of["R0"] = sorted(mix)
    else:
        found["R0"] = "not tried: the cache holds no scan with and none without tails of the eye"
        found["passes"] = few_volumes_only()
    for arm, scans in scans_of.items():
        run = out / f"{arm}_trial"
        code, tail = torch_python(
            ["train.py", arm, "0", "--steps", str(TRIAL_STEPS), "--fields", str(TRIAL_EYE)]
            + ["--scans", ",".join(str(q) for q in scans), "--out", str(run)],
            out / f"opened_train_{arm}.json",
        )
''')
swap('''            "parameters": record["parameters"],
            "seconds_a_step_median": record["seconds_a_step_median"],
            "scans": cached,
        }
        found["passes"] = found["passes"] and last < first
    return found
''', '''            "parameters": record["parameters"],
            "seconds_a_step_median": record["seconds_a_step_median"],
            "scans": scans,
            "files": [entry["file"] for entry in record["files"]],
        }
        found["passes"] = found["passes"] and last < first
    return found


def few_volumes_only() -> bool:
    listed = places.cache_root() / "digests.json"
    return bool(listed.exists() and json.loads(listed.read_text()).get("few_volumes_only"))
''')

# ---- step 7
start = s.index('''    eyes = [v["class_voxels"] for f, v in rows.items() if int(f) in places.EYES_TRAIN]''')
end = s.index("def step_c5(")
s = s[:start] + '''    found: dict[str, Any] = {"passes": True, "fields": rows}
    groups = root / "tubes" / "groups.json"
    if groups.exists():
        found["table"] = json.loads(groups.read_text())
    found.update(anatomy_count(rows))
    return found


def anatomy_count(rows: dict[str, dict[str, int]]) -> dict[str, Any]:
    """The count that decides the word "anatomy" for R against N (protocol, 2.8): the
    mean number of class voxels of the tube fields against that of the training eyes
    6001 to 6005, within 10 %. Both means of the tube fields are held against it: the
    six fields 7001 to 7006 ("the tube fields" of 2.8) and the five that train arm N
    (7001 to 7005). The word may be used when both lie within the 10 %. No tube field is
    made again for it, and no number of 2.8 moves."""

    def mean_of(fields: tuple[int, ...]) -> float | None:
        held = [rows[str(f)]["class_voxels"] for f in fields if str(f) in rows]
        return float(np.mean(held)) if len(held) == len(fields) else None

    six = places.TUBES_TRAIN + (places.TUBE_THRESHOLD,)
    eyes, of_six, of_five = (
        mean_of(places.EYES_TRAIN),
        mean_of(six),
        mean_of(places.TUBES_TRAIN),
    )
    found: dict[str, Any] = {
        "training_eyes_counted": sum(str(f) in rows for f in places.EYES_TRAIN),
        "tube_fields_counted": sum(str(f) in rows for f in six),
        "mean_class_voxels": {
            "training_eyes_6001_to_6005": eyes,
            "tube_fields_7001_to_7006": of_six,
            "tube_fields_7001_to_7005": of_five,
            "training_eyes_by_the_count_of_version_2": CLASS_VOXELS_BY_THE_COUNT_OF_VERSION_2,
        },
    }
    if eyes is None or of_six is None or of_five is None:
        found["the_word_anatomy_may_be_used_for_R_against_N"] = (
            "not said: not every training eye and tube field is in this cache"
        )
        return found
    apart = {"7001_to_7006": of_six / eyes - 1.0, "7001_to_7005": of_five / eyes - 1.0}
    inside = {name: bool(abs(value) <= MOST_FROM_THE_EYES) for name, value in apart.items()}
    found["mean_class_voxels_of_the_tube_fields_over_the_eyes_less_1"] = {
        name: round(value, 4) for name, value in apart.items()
    }
    found["within_10_percent_of_the_training_eyes"] = inside
    found["the_word_anatomy_may_be_used_for_R_against_N"] = all(inside.values())
    found["fields_are"] = "matched" if all(inside.values()) else "not matched"
    return found


''' + s[end:]

# ---- steps 8: C5 and the checks
start = s.index("def step_c5(")
end = s.index("def frozen() -> dict[str, Any]:")
s = s[:start] + '''def checks_of_the_maker() -> Any:
    """The maker's own checks (``volumes/checks.py``), loaded from its folder."""
    spec = importlib.util.spec_from_file_location(
        "checks_of_the_maker", places.VOLUMES_CODE / "checks.py"
    )
    if spec is None or spec.loader is None:
        raise ImportError("volumes/checks.py cannot be loaded.")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


C5_PROGRAM = """
import json, os, sys
opened = []
def note(event, args):
    if event == "open" and args and isinstance(args[0], (str, bytes, os.PathLike)):
        opened.append(os.path.abspath(os.fsdecode(args[0])))
sys.addaudithook(note)
import volumes
eye = volumes.open_eye({prefix!r})
found = {{"digests": {{f: volumes.digests(volumes.scan(eye, f, {q}, with_chain=False))
                      for f in volumes.FAMILIES}}}}
found["loaded"] = [str(getattr(m, "__file__", "") or "") for m in list(sys.modules.values())]
found["opened"] = sorted(set(opened))
print(json.dumps(found))
"""


def step_c5(rows: list[dict[str, Any]], out: Path, q: int = 0) -> dict[str, Any]:
    """C5 by the maker's own check, for every family of the maker: (a) the text of the
    volume maker imports nothing of the truth, and a run of it loads no module from the
    directory of the truth and opens no file in it; (b) scan ``q`` of eye 6006 made
    again, in a copy of the maker that has no ``truth/`` directory beside it, has the
    digests of the first run (``rows``: the volume and the noise-free tail)."""
    env = child_env()
    env["PYTHONPATH"] = str(places.INSTRUMENT_SRC)
    copy = out / "c5_copy"
    shutil.rmtree(copy, ignore_errors=True)
    (copy / "volumes").mkdir(parents=True)
    for name in ("volumes.py", "families.json"):
        shutil.copy(places.VOLUMES_CODE / name, copy / "volumes" / name)
    (copy / "protocol").mkdir()
    shutil.copy(places.PROTOCOL, copy / "protocol" / "protocol.md")
    program = C5_PROGRAM.format(prefix=str(places.network_prefix(places.EYE_THRESHOLD)), q=q)
    again = subprocess.run(
        ["nice", "-n", "15", places.PYTHON_INSTRUMENT, "-B", "-c", program],
        cwd=copy / "volumes",
        env=env,
        capture_output=True,
        text=True,
        timeout=1800,
    )
    if again.returncode != 0:
        shutil.rmtree(copy, ignore_errors=True)
        return {"passes": False, "output": again.stderr[-1500:]}
    second = json.loads(again.stdout.strip().splitlines()[-1])
    first = {row["family"]: row["digests"] for row in rows if row["q"] == q}
    checks = checks_of_the_maker()
    source = (places.VOLUMES_CODE / "volumes.py").read_text()
    by_family = {
        family: checks.c5(
            source, second["loaded"], second["opened"], first.get(family), digests
        )
        for family, digests in second["digests"].items()
    }
    not_made_first = sorted(set(second["digests"]) - set(first))
    shutil.rmtree(copy, ignore_errors=True)
    one = next(iter(by_family.values()))
    return {
        "passes": bool(by_family)
        and not not_made_first
        and all(found["passes"] for found in by_family.values()),
        "scan": q,
        "families": sorted(by_family),
        "families_without_a_first_run": not_made_first,
        "passes_a": all(found["passes_a"] for found in by_family.values()),
        "same_digests_without_the_truth_directory": {
            family: found["same_digests_without_the_truth"]
            for family, found in by_family.items()
        },
        "imports_of_the_truth_in_volumes_py": one["imports_of_the_truth"],
        "imports_by_a_name_made_at_run_time": one["imports_by_a_name_made_at_run_time"],
        "modules_loaded_from_truth": one["modules_loaded_from_the_truth"],
        "files_opened_in_truth": one["files_opened_in_the_truth"],
        "files_opened_by_the_second_run": len(second["opened"]),
    }


def verdict_of_the_checks(rows: list[dict[str, Any]]) -> dict[str, Any]:
    """What the gate asks of C1 to C4 (addendum 1, B.6 and E.3), from the rows of the
    maker's ``run_checks.py``, which holds every scan to the checks as the addendum
    restates them: fixed, random and held pass C1 to C4 in every scan; as built fails
    C1, C2, C3 and C4 in every scan, and C3 by its second half (the exact zeros below
    the zones). The scans without tails of arm R0 are printed beside and not asked: they
    are scans of the random family with the tail weight 0."""
    by_family: dict[str, dict[str, list[bool]]] = {}
    by_part: dict[str, dict[str, list[bool]]] = {}
    for row in rows:
        for check in CHECKS:
            by_family.setdefault(row["family"], {}).setdefault(check, []).append(
                bool(row["passes"][check])
            )
        for part, passed in row.get("passes_by_part", {}).items():
            by_part.setdefault(row["family"], {}).setdefault(part, []).append(bool(passed))
    not_made = [family for family in FORMED + (CONTROL,) if family not in by_family]
    formed_pass = not not_made and all(
        all(by_family[family][check]) for family in FORMED for check in CHECKS
    )
    as_built_fails = {
        check: CONTROL in by_family and not any(by_family[CONTROL][check]) for check in CHECKS
    }
    second_half = by_part.get(CONTROL, {}).get("C3ii", [])
    as_built_fails["C3 by its second half"] = bool(second_half) and not any(second_half)
    return {
        "passes": bool(formed_pass and all(as_built_fails.values())),
        "scans": len(rows),
        "families_not_made": not_made,
        "passes_by_family_and_check": by_family,
        "passes_by_family_and_part": by_part,
        "fixed_random_held_pass_C1_to_C4": bool(formed_pass),
        "as_built_fails_in_every_scan": as_built_fails,
        "the_first_half_of_C3_alone_would_pass_as_built_in_scans": int(
            sum(by_part.get(CONTROL, {}).get("C3i", []))
        ),
        "scans_without_tails_pass_printed_and_not_asked": by_family.get(places.NO_TAIL),
    }


def cached_against_made(rows: list[dict[str, Any]], whole: bool) -> dict[str, Any]:
    """The checks are on the volumes that are trained on (first gate, fault 7): the
    volume of every scan of eye 6006 that the checks made has the SHA-256 of the bytes of
    the cached volume of that scan. With ``whole`` every volume of eye 6006 that the
    experiment needs must have been made and held so."""
    same: dict[str, bool] = {}
    for row in rows:
        path = places.volume_path(places.EYE_THRESHOLD, row["family"], row["q"])
        if not path.exists():
            continue
        with np.load(path, allow_pickle=False) as held:
            digest = hashlib.sha256(np.ascontiguousarray(held["volume"]).tobytes()).hexdigest()
        same[f"{row['family']}_q{row['q']}"] = digest == row["digests"]["volume"]
    needed = [
        f"{row['family']}_q{row['q']}"
        for row in places.needed_volumes()
        if row["field"] == places.EYE_THRESHOLD
    ]
    not_held = [name for name in needed if name not in same] if whole else []
    return {
        "passes": bool(same) and all(same.values()) and not not_held,
        "cached_volumes_held_against_the_scans_made": len(same),
        "with_other_bytes": sorted(name for name, equal in same.items() if not equal),
        "needed_and_not_held": not_held,
    }


def step_checks(out: Path, few: bool = False) -> dict[str, Any]:
    """C1 to C4 on the scans of eye 6006 in every family of the maker
    (``volumes/run_checks.py``: the six scans; with ``few`` the scans of which the cache
    holds a volume), the cached volumes against the scans made, and C5."""
    target = out / "checks_eye6006.json"
    env = child_env()
    env["PYTHONPATH"] = str(places.INSTRUMENT_SRC)
    scans: tuple[int, ...] = places.SCANS
    if few:
        scans = tuple(
            sorted(
                {
                    int(path.stem.split("_q")[1])
                    for path in (places.cache_root() / "volumes").glob(
                        f"*/field{places.EYE_THRESHOLD}_q*.npz"
                    )
                }
            )
        )
        if not scans:
            return {"passes": False, "why": "the cache holds no scan of eye 6006"}
    done = subprocess.run(
        ["nice", "-n", "15", places.PYTHON_INSTRUMENT, "-B", "run_checks.py", str(target)]
        + [str(places.EYE_THRESHOLD), ",".join(str(q) for q in scans)],
        cwd=places.VOLUMES_CODE,
        env=env,
        capture_output=True,
        text=True,
        timeout=3600,
    )
    if done.returncode != 0:
        return {"passes": False, "exit": done.returncode, "output": done.stderr[-1500:]}
    rows = json.loads(target.read_text())
    found = verdict_of_the_checks(rows)
    without_a_piece: dict[str, list[float]] = {}
    for row in rows:
        share = row["counts"].get("share_of_gathered_signal_in_sources_without_a_piece")
        if share is not None:
            without_a_piece.setdefault(row["family"], []).append(round(float(share), 4))
    found["scans_of_eye_6006"] = list(scans)
    found["cached_volumes_are_the_scans_checked"] = cached_against_made(rows, not few)
    found["C5"] = step_c5(rows, out, scans[0])
    found["passes"] = bool(
        found["passes"]
        and found["cached_volumes_are_the_scans_checked"]["passes"]
        and found["C5"]["passes"]
    )
    found["share_of_gathered_signal_in_sources_without_a_piece"] = without_a_piece
    found["file"] = str(target)
    return found


''' + s[end:]

swap('''        "protocol.md": places.sha256_of(places.PROTOCOL),
        "addenda": places.addenda_in_force(),
''', '''        "protocol.md": places.sha256_of(places.PROTOCOL),
        "addenda": places.addenda_in_force(),
        "maker": places.maker_digest(),
''')
swap('''    if not few:
        step("8 C1 to C5 on eye 6006", lambda: step_checks(places.GATE))
''', '''    step(
        "8 C1 to C5 on eye 6006" + (" (the scans that the few volumes hold)" if few else ""),
        lambda: step_checks(out if few else places.GATE, few),
    )
''')
swap('''        "addenda_in_force": steps["1 protocol and addenda"]["addenda_in_force"],
        "cache_digests_sha256": steps["3 digests of the cache"].get("digests_file_sha256"),
''', '''        "addenda_in_force": steps["1 protocol and addenda"]["addenda_in_force"],
        "maker_sha256": places.maker_digest()["maker_sha256"],
        "cache_digests_sha256": steps["3 digests of the cache"].get("digests_file_sha256"),
        "cache_index_sha256": steps["3 digests of the cache"].get("index_sha256"),
''')
p.write_text(s)
print("patched")
