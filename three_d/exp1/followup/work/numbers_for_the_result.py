"""The numbers of the maker's second pass as lines of text for the result file: from the
number files of volumes/numbers_addendum_1, nothing computed but ranges."""

from __future__ import annotations

import json
from pathlib import Path

EXP = Path(__file__).resolve().parents[2]
OUT = EXP / "volumes" / "numbers_addendum_1"
summary = json.loads((OUT / "summary.json").read_text())
FAMILIES = ("as_built", "fixed", "random", "held", "random_notail")
CHECKS = ("C1", "C2", "C3", "C4")


def f(value, places=3):
    if value is None:
        return "none read"
    return f"{value:.{places}f}"


def span(pair, places=3):
    if pair is None:
        return "none read"
    return f(pair[0], places) if pair[0] == pair[1] else f"{f(pair[0], places)} to {f(pair[1], places)}"


lines = []
for name, of_set in summary["sets"].items():
    for family, of_family in of_set["by_family"].items():
        r, n = of_family["ranges"], of_family["scans"]
        p, parts = of_family["scans_that_pass"], of_family["scans_that_pass_a_part"]
        lines.append(
            f"CHECKS, family {family}, {of_set['what']}; generators [e, q, family number, stream]; script volumes/run_checks.py; "
            f"file volumes/numbers_addendum_1/{name}; {n} scans. "
            f"C1 (grain where the tail label is 1 in both samples, limit 0.95): {span(r['c1'], 4)}; beside it version 2's wording {span(r['c1_v2'])} and the tail itself {span(r['c1_tail'])}; passes in {p['C1']} of {n}. "
            f"C2 (a) neighbours wholly inside a zone (limit 0.85): {span(r['c2a'])}, passes in {parts['C2a']}; (b) three apart (limit 0.5): {span(r['c2b'])}, passes in {parts['C2b']}; "
            f"(c) largest noise of a zone over the chain's, both zones, mean {span(r['c2c_mean'])}, SD {span(r['c2c_sd'])} (within 10 %{'; printed, not asked' if family == 'held' else ''}), passes in {parts['C2c']}; "
            f"beside (a) the pairs by the centre of a voxel: {span(r['c2a_by_centre'])}; C2 passes in {p['C2']} of {n}. "
            f"C3 (i) least share of a sample with noise {span(r['c3i'])} against {span(r['c3i_asked'])} asked, passes in {parts['C3i']}; "
            f"(ii) voxels below the zones with a noise of exactly 0 (limit 0.10): {span(r['c3ii'])}, passes in {parts['C3ii']}; C3 passes in {p['C3']} of {n}. "
            f"C4 Dice of the rule on the tail label (limit 0.5): {span(r['c4_dice'])}; lift of L (limit 0.05): {span(r['c4_lift'])}; passes in {p['C4']} of {n}. "
            f"Counts: voxels with the tail label {span(r['tail_label'])}; bytes equal to 0 {span(r['byte_0'])}; gathered signal in sources without a piece {span(r['no_piece'])}."
        )

scan_lines = []
for name in ("checks_eyes_6001_6003_6005_q0_q1.json", "checks_eye_6006_q0_to_q5.json"):
    for row in json.loads((OUT / name).read_text()):
        ph, c = row["physics"], row["checks"]
        c1, c2, c3, c4 = (c[k] for k in CHECKS)

        def of(key, places=1):
            v = ph.get(key)
            return "-" if v is None else (v if isinstance(v, str) else f"{v:.{places}f}")

        zones = "; ".join(f"{z['mean_over_chain']:.3f}, {z['sd_over_chain']:.3f}" for z in c2["zone_noise"])
        verdict = " ".join(k + (" pass" if v else " FAIL") for k, v in row["passes"].items())
        by = row["passes_by_part"]
        scan_lines.append(
            f"eye {row['eye']} scan {row['q']} seed {row['instrument_seed']} {row['family']} (run_checks.py): "
            f"W {of('W_um')} G {of('G_um')} m {of('m', 2)} c {of('c_um')} D {of('D_um')} f {of('f', 2)} {ph['composition']} r {of('noise_r', 2)} p {of('noise_p', 2)}; {verdict}; "
            f"C1 {f(c1['largest_correlation_of_grain'], 4)} (v2 wording {f(c1['largest_correlation_of_grain_in_the_wording_of_version_2'])}, tail {f(c1['largest_correlation_of_tail'])}); "
            f"C2 a {f(c2['largest_rank_correlation_of_neighbours'])} b {f(c2['largest_rank_correlation_three_apart'])} c {zones} (a {'pass' if by['C2a'] else 'FAIL'}, b {'pass' if by['C2b'] else 'FAIL'}, c {'pass' if by['C2c'] else 'FAIL'}); "
            f"C3 i {f(c3['least_share_found'])}/{f(c3['least_share_asked'])} ii {f(c3['below_the_zones_share_with_noise_exactly_0'])} (i {'pass' if by['C3i'] else 'FAIL'}, ii {'pass' if by['C3ii'] else 'FAIL'}); "
            f"C4 Dice {f(c4['dice_of_the_rule_on_the_tail_label'])} lift {c4['lift_of_l']:+.3f}; volume SHA-256 {row['digests']['volume'][:16]}"
        )

corner_lines = []
for row in summary.get("corners", {}).get("rows", []):
    n = row["numbers"]

    def of(key, places=1):
        v = n.get(key)
        return "-" if v is None else (v if isinstance(v, str) else f"{v:.{places}f}")

    zones = "; ".join(f"{a:.3f}, {b:.3f}" for a, b in row["C2c_zone_noise_mean_and_sd_over_the_chains"])
    verdict = " ".join(k + (" pass" if v else " FAIL") for k, v in row["passes"].items())
    corner_lines.append(
        f"CORNER, eye 6001 scan 0 seed 600100, {row['family']} (corners.py; numbers set, not drawn): W {of('W_um')} G {of('G_um')} m {of('m', 2)} c {of('c_um')} D {of('D_um')} f {of('f', 2)} {n['composition']} r {of('noise_r', 2)} p {of('noise_p', 2)}; {verdict}; "
        f"C1 {f(row['C1_largest_correlation_of_grain'], 4)} (v2 wording {f(row['C1_in_the_wording_of_version_2'], 4)}); C2 a {f(row['C2a_largest_rank_correlation_of_neighbours'])} b {f(row['C2b_largest_rank_correlation_three_apart'])} c {zones}{'' if row['C2c_asked'] else ' (printed, not asked)'}; "
        f"C3 i {f(row['C3i_least_share'])}/{f(row['C3i_asked'])} ii {f(row['C3ii_share_below_the_zones_with_noise_exactly_0'])}; C4 Dice {f(row['C4_dice_on_tail'])} lift {row['C4_lift_of_l']:+.3f}; tail label {f(row['share_of_voxels_with_the_tail_label'])}; bytes 0 {f(row['share_of_bytes_0'])}"
    )

time_lines = []
for family, t in summary.get("time_memory_bytes", {}).items():
    time_lines.append(
        f"TIME AND WEIGHT, {family}, eye 6001, scans 0 and 1 (seeds 600100, 600101), measure.py, {t['processes']} processes, two threads, nice 15: "
        f"open the eye {span(t['seconds_open_eye'], 1)} s; first scan of the field {span(t['seconds_first_scan'], 1)} s; a further scan {span(t['seconds_further_scan'], 1)} s; "
        f"peak memory after two scans {span(t['peak_mb'], 0)} MB; file of 12.5 {t['file_bytes'][0]} to {t['file_bytes'][1]} bytes; "
        f"the same file, volume and noise-free tail from two processes: {'yes' if t['same_bytes_from_two_processes'] else 'NO'}; file SHA-256 of scans 0 and 1: {t['file_sha256_q0_q1'][0][:16]}, {t['file_sha256_q0_q1'][1][:16]}"
    )

json.dump({"by_family": lines, "by_scan": scan_lines, "corners": corner_lines, "time": time_lines}, open(EXP / "followup" / "work" / "numbers_for_the_result.json", "w"), indent=1)
print(len(lines), len(scan_lines), len(corner_lines), len(time_lines))
