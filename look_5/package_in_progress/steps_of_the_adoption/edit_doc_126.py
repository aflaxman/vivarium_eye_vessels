"""The text of docs/model.md, 12.6, on the map and on the steps: python edit_doc_126.py TREE   (the counts of eleven eyes are filled in by another script)"""
import sys; p=sys.argv[1]+"/docs/model.md"; s=open(p).read()
for a,b in (
('''  the engine lays more of them than pictures show; the turn is whole and gone at the two distances
  `side_tree_away_mm` from the fovea. Then it is turned by *eddies*, about places of the tissue,
''','''  the engine lays more of them than pictures show; the turn is whole and gone at the two distances
  `side_tree_away_mm` from the fovea. Nearer to the fovea it is turned the other way, towards the
  horizontal, by `side_tree_arch` sin 2a between the distances `side_tree_arch_mm`: a vessel that
  comes from above or below is turned the more the nearer it is to the fovea, and so arches past
  it. Then it is turned by *eddies*, about places of the tissue,
'''),
('''  leaves its vessel square. Where a branch went, nothing leaves the vessel any more, so the vessel
  keeps the lumen that it had: the widest row that goes on from there begins with it and thins by
  `side_tree_lost_taper_um` a mm until it has the lumen of its own row, and a row that is wider so
  is wider than its segment. A kept vessel''','''  leaves its vessel square. Where a branch went, nothing leaves the vessel any more, and nothing
  leaves it where a single row hangs on another, though near the end of a vessel its lumen falls
  there by the flow of one tissue site, from 25 to 20 um within one segment. There the vessel
  keeps the lumen that it had: the widest row that goes on from there begins with it and thins by
  `side_tree_lost_taper_um` a mm until it has the lumen of its own row, and a row that is wider so
  is wider than its segment. A kept vessel'''),
('''Vessels that do not cross in the node table do not cross where that map brings them, as long as it
is one-to-one. The turn about the fovea is that for every `side_tree_away` below 0.5, and more is
refused. An eddy''','''**The arch** is a device of the drawing as the eddies are. In four published pictures of the
superficial slab the larger vessels run towards the fovea no more often than round it, those of the
engine run towards it.

Vessels that do not cross in the node table do not cross where that map brings them, as long as it
is one-to-one. The turn about the fovea is that as long as it is below 0.5 at every distance, the
turn away from the horizontal and the arch taken together, and numbers with which it is not are
refused. An eddy'''),
('''to the same bound: refused is a turn with which the root mean square over the ring and that of the
eddies together, as the root of the sum of their squares, are more than 2.''','''to the same bound: refused are numbers with which the root mean square over the ring, that over the
ring in which the arch fades and that of the eddies together, as the root of the sum of their
squares, are more than 2.'''),
):
    assert s.count(a)==1,(s.count(a),a[:90]); s=s.replace(a,b)
open(p,"w").write(s); print("written")
