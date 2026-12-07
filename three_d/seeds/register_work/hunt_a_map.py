"""Map of hunt A: for every area of the open files, the numbers that follow a seed word, as runs."""
import json
import sys
from collections import defaultdict

S = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/"
R = "/home/user/vivarium_eye_vessels/"
W = S + "three_d/seeds/register_work/"
hits = json.load(open(W + "hunt_a_hits.json"))
depth = int(sys.argv[1]) if len(sys.argv) > 1 else 3
only = sys.argv[2] if len(sys.argv) > 2 else ""
words_strong = None


def area(path: str) -> str:
    if path.startswith(R):
        parts = ["$R"] + path[len(R):].split("/")
        return "/".join(parts[:3])
    parts = path[len(S):].split("/")
    return "/".join(parts[:depth])


def runs_of(numbers: set[int]) -> str:
    out, start, last = [], None, None
    for n in sorted(numbers):
        if start is None:
            start = last = n
        elif n == last + 1:
            last = n
        else:
            out.append(str(start) if start == last else f"{start}-{last}")
            start = last = n
    if start is not None:
        out.append(str(start) if start == last else f"{start}-{last}")
    return " ".join(out)


by_area: dict[str, dict[str, set[int]]] = defaultdict(lambda: defaultdict(set))
for number, word, path, line in hits:
    if number >= 10**7:
        continue
    a = area(path)
    if only and not a.startswith(only):
        continue
    group = "eye-words" if word in ("eye", "eyes", "--eyes", "eye_glued", "eyes_glued", "e_name") else \
        "tube" if word.startswith("tube") else "seed-words"
    by_area[a][group].add(number)
for a in sorted(by_area):
    print("##", a)
    for group in sorted(by_area[a]):
        print("   ", group + ":", runs_of(by_area[a][group])[:1500])
