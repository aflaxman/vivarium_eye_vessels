"""alt.py : the eight eyes with the superficial bed as it was before the change for requirement B8 (cone 45 degrees, align 0.35, branch mean 14,
third 0.10, drive 1.30; everything else as delivered), measured with the judge's parts basic, wiring, strands, directions: what the trade of B1
against B8 is, eye by eye. Each field is built to one prefix and measured; the next eye overwrites it."""
import json, subprocess, sys
import assemble as A
R = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/combined/"
before = {"grow": {"svp": {"cone_deg": 45.0, "align": 0.35, "branch_mean": 14.0, "third": 0.10, "drive": 1.30}}}
for seed in range(6001, 6009):
    A.make(seed, (0.0, 0.0), 3.0, 0.4, prefix=R + "work/alt/eye", params=before)
    out = R + f"measured/alt_before_b8/{seed}_fovea3.json"
    subprocess.run([R + "work/mq.sh", R + "work/alt/eye", out, "basic,wiring,strands,directions", f"{seed}_fovea3"], check=True, capture_output=True)
    m = json.load(open(out))
    w = m["wiring"]
    part = w["ends_and_islands"]["share_of_a_bed_in_its_largest_connected_part (the bed's own vessels, field proper)"]
    th = m["strands"]["parafoveal_ring_0.5_to_1.4mm"]["beds"]["superficial"]["through_vessels"]
    print(seed, "largest part", {k[:5]: round(v, 3) for k, v in part.items()}, "| no way", w["both_sides"]["on_no_way_from_an_artery_to_a_vein"], "| through um", round([v for k, v in th.items() if k.startswith("length_um_weighted")][0]["mean"]), "| ring svp", round(m["basic"]["parafoveal_ring_0.5_to_1.4mm"]["beds"]["superficial"]["capillaries_by_calibre_mm_per_mm2"], 1), flush=True)
