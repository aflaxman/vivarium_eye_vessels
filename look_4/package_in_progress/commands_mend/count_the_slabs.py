"""What the superficial and the deep slab of plex_3mm_matched show of the vessels of saved networks, what lies between the two and where they overlap: every
number of docs/model.md, 13.10, of the line of presets.NOT_CLAIMED on the two and of the changelog.

    run.sh wt count_the_slabs.py [--json OUT.json] [--write TREE] [--disc PREFIX] PREFIX [PREFIX ...]

PREFIX names the four files of a network with side trees (PREFIX_nodes.parquet, ...) of 3 mm at the fovea; grow_fields.py makes them. --disc PREFIX is one of 3 mm about
the nerve head. The eyes of the networks are also asked by their layers over the whole fine mesh (they are grown for it if common.py has not kept them, 10 s each).

- By the layers of every eye, on a lattice of 0.02 mm: over what share of a region the deep slab begins above the end of the superficial one, by how much at the most,
  and how much tissue lies between the two at the least where it does not. The regions go by the distance from the fovea and from the rim of the disc.
- By the networks: how thick the slabs and the tissue between them are by rings about the fovea, and how much of the length of every bed lies in the superficial slab, in
  the deep one, in both and in neither. A place of a vessel lies in a slab where one of the depth cells of its lumen (5 um high) belongs to the slab: the rule of the scene and
  of the labels, worked out here a second time from the tables of the network, the layer file and the rule of the slab. A piece is asked in parts of 2.5 um at the most.
- What the superficial slab would hold with its cut at other offsets.

With --write TREE the numbers go into the module, the document and the changelog (all of them or none). Words that say what the numbers mean are not written: the script prints
what is to be read against them."""

import argparse
import json
import re
import sys
import textwrap
from pathlib import Path

import numpy as np
from common import clock, eye

np.seterr(all="raise")
from vivarium_eye_vessels.octa import presets
from vivarium_eye_vessels.octa.surfaces import from_layer_grid, slab_bounds
from vivarium_eye_vessels.retina import capillaries, interchange

PRESET = "plex_3mm_matched"
CELL_UM, PART_MM, LATTICE_MM = 5.0, 0.0025, 0.02
EDGES = (0.0, 0.45, 0.8, 1.2, np.inf)
RINGS = ("to 0.45", "0.45 to 0.8", "0.8 to 1.2", "beyond 1.2")
OFFSETS = (12, 7, 2, 0, -5, -10, -12, -15, -18, -21, -25)
BEDS = {1: "superficial", 2: "intermediate", 3: "deep", 4: "vessels between beds", 0: "nerve fibre layer"}
SUPERFICIAL, DEEP, BOTH, NEITHER = 0, 1, 2, 3
device = presets.PRESETS[PRESET]
UPPER, LOWER = device.slabs["superficial"], device.slabs["deep"]


def by_region(seed):
    """What the layers of an eye say of the two slabs over its fine mesh, by region: the share of the area on which both have the same tissue, the greatest overlap and the
    least tissue between the two, um."""
    state, _ = eye(seed)
    layers = capillaries.eye_layers(state, capillaries.SIDE_TREE_LAYERS)
    axis_x, axis_y = state["params"]["fine_axes"]
    step = interchange.GRID_STEP
    x = step * np.arange(np.floor(-axis_x / step) - 1, np.ceil(axis_x / step) + 2)
    y = step * np.arange(np.floor(-axis_y / step) - 1, np.ceil(axis_y / step) + 2)
    grid_x, grid_y = np.meshgrid(x, y)
    of_layers = layers.boundaries(grid_x, grid_y)
    grid = {"x": x, "y": y, interchange.SURFACES[0]: np.zeros(grid_x.shape, np.float32)}
    for name in interchange.SURFACES[1:]:
        grid[name] = of_layers[name].astype(np.float32)
    surfaces = from_layer_grid(grid)
    at_x, at_y = np.meshgrid(np.arange(-axis_x, axis_x, LATTICE_MM), np.arange(-axis_y, axis_y, LATTICE_MM))
    fine = (at_x / axis_x) ** 2 + (at_y / axis_y) ** 2 <= 1.0
    at_x, at_y = at_x[fine], at_y[fine]
    _, end = slab_bounds(surfaces, UPPER, at_x, at_y)
    beginning, _ = slab_bounds(surfaces, LOWER, at_x, at_y)
    between = beginning - end
    (disc_x, disc_y), radius = state["anat"]["disc"], float(state["anat"]["disc_radius"])
    of_fovea = np.hypot(at_x, at_y)
    of_rim = np.hypot(at_x - disc_x, at_y - disc_y) - radius
    about = np.maximum(np.abs(at_x - disc_x), np.abs(at_y - disc_y)) <= device.field_mm / 2
    regions = {
        "within 3 mm of the fovea": of_fovea <= 3.0,
        "on the disc": of_rim <= 0.0,
        "within 0.1 mm of its rim": (of_rim > 0.0) & (of_rim <= 0.1),
        "0.1 to 0.5 mm from it": (of_rim > 0.1) & (of_rim <= 0.5),
        "0.5 to 1 mm from it": (of_rim > 0.5) & (of_rim <= 1.0),
        "1 to 1.5 mm from it": (of_rim > 1.0) & (of_rim <= 1.5),
        "farther from it": of_rim > 1.5,
        "a field of 3 mm about the disc": about,
    }
    return {
        name: {
            "overlaps": float((between[here] < 0.0).mean()),
            "most_um": float(max(-between[here].min(), 0.0)),
            "median_um": float(np.median(-between[here][between[here] < 0.0])) if (between[here] < 0.0).any() else 0.0,
            "least_between_um": float(max(between[here].min(), 0.0)),
        }
        for name, here in regions.items()
    }


def cells_of(rule, top, bottom):
    """The first depth cell of a slab and the first below it: a cell belongs where its centre lies at or below the top and above the bottom, and in a slab from the inner
    surface wherever it lies above the bottom."""
    first = np.full(top.shape, -np.inf) if rule.top[0] == "ILM" else np.ceil((top - CELL_UM / 2) / CELL_UM)
    return first, np.ceil((bottom - CELL_UM / 2) / CELL_UM)


def of_a_network(prefix):
    """How thick the slabs of a field are by rings, and how much of every bed they hold."""
    nodes, segments, meta, grid = interchange.load(prefix)
    if not meta.get("side_trees") or meta["field"]["side"] < device.field_mm:
        sys.exit(f"{prefix}: no field of {device.field_mm:g} mm with side trees")
    surfaces = from_layer_grid(grid)
    centre, half = np.array(meta["field"]["centre"], dtype=float), device.field_mm / 2
    fovea = np.array(meta["anat"]["fovea"], dtype=float)
    along = (np.arange(device.a_scans) + 0.5) * device.field_mm / device.a_scans - half
    x, y = np.meshgrid(centre[0] + along, centre[1] + along)
    ring = np.digitize(np.hypot(x - fovea[0], y - fovea[1]), EDGES) - 1
    (up, down), (deep_up, deep_down) = (slab_bounds(surfaces, rule, x, y) for rule in (UPPER, LOWER))
    thick = {
        name: [float(np.median(np.maximum(down, 0)[ring == n] - np.maximum(up, 0)[ring == n])), float(np.median((deep_up - down)[ring == n])), float(np.median((deep_down - deep_up)[ring == n]))]
        for n, name in enumerate(RINGS)
        if (ring == n).any()
    }
    place, depth_um = nodes[["x", "y"]].to_numpy(dtype=float), 1000.0 * nodes["depth"].to_numpy(dtype=float)
    a, b = segments["a"].to_numpy(), segments["b"].to_numpy()
    long = np.sqrt(((place[b] - place[a]) ** 2).sum(axis=1) + ((depth_um[b] - depth_um[a]) / 1000.0) ** 2)
    count = np.maximum(np.ceil(long / PART_MM), 1).astype(int)
    of = np.repeat(np.arange(len(a)), count)
    t = (np.arange(len(of)) - np.repeat(np.cumsum(count) - count, count) + 0.5) / count[of]
    at = place[a[of]] + t[:, None] * (place[b[of]] - place[a[of]])
    z = depth_um[a[of]] + t * (depth_um[b[of]] - depth_um[a[of]])
    inside = (np.abs(at - centre) <= half).all(axis=1)
    of, at, z = of[inside], at[inside], z[inside]
    length, lumen_um = (long / count)[of], 1000.0 * segments["radius"].to_numpy(dtype=float)[of] - device.scatter_inset_um
    away = np.hypot(*(at - fovea).T)
    ring = np.digitize(away, EDGES) - 1
    held = {}
    for name, rule in (("superficial", UPPER), ("deep", LOWER)):
        first, end = cells_of(rule, *slab_bounds(surfaces, rule, at[:, 0], at[:, 1]))
        held[name] = (first < end) & (np.floor((z - lumen_um) / CELL_UM) < end) & (np.floor((z + lumen_um) / CELL_UM) >= first)
    s, d = held["superficial"], held["deep"]
    way = np.select([s & ~d, d & ~s, s & d], [SUPERFICIAL, DEEP, BOTH], NEITHER)
    drawn = np.isin(segments["role"].to_numpy()[of], interchange.TREE_ROLES)
    bed = np.where(drawn, -1, segments["bed"].to_numpy()[of])
    shares = {}
    for number, name in ((-1, "drawn vessels"), *BEDS.items()):
        for n, where in enumerate(("all", *RINGS)):
            here = (bed == number) & (True if n == 0 else ring == n - 1)
            mm = float(length[here].sum())
            shares.setdefault(name, {})[where] = [float(length[here & (way == one)].sum() / mm) for one in range(4)] if mm else None
    # where the last of the deep bed that lies in neither slab lies, from the fovea
    lost = (bed == 3) & (way == NEITHER)
    order = np.argsort(away[lost])
    run = np.cumsum(length[lost][order]) / max(length[lost].sum(), 1e-9)
    of_the_deep = float(away[lost][order][np.searchsorted(run, 0.99)]) if lost.any() else 0.0
    beyond = float(length[lost & (away > 0.8)].sum() / max(length[lost].sum(), 1e-9))
    # what the superficial slab would hold of two beds with other cuts
    top, _ = slab_bounds(surfaces, UPPER, at[:, 0], at[:, 1])
    level, by_offset = surfaces.boundary(UPPER.bottom[0], at[:, 0], at[:, 1]), {}
    for offset in OFFSETS:
        _, end = cells_of(UPPER, top, np.maximum(level + offset, top))
        reaches = np.floor((z - lumen_um) / CELL_UM) < end
        by_offset[offset] = [float(length[(bed == one) & reaches].sum() / length[bed == one].sum()) for one in (1, 2)]
    # the middle of the fovea in which the superficial slab has no thickness
    none = np.maximum(down, 0) - np.maximum(up, 0) <= 0
    without = float(np.hypot(x - fovea[0], y - fovea[1])[none].max()) if none.any() else 0.0
    begins, ends = slab_bounds(surfaces, UPPER, at[:, 0], at[:, 1])
    over_none = float(1000.0 * length[np.maximum(ends, 0) - np.maximum(begins, 0) <= 0].sum())
    flat = np.hypot(*(place[b] - place[a]).T)
    between_beds = (segments["bed"].to_numpy() == 4) & ~np.isin(segments["role"].to_numpy(), interchange.TREE_ROLES)
    return {
        "seed": int(meta["seed"]), "thick": thick, "shares": shares, "by_offset": by_offset, "deep_in_neither_to_mm": of_the_deep, "no_superficial_to_mm": without,
        "deep_in_neither_beyond_0.8": beyond, "um_over_no_superficial": over_none, "plane_over_space_between_beds": float(flat[between_beds].sum() / long[between_beds].sum()),
    }


parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
parser.add_argument("--json", type=Path)
parser.add_argument("--write", type=Path, metavar="TREE")
parser.add_argument("--disc", metavar="PREFIX")
parser.add_argument("prefixes", nargs="+")
given = parser.parse_args()
print(f"{PRESET}: superficial slab {UPPER.top} to {UPPER.bottom}, deep slab {LOWER.top} to {LOWER.bottom}; digest {presets.digest(device)[:12]}")
nets = [of_a_network(prefix) for prefix in given.prefixes]
print(clock(), f"{len(nets)} networks read: eyes {', '.join(str(net['seed']) for net in nets)}", flush=True)
of_eyes = {net["seed"]: by_region(net["seed"]) for net in nets}
print(clock(), "the layers of the same eyes read", flush=True)
of_disc = of_a_network(given.disc) if given.disc else None
if given.json:
    given.json.write_text(json.dumps({"networks": nets, "regions": of_eyes, "disc": of_disc}, indent=1))


def over(values):
    """Median, least and greatest of one number for each eye."""
    values = [value for value in values if value is not None]
    return (float(np.median(values)), min(values), max(values)) if values else None


def span(values, digits=0, times=1.0):
    """The least to the greatest, in the digits of the document."""
    _, least, greatest = over(values)
    least, greatest = (f"{times * value:.{digits}f}" for value in (least, greatest))
    return least if least == greatest else f"{least} to {greatest}"


def share(name, ring, *ways):
    """The shares of the length of a bed in a ring, per cent, summed over some of the four ways, one number for each network."""
    rows = [net["shares"][name].get(ring) for net in nets]
    return [None if row is None else 100.0 * sum(row[one] for one in ways) for row in rows]


def median(values):
    got = over(values)
    return f"{got[0]:.0f}" if got else "-"


print("\nBy the layers of the eyes over their fine mesh, least to greatest over the eyes:")
regions = {}
for name in next(iter(of_eyes.values())):
    of = {key: [row[name][key] for row in of_eyes.values()] for key in ("overlaps", "most_um", "median_um", "least_between_um")}
    regions[name] = of
    print(f"  {name:32s} overlap on {span(of['overlaps'], 1, 100.0)} % of the area, by {span(of['most_um'], 1)} um at the most ({span(of['median_um'], 1)} in the median); tissue between, least {span(of['least_between_um'], 1)} um")
print("\nThe beds in fields of 3 mm at the fovea, % of the length (superficial slab, deep slab, both, neither), least to greatest:")
for name in ("drawn vessels", *BEDS.values()):
    print(f"  {name:22s} " + "; ".join(span(share(name, "all", *ways), 1) for ways in ((SUPERFICIAL, BOTH), (DEEP, BOTH), (BOTH,), (NEITHER,))))
print(f"  99 % of what neither has of the deep bed lies within {span([net['deep_in_neither_to_mm'] for net in nets], 2)} mm of the fovea, and {span([net['deep_in_neither_beyond_0.8'] for net in nets], 2, 100.0)} % beyond 0.8 mm")
print(f"  the superficial slab has no thickness out to {median([100 * net['no_superficial_to_mm'] for net in nets])} hundredths of a mm ({span([net['no_superficial_to_mm'] for net in nets], 2)}); vessels over places where it has none: {sum(net['um_over_no_superficial'] for net in nets):.1f} um in all")
print(f"  the vessels between beds have {span([net['plane_over_space_between_beds'] for net in nets], 2)} of their length in the plane")
rows, shares = {}, {}
for name in ("intermediate", "deep", "vessels between beds"):
    shares[name] = [span(share(name, "all", *ways)) for ways in ((SUPERFICIAL, BOTH), (DEEP, BOTH), (NEITHER,))]
    rows[name] = f"| {name} | " + " | ".join(shares[name]) + " |"
for ring in RINGS:
    thick = [median([net["thick"].get(ring, [None] * 3)[n] for net in nets]) for n in range(3)]
    of_two = ", ".join(median(share("intermediate", ring, *ways)) for ways in ((SUPERFICIAL, BOTH), (DEEP, BOTH), (NEITHER,)))
    rows[ring] = f"| {ring} | " + " | ".join(thick) + f" | {of_two} | {median(share('deep', ring, DEEP, BOTH))}, {median(share('deep', ring, NEITHER))} |"


def of_a_region(name):
    of = regions[name]
    most = over(of["most_um"])[2]
    overlaps = span(of["overlaps"], 0, 100.0)
    if 0.0 < over(of["overlaps"])[2] < 0.005:
        overlaps = "below 1"
    least = f"none; {over(of['least_between_um'])[1]:.0f} um of tissue between them at the least"
    return f"| {name} | {overlaps} | " + (least if most == 0.0 else f"{span(of['most_um'])}") + " |"


rows |= {f"region {name}": of_a_region(name) for name in regions}
at = {offset: [f"{100 * over([net['by_offset'][offset][n] for net in nets])[0]:.0f}" for n in (0, 1)] for offset in OFFSETS}
print("\nRows of the tables of docs/model.md, 13.10:\n" + "\n".join(rows.values()))
print("\nWhat the superficial slab would hold with its cut at other offsets, % of the length (medians), superficial bed and intermediate bed: " + "; ".join(f"{o:+d} um {s} and {i}" for o, (s, i) in at.items()))
if of_disc:
    both = {name: 100 * of_disc["shares"][name]["all"][BOTH] for name in ("superficial", "drawn vessels", "intermediate", "deep", "nerve fibre layer")}
    neither = {name: 100 * of_disc["shares"][name]["all"][NEITHER] for name in ("intermediate", "deep") if of_disc["shares"][name]["all"]}
    print(f"\nThe field about the disc of eye {of_disc['seed']}: in both slabs, % of the length: " + "; ".join(f"{name} {value:.1f}" for name, value in both.items()) + "; in neither: " + "; ".join(f"{name} {value:.1f}" for name, value in neither.items()))
print("\nTo be read against the numbers: 'most of the intermediate bed'; 'all of it within 0.8 mm of the fovea' (of what neither has of the deep bed); in 13.10 the sentences below the table by distance, and that the drawn "
      "vessels, the bed of the nerve fibre layer and the superficial bed lie in the superficial slab whole at the fovea; and the names of the eyes.")

if given.write:
    if UPPER.bottom[0] != "IPL_INL" or not of_disc:
        sys.exit("Nothing is written: the sentences are of a superficial slab that is cut at IPL_INL, and need the field about a disc (--disc)")
    in_words = ("no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve")
    eyes = in_words[len(nets)] if len(nets) < len(in_words) else str(len(nets))
    A = r"\d+(?: to \d+)?"
    W = r"\s+"
    about, on = regions["a field of 3 mm about the disc"], regions["on the disc"]
    greatest = f"{max(over(about['most_um'])[2], over(on['most_um'])[2]):.0f}"
    first, last = "**The two single slabs of `plex_3mm_matched` have no border in", "**The drift of `plex_3mm_matched`"
    changes = {
        "src/vivarium_eye_vessels/octa/presets.py": [
            (rf"(fovea of )\w+( eyes with side trees ){A}( % of the length of the intermediate)", (eyes, shares["intermediate"][2])),
            (rf"(bed is in neither slab, ){A}( % in the deep one and ){A}( % in the superficial)", (shares["intermediate"][1], shares["intermediate"][0])),
            (rf"(of the deep bed ){A}( % in neither, all of it within)", (shares["deep"][2],)),
            (rf"(two overlap, by up to )\d+( um and over ){A}( % of a field)", (greatest, span(about["overlaps"], 0, 100.0))),
        ],
        "docs/model.md": [
            *((rf"^(){re.escape(row[: row.index(' | ', 2)])} \|[^\n]*()$", (row,)) for row in rows.values()),
            (rf"(cut{W}at{W}`IPL_INL`{W}itself{W}that{W}slab{W}would{W}hold{W}){A}({W}%{W}of{W}its{W}length)", (at[0][1],)),
            (rf"(cut{W}5,{W}10,{W}12,{W}15,{W}18{W}and{W}21{W}um{W}above{W}it{W})\d+,{W}\d+,{W}\d+,{W}\d+,{W}\d+{W}and{W}\d+({W}%)", (", ".join(at[o][1] for o in (-5, -10, -12, -15, -18)) + f" and {at[-21][1]}",)),
            (rf"(3{W}mm{W}at{W}the{W}fovea{W}of{W})\w+({W}eyes{W}with{W}side{W}trees{W}\(2001)", (eyes,)),
            (rf"(the{W}plane{W}of{W}a{W}picture{W}has{W}){A}({W}%{W}of{W}their{W}length)", (span([net["plane_over_space_between_beds"] for net in nets], 0, 100.0),)),
            (
                rf"(out{W}to{W})[\d.]+({W}mm{W}from{W}it{W}\()[\d.]+{W}to{W}[\d.]+({W}by{W}eye\),{W}that{W}slab{W}has{W}no{W}thickness)",
                (f"{over([net['no_superficial_to_mm'] for net in nets])[0]:.2f}", span([net["no_superficial_to_mm"] for net in nets], 2)),
            ),
            (rf"(With{W}offsets{W}of{W})[\d.]+({W}um{W}above{W}`IPL_INL`{W}and{W}of{W})[\d.]+({W}um{W}above{W}`ZEISS_IPL`)", (f"{-UPPER.bottom[1]:g}", f"{-LOWER.top[1]:g}")),
            (rf"(In{W}such{W}a{W}field{W}of{W}eye{W})\d+(,{W})\d+({W}%{W}of{W}the{W}length{W}of{W}the{W}superficial{W}bed{W}and{W})\d+({W}%{W}of{W}that{W}of{W}the{W}drawn{W}vessels{W}lie{W}in{W}both)",
             (str(of_disc["seed"]), f"{both['superficial']:.0f}", f"{both['drawn vessels']:.0f}")),
        ],
        "CHANGELOG.rst": [
            (rf"(and{W}with{W}it{W})\d+(?:{W}to{W}\d+)?({W}%{W}of{W}the{W}length{W}of{W}the{W}intermediate{W}bed{W}and{W})\d+(?:{W}to{W}\d+)?({W}%{W}of{W}that{W}of{W}the{W}deep)", (shares["intermediate"][2], shares["deep"][2])),
            (rf"(in{W}fields{W}of{W}3{W}mm{W}at{W}the{W}fovea{W}of{W})\w+({W}eyes{W}\(``docs/model.md``,{W}13\.10\))", (eyes,)),
        ],
    }
    texts, wrong = {}, 0
    for file, edits in changes.items():
        text = (given.write / file).read_text(encoding="utf-8")
        begin, stop = (text.index(first), text.index(last)) if file == "docs/model.md" else (0, len(text))
        part = text[begin:stop]
        for pattern, values in edits:
            if file.endswith(".py"):
                pattern = pattern.replace(" ", r'(?: "\n\s+"| )')

            def laid(found, values=values):
                kept = found.groups()
                return "".join(kept[n] + (values[n] if n < len(values) else "") for n in range(len(kept)))

            part, count = re.subn(pattern, laid, part, flags=re.M)
            if count != 1:
                wrong += 1
                print(f"{pattern!r} stands {count} times in {file}")
        if file == "docs/model.md":
            # the paragraphs are wrapped again as wide as the file has its lines
            part = "\n\n".join(
                block if block.startswith("|") or len(block) < 99 else textwrap.fill(" ".join(block.split()), 98, break_long_words=False, break_on_hyphens=False)
                for block in part.split("\n\n")
            )
        texts[file] = text[:begin] + part + text[stop:]
    if wrong:
        sys.exit("Nothing is written")
    for file, text in texts.items():
        same = text == (given.write / file).read_text(encoding="utf-8")
        (given.write / file).write_text(text, encoding="utf-8")
        print(f"{file}: {'as it was' if same else 'written'}")
        long = [n for n, line in enumerate(text.split("\n"), 1) if file.endswith((".py", ".rst")) and len(line) > (94 if file.endswith(".py") else 78)]
        if long:
            print(f"  lines that have grown too long, to be broken by hand: {long}")
