"""Show hits of hunt A: show.py AREA_PREFIX N[,N...] [max per number]  (numbers may be a-b)."""
import json
import sys

S = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/"
R = "/home/user/vivarium_eye_vessels/"
W = S + "three_d/seeds/register_work/"
hits = json.load(open(W + "hunt_a_hits.json"))
prefix = sys.argv[1].replace("$S/", S).replace("$R/", R)
if not prefix.startswith("/"):
    prefix = S + prefix
wanted = set()
for part in sys.argv[2].split(","):
    if "-" in part:
        a, b = part.split("-")
        wanted |= set(range(int(a), int(b) + 1))
    else:
        wanted.add(int(part))
most = int(sys.argv[3]) if len(sys.argv) > 3 else 3
seen: dict[int, set] = {}
cache: dict[str, list[str]] = {}
for number, word, path, line in hits:
    if number in wanted and path.startswith(prefix):
        got = seen.setdefault(number, set())
        key = (path, line)
        if key in got or len({p for p, _ in got} | {path}) > most and path not in {p for p, _ in got}:
            continue
        if len([1 for p, _ in got if p == path]) >= 2:
            continue
        got.add(key)
        if path not in cache:
            cache[path] = open(path, encoding="utf-8", errors="replace").read().split("\n")
        text = cache[path][line - 1].strip()
        at = text.lower().find(word.split("_")[0])
        start = max(0, at - 60)
        print(f"{number} [{word}] {path.replace(S, '$S/').replace(R, '$R/')}:{line}: {text[start:start + 240]}")
