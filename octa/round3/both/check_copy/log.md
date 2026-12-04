# Log of the check 'the copy and the rules' (check_copy)

All times UTC, 4 December 2026, read with date -u in the same step.

## 15:08 start
- Folder made. Read the coordinator's notes of 13:12, 13:18, 13:57 (written for the judging stage: they say how the
  probe came to be; no builder's copy exists) and the notes in my task (15:07). No newer note in octa/round3/both/.
- Machine: load 4.4, 9.6 GB free. One process at a time, nice 15, one thread.
- Hard limit kept in mind: nfl.py, assemble.py (both stages' and the probe's) and nfl2/build/design.md are not opened
  in full or in long stretches. Checksums, 'grep ^def', the diffs of field.py/wire.py/beds.py/grow.py, and running.

## 15:20 the probe's lines (point 1, by diff) and the hold against the three stages (point 2)
- Checksums: probe nfl.py = nfl2/build/proto/nfl.py (md5 51768745...), hashing.py = nfl2's; every other file but assemble.py, beds.py,
  field.py, grow.py, wire.py is the same bytes in probe, dead/build/proto and nfl2/build/proto. dead/build/proto0 = combined/proto.
- My own way to the probe's lines: a three-way merge (git merge-file) of dead/build/proto and nfl2/build/proto over combined/proto,
  then diff of the merge against the probe (check_copy/merge/). assemble.py and hashing.py: the probe IS the clean merge (0 lines
  differ), so I did not need to open assemble.py. grow.py: 2 lines (a broken link to a cache raises). wire.py: clean merge, the probe
  adds 53 lines (flag bed0_made in tie_bare_tips; the two 'stays' lines; left_on_no_way and bed0_made after the mended removal;
  _bed0_record). beds.py: both parameter blocks (the conflict resolved by keeping both) + 4 parameters (bed0 'mended', bed0_order
  'after', bed0_in_graph 'stays', nfl.revive False). field.py: against the removal's copy 18 lines: import nfl, the flag, the call
  of nfl.lay in two places (same arguments as nfl2's field.py: checked against the diff combined -> nfl2), the two new arguments
  of wire.prune_dead, the record grow_stats['bed0'].
- I copied the probe to check_copy/proto (md5 of all 25 files equal to judge/proto) and run only the copy. Cache: links in
  check_copy/cache to the grown eyes of both/judge/cache (read only).
- POINT 2, eight builds with my own driver (code/cc_build.py), each a fresh process with a hash seed of its own (411 to 418),
  compared by my own code (code/cc_same_files.py: md5 of the files, then every column value by value with dtype, NaN = NaN):
  D {bed0 before, dead_wide leave}: eye 6003 3 mm and eye 6007 3 mm = combined/networks: nodes the same bytes, the ten columns of
    the segments that both have equal (138,471 and 134,128 rows; the probe has 'mended' more, 0 everywhere), layers the same bytes.
  N {bed0 none}: eye 6002 3 mm and eye 6001 6 mm = dead/build/networks: nodes, segments (11 columns), layers the same bytes.
  M {mended, after, dead_wide leave, revive true}: eye 6004 3 mm and eye 6001 4.5 mm nerve head = nfl2/build/networks: nodes the
    same bytes, ten columns equal (137,783 and 312,880 rows), layers the same bytes.
  D and N with bed0_in_graph 'may_go' (eye 6003, eye 6002): the same again -> with no flagged piece both values of the switch
    give the stages' line (a test of the two 'stays' lines on the paths without a flag).
  None of these six fields was used by the stage (it used 6001/3mm, 6002/3mm+disc, 6003/6mm+disc, 6004/3mm, 6005/6mm, 6001/6mm).
- Read wire.py of the probe in full (allowed). The removal: tree of blocks by networkx on chains; a branch goes when the DIAGONAL of
  the box of its block with all that hangs on it is <= the bound.
- 15:19 queue q_p14 started (hooked builds for points 1 and 4).

## 15:29 point 1 (the probe's own lines, tested) and point 4 (what rules order F out)
- My tools (all my own, code/): cc_probe.py = a build with hooks around nfl.lay, wire.prune_dead, wire._decide/_no_blood,
  wire._bed0_record, wire.tie_bare_tips (the copy's files unchanged; hooks only copy what is handed over) + a dump of the list
  of pieces before the removal and at the end of field.build; cc_lib.py = my counters ('on a way' by blocks on a graph I build,
  and by currents: random conductances, one sparse solve); cc_a4.py = rule A4 on the saved files and on the built box;
  cc_recount.py = the probe's record recounted; cc_cause.py = why a part is on no way; cc_same_tissue.py = rule A1;
  cc_same_files.py = bytes and columns. Every compute goes through one lock (run1.sh, qlib.sh): one process at a time.
- HYPOTHESIS (a) 'nfl.lay may reorder or change the pieces it is handed, then the flag by counting is wrong'. TEST: every column
  of the pieces that stood before the call, the same bytes in the same rows afterwards; nodes likewise. Eye 6929 (not built by
  the stage), 3 mm: F and G: 257,634 pieces before, 332,132 after, all 11 columns and x, y, z the same bytes; appended 74,498 =
  the bed's own count: 49,317 (bed 0, role 9), 25,047 (bed 4, role 11), 15 + 119 ties (bed 4, roles 1 and 2). A (bed laid last):
  253,428 -> 325,747, old rows the same bytes, left_on_no_way extended with False. NOT REFUTED.
- HYPOTHESIS (b) 'the stays lines put the wrong pieces'. TEST: the masks that wire._decide is handed, against masks I compute
  from the flag and the labels. F: stays = 74,498 = every flagged piece, none may go, stays == not drawn & (bed 0 | flag); after
  the removal 74,498 flagged, each flag still on its own piece (rows matched in order by all columns). G: stays empty, all
  74,498 flagged among what may go, 70 flagged taken = the record's 70. A: stays empty, may go = every piece not drawn (232,231),
  no piece with label bed 0 exists. With no flag (D, N paths) both values give the stages' bytes (point 2). NOT REFUTED.
- HYPOTHESIS (c) '_bed0_record counts wrongly'. TEST: recount from the arguments it was handed with my own rule (cc_recount.py),
  blocks and currents. Eye 6929 3 mm F: 70 pieces / 0.56578 mm of the bed on no way, 47 / 0.36178 in what is saved, widest
  0.14935 mm, other beds 0: record = recount to 1e-9, currents decide 0 pieces otherwise. G: 70 taken (47 saved), 0 left: equal.
  Also equal on F of 6803/3mm (242 / 2.0592 mm), 6701/6mm (1,024 / 8.6955 mm), 6928/4mm (666 / 5.2201 mm). NOT REFUTED.
- My first version of the second method (arteries at 1, veins at 0) decided 873 pieces otherwise: a part between two places of
  ONE kind counts as on a way by the rule of blocks when one of the places also feeds the live bed (a way may pass through a
  place). That is the rule's meaning, not a fault of the code; with the places as unknowns the two methods agree to the piece.
  NOTE for the text: 'joined at places of arteries only' is dead only if none of those places carries another live vessel.
- POINT 4 by my counters (not the earlier judges' rows):
  F, eye 6803, 3 mm: saved: ONE island of the bed in the field proper, 24 pieces, 0.2261 mm at (0.638, 1.377), all bed 0.
  F, eye 6928, 4 mm about (0.5, 0): saved: FOUR islands in the field proper, 0.3122 + 0.283 + 0.261 + 0.155 = 1.0112 mm.
  F, eye 6701, 6 mm: saved: ONE bare tip in the field proper, a venule of 10.88 um at (0.0793, -1.2326); no island saved.
  THE CAUSE (cc_cause.py on the dumps): at the end of field.build 242 / 666 / 1,024 pieces on no way, in 6 / 14 / 20 parts, EVERY
  piece made by the bed; every part was on no way ALREADY BEFORE the removal (in the graph with everything in it); every part
  touched capillaries (role 3, not the bed's) that the removal took (28 / 82 / 113 pieces), the island parts nothing else. My own
  peel of free ends takes 218 / 561 / 901 pieces in 54 / 36 / 54 rounds and leaves exactly what is saved as islands (24 pieces
  0.2261 mm; 105 pieces 1.0112 mm; 6701: 123 pieces, none in the field proper). The tip of 6701: its only piece is a tie of the
  bed (role 2, bed 4, flagged), its part (109 pieces, 0.91 mm, all the bed's) hangs on that one drawn node, its 10 neighbours
  were taken by the removal; so the tip is 'touched' when the pattern ties tips, and my peel takes the part whole: bare.
  Under A the same tip (3 mm field) carries one tie of the pattern (role 2, bed 1); nothing on no way.
  => as the findings say; one thing sharper: the bed's pieces were laid on no way (on parts that are dead even with the bed in
  the graph), they did not become dead by the removal.

## 15:40 point 3 so far (order A on eyes that the stage did not build), and the findings of the removal's judge
- Read the coordinator's folder again: no note newer than 13:57. dead/judge/findings.md EXISTS NOW (96 KB): read its sections 0 and 3.
  What it changes for me: (1) its A3 is for the removal WITHOUT a bed: 'bound + one link <= halo + the pad of 0.08 mm, 0 to 0.07 mm
  to spare'; my reading of wire.py agrees on the mechanism (a piece that is dead only because the box ends has the cut end in its
  own branch, so it goes only if it lies within the bound of the edge; farther in it is LEFT STANDING and flagged). (2) Its halo
  runs (0.6 mm: deep-bed pieces differ up to 74 um inside what is saved, the same with the delivered bound: growth's reach) fit
  mine on eye 6931. (3) It built nothing with the mended bed, so the open question for order A stays the one of my task: the bed
  laid afterwards reads the superficial bed in the halo, where a box edge may have killed a part. Nothing else changes.
- A4 by my counters, order A: 3 mm at the fovea of eyes 6929, 6931, 6802 (and 6701); 4 mm about (-0.6, 0.7) of eye 6932 and about
  (0.8, -0.5) of eye 6804: saved field proper: 0 pieces on no way, 0 blind ends, 0 islands, 0 bare tips of 141 to 264 drawn
  tips; built box: 0 pieces on no way anywhere, 0 blind ends anywhere (so the last peel has nothing to take), 0 pieces flagged as
  left standing. The second method (currents) decides 0 pieces otherwise (6929, 6931).
- A2: eye 6931 3 mm, three fresh processes (hash seeds 431 twice with hooks, 777 without): the same md5 of nodes, segments, layers.
- A3 measured, eye 6931 3 mm: halo 1.5 against 1.0: 127,228 pieces, none differs. Halo 0.6 against 1.0: 2 + 2 pieces of the DEEP
  bed without partner, 8 um inside the rim of what is saved (a corner), 3 lumens (0.06 um); nothing in the field proper.
- A1, eye 6933: 3 mm at the fovea in 6 mm (151,929 pieces), 3 mm about (1.2, 0.9) in 6 mm (163,357), the two 3 mm fields in what
  both save (80,450): the same piece for piece, lumen, label, direction.
- THE CASE NOBODY CONSTRUCTED, search 1 (code/cc_search.py, cc_search2.py; eye 6933, the list of pieces before the removal of its
  6 mm field, cut along straight lines as the edge of a smaller built box would cut it, the removal's rule run on the cut graph):
  28 lines on the whole half plane: per line 2,000 to 3,000 pieces (21 to 32 mm) are dead only because of the line and would be
  taken; the DEEPEST lies 0.48 mm from its line; NONE is left standing (no branch wider than 1.0 mm arises from a cut).
  100 lines, 0.1 mm apart, strips: deepest 0.58 mm (any bed), 0.38 mm (superficial bed; median 0.20). So in this eye a part that
  is dead only because a box ends stops at least 0.42 mm (superficial: 0.62 mm) outside what the smaller field saves.
  Queued: the two fields whose box ends at the lines with the deepest superficial part (c1: 2 mm about (-2.0, 1.0), top edge at
  y = 3.4, part at (-2.52, 3.02); c2: 2 mm about (1.0, 2.0), left edge at x = -1.4, part at (-1.05, 3.07)), against the 6 mm field.

## 15:48 the constructed case, the reach, 'revive', the peel and the cut
- Coordinator's folder read again at 15:47: no new note.
- Search 2: eye 6934 (6 mm): 100 strip lines: deepest piece that a line makes the removal take 0.61 mm (any bed), 0.375 mm
  (superficial; median 0.20); 28 half-plane lines: deepest 0.43 mm, NONE left standing. With eye 6933: 56 half-plane lines,
  200 strip lines, two eyes: no part that a cut leaves standing; the deepest part that a cut takes ends 0.39 mm (superficial:
  0.62 mm) outside what the smaller field saves. HYPOTHESIS 'a part that is dead only because the box ends reaches the saved
  edge now that bound = halo': NOT FOUND in two eyes. I could not construct the case.
- The two fields built at the worst lines of eye 6933: c1 (2 mm about (-2.0, 1.0)), c2 (2 mm about (1.0, 2.0)) against the 6 mm
  field: 73,878 and 92,112 pieces in what both save, the same piece for piece, lumen, label, direction. Odd field of eye 6934
  (2.37 mm about (-0.83, 1.31)) in its 6 mm field: 99,727 pieces the same. A4 rows of all of them and of the two 6 mm fields
  (475 and 427 drawn tips in the field proper): nothing.
- A3 measured further, eye 6931 3 mm: halo 0.3 against 1.0: 253 + 196 pieces without partner, ALL of the deep bed or between
  beds (roles 6, 8), up to 0.23 mm inside the rim; nothing in the field proper; no piece of the superficial bed or of the bed of
  the nerve fibre layer. NO HALO against 1.0: 7,214 + 6,835 pieces (72 + 69 mm), farthest from the built edge by bed: deep 0.65,
  between beds 0.45, links of the nerve fibre bed 0.41, superficial 0.375, nerve fibre bed 0.37, intermediate 0.33 mm; lumens
  0.55 mm. So on this eye everything that the edge of a box changes lies within 0.65 mm of it, and what the two steps of the
  order touch (superficial bed, nerve fibre bed, links) within 0.41 mm. (Two more eyes queued.)
- REVIVE and the probe's line that sets left_on_no_way in the MENDED removal (eye 6929 3 mm, order A, bound lowered to 0.2 mm
  so that parts are left standing; code/cc_revive.py): 1,839 pieces flagged (18.596 mm = the removal's record); by my own count
  on the graph the removal left exactly these 1,839 lie on no way: 0 flagged on a way, 0 on no way without flag. Revive off: of
  24,322 link pieces none lands on a node of a flagged piece, no piece of the bed touches one, 0 flagged pieces handed to the
  ears. Revive on: 27 links land on flagged nodes, 1,839 handed, 314 brought onto an ear (3.2 mm). The line is right and the
  sentence of the text is borne; the test can fail (it does with revive on).
- PEEL THEN CUT (code/cc_peelcut.py): in two saved networks every node that is not drawn and has one piece (564; 1,344) lies
  within 0.009 mm of the cut of the save box: the cut is made after the peel, as the text says.
- Fresh eye 7122 grown by me (13.6 s); seeds 7119 to 7124 were named nowhere outside check_numbers/ (which I did not read).

## 15:55 the reach on three eyes, the bare tips, the findings drafted; a last queue started
- NO HALO against the default on two more eyes (3 mm at the fovea, order A; farthest piece without partner from the built edge):
  eye 6802: deep 0.46, between beds 0.47, intermediate 0.32, superficial 0.17, links 0.08, nerve fibre bed 0.03 mm (13 + 27 pieces
  in the field proper); eye 6929: deep 0.47, between beds 0.46, intermediate 0.31, nerve fibre bed 0.27, superficial 0.25, links
  0.22 mm (2 + 18). Halo 0.3 mm: eye 6802: deep 0.33 mm inside the rim (reach 0.63), lumens 0.38 (reach 0.68), 2 + 2 superficial
  pieces 0.02 mm; eye 6929: deep 0.30 (reach 0.60). => measured reach of the pattern under A: at most 0.68 mm (deep bed, lumens:
  growth), 0.41 mm for the superficial bed, the nerve fibre bed and its links. The halo of 1.0 mm has about 0.3 mm to spare here.
- A2 again: the R_ builds (plain driver, hash seeds 471, 481, 491) have the md5 of the hooked builds of the same field and halo
  (431, 452, 451): 25dd5c63/e306f725/5b902963; f4efc137/4049438f/434efa2e; 8fdecf38/b985ec91/9224a8e6.
- A1/A4 on the fresh eye 7122: 3 mm in 6 mm: 142,201 pieces the same; A4 rows clean (159 and 423 drawn tips).
- BARE TIPS: I had written 'the pattern's count of tips left bare = the bed's count, every build'. WRONG for 5 of 19 builds (the
  ones whose built box reaches the nerve head: the bed counts 4 to 16 where the pattern left 14 to 26). First guess (tips that are
  nodes without a drawn piece in the list): REFUTED by a count on eye 6804 at 4 mm built again (all 23 are ends of drawn pieces).
  The line that counts (nfl.py, seven lines read) leaves out the tips in 'roots_used'; 23 - 7 = 16. By its name: tips that the
  bed's ties on the nerve head used. Not read further. None of the 23 lies in what is saved (nearest 0.48 mm outside).
- Findings assembled from parts/ at 15:55 (check_copy/findings.md). Corrected on the way: the number of builds (47), 15 fields
  (not 17) in the hold with the stage's, the lines of nfl.py that I read (72 in seven stretches, not 53).
- A slip of mine, said in the findings: for about half a minute at 15:28 two of my processes ran side by side (I stopped a queue
  to put it behind a lock; its first build ran on beside the last count of the queue before it).
- 15:56 last queue (code/q_last.sh): order G on the three eyes in which F breaks (6803/3 mm, 6928/4 mm, 6701/6 mm), and the
  search for the constructed case on a third eye (7122, 6 mm).

## 16:03 the last queue, and the end
- Order G on the three fields in which F breaks (my builds, my counters): eye 6803 3 mm, eye 6928 4 mm about (0.5, 0), eye 6701
  6 mm: the removal takes exactly the 242 / 666 / 1,024 pieces of the bed that F leaves on no way; saved field proper: nothing on
  no way, no blind end, no island, no bare tip (0 of 150 / 221 / 398; the tip of 6701 is tied by the pattern: 51 bare, 44 tied
  where F had 50 and 43); built box: no dead piece, no free end.
- Search on a THIRD eye (7122, fresh, 6 mm): 100 strip lines: deepest part that a line makes the removal take 0.46 mm (any bed),
  0.435 mm (superficial); 28 half-plane lines: none left standing. All three eyes: 84 half-plane + 300 strip lines; deepest 0.61
  mm (superficial 0.435 mm) from the line, so at least 0.39 mm (0.57 mm) outside what the smaller field saves. NOT CONSTRUCTED.
- 'revive' ON where nothing is flagged (eye 6931 3 mm, hash seed 511): the same md5 of nodes, segments and layers as with it off.
  Eye 7122 6 mm built a second time (hash seed 503 after 456): the same md5 of all three files.
- 52 builds in all. Networks and dumps deleted; kept: code/, rec/ (every row), nets/*.cc.json (the records), merge/ (the merged
  files), parts/, cache/eye7122.pkl (11 MB; the other eyes are links). The folder holds 13 MB. Disk free 9.2 GB when last looked.
- No note of the coordinator newer than 13:57 (looked at 15:08, 15:32, 15:47, 16:03). Nothing was refused by a tool or the service.
  One command was moved to the background by the tool's time limit and ended by itself.
- findings.md written (check_copy/findings.md). Not done: see its section 7.
