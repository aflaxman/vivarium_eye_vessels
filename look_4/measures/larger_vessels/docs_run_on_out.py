from pathlib import Path
import re
WT = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole")
p = WT / "docs/model.md"; t = p.read_text()
def one(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90]); t = t.replace(a, b)
one("`bed_params.PARAMS` (421 parameters of the beds, section 12.5, 254 of them of", "`bed_params.PARAMS` (417 parameters of the beds, section 12.5, 250 of them of")
one("A specification can thus set 664 parameters of the", "A specification can thus set 660 parameters of the")
one("the 421 parameters of the beds (12.5)", "the 417 parameters of the beds (12.5)")
one("a name and a number of its own, 58 of them.", "a name and a number of its own, 57 of them.")
one("was measured. The last twenty-one\n", "was measured. The last twenty\n")
one("`side_tree_way`, `side_tree_child` and `side_tree_node`), fourteen of the lines", "`side_tree_way`, `side_tree_child` and `side_tree_node`), thirteen of the lines")
one("with numbers from 52040 to 52061.", "with numbers from 52040 to 52060.")
one("`bed_params.PARAMS` has 421 parameters, 538 numbers in all", "`bed_params.PARAMS` has 417 parameters, 534 numbers in all")
one("(`side_trees` and the names that begin with `side_tree_`), 70 of the", "(`side_trees` and the names that begin with `side_tree_`), 68 of the")
one("(`line_`), 52 in which the two deeper beds in lines differ from it", "(`line_`), 50 in which the two deeper beds in lines differ from it")
one("(`tests/reference/params.json`, 421, and", "(`tests/reference/params.json`, 417, and")
one("and 70 in `lines.Rule`", "and 68 in `lines.Rule`")
i = t.index("| `deep_line_run_on`, `line_run_on_lumen` |"); j = t.index("\n", i) + 1; t = t[:i] + t[j:]
i = t.index("**An arm goes on in the lines.**"); j = t.index("\n\n", i) + 2; print(t[i:j]); t = t[:i] + t[j:]
one("""its lumen can follow, and one below 1.4 times `deep_line_run_on` and `crown_longest`, from as far
as which the foot of a crown can say that a line goes on as its arm, or 1.4 times `line_run_on`; a
""", """its lumen can follow; a
""")
print(t[t.index("below three times `line_lumen_along`")-420:][:900])
i = t.index("lies up to 1.4 times `deep_line_run_on` along the lines from it"); print(t[i-500:i+400])
p.write_text(t)
