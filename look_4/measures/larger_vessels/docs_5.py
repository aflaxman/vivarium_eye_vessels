import sys; sys.path.insert(0,"/dev/shm/look2")
from docedit import edit, wrap
M="docs/model.md"
edit(M,[
("how much of the slab it takes, the powers of either grey and the background that the slab loses then.","how much of the slab it takes, the power of the grey that it leaves and the background that the slab loses then."),
("the noise of the inner zone, the levels of the two greys that the removal leaves in the deep slab, and numbers of the deeper beds","the noise of the inner zone, the level of the grey that the removal leaves in the deep slab and the veil beside it, and numbers of the deeper beds"),
])
t=open(M,encoding="utf-8").read()
def ch(a,b,n=1):
    global t
    assert t.count(a)==n,(t.count(a),a[:120]); t=t.replace(a,b)
i=t.index("**The two single slabs of `plex_3mm_matched` have no border in common.**"); j=t.index("**The drift of `plex_3mm_matched` hides most of its events.**",i)
new=wrap("""**The two single slabs of `plex_3mm_matched` have no border in common.** The superficial slab ends a little below the border of the inner plexiform and the inner nuclear layer, and the deep one begins above the place of the published rule (13.3). Within some 0.8 mm of the fovea the second place lies deeper than the first, and the tissue between the two is in neither slab. Farther out it lies higher: the two slabs overlap, and both show what lies in both. On and about the nerve head they overlap most, because `IPL_INL` goes down with the whole of the nerve fibre layer, which is thick there, and `ZEISS_IPL` with 0.7 of it (13.2). With offsets of 2 um below `IPL_INL` and of 45 um above `ZEISS_IPL`, by the layers of the eleven eyes below, counted once by a script on a place every 0.02 mm of their fine mesh, least to greatest over the eyes:""")+"""

| Where | Share of the area on which the two slabs overlap, % | The greatest overlap, um |
|---|---|---|
| within 3 mm of the fovea | 92 to 94 | 33 to 45 |
| on the disc | 100 | 128 to 176 |
| within 0.1 mm of its rim | 100 | 110 to 150 |
| 0.1 to 0.5 mm from it | 100 | 101 to 134 |
| 0.5 to 1 mm from it | 100 | 77 to 96 |
| 1 to 1.5 mm from it | 100 | 61 to 72 |
| farther from it | 99 | 51 to 60 |
| a field of 3 mm about the disc | 100 | 128 to 176 |

"""+wrap("""In such a field of eye 12, 84 % of the length of the superficial bed, 61 % of that of the intermediate one and 39 % of that of the drawn vessels lie in both slabs, so that both pictures and the labels of both have them. The two noise zones are the two slabs and overlap as they do.""")+"\n\n"+wrap("""**What the two slabs show of the vessels at the fovea.** Counted once by a script on fields of 3 mm at the fovea of eleven eyes with side trees (2001 to 2008, 11, 12 and 6001): the share of the length of a bed at which a depth cell of the lumen belongs to a slab, by the rule of the labels (13.4), per cent, least to greatest over the eyes. The length is that in space: the vessels between two beds go down steeply, and the plane of a picture has 17 to 23 % of their length. The drawn vessels, the bed of the nerve fibre layer and the superficial bed lie in the superficial slab whole, and next to nothing of them in the deep one.""")+"""

| Bed | In the superficial slab | In the deep slab | In both | In neither |
|---|---|---|---|---|
| intermediate | 61 to 63 | 88 to 93 | 51 to 56 | 0 to 2 |
| deep | 0 | 100 | 0 | 0 |
| vessels between beds | 45 to 50 | 71 to 79 | 18 to 24 | 0 to 1 |

"""+wrap("""By the distance from the fovea, medians over the eyes, each number by itself; where what lies between the two slabs is below 0, they overlap by so much:""")+"""

| From the fovea, mm | Superficial slab, um | Between the two, um | Deep slab, um | Intermediate bed, %: superficial, deep, neither | Deep bed, %: deep, neither |
|---|---|---|---|---|---|
| to 0.45 | 44 | 19 | 92 | 71, 0, 29 | 100, 0 |
| 0.45 to 0.8 | 94 | 6 | 107 | 61, 34, 11 | 100, 0 |
| 0.8 to 1.2 | 120 | -12 | 111 | 61, 91, 0 | 100, 0 |
| beyond 1.2 | 120 | -24 | 105 | 62, 100, 0 | 100, 0 |

"""+wrap("""So the superficial picture has six tenths of the intermediate bed at every distance, those stretches of it that lie higher in its thickness (`middle_level_um`, 12.15). The deep picture has nothing of that bed within 0.45 mm of the fovea, a third of it out to 0.8 mm, nine tenths out to 1.2 mm and all of it farther out, and the deep bed whole wherever it lies. The offset of the cut decides how much of the intermediate bed the superficial slab has: cut at `IPL_INL` itself that slab would hold 53 % of its length, cut 5, 10, 15 and 18 um above it 30, 13, 2 and 0 %, and cut 7 and 12 um below it 82 and 97 %, with the whole superficial bed each time (medians over the same eyes). With the cut of this preset the slab has a thickness everywhere, in the middle of the fovea too. No picture of either slab is of all capillaries of a place, and one capillary can be in both. The slabs `all` and `retina` hold every bed, and so does the truth in depth.""")+"\n\n"
t=t[:i]+new+t[j:]
ch("`plex_3mm_matched` begins its own 24 um above that\nplace;","`plex_3mm_matched` begins its own 45 um above that\nplace;")
open(M,"w",encoding="utf-8").write(t)
