"""What a run touched, from its strace log (every system call that takes a file name, all its processes)."""
import json, re, sys
from collections import Counter, defaultdict
from pathlib import Path

V = Path(__file__).resolve().parent.parent
OCTA = V.parent.parent.parent
EVAL = OCTA / "eval"
R3 = str(OCTA / "research/repos/octa-frnet/dataset/OCTA500_3M")
R6 = str(OCTA / "research/repos/octa-frnet/dataset/OCTA500_6M")
LINE = re.compile(r'^(\d+)\s+(\w+)\((.*)\)\s+=\s+(-?\d+)(.*)$')
PATH = re.compile(r'"((?:[^"\\]|\\.)*)"')
out = {}
for log in sorted((V / "logs").glob("strace__*.txt")):
    calls = Counter()
    octa = defaultdict(Counter)   # (part, kind) -> syscall counts, by result
    octa_opened = defaultdict(set)
    test_touch = []
    runs_touch, results_touch, restricted_touch, giarratano_touch, six_touch = [], [], [], [], []
    runs_dev, written, dirs_listed, eval_other = Counter(), Counter(), Counter(), Counter()
    unparsed = 0
    for line in log.read_text(errors="replace").splitlines():
        m = LINE.match(line)
        if not m:
            if "resumed" in line or "unfinished" in line or "+++" in line or "---" in line:
                continue
            unparsed += 1
            continue
        pid, call, args, ret, rest = m.groups()
        calls[call] += 1
        ok = int(ret) >= 0
        paths_ = PATH.findall(args)
        if call == "execve":
            paths_ = paths_[:1]
        flags = args
        for p in paths_:
            if not p.startswith("/"):
                continue
            if p.startswith(R3):
                rel = p[len(R3):].strip("/").split("/")
                part = rel[0] if rel and rel[0] else "(the folder itself)"
                number = Path(rel[-1]).stem if len(rel) == 3 else None
                octa[(part, "file" if len(rel) == 3 else "folder")][f"{call} {'ok' if ok else 'ENOENT' if 'ENOENT' in rest else 'failed'}"] += 1
                if call in ("openat", "open") and ok:
                    octa_opened[part].add("/".join(rel[1:]))
                if part == "test":
                    test_touch.append((call, "/".join(rel), "ok" if ok else rest.strip()[:40], "O_DIRECTORY" in flags))
            elif p.startswith(R6):
                six_touch.append((call, p[len(R6):], ok))
            elif p == str(EVAL / "runs") or p.startswith(str(EVAL / "runs") + "/"):
                runs_touch.append((call, p[len(str(EVAL)):], "ok" if ok else rest.strip()[:40], "O_DIRECTORY" in flags))
            elif p.startswith(str(EVAL / "results")):
                results_touch.append((call, p[len(str(EVAL)):], ok))
            elif p.startswith(str(OCTA / "restricted")):
                restricted_touch.append((call, p[len(str(OCTA)):], ok))
            elif p.startswith(str(OCTA / "data" / "giarratano_edinburgh")):
                giarratano_touch.append((call, p[len(str(OCTA)):], ok))
            elif p.startswith(str(EVAL / "runs_dev")):
                if call in ("openat", "open") and ok:
                    runs_dev[p[len(str(EVAL)) + 1:]] += 1
            if call in ("openat", "open") and ok and ("O_WRONLY" in flags or "O_RDWR" in flags or "O_CREAT" in flags) and not p.startswith(("/dev/", "/proc/")):
                written[p.replace(str(V), "verify").replace(str(OCTA), "octa")] += 1
            if call in ("openat", "open") and ok and "O_DIRECTORY" in flags and p.startswith(str(OCTA)):
                dirs_listed[p[len(str(OCTA)) + 1:]] += 1
            if call in ("rename", "unlink", "mkdir") and p.startswith(str(OCTA)):
                eval_other[f"{call} {p.replace(str(V), 'verify').replace(str(OCTA), 'octa')} -> {'ok' if ok else rest.strip()[:30]}"] += 1
    test_kinds = Counter((c, r, d) for c, _, r, d in test_touch)
    test_names = sorted({n for _, n, _, _ in test_touch})
    numbers = sorted({Path(n).stem for n in test_names if Path(n).stem.isdigit()})
    out[log.name] = {
        "lines_not_parsed": unparsed, "calls": dict(calls),
        "OCTA500_3M_by_part": {f"{k[0]} {k[1]}": dict(v) for k, v in sorted(octa.items())},
        "OCTA500_3M_files_opened": {part: {"files": len(v), "first": sorted(v)[:2], "last": sorted(v)[-2:]} for part, v in sorted(octa_opened.items())},
        "test_folder": {"calls": {f"{c} -> {r}{' (as a directory)' if d else ''}": k for (c, r, d), k in test_kinds.items()}, "names_asked_for": len(test_names),
                        "numbers_asked_for": [numbers[0], numbers[-1]] if numbers else [], "any_number_of_the_test_part_10451_to_10500": any(10451 <= int(x) <= 10500 for x in numbers),
                        "any_call_that_succeeded": any(r == "ok" for _, _, r, _ in test_touch)},
        "eval_runs": Counter(f"{c} {p} -> {r}{' (as a directory)' if d else ''}" for c, p, r, d in runs_touch),
        "eval_results_files": results_touch, "restricted_folder": restricted_touch[:5], "giarratano": giarratano_touch[:5], "OCTA500_6M": six_touch[:5],
        "eval_runs_dev_files_opened": dict(runs_dev),
        "opened_for_writing": dict(written), "folders_of_octa_opened_as_directories": dict(dirs_listed), "mkdir_rename_unlink_in_octa": dict(eval_other),
    }
json.dump(out, open(V / "strace_check.json", "w"), indent=1)
print(json.dumps(out, indent=1))
