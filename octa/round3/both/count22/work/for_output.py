import json
M = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/both/count22"
C = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/both/check_numbers"
r = json.load(open(M + "/records.json"))
eyes = []
for row in r["eyes"]:
    g, d = row["G_not_A"], row["D_not_A"]
    src = ("built by me now (count22/rec/take/e%d_f6.json, rec/build/A_e%d_f6.json)" % (row["eye"], row["eye"])) if row["built_by_me"] else (
        "taken from the outside checker's record, not built again (%s/rec/take/e%d_f6.json; left standing from %s/rec/build/A_e%d_f6.json)" % (C, row["eye"], C, row["eye"]))
    eyes.append({"eye": row["eye"], "source": src, "a_minus_g_total_mm": g["total_mm"], "a_minus_g_within_1mm": g["within_1mm_mm"], "a_minus_g_within_1_5mm": g["within_1_5mm_mm"],
                 "a_minus_g_nearest_mm": g["nearest_mm"], "a_minus_d_total_mm": d["total_mm"], "a_minus_d_within_1mm": d["within_1mm_mm"], "a_minus_d_within_1_5mm": d["within_1_5mm_mm"],
                 "a_minus_d_nearest_mm": d["nearest_mm"], "left_on_no_way_in_what_is_saved": row["left_on_no_way_in_what_is_saved_under_A_pieces"]})
print(json.dumps(eyes))
s = r["summary"]
print(json.dumps({k: s[k] for k in ("eyes_counted", "eyes_missing", "kept_for_the_recount", "my_builds_in_the_table", "sentence_for_users", "sentence_in_short")}, indent=1))
for name in ("G_not_A", "D_not_A"):
    b = s[name]
    print(name, {k: (v if not isinstance(v, dict) else {kk: round(vv, 4) if isinstance(vv, float) else vv for kk, vv in v.items()}) for k, v in b.items()})
print("either", s["either"])
print("left", s["left_on_no_way_in_what_is_saved_under_A"])
print("notes", r["notes"])
print("held", {k: (v["the_same_bytes"], v["the_same_numbers"]) for k, v in r["my_build_beside_the_checker's_record"].items()})
