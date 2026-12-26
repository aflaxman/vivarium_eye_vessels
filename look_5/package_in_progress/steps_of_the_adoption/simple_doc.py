import pathlib
WT = pathlib.Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole/docs/model.md").read_text(); p = pathlib.Path("/dev/shm/next/docs/model.md"); t = p.read_text()
def passage(text, begin, end):
    assert text.count(begin) == 1, (begin, text.count(begin)); i = text.index(begin); return text[i:text.index(end, i)]
b, e = "- **Under side trees** (`drawn_with_side_trees`, `side_trees` 1 with `stems` 1) the drawn vessels\n", "**What the meander does"
import re
i = WT.index(b); j = WT.index("The two numbers were set on pictures", i); k = WT.index("\n\n", j) + 2
i2 = t.index(b); j2 = t.index("The two numbers were set on pictures", i2); k2 = t.index("\n\n", j2) + 2
print(repr(WT[k:k + 80])); print(repr(t[k2:k2 + 80])); assert WT[k:k + 80] == t[k2:k2 + 80]
t = t[:i2] + WT[i:k] + t[k2:]
rows = {}
for name in ("| `side_tree_knee_um`, `side_tree_knee_powers` |", "| `side_tree_away`, `side_tree_away_mm` |", "| `side_tree_every`, `side_tree_every_branch` |"):
    line = [l for l in WT.split("\n") if l.startswith(name)]; mine = [l for l in t.split("\n") if l.startswith(name)]; assert len(line) == len(mine) == 1, name; t = t.replace(mine[0], line[0])
line = [l for l in t.split("\n") if l.startswith("| `side_tree_arch`, `side_tree_arch_mm` |")]; assert len(line) == 1; t = t.replace(line[0] + "\n", "")
def swap(old, new, count=1):
    global t; assert t.count(old) == count, (old[:80], t.count(old)); t = t.replace(old, new)
line = [l for l in t.split("\n") if l.startswith("| `side_tree_course_mm`, `side_tree_course_um` |")][0]
swap(line, "| `side_tree_course_mm`, `side_tree_course_um` | 0.12 mm; 32 um | The bending length of the elastic rods as which the courses of the drawn vessels are ironed after that, and the widest lumen of the vessels that are all along; a wider one is where it turns sharply (12.6). With 0 mm none is. |")
swap("| `line_lumen` | 1.05 |", "| `line_lumen` | 1.06 |"); swap("| `line_lumen_along`, `line_lumen_tie` | 0.14 mm; 0.92 |", "| `line_lumen_along`, `line_lumen_tie` | 0.14 mm; 0.85 |")
swap("| `middle_patch_sd`, `middle_patch_lengths`, `middle_patch_lumens` |", "| `superficial_patch_sd`, `superficial_patch_lengths` | 0.12; (0.8, 2) mm | Of the superficial bed in lines: how its lumens go up and down from place to place, the standard deviation of their logarithm and the wavelengths of that (12.15); with 0 they do not. |\n| `middle_patch_sd`, `middle_patch_lengths`, `middle_patch_lumens` |")
swap("| 0.1; (0.4, 1.6) mm; (0.22, 1.5) | Of the same bed: how its lumens", "| 0.1; (0.4, 1.6) mm; (0.22, 1.5) | Of the intermediate bed: how its lumens")
p.write_text(t); print([l for l in t.split("\n") if "arch" in l and "search" not in l and "archi" not in l][:6])
