## 1. What is mine, and what I used of others

**Mine** (all in `check_numbers/code/`, written in this run, importing nothing of the stage or of an earlier judge):

| file | what it does |
|---|---|
| `cn_lib.py` | reads a network; matches pieces between networks by their two ends (x, y, depth rounded to 1 nm, order of the ends ignored) and, for what has no partner, once more by geometry (the middle of a piece within 10 nm of an unmatched piece of the same bed: "the same vessel cut otherwise"; this second pass found 0 pieces in every comparison); parts = pieces that hang together through shared nodes |
| `cn_take.py` | task 1: what one state holds and another does not, by bed; parts, widths, distance from the fovea |
| `cn_holes.py` | task 2: the largest empty circle by true distances (points every 1 um along the pieces, the walls of the drawn lumens, the outline of the zone, the nerve head; grid of 6 um, refined to 0.5 um); the slab by depth against the layer file (my own bilinear reading); a drawn mask painted by my own rule (a pixel of 4 um is vessel when its centre lies within radius + 7.5 um of the axis of a piece); closed spaces by connected components of a graph of pixels (scipy.sparse.csgraph, not ndimage.label) |
| `cn_blood.py` | task 3: Poiseuille with the in vivo viscosity law of Pries and Secomb written down from the published formula, my own tree pressures, my own demand field and its hand-over to the roots, my own sparse solve (nodes of degree 2 taken out first, then the junctions, then the nodes between; conservation at every free node checked: the largest imbalance is below 1e-7 of the throughput in every solve) |
| `cn_cut.py` | task 4: the same pieces in two fields of one eye |
| `cn_why.py` | the slab of one network with the superficial bed of another under it: which bed makes order first's surplus of large spaces (section 3.5) |
| `cn_sum.py`, `cn_hold.py`, `cn_final.py`, `cn_findings.py`, `cn_text.py` | tables from the records; my counter beside the stage's on one field; this file, assembled from the records and from `parts/` written by hand |

**Eyes of mine, none of them built with the probe by the stage** (its `rec/build` holds 6701, 6702, 6801, 6803, 6928, 7113 to 7118 only): the judging eyes EYES_LIST, grown eyes copied read-only from the cache of the removal's judge (one checksum held against the stage's cache). Fields: 6 mm and 3 mm at the fovea, each in the states D (the pattern as delivered: `{"bed0": "before", "dead_wide": "leave"}`), A (order after: the probe's defaults) and G (order first, the bed's pieces among what may go: `{"bed0_order": "first", "bed0_in_graph": "may_go"}`); for eye 6929 also 4 mm about (0.5, 0) in the three states; for eye 6802 also 6 mm under F (the bed staying); for eyes 6929 and 6802, D and G at 6 mm were built a second time an hour later for `cn_why.py` (the same md5 of all three files as the first time; the same hash seed, so this is not rule A2). One eye of the stage, 6803 at 4 mm about (0.5, 0) under G and A, for the part by hand. No fresh eye (7119 to 7124) was grown: the time went into six states per eye.

**The probe**: `check_numbers/proto` is a copy of `judge/proto` (25 files, every `.py` the same md5); its `nfl.py` and `hashing.py` are the mended bed's files by checksum (51768745..., 901e304e...). I opened neither `nfl.py` nor `assemble.py` nor the mended bed's `design.md`. I did not read the probe's diffs: the copy is the other checker's task; I ran it.

**Used of the stage or of earlier judges, and why:**
- `judge/code/jb_build.py` (copied as `code/build_one.py`): a wrapper that calls `assemble.make` and writes seconds, memory and checksums. It measures nothing.
- `judge/code/jb_holes.py` with the removal judge's `jd_gaps.py` / `jd_holes.py`, unchanged, ONCE, on my three networks of eye 6802: to hold my counter against the stage's on the same field (section 3.4). No number of mine comes from it.
- `judge/code_b/flow_solve.py` (the second judge's solve), unchanged, ONCE, on my network of eye 6803 under G: to say what that solve gives the pieces that join the patch (section 4.2). Every other number of the blood is from my solve.
- Read, not run: `jb_flowstat.py`, `jd_holes.py`, `jd_gaps.py`, the findings of the stage and of the removal's judge, the records `dead/judge/rec/gaps/e6802.json` and `e6804.json` (the removal judge's largest gaps of two of my eyes, to hold my circles against a third counter).
