"""The table: every quantity a design of this study is held to, the real value beside the network's.

    table(columns, titles) -> text (Markdown)

`columns` are results of `measure.py` (the JSON it writes). One row is one quantity; no row is added to
another and no score is made. The real values of the picture rows come from `real_reference.json`
(`mh_real.py`, from the experiments' records); the values beside the rows of network, labels and flow are
published or measured numbers with their source, typed here once (`PUBLISHED`).

A picture cell is the mean over the acquisitions of a result. With `spread=True` a last column gives the
SD of ONE acquisition, pooled over the columns that have two or more (the root of the mean of their
variances): what two pictures of one network differ by. A column that has nothing in a section is left
out of that section.
"""
from __future__ import annotations

import numpy as np

import mh_pictures as MP
import mh_real as MR

DEVICE_NAME = {"angiovue_3mm": "AngioVue 3 mm", "triton_3mm": "Triton 3 mm"}
REAL_SHORT = {"angiovue_3mm": "ROSE-1 training, 30 scans", "triton_3mm": "OCTAGON, 36 eyes"}

# values that are not measured by the harness's own code on real pictures: (text, source)
PUBLISHED = {
    "circles": ("vessels that stand out in real pictures: 4.5 to 5.3 / 8.9 to 10.1 / 11.9 to 12.6 / 13.7 to 15.5 (Triton, PLEX Elite, AngioVue)", "twigs/log.md, closing section A; twigs/verify/verify_answer.md 1.4"),
    "circle_26": ("9.6 of the vessels that stand out on the 1.2 mm circle look 26 um or wider (Triton)", "twigs/work/real_spokes.json (this harness's count of it: real_reference.json)"),
    "trunks": ("about 9 pairs of arterioles and venules supply the parafovea (Yu 2010, abstract); 7 pairs obvious on a 3 x 3 mm scan (Bonnin 2015, abstract): 14 to 18 vessels, 7 to 9 arterial", "twigs/verify/verify_answer.md 5.1 (PubMed; bodies not read)"),
    "generations": ("about 10 generations within 1.2 mm of an arteriole's length (Yu 2010, abstract)", "twigs/verify/verify_answer.md 5.1"),
    "side_branches": ("no count published; 10 generations in 1.2 mm are about 8 forks per mm if each is a side branch of the main course", "the verification's reading (5.5, item 2)"),
    "orders": ("3.5 orders within 1.2 mm of an arteriole's length (Yu 2010, abstract); orders by lumen: 8.4 / 10.9 / 17.9 / 31.5 um arterial (An 2020)", "twigs/verify/verify_answer.md 5.1; research/plexuses_verified.md row 33"),
    "kept_length": ("4.4 mm/mm2 of labelled vessel drawn 3 pixels or wider (ROSE-O); 2.8 mm/mm2 labelled 'large vessel' (OCTA-500, 3 mm; published label statistics, the set itself is not opened)", "capillaries_spec.md section 4 (E5, design/judging/spec_log.md); research/prior_work_verified.md row 24"),
    "crossings": ("17.2 +- 8.4 artery-vein crossings marked on 39 images (ROSE-O); tolerance of the specification 10 to 28 (G1)", "capillaries_spec.md sections 4 and 7; Ma et al. 2021, Hao et al. 2022"),
    "bifurcations": ("80.5 +- 18.5 bifurcations marked (ROSE-O)", "design/judging/spec_log.md, E5"),
    "pathways": ("9 to 11.6 feeding and 10 to 11 draining per mm2 (An 2020, Cabral 2022): vessels of the third order (17.9 and 18.8 um) where they leave the large vessels", "capillaries_spec.md section 4; verify_answer.md section 7, correction 3"),
    "places": ("no measurement", ""),
    "ways": ("no measurement of a whole way in hand; for scale: 447 um (178 to 817) from the feeding arteriole wider than 8 um to a capillary at the zone (Neriyanuri 2023b)", "research/plexuses_verified.md row 40"),
    "slab": ("no measurement by lumen; the experiment's reading of pictures: fewer vessels that stand out than the node tables hold, and those wider and longer", "continuity/model/model_answer.md (13), (25), N1"),
    "nfl": ("the rule of the specification gives about 2 mm/mm2 in this ring (none temporally)", "continuity/model/model_answer.md N2"),
    "F3_flow": ("19.9 pL/s; tolerance +- 25 %", "capillaries_spec.md section 7, F3"),
    "F3_speed": ("1.18 to 1.49 mm/s (cycle means of five studies); tolerance 1.0 to 1.6", "capillaries_spec.md section 7, F3"),
    "F4": ("0.50 +- 0.056 measured (Bedggood and Metha 2012); at most 0.90 / 0.90 / 0.95", "capillaries_spec.md section 7, F4"),
    "F5": ("about 2 % of capillaries without red cells; at most 0.06 in each bed", "capillaries_spec.md section 7, F5"),
    "F6": ("0.7 +- 0.15 (Hwang 2023)", "capillaries_spec.md section 7, F6"),
    "F7": ("order of 5 to 15 mmHg from arteriole to venule, no measurement in man; reported, with the highest", "capillaries_spec.md section 7, F7"),
    "F8": ("0; at most 0.01", "capillaries_spec.md section 7, F8"),
    "rules": ("0", "capillaries_spec.md 1.2 rule 3, J1"),
}


def _f(value, digits: int = 3) -> str:
    if value is None or (isinstance(value, float) and not np.isfinite(value)):
        return "-"
    return f"{value:.{digits}f}"


def _slash(values: list, digits: int = 1) -> str:
    return " / ".join(_f(v, digits) for v in values)


def _shots(column: dict, device: str, form: str) -> list:
    return ((column.get("pictures") or {}).get("devices", {}).get(device, {}) or {}).get(form) or []


def _mean(values: list):
    v = [x for x in values if x is not None and np.isfinite(x)]
    return float(np.mean(v)) if v else None


def _values(shots: list, getter) -> list:
    """Per component of a row (one for a number, four for circles, five for classes): the values of the
    acquisitions that give it."""
    rows = [r for r in (getter(s) for s in shots) if r is not None]
    return [[v for v in component if v is not None and np.isfinite(v)] for component in zip(*rows)] if rows else []


def _picture_cells(columns: list, device: str, form: str, getter, digits: int, brackets: bool, spread: bool) -> list:
    """One cell per column (mean over the acquisitions; a number alone is followed by its values in
    brackets when `brackets`), and with `spread` a last cell: the pooled SD of one acquisition."""
    cells, variances = [], []
    for column in columns:
        values = _values(_shots(column, device, form), getter)
        if not values or not any(values):
            cells.append("-")
            continue
        means = [float(np.mean(v)) if v else None for v in values]
        text = _slash(means, digits)
        if brackets and len(values) == 1 and len(values[0]) > 1:
            text += f" ({', '.join(_f(v, digits) for v in values[0])})"
        cells.append(text)
        if all(len(v) > 1 for v in values):
            variances.append([float(np.var(v, ddof=1)) for v in values])
    if spread:
        cells.append(_slash(list(np.sqrt(np.mean(np.array(variances), axis=0))), digits) if variances else "-")
    return cells


def picture_rows(columns: list, ref: dict, devices: tuple | None = None, brackets: bool = True, spread: bool = False) -> list:
    """(section, quantity, real, [cells], kind of source)."""
    rows = []
    devices = [d for d in (devices or MP.DEVICES) if any(d in ((c.get("pictures") or {}).get("devices") or {}) for c in columns)]
    wide = ("26 to 30", "30 to 36", "36 and more")
    for device in devices:
        forms = [f for f in ("VL", "VLB") if any(_shots(c, device, f) for c in columns)]
        real = ref["pictures"][device]["rows"]
        sp, my = ref["spokes"][device], ref["mycount"][device]
        for form in forms:
            section = f"Pictures: superficial slab, {DEVICE_NAME[device]}, form {form} (real: {REAL_SHORT[device]})"

            def add(name: str, real_text: str, getter, digits: int, kind: str) -> None:
                rows.append((section, name, real_text, _picture_cells(columns, device, form, getter, digits, brackets, spread), kind))

            for name, _, digits in MP.PICTURE_ROWS:
                r = real[name]
                add(name, f"{_f(r['median'], digits)} ({_f(r['sd'], digits)})", lambda s, name=name: [s["rows"][name]], digits, "pictures")
            circles = "on circles of 0.6 / 0.8 / 1.0 / 1.2 mm"
            per_circle = lambda block: " / ".join(f"{block[c]['mean']:.1f} +- {block[c]['sd']:.1f}" for c in MP.CIRCLES)  # noqa: E731
            add(f"vessels that stand out from the local bed {circles} (spokes.py)", per_circle(sp["stand_out"]), lambda s: [s["spokes"]["stand_out"][c] for c in MP.CIRCLES], 1, "spokes")
            add(f"spokes among all crossings {circles} (spokes.py: straight over 200 um, within 20 degrees of the radius)", per_circle(sp["spokes"]), lambda s: [s["spokes"]["spokes"][c] for c in MP.CIRCLES], 1, "spokes")
            add("on the 1.2 mm circle, those that stand out by apparent width: under 22 / 22 to 26 / 26 to 30 / 30 to 36 / 36 um and more", _slash([sp["width_classes_1.2mm"][w]["mean"] for w in MP.WIDTH_NAMES]),
                lambda s: [s["spokes"]["width_classes_1.2mm"][w] for w in MP.WIDTH_NAMES] if s["spokes"]["width_classes_1.2mm"] else None, 1, "spokes")  # fmt: skip
            add("of them 26 um and wider", _f(sum(sp["width_classes_1.2mm"][w]["mean"] for w in wide), 1), lambda s: [sum(s["spokes"]["width_classes_1.2mm"][w] for w in wide)] if s["spokes"]["width_classes_1.2mm"] else None, 1, "spokes")
            for t in MP.MY_THRESHOLDS:
                key = f"T {t:.2f}"
                add(f"bright lines at or above {t:.2f} of the plateau along 150 um {circles} (mycount.py)", per_circle(my[key]), lambda s, key=key: [s["mycount"][key][c] for c in MP.CIRCLES], 1, "mycount")
            add(f"straight radial lines among all crossings {circles} (mycount.py: 3 um rms from a line over 150 um)", per_circle(my["spokes"]), lambda s: [s["mycount"]["spokes"][c] for c in MP.CIRCLES], 1, "mycount")
    return rows


def _net(column: dict, *keys):
    block = column.get("network")
    for key in keys:
        if not isinstance(block, dict) or key not in block:
            return None
        block = block[key]
    return block


def network_rows(columns: list) -> list:
    rows = []
    s = "Network: what the superficial slab holds in the ring of 0.5 to 1.4 mm (projected length, mm/mm2)"
    names = ("under 12", "12 to 15", "15 to 20", "20 to 25", "25 and more")
    rows.append((s, "drawn vessels by lumen: under 12 / 12 to 15 / 15 to 20 / 20 to 25 / 25 um and more", PUBLISHED["slab"][0], [(_slash([_net(c, "slab", "drawn_by_lumen_mm_per_mm2", n) for n in names], 2) if _net(c, "slab") else "-") for c in columns], "slab"))
    rows.append((s, "drawn vessels: all; of them under 15 um; under 20 um", "-", [(_slash([_net(c, "slab", k) for k in ("drawn_mm_per_mm2", "drawn_under_15_mm_per_mm2", "drawn_under_20_mm_per_mm2")], 2) if _net(c, "slab") else "-") for c in columns], "slab"))
    rows.append((s, "capillaries of the three beds in the slab", "-", [_f(_net(c, "slab", "capillaries_mm_per_mm2"), 1) for c in columns], "slab"))
    rows.append((s, "bed of the nerve fibre layer", PUBLISHED["nfl"][0], [_f(_net(c, "slab", "nerve_fibre_bed_mm_per_mm2"), 1) for c in columns], "nfl"))
    rows.append((s, "other arterioles and venules that the network adds: all; of 10 um and more", "-", [(_slash([_net(c, "slab", k) for k in ("other_arterioles_and_venules_mm_per_mm2", "other_arterioles_and_venules_of_10um_and_more_mm_per_mm2")], 2) if _net(c, "slab") else "-") for c in columns], "slab"))
    rows.append((s, "drawn length of the ring that lies below the slab", "0 by section 3.4 of the specification", [_f(_net(c, "slab", "drawn_below_the_slab_mm_per_mm2"), 2) for c in columns], "slab"))
    s = "Network: drawn pieces of the superficial slab across circles of 0.6 / 0.8 / 1.0 / 1.2 mm about the fovea, by the lumen the eye has"
    for label, key in (("all", "all"), ("of 15 um and more", "of 15 um and more"), ("of 20 um and more", "of 20 um and more"), ("of 25 um and more", "of 25 um and more")):
        real = PUBLISHED["circles"][0] if key == "all" else (PUBLISHED["circle_26"][0] if key == "of 25 um and more" else "-")
        rows.append((s, label, real, [(_slash([_net(c, "circles", r, key) for r in MP.CIRCLES], 0) if _net(c, "circles") else "-") for c in columns], "circles"))
    s = "Network: the vessels that supply the macula and how they branch (drawn vessels of 20 um and more where they cross the 1.5 mm circle towards their tips; 1.2 mm of the main course)"
    rows.append((s, "supplying vessels: all; arterial", PUBLISHED["trunks"][0], [(f"{_net(c, 'branching', 'both', 'vessels_of_20um_and_more_into_the_field')}; {_net(c, 'branching', 'arterial', 'vessels_of_20um_and_more_into_the_field')}" if _net(c, "branching") else "-") for c in columns], "trunks"))
    rows.append((s, "side branches per mm of a supplying arteriole: drawn ones; everything that leaves it (drawn, added arterioles, capillaries)", PUBLISHED["side_branches"][0], [(_slash([_net(c, "branching", "arterial", k) for k in ("drawn_side_branches_per_mm", "all_that_leaves_per_mm")], 1) if _net(c, "branching") else "-") for c in columns], "side_branches"))
    rows.append((s, "generations per 1.2 mm of an arteriole: forks with a drawn branch; forks of any kind", PUBLISHED["generations"][0], [(_slash([_net(c, "branching", "arterial", k) for k in ("generations_per_1.2mm_drawn_forks", "generations_per_1.2mm_any_fork")], 1) if _net(c, "branching") else "-") for c in columns], "generations"))
    rows.append((s, "Strahler orders of an arteriole: dropped along the course among drawn vessels; order at entry among drawn vessels; order at entry with the network's own arterioles", PUBLISHED["orders"][0], [(_slash([_net(c, "branching", "arterial", k) for k in ("orders_dropped_drawn_mean", "order_at_entry_drawn_mean", "order_at_entry_all_of_the_kind_mean")], 1) if _net(c, "branching") else "-") for c in columns], "orders"))
    rows.append((s, "the same four numbers for venules: drawn side branches per mm; forks of any kind per 1.2 mm; orders dropped; order at entry with the network's own venules", "-", [(_slash([_net(c, "branching", "venous", k) for k in ("drawn_side_branches_per_mm", "generations_per_1.2mm_any_fork", "orders_dropped_drawn_mean", "order_at_entry_all_of_the_kind_mean")], 1) if _net(c, "branching") else "-") for c in columns], "orders"))
    s = "Network: the labels of large vessels (3 x 3 mm; kept: drawn pieces of 15 um of average lumen and more in the superficial slab)"
    rows.append((s, "kept length (mm/mm2)", PUBLISHED["kept_length"][0], [_f(_net(c, "labels", "kept_length_mm_per_mm2"), 2) for c in columns], "kept_length"))
    rows.append((s, "artery-vein crossings among kept vessels", PUBLISHED["crossings"][0], [_f(_net(c, "labels", "crossings_among_kept"), 0) for c in columns], "crossings"))
    rows.append((s, "bifurcations: every branch kept; the parent kept", PUBLISHED["bifurcations"][0], [(_slash([_net(c, "labels", k) for k in ("bifurcations_all_branches_kept", "bifurcations_parent_kept")], 0) if _net(c, "labels") else "-") for c in columns], "bifurcations"))
    rows.append((s, "the same at a cut of 20 um: kept length; crossings", "as above", [(f"{_f(_net(c, 'labels', 'kept_length_at_20um_mm_per_mm2'), 2)}; {_f(_net(c, 'labels', 'crossings_among_kept_at_20um'), 0)}" if _net(c, "labels") else "-") for c in columns], "kept_length"))
    rows.append((s, "kept arteries and veins across the 1.2 mm circle", "-", [(f"{_net(c, 'labels', 'kept_across_1.2mm_arteries')} and {_net(c, 'labels', 'kept_across_1.2mm_veins')}" if _net(c, "labels") else "-") for c in columns], "circles"))
    rows.append((s, "pathway twigs where they leave a kept vessel, per mm2 of the ring: arterial; venous", PUBLISHED["pathways"][0], [(_slash([_net(c, "labels", k) for k in ("pathways_per_mm2_arterial", "pathways_per_mm2_venous")], 1) if _net(c, "labels") else "-") for c in columns], "pathways"))
    rows.append((s, "crossings of drawn arteries and veins whose lumens overlap in depth", "0 (G4)", [_f(_net(c, "labels", "crossings_with_lumens_that_overlap"), 0) for c in columns], "crossings"))
    s = "Network: where the beds hang on the trees, and how far the blood has to run outside them (geometry, no solve; field proper)"
    rows.append((s, "places on drawn arteries per mm2; share of them on arteries under 15 um; under 20 um (average lumen)", PUBLISHED["places"][0], [(f"{_f(_net(c, 'places', 'arterial', 'per_mm2'), 1)}; {_f(_net(c, 'places', 'arterial', 'share_on_drawn_vessels_under_15um'), 3)}; {_f(_net(c, 'places', 'arterial', 'share_on_drawn_vessels_under_20um'), 3)}" if _net(c, "places") else "-") for c in columns], "places"))
    rows.append((s, "places on drawn veins per mm2; share on veins under 15 um; under 20 um", PUBLISHED["places"][0], [(f"{_f(_net(c, 'places', 'venous', 'per_mm2'), 1)}; {_f(_net(c, 'places', 'venous', 'share_on_drawn_vessels_under_15um'), 3)}; {_f(_net(c, 'places', 'venous', 'share_on_drawn_vessels_under_20um'), 3)}" if _net(c, "places") else "-") for c in columns], "places"))
    for label, key in (("shortest way from a drawn artery to a drawn vein through a piece of the superficial bed, in vessels that are not drawn (mm): median / 95th percentile / longest", "vessels that are not drawn only"), ("the same from a kept artery to a kept vein, the drawn pieces under 15 um being part of the way", "drawn pieces under 15 um are part of the way")):
        rows.append((s, label, PUBLISHED["ways"][0], [(_slash([_net(c, "ways", key, "superficial bed", k) for k in ("median_mm", "p95_mm", "longest_mm")], 2) if _net(c, "ways") else "-") for c in columns], "ways"))
    rows.append((s, "the first of the two for all three beds: median / 95th percentile / longest", "-", [(_slash([_net(c, "ways", "vessels that are not drawn only", "three beds", k) for k in ("median_mm", "p95_mm", "longest_mm")], 2) if _net(c, "ways") else "-") for c in columns], "ways"))
    return rows


def flow_rows(columns: list) -> list:
    def g(c, key):
        return ((c.get("flow") or {}).get("rows") or {}).get(key)

    def w(c, key):
        return ((c.get("flow") or {}).get("ways") or {}).get(key)

    s = "Flow by the specification's solver and boundary conditions (the judge's flow_solve.py, case A; ring of 0.5 to 1.4 mm unless said)"
    beds = ("superficial", "intermediate", "deep")
    has = lambda c: bool((c.get("flow") or {}).get("rows"))  # noqa: E731
    rows = [
        (s, "F3 flow per capillary within 0.75 mm of the fovea (pL/s, mean per vessel between junctions)", PUBLISHED["F3_flow"][0], [_f(g(c, "F3 flow per capillary within 0.75 mm of the fovea (pL/s, mean per vessel)"), 1) for c in columns], "F3_flow"),
        (s, "F3 speed of red cells there (mm/s): mean; median", PUBLISHED["F3_speed"][0], [(f"{_f(g(c, 'F3 speed of red cells there (mm/s): mean'), 2)}; {_f(g(c, 'F3 speed of red cells there (mm/s): median'), 2)}" if has(c) else "-") for c in columns], "F3_speed"),
        (s, "F4 SD over mean of capillary speed per vessel: superficial / intermediate / deep", PUBLISHED["F4"][0], [(_slash([g(c, f"F4 SD over mean of capillary speed per vessel, {b} bed") for b in beds], 2) if has(c) else "-") for c in columns], "F4"),
        (s, "F5 share of the capillary length below a tenth of the mean speed of its bed: superficial / intermediate / deep", PUBLISHED["F5"][0], [(_slash([g(c, f"F5 share of the capillary length below a tenth of the mean speed, {b} bed") for b in beds], 3) if has(c) else "-") for c in columns], "F5"),
        (s, "F6 speed in the deep bed over that in the two beds above", PUBLISHED["F6"][0], [_f(g(c, "F6 speed in the deep bed over that in the two beds above"), 2) for c in columns], "F6"),
        (s, "F7 pressure the solve needs at the arterial roots (mmHg, weighted by inflow): mean; highest", PUBLISHED["F7"][0], [(f"{_f(g(c, 'F7 pressure the solve needs at the arterial roots (mmHg, weighted by inflow): mean'), 1)}; {_f(g(c, 'F7 the same: highest'), 0)}" if has(c) else "-") for c in columns], "F7"),
        (s, "pressure the arterial tree has there (mmHg, weighted by inflow); share of the roots whose tree pressure lies below the solved one", "the tree should have what the beds need", [(f"{_f(g(c, 'F7 pressure the arterial tree has there (mmHg, weighted by inflow): mean'), 1)}; {_f(g(c, 'F7 share of arterial roots whose tree pressure lies below the solved one'), 2)}" if has(c) else "-") for c in columns], "F7"),
        (s, "F7 pressure from an arterial root to the nearest venous root (mmHg, weighted by inflow): as solved; what the trees leave there", PUBLISHED["F7"][0], [(f"{_f(g(c, 'F7 pressure from an arterial root to the nearest venous root, as solved (mmHg, weighted by inflow): mean'), 1)}; {_f(g(c, 'F7 what the trees leave there (mmHg, weighted by inflow): mean'), 1)}" if has(c) else "-") for c in columns], "F7"),
        (s, "F8 share of venous roots that give blood to the beds", PUBLISHED["F8"][0], [_f(g(c, "F8 share of venous roots that give blood to the beds"), 3) for c in columns], "F8"),
        (s, "could it be solved: share of the length that is not drawn without a pressure; arterial / venous roots per mm2 of what is saved", "0", [(f"{_f(g(c, 'share of the length that is not drawn without a pressure (field proper)'), 4)}; {_f(g(c, 'arterial roots per mm2 of what is saved'), 1)} / {_f(g(c, 'venous roots per mm2 of what is saved'), 1)}" if has(c) else "-") for c in columns], "F7"),
        (s, "way of the blood through vessels that are not drawn, from the drawn artery it leaves to the drawn vein it enters (mm, by share of the blood): median / 95th percentile / longest way that carries a millionth of the inflow", PUBLISHED["ways"][0], [(_slash([w(c, k) for k in ("median_mm", "p95_mm", "longest_mm")], 2) if (c.get("flow") or {}).get("ways") else "-") for c in columns], "ways"),
    ]
    return rows


def _differing(way: dict) -> int:
    return int((way.get("without_the_same_piece") or 0) + (way.get("with_another_lumen") or 0) + (way.get("with_another_kind_bed_or_role") or 0))


def rules_rows(columns: list) -> list:
    built = max(len((c.get("rules") or {}).get("fields") or []) for c in columns)
    s = f"Rules: the same tissue in {built} fields of one eye, each built in a process of its own and compared piece for piece where they overlap (the judge's same_tissue.py)"
    rows = []
    for name in ("pieces of the 3 mm field proper (3 mm at the fovea in 4 mm about (0.5, 0))", "of them without the same piece in the other field", "pieces of the other field in that region without the same piece in the 3 mm field", "with another lumen", "with another kind, bed or role", "the same over field and margin: without the same piece / another lumen / another label", "of the pieces without a partner over field and margin, by bed", "largest count of differing pieces in a field proper, over all comparisons"):
        cells = []
        for c in columns:
            value = ((c.get("rules") or {}).get("rows") or {}).get(name)
            if value is None:
                cells.append("-")
            elif isinstance(value, list):
                cells.append(" / ".join(str(v) for v in value))
            elif isinstance(value, dict):
                cells.append(", ".join(f"{k} {v}" for k, v in value.items() if v) or "none")
            else:
                cells.append(str(value))
        rows.append((s, name, "-" if name.startswith("pieces of the 3 mm") else PUBLISHED["rules"][0], cells, "rules"))
    cells, fields = [], []
    for c in columns:
        comparisons = (c.get("rules") or {}).get("comparisons")
        cells.append(str(max(_differing(e["saved"][way]) for e in comparisons for way in ("smaller_in_larger", "larger_in_smaller"))) if comparisons else "-")
        fields.append(", ".join(f"{f['side']:g} mm about ({f['centre'][0]:g}, {f['centre'][1]:g})" for f in c["rules"]["fields"]) + f"; {len(comparisons)} comparisons" if comparisons else "-")
    rows.append((s, "largest count of differing pieces over field and margin, over all comparisons", PUBLISHED["rules"][0], cells, "rules"))
    rows.append((s, "the fields that were built", "-", fields, "rules"))
    return rows


def table(columns: list, titles: list, parts: tuple = ("pictures", "network", "flow", "rules"), devices: tuple | None = None, brackets: bool = True, spread: bool = False,
          spread_title: str = "SD of one acquisition") -> str:
    ref = MR.reference()
    rows = []
    if "pictures" in parts:
        rows += picture_rows(columns, ref, devices, brackets, spread)
    if "network" in parts and any(c.get("network") for c in columns):
        rows += network_rows(columns)
    if "flow" in parts and any(c.get("flow") for c in columns):
        rows += flow_rows(columns)
    if "rules" in parts and any(c.get("rules") for c in columns):
        rows += rules_rows(columns)
    sections: dict = {}
    for sec, name, real, cells, _ in rows:
        sections.setdefault(sec, []).append((name, real, cells))
    text = []
    for sec, lines in sections.items():
        heads = list(titles) + ([spread_title] if any(len(cells) > len(titles) for _, _, cells in lines) else [])
        padded = [(name, real, list(cells) + ["-"] * (len(heads) - len(cells))) for name, real, cells in lines]
        keep = [k for k in range(len(heads)) if any(cells[k] != "-" for _, _, cells in padded)] or list(range(len(heads)))
        text += ["", f"### {sec}", "", "| quantity | real, or what is published | " + " | ".join(heads[k] for k in keep) + " |", "|---|---|" + "---|" * len(keep)]
        text += [f"| {name} | {real} | " + " | ".join(cells[k] for k in keep) + " |" for name, real, cells in padded]
    return "\n".join(text).strip() + "\n"
