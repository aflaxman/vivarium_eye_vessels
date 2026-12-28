from vivarium_eye_vessels.octa import motion, presets
p = presets.PRESETS["plex_3mm_matched"]
eyes = (11, 12, 2001, 6001)
def n(seeds): return [len(motion.plan(p, int(s), 0, 1.0, 0).events) for s in seeds]
S = {
    "k 0..47": range(48), "k 1..48": range(1, 49), "0..11 for every eye": [k for e in eyes for k in range(12)], "1..12 for every eye": [k for e in eyes for k in range(1, 13)],
    "10 e + k": [10 * e + k for e in eyes for k in range(12)], "100 e + k": [100 * e + k for e in eyes for k in range(12)], "1000 e + k": [1000 * e + k for e in eyes for k in range(12)],
    "e + k": [e + k for e in eyes for k in range(12)], "e + 1000 k": [e + 1000 * k for e in eyes for k in range(12)], "e + 10000 k": [e + 10000 * k for e in eyes for k in range(12)], "e + 100000 k": [e + 100000 * k for e in eyes for k in range(12)],
    "e * 100 + 1 + k": [100 * e + 1 + k for e in eyes for k in range(12)], "100 + k": [100 + k for e in eyes for k in range(12)], "1000 + k": [1000 + k for e in eyes for k in range(12)], "e*20+k": [20 * e + k for e in eyes for k in range(12)], "e*12+k": [12 * e + k for e in eyes for k in range(12)],
}
for name, seeds in S.items():
    c = n(seeds); print(f"{name:22s} {sum(c)}", [sum(c[i:i + 12]) for i in range(0, 48, 12)])
