"""Residue of hunt A: numbers after a seed word that no run of either reader's list holds."""
import json
import sys
from collections import defaultdict

S = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/"
W = S + "three_d/seeds/register_work/"
texts = json.load(open(S + "three_d/seeds/by_texts.json"))
runs: list[tuple[int, int]] = []
for entry in texts["entries"]:
    runs += [tuple(r) for r in entry["runs"]]
EXTRA = [(2001, 2001), (2005, 2005), (2009, 2009), (40, 40), (107, 107), (1, 200), (100, 159), (0, 299), (2026, 2026),
         (8000, 8099), (10000, 10299), (124, 124), (211, 211), (733, 733), (30086, 30086), (64, 64), (8, 8), (13, 13),
         (2001, 2014), (3001, 3024), (1, 4000), (100, 114), (319, 319),
         (4225, 4226), (4229, 4230), (4237, 4238), (4242, 4242), (4245, 4245), (4326, 4326), (4345, 4345)]
SET2 = [5319, 5527, 8141, 8272, 9647, 12768, 14008, 17859, 18916, 21465, 22607, 22663, 24183, 24716, 26429, 26793, 28109,
        31763, 31891, 34697, 35979, 38932, 45017, 45234, 45273, 45341, 47912, 48858, 52057, 54240, 54395, 54476, 56196,
        57464, 57555, 58467, 64778, 66388, 67091, 68584, 68968, 71668, 74233, 77236, 78393, 78802, 79899, 80871, 81042,
        84372, 86927, 88136, 88975, 92462, 93211, 93709, 94001, 94112, 94586, 95847]
runs += EXTRA + [(n, n) for n in SET2]
for e in range(8101, 8453):
    runs.append((100 * e, 100 * e + 5))


def covered(n: int) -> bool:
    return any(a <= n <= b for a, b in runs)


hits = json.load(open(W + "hunt_a_hits.json"))
by_number: dict[int, list] = defaultdict(list)
for number, word, path, line in hits:
    if not covered(number):
        by_number[number].append((word, path, line))
low = int(sys.argv[1]) if len(sys.argv) > 1 else 0
high = int(sys.argv[2]) if len(sys.argv) > 2 else 10**18
print("numbers in the residue:", len(by_number))
cache: dict[str, list[str]] = {}
for number in sorted(by_number):
    if not low <= number <= high:
        continue
    places = by_number[number]
    files = sorted({p for _, p, _ in places})
    print(f"\n## {number}: {len(places)} hits in {len(files)} files")
    shown = set()
    for word, path, line in places:
        if path in shown or len(shown) >= 4:
            continue
        shown.add(path)
        if path not in cache:
            cache[path] = open(path, encoding="utf-8", errors="replace").read().split("\n")
        text = cache[path][line - 1].strip()
        print(f"   [{word}] {path.replace(S, '$S/').replace('/home/user/vivarium_eye_vessels/', '$R/')}:{line}: {text[:230]}")
