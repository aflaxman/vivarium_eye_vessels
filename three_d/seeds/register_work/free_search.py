"""Look for ranges that no entry of any kind touches and that lie one typing slip away from no used number.

The used numbers are every run of register.json (all kinds, proposals and reservations among them), the numbers that
look like seeds and are none, and every number that the hunts met after a seed word or in a name.  A typing slip is
one digit changed, dropped or added, or two neighbours swapped."""
import bisect
import json
import sys

S = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/"
W = S + "three_d/seeds/register_work/"
LOOKALIKES = [(7001, 7009), (7101, 7103), (10301, 10500), (41011, 41013), (41101, 41124), (51001, 51033), (52001, 52012),
              (777, 777), (1000, 1000), (9000, 9000), (30334420, 30334420), (7315828, 7315828), (8894286, 8894286)]


def used_runs() -> list[tuple[int, int]]:
    register = json.load(open(S + "three_d/seeds/register.json"))
    runs = [(a, b) for entry in register["entries"] for a, b in entry["runs"]]
    runs += LOOKALIKES
    singles = set()
    for name in ("hunt_a_hits.json", "hunt_a_long_hits.json", "hunt_a_updates_hits.json"):
        for number, *_ in json.load(open(W + name)):
            if number < 10**12:
                singles.add(number)
    names = json.load(open(W + "hunt_b_names.json"))
    for area in names.values():
        for label in area.values():
            singles.update(int(n) for n in label)
    runs += [(n, n) for n in singles]
    runs.sort()
    merged: list[list[int]] = []
    for a, b in runs:
        if merged and a <= merged[-1][1] + 1:
            merged[-1][1] = max(merged[-1][1], b)
        else:
            merged.append([a, b])
    return [(a, b) for a, b in merged]


RUNS = used_runs()
STARTS = [a for a, _ in RUNS]


def is_used(n: int) -> bool:
    k = bisect.bisect_right(STARTS, n) - 1
    return k >= 0 and RUNS[k][0] <= n <= RUNS[k][1]


def any_used(a: int, b: int) -> bool:
    k = bisect.bisect_right(STARTS, b) - 1
    return k >= 0 and RUNS[k][1] >= a


def margin(a: int, b: int) -> tuple[int, int]:
    """How far the nearest used number lies below a and above b."""
    k = bisect.bisect_right(STARTS, a) - 1
    below = a - RUNS[k][1] if k >= 0 else a
    above = RUNS[k + 1][0] - b if k + 1 < len(RUNS) else 10**12
    return below, above


def slips(n: int) -> set[int]:
    text = str(n)
    out = set()
    for i in range(len(text)):
        for d in "0123456789":
            if d != text[i]:
                out.add(int(text[:i] + d + text[i + 1:]))
        if len(text) > 1:
            out.add(int(text[:i] + text[i + 1:]))
        if i + 1 < len(text) and text[i] != text[i + 1]:
            out.add(int(text[:i] + text[i + 1] + text[i] + text[i + 2:]))
    for i in range(len(text) + 1):
        for d in "0123456789":
            out.add(int(text[:i] + d + text[i:]))
    out.discard(n)
    return out


def clean(a: int, b: int) -> tuple[bool, list]:
    if any_used(a, b):
        return False, ["touched"]
    hits = []
    for n in range(a, b + 1):
        for m in slips(n):
            if not a <= m <= b and is_used(m):
                hits.append((n, m))
                if len(hits) > 3:
                    return False, hits
    return not hits, hits


if __name__ == "__main__":
    length = int(sys.argv[1])
    low, high = int(sys.argv[2]), int(sys.argv[3])
    step = int(sys.argv[4]) if len(sys.argv) > 4 else 100
    least = int(sys.argv[5]) if len(sys.argv) > 5 else 2000
    found = []
    start = low
    while start + length - 1 <= high:
        a, b = start + 1, start + length
        ok, hits = clean(a, b)
        if ok:
            below, above = margin(a, b)
            if min(below, above) >= least:
                found.append((a, b, below, above))
        start += step
    print(len(found), "clean ranges of", length, "between", low, "and", high, "with at least", least, "free numbers on both sides")
    for a, b, below, above in found[:400]:
        print(a, b, "free below", below, "above", above)
