"""Put the parts of version 3 together: the parts of this folder in their order, with the
passages of version 2 that stand spliced in where a part marks them (<<V2:first-last>>, line
numbers of ../capillaries_spec.md), and write capillaries_spec_v3.md. Version 2 is only read.

usage: python assemble.py
"""
from __future__ import annotations

import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
V2 = (HERE.parent / "capillaries_spec.md").read_text().split("\n")
PARTS = [
    "a_head.md",
    "<<V2:53-69>>",
    "b_decisions_and_built.md",
    "c_layers.md",
    "d_growth.md",
    "e_three_beds.md",
    "f_nfl_and_twigs.md",
    "g_connections.md",
    "h_randomness.md",
    "i_targets.md",
    "j_tests.md",
    "k_packages.md",
    "l_risks.md",
    "m_appendix.md",
]
# what the base built otherwise than version 2 wrote it, in the passages that are spliced in
MENDED = [
    ("E(r) = 80 + 9 exp(-(r / 0.5)^2) um", "E(r) = 77 + 14 exp(-(r / 1.0)^2) um"),
    ("is 89 um", "is 89.2 um"),
    (
        "in the centre, 81 in the inner ring, 79 in the outer ring)",
        "in the centre, 81.6 in the inner ring, 77.4 in the outer ring; fitted again on the base)",
    ),
    # the trait that the port strikes (1.1; the review of this text by a builder, A5)
    (
        "| 17 | `lattice_angle` | uniform 0..pi/2 | - |",
        "| 17 | free (`lattice_angle` of version 2 is struck: 1.1) | - | - |",
    ),
]
MARK = re.compile(r"^<<V2:(\d+)-(\d+)>>$")


def passage(first: int, last: int) -> str:
    text = "\n".join(V2[first - 1 : last])
    for old, new in MENDED:
        text = text.replace(old, new)
    return text


def main() -> None:
    out: list[str] = []
    used = {old: 0 for old, _ in MENDED}
    for part in PARTS:
        mark = MARK.match(part)
        lines = [part] if mark else (HERE / "parts" / part).read_text().split("\n")
        for line in lines:
            mark = MARK.match(line.strip())
            if mark:
                first, last = int(mark.group(1)), int(mark.group(2))
                raw = "\n".join(V2[first - 1 : last])
                for old in used:
                    used[old] += raw.count(old)
                out.append(passage(first, last))
            else:
                out.append(line)
    text = "\n".join(out)
    text = re.sub(r"\n{3,}", "\n\n", text).strip() + "\n"
    assert "<<V2" not in text, "a marker is left"
    for old, count in used.items():
        assert count == 1, f"{old!r} stands {count} times in what is spliced in"
    (HERE / "capillaries_spec_v3.md").write_text(text)
    print(f"capillaries_spec_v3.md: {len(text.splitlines())} lines, {len(text)} characters")


if __name__ == "__main__":
    main()
