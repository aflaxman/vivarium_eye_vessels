# Log: review of version 3 of the capillary specification against the prototype's code

Times are UTC, read from the clock (date -u).

## 3 December

- 21:57 Started. Folder review_code made. Notes in design/v3: NOTE_FROM_THE_COORDINATOR_2053.md (read at 21:57;
  it is about the base and was worked in by the writer). round3/nfl does not exist. Machine: load 8.2 on four
  cores, 11 GB of disk free. Plan: read the ten core files of the prototype function by function, then the
  text of version 3 (3.0 to 3.3, 5, 6, 8, the appendix in full; the rest for what it says of the code), then
  the checks by running, then the reference test in two fresh processes, then the port map.
- 22:04 The reference field in two fresh processes (run/ref_two.sh; the cache of grown eyes in work/cache): the
  first grew eye 6001 itself (14.9 s; its pickle is byte for byte the prototype's cache), the second read it.
  Nodes, segments and layer file of both are byte for byte the delivered network (md5 a21a8da8..., 47045ce9...,
  6fea23fa...); the description differs in seconds and peak memory only. 36.9 s and 20.5 s, 455 MB.
- 22:11 Read in full: the ten core files (hashing, tissue, layers, plan, beds, sprout, bedgrow, wire, field,
  assemble; grow.py, make_networks.py, README.txt beside them); of the text: head, 0.1 to 0.4, 1.1 to 1.3, 2,
  3.0 to 3.4, the rule that is carried of 3.6 and of 4, 5, 6, 8.1, 8.2, the appendix; port_map.md.
  Checks run so far (scripts in run/, one process at nice 15 each):
  K1 k01_reference_files.py: what the delivered networks of eyes 6001 to 6003 hold (counts as the text has them;
     no two nodes within 1e-6 mm; no piece without length; the description's avascular_zone_outline_mm has 59 /
     72 / 68 points that are NOT nodes of ring pieces (0.5 to 6.5 um away); the layer grid starts at the corner
     of the built box and 5 of its 291 x are exactly 0.02 k; one piece of eye 6001 has its middle 0.56 nm inside
     the border of what is saved; pieces by role, bed, kind and unit).
  K2 k02_port_map.py: 160 defs and classes in the ten files; every name stands in port_map.md but the storage
     helper grow.ensure_sprouts.ext.
  K3 k03_params.py: the parameters in force; every default of appendix A.2 that I held against it is the code's;
     the 23 names "read by nothing" are read by nothing.
- 22:11 A second note has arrived (NOTE_FROM_THE_COORDINATOR_2204.md, read at 22:11): the judge of the two designs
  for the thinnest vessels has answered (section 4 is to take the drawn table of the design "dissolve"), and the
  study of the engine has returned. It is for whoever revises the text: the text of 21:52 does not have it. For
  this review it means that the "rule that is carried" of section 4, which I hold against the code, is about to
  be replaced; my findings on 5.1 (places on twigs) and on roles 0 and 1 stand under that reserve. round3/nfl now
  exists (a folder `build`, begun 22:06); nothing of it is worked in.
- 22:26 Checks by running the prototype, all on eye 6001 at 3 mm unless said (scripts in run/, outputs in my
  report):
  C1 seek_cap_deg 50 -> 5: the delivered tables row for row (the turn towards a found vessel never acts).
  C2 rim_arrive_sin, rim_far changed: the same tables (the branch along an inner edge is never opened).
  C3 icp_spread_um 5 -> 50: the same tables (the line of bed_depth(2) is read by nothing).
  C4 the 23 names "read by nothing" and the others of A.3 changed at once: the same tables.
  C5 (a variant of sprout.py, work/variants): the room for a branch probed in the occupancy as the round began
     with it, as step 7 of 3.1 says: 2,859 pieces only in the reference, 3,652 only in the variant, 1,836 with
     another lumen or label. The code probes after the new nodes of the round are entered.
  C6 (c06_courses_and_ring.py; out/c06_eye6001.txt, run again at 22:32 because the head of the first output was
     cut off): 16,489 of the 101,501 vessels of beds 1 to 3 in what is saved are written in more than one piece
     (11,350 longer than 12.5 um in the plane, 4,826 steep steps of 10 um; 29 of the 211 vessels of the ring among
     them); the swing moves 39,654 of their 39,691 points between nodes (built box), by up to 4.7 um; with the two
     ends of these vessels exchanged 39,638 of the points lie elsewhere (up to 7 um).
  C7 the role of the ring: eye 6001 (chain of 211 nodes): only the chain. Eye 6006 (169 nodes): 44 of 720 bins
     hold no sample of the chain, and 27 grown capillaries, 4 to 79 um outside the declared outline, carry the
     role of the ring. In the delivered files of eyes 6006 and 6007 the pieces of role 4 are not one closed chain
     (k05_ring_role.py: 51 and 39 nodes with one such piece).
  C8 (a variant of bedgrow.py): the places counted among "the nodes of a bed" that later rules pick from: 1,389
     pieces only in the reference, 1,241 only in the variant (bed 0: 1,227 / 1,032; between beds 152 / 202; bed
     1: 10 / 7).
  C9 halo 1.5 mm: what is saved is the default build piece for piece, to the last bit (155,275 pieces).
  C10 the field of 1.5 mm at (0.6137, -0.4051) from two fresh processes with PYTHONHASHSEED 0 and 4242: the same
     bytes; its 54,973 pieces are the 54,973 pieces of the 3 mm field with the middle in what it saves, ends,
     lumens and labels to the last bit.
  C16 flow=True: nodes, pieces, lumens and labels row for row as without flow.
  C27 (c27_outlines.py) the largest radius of the declared outline is 0.386 / 0.468 / 0.412 mm in eyes 6001 to
     6003 and that of the inner edge of bed 3 0.531 / 0.617 / 0.664 mm (the text: 0.35, 0.41, 0.41 and 0.48,
     0.54, 0.56).
  C31 (c31_pathway_names.py) no terminal of eyes 6001, 6002, 6003, 6006 is without a site, and no two come to one
     name by the rule of 1.3.
  K6 (k06_reference_test.py) R2 to R5 of 8.1 written as the text says, a fresh build against the delivered
     network: no node, piece, lumen or label differs; R6 cannot be met as written in two places (no x of the
     format's layer grid is bit-equal to an x of the reference file, all 191 are within 1e-9 mm; the reference's
     avascular_zone_outline_mm is the declared outline of 59 points, not the nodes of the ring).
- 22:31 Three more runs: C32 (c32_crossings_left.py) no two vessels of one bed cross in plan without a node in the
  finished graph of eye 6001 (beds 1, 2, 3; searched to 0.05 mm between middles); C33 (variant
  cone_for_every_node) the cone of 7.1 asked of every node, also of the end of a live tip within tip_reach: 5,619
  pieces only in the reference, 8,046 only in the variant, 5,292 with another lumen or label; C6 again for eye
  6001 with the whole output kept.
- 22:32 Outputs kept in out/ (the file-reading checks run again into files; the lines of the building checks
  copied into out/c_builds.txt). The built fields (work/ref/p1_*, p2_*, work/fields) and the cache of grown eyes
  (work/cache, 42 MB) deleted; run/README.txt says how to make them again. 320 kB are left in this folder.
- 22:37 The tool for writing files refuses a report file from this stage ("return findings as text"), so there is
  no report.md: the findings, each with its evidence and the text proposed, are returned to the workflow in the
  structured answer. Their heads, for whoever continues from this log:
   1. (wrong build) 0.2 item 5 and 3.2 step 13: a grown vessel is often two pieces (fused pieces up to 24 um,
      steep steps, vessels of the ring) with a swing, and the text gives a piece of a grown bed no first node
      (bedgrow.py 334-338 sets it by the ways). C6.
   2. (wrong build) 3.1 step 7 and 6.3 item 1: the room for a branch is probed after the new nodes of the round
      are entered (sprout.py 575 before 613-637). C5.
   3. (wrong build) "a node of the bed" in 3.0 (c), 5.2 items 2 to 4 and 3.6 is a node that is no place
      (bedgrow.py 341-349). C8.
   4. (cannot be built) 8.1 R6: outline_mm is held against the prototype's avascular_zone_outline_mm, which is
      the declared outline of 59 / 72 / 68 points and not the nodes of the ring; no x of the format's layer grid
      is bit-equal to an x of the reference file. K1, K6.
   5. (ambiguous) 3.1 7.1: the cone is not asked of the end of a live tip within tip_reach. C33.
   6. (ambiguous) 3.1 step 9h, D6, test 44: with a chain of fewer than 180 nodes grown capillaries up to 80 um
      outside the outline carry the role of the ring (eyes 6006, 6007 of the delivered networks). C7, K5.
   7. (number) 3.2 step 1: the radii are 0.39 / 0.47 / 0.41 and 0.53 / 0.62 / 0.66 mm, not 0.35 / 0.41 / 0.41 and
      0.48 / 0.54 / 0.56; "0.64 mm" is 0.74 mm. C27.
   8. (ambiguous) a noise named without a component (ripple, rim, sleeve) has component 0.
   9. (missing) the venule that ties a radial capillary to a drawn vein has pathway -1. K1.
  10. (minor) a round with a branch reads 0.064 to 0.124 mm, so "0.82 mm by rule" is no bound (1.3 / 1.9 / 2.1
      mm); test 14.
  11. (ambiguous) beds.grow without a room function needs branch_room, which A.3 strikes.
  12. (missing) the edge of the padded box: the occupancy and the lattice clip (sprout.py 86, bedgrow.py 33-34).
  13. (minor) 5.1 items 6 and 7 (twigs of the pathways of the field); wording in 1.3, 7.1, 3.4; tests 15, 17, 18;
      three notes on port_map.md.
  Held and right, among others: the appendix (200 names), every hash with its keys, C1 to C4, C9, C10, C16, C31,
  C32, the reference network from two fresh processes byte for byte, R2 to R5 of 8.1.
  Not checked: the base was not run; sections 7 and 10; fields off the fovea were read, not built.
  The note of 22:04 (section 4 takes the drawn table of "dissolve") is not in the text that was reviewed.
