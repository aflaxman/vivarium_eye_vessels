"""What the superficial and the deep slab of a preset show of the vessels of saved networks, and what lies between the two.

    run.sh wt what_shows.py [--preset NAME] [--json OUT.json] [--write TREE] PREFIX [PREFIX ...]

PREFIX names the four files of a network of the exchange format (PREFIX_nodes.parquet, ...), with or without side trees. For every network, in the field of the
preset about the centre of the network, by rings about the fovea (to 0.45 mm, 0.45 to 0.8, 0.8 to 1.2, beyond):

- how thick the superficial slab, the deep slab and the tissue between the two are (medians over the A-scans, least and greatest), and at how many A-scans the
  deep slab begins above the bottom of the superficial one, so that both have the tissue between;
- how much of the length of every bed, by role and bed, and of the drawn vessels by themselves, lies in the superficial slab alone, in the deep one alone, in both
  and in neither.

A place of a vessel lies in a slab where one of the depth cells of its lumen (5 um high) belongs to the slab: the rule of the scene and of the labels, worked out
here a second time from the tables of the network, the layer file and the rule of the slab. A piece is asked in parts of 2.5 um at the most. "By the axis" asks the
place of the axis alone. Then the same over all networks together (each network one number: median, least, greatest), then where the beds lie
against the surface at which the superficial slab is cut, how much of the superficial and of the intermediate bed that slab would hold with other offsets, and
last the lines "For the sentences" and the rows, which have the numbers that presets.NOT_CLAIMED, docs/model.md 13.10 and CHANGELOG.rst give, in their words.

With --write TREE it writes those numbers into the three files of that tree (all of them or none): the shares of the line of NOT_CLAIMED and of the changelog,
the rows of the two tables, the sentence on the intermediate bed at the rim and the shares by offset of 13.10, and the count of eyes in words. Words that say what the numbers mean ("most", "next to nothing",
"within 0.8 mm of the fovea") are not written: it prints the sentences, and they are to be read against the numbers."""
import argparse
import json
import re
import sys
import textwrap
from pathlib import Path

import numpy as np

np.seterr(all="raise")
from vivarium_eye_vessels.octa import presets
from vivarium_eye_vessels.octa.surfaces import from_layer_grid
from vivarium_eye_vessels.retina import interchange

CELL_UM, PART_MM = 5.0, 0.0025
EDGES = (0.0, 0.45, 0.8, 1.2, np.inf)
RINGS = ("to 0.45", "0.45 to 0.8", "0.8 to 1.2", "beyond 1.2")
WAYS = ("superficial", "deep", "both", "neither")
OFFSETS = (0, -5, -10, -12, -15, -18, -21, -25)
BED_NAMES = {0: "nerve fibre layer", 1: "superficial", 2: "intermediate", 3: "deep", 4: "between beds"}


def bounds(surfaces, rule, x, y):
    """Top and bottom of a slab, um: the bottom nowhere above the top."""
    (upper, over), (lower, under) = rule.top, rule.bottom
    top = surfaces.boundary(upper, x, y) + over
    return top, np.maximum(surfaces.boundary(lower, x, y) + under, top)


def cells_of(rule, top, bottom):
    """The first depth cell of a slab and the first below it: a cell belongs where its centre lies at or below the top and above the bottom, and in a slab from
    the inner surface wherever it lies above the bottom."""
    first = np.full(top.shape, -np.inf) if rule.top[0] == "ILM" else np.ceil((top - CELL_UM / 2) / CELL_UM)
    return first, np.ceil((bottom - CELL_UM / 2) / CELL_UM)


def read(prefix, device):
    nodes, segments, meta, grid = interchange.load(prefix)
    surfaces = from_layer_grid(grid)
    centre, half = np.array(meta["field"]["centre"], dtype=float), device.field_mm / 2
    fovea = np.array(meta["anat"]["fovea"], dtype=float)
    slabs = {name: device.slabs[name] for name in ("superficial", "deep")}
    # the A-scans of the field
    step = device.field_mm / device.a_scans
    along = (np.arange(device.a_scans) + 0.5) * step - half
    x, y = np.meshgrid(centre[0] + along, centre[1] + along)
    ring = np.digitize(np.hypot(x - fovea[0], y - fovea[1]), EDGES) - 1
    (up, down), (deep_up, deep_down) = (bounds(surfaces, rule, x, y) for rule in slabs.values())
    thick = {}
    for n, name in enumerate(RINGS):
        here = ring == n
        if here.any():
            between = deep_up[here] - down[here]
            thick[name] = {
                "superficial": [float(f(np.maximum(down, 0)[here] - np.maximum(up, 0)[here])) for f in (np.median, np.min, np.max)],
                "deep": [float(f(deep_down[here] - deep_up[here])) for f in (np.median, np.min, np.max)],
                "between": [float(f(between)) for f in (np.median, np.min, np.max)],
                "a_scans_in_both": float((between < 0).mean()),
                "no_superficial": float((down[here] <= np.maximum(up[here], 0)).mean()),
            }
    # the pieces, in parts
    place = nodes[["x", "y"]].to_numpy(dtype=float)
    depth_um = 1000.0 * nodes["depth"].to_numpy(dtype=float)
    a, b = segments["a"].to_numpy(), segments["b"].to_numpy()
    long = np.sqrt(((place[b] - place[a]) ** 2).sum(axis=1) + ((depth_um[b] - depth_um[a]) / 1000.0) ** 2)
    count = np.maximum(np.ceil(long / PART_MM), 1).astype(int)
    of = np.repeat(np.arange(len(a)), count)
    t = (np.arange(len(of)) - np.repeat(np.cumsum(count) - count, count) + 0.5) / count[of]
    at = place[a[of]] + t[:, None] * (place[b[of]] - place[a[of]])
    z = depth_um[a[of]] + t * (depth_um[b[of]] - depth_um[a[of]])
    inside = (np.abs(at - centre) <= half).all(axis=1)
    of, at, z = of[inside], at[inside], z[inside]
    length = (long / count)[of]
    lumen_um = 1000.0 * segments["radius"].to_numpy(dtype=float)[of] - device.scatter_inset_um
    ring = np.digitize(np.hypot(*(at - fovea).T), EDGES) - 1
    holds, holds_axis = {}, {}
    for name, rule in slabs.items():
        top, bottom = bounds(surfaces, rule, at[:, 0], at[:, 1])
        first, end = cells_of(rule, top, bottom)
        holds[name] = (np.floor((z - lumen_um) / CELL_UM) < end) & (np.floor((z + lumen_um) / CELL_UM) >= first)
        holds_axis[name] = (z < bottom) & ((z >= top) | (rule.top[0] == "ILM"))
    role, bed = segments["role"].to_numpy()[of], segments["bed"].to_numpy()[of]
    drawn = np.isin(role, interchange.TREE_ROLES)
    # what the superficial slab would hold of two beds if it were cut at another offset
    by_offset = {}
    top, _ = bounds(surfaces, slabs["superficial"], at[:, 0], at[:, 1])
    level = surfaces.boundary(slabs["superficial"].bottom[0], at[:, 0], at[:, 1])
    for offset in OFFSETS:
        _, end = cells_of(slabs["superficial"], top, np.maximum(level + offset, top))
        reaches = np.floor((z - lumen_um) / CELL_UM) < end
        by_offset[offset] = {one: float(length[~drawn & (bed == one) & reaches].sum() / length[~drawn & (bed == one)].sum()) for one in (1, 2)}
    # where the beds lie against the surface at which the superficial slab is cut
    surface = slabs["superficial"].bottom[0]
    below_um = z - surfaces.boundary(surface, at[:, 0], at[:, 1])
    edges = {"surface": surface}
    for n, name in enumerate(RINGS):
        edges[name] = {}
        for what, one, values, shares in (
            ("superficial_lower", 1, below_um + lumen_um, (0.5, 0.95, 0.98)),
            ("intermediate_upper", 2, below_um - lumen_um, (0.02, 0.05, 0.5)),
            ("deep_upper", 3, below_um - lumen_um, (0.02, 0.05, 0.5)),
        ):
            here = ~drawn & (bed == one) & (ring == n)
            if here.any():
                order = np.argsort(values[here])
                run = np.cumsum(length[here][order]) / length[here].sum()
                at_share = np.minimum(np.searchsorted(run, shares), len(run) - 1)
                edges[name][what] = [float(v) for v in values[here][order][at_share]]
    groups = {"drawn vessels": drawn}
    for one in sorted(set(bed[~drawn].tolist())):
        groups[f"bed {one}, {BED_NAMES[one]}"] = ~drawn & (bed == one)
        for r in sorted(set(role[~drawn & (bed == one)].tolist())):
            groups[f"bed {one}, {BED_NAMES[one]}: {interchange.ROLES[r]}"] = ~drawn & (bed == one) & (role == r)
    found = {}
    for name, chosen in groups.items():
        found[name] = {}
        for n, of_ring in enumerate(("all", *RINGS)):
            here = chosen if n == 0 else chosen & (ring == n - 1)
            mm = float(length[here].sum())
            row = {"mm": mm}
            for key, held in (("lumen", holds), ("axis", holds_axis)):
                s, d = held["superficial"][here], held["deep"][here]
                parts = (s & ~d, d & ~s, s & d, ~s & ~d)
                row[key] = [float(length[here][p].sum()) / mm if mm else float("nan") for p in parts]
            found[name][of_ring] = row
    return {"seed": meta["seed"], "side_trees": bool(meta.get("side_trees")), "thickness_um": thick, "length": found, "edges_um": edges, "by_offset": by_offset}


def show(rows):
    print(f"  {'':60s} {'ring, mm':12s} {'length':>9s}   in the superficial slab alone / the deep one alone / both / neither   (by the axis)")
    for name, by_ring in rows.items():
        for ring, row in by_ring.items():
            if row["mm"] <= 0:
                continue
            of_lumen, of_axis = (" / ".join(f"{100 * share:5.1f}" for share in row[key]) for key in ("lumen", "axis"))
            print(f"  {name if ring == 'all' else '':60s} {ring:12s} {row['mm']:7.1f} mm   {of_lumen} %   ({of_axis})")


parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
parser.add_argument("--preset", default="plex_3mm_matched")
parser.add_argument("--json")
parser.add_argument("--short", action="store_true", help="nothing of the single networks, and no roles")
parser.add_argument("--write", type=Path, metavar="TREE", help="write the numbers of the sentences and of the tables into this tree")
parser.add_argument("prefixes", nargs="+")
given = parser.parse_args()
device = presets.PRESETS[given.preset]
print(f"{given.preset}: superficial slab {device.slabs['superficial'].top} to {device.slabs['superficial'].bottom}, deep slab {device.slabs['deep'].top} to {device.slabs['deep'].bottom}; digest {presets.digest(device)[:12]}")
every = {}
for prefix in given.prefixes:
    made = every[prefix] = read(prefix, device)
    if given.short:
        continue
    print(f"\n{prefix}: eye {made['seed']}, {'with' if made['side_trees'] else 'without'} side trees, the field of {device.field_mm:g} mm")
    print("  thickness, um: median (least to greatest) over the A-scans of a ring")
    for ring, row in made["thickness_um"].items():
        said = "; ".join(f"{name} {row[key][0]:.0f} ({row[key][1]:.0f} to {row[key][2]:.0f})" for name, key in (("the superficial slab", "superficial"), ("between the two", "between"), ("the deep slab", "deep")))
        print(f"    {ring:12s} {said}; the deep slab begins above the bottom of the superficial one at {100 * row['a_scans_in_both']:.1f} % of the A-scans, and the superficial slab has no thickness at {100 * row['no_superficial']:.2f} %")
    show(made["length"])
if given.json:
    json.dump(every, open(given.json, "w"), indent=1)

nets = list(every.values())


def over(get):
    """Median, least and greatest over the networks that have it."""
    values = [v for v in (get(net) for net in nets) if v == v]
    return (float(np.median(values)), min(values), max(values)) if values else None


print(f"\nOver {len(nets)} networks ({', '.join(str(net['seed']) for net in nets)}): median (least to greatest) of one number for each")
for ring in RINGS:
    row = {key: over(lambda net: net["thickness_um"].get(ring, {}).get(key, [float("nan")])[0]) for key in ("superficial", "between", "deep")}
    least = over(lambda net: net["thickness_um"].get(ring, {}).get("between", [0, float("nan")])[1])
    print(f"  {ring:12s} thickness, um: superficial {row['superficial'][0]:.0f} ({row['superficial'][1]:.0f} to {row['superficial'][2]:.0f}); between {row['between'][0]:.0f} ({row['between'][1]:.0f} to {row['between'][2]:.0f}), its least at an A-scan {least[1]:.0f}; deep {row['deep'][0]:.0f} ({row['deep'][1]:.0f} to {row['deep'][2]:.0f})")
names = ["drawn vessels", *(f"bed {n}, {BED_NAMES[n]}" for n in range(5))]
for name in names:
    for ring in ("all", *RINGS):
        parts = []
        for number, way in enumerate(WAYS):
            got = over(lambda net: net["length"].get(name, {}).get(ring, {"lumen": [float("nan")] * 4})["lumen"][number])
            parts.append(f"{way} {100 * got[0]:5.1f} ({100 * got[1]:.1f} to {100 * got[2]:.1f})" if got else f"{way} -")
        print(f"  {name if ring == 'all' else '':28s} {ring:12s} % of its length in: {'; '.join(parts)}")


cut = device.slabs["superficial"].bottom
print(f"\nWhere the beds lie against {cut[0]}, um below it (above: with a minus), medians over the networks; the superficial slab ends at {cut[1]:+g}")
for ring in RINGS:
    said = []
    for what, words, number in (
        ("superficial_lower", "95 % of the superficial bed ends above", 1),
        ("intermediate_upper", "95 % of the intermediate bed begins below", 1),
        ("intermediate_upper", "98 % of it below", 0),
        ("deep_upper", "95 % of the deep bed begins below", 1),
    ):
        got = over(lambda net: net["edges_um"][ring].get(what, [float("nan")] * 3)[number])
        if got:
            said.append(f"{words} {got[0]:+.0f} ({got[1]:+.0f} to {got[2]:+.0f})")
    print(f"  {ring:12s} {'; '.join(said)}")


print(f"What the superficial slab would hold of the length of a bed in the field if it ended at {cut[0]} and another offset, %, medians over the networks:")
for offset in OFFSETS:
    of_bed = {one: over(lambda net: net["by_offset"][offset][one]) for one in (1, 2)}
    said = "; ".join(f"{BED_NAMES[one]} {100 * got[0]:.0f} ({100 * got[1]:.0f} to {100 * got[2]:.0f})" for one, got in of_bed.items())
    print(f"  {offset:+d} um: {said}")


def span(got, digits=0):
    least, greatest = f"{100 * got[1]:.{digits}f}", f"{100 * got[2]:.{digits}f}"
    return least if least == greatest else f"{least} to {greatest}"


print("\nFor the sentences (per cent of the length of a bed in the field; least to greatest over the networks, and the median):")
for bed in (1, 2, 3):
    name = f"bed {bed}, {BED_NAMES[bed]}"
    of = {way: over(lambda net: net["length"][name]["all"]["lumen"][number]) for number, way in enumerate(WAYS)}
    in_superficial = over(lambda net: net["length"][name]["all"]["lumen"][0] + net["length"][name]["all"]["lumen"][2])
    in_deep = over(lambda net: net["length"][name]["all"]["lumen"][1] + net["length"][name]["all"]["lumen"][2])
    print(f"  the {BED_NAMES[bed]} bed: in the superficial slab {span(in_superficial)} (median {100 * in_superficial[0]:.0f}); in the deep one {span(in_deep)} (median {100 * in_deep[0]:.0f}); in both {span(of['both'])}; in neither {span(of['neither'])} (median {100 * of['neither'][0]:.0f})")
between = {ring: over(lambda net: net["thickness_um"].get(ring, {}).get("between", [float("nan")])[0]) for ring in RINGS}
print("  tissue between the two slabs, um, medians of a ring over the networks: " + "; ".join(f"{ring}: {got[1]:.0f} to {got[2]:.0f}" for ring, got in between.items() if got))


def of_a_bed(bed, ring, *numbers):
    """The share of the length of a bed in a ring, per cent, summed over some of the four ways: the median over the networks."""
    name = f"bed {bed}, {BED_NAMES[bed]}"

    def one(net):
        row = net["length"].get(name, {}).get(ring)
        return 100 * sum(row["lumen"][number] for number in numbers) if row and row["mm"] > 0 else float("nan")

    got = over(one)
    return f"{got[0]:.0f}" if got else "-"


NAMES_IN_THE_TABLE = {2: "intermediate", 3: "deep", 4: "vessels between beds"}
print("\nRows of the two tables of docs/model.md, 13.10 (the first: least to greatest over the networks; the second: medians over them):")
rows, shares = {}, {}
for bed, called in NAMES_IN_THE_TABLE.items():
    name = f"bed {bed}, {BED_NAMES[bed]}"
    cells = [span(over(lambda net, of=of: sum(net["length"][name]["all"]["lumen"][n] for n in of))) for of in ((0, 2), (1, 2), (3,))]
    shares[called] = cells
    rows[called] = f"| {called} | " + " | ".join(shares[called]) + " |"
for ring in RINGS:
    thick = [over(lambda net, key=key: net["thickness_um"].get(ring, {}).get(key, [float("nan")])[0])[0] for key in ("superficial", "between", "deep")]
    of_two = f"{of_a_bed(2, ring, 0, 2)}, {of_a_bed(2, ring, 1, 2)}, {of_a_bed(2, ring, 3)}"
    rows[ring] = f"| {ring} | " + " | ".join(f"{one:.0f}" for one in thick) + f" | {of_two} | {of_a_bed(3, ring, 1, 2)}, {of_a_bed(3, ring, 3)} |"
print("\n".join(rows.values()))

if given.write:
    if given.preset != "plex_3mm_matched" or cut[0] != "IPL_INL":
        sys.exit("Nothing is written: the sentences are of plex_3mm_matched, whose superficial slab is cut at IPL_INL")
    in_words = ("no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve")
    eyes = in_words[len(nets)] if len(nets) < len(in_words) else str(len(nets))
    of_the_intermediate, neither_of_the_deep = shares["intermediate"], shares["deep"][2]
    at = {offset: f"{100 * over(lambda net: net['by_offset'][offset][2])[0]:.0f}" for offset in OFFSETS}
    A = r"\d+(?: to \d+)?"
    # whether the superficial slab has the intermediate bed at the rim of the avascular zone hangs on where that bed begins (icp_blend of the layers of side trees)
    of_the_first_ring = of_a_bed(2, RINGS[0], 0, 2)
    at_the_rim = of_the_first_ring != "-" and float(of_the_first_ring) >= 5
    of_the_rim = (
        "the intermediate bed at the rim of the avascular zone, where that bed lies as high as the superficial one, and next to nothing of it elsewhere."
        if at_the_rim
        else "next to nothing of the intermediate bed, at the rim of the avascular zone as elsewhere."
    )
    changes = {
        "src/vivarium_eye_vessels/octa/presets.py": [
            (rf"(fovea of )\w+( eyes with side trees ){A}( % of the length of the intermediate)", (eyes, of_the_intermediate[2])),
            (rf"(bed is in neither slab, ){A}( % in the deep one and ){A}( % in the superficial)", (of_the_intermediate[1], of_the_intermediate[0])),
            (rf"(of the deep bed ){A}( % in neither, all of it within)", (neither_of_the_deep,)),
        ],
        "docs/model.md": [
            *((rf"^(){re.escape(row[: row.index(' | ')])} \|[^\n]*()$", (row,)) for row in rows.values()),
            (rf"(cut\s+at\s+`IPL_INL`\s+itself\s+that\s+slab\s+would\s+hold\s+){A}(\s+%\s+of\s+its\s+length)", (at[0],)),
            (r"(cut\s+5,\s+10,\s+12,\s+15,\s+18\s+and\s+21\s+um\s+above\s+it\s+)\d+,\s+\d+,\s+\d+,\s+\d+,\s+\d+\s+and\s+\d+(\s+%)", (", ".join(at[o] for o in (-5, -10, -12, -15, -18)) + f" and {at[-21]}",)),
            (r"(3\s+mm\s+at\s+the\s+fovea\s+of\s+)\w+(\s+eyes\s+with\s+side\s+trees\s+\(2001)", (eyes,)),
            (r"(^So\s+the\s+superficial\s+picture\s+has\s+)[^.]*\.(\s+The\s+deep\s+picture)", (of_the_rim,)),
        ],
        "CHANGELOG.rst": [
            (rf"(and\s+with\s+it\s+)\d+\s+to\s+\d+(\s+%\s+of\s+the\s+length\s+of\s+the\s+intermediate\s+bed\s+and\s+)\d+(?:\s+to\s+\d+)?(\s+%\s+of\s+that\s+of\s+the\s+deep)", (of_the_intermediate[2], neither_of_the_deep)),
            (r"(in\s+fields\s+of\s+3\s+mm\s+at\s+the\s+fovea\s+of\s+)\w+(\s+eyes\s+\(``docs/model.md``,\s+13\.10\))", (eyes,)),
        ],
    }
    texts = {}
    for file, edits in changes.items():
        text = (given.write / file).read_text(encoding="utf-8")
        first = text.index("**The two single slabs of `plex_3mm_matched` do not show every") if file == "docs/model.md" else 0
        last = text.index("**The drift of `plex_3mm_matched`") if file == "docs/model.md" else len(text)
        part = text[first:last]
        for pattern, values in edits:
            def laid(found, values=values):
                kept = found.groups()
                return "".join(kept[n] + (values[n] if n < len(values) else "") for n in range(len(kept)))
            part, count = re.subn(pattern, laid, part, flags=re.M)
            if count != 1:
                sys.exit(f"Nothing is written: {pattern!r} stands {count} times in {file}")
        if file == "docs/model.md":
            begin = part.index("\nSo the superficial picture has ") + 1
            end = part.index("\n\n", begin)
            part = part[:begin] + textwrap.fill(" ".join(part[begin:end].split()), 98, break_long_words=False, break_on_hyphens=False) + part[end:]
        texts[file] = text[:first] + part + text[last:]
    for file, text in texts.items():
        same = text == (given.write / file).read_text(encoding="utf-8")
        (given.write / file).write_text(text, encoding="utf-8")
        print(f"{file}: {'as it was' if same else 'written'}")
    print("To be read against the numbers: the line of NOT_CLAIMED ('most of the intermediate bed', 'all of it within 0.8 mm of the fovea'), the paragraph below the tables "
          "of 13.10, '... Two slabs without one border' in the head of presets.py, 13.3 and the changelog ('next to nothing'), and the names of the eyes in 13.10. no_slab_in_the_pit.py has the place without a slab.")
