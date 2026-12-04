"""Assemble instrument_spec_v3.md from version 2 (kept line ranges) and the parts of work/parts.

Version 2 is read and never written. Every range of version 2 is given by its first and last line
(1-based, both included) together with the text that its first line has to begin with, so that a
range that does not hold what it is taken for stops the script. Run:

    nice -n 15 /opt/vev/bin/python assemble.py
"""
from __future__ import annotations

from pathlib import Path

HERE = Path(__file__).resolve().parent
PARTS = HERE / "parts"
V2 = HERE.parents[1] / "instrument_spec.md"
OUT = HERE.parent / "instrument_spec_v3.md"

V2_LINES = V2.read_text(encoding="utf-8").split("\n")


def v2(first: int, last: int, begins: str) -> str:
    lines = V2_LINES[first - 1 : last]
    assert lines[0].startswith(begins), (first, begins, lines[0][:80])
    return "\n".join(lines)


def part(name: str) -> str:
    return (PARTS / name).read_text(encoding="utf-8").strip("\n")


def changed(text: str, old: str, new: str) -> str:
    assert text.count(old) == 1, (old[:70], text.count(old))
    return text.replace(old, new)


def decisions() -> str:
    """Section 0: the rows of version 2 with what version 3 adds, and the new rows."""
    source = part("p01_decisions.md").split("\n")
    appends: dict[str, str] = {}
    rows: list[str] = []
    index = 0
    while index < len(source):
        line = source[index]
        if line.startswith("APPEND "):
            appends[line.split()[1]] = source[index + 1].rstrip()
            index += 2
        elif line == "ROWS":
            rows = [row for row in source[index + 1 :] if row.startswith("| D")]
            break
        else:
            index += 1
    assert sorted(appends) == sorted(["D4", "D5", "D7", "D8", "D11", "D12", "D17", "D18"]), appends
    assert [row.split("|")[1].strip() for row in rows] == [f"D{n}" for n in range(20, 26)]
    table = v2(101, 121, "| # | Decision").split("\n")
    done = set()
    for number, row in enumerate(table):
        key = row.split("|")[1].strip() if row.startswith("| D") else ""
        if key in appends:
            assert row.endswith(" |"), row[-20:]
            table[number] = row[:-2] + "." * (not row[:-2].rstrip().endswith(".")) + appends[key] + " |"
            done.add(key)
    assert done == set(appends), done
    head = (
        "## 0. The decisions, each with its source and its evidence\n\n"
        "D1 to D19 are the decisions of version 2, in its words; where version 3 adds to one, the\n"
        "addition stands at the end of its evidence and begins \"Version 3.\". D20 to D25 are new.\n"
    )
    return head + "\n" + "\n".join(table + rows) + "\n\n" + v2(123, 124, "Where a row names two designs")


def pieces() -> list[str]:
    out: list[str] = [part("p00_head.md"), decisions()]

    # 1. What is built
    out.append(part("p11_modules.md"))
    out.append(v2(278, 310, "### 1.2 Scene, acquisition, preset") + "\n\n" + part("p12_asbuilt.md"))
    points = changed(
        v2(333, 344, "5. A seed fixes"),
        "7. `randomise.draw(preset, seed, amount, population, only)` draws",
        "7. `randomise.draw(preset, seed, amount, population, only, params)` draws",
    )
    out.append(
        v2(312, 324, "### 1.3 What is deterministic")
        + "\n"
        + part("p13_streams.md")
        + "\n"
        + points
        + "\n"
        + part("p13b_processors.md")
    )

    # 2. Input
    out += [part("p21_network.md"), part("p22_surfaces.md"), part("p23_legacy.md")]

    # 3. The chain
    out.append(v2(476, 497, "## 3. The chain") + "\n\n" + part("p3_intro.md") + "\n\n" + v2(499, 512, "| # | Step"))
    out.append(v2(514, 528, "### 3.1 Grids and depth axis") + "\n" + part("p31_depth.md"))
    out.append(
        v2(539, 585, "### 3.2 Occupancy and looks of the cells")
        + "\n\n"
        + part("p32_rules.md")
        + "\n\n"
        + v2(587, 617, "`scatter_inset_um` (preset, default 0")
    )
    out.append(v2(619, 639, "### 3.3 Flow weight of a segment") + "\n\n" + part("p33_flow.md"))
    law = changed(
        v2(663, 686, "| `scan_duty`"),
        "Mo's widening weighted to Mo's lumens is +5.0 to",
        "Mo's widening weighted to the lumens of that study is +5.0 to",
    )
    law = changed(law, "and +7.8 um in Mo's slab of", "and +7.8 um in that study's slab of")
    out.append(
        v2(641, 661, "### 3.4 Beam and overlap law")
        + "\n"
        + part("p34_row.md")
        + "\n"
        + law
        + "\n\n"
        + part("p34_constants.md")
    )
    plan = changed(
        v2(715, 770, ""),
        "(0.03; his rows vary twice too much,",
        "(0.03; the rows of the export prototype vary twice too much,",
    )
    out.append(v2(688, 714, "### 3.5 Scan plan") + "\n\n" + part("p35_defocus.md") + "\n" + plan)
    out.append(v2(772, 780, "### 3.6 Sampling"))
    out.append(
        part("p37a_looks.md") + "\n\n" + v2(860, 941, "Evidence 1: the core alone") + "\n\n" + part("p37b_since.md")
    )
    out.append(
        v2(943, 968, "### 3.8 Tails, lines of a volume")
        + "\n"
        + part("p38_row.md")
        + "\n"
        + v2(969, 976, "")
        + "\n\n"
        + part("p38_tail.md")
    )
    noise = v2(1001, 1100, "")
    noise = changed(noise, "per slab of his prototype,", "per slab of the export prototype,")
    noise = changed(noise, "P on AROMA; P3 from his\nvariant with", "P on AROMA; P3 from the designer's\nvariant with")
    noise = changed(
        noise,
        "`cells_per_um` is D: his cells in tissue less his cells in the pit",
        "`cells_per_um` is D: the prototype's cells in tissue less its cells in the pit",
    )
    noise = changed(
        noise,
        "The export designer fitted his numbers with a\nprofile of his own, which",
        "The export designer fitted these numbers with a\nprofile of the prototype's own, which",
    )
    noise = changed(noise, "where his profile has 5.5 to 6.3", "where that profile has 5.5 to 6.3")
    rest = changed(v2(1101, 1167, ""), "situ, as in his chain.", "situ, as in the export prototype's chain.")
    out.append(
        v2(978, 1000, "### 3.9 Slabs, static noise")
        + "\n\n"
        + part("p39a_slabs.md")
        + "\n"
        + noise
        + "\n\n"
        + part("p39b_floor.md")
        + "\n"
        + rest
    )
    out.append(v2(1169, 1182, "### 3.10 Bright lines of bulk motion"))
    display = changed(
        v2(1206, 1284, ""),
        "F by the export designer in his chain, as run in A4",
        "F by the export designer in the export prototype's chain, as run in A4",
    )
    out.append(v2(1184, 1205, "### 3.11 Display and export") + "\n\n" + part("p311_maps.md") + "\n" + display)
    out.append(part("p312_record.md"))
    out.append(v2(1298, 1309, "### 3.13 Not modelled") + "\n\n" + part("p313_add.md"))
    out.append(v2(1311, 1358, "### 3.14 Cost") + "\n\n" + part("p314_add.md"))
    out.append(part("p315_forms.md"))

    # 4. Device presets
    out.append("## 4. Device presets\n\n" + part("p41_record.md"))
    out.append(v2(1387, 1411, "### 4.2 The six presets: pattern"))
    out.append(part("p43_fit.md"))
    out.append(v2(1474, 1496, "### 4.4 Restricted pictures") + "\n" + part("p44_add.md"))
    out.append(v2(1498, 1505, "### 4.5 Another device"))
    out.append(part("p46_evidence.md"))

    # 5. Randomisation
    settings = changed(
        v2(1507, 1556, "## 5. Randomisation"),
        "`QUIET` = `Acquisition(speckle=0, background=0, motion=0, tails=0, processing=0)`.",
        "`QUIET` = `Acquisition(speckle=0, background=0, motion=0, tails=0, processing=0)`. As built, both\n"
        "are the randomiser's (`randomise.py`; `acquire.py` gives them on), and the record checks its values\n"
        "(5.3).",
    )
    out.append(settings)
    draw = changed(
        v2(1558, 1620, "### 5.3 `draw(preset, seed, amount, population, only)`"),
        "### 5.3 `draw(preset, seed, amount, population, only)`",
        "### 5.3 `draw(preset, seed, amount, population, only, params)`",
    )
    out.append(draw + "\n\n" + part("p53_asbuilt.md"))

    # 6. Labels
    out.append(part("p6_intro.md"))
    out.append(v2(1631, 1674, "### 6.1 Geometry"))
    out.append(part("p63_lines.md"))
    out.append(v2(1692, 1746, "### 6.4 What a grader of the picture would draw") + "\n\n" + part("p64_add.md"))
    out.append(part("p65_policies.md"))
    out.append(v2(1799, 1804, "### 6.6 Where each artifact acted"))
    out.append(part("p67_610.md"))

    # 7. The data set command
    out.append(part("p7_head_71.md"))
    out.append(v2(1872, 1895, "### 7.2 Work in pieces") + "\n\n" + part("p72_add.md"))
    out.append(v2(1897, 1971, "### 7.3 The tree") + "\n\n" + part("p73_add.md"))
    out.append(
        v2(1973, 1984, "### 7.4 The rules of a data set")
        + "\n"
        + part("p74_readme.md")
        + "\n"
        + v2(1993, 2002, "- **Version.**")
        + "\n\n"
        + part("p74_entry.md")
    )

    # 8. Targets
    additions = part("p85_86_87_add.md")
    add85, rest = additions.split("@@86")
    add86, add87 = rest.split("@@87")
    add85 = add85.replace("@@85", "").strip("\n")
    out.append(part("p8_head_81.md") + "\n\n" + v2(2016, 2054, "### 8.1 Definitions and tolerance") + "\n\n" + part("p81_add.md"))
    out.append(part("p82_bench.md"))
    out.append(v2(2072, 2178, "### 8.3 What the instrument decides"))
    out.append(v2(2180, 2198, "### 8.5 Spread and labels") + "\n" + add85)
    out.append(v2(2200, 2229, "### 8.6 What is not met, in one list") + "\n\n" + add86.strip("\n"))
    out.append(v2(2231, 2250, "### 8.7 The blind panel") + "\n\n" + add87.strip("\n"))
    out.append(part("p88_810.md"))

    # 9 to 12
    out += [part("p9_tests.md"), part("p10_packages.md"), part("p11_risks.md"), part("p12_requirements.md")]
    return out


# Phrases of version 2 that meant version 2 by "this version", "this session" or "this text".
THEN = (
    ("| new in this version, in the cells of D1", "| new in version 2, in the cells of D1"),
    ("the attack and this session |", "the attack and the experiments of version 2 |"),
    ("as it ran in the experiments A1 to A7 of this version", "as it ran in the experiments A1 to A7 of version 2"),
    ("E start value from an experiment of this session, to be", "E start value from an experiment of version 1 or 2, to be"),
    ("The cap `min(1, 2 r)` is new in this text.", "The cap `min(1, 2 r)` was new in version 2."),
    ("X6, and A6 of this session;", "X6, and A6 of version 2;"),
    ("not run in either version |", "not run in any version |"),
    ("(A3 of this session;", "(A3 of version 2;"),
    ("New in this version, found by the attack:", "New in version 2, found by the attack:"),
)


def main() -> None:
    text = "\n\n".join(piece.strip("\n") for piece in pieces()) + "\n"
    while "\n\n\n" in text:
        text = text.replace("\n\n\n", "\n\n")
    for old, new in THEN:
        text = changed(text, old, new)
    OUT.write_text(text, encoding="utf-8")
    print(OUT, len(text.split("\n")) - 1, "lines", len(text.encode("utf-8")), "bytes")


if __name__ == "__main__":
    main()
