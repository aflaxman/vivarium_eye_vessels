"""Write the ratings of rater 3 and check them against the manifest."""

import json
import os
import sys

TILES, OUT = sys.argv[1], sys.argv[2]

S_A = "Natural tapering trees, dense capillary bed radial at the fovea, black zone ringed by terminal arcades, grainy with hard contrast"
S_B = "Natural tapering trees with capillary-free strips, crisp grey zone ringed by terminal loops, smeared bed, row-wise streaks"
D_A = "Grainy dotted capillaries on grey haze, vortex units with stems, zone with ragged gradual edge"
D_B = "Dim blunt broken capillary pieces, leaf-like units, large ragged dark zone, row-wise streaked noise"
S_C = "Even-width smooth tubes, polygon foam of even brightness, no perifoveal ring, zone only a soft blob, too clean"
S_D = "Even-width tubes with bright lumps along them, capillaries only as twig scraps, no perifoveal ring, blob noise"
D_C = "Even glowing wire loops edge to edge with no lobules, round speckle disc inside the zone, faint grey ghost bands"
D_D = "Thin unbroken closed cells of even dim brightness, no zone border, blob noise with bright dots"
D_E = "Perfectly even polygon foam, zone a sharp near-circle filled with speckle"

R = {
    "001": (8, 3, 4, S_D + "; trunks pass close to the centre"),
    "002": (95, 9, 9, D_A + "; black shadow band of a large superficial vessel; saturated white motion line"),
    "003": (5, 2, 3, "Smooth white tubes on black with salt noise, dim capillary scraps, no ring, bright dots at junctions, thin grey line through the centre"),
    "004": (72, 7, 7, D_B),
    "005": (8, 3, 4, "Fine even polygon mesh from edge to edge, zone a small soft blob without border, blob noise"),
    "006": (90, 9, 8, D_A + "; strong stellate stems"),
    "007": (85, 9, 8, S_B + "; thick vessel crossing a corner; small zone"),
    "008": (94, 9, 9, D_A + "; two white dashed motion lines across the full width"),
    "009": (85, 8, 8, D_B + "; dark curved shadow band of a superficial vessel"),
    "010": (80, 8, 7, D_B + "; darker shadow band upper right"),
    "011": (88, 9, 8, S_B + "; concentric capillaries around the zone"),
    "012": (90, 9, 8, S_B + "; thick vessel along the bottom; double ring at the zone"),
    "013": (70, 7, 7, D_B + "; very large zone, noisier than the others of its look"),
    "014": (8, 3, 4, "Lightly beaded smooth tubes, fine grey speckle ground, capillary scraps, zone only a soft darkening, trunk passes near the centre"),
    "015": (95, 9, 9, S_A + "; saturated wall of a big vessel cut by the top edge"),
    "016": (10, 3, 4, "Dim net with asterisk nodes of straight spokes, zone a soft darkening without border, blob noise"),
    "017": (88, 9, 8, S_B + "; large star-shaped zone"),
    "018": (93, 9, 9, S_A + "; wide vessels at the edges"),
    "019": (4, 2, 3, "Smooth tubes, even polygon foam in patches, centre dark without ring or border, thin grey line through the centre"),
    "020": (93, 9, 9, S_A + "; small zone, thick vessel lower left"),
    "021": (4, 2, 3, "Smooth white tubes on black, tangle of thin twigs crossing each other and the trunks, no capillary bed, no ring"),
    "022": (4, 2, 3, "Smooth tubes over a dim fine polygon mesh, salt noise, centre dark without border, thin line through the centre"),
    "023": (10, 3, 4, "Tangle of glowing wiggly wires with saturated stretches, no lobules, round speckle disc in the zone, grey line and ghost bands"),
    "024": (72, 7, 7, D_B + "; hooked and curly pieces"),
    "025": (95, 9, 9, S_A + "; very wide vessel across the top; two white motion lines"),
    "026": (2, 2, 3, S_C + "; dot lattice inside the zone; trunk passes close above the centre"),
    "027": (8, 3, 4, "Spider nodes with straight spokes and saturated hubs, zone bounded by a near-circular loop with a round speckle disc, ghost bands"),
    "028": (8, 3, 4, S_D + "; grey streaky ground"),
    "029": (10, 3, 4, D_C + "; thin line across the full width through the zone"),
    "030": (80, 8, 7, D_B + "; clear stem-and-rib units around the zone"),
    "031": (87, 9, 8, S_B + "; scalloped zone edge; thick vessel in a corner"),
    "032": (87, 9, 8, S_B + "; long artery and vein pairs; bright band at the bottom edge"),
    "033": (8, 3, 4, S_D + "; grey streaky ground"),
    "034": (93, 9, 9, S_A + "; polygonal zone outline"),
    "035": (12, 3, 5, D_D + "; wiggly cells, bright blobs on the lines"),
    "036": (90, 9, 8, D_A + "; wide zone"),
    "037": (2, 2, 3, S_C + "; twigs ending blind in the bed; faint line through the zone"),
    "038": (8, 3, 4, "Asterisk nodes at regular spacing, round speckle disc in the zone, thin line across the full width, grey ghost band"),
    "039": (93, 9, 9, S_A + "; round zone; long paired vessels"),
    "040": (8, 2, 4, "Capillaries only in scattered clusters with star nodes, rest speckle; no zone border; pattern fits no real dropout"),
    "041": (8, 3, 4, "Even fine polygon mesh from edge to edge, small soft central darkening without border, blob noise"),
    "042": (2, 2, 3, D_E + "; cells of constant size and brightness"),
    "043": (90, 9, 8, D_A + "; black zone"),
    "044": (3, 2, 3, "Even-width smooth tubes, foam only in patches, twigs ending blind, no perifoveal ring, too clean"),
    "045": (10, 3, 4, "Sparse thin lines with bright blobs, zone without border, blob noise"),
    "046": (8, 3, 4, S_D + "; grey streaky ground"),
    "047": (10, 3, 4, S_D + "; centre grey and ill-defined"),
    "048": (8, 3, 4, S_D + "; cleaner ground"),
    "049": (90, 9, 8, D_A + "; big round zone"),
    "050": (12, 3, 5, D_D + "; wiggly cells"),
    "051": (12, 3, 5, D_D + "; brighter scraps"),
    "052": (95, 9, 9, S_A + "; two white motion lines across the full width"),
    "053": (10, 3, 4, D_C + "; grey line at mid height"),
    "054": (72, 7, 7, D_B),
    "055": (88, 9, 8, S_B + "; thick vessel upper right; double ring at the zone"),
    "056": (7, 3, 4, "Even-width tubes with bright lumps, no capillaries at all, small soft central blob, no perifoveal ring"),
    "057": (10, 3, 4, D_C + "; grey line near mid height"),
    "058": (93, 9, 9, S_A + "; thick vessel bottom right"),
    "059": (92, 9, 8, D_A + "; dark shadow blob of a big vessel at the top edge"),
    "060": (2, 2, 3, D_E + "; ghost bands and a faint line"),
    "061": (90, 9, 8, D_A + "; wide oval zone"),
    "062": (4, 2, 3, "Smooth even-width tubes, faint wiggly net in patches, no perifoveal ring, faint line through the centre"),
    "063": (72, 7, 7, D_B + "; soft zone edge"),
    "064": (85, 9, 8, S_B + "; thick tortuous vessel upper right"),
}

manifest = json.load(open(os.path.join(TILES, "manifest.json")))
ratings = []
for entry in manifest:
    key = entry["file"][5:8]
    p_real, anatomy, instrument, why = R[key]
    assert 0 <= p_real <= 100 and 1 <= anatomy <= 10 and 1 <= instrument <= 10
    ratings.append(
        {"tile": entry["file"], "p_real": p_real, "anatomy": anatomy, "instrument": instrument, "why": why}
    )
assert len(ratings) == len(manifest) == len(R) == 64
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w") as handle:
    json.dump(ratings, handle, indent=1)
check = json.load(open(OUT))
by_slab = {}
for entry, rating in zip(manifest, check):
    by_slab.setdefault(entry["slab"], []).append(rating["p_real"])
print("written", OUT, "tiles", len(check))
for slab, values in by_slab.items():
    print(slab, len(values), "above 50:", sum(v > 50 for v in values), "below 50:", sum(v < 50 for v in values))
