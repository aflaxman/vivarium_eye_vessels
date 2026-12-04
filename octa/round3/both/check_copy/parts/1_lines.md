## 1. The probe's own lines

**How I found them.** Not from the stage's account: a three-way merge of my own (`git merge-file`) of the removal's
frozen copy (`dead/build/proto`) and the mended bed's copy (`nfl2/build/proto`) over the pattern as delivered
(`combined/proto`), then `diff` of that merge against the probe (`check_copy/merge/`).

| file | what the probe is | lines of its own |
|---|---|---|
| `nfl.py`, `hashing.py` | the mended bed's files, the same bytes (md5 `51768745…`, `901e304e…`) | 0 |
| `assemble.py` | exactly the clean merge of the two stages (0 lines differ) | 0 (not opened but for the lines named above) |
| 17 other `.py` files | the same bytes in all three copies | 0 |
| `grow.py` | the stages' file + 2 lines: a broken link into another stage's cache raises instead of being written through | 2 |
| `beds.py` | both stages' parameter blocks (the one merge conflict, resolved by keeping both, the removal's first) + 4 parameters: `bed0` "mended", `bed0_order` "after", `bed0_in_graph` "stays", `nfl.revive` False | 4 (+ comments) |
| `field.py` | the removal's file + `import nfl`, the flag `net.bed0_made`, the call of `nfl.lay` in two places (the same ten arguments as in the mended bed's `field.py`), two more arguments of `wire.prune_dead`, the record `grow_stats["bed0"]` | 18 |
| `wire.py` | the clean merge + the flag in `tie_bare_tips` (2 lines), the two `stays` lines with their `made0` lines, `left_on_no_way` and `bed0_made` after the mended removal (4 lines), two pass-through arguments, `_bed0_record` (26 lines) | 53 |

No line of the probe's own holds a hash, a generator, a pressure or a flow. I ran only a copy (`check_copy/proto`, md5 of
all 25 files equal to `judge/proto`), with hooks of my own laid around the probe's functions at run time
(`code/cc_probe.py`; the hooks copy what is handed over and change nothing).

**(a) `net.bed0_made` by counting what `nfl.lay` appended (order first only): RIGHT.** The test: every column of the
pieces that stood before the call must be the same bytes in the same rows afterwards, and the nodes likewise; it fails if
`nfl.lay` reorders, inserts, deletes or rewrites a piece.

| build (eye not built by the stage) | pieces before -> after | the 11 columns of the old rows, and x, y, z of the old nodes | appended, by (bed, role): |
|---|---|---|---|
| F and G, eye 6929, 3 mm | 257,634 -> 332,132 | the same bytes | 49,317 (0, 9); 25,047 (4, 11); 15 (4, 1) and 119 (4, 2) ties: 74,498 = the bed's own count of its pieces |
| G, eye 6930, 4.5 mm about the nerve head | 326,935 -> 504,278 | the same bytes | 123,821 (0, 9); 47,614 (4, 11); 2,896 (4, 1) and 3,012 (4, 2) |
| A (bed laid last), eyes 6929, 6931, 6802, 6932, 6804, 6933, 6934, 6701, 7122 and the fields below | e.g. 253,428 -> 325,747 | the same bytes in every build (`lay ok` in every record) | (0, 9) and (4, 11); ties only where a tip was left bare near the bed |

Every appended piece has at least one new node (none can double an older piece), no piece with role 9 or 11 and no
piece with the label bed 0 exists before the call. So "the appended rows" are the bed's pieces and nothing else, and the
text's list of labels (capillaries and joins bed 0 / role 9, links bed 4 / role 11, ties bed 4 / roles 1 and 2) is what
the code makes.

**(b) The two `stays` lines: RIGHT.** The test: the masks that the removal's decision (`wire._decide`) is actually handed,
against masks that I compute from the flag and the labels; and after the removal, every flag still on its own piece (the
rows that are left are found in order among the rows before, by all columns).

| build | `stays` | flagged pieces in `stays` / among what may go | after the removal |
|---|---|---|---|
| F, eye 6929, 3 mm | 74,498 = not drawn & (bed 0 or flagged) | 74,498 / 0 | 74,498 flagged, 0 taken, each flag on its piece |
| G, eye 6929, 3 mm | empty | 0 / 74,498 | 74,428 flagged, 70 taken = the record's 70 |
| G, eye 6930, nerve head | empty | 0 / 177,343 | 225 taken = the record's 225 |
| A, every build | empty; what may go = every piece that is not drawn (e.g. 232,231) | no flag, no piece with label bed 0 | - |
| D and N (no flagged piece) with `bed0_in_graph` "may_go" instead of "stays", eyes 6003 and 6002, 3 mm | - | - | the delivered pattern's and the removal stage's bytes again (section 2) |

A flag that was out of step with the rows, or the two branches of the line exchanged, fails this test (under F `stays`
would then hold pieces with the label bed 0 that are not flagged, and its size would not be the number of flagged pieces).

**(c) `wire._bed0_record`: RIGHT** (a record; nothing is decided by it). The test: from the arguments that the probe
handed to it (caught by the hook) I count again with a rule of my own (`code/cc_recount.py`: the vessels between
junctions and the graph built by me, blocks by networkx; and a second method without blocks: random conductances, one
sparse solve, a vessel is on a way when it carries a current).

| build | record: of the bed on no way after the removal (pieces, mm; in what is saved; widest) | my recount | by currents |
|---|---|---|---|
| F, eye 6929, 3 mm | 70, 0.56578 mm; 47, 0.36178 mm; 0.14935 mm | the same to 1e-9 | 0 pieces decided otherwise |
| G, eye 6929, 3 mm | taken 70 (47 in what is saved); left 0 | the same | 0 |
| F, eye 6803, 3 mm | 242, 2.0592 mm; 149 in what is saved | the same | - |
| F, eye 6701, 6 mm | 1,024, 8.6955 mm; 792 in what is saved | the same | - |
| F, eye 6928, 4 mm about (0.5, 0) | 666, 5.2201 mm; 636 in what is saved | the same | - |

**A fourth place that no hold against the stages can show, and that acts in order A: `net.left_on_no_way` after the
MENDED removal** (`wire.py`, `net.left_on_no_way = np.r_[left[keep], …]`; the mended bed's stage set the flag in the
delivered function only). With the bound 1.0 mm the flag is False for every piece of every field I built under order A,
so a fault in that line would be invisible there. Tested with a low bound (section 5, the test of `revive`): of 229,811
pieces that the removal left, the 1,839 that it flagged are exactly the 1,839 that lie on no way by my own count. RIGHT.

**Two things about the rule itself that I met while testing** (not faults of the probe; the delivered removal has them):

- *A way may pass through a place on a drawn vessel.* My first version of the second method (every arterial place at one
  pressure, every venous place at another) decided 873 pieces of the built box of one 3 mm field otherwise (of 303,000):
  a part that joins two places of ONE kind counts as "on a way" by the rule of blocks as soon as one of those places also
  carries a live vessel. With the places as unknowns of the solve the two methods agree to the piece. The docstring's "a
  branch joined at places of arteries only [is dead]" holds only when none of those places carries anything else. Rule A4
  as the pattern keeps it is this rule, not "carries blood between an artery and a vein at given pressures".
- The width of a branch is the DIAGONAL of the box of the piece's own block with all that hangs on it, in the plane of the
  nodes as built (before the tables give the vessels their courses), and a branch goes when it is `<=` the bound.
