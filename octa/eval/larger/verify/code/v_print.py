"""Print the checker's third computation (third.json) as text."""
import json, sys
o = json.load(open(sys.argv[1]))
R = o["rules"]
f = lambda x: f"{x:+.4f}"
def st(s): return f"m {s['m']:+.4f}  s {s['s']:.4f}  h {s['h']:.4f}  [{s['lo']:+.4f}, {s['hi']:+.4f}]  n {s['n']}  per draw " + " ".join(f(x) for x in s['x'])
print("records", o["records"], "problems", len(o["problems"]))
print("\n== R6")
for n, v in R["R6"].items():
    print(f"  {n}: E {v['E']:+.5f}  per draw {' '.join(f(x) for x in v['per_draw'])}  -> {v['word']}")
print("\n== R1")
for n, v in R["R1"].items():
    print(f"  {n}: G {st(v['G'])}")
    print(f"      word before G2: {v['word_before_G2']};  G2 {v['G2']:+.5f} ({' '.join(f(x) for x in v['G2_per_draw'])}; h {v['G2_stats']['h']:.4f})  -> WORD: {v['word']}")
    print(f"      curves' gain, draws 0-2: {st(v['curves_gain_draws_0_2'])}")
    print(f"      project gain, draws 0-2: {st(v['project_gain_draws_0_2'])}")
    print(f"      P per draw   {' '.join(f'{x:.4f}' for x in v['P_per_draw'])}")
    print(f"      Scr per draw {' '.join(f'{x:.4f}' for x in v['Scr_per_draw'])}")
    print(f"      scratch      {' '.join(f'{x:.4f}' for x in v['scratch_per_draw'])}")
    print(f"      scratch_b    {' '.join(f'{x:.4f}' for x in v['scratch_b_per_draw'])}")
    print(f"      fastlong     {' '.join(f'{x:.4f}' for x in v['fastlong_per_draw'])}")
print("\n== R2")
v = R["R2"]
print(f"  DD {st(v['DD'])}")
print(f"  word before R6: {v['word_before_R6']}; E(w)-E(s) {v['E_wider_minus_E_small']:+.5f}; half of |m| {v['half_of_abs_m']:.5f}  -> WORD: {v['word']}")
print(f"  could tell {v['could_tell']:.4f}; a point or more excluded: {v['a_point_or_more_excluded']}")
print(f"  draws 0-2: {st(v['draws_0_2'])}")
print(f"  draws 3-5: {st(v['draws_3_5'])}")
for a, s in v["by_start"].items(): print(f"  start {a}: {st(s)}")
for a, s in v["by_initialisation"].items(): print(f"  init {a}: {st(s)}")
print(f"  slow: DD {st(v['slow']['DD'])}")
print(f"        G small {st(v['slow']['G_small'])}")
print(f"        G wider {st(v['slow']['G_wider'])}")
print("\n== R3")
for k, v in R["R3"].items():
    print(f"  {k}: {st(v['x'])}; by seed {f(v['by_seed'][0])} {f(v['by_seed'][1])}; excl0 {v['interval_excludes_zero']} -> {v['word']} (beside {v['beside']:.4f})")
print("\n== R4")
for k, v in R["R4"].items():
    if "across" in v:
        print(f"  {k}: m(set) " + " ".join(f"{a} {x:.4f}" for a, x in v["m_set"].items()))
        print(f"      w_P {f(v['w_P'])} w_C {f(v['w_C'])}; across " + " ".join(f"{a} {f(x)}" for a, x in v["across"].items()) + f"; D {v['D']:+.5f}; h_K {v['h_K']:.4f}; seed0 {f(v['D_seed0'])} seed1 {f(v['D_seed1'])}")
        print(f"      P-C per draw {' '.join(f(x) for x in v['P_minus_C']['x'])}; conditions {v['conditions']} -> {v['word']} (beside {v['beside']:.4f})")
    elif "y" in v:
        print(f"  {k}: {st(v['y'])}; inside {' '.join(f'{x:.4f}' for x in v['inside'])} -> {v['word']} (beside {v['beside']:.4f})")
    else:
        print(f"  {k}: {v['word']} (D fast {f(v['D_fast'])}, slow {f(v['D_slow'])})")
print("\n== R5")
for n in ("unet", "unet_w32"):
    v = o["R5"][n]
    print(f"  {n}: gap own {v['gap']['own']:+.4f}, train140 {v['gap']['train140']:+.4f} -> {v['word']}")
    print(f"      without one eye own {v['gap_without_one_eye_own'][0]:+.4f} to {v['gap_without_one_eye_own'][1]:+.4f}; train140 {v['gap_without_one_eye_train140'][0]:+.4f} to {v['gap_without_one_eye_train140'][1]:+.4f}")
    print("      own      " + " ".join(f"{a} {x:.4f}@{v['thresholds_own'][a]}" for a, x in v["scores_own"].items()))
    print("      train140 " + " ".join(f"{a} {x:.4f}@{v['thresholds_train140'][a]}" for a, x in v["scores_train140"].items()))
    print("      best103  " + " ".join(f"{a} {x:.4f}" for a, x in v["best_of_103"].items()))
v = o["R5"]["size"]
for w, s in v["stats"].items(): print(f"  size, {w}: {st(s)}")
print(f"  -> {v['word']}")
print("\n== MARKS (word; marks; word on the wider grid / at best thresholds differs?; LOO readings with another word)")
for k, v in o["marks"].items():
    flag = "" if not v["marks"] else "  <<< " + ", ".join(v["marks"])
    extra = ""
    if v["word_wide"] != v["word"]: extra += f" | wide: {v['word_wide']}"
    if v["word_best"] != v["word"]: extra += f" | best: {v['word_best']}"
    print(f"  {k}: {v['word']} | LOO other: {v['readings_without_one_eye_that_give_another_word']}{extra}{flag}")
print("\n== initialisations apart (scratch - scratch_b)")
for k, v in o["initialisations_apart"].items():
    print(f"  {k}: rms {v['rms']:.4f}; mean {v['mean']:+.4f}; per draw {' '.join(f(x) for x in v['per_draw'])}")
print("\n== seeds of a pre-training apart (s0 - s1)")
for k, v in o["seeds_apart"].items():
    print(f"  {k}: rms {v['rms']:.4f}; per draw {' '.join(f(x) for x in v['per_draw'])}")
