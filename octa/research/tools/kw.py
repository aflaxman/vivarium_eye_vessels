"""Print text windows around keywords. Usage: kw.py FILE BEFORE AFTER MAXHITS KEY [KEY ...]."""
import re
import sys


def main() -> None:
    path, before, after, maxhits = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
    text = open(path, errors="replace").read()
    covered: list[tuple[int, int]] = []
    for key in sys.argv[5:]:
        hits = 0
        for m in re.finditer(key, text):
            s, e = max(0, m.start() - before), min(len(text), m.start() + after)
            if any(cs <= m.start() < ce for cs, ce in covered):
                continue
            covered.append((s, e))
            print(f"--- [{key}] @{m.start()}: {text[s:e]}\n")
            hits += 1
            if hits >= maxhits:
                break


if __name__ == "__main__":
    main()
