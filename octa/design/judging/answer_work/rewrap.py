"""Rewrap one paragraph of a part file to 94 columns, keeping its first-line prefix and its hanging indent."""
import re, sys, textwrap

def rewrap(name: str, start: str, end: str, width: int = 94) -> None:
    lines = open(name).read().split("\n")
    i0 = [i for i, l in enumerate(lines) if start in l]
    assert len(i0) == 1, (name, start, len(i0))
    i0 = i0[0]
    i1 = next(i for i in range(i0, len(lines)) if end in lines[i])
    block = lines[i0:i1 + 1]
    assert all(b.strip() for b in block), (name, start, "blank line inside")
    first = block[0]
    m = re.match(r"^(\s*(?:[-*] |\d+\. )?)", first)
    prefix = m.group(1)
    hang = re.match(r"^(\s*)", block[1]).group(1) if len(block) > 1 else " " * len(prefix)
    text = " ".join([first[len(prefix):].strip()] + [b.strip() for b in block[1:]])
    out = textwrap.wrap(text, width=width, initial_indent=prefix, subsequent_indent=hang,
                        break_long_words=False, break_on_hyphens=False)
    lines[i0:i1 + 1] = out
    open(name, "w").write("\n".join(lines))

if __name__ == "__main__":
    rewrap(sys.argv[1], sys.argv[2], sys.argv[3])
