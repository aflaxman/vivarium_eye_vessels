### 8.2 Of what kind: dots along a line, or whole segments

The unmatched pixels of A lie in pieces; and every stretch of A between two forks or ends that is 60 um or
longer is matched as a whole (less than 0.34 of it matched: missing as a whole; more than 0.8: present).

[[pairs:Two acquisitions|OF WHAT KIND::unmatched length in pieces under 30 um; OF WHAT KIND::the same, B moved; OF WHAT KIND::unmatched length in pieces over 80 um; OF WHAT KIND::stretches of 60 um and more: length in stretches missing as wholes; OF WHAT KIND::length in stretches present as wholes; OF WHAT KIND::length in stretches matched in part; OF WHAT KIND::of the unmatched length in such stretches: in stretches missing as wholes||deep]]

(Synthetic references: a quarter of the segments taken out of B gives 0.64 in the last row, breaks of 40
um along every line of B give 0.16; "B moved" is another piece of tissue.)

In the real pairs 55 to 61 % of the unmatched length lies in pieces under 30 um and 3 to 12 % in pieces
over 80 um: mostly dots along lines that both acquisitions have. But 5 to 17 % of the length of the long
stretches is missing as a whole as B lies, where the chain's two seeds give 0.2 to 1.8 %. Before that is
read as segments that come and go, the error of registration has to be out: the centre lines of the wide
vessels lie 8 to 10 um apart after registration (3 to 5 um where nothing was registered) and the reach of
the matching is 15 um. So every long stretch was matched again with B at the best of 25 places within 19
um, each stretch choosing its own (`code/pairs_local.py`); "absent" is the share still missing then, over
the same share for another piece of tissue (the best of 25 places also finds 65 to 85 % of the stretches
of another piece of tissue in a bed this dense, so the raw share understates):

[[pairs:Whole stretches|::stretches of 60 um and more of the line set of A at 0.4 W: share of its length; ::missing as wholes as B lies (less than 0.34 matched at 0.25 W); ::missing as wholes after the best move of B within 19 um; ::the same for another tissue; ::absent: missing after the best move over the same for another tissue; ::displaced: missing as B lies, found after a move; ::present as wholes after the best move; ::unmatched share of those stretches as B lies; ::unmatched share after the best move; ::absent, stretches of 0.5 to 0.65 W; ::absent, stretches above 0.65 W]]

With the error of registration out, whole stretches that one acquisition has and the other lacks are
few, and they are the dim ones:

- Cardiff (one sampling, weeks apart): 10 % of the length of the long stretches is missing as wholes as B
  lies and 1.0 % (SD 2.2 between eyes) after the best move; nine tenths of the "missing" stretches were
  displaced. Corrected for chance that is 5 % absent (4 % in the 25 pairs whose brightest stretches are
  all found); the brightest stretches, which cannot be absent, give 2 to 3 % by the same estimate, the
  stretches of 0.5 to 0.65 W 6 %.
- OCTAGON (3 mm against 6 mm, the first 18 eyes): 18 % as B lies, 3.6 % after the best move, 10 % absent;
  the stretches above 0.65 W 0 %, those of 0.5 to 0.65 W 11 to 14 %, those of 0.4 to 0.5 W 25 to 32 % (few
  and noisy). The same 3 mm scans against themselves at the 6 mm pitch: 0 %. Deep slab: 20 %.
- AROMA (PLEX Elite, a minute apart, the first 25 pairs): 5.8 % as B lies, 0.3 % after the best move, 2.4
  % absent (SD 2.4). B is the fuller 6 mm export here and shows nearly all it has at 0.25 W, so this is
  the pair that is easiest to match.
- The chain's two seeds: 0 % on the Triton in both slabs, 1 % on the PLEX Elite. Speckle as the chain has
  it does not take a stretch of 60 um away.
- What differs lies mostly along stretches that both acquisitions hold: after the best move 15 % (Cardiff)
  and 17 % (OCTAGON) of the length of the long stretches is still unmatched, against 5 % in the chain's
  Triton pairs; in AROMA 7 %, which is what the chain's PLEX Elite pairs have (7 %).

So of the capillary length that is well seen in one single frame (stretches of 60 um and more at 0.4 W,
half to three fifths of the line set), 2 to 10 % is absent from another acquisition as whole stretches:
least a minute apart, more weeks apart, most between a 3 mm and a 6 mm scan. Along the stretches that are
there, two Triton acquisitions differ three times as much as the chain's two, two PLEX Elite acquisitions a
minute apart as much as the chain's.
