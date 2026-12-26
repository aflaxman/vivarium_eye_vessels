import pathlib, re, textwrap
W = pathlib.Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole")
def edit(name, pairs):
    p = W / name; t = p.read_text()
    for a, b in pairs: assert t.count(a) == 1, (name, a[:80], t.count(a)); t = t.replace(a, b)
    p.write_text(t)
fill = lambda s, w=100, i="": textwrap.fill(" ".join(s.split()), w, subsequent_indent=i, initial_indent=i, break_long_words=False, break_on_hyphens=False) + "\n"
m = (W / "docs/model.md").read_text(); a = m.index("superficial and four of the deep slab. Side by side the two kinds are still told apart (section 7.9\n"); b = m.index("**With a grown bed** what stands in the list below", a); c = m.rindex("**With side trees and lines** few", 0, a)
par = """**With side trees and lines** few of the quantities of [validation.md](validation.md), section 3.9, were read on a network, and on two eyes only (12.15). Their numbers were chosen against pictures of 3 mm at the fovea under the preset `plex_3mm_matched`, beside published ones, five of the superficial and four of the deep slab. Readers, AI vision models, saw a single simulated picture among four published ones (section 7.9 there): in the superficial slab 4 of 16 held it the least real of the five, in the deep one 7 of 16, where chance gives 3.2. Where eight pictures of an earlier version lay beside four published ones they were told from them nearly every time. What readers name against a superficial picture: a rim of the dark middle that is nearly round and smooth, with evenly spaced arcs about it; a fine net that is equally fine and bright everywhere; vessels of middle width that keep one width and join their neighbours, where a real branch grows thin and dim and is lost in the net; and larger vessels that come from all four sides, where those of the published pictures come from two. Against a deep one: lines of one width and one brightness out to the corners; the grain of the dark middle, which lies in round dots evenly up to its rim; a black ground between the lines, where the published pictures have haze; a smooth rim with the bare ends of lines; and places where vessels gather like a star, where real ones are few and unequal and often a short trunk. Any place away from the fovea nobody has looked at. The lines of the intermediate bed are thinner than those of the others, which was chosen for the pictures (12.15)."""
(W / "docs/model.md").write_text(m[:c] + fill(par) + "\n" + m[b:])
edit("docs/model.md", [("[validation.md](validation.md), section 7.9: side by side the two kinds are still told apart, those\nof the deep slab always. For eyes", "[validation.md](validation.md), section 7.9: of single pictures among published ones readers still tell\nsome of the deep slab. For eyes")])
edit("README.rst", [("""about one eye in five has it. Eight pictures of the model beside four published ones they told
from them nearly every time, and in the deep slab every time. A single one among the four was
picked out by two of eight readers in the superficial slab, where chance gives 1.6, and by seven
of eight in the deep one. No reader has seen other fields (`docs/validation.md
<docs/validation.md>`__, section 7.9). Of the other presets, one was measured against the
""", """about one eye in five has it. A single picture of the model among the four published ones was
held the least real by 4 of 16 readers in the superficial slab and by 7 of 16 in the deep one,
where chance gives 3.2; eight pictures of an earlier version beside the four were told from them
nearly every time. No reader has seen other fields (`docs/validation.md
<docs/validation.md>`__, section 7.9). Of the other presets, one was measured against the
"""), ("said of ten to thirteen pictures side by side which are real, in the last\n", "said of pictures side by side which are real, in the last\n"), ("""What readers name against a deep picture is the grain of its dark middle, which lies evenly up
to the rim, fine vessels that run side by side at one distance and seldom join, places where
vessels gather that are all alike, and bright pieces that end bluntly at the rim. Against a
superficial one they name vessels of middle width that keep their width, run from one larger
vessel to the next and close rings, a fine net of short pieces that does not follow from the
vessels beside it, a round smooth rim of the dark middle with an even grain up to it, and wide
vessels in flat white. The""", """What readers name against a deep picture is that its lines have one width and one brightness out
to the corners, the grain of its dark middle, which lies evenly up to the rim, a black ground
between the lines, and places where vessels gather like a star. Against a superficial one they
name a nearly round, smooth rim of the dark middle, a fine net that is equally fine and bright
everywhere, and vessels of middle width that keep one width and close loops. The""")])
