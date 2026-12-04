"""Every number of the reading that is derived here and not printed by a source, computed from the printed numbers.

Usage: python -I estimates.py [OUT_JSON]
Each entry names the claim it belongs to (claims.json), the inputs with their source and the formula.
"""
import json
import math
import sys


def normal_cdf(z: float) -> float:
    return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))


def lognormal_share_below(fraction_of_mean: float, sd_over_mean: float) -> float:
    sigma = math.sqrt(math.log(1.0 + sd_over_mean**2))
    return normal_cdf((math.log(fraction_of_mean) + sigma**2 / 2.0) / sigma)


def expected_excess_of_normal(mean: float, sd: float, limit: float) -> float:
    """E[max(X - limit, 0)] for X normal."""
    z = (limit - mean) / sd
    density = math.exp(-z * z / 2.0) / math.sqrt(2.0 * math.pi)
    return sd * (density - z * (1.0 - normal_cdf(z)))


def jia_density(thickness_um: float) -> float:
    """Device density of the radial peripapillary capillaries from nerve fibre layer thickness (Jia 2017)."""
    layers = (thickness_um - 17.9) / 9.0
    return 0.0 if layers <= 0 else 0.84 * (1.0 - 0.81**layers)


def main() -> None:
    out: dict[str, object] = {}

    # Q1-06: Mo 2017, S1 Table means over 99 regions; region of about 2 x 2 deg taken as 0.3506 mm2
    region_mm2 = 0.3506
    end_points = {1: 213.0, 5: 129.364, 10: 102.586}
    density_per_mm = {1: 22.633, 5: 24.976, 10: 25.009}
    out["Q1-06 end points per mm of skeleton (1, 5, 10 frames)"] = [
        round(end_points[n] / (density_per_mm[n] * region_mm2), 1) for n in (1, 5, 10)
    ]
    out["Q1-06 end points per mm2 (1, 5, 10 frames)"] = [round(end_points[n] / region_mm2) for n in (1, 5, 10)]
    out["Q1-06 skeleton length between two free ends, um (1, 5, 10 frames)"] = [
        round(1000.0 * density_per_mm[n] * region_mm2 / end_points[n]) for n in (1, 5, 10)
    ]
    out["Q1-03/04/05 change from 1 to 10 frames, % (end points, segment length, density)"] = [
        round(100 * (102.586 / 213.0 - 1), 1),
        round(100 * (30.726 / 15.908 - 1), 1),
        round(100 * (25.009 / 22.633 - 1), 1),
    ]

    # Q1-17: Yu 2023, medians of the coefficient of variation, capillaries 33 %, large vessels 16 %
    out["Q1-17 capillary part of the frame-to-frame variation, %"] = round(math.sqrt(33.0**2 - 16.0**2), 1)

    # Q1-21/22: Szpernal 2023, table 1
    field_mm2 = 2.38**2
    out["Q1-21 background of the field, mm2 (51.09 % of 2.38 mm squared)"] = round((1 - 0.4891) * field_mm2, 3)
    out["Q1-22 number of cells without the FAZ (2.623 mm2 / 0.0012 mm2)"] = round(2.623 / 0.0012)
    out["Q1-22 cells per mm2"] = round(2.623 / 0.0012 / field_mm2)
    out["Q1-22 area-weighted mean cell area, um2 ((SD2 + mean2) / mean with 1600 and 1200 um2)"] = round(
        (1600.0**2 + 1200.0**2) / 1200.0
    )

    # Q1-24: Kraker 2020, 1872 end points per 3 mm image after averaging five frames
    out["Q1-24 end points per mm2 (field 9 and 5.66 mm2)"] = [round(1872 / 9.0), round(1872 / field_mm2)]
    out["Q1-24 end points per mm of skeleton (lowest: 9 mm2 and 20 mm-1; highest: 5.66 mm2 and 13 mm-1)"] = [
        round(1872 / 9.0 / 20.0, 1),
        round(1872 / field_mm2 / 13.0, 1),
    ]

    # Q2-10: An 2018, area density over width
    out["Q2-10 length on OCTA over length in histology ((40.2 / 10.2) / (52.1 / 8.2))"] = round((40.2 / 10.2) / (52.1 / 8.2), 2)

    # Q2-13: Gao 2025, ring 0.6 to 1.5 mm
    ring_mm2 = math.pi * (1.5**2 - 0.6**2)
    out["Q2-13 ring area, mm2"] = round(ring_mm2, 2)
    out["Q2-13 nonperfused length per area, mm per mm2"] = round(0.35 / ring_mm2, 3)

    # Q3-02: Yang 2017 (0.05 and 0.11) against the static level of Su 2016 (0.030 to 0.036)
    out["Q3-02 signal above background at haematocrit 45 % over that at 32 % (static 0.030, 0.033, 0.036)"] = [
        round((0.11 - s) / (0.05 - s), 1) for s in (0.030, 0.033, 0.036)
    ]

    # Q3-03: saturation 1 - exp(-alpha t) at 5 ms for the two example capillaries of Hwang 2025
    out["Q3-03 saturation at 5 ms for alpha 0.88 and 1.99 per ms"] = [round(1 - math.exp(-a * 5.0), 3) for a in (0.88, 1.99)]
    out["Q3-03 saturation at 3.3 ms for alpha 0.88 and 1.99 per ms"] = [round(1 - math.exp(-a * 3.3), 3) for a in (0.88, 1.99)]

    # Q3-07 with Q3-06
    out["Q3-07 fall of total retinal blood flow under oxygen, %"] = round(100 * (1 - 18.7 / 44.3), 1)

    # Q4-03: Ding 2026, SD over mean 6.14 / 9.46
    spread = 6.14 / 9.46
    out["Q4-03 SD over mean of red-cell flow"] = round(spread, 2)
    out["Q4-03 share of segments below 0.2 and 0.33 of the mean if log-normal, %"] = [
        round(100 * lognormal_share_below(f, spread), 1) for f in (0.2, 0.33)
    ]
    out["Q4-02 share of tubes without red cells, % (8 of 439)"] = round(100 * 8 / 439, 1)

    # Q5-03/04: An 2021, crossings on a grid over a field of 1.24 mm
    crossings = {"superficial": 41.4, "intermediate": 47.1, "deep": 38.8, "all": 127.6}
    out["Q5-03 share of crossings by plexus, %"] = [round(100 * crossings[k] / (41.4 + 47.1 + 38.8)) for k in ("superficial", "intermediate", "deep")]
    for lines in (4, 8):
        out[f"Q5-04 length per area, mm-1, if the grid has {lines} lines of 1.24 mm (pi/2 x crossings / line length)"] = {
            k: round(math.pi / 2.0 * v / (lines * 1.24), 1) for k, v in crossings.items()
        }

    # Q5-05: Chan 2012, area fraction over a capillary width of 8.3 um
    out["Q5-05 length per area from area fraction over 8.3 um, mm-1 (17.4 %, 22.3 %)"] = [round(1000 * a / 8.3, 1) for a in (0.174, 0.223)]

    # Q5-07: Khan 2020
    out["Q5-07 mean drawn width on Cirrus, um (39.6 % over 22.4 mm-1)"] = round(1000 * 0.396 / 22.4, 1)

    # Q5-09: Jia 2017 with the thicknesses of Najeeb 2022
    thickness = {"inner temporal": 16.3, "inner nasal": 20.1, "inner superior": 22.6, "inner inferior": 24.4, "outer nasal": 46.8, "outer superior": 35.9, "outer inferior": 39.5, "outer temporal": 17.5}
    out["Q5-09 device density of the nerve fibre layer bed, %"] = {k: round(100 * jia_density(v), 1) for k, v in thickness.items()}

    # Q5-11: share of the superficial slab in the flow pixels
    out["Q5-11 superficial share on OCTA, % (Lavia 33.0 of 33.0 + 17.2 + 18.7; Campbell 0.28 of 0.28 + 0.22 + 0.13)"] = [
        round(100 * 33.0 / (33.0 + 17.2 + 18.7)),
        round(100 * 0.28 / (0.28 + 0.22 + 0.13)),
    ]

    # Q5-12: free ends of the hand tracings per area
    out["Q5-12 free ends of the tracings per mm2 (1.46 per mm at 20 and 22.3 mm per mm2)"] = [round(1.46 * 20), round(1.46 * 22.3)]

    # Own estimate for mechanism b (not a published number): red cells in the beam of one capillary pixel.
    # Held: 48 to 57 cells per mm, spacing about 20 um with SD 7.2 to 8.6 um, cells occupy 0.41 to 0.48 of the length;
    # speed about 1.3 mm/s; interscan time about 5 ms on AngioVue. Gap between cells taken as normal.
    for beam_um in (8.6, 15.0):
        cells_in_beam = [round(c * beam_um / 1000.0, 2) for c in (48, 57)]
        gap_mean, gap_sd = 20.0 * (1 - 0.45), 7.9
        travel = 1.3 * 5.0
        none_now = expected_excess_of_normal(gap_mean, gap_sd, beam_um) / 20.0
        none_both = expected_excess_of_normal(gap_mean, gap_sd, beam_um + travel) / 20.0
        out[f"mechanism b, own estimate, beam {beam_um} um"] = {
            "mean number of cells in the beam (48 and 57 per mm)": cells_in_beam,
            "share of capillary positions with no cell inside the beam at one instant": round(none_now, 3),
            "share with no cell inside the beam in both B-scans of a pair 5 ms apart": round(none_both, 3),
            "share with no cell in either pair of two independent pairs (merged X and Y volumes)": round(none_both**2, 4),
            "empty positions per mm of capillary at a 10 um pixel, one pair and two pairs": [
                round(100 * none_both, 1),
                round(100 * none_both**2, 2),
            ],
        }

    text = json.dumps(out, indent=1, ensure_ascii=False)
    print(text)
    if len(sys.argv) > 1:
        open(sys.argv[1], "w").write(text + "\n")


if __name__ == "__main__":
    main()
