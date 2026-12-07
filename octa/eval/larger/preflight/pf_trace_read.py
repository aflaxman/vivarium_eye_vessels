"""What a traced process opened (strace -f -e trace=open,openat,getdents64): every path under the octa folder, grouped; anything of a test part, of eval/runs or of eval/results*."""
import collections, re, sys
OCTA = sys.argv[2]
opened, dirs, failed = collections.Counter(), collections.Counter(), collections.Counter()
for line in open(sys.argv[1], errors="replace"):
    m = re.search(r'open(?:at|at2)?\((?:AT_FDCWD|\d+)?,?\s*"([^"]+)",\s*([A-Z_|0-9a-zx]+)[^)]*\)\s*=\s*(-?\d+)', line)
    if not m:
        continue
    path, flags, ret = m.group(1), m.group(2), int(m.group(3))
    if not path.startswith(OCTA):
        continue
    rel = path[len(OCTA):].lstrip("/")
    (failed if ret < 0 else dirs if "O_DIRECTORY" in flags else opened)[(rel, "w" if ("O_WRONLY" in flags or "O_RDWR" in flags or "O_CREAT" in flags) else "r")] += 1
def group(rel):
    parts = rel.split("/")
    return "/".join(parts[:-1])
by = collections.defaultdict(list)
for (rel, mode), n in opened.items():
    by[(group(rel), mode)].append(rel.split("/")[-1])
print(f"files opened under octa/: {len(opened)}; folders listed: {len(dirs)}; opens that failed: {len(failed)}")
for (g, mode), names in sorted(by.items()):
    names = sorted(names)
    print(f"  [{mode}] {g}/  {len(names)} files: {names[0]} ... {names[-1]}" if len(names) > 3 else f"  [{mode}] {g}/  {names}")
print("folders listed:")
for (rel, mode), n in sorted(dirs.items()):
    print("   ", rel)
print("opens that failed:", sorted({rel for (rel, mode) in failed})[:12])
bad = []
for (rel, mode) in list(opened) + list(dirs) + list(failed):
    ids = [int(x) for x in re.findall(r"(?<!\d)(10[3-5]\d\d)(?!\d)", rel.split("/")[-1])]
    if rel.startswith("eval/runs/") or rel == "eval/runs" or re.match(r"eval/results[^/]*$", rel) or any(i >= 10451 for i in ids) or re.search(r"(?i)rose|/test(/|$)|giarratano", rel):
        bad.append((rel, mode))
print("OF A TEST PART, OF eval/runs, OF eval/results*, OF ROSE OR GIARRATANO:", sorted(set(bad)) or "nothing")
octa500 = sorted({int(x) for (rel, mode) in opened if "OCTA500_3M" in rel for x in re.findall(r"(?<!\d)(10[3-5]\d\d)(?!\d)", rel.split("/")[-1])})
print("OCTA-500 eyes whose files were opened:", (octa500[0], octa500[-1], len(octa500)) if octa500 else None)
