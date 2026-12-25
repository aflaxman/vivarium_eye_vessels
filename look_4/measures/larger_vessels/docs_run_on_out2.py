from pathlib import Path
import textwrap, re
WT = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole")
p = WT / "docs/model.md"; t = p.read_text()
def one(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90]); t = t.replace(a, b)
one("""directions about it; a strand of a line shares the lumens of those that begin within three times
`line_lumen_along` of its middle, and is wider where the arm of a crown goes on in it, whose tip
lies up to 1.4 times `deep_line_run_on` along the lines from it, and which strands those are
follows from the lines at their junctions; a piece""", """directions about it; a strand of a line shares the lumens of those that begin within three times
`line_lumen_along` of its middle, and which strands those are follows from the lines at their
junctions; a piece""")
# paragraphs that have to be filled anew
def refill(start):
    global t
    i = t.index(start); i = t.rfind("\n\n", 0, i) + 2; j = t.index("\n\n", i); para = " ".join(t[i:j].split()); t = t[:i] + textwrap.fill(para, 100, break_long_words=False, break_on_hyphens=False) + t[j:]
refill("its lumen can follow; a\n`side_tree_pull_um`")
refill("within twice that of these allow; a line reads its direction from the nearest wall within")
p.write_text(t)
i = t.index("its lumen can follow; a"); print(t[t.rfind("\n\n", 0, i) + 2 : t.index("\n\n", i)]); i = t.index("within twice that of these allow"); print("\n" + t[t.rfind("\n\n", 0, i) + 2 : t.index("\n\n", i)])
