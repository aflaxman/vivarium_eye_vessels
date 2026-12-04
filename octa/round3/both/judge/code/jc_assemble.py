"""(second agent) findings.md from findings_parts/*.md: a line '@@include PATH' is replaced by that file, '@@run SCRIPT ARGS' by the output of a script of code/.
    python jc_assemble.py"""
import subprocess, sys
from pathlib import Path
J = Path(__file__).resolve().parent.parent
ORDER = ["0_head.md", "1_probe.md", "1b_probe_second.md", "2_orders.md", "3_holes.md", "4_blood.md", "5_break.md", "6_port.md", "7_check.md", "8_not_checked.md"]
out = []
for name in ORDER:
    p = J / "findings_parts" / name
    if not p.exists():
        print("missing part", name, file=sys.stderr)
        continue
    for line in p.read_text().splitlines():
        if line.startswith("@@include "):
            q = J / line.split(" ", 1)[1].strip()
            out.append(q.read_text().rstrip() if q.exists() else f"(missing: {q})")
        elif line.startswith("@@run "):
            parts = line.split()[1:]
            res = subprocess.run([str(J / "py.sh"), str(J / "code" / parts[0])] + parts[1:], capture_output=True, text=True)
            out.append(res.stdout.rstrip() if res.returncode == 0 else f"(failed: {line}: {res.stderr[-300:]})")
        else:
            out.append(line)
    out.append("")
(J / "findings.md").write_text("\n".join(out) + "\n")
print("findings.md written:", len(out), "lines,", sum(len(l) for l in out), "characters")
