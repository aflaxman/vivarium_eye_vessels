"""The bed of the nerve fibre layer (bed 0): rule 3.6 of the capillary specification as mended in the fourth stage of round 3.

``lay`` puts the bed into the graph of a field after the three grown beds stand and the prototype has taken out what lies on no
way (wire.prune_dead) and tied the bare tips (wire.tie_bare_tips). The text of the rule, item by item, with every hash and
every number, is ``nfl2/build/spec_3_6_amended.md``; ``nfl2/build/design.md`` says what was changed against the first rebuild
(``nfl/build``) and why. The bed reads four things and nothing else:

* the layer model and the traits of the eye (layers.py): thickness of the nerve fibre layer, the disc, the zone;
* the DRAWN VESSELS through an interface (``drawn_interface``): straight pieces, each with its two ends (x, y, depth, the node of
  the graph), the radius of its lumen, artery or vein, and for each end whether the vessel ends there (a tip);
* the SUPERFICIAL BED as it stands (``standing_interface``): the nodes on its capillaries as they are written, each with its
  depth, whether a link may land on it, its lean (the way to a draining place less the way from a feeding place, as the bed
  hands it on: no solve) and whether its vessel was left standing on no way;
* what the removal of the other beds LEFT STANDING ON NO WAY (``left_standing``): pieces that the bed may bring back onto a way.

What is new in this stage:

1. NO REMOVAL AND NO PEEL. A piece of the bed is made only if it lies on an EAR: a way without a repeated node, of at most
   ``ear`` mm of capillary and join, between two different places where the bed hangs on what stands (a landing on the
   superficial bed, the root of a tie on a drawn vessel; not two arteries and not two veins). Whatever is made lies on a way
   from an artery to a vein, in every field, and the rule reads no farther than ``ear`` and the reach of a link (``_ears``).
2. THE WALL IN SPACE: a piece is not made where its axis comes nearer in space to the axis of a drawn piece than the radius
   of that lumen and the clearance (``Walls``).
3. THE NERVE HEAD: the places of the bed are the ends of the parts of its capillaries that lie on the head, the inner end
   feeding and the outer end draining (``_head_ties``); a tip of a drawn vessel at which nothing stands takes the nearest point
   of the bed that stands (``_tip_ties``).
4. Switches that the stage measured one by one: a wander of the courses (``wander_um``), what a capillary does at an end that
   a drawn wall made (``wall_end``), joins that do not stand square (``join_shift``, ``join_spacing``), links that land on
   the two sides of the superficial bed in turn (``link_sides``).

Every choice is a hash of whole numbers that name something of the tissue (sheet, lattice cell, step along a capillary, the
1 um cell of a place); no generator with state is made here; where two things compete the one whose name comes first wins,
and nothing depends on the order of an array.
"""

from __future__ import annotations

import time
from typing import Any

import numpy as np
from scipy.sparse import coo_matrix, csr_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree

import hashing as H
import layers as L
import sprout as SP
import tissue as T
from beds import A1, ARTERY, CAPILLARY, CONNECTING, LINK, MESH, NFL_BED, RPC, STREAMS, SUPERFICIAL, TREE, V1, VEIN

SQRT3 = float(np.sqrt(3.0))
PIECE = 0.010  # mm: the longest piece of a capillary, a join, a link or a tie of this bed
JOIN, TO_BED1, TIE, TIP_TIE, STANDING = 1, 2, 3, 4, 9  # what a piece that is not of a capillary belongs to (a name for hashes)
NET = np.int64(1) << np.int64(40)  # a node of the graph of the field is named NET + its number, beside the bed's own points
LIGHT = 1e-4  # a link, a tie and a piece that was left standing count this share of their length in the length of an ear
