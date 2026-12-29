"""run_together.py FILE [N]: indented blocks of FILE (in mend) that an earlier commit of the main copy had with the same words and other line ends."""
import re, subprocess, sys
path, n = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 60
git = lambda *a: subprocess.run(["git", "-C", "/home/user/vivarium_eye_vessels", *a], capture_output=True, text=True, check=True).stdout
def blocks(text):
    b, out = [], []
    for l in text.split("\n") + ["x"]:
        if l.startswith("    "): b.append(l)
        else:
            if b: out.append("\n".join(b))
            b = []
    return out
now = blocks(open("mend/" + path, encoding="utf-8").read()); words = {}
for b in now: words.setdefault("".join(b.split()), b)
seen = set()
for sha in git("log", f"-n{n}", "--format=%h", "--", path).split():
    for b in blocks(git("show", f"{sha}:{path}")):
        k = "".join(b.split())
        if k in words and words[k] != b and k not in seen: seen.add(k); print("==", sha, "\n--- now\n" + words[k] + "\n--- then\n" + b + "\n")
print(len(now), "blocks now;", len(seen), "with other line ends before")
