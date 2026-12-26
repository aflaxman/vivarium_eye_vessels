"""docs/validation.md: the tables of 7.9 measured on the final pictures and what the readers of the last tests made of them."""
import re, sys, pathlib, textwrap
W = pathlib.Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole"); p = W / "docs/validation.md"; t = p.read_text()
def fill(s, width=98):
    out = []
    for par in s.strip("\n").split("\n\n"):
        if par.startswith("|"): out.append(par); continue
        lines = []
        for b in re.split(r"\n(?=- |\d\. )", par):
            i = "  " if b.startswith("- ") else "   " if re.match(r"\d\. ", b) else ""; lines.append(textwrap.fill(" ".join(b.split()), width, subsequent_indent=i, break_long_words=False, break_on_hyphens=False))
        out.append("\n".join(lines))
    return "\n\n".join(out)
def between(a, b, new):
    global t; assert t.count(a) == 1, (a[:60], t.count(a)); i = t.index(a); j = t.index(b, i); t = t[:i] + fill(new) + "\n\n" + t[j:]
between("*The superficial slab.* Four tests of 26 December, eight readers each", "*A fault of the older tests.*", """
*Several pictures of the model beside the published ones.* In four tests of 26 December of the superficial slab and three of the deep one, eight readers each, two to eight pictures of a version of the model lay beside the four published ones. All were of versions before the numbers as they are now. In the superficial slab the versions were told apart by 0.75 to 1.00 where the greys of all pictures were evened, and by 0.97 and 0.98 in the last test, where every picture stood with the greys that it has: there 31 of 32 calls of a published picture and 60 of 64 of a simulated one were right. In the deep slab they were told apart by 0.75 to 1.00. **So eight pictures of the model beside four published ones were told from them nearly every time.** The evened greys had hidden a part of what tells them, and a fault that no reader named and that a count found: beside the large vessels the fine net was too dark ([model.md](model.md), section 13.3, has the numbers). Nobody has seen several pictures of the numbers as they are now beside the published ones.

*One picture among four.* Pictures of one model are like each other, as they are nominal scans, all with the same settings: the greys of their vessels differ between the nine eyes a quarter as much as between the published pictures, which come from four articles, where their fine net and their larger vessels differ as much. Four of the eight readers of the last of those tests wrote that they had sorted the pictures into two families. So in the later tests of 26 December a new reader each saw the four published pictures of a slab and a single simulated one, of another eye for each of the eight readers of a test, all with the greys that they have.

| Slab | Numbers of the model | Readers | Held the least real of the five | Called real | Published ones called real | Certainty that it is real, of 100 | The same of the published ones |
|---|---|---|---|---|---|---|---|
| superficial | before | 16 | 4 and a tie | 11 | 40 of 64 | 57 | 57 |
| superficial | a version between | 8 | 6 | 2 | 27 of 32 | 44 | 63 |
| superficial | as they are now | 16 | 4 | 10 | 44 of 64 | 59 | 62 |
| deep | before | 8 | 7 | 0 | 23 of 32 | 38 | 56 |
| deep | as they are now | 16 | 7 | 8 | 37 of 64 | 48 | 53 |

Chance gives 3.2 of 16 and 1.6 of eight. A reader who parts two kinds can give them the wrong names, so a second number was read: how far from the middle of the five a reader puts the simulated picture, 1 for the first and the last place, 0.5 for the second and the fourth and 0 for the third. Readers who guess give 0.60 in the mean. The superficial pictures of now gave 0.56, those before 0.73 and the version between 0.88; the deep ones of now 0.78, which readers who guess reach in one test of 28, and those before 0.94. **So 16 readers did not tell one superficial picture of the model from published ones. One deep picture some of them do tell, less often than before.** Half of the deep pictures of now were of eyes built with the larger vessels of the version between; the lines, the crowns and the camera were the same. And 16 readers are few: had each picked the simulated picture out with a chance of two in five, four or fewer would have done so in one run of six.

The version between shows how little a count of single things is worth here. Its lines were more alike in lumen, its wide vessels were ironed to smooth arcs and turned about the fovea, and it had fewer small branches, each because some numbers of a picture came nearer to the published ones by it. The readers wrote of fine vessels all alike, of branches that stop bluntly and of sizes that are missing between, and the changes were taken back.
""")
between("**What still differs**, as the eight readers of the last test of either slab named it", "What readers name is not always what they go by", """
**What still differs**, as those readers named it who called a single picture of the numbers of now simulated, six of 16 for the superficial slab and eight of 16 for the deep one, with what was counted of it. *In the superficial slab*:

1. the rim of the dark middle (five of the six): near-circular and smooth, one thin closed ring or several evenly spaced arcs about it, where that of the published pictures has corners at which vessels arrive, breaks, and single hooks and loops;
2. the fine net (four): equally fine and equally bright everywhere;
3. vessels of middle width that keep one width and join their neighbours, so that they close loops and polygons (four);
4. the grain of the dark middle (two): equally strong up to the rim. By the counts it fades towards the rim and has faint lines along the scan now, as in the published pictures ([model.md](model.md), section 13.3);
5. larger vessels that come from all four sides, bare, and end near the middle (two). By a count they still run towards the fovea more than those of the published pictures do (the table above).

*In the deep slab*:

1. lines of one width and one brightness, evenly spaced out to the corners (all eight), where real ones are brighter and longer near the dark middle and sink into dense faint lines farther out. By the counts the brightness of a line changes less along it than in the published pictures;
2. the grain of the dark middle (all eight): it lies evenly up to its rim, in separate round dots; that of the published pictures is softer, in dashes along the lines of the scan, and dimmest inside the rim;
3. hardly any haze (seven): the ground between the lines is black, where that of the published pictures is grey in places;
4. a smooth oval rim with the bare ends of lines (six), where arcs and loops close the real one and faint pieces fade out;
5. places where vessels gather like a star, with straight spokes on one point (three), where real ones are few and unequal and often a short trunk that takes up its branches one after another.
""")
a = "of the dark centre. Every reader saw"; 
def swap(a, b, n=1):
    global t; assert t.count(a) == n, (a[:70], t.count(a)); t = t.replace(a, b)
i = t.index("**How a blind test is read.**"); j = t.index("*Several pictures of the model beside the published ones.*"); par = t[i:j]
new = fill("""**How a blind test is read.** The readers were AI vision models, a new one for every reading, not graders and not ophthalmologists. In the tests of whole pictures all were turned and mirrored at random, were enlarged three times and had a black square over one corner. In the tests of several pictures of the model all but the last of the superficial slab gave the pictures of a test one distribution of greys outside the dark centre. There every reader saw ten to thirteen pictures, the four published ones and two to four of each of the versions that a test had, was told that each is either a published scan of a healthy eye or a simulation, and not how many were of which kind, and said of each what it is and how sure they were. A reader who parts two kinds and gives them the wrong names has parted them all the same. That happened often. In the first five tests of the superficial slab all 300 calls were right; of the 78 readers of the thirteen tests after them 38 had nine or ten of ten calls right, 37 had none or one, and three had two or three. So a count of right calls says little, and a kind that is called real is not one that passes for it. The tests since then are read by how far the two kinds are *told apart*: for every reader the share of the pairs of a published and a simulated picture in which the simulated one is held the more real, the distance of that share from one half, times two, and the mean of it over the readers. It is 0 where readers see no difference and 1 where all part the two kinds every time; eight readers who guess give about 0.35, and 0.5 or more in one test of twenty. **Such numbers compare the versions of one test.**""")
t = t[:i] + new + "\n\n" + t[j:]
# the tables of the numbers of the pictures
U, D, M = [open(f"/dev/shm/look2/{f}").read() for f in ("tb79_K.txt", "deep79_K.txt", "more79_K.txt")]
src = pathlib.Path("/dev/shm/look2/adopt/fill_val.py").read_text(); ns = {}
head = src[src.index("def of("):src.index('if "--write" in sys.argv:')].replace("print(up", "0 and print(up"); exec("import re\nU,D,M=__import__('builtins').__dict__['_udm']\n" + head, ns) if False else None
import builtins; ns = {"re": re, "U": U, "D": D, "M": M}; exec(head, ns); up, de = ns["up"], ns["de"]
def table(first_row, new):
    global t; i = t.index(first_row); j = t.index("\n\n", i); assert t.count(first_row) == 1; t = t[:i] + new + t[j:]
table("| how far a fine vessel can be followed, median, um |", up); table("| dark middle: width, mm |", de)
swap("""in five has it so) and on scans of which the camera had been set. Eight simulated pictures beside
four published ones they told from them nearly every time in the superficial slab and every time in
the deep one; a single one among the four was picked out by two of eight readers in the
superficial slab, where chance gives 1.6, and by seven of eight in the deep one. The readers were
AI vision models: no ophthalmologist and no trained grader has judged a bed of either kind.
""", """in five has it so) and on scans of which the camera had been set. Eight simulated pictures of an
earlier version beside four published ones they told from them nearly every time. A single one of
the numbers as they are now among the four was held the least real by 4 of 16 readers in the
superficial slab and by 7 of 16 in the deep one, where chance gives 3.2. The readers were AI vision
models: no ophthalmologist and no trained grader has judged a bed of either kind.
""")
swap("last blind tests readers still saw two kinds of picture side by side, on nine eyes that were\n", "last blind tests readers saw pictures of both kinds side by side, of nine eyes that were\n")
p.write_text(t); print("written")
