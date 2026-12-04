"""Gather the measurements of every design into the rows of the table.

    python collect.py [DESIGN ...]        writes work/table.json and work/table.md

Per design: work/m/DESIGN/NAME.json (measure_net.py), work/flow/DESIGN_6001_fovea3.json
(flow_solve.py), work/rules/*.json (same_tissue.py), nets/DESIGN/*.build.json (build_one.py).
A cell is the mean +- SD over the eight eyes 6001 to 6008 (SD: spread between eyes) unless the row
says otherwise. "Nearest" is a reading aid, as in round 1: the design whose numbers lie nearest to
the target (mean relative distance over the numbers of the row, zero inside a target range); designs
within 2 points of the nearest are named with it; no sum over rows is made and none is to be made.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

import r2free

HERE = Path(__file__).resolve().parent
JUDGE = HERE.parent
WORK = JUDGE / "work"
EIGHT = [f"{seed}_fovea3" for seed in range(6001, 6009)]
M4 = [f"{seed}_m4" for seed in range(6001, 6009)]
UNSEEN = [f"{seed}_fovea3" for seed in (6101, 6102, 6103, 6104)]
RING = "parafoveal_ring_0.5_to_1.4mm"
SUP_RING = "ring_of_the_superficial_slab (beds 0, 1 and drawn vessels)"
ALL_RING = "ring_of_the_projection_of_all_vessels"
BEDS3 = ("superficial", "intermediate", "deep")


class Design:
    def __init__(self, name: str) -> None:
        self.name = name
        self.m: dict[str, dict] = {}
        folder = WORK / "m" / name
        if folder.exists():
            for path in sorted(folder.glob("*.json")):
                try:
                    self.m[path.stem] = json.loads(path.read_text())
                except json.JSONDecodeError:
                    pass
        flow = WORK / "flow" / f"{name}_6001_fovea3.json"
        self.flow = json.loads(flow.read_text()) if flow.exists() else None

    def get(self, net: str, *keys):
        d = self.m.get(net)
        for k in keys:
            if not isinstance(d, dict):
                return None
            d = d.get(k)
        return d

    def over(self, nets: list[str], *keys) -> list[float]:
        values = [self.get(net, *keys) for net in nets]
        return [float(v) for v in values if isinstance(v, (int, float)) and not isinstance(v, bool) and np.isfinite(v)]


def num(x, digits: int = 3) -> str:
    if x is None or (isinstance(x, float) and not np.isfinite(x)):
        return "n/a"
    if isinstance(x, bool):
        return "yes" if x else "no"
    if isinstance(x, (int, np.integer)):
        return f"{int(x):,}"
    ax = abs(x)
    if ax == 0:
        return "0"
    if ax >= 1000:
        return f"{x:,.0f}"
    if ax >= 100:
        return f"{x:.0f}"
    return f"{x:.{digits}g}"


def ms(values: list[float], digits: int = 3) -> str:
    """mean +- SD over eyes."""
    if not values:
        return "n/a"
    if len(values) == 1:
        return num(values[0], digits)
    return f"{num(float(np.mean(values)), digits)} ± {num(float(np.std(values, ddof=1)), 2)}"


def mean(values: list[float]) -> float | None:
    return float(np.mean(values)) if values else None


def nearest(target, values: dict[str, list[float | None]]) -> str:
    """target: list of numbers or (lo, hi) ranges, one per number of the row."""
    scores = {}
    for design, vals in values.items():
        parts = []
        for t, v in zip(target, vals):
            if v is None or t is None:
                continue
            if isinstance(t, tuple):
                lo, hi = t
                dist = 0.0 if lo <= v <= hi else min(abs(v - lo), abs(v - hi)) / max(abs((lo + hi) / 2), 1e-12)
            else:
                dist = abs(v - t) / max(abs(t), 1e-12)
            parts.append(dist)
        if parts:
            scores[design] = float(np.mean(parts))
    if len(scores) < 2:
        return "-"
    best = min(scores.values())
    close = [d for d, s in scores.items() if s <= best + 0.02]
    if len(close) == len(scores):
        return "none stands out" if best > 0 else "all in the target"
    return " and ".join(close)


def nearest_each(target, values: dict[str, list[float | None]], labels: list[str]) -> str:
    """The same reading aid number by number, for a row whose numbers do not go together (a design can be
    inside the tolerance with one and far outside with another, and a mean over them hides it)."""
    parts = []
    for j, label in enumerate(labels):
        one = nearest([target[j]], {design: [vals[j]] if len(vals) > j else [] for design, vals in values.items()})
        parts.append(f"{label}: {one}")
    return "; ".join(parts)


class Table:
    def __init__(self, designs: dict[str, Design]) -> None:
        self.designs = designs
        self.rows: list[dict] = []
        self.section = ""

    def head(self, title: str) -> None:
        self.section = title

    def row(self, quantity: str, target: str, cell, target_numbers=None, numbers=None, note: str | None = None, each: list[str] | None = None) -> None:
        """cell(design) -> str; numbers(design) -> list of numbers to hold against target_numbers;
        each: names of the numbers where "nearest" is to be said number by number."""
        cells = {}
        for name, design in self.designs.items():
            try:
                cells[name] = cell(design)
            except Exception as error:  # a design that lacks a part leaves the cell empty, with the reason
                cells[name] = f"n/a ({type(error).__name__})"
        near = "-"
        if target_numbers is not None and numbers is not None:
            vals = {}
            for name, design in self.designs.items():
                try:
                    vals[name] = numbers(design)
                except Exception:
                    vals[name] = []
            near = nearest_each(target_numbers, vals, each) if each else nearest(target_numbers, vals)
        self.rows.append({"section": self.section, "quantity": quantity + (f" *({note})*" if note else ""), "target_or_real": target, "cells": cells, "nearest": near})

    def markdown(self) -> str:
        names = list(self.designs)
        lines = []
        section = None
        for r in self.rows:
            if r["section"] != section:
                section = r["section"]
                lines += ["", f"### {section}", "", "| Quantity | Target or real value (source) | " + " | ".join(names) + " | Nearest |", "|---|---|" + "---|" * (len(names) + 1)]
            lines.append("| " + " | ".join([r["quantity"], r["target_or_real"]] + [r["cells"].get(n, "n/a") for n in names] + [r["nearest"]]) + " |")
        return "\n".join(lines) + "\n"


def three(design: Design, nets: list[str], *path_before_bed, after: tuple = ()) -> list[list[float]]:
    return [design.over(nets, *path_before_bed, bed, *after) for bed in BEDS3]


def cells3(values3: list[list[float]], digits: int = 3) -> str:
    return " / ".join(ms(v, digits) for v in values3)


def build(designs: dict[str, Design]) -> Table:
    T = Table(designs)
    W1 = ("nasal", "1mm", "beds")
    LOOP = ("nasal", "loops_1mm")
    # ------------------------------------------------------------------------------------------------ 1
    T.head("A. The beds: length, lumen, loops")
    T.row(
        "Capillary length per area at 2 mm nasal, superficial / intermediate / deep (mm/mm2; window of 1 x 1 mm at (2, 0); vessels not drawn with a lumen under 10 um, by bed label): the 6 mm field of eye 6001",
        "26.9 / 23.6 / 21.7, ± 12 % each for the mean of eight eyes (Chan 2012, area fraction over 8.3 um: a derived anchor; spec A1)",
        lambda d: " / ".join(num(d.get("6001_fovea6", *W1, b, "capillaries_by_calibre_mm_per_mm2")) for b in BEDS3) + f"; nerve fibre bed {num(d.get('6001_fovea6', *W1, 'nerve fibre layer', 'capillaries_by_calibre_mm_per_mm2'))}",
        note="one eye; eye 6001 is a dense eye, its density trait is 1.16, so it is not held against the target of the mean",
    )
    T.row(
        "The same window in eight eyes (4 mm fields at (0.5, 0) built by the judge with the design's prototype), mean ± SD between eyes",
        "26.9 / 23.6 / 21.7 ± 12 % (as above); nerve fibre bed 21.0",
        lambda d: cells3(three(d, M4, *W1, after=("capillaries_by_calibre_mm_per_mm2",))) + f"; nerve fibre bed {ms(d.over(M4, *W1, 'nerve fibre layer', 'capillaries_by_calibre_mm_per_mm2'))}",
        [(26.9 * 0.88, 26.9 * 1.12), (23.6 * 0.88, 23.6 * 1.12), (21.7 * 0.88, 21.7 * 1.12)],
        lambda d: [mean(v) for v in three(d, M4, *W1, after=("capillaries_by_calibre_mm_per_mm2",))],
    )
    T.row(
        "The same by label of kind (kind 3) where it differs from the calibre rule, eight eyes",
        "as above",
        lambda d: cells3(three(d, M4, *W1, after=("capillaries_by_label_mm_per_mm2",))),
    )
    T.row(
        "Capillary length per area in the parafoveal ring 0.5 to 1.4 mm, superficial / intermediate / deep (3 mm fields, eight eyes)",
        "no number of its own for the ring; Chan's values hold at 2 mm",
        lambda d: cells3(three(d, EIGHT, "basic", RING, "beds", after=("capillaries_by_calibre_mm_per_mm2",))) + f"; all four beds {ms(d.over(EIGHT, 'basic', RING, 'all_beds_capillaries_by_calibre_mm_per_mm2'))}",
    )
    def profile(d: Design, bed: str) -> str:
        """Mean over eight eyes of the length per area in rings about the centre (the rings of `basic`)."""
        edges = d.get(EIGHT[0], "basic", "rings_about_the_centre", "edges_um")
        if edges is None:
            return "n/a"
        wanted = [(300, 400), (400, 500), (500, 600), (600, 800), (800, 1000), (1000, 1200), (1200, 1400)]
        cells = []
        for lo, hi in wanted:
            k = edges.index(float(lo))
            values = [d.get(net, "basic", "rings_about_the_centre", bed)[k] for net in EIGHT if d.get(net, "basic", "rings_about_the_centre", bed) is not None]
            values = [v for v in values if v is not None]
            cells.append(num(float(np.mean(values))) if values else "n/a")
        return " / ".join(cells)

    T.row(
        "Capillary length per area against distance from the foveal centre: rings 300-400 / 400-500 / 500-600 / 600-800 / 800-1000 / 1000-1200 / 1200-1400 um (mm/mm2, mean of eight eyes), superficial; intermediate; deep",
        "flat from about 400 um outside the margin of the zone (device density in 200 um rings from the margin: 0.78, 0.95, 1.00, 1.00, 0.99, 0.99, 0.97 of the plateau, Rosen 2019; no fall between 1 and 2 mm in any slab, Lavia 2020)",
        lambda d: f"{profile(d, 'superficial')}; {profile(d, 'intermediate')}; {profile(d, 'deep')}",
    )
    T.row(
        "Spread between eight eyes of that length (SD over mean): superficial, intermediate, deep; the sum of the beds",
        "0.10 in vivo (Pinhas 2014, 16 eyes); 0.19 to 0.24 per network and 0.16 for the sum are upper bounds (Chan 2012, one field per eye); device density 0.06 / 0.09 / 0.14 (Lavia 2019)",
        lambda d: ", ".join(num(float(np.std(v, ddof=1) / np.mean(v)), 2) if len(v) > 1 else "n/a" for v in three(d, EIGHT, "basic", RING, "beds", after=("capillaries_by_calibre_mm_per_mm2",)))
        + "; "
        + (num(float(np.std(d.over(EIGHT, "basic", RING, "all_beds_capillaries_by_calibre_mm_per_mm2"), ddof=1) / np.mean(d.over(EIGHT, "basic", RING, "all_beds_capillaries_by_calibre_mm_per_mm2"))), 2) if len(d.over(EIGHT, "basic", RING, "all_beds_capillaries_by_calibre_mm_per_mm2")) > 1 else "n/a"),
        [(0.10, 0.16)],
        lambda d: [float(np.std(d.over(EIGHT, "basic", RING, "all_beds_capillaries_by_calibre_mm_per_mm2"), ddof=1) / np.mean(d.over(EIGHT, "basic", RING, "all_beds_capillaries_by_calibre_mm_per_mm2")))],
        note="the eight eyes share their traits between designs, so this row compares how strongly a pattern follows the density trait",
    )
    T.row(
        "Variation of length per area over tiles of 0.3 mm inside one field (SD over mean; tiles farther than 0.55 mm from the centre): superficial / intermediate / deep capillaries; the three beds together; a superficial slab (beds 0, 1 and drawn vessels)",
        "no anatomical number in the verified tables (a tracing or a device shows what survives; the designers' 0.07 and 0.09 are of tracings by their own codes)",
        lambda d: cells3(three(d, EIGHT, "basic", "tiles_of_0.3mm", after=("sd_over_mean",)), 2) + f"; {ms(d.over(EIGHT, 'basic', 'tiles_of_0.3mm', 'three beds of the inner retina', 'sd_over_mean'), 2)}; {ms(d.over(EIGHT, 'basic', 'tiles_of_0.3mm', 'superficial slab (beds 0, 1 and drawn vessels)', 'sd_over_mean'), 2)}",
    )
    T.row(
        "Lumen of the capillaries, length-weighted mean; SD within the ring (um; superficial / intermediate / deep, eight eyes)",
        "6.5 ± 0.4; SD 0.9 ± 0.3 (spec A5); 6.9 ± 0.9 in fixed tissue (An 2020); 4.3 to 7.3 in vivo by instrument",
        lambda d: cells3(three(d, EIGHT, "basic", RING, "beds", after=("lumen_um_capillaries_by_calibre", "mean"))) + "; SD " + " / ".join(num(mean(v), 2) for v in three(d, EIGHT, "basic", RING, "beds", after=("lumen_um_capillaries_by_calibre", "sd"))),
        [(6.1, 6.9)] * 3 + [(0.6, 1.2)] * 3,
        lambda d: [mean(v) for v in three(d, EIGHT, "basic", RING, "beds", after=("lumen_um_capillaries_by_calibre", "mean"))] + [mean(v) for v in three(d, EIGHT, "basic", RING, "beds", after=("lumen_um_capillaries_by_calibre", "sd"))],
    )
    T.row(
        "Lumen along one vessel between junctions: share of vessels with one lumen throughout; SD within a vessel over SD between vessels (um)",
        "a living capillary varies along its course (no number in the tables)",
        lambda d: f"{ms(d.over(EIGHT, 'strands', 'lumen_along_a_vessel_between_junctions (capillaries of beds 1 to 3, field proper)', 'share_of_vessels_with_one_lumen_throughout'), 2)}; {num(mean(d.over(EIGHT, 'strands', 'lumen_along_a_vessel_between_junctions (capillaries of beds 1 to 3, field proper)', 'sd_within_a_vessel_um (root mean square)')), 2)} / {num(mean(d.over(EIGHT, 'strands', 'lumen_along_a_vessel_between_junctions (capillaries of beds 1 to 3, field proper)', 'sd_between_vessels_um')), 2)}",
    )
    T.row(
        "What lies between capillary and drawn twig in calibre: share of the length that is not drawn with a lumen of 8 to 10 / 10 to 12 / 12 to 15 / 15 to 20 um; thinnest drawn vessels in the ring (mm/mm2 of 10 to 12 / 12 to 15 um)",
        "a1 8.4 ± 0.8, a2 10.9 ± 1.6, v1 9.8 ± 0.9, v2 12.1 ± 1.4 um (An 2020): two orders between capillary and the third-order vessels of 18 um",
        lambda d: " / ".join(num(mean(d.over(EIGHT, "basic", "lumen_classes_of_vessels_not_drawn (share of their length, ring)", k)), 2) for k in ("8-10um", "10-12um", "12-15um", "15-20um"))
        + "; "
        + " / ".join(num(mean(d.over(EIGHT, "basic", "lumen_classes_of_drawn_vessels (mm per mm2, ring)", k)), 2) for k in ("10-12um", "12-15um")),
    )
    T.row(
        "Loop area wall to wall at 2 mm nasal, mean (um2; superficial with the drawn vessels (in brackets the bed's own vessels alone) / intermediate / deep; padded raster, so that no loop is lost at the edge of the window; eight eyes)",
        "3,954 / 5,424 / 6,867 ± 25 % (Chan 2012: enclosed loops chosen by eye, 6 to 9 per specimen; spec A3)",
        lambda d: f"{ms(d.over(M4, *LOOP, 'superficial', 'with_drawn_vessels_wall_to_wall', 'mean_um2'))} ({ms(d.over(M4, *LOOP, 'superficial', 'wall_to_wall', 'mean_um2'))}) / {ms(d.over(M4, *LOOP, 'intermediate', 'wall_to_wall', 'mean_um2'))} / {ms(d.over(M4, *LOOP, 'deep', 'wall_to_wall', 'mean_um2'))}",
        [(3954 * 0.75, 3954 * 1.25), (5424 * 0.75, 5424 * 1.25), (6867 * 0.75, 6867 * 1.25)],
        lambda d: [mean(d.over(M4, *LOOP, "superficial", "with_drawn_vessels_wall_to_wall", "mean_um2")), mean(d.over(M4, *LOOP, "intermediate", "wall_to_wall", "mean_um2")), mean(d.over(M4, *LOOP, "deep", "wall_to_wall", "mean_um2"))],
        each=["superficial", "intermediate", "deep"],
    )
    T.row(
        "The same by round 1's rule, which the designers calibrated on (the window alone rasterised, so loops cut by its edge are lost; each bed's own vessels): superficial (in brackets with the drawn vessels) / intermediate / deep",
        "as above",
        lambda d: f"{ms(d.over(M4, *LOOP, 'superficial', 'round1_rule_wall_to_wall', 'mean_um2'))} ({ms(d.over(M4, *LOOP, 'superficial', 'round1_rule_with_drawn_vessels_wall_to_wall', 'mean_um2'))}) / {ms(d.over(M4, *LOOP, 'intermediate', 'round1_rule_wall_to_wall', 'mean_um2'))} / {ms(d.over(M4, *LOOP, 'deep', 'round1_rule_wall_to_wall', 'mean_um2'))}",
        [(3954 * 0.75, 3954 * 1.25), (5424 * 0.75, 5424 * 1.25), (6867 * 0.75, 6867 * 1.25)],
        lambda d: [mean(d.over(M4, *LOOP, "superficial", "round1_rule_wall_to_wall", "mean_um2")), mean(d.over(M4, *LOOP, "intermediate", "round1_rule_wall_to_wall", "mean_um2")), mean(d.over(M4, *LOOP, "deep", "round1_rule_wall_to_wall", "mean_um2"))],
        each=["superficial", "intermediate", "deep"],
    )
    T.row(
        "Slivers: enclosed loops under 100 um2 between centrelines per mm2 (a loop that no lumen leaves open), superficial with the drawn vessels / intermediate / deep",
        "0 (a mesh smaller than a capillary's own width is two vessels in one place)",
        lambda d: f"{ms(d.over(M4, *LOOP, 'superficial', 'with_drawn_vessels_between_centrelines', 'slivers_under_100um2'))} / {ms(d.over(M4, *LOOP, 'intermediate', 'between_centrelines', 'slivers_under_100um2'))} / {ms(d.over(M4, *LOOP, 'deep', 'between_centrelines', 'slivers_under_100um2'))}",
    )
    T.row(
        "Loop area wall to wall, median (um2; same loops)",
        "not given by the source",
        lambda d: f"{ms(d.over(M4, *LOOP, 'superficial', 'with_drawn_vessels_wall_to_wall', 'median_um2'))} / {ms(d.over(M4, *LOOP, 'intermediate', 'wall_to_wall', 'median_um2'))} / {ms(d.over(M4, *LOOP, 'deep', 'wall_to_wall', 'median_um2'))}",
    )
    T.row(
        "Shape of the loops between centrelines: length over width, median; share longer than twice their width (bed's own vessels; superficial / intermediate / deep; eight eyes at 2 mm nasal)",
        "no anatomical number in the verified tables; Chan's pictures show loops of mixed shape; (designers' tracing numbers: 1.99 to 2.17 and 0.46, by their own codes on what a device showed)",
        lambda d: cells3([d.over(M4, *LOOP, b, "between_centrelines", "length_over_width_median") for b in BEDS3], 3) + "; " + " / ".join(num(mean(d.over(M4, *LOOP, b, "between_centrelines", "share_longer_than_twice_their_width")), 2) for b in BEDS3),
    )
    T.row(
        "How closed a bed is: share of the window at 2 mm nasal inside enclosed loops, padded raster, no correction (superficial with the drawn vessels / superficial alone / intermediate / deep; eight eyes)",
        "1 (the source shows and measures closed loops; spec A4 asks at least 0.85 of round 1's number below)",
        lambda d: f"{ms(d.over(M4, *LOOP, 'superficial', 'with_drawn_vessels_between_centrelines', 'share_of_window_in_closed_loops'), 2)} / {ms(d.over(M4, *LOOP, 'superficial', 'between_centrelines', 'share_of_window_in_closed_loops'), 2)} / {ms(d.over(M4, *LOOP, 'intermediate', 'between_centrelines', 'share_of_window_in_closed_loops'), 2)} / {ms(d.over(M4, *LOOP, 'deep', 'between_centrelines', 'share_of_window_in_closed_loops'), 2)}",
        [(0.95, 1.0)] * 3,
        lambda d: [mean(d.over(M4, *LOOP, "superficial", "with_drawn_vessels_between_centrelines", "share_of_window_in_closed_loops")), mean(d.over(M4, *LOOP, "intermediate", "between_centrelines", "share_of_window_in_closed_loops")), mean(d.over(M4, *LOOP, "deep", "between_centrelines", "share_of_window_in_closed_loops"))],
    )
    T.row(
        "Round 1's 'closedness' (window alone, share over 1 - 2 w): superficial with the drawn vessels / intermediate / deep",
        "at least 0.85 (spec A4)",
        lambda d: f"{ms(d.over(M4, *LOOP, 'superficial', 'round1_rule_with_drawn_vessels_between_centrelines', 'closedness'), 2)} / {ms(d.over(M4, *LOOP, 'intermediate', 'round1_rule_between_centrelines', 'closedness'), 2)} / {ms(d.over(M4, *LOOP, 'deep', 'round1_rule_between_centrelines', 'closedness'), 2)}",
        [(0.85, 1.05)] * 3,
        lambda d: [mean(d.over(M4, *LOOP, "superficial", "round1_rule_with_drawn_vessels_between_centrelines", "closedness")), mean(d.over(M4, *LOOP, "intermediate", "round1_rule_between_centrelines", "closedness")), mean(d.over(M4, *LOOP, "deep", "round1_rule_between_centrelines", "closedness"))],
    )
    # ------------------------------------------------------------------------------------------------ 1b
    T.head("B. The course of a capillary, junctions, directions (parafoveal ring 0.5 to 1.4 mm, eight eyes)")
    S = ("strands", RING, "beds")
    T.row(
        "Capillary between two junctions: length, mean (median), um; superficial / intermediate / deep",
        "between 40 um (every projected loop closed by junctions) and 230 ± 128 um (Neriyanuri 2023: 46 segments chosen for tracking, an upper guide)",
        lambda d: " / ".join(f"{ms(d.over(EIGHT, *S, b, 'length_um', 'mean'))} ({num(mean(d.over(EIGHT, *S, b, 'length_um', 'median')))})" for b in BEDS3),
        [(40, 230)] * 3,
        lambda d: [mean(d.over(EIGHT, *S, b, "length_um", "mean")) for b in BEDS3],
    )
    T.row(
        "How far it bends: length over chord in space, mean per vessel (round 1's number); farthest point from the chord over the chord, median",
        "at least 1.10 (spec A7); 1.31 ± 0.40 on chosen segments (Neriyanuri 2023)",
        lambda d: cells3([d.over(EIGHT, *S, b, "length_over_chord_in_space (round 1's number)", "mean") for b in BEDS3]) + "; " + " / ".join(num(mean(d.over(EIGHT, *S, b, "farthest_point_over_chord", "median")), 2) for b in BEDS3),
        [(1.10, 1.71)] * 3,
        lambda d: [mean(d.over(EIGHT, *S, b, "length_over_chord_in_space (round 1's number)", "mean")) for b in BEDS3],
    )
    T.row(
        "The vessel the eye follows: vessels joined where they run straight on through a junction (150 degrees or more). Length of the through vessel that a random place lies on, mean (um); share of the bed's length in through vessels longer than 200 um; their length over chord, median",
        "no number; real slabs are described as long smooth rows (superficial) and stems with ribs (deep)",
        lambda d: " / ".join(
            f"{ms(d.over(EIGHT, *S, b, 'through_vessels', 'length_um_weighted_by_length (the vessel a random place lies on)', 'mean'))}; {num(mean(d.over(EIGHT, *S, b, 'through_vessels', 'share_of_length_in_through_vessels_longer_than_200um')), 2)}; {num(mean(d.over(EIGHT, *S, b, 'through_vessels', 'length_over_chord', 'median')), 3)}" for b in BEDS3
        ),
    )
    J = ("strands", RING, "junctions_off_the_drawn_vessels")
    T.row(
        "Junctions of four or more vessels, share of all junctions off the drawn vessels; by bed superficial / intermediate / deep; where labels meet",
        "at most 0.10 (spec A6; capillary junctions are three-way in the sources)",
        lambda d: f"{ms(d.over(EIGHT, *J, 'all', 'share_with_four_or_more_vessels'), 2)}; "
        + " / ".join(num(mean(d.over(EIGHT, *J, b, "share_with_four_or_more_vessels")), 2) for b in BEDS3)
        + f"; {num(mean(d.over(EIGHT, *J, 'where labels meet', 'share_with_four_or_more_vessels')), 2)}",
        [(0.0, 0.10)],
        lambda d: [mean(d.over(EIGHT, *J, "all", "share_with_four_or_more_vessels"))],
    )
    JN = ("strands", "nasal_window_1mm", "junctions_off_the_drawn_vessels")
    SN = ("strands", "nasal_window_1mm", "beds")
    T.row(
        "The same at 2 mm nasal (window of 1 mm, eight eyes): share of junctions with four or more vessels; capillary between junctions, mean length (um) and length over chord, superficial / intermediate / deep",
        "at most 0.10; 40 to 230 um; at least 1.10 (spec A6, A7)",
        lambda d: f"{ms(d.over(M4, *JN, 'all', 'share_with_four_or_more_vessels'), 2)}; "
        + " / ".join(num(mean(d.over(M4, *SN, b, "length_um", "mean"))) for b in BEDS3)
        + "; "
        + " / ".join(num(mean(d.over(M4, *SN, b, "length_over_chord_in_space (round 1's number)", "mean")), 3) for b in BEDS3),
        [(0.0, 0.10)],
        lambda d: [mean(d.over(M4, *JN, "all", "share_with_four_or_more_vessels"))],
    )
    T.row(
        "Junctions per mm2 of the ring (all beds together; superficial / intermediate / deep)",
        "not measured",
        lambda d: f"{ms(d.over(EIGHT, *J, 'all', 'per_mm2'))}; " + " / ".join(num(mean(d.over(EIGHT, *J, b, "per_mm2"))) for b in BEDS3),
    )
    T.row(
        "Angles at junctions of three: share with two branches straight on (150 degrees or more) / share like a Y (no angle above 150, none below 60) / smallest angle, median (degrees); all beds",
        "no anatomical number (branching of arterioles of 20 to 100 um: 78 ± 18 degrees, Luo 2017); a honeycomb has 0 / 1 / 120",
        lambda d: f"{ms(d.over(EIGHT, *J, 'all', 'of_three: share_with_two_branches_straight_on (150 deg or more)'), 2)} / {ms(d.over(EIGHT, *J, 'all', 'of_three: share_like_a_Y (no angle above 150 and none below 60)'), 2)} / {ms(d.over(EIGHT, *J, 'all', 'of_three: smallest_angle_deg', 'median'))}",
    )
    LV = ("strands", RING, "vessels_that_leave_a_drawn_vessel (angle en face to its axis, 0 along, 90 across)")
    T.row(
        "Angle at which a vessel leaves a drawn artery under 15 um / a drawn vein under 15 um (to the axis, median, degrees); such vessels per mm2 (arteries / veins, all calibres)",
        "side branches leave at about 78 degrees in larger vessels (Luo 2017); no number for capillaries",
        lambda d: f"{ms(d.over(EIGHT, *LV, 'arteries under 15 um', 'angle_to_the_axis_deg', 'median'))} / {ms(d.over(EIGHT, *LV, 'veins under 15 um', 'angle_to_the_axis_deg', 'median'))}; "
        + f"{num(mean([a + b for a, b in zip(d.over(EIGHT, *LV, 'arteries under 15 um', 'vessels_per_mm2'), d.over(EIGHT, *LV, 'arteries of 15 um and more', 'vessels_per_mm2'))]))} / {num(mean([a + b for a, b in zip(d.over(EIGHT, *LV, 'veins under 15 um', 'vessels_per_mm2'), d.over(EIGHT, *LV, 'veins of 15 um and more', 'vessels_per_mm2'))]))}",
    )
    D = ("directions",)
    T.row(
        "Direction to the radius from the foveal centre (cos^2, 0.5 without order) in the ring 0.5 to 1.4 mm: superficial / intermediate / deep",
        "no number for the bed; Henle's fibres and the arcades give real beds a weak radial order near the fovea",
        lambda d: cells3([d.over(EIGHT, *D, "cos2_to_the_radius_by_distance_from_the_centre_um", b, "500-1400", "cos2") for b in BEDS3], 2),
    )
    T.row(
        "Direction of the superficial capillaries to the radius 30 to 300 um outside the edge of the zone (cos^2)",
        "below 0.5: thin vessels run round the zone there (on the tracings of regions 1 to 30 the sprouts designer measured 0.30 and the fitted designer 0.39 to 0.46 in four bands, each with his own code on drawings; not repeated by the judge)",
        lambda d: ms(d.over(EIGHT, *D, "cos2_to_the_radius_by_distance_from_the_zone_edge_um", "superficial", "30-300", "cos2"), 2),
    )
    T.row(
        "Direction to the way from the nearest drawn artery to the nearest drawn vein (cos^2; pieces that lie between such a pair, both within 0.3 mm): superficial / intermediate / deep; superficial where the pair is 60 to 250 um apart",
        "above 0.5 in the superficial bed (capillaries run from arteriole to venule: Balaratnasingam 2018, An 2020; no number); the deeper beds are not ordered by the superficial vessels",
        lambda d: cells3([d.over(EIGHT, *D, "all drawn vessels", "cos2_to_the_way_from_artery_to_vein", b, "cos2") for b in BEDS3], 2) + f"; {ms(d.over(EIGHT, *D, 'all drawn vessels', 'cos2_to_the_way_from_artery_to_vein_gap_60_to_250um', 'superficial', 'cos2'), 2)}",
    )
    T.row(
        "Superficial capillaries beside drawn arteries of 15 um and more: cos^2 to the axis of the artery within 30 um of the wall / 30 to 60 um / 60 to 120 um",
        "0.5 without order; above 0.5: a capillary runs along the artery (a 'tram line'), below: it stands across",
        lambda d: " / ".join(ms(d.over(EIGHT, *D, "drawn vessels of 15 um and more", "cos2_to_the_axis_of_the_nearest_artery_by_distance_from_its_wall_um", "superficial", k, "cos2"), 2) for k in ("0-30", "30-60", "60-120")),
    )
    LO = ("directions", "local_order")
    T.row(
        "Rows: neighbours side by side 20 to 60 um apart, mean cos 2 (difference of directions) (1 parallel rows, 0 none): superficial / intermediate / deep",
        "positive in the superficial bed ('parallel rows of capillaries between an arteriole and a venule'); no number",
        lambda d: cells3([d.over(EIGHT, *LO, b, "neighbours_side_by_side_20_to_60um: mean cos 2 (difference of directions)") for b in BEDS3], 2),
    )
    T.row(
        "Alignment in blocks of 300 um (0 none, 1 one direction), and its floor when whole vessels are turned at random: superficial / intermediate / deep",
        "no anatomical number",
        lambda d: " / ".join(f"{num(mean(d.over(EIGHT, *LO, b, 'alignment_in_blocks_of_300um')), 2)} (floor {num(mean(d.over(EIGHT, *LO, b, 'alignment_floor_300um (whole vessels turned at random)')), 2)})" for b in BEDS3),
    )
    # ------------------------------------------------------------------------------------------------ 2
    T.head("C. The avascular zone and its ring (3 mm fields, eight eyes)")
    Z = ("zone", "zone_all_vessels")
    T.row(
        "Area, all vessels projected (mm2)",
        "0.278 ± 0.101 (Linderman 2018, 350 eyes); eight eyes cannot test a distribution, and the outline is units' in every design",
        lambda d: ms(d.over(EIGHT, *Z, "area_mm2")),
        [(0.253, 0.303)],
        lambda d: [mean(d.over(EIGHT, *Z, "area_mm2"))],
    )
    T.row(
        "Zone of the graph over the outline that the network declares (area ratio)",
        "1 (the declared outline is the label of the zone)",
        lambda d: ms(d.over(EIGHT, "zone", "declared_outline", "measured_over_declared_area"), 3),
        [1.0],
        lambda d: [mean(d.over(EIGHT, "zone", "declared_outline", "measured_over_declared_area"))],
    )
    T.row(
        "Acircularity of the outline followed at 10 um (and at 2 um); axis ratio",
        "1.13 to 1.19, tolerance 1.10 to 1.22; 1.19 ± 0.12, tolerance 1.12 to 1.24 (Linderman 2018; spec D2)",
        lambda d: f"{ms(d.over(EIGHT, *Z, 'outline_10um', 'acircularity'))} ({ms(d.over(EIGHT, *Z, 'outline_2um', 'acircularity'))}); {ms(d.over(EIGHT, *Z, 'axis_ratio'))}",
        [(1.10, 1.22), (1.12, 1.24)],
        lambda d: [mean(d.over(EIGHT, *Z, "outline_10um", "acircularity")), mean(d.over(EIGHT, *Z, "axis_ratio"))],
    )
    T.row(
        "Deepest point of a vessel inside the declared outline (um); vessel length more than 3 um inside (mm)",
        "0; at most 3 um (spec D3)",
        lambda d: f"{ms(d.over(EIGHT, 'zone', 'declared_outline', 'deepest_vessel_inside_um'))}; {ms(d.over(EIGHT, 'zone', 'declared_outline', 'vessel_length_more_than_3um_inside_mm'), 2)}",
        [(0.0, 3.0)],
        lambda d: [mean(d.over(EIGHT, "zone", "declared_outline", "deepest_vessel_inside_um"))],
    )
    ZB = ("zone", "zones_by_bed")
    T.row(
        "Largest circle that fits the zone of each bed label, superficial / intermediate / deep (um)",
        "515 / 522 / 740 ± 120 (Bonnin 2024, 10 eyes, SD 184 to 240; spec D5: weigh lightly)",
        lambda d: f"{ms(d.over(EIGHT, *ZB, 'superficial (beds 0 and 1 with the drawn vessels)', 'largest_inscribed_circle_um'))} / {ms(d.over(EIGHT, *ZB, 'intermediate', 'largest_inscribed_circle_um'))} / {ms(d.over(EIGHT, *ZB, 'deep', 'largest_inscribed_circle_um'))}",
        [(395, 635), (402, 642), (620, 860)],
        lambda d: [mean(d.over(EIGHT, *ZB, "superficial (beds 0 and 1 with the drawn vessels)", "largest_inscribed_circle_um")), mean(d.over(EIGHT, *ZB, "intermediate", "largest_inscribed_circle_um")), mean(d.over(EIGHT, *ZB, "deep", "largest_inscribed_circle_um"))],
    )
    T.row(
        "Edge of the zones of the deeper beds: acircularity at 10 um of the zone of the intermediate / of the deep label",
        "no number; real deeper slabs thin out towards the fovea without a drawn edge",
        lambda d: f"{ms(d.over(EIGHT, *ZB, 'intermediate', 'acircularity_10um'))} / {ms(d.over(EIGHT, *ZB, 'deep', 'acircularity_10um'))}",
    )

    def closed_count(d: Design, ring: str, key: str) -> str:
        values = [d.get(net, "zone", ring, key) for net in EIGHT]
        values = [v for v in values if isinstance(v, bool)]
        return f"{sum(values)} of {len(values)}" if values else "n/a"

    T.row(
        "Is the ring closed by junctions? Eyes in which the vessels of the superficial slab that touch the zone (within 4 um) are one connected chain round it; the same for the vessels within 30 um; within 60 um",
        "every eye (spec D6: the terminal ring is one closed chain of capillaries)",
        lambda d: f"{closed_count(d, SUP_RING, 'closed_by_junctions (the largest connected part alone encloses the centre)')}; {closed_count(d, SUP_RING, 'closed_by_junctions_within_30um_of_the_zone')}; {closed_count(d, SUP_RING, 'closed_by_junctions_within_60um_of_the_zone')}",
    )
    T.row(
        "The outline of the projection of all vessels: share of its length that is superficial bed; that is a vessel of a deeper bed or between beds",
        "one layer of capillaries at the edge (Chui 2014)",
        lambda d: f"{ms(d.over(EIGHT, 'zone', ALL_RING, 'share_by_bed', 'superficial'), 2)}; {num(mean([1 - a - b for a, b in zip(d.over(EIGHT, 'zone', ALL_RING, 'share_by_bed', 'superficial'), d.over(EIGHT, 'zone', ALL_RING, 'share_by_bed', 'nerve fibre layer'))]), 2)}",
    )
    SD_ = ("zone", SUP_RING, "sides (vessels between junctions on the ring)")
    T.row(
        "The ring in numbers: its sides (vessels between junctions on it): count; length mean (um); longest (um); sides longer than 100 um",
        "'a polygon of a few longer segments with gaps and stubs' (what the raters of round 1 saw in real pictures; no count)",
        lambda d: f"{ms(d.over(EIGHT, *SD_, 'count'))}; {ms(d.over(EIGHT, *SD_, 'length_um', 'mean'))}; {ms(d.over(EIGHT, *SD_, 'longest_um'))}; {ms(d.over(EIGHT, *SD_, 'longer_than_100um'), 2)}",
    )
    T.row(
        "Vessels that leave the ring outward (spokes) per mm of ring; free ends within 150 um of the edge; lumen of the ring: mean, SD over its sides (um)",
        "about 2.9 arterioles feed the ring (Yu 2010); real rings show stubs (free ends in a picture); no count",
        lambda d: f"{ms(d.over(EIGHT, 'zone', SUP_RING, 'spokes (junctions of the ring where a vessel leaves it)', 'per_mm_of_ring'))}; {ms(d.over(EIGHT, 'zone', SUP_RING, 'free_ends_within_150um_of_the_edge'), 2)}; {num(mean(d.over(EIGHT, *SD_, 'lumen_um_mean')), 3)}, {num(mean(d.over(EIGHT, *SD_, 'lumen_um_sd_over_sides')), 2)}",
    )
    PG = ("zone", SUP_RING, "outline_as_a_polygon (8 um tolerance)")
    T.row(
        "The outline as a polygon (8 um tolerance): corners; corners that turn more than 30 degrees; longest side (um)",
        "no count in the sources",
        lambda d: f"{ms(d.over(EIGHT, *PG, 'corners'))}; {ms(d.over(EIGHT, *PG, 'corners_that_turn_more_than_30deg'))}; {ms(d.over(EIGHT, *PG, 'side_um_longest'))}",
    )
    C2 = ("zone", "superficial_capillaries_cos2_to_the_radius_in_bands_from_the_edge_um")
    T.row(
        "Behind the ring: direction of the superficial capillaries to the radius (cos^2) 10 to 30 / 30 to 60 / 60 to 100 / 100 to 150 um outside the edge",
        "about 0.4 by the designers' measurements of tracings (0.40 and 0.41 within 60 um of the border; their codes); a second ring concentric with the first (named by the raters of round 1 as a tell) shows as a band well below that, spokes standing on the ring as a band above 0.5",
        lambda d: " / ".join(num(mean(d.over(EIGHT, *C2, k, "cos2")), 2) for k in ("10-30", "30-60", "60-100", "100-150")),
    )
    LT = ("zone", "loops_that_touch_the_ring (superficial slab, wall-less centrelines)")
    T.row(
        "Loops that touch the ring: per mm of ring; median area (um2); share with the long axis along the ring",
        "no number",
        lambda d: f"{ms(d.over(EIGHT, *LT, 'per_mm_of_ring'))}; {ms(d.over(EIGHT, *LT, 'area_um2_median'))}; {ms(d.over(EIGHT, *LT, 'share_with_the_long_axis_along_the_ring (cos2 to the radius below 0.25)'), 2)}",
    )
    BD = ("zone", "bands_from_the_outline")
    T.row(
        "Density just outside: superficial capillary length in the band of 45 um outside the outline of the zone (mm/mm2)",
        "30.3 to 34.0 (Tam 2010, one layer); tolerance 28 to 37 (spec B1)",
        lambda d: ms(d.over(EIGHT, *BD, "0-45um", "capillaries_superficial")) + f" (all beds {ms(d.over(EIGHT, *BD, '0-45um', 'capillaries_all_beds'))})",
        [(28.0, 37.0)],
        lambda d: [mean(d.over(EIGHT, *BD, "0-45um", "capillaries_superficial"))],
    )
    T.row(
        "Beds 1 and 2 together: first 200 um outside the outline over the plateau at 400 to 1000 um",
        "0.78 ± 0.08 (Rosen 2019; spec B2)",
        lambda d: ms(d.over(EIGHT, "zone", "first_200um_over_plateau (capillaries_superficial_and_intermediate)"), 2),
        [(0.70, 0.86)],
        lambda d: [mean(d.over(EIGHT, "zone", "first_200um_over_plateau (capillaries_superficial_and_intermediate)"))],
    )
    RG = ("zone", "rings_about_the_centre")
    T.row(
        "Beds 1 and 2 together in the rings 300 to 400 and 400 to 800 um from the centre (mm/mm2)",
        "35; 46, ± 20 % (Pinhas 2014, one superficial focus; spec B3)",
        lambda d: f"{ms(d.over(EIGHT, *RG, '300-400um', 'capillaries_superficial_and_intermediate'))}; {ms(d.over(EIGHT, *RG, '400-800um', 'capillaries_superficial_and_intermediate'))}",
        [(28.0, 42.0), (36.8, 55.2)],
        lambda d: [mean(d.over(EIGHT, *RG, "300-400um", "capillaries_superficial_and_intermediate")), mean(d.over(EIGHT, *RG, "400-800um", "capillaries_superficial_and_intermediate"))],
    )
    # ------------------------------------------------------------------------------------------------ 3
    T.head("D. The deep bed, the intermediate bed against it, the capillary-free zone")
    CV = ("deep", "collecting_venules")
    T.row(
        "Collecting venules of the deep bed per mm2 of the ring 0.5 to 1.4 mm; their lumen (um)",
        "3.5 to 4.3, tolerance 3 to 5; 18.8 ± 4.0, tolerance 15 to 21 (An 2020, Cabral 2022; spec E4)",
        lambda d: f"{ms(d.over(EIGHT, *CV, 'per_mm2_of_the_ring_0.5_to_1.4mm'))}; {ms(d.over(EIGHT, *CV, 'lumen_um', 'mean'))}",
        [(3.0, 5.0), (15.0, 21.0)],
        lambda d: [mean(d.over(EIGHT, *CV, "per_mm2_of_the_ring_0.5_to_1.4mm")), mean(d.over(EIGHT, *CV, "lumen_um", "mean"))],
    )
    CN = ("deep", "convergence")
    T.row(
        "Capillaries that converge on one: segments of the deep bed at its foot; vessels of the deep bed across a circle of 50 um / of 100 um about it",
        "not measured in humans (the lobules designer counted six to ten capillaries reaching a centre in OCTAGON pictures; a rater's reading)",
        lambda d: f"{ms(d.over(EIGHT, *CN, 'segments_of_the_deep_bed_at_the_foot', 'mean'))}; {ms(d.over(EIGHT, *CN, 'vessels_of_the_deep_bed_across_a_circle_about_the_foot', '50um', 'mean'))} / {ms(d.over(EIGHT, *CN, 'vessels_of_the_deep_bed_across_a_circle_about_the_foot', '100um', 'mean'))}",
    )
    DR = ("deep", "direction_to_the_nearest_collecting_venule_of_the_deep_bed")
    T.row(
        "Do capillaries run to the collecting venule? cos^2 of deep capillaries to the direction of the nearest foot, 15 to 50 / 50 to 100 / 100 to 150 / 150 to 250 um from it",
        "above 0.5 (vortices: Xu 2019; no number); 1 would be a star",
        lambda d: " / ".join(ms(d.over(EIGHT, *DR, "deep bed", k, "cos2"), 2) for k in ("15-50um", "50-100um", "100-150um", "150-250um")),
    )
    T.row(
        "The same for the capillaries of the intermediate bed (to the feet of the deep bed, en face), 15 to 150 um / beyond; and of the superficial bed, 15 to 150 um",
        "not known; if the two deeper beds share their venules but not their order, a slab of both hides the fans",
        lambda d: f"{ms(d.over(EIGHT, *DR, 'intermediate bed', '15-150um', 'cos2'), 2)} / {ms(d.over(EIGHT, *DR, 'intermediate bed', '150-250um', 'cos2'), 2)}; {ms(d.over(EIGHT, *DR, 'superficial bed', '15-150um', 'cos2'), 2)}",
    )
    LB = ("deep", "lobule")
    T.row(
        "Size of a lobule: distance from a collecting venule to the nearest other, mean ± SD between eyes (SD within an eye) (um); diameter of the circle whose area its gathered length stands for (um)",
        "not measured in humans; 3.5 to 4.3 per mm2 mean about 0.5 mm between neighbours; pig 0.3 to 0.6 mm",
        lambda d: f"{ms(d.over(EIGHT, *LB, 'distance_to_the_nearest_other_collecting_venule_um', 'mean'))} ({num(mean(d.over(EIGHT, *LB, 'distance_to_the_nearest_other_collecting_venule_um', 'sd')))}); {ms(d.over(EIGHT, *LB, 'equivalent_diameter_um', 'mean'))}",
    )
    T.row(
        "A fan or a mesh? Way along the vessels of the deep bed from a place to its venule over the straight distance, mean; longest way inside a lobule (um)",
        "1 for a fan of straight ribs; a honeycomb gives about 1.2 to 1.3",
        lambda d: f"{ms(d.over(EIGHT, *LB, 'way_over_straight_distance', 'mean'), 3)}; {ms(d.over(EIGHT, *LB, 'longest_way_inside_um', 'mean'))}",
    )
    FD = ("deep", "what_feeds_the_deep_bed")
    T.row(
        "What feeds the deep bed: inlets per mm2 (per collecting venule); of these from the intermediate bed / by an arteriole between beds or a drawn artery / from the superficial bed; drawn arteries that touch the deep bed",
        "only from the intermediate bed (An 2020, Cabral 2022, Bonnin 2024; spec E3: at most 1 % otherwise); no count of inlets",
        lambda d: f"{ms(d.over(EIGHT, *FD, 'inlets_per_mm2_of_the_ring'))} ({num(mean(d.over(EIGHT, *FD, 'inlets_per_collecting_venule')), 2)}); "
        + f"{num(mean(d.over(EIGHT, *FD, 'by_what_is_at_the_other_end_per_mm2', 'the intermediate bed')), 3)} / {num(sum(mean(d.over(EIGHT, *FD, 'by_what_is_at_the_other_end_per_mm2', k)) or 0.0 for k in ('an arteriole between beds', 'a drawn artery')), 2)} / {num(mean(d.over(EIGHT, *FD, 'by_what_is_at_the_other_end_per_mm2', 'the superficial bed')) or 0.0, 2)}; {num(mean(d.over(EIGHT, *FD, 'drawn_arteries_that_touch_the_deep_bed_directly (nodes)')), 2)}",
    )
    T.row(
        "Where the inlets land: distance from an inlet to the nearest collecting venule, mean (um), beside the same distance for a random place of the bed",
        "blood enters at the rim of a lobule and leaves at its centre (vortex; no number)",
        lambda d: f"{ms(d.over(EIGHT, *FD, 'distance_from_an_inlet_to_the_nearest_collecting_venule_um', 'mean'))} beside {ms(d.over(EIGHT, *FD, 'distance_of_the_deep_bed_itself_to_the_nearest_collecting_venule_um', 'mean'))}",
    )
    MB = ("deep", "intermediate_bed_against_the_deep_bed")
    T.row(
        "Is the intermediate bed sparser? Its capillary length over that of the superficial bed / over that of the deep bed (ring)",
        "0.88 / 1.09 (Chan 2012: 23.6 against 26.9 and 21.7); device density 0.95 / 1.44 (Lavia 2019: 45.4 against 47.8 and 31.6 %)",
        lambda d: f"{num(mean([a / b for a, b in zip(d.over(EIGHT, *MB, 'intermediate', 'capillary_length_per_area_mm_per_mm2 (en face)'), d.over(EIGHT, *MB, 'superficial', 'capillary_length_per_area_mm_per_mm2 (en face)'))]), 3)} / {num(mean([a / b for a, b in zip(d.over(EIGHT, *MB, 'intermediate', 'capillary_length_per_area_mm_per_mm2 (en face)'), d.over(EIGHT, *MB, 'deep', 'capillary_length_per_area_mm_per_mm2 (en face)'))]), 3)}",
        [0.88, 1.09],
        lambda d: [mean([a / b for a, b in zip(d.over(EIGHT, *MB, "intermediate", "capillary_length_per_area_mm_per_mm2 (en face)"), d.over(EIGHT, *MB, "superficial", "capillary_length_per_area_mm_per_mm2 (en face)"))]), mean([a / b for a, b in zip(d.over(EIGHT, *MB, "intermediate", "capillary_length_per_area_mm_per_mm2 (en face)"), d.over(EIGHT, *MB, "deep", "capillary_length_per_area_mm_per_mm2 (en face)"))])],
    )
    T.row(
        "Is it drained by the same venules? Draining places of the intermediate bed per mm2; over the collecting venules of the deep bed; share of the deep bed's collecting venules with one within 60 um",
        "1.53 times as many venules drain the intermediate as the deep bed (An 2020: 181 against 118 of 518); 85 % (An 2020) to 97 % (Cabral 2022) of the venules that drain the deep bed drain the intermediate bed too",
        lambda d: f"{ms(d.over(EIGHT, *MB, 'draining_places_of_the_intermediate_bed_per_mm2_of_the_ring'))}; {ms(d.over(EIGHT, *MB, 'over_collecting_venules_of_the_deep_bed'), 3)}; {ms(d.over(EIGHT, *MB, 'share_of_collecting_venules_of_the_deep_bed_with_a_draining_place_of_the_intermediate_bed_within_60um'), 2)}",
        [1.53, (0.85, 0.97)],
        lambda d: [mean(d.over(EIGHT, *MB, "over_collecting_venules_of_the_deep_bed")), mean(d.over(EIGHT, *MB, "share_of_collecting_venules_of_the_deep_bed_with_a_draining_place_of_the_intermediate_bed_within_60um"))],
    )
    T.row(
        "Is it a plane? Mean inclination of its capillaries to the plane (degrees) and SD of their depth (um): superficial / intermediate / deep",
        "the intermediate network is three-dimensional with oblique segments, the deep one planar (Chan 2012, description); no number",
        lambda d: " / ".join(f"{num(mean(d.over(EIGHT, *MB, b, 'inclination_to_the_plane_deg_mean (length-weighted)')), 2)} and {num(mean(d.over(EIGHT, *MB, b, 'depth_um_sd_within_the_bed')), 2)}" for b in BEDS3),
    )
    return T


def free_zone_rows(T: Table, designs: dict[str, Design]) -> dict:
    """The capillary-free zone: the rings of the eight 3 mm fields added, and the 6 mm field of eye 6001."""
    pooled = {}
    for name, d in designs.items():
        results = [d.m[net]["free"] for net in EIGHT if isinstance(d.m.get(net, {}).get("free"), dict) and "profiles" in d.m[net]["free"]]
        pooled[name] = r2free.pooled(results) if results else {}
    classes = ["15-20um", "20-30um", "30-45um", "45-70um"]

    def cell(key: str, digits: int = 3):
        def f(d: Design) -> str:
            row = pooled[d.name]
            wide = (d.m.get("6001_fovea6", {}).get("free") or {}).get("profiles", {})
            a = " / ".join(num(row.get(f"arteries_{c}", {}).get(key), digits) for c in classes)
            b = " / ".join(num(wide.get(f"arteries_{c}", {}).get(key), digits) for c in classes)
            return f"{a} (6 mm field of eye 6001: {b})"

        return f

    T.row(
        "Beside drawn arteries of 15 to 20 / 20 to 30 / 30 to 45 / 45 to 70 um: distance from the wall at which the superficial capillary length per area reaches half of its plateau (um; the eight 3 mm fields added)",
        "about 30 to 50 a side (histology, Balaratnasingam 2018); not dependent on calibre; 'not as pronounced' beside arterioles",
        cell("zone_width_um (profile first reaches half of the plateau)"),
    )
    T.row(
        "The same arteries: width of the zone by the length that is missing below the plateau (um a side)",
        "36 to 39 (Tang 2021, by area), tolerance 25 to 45 for arteries of 20 to 70 um, spread between classes at most 8 um (spec I2)",
        cell("zone_width_um (missing length below the plateau out to 90 um, per side)"),
        [(25, 45)] * 3,
        lambda d: [pooled[d.name].get(f"arteries_{c}", {}).get("zone_width_um (missing length below the plateau out to 90 um, per side)") for c in classes[1:]],
    )
    T.row(
        "The same arteries: superficial capillary length within 20 um of the wall over the plateau; under the lumen over the plateau",
        "near 0; at most 0.10 for arteries of 20 to 70 um (spec I1); no capillary of the superficial bed crosses an artery in its plane",
        lambda d: cell("density_within_20um_of_the_wall_over_plateau", 2)(d) + "; under the lumen " + " / ".join(num(pooled[d.name].get(f"arteries_{c}", {}).get("density_under_the_lumen_over_plateau"), 2) for c in classes),
        [(0.0, 0.10)] * 3,
        lambda d: [pooled[d.name].get(f"arteries_{c}", {}).get("density_within_20um_of_the_wall_over_plateau") for c in classes[1:]],
    )
    T.row(
        "Beside drawn arteries under 12 um / of 12 to 15 um (twigs): half-plateau distance (um); density within 20 um over plateau",
        "0: a twig that feeds the bed has no zone (spec I3, at most 5 um)",
        lambda d: " / ".join(f"{num(pooled[d.name].get(f'arteries_{c}', {}).get('zone_width_um (profile first reaches half of the plateau)'))}; {num(pooled[d.name].get(f'arteries_{c}', {}).get('density_within_20um_of_the_wall_over_plateau'), 2)}" for c in ("0-12um", "12-15um")),
    )
    T.row(
        "Beside drawn veins of 15 to 20 / 20 to 30 / 30 to 45 um: half-plateau distance (um); density within 20 um of the wall over plateau",
        "0, at most 5 um (no zone beside veins under 45 um: Balaratnasingam 2018; spec I4)",
        lambda d: " / ".join(f"{num(pooled[d.name].get(f'veins_{c}', {}).get('zone_width_um (profile first reaches half of the plateau)'))}; {num(pooled[d.name].get(f'veins_{c}', {}).get('density_within_20um_of_the_wall_over_plateau'), 2)}" for c in ("15-20um", "20-30um", "30-45um")),
        [(0, 5)] * 3,
        lambda d: [pooled[d.name].get(f"veins_{c}", {}).get("zone_width_um (profile first reaches half of the plateau)") for c in ("15-20um", "20-30um", "30-45um")],
    )
    return pooled


def wiring_rows(T: Table) -> None:
    T.head("E. Wiring (3 mm fields, field proper; sums or means over the eight eyes)")
    E = ("wiring", "ends_and_islands")
    B = ("wiring", "both_sides")
    C = ("wiring", "crossings_without_a_junction")

    def total(d: Design, *keys) -> str:
        v = d.over(EIGHT, *keys)
        return num(int(round(sum(v)))) if v else "n/a"

    T.row(
        "Blind ends of vessels that are not drawn (sum over eight eyes); islands (parts of the graph without a drawn vessel, certain)",
        "0; 0",
        lambda d: f"{total(d, *E, 'blind_ends_of_vessels_not_drawn_in_the_field_proper')}; {total(d, *E, 'islands (parts without a drawn vessel)', 'certain (no cut end)')}",
    )
    T.row(
        "Vessels on no way from a drawn artery to a drawn vein (a dead branch or a loop on one node: no blood whatever the pressures): number per eye; their length (mm per eye); share of the length that is not drawn; of these loops on one node (per eye)",
        "0 (every capillary joined to both sides)",
        lambda d: f"{ms(d.over(EIGHT, *B, 'on_no_way_from_an_artery_to_a_vein'))}; {ms(d.over(EIGHT, *B, 'their_length_mm'), 2)}; {num(mean(d.over(EIGHT, *B, 'share_of_the_length_not_drawn')), 2)}; {num(mean(d.over(EIGHT, *B, 'of_these_loops_on_one_node')), 2)}",
        [0.0],
        lambda d: [mean(d.over(EIGHT, *B, "their_length_mm"))],
    )
    T.row(
        "Parts of the graph of vessels that are not drawn that touch only veins or only arteries, certain (per eye; mm in the field proper)",
        "0",
        lambda d: f"{num(mean([a + b for a, b in zip(d.over(EIGHT, *B, 'parts_of_the_graph_of_vessels_not_drawn', 'veins only, certain', 'parts'), d.over(EIGHT, *B, 'parts_of_the_graph_of_vessels_not_drawn', 'arteries only, certain', 'parts'))]), 2)}; {num(mean([a + b for a, b in zip(d.over(EIGHT, *B, 'parts_of_the_graph_of_vessels_not_drawn', 'veins only, certain', 'length_mm_in_the_field_proper'), d.over(EIGHT, *B, 'parts_of_the_graph_of_vessels_not_drawn', 'arteries only, certain', 'length_mm_in_the_field_proper'))]), 2)}",
    )
    T.row(
        "Share of the superficial bed in its largest connected part (its own vessels alone) / intermediate / deep",
        "at least 0.95 for the superficial bed in a 3 mm field at the fovea (spec H5)",
        lambda d: " / ".join(ms(d.over(EIGHT, *E, "share_of_a_bed_in_its_largest_connected_part (the bed's own vessels, field proper)", b), 2) for b in BEDS3),
        [(0.95, 1.0)],
        lambda d: [mean(d.over(EIGHT, *E, "share_of_a_bed_in_its_largest_connected_part (the bed's own vessels, field proper)", "superficial"))],
    )
    T.row(
        "Tips of drawn vessels with nothing at the tip (per eye); drawn vessel beyond its last junction (mm per eye; longest stub, um)",
        "0 (the end of a twig beyond its last capillary carries no blood)",
        lambda d: f"{ms(d.over(EIGHT, *E, 'tips_of_drawn_vessels_with_nothing_at_the_tip_in_the_field_proper'))}; {ms(d.over(EIGHT, *E, 'drawn_vessel_beyond_its_last_junction_mm (sum over those tips)'), 2)} ({num(max(d.over(EIGHT, *E, 'longest_such_stub_um') or [float('nan')]))})",
    )
    names = {"superficial": "superficial bed x superficial bed", "intermediate": "intermediate bed x intermediate bed", "deep": "deep bed x deep bed"}
    T.row(
        "Two vessels of one bed that cross without a junction at one depth (lumens run through each other), per mm2: superficial / intermediate / deep; all three per eye",
        "0 (two capillaries of one plane that cross are joined)",
        lambda d: " / ".join(ms(d.over(EIGHT, *C, "pairs", names[b], "at_one_depth_per_mm2")) if d.over(EIGHT, *C, "pairs", names[b], "at_one_depth_per_mm2") else "0" for b in BEDS3)
        + f"; {num(mean([sum((d.get(net, *C, 'pairs', names[b], 'at_one_depth') or 0) for b in BEDS3) for net in EIGHT if d.get(net, *C) is not None]))}",
        [0.0],
        lambda d: [mean([sum((d.get(net, *C, "pairs", names[b], "at_one_depth_per_mm2") or 0) for b in BEDS3) for net in EIGHT if d.get(net, *C) is not None])],
    )
    SS = ("wiring", "lumens_side_by_side")
    T.row(
        "Two lumens in one place along their course: length of vessel that is not drawn whose centre lies inside the lumen of another vessel of its bed, more than 20 um from a junction they share (mm per mm2: superficial / intermediate / deep); the same inside the lumen of a drawn vessel (mm per mm2); share of the length that is not drawn that lies inside any other lumen (of its bed, of another label or drawn)",
        "0 (spec H1 for drawn vessels)",
        lambda d: " / ".join(num(mean(d.over(EIGHT, *SS, "same_bed_by_bed_mm_per_mm2", b)), 2) for b in BEDS3) + f"; {ms(d.over(EIGHT, *SS, 'with_a_drawn_vessel_mm_per_mm2'), 2)}; {num(mean(d.over(EIGHT, *SS, 'share_of_the_length_not_drawn (any of the three)')), 2)}",
        [0.0],
        lambda d: [mean(d.over(EIGHT, *SS, "share_of_the_length_not_drawn (any of the three)"))],
    )
    T.row(
        "The same as a share of the junctions of the three beds (a crossing without a node is a junction of four that the graph does not have)",
        "0",
        lambda d: num(mean([sum((d.get(net, *C, "pairs", names[b], "at_one_depth_per_mm2") or 0) for b in BEDS3) * 9.0 / max(1.0, 9.0 * sum((d.get(net, "strands", RING, "junctions_off_the_drawn_vessels", b, "per_mm2") or 0) for b in BEDS3)) for net in EIGHT if d.get(net, *C) is not None]), 2),
    )
    T.row(
        "Capillaries of the nerve fibre bed against those of the superficial bed: crossings en face per mm2; of these at one depth",
        "the two lie in different layers where the nerve fibre layer is thick; in the macula they are one slab",
        lambda d: f"{ms(d.over(EIGHT, *C, 'pairs', 'nerve fibre bed x superficial bed', 'cross_en_face_per_mm2'))}; {ms(d.over(EIGHT, *C, 'pairs', 'nerve fibre bed x superficial bed', 'at_one_depth_per_mm2'))}",
    )
    T.row(
        "Vessels that are not drawn through the lumen of a drawn vessel (crossings at one depth per mm2); drawn arteries through drawn veins (crossings with lumens through each other, sum of eight eyes, of crossings)",
        "0 (spec H1); 0 (spec G4)",
        lambda d: f"{ms(d.over(EIGHT, *C, 'not_drawn_against_drawn_at_one_depth_per_mm2'))}; {total(d, *C, 'drawn_artery_against_drawn_vein', 'lumens_run_through_each_other')} of {total(d, *C, 'drawn_artery_against_drawn_vein', 'cross')}",
    )


def flow_rows(T: Table) -> None:
    T.head("F. Flow, solved by the judge with the specification's solver and boundary conditions (3 mm field of eye 6001; ring 0.5 to 1.4 mm unless said)")
    A = "A: the specification (inflow given at every arterial root; lumens as saved)"
    Bc = "B: as A, but the roots of one thin part of the arterial tree (under 20 um) share one pressure"
    Cc = "C: as A, every vessel that is not drawn 6.5 um wide (the pattern alone)"
    R = "ring 0.5 to 1.4 mm"
    F = "within 0.75 mm of the fovea"
    three_beds = "three beds of the inner retina"

    def g(d: Design, case: str, *keys):
        x = (d.flow or {}).get("cases", {}).get(case)
        for k in keys:
            if not isinstance(x, dict):
                return None
            x = x.get(k)
        return x

    T.row(
        "Could it be solved? Share of the length that is not drawn without a pressure; largest imbalance at a node over its throughput",
        "0; conserved",
        lambda d: f"{num(g(d, A, 'not_solved', 'share_of_the_length_not_drawn_in_the_field_proper'))}; {num(g(d, A, 'conservation', 'largest_imbalance_over_throughput_at_a_free_node'), 2)}",
    )
    T.row(
        "Speed of red cells in capillaries, median (quartiles); mean (mm/s), three beds",
        "1.0 to 1.6 (cycle means 1.18 to 1.49 in five studies; spec F3)",
        lambda d: f"{num(g(d, A, 'capillaries', R, three_beds, 'red_cell_speed_mm_s (per vessel)', 'median'), 2)} ({num(g(d, A, 'capillaries', R, three_beds, 'red_cell_speed_mm_s (per vessel)', 'p25'), 2)} to {num(g(d, A, 'capillaries', R, three_beds, 'red_cell_speed_mm_s (per vessel)', 'p75'), 2)}); {num(g(d, A, 'capillaries', R, three_beds, 'red_cell_speed_mm_s (per vessel)', 'mean'), 3)}",
        [(1.0, 1.6)],
        lambda d: [g(d, A, "capillaries", R, three_beds, "red_cell_speed_mm_s (per vessel)", "mean")],
    )
    T.row(
        "The same within 0.75 mm of the fovea: median; mean; flow per capillary (pL/s)",
        "1.18 to 1.49 mm/s; 19.9 pL/s ± 25 % (Ding 2026; spec F3)",
        lambda d: f"{num(g(d, A, 'capillaries', F, three_beds, 'red_cell_speed_mm_s (per vessel)', 'median'), 2)}; {num(g(d, A, 'capillaries', F, three_beds, 'red_cell_speed_mm_s (per vessel)', 'mean'), 3)}; {num(g(d, A, 'capillaries', F, three_beds, 'flow_pl_s (per vessel)', 'mean'), 3)}",
        [(1.0, 1.6), (14.9, 24.9)],
        lambda d: [g(d, A, "capillaries", F, three_beds, "red_cell_speed_mm_s (per vessel)", "mean"), g(d, A, "capillaries", F, three_beds, "flow_pl_s (per vessel)", "mean")],
    )
    T.row(
        "Spread: SD over mean of the speed per vessel, superficial / intermediate / deep",
        "0.50 ± 0.056 measured (Bedggood and Metha 2012); at most 0.90 / 0.90 / 0.95 (spec F4)",
        lambda d: " / ".join(num(g(d, A, "capillaries", R, b, "sd_over_mean_of_speed_per_vessel"), 2) for b in BEDS3),
        [(0.0, 0.90), (0.0, 0.90), (0.0, 0.95)],
        lambda d: [g(d, A, "capillaries", R, b, "sd_over_mean_of_speed_per_vessel") for b in BEDS3],
    )
    T.row(
        "Nearly at rest: share of the capillary length of a bed below a tenth of its mean speed, superficial / intermediate / deep; share of the length of the three beds with red cells below 0.1 mm/s",
        "about 2 % of capillaries without red cells (Ding 2026, a lower bound); at most 6 % (spec F5)",
        lambda d: " / ".join(num(g(d, A, "capillaries", R, b, "share_of_length_below_a_tenth_of_the_mean_speed"), 2) for b in BEDS3) + f"; {num(g(d, A, 'capillaries', R, three_beds, 'share_of_length_with_red_cells_below_0.1_mm_s'), 2)}",
        [(0.0, 0.06)] * 3,
        lambda d: [g(d, A, "capillaries", R, b, "share_of_length_below_a_tenth_of_the_mean_speed") for b in BEDS3],
    )
    T.row(
        "Speed in the deep bed over that in the two beds above",
        "0.7 ± 0.15 (Hwang 2023; spec F6)",
        lambda d: num(g(d, A, "capillaries", R, "speed_in_the_deep_bed_over_that_in_the_two_beds_above (means by length)"), 2),
        [(0.55, 0.85)],
        lambda d: [g(d, A, "capillaries", R, "speed_in_the_deep_bed_over_that_in_the_two_beds_above (means by length)")],
    )
    T.row(
        "Pressure that the solve needs at the arterial roots (mmHg, weighted by inflow: mean; highest) beside the pressure of the arterial tree there; share of roots whose tree pressure lies below the solved one",
        "order of 5 to 15 mmHg from arteriole to venule; no measurement in man (spec F7: reported)",
        lambda d: f"{num(g(d, A, 'arterial_roots', 'solved_pressure_mmhg (weighted by inflow)', 'mean'), 3)}; {num(g(d, A, 'arterial_roots', 'highest_solved_pressure_mmhg'), 3)} beside {num(g(d, A, 'arterial_roots', 'tree_pressure_there_mmhg (weighted by inflow)', 'mean'), 3)}; {num(g(d, A, 'arterial_roots', 'share_of_roots_whose_tree_pressure_lies_below_the_solved_one'), 2)}",
    )
    T.row(
        "Venous roots that give blood to the beds (share); arterial / venous roots per mm2 of what is saved",
        "at most 1 % (spec F8)",
        lambda d: f"{num(g(d, A, 'venous_roots', 'share_that_give_blood_to_the_bed'), 2)}; {num((d.flow or {}).get('roots', {}).get('arterial_per_mm2_of_what_is_saved'))} / {num((d.flow or {}).get('roots', {}).get('venous_per_mm2_of_what_is_saved'))}",
    )
    T.row(
        "Does the answer hang on the judge's reading of the roots? Case B (roots of one thin arterial part share one pressure): median; mean; SD over mean (three beds); share below a tenth of the mean",
        "as above",
        lambda d: f"{num(g(d, Bc, 'capillaries', R, three_beds, 'red_cell_speed_mm_s (per vessel)', 'median'), 2)}; {num(g(d, Bc, 'capillaries', R, three_beds, 'red_cell_speed_mm_s (per vessel)', 'mean'), 3)}; {num(g(d, Bc, 'capillaries', R, three_beds, 'sd_over_mean_of_speed_per_vessel'), 3)}; {num(g(d, Bc, 'capillaries', R, three_beds, 'share_of_length_below_a_tenth_of_the_mean_speed'), 2)}",
    )
    T.row(
        "The pattern alone: case C (every vessel that is not drawn 6.5 um): median; mean; SD over mean (three beds); share below a tenth; deep over the two beds above",
        "as above; with one lumen everywhere the three patterns of round 1 gave SD over mean 1.2 to 1.4 and 8 to 13 %",
        lambda d: f"{num(g(d, Cc, 'capillaries', R, three_beds, 'red_cell_speed_mm_s (per vessel)', 'median'), 2)}; {num(g(d, Cc, 'capillaries', R, three_beds, 'red_cell_speed_mm_s (per vessel)', 'mean'), 3)}; {num(g(d, Cc, 'capillaries', R, three_beds, 'sd_over_mean_of_speed_per_vessel'), 3)}; {num(g(d, Cc, 'capillaries', R, three_beds, 'share_of_length_below_a_tenth_of_the_mean_speed'), 2)}; {num(g(d, Cc, 'capillaries', R, 'speed_in_the_deep_bed_over_that_in_the_two_beds_above (means by length)'), 2)}",
    )
    T.row(
        "Blood of the deep bed in the solve (case A, field proper): share of its inflow through vessels between beds labelled capillary / artery / vein, straight from a drawn artery; share of its outflow through veins of 10 um and more between beds (collecting venules) / through capillaries between beds",
        "supplied only from the intermediate bed, drained by collecting venules (An 2020, Cabral 2022, Bonnin 2024: anatomy, not flow); the specification counts the inflow that does not come through a diving arteriole (E3: at most 1 %)",
        lambda d: " / ".join(num(g(d, A, "deep_bed", k), 2) for k in ("inflow_share_through_vessels_between_beds_labelled_capillary", "inflow_share_through_vessels_between_beds_labelled_artery", "inflow_share_through_vessels_between_beds_labelled_vein"))
        + f", {num(g(d, A, 'deep_bed', 'inflow_share_straight_from_a_drawn_artery'), 2)}; "
        + " / ".join(num(g(d, A, "deep_bed", k), 2) for k in ("outflow_share_through_veins_of_10um_and_more_between_beds (collecting venules)", "outflow_share_through_capillaries_between_beds")),
    )
    own = "the_network's_own_flow (as saved by its maker)"
    T.row(
        "The flow that the network itself carries in its files, where its maker solved one (same vessels, same rule for red cells): median; mean (mm/s); SD over mean; share of length below a tenth of the mean",
        "as above (round 2 asked no flow of the designs; units wrote its lumens with its own solve, which is why its saved flow is even and the judge's solve of the same lumens is not: spec experiment E4)",
        lambda d: "none saved" if (d.flow or {}).get(own) is None else f"{num((d.flow or {})[own]['red_cell_speed_mm_s (per vessel, ring, three beds)']['median'], 2)}; {num((d.flow or {})[own]['red_cell_speed_mm_s (per vessel, ring, three beds)']['mean'], 3)}; {num((d.flow or {})[own]['sd_over_mean'], 2)}; {num((d.flow or {})[own]['share_of_length_below_a_tenth_of_the_mean_speed'], 2)}",
    )


def intermediate_bed(d: Design) -> dict:
    """The numbers of the small table 'the intermediate bed against what is published' (means over eight eyes)."""
    W1 = ("nasal", "1mm", "beds")
    LOOP = ("nasal", "loops_1mm")
    MB = ("deep", "intermediate_bed_against_the_deep_bed")
    DR = ("deep", "direction_to_the_nearest_collecting_venule_of_the_deep_bed")
    length = {b: mean(d.over(M4, *W1, b, "capillaries_by_calibre_mm_per_mm2")) for b in BEDS3}
    ring = {b: mean(d.over(EIGHT, "basic", RING, "beds", b, "capillaries_by_calibre_mm_per_mm2")) for b in BEDS3}
    deep_order = mean(d.over(EIGHT, *DR, "deep bed", "15-50um", "cos2"))
    mid_order = mean(d.over(EIGHT, *DR, "intermediate bed", "15-150um", "cos2"))

    def ratio(x: dict, a: str, b: str):
        return None if not x[a] or not x[b] else x[a] / x[b]

    both = None
    if deep_order is not None and mid_order is not None and ring["deep"] and ring["intermediate"]:
        both = (deep_order * ring["deep"] + mid_order * ring["intermediate"]) / (ring["deep"] + ring["intermediate"])
    return {
        "length_at_2mm_nasal_mm_per_mm2 (superficial, intermediate, deep)": [length[b] for b in BEDS3],
        "intermediate_over_superficial_at_2mm_nasal": ratio(length, "intermediate", "superficial"),
        "intermediate_over_deep_at_2mm_nasal": ratio(length, "intermediate", "deep"),
        "intermediate_over_superficial_in_the_ring": ratio(ring, "intermediate", "superficial"),
        "intermediate_over_deep_in_the_ring": ratio(ring, "intermediate", "deep"),
        "draining_places_over_collecting_venules_of_the_deep_bed": mean(d.over(EIGHT, *MB, "over_collecting_venules_of_the_deep_bed")),
        "share_of_deep_collecting_venules_with_a_draining_place_of_the_intermediate_bed_within_60um": mean(d.over(EIGHT, *MB, "share_of_collecting_venules_of_the_deep_bed_with_a_draining_place_of_the_intermediate_bed_within_60um")),
        "cos2_of_intermediate_capillaries_to_the_nearest_deep_foot_15_to_150um": mid_order,
        "cos2_of_deep_capillaries_to_the_nearest_foot_15_to_50um": deep_order,
        "cos2_of_the_two_beds_together_by_their_lengths_in_the_ring (arithmetic, not a measured slab)": both,
        "inclination_deg (superficial, intermediate, deep)": [mean(d.over(EIGHT, *MB, b, "inclination_to_the_plane_deg_mean (length-weighted)")) for b in BEDS3],
        "share_of_the_window_at_2mm_nasal_inside_loops_closed_by_its_own_vessels": mean(d.over(M4, *LOOP, "intermediate", "between_centrelines", "share_of_window_in_closed_loops")),
        "loop_area_wall_to_wall_um2_mean": mean(d.over(M4, *LOOP, "intermediate", "wall_to_wall", "mean_um2")),
        "way_along_the_deep_bed_to_its_venule_over_the_straight_distance": mean(d.over(EIGHT, "deep", "lobule", "way_over_straight_distance", "mean")),
    }


def main() -> None:
    names = sys.argv[1:] or ["units", "lobules", "sprouts"]
    designs = {name: Design(name) for name in names}
    T = build(designs)
    pooled = free_zone_rows(T, designs)
    wiring_rows(T)
    flow_rows(T)
    out = {"designs": names, "rows": T.rows, "networks_measured": {name: sorted(d.m) for name, d in designs.items()}, "free_zone_pooled_over_eight_eyes": pooled, "intermediate_bed": {name: intermediate_bed(d) for name, d in designs.items()}}
    (WORK / "table.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
    (WORK / "table.md").write_text(T.markdown())
    print(T.markdown())


if __name__ == "__main__":
    main()
