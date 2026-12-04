"""How often does a rule give a word when size (or kind) makes no difference at all? NumPy only."""
import numpy as np
rng = np.random.default_rng(20261204)
N = 400_000
print("Q1, the change of the gain with size, no true change; SD of the paired difference per draw of the labelled images as given")
for sd in (0.0045, 0.0063, 0.0089, 0.0110, 0.0156, 0.0017):
    x3 = rng.normal(0, sd, (N, 3)); m3 = x3.mean(1); se3 = x3.std(1, ddof=1) / np.sqrt(3)
    b = (np.abs(np.sign(x3).sum(1)) == 3) & (np.abs(m3) >= 0.010) & (np.abs(m3) > 2 * se3)  # design B, 5.2: one sign in three draws, a point, 2 standard errors
    b_nofloor = (np.abs(np.sign(x3).sum(1)) == 3) & (np.abs(m3) > 2 * se3)
    x6 = rng.normal(0, sd, (N, 6)); m6 = x6.mean(1); se6 = x6.std(1, ddof=1) / np.sqrt(6)
    a = (np.abs(m6) > 2.571 * se6) & (np.abs(m6) >= 0.010)  # design A, R2: interval over six draws excludes zero, a point
    t3 = (np.abs(m3) > 4.303 * se3) & (np.abs(m3) >= 0.010)
    print(f"  SD {sd:.4f}: B's rule on three draws {b.mean():.3f} (without the floor {b_nofloor.mean():.3f}); a 95 % interval on three draws with the floor {t3.mean():.4f}; A's rule on six draws {a.mean():.4f}")
print("power: a true change of 0.010, 0.015, 0.020; SD 0.0063 and 0.0089")
for sd in (0.0063, 0.0089):
    for eff in (0.010, 0.015, 0.020):
        x6 = rng.normal(eff, sd, (N, 6)); m6 = x6.mean(1); se6 = x6.std(1, ddof=1) / np.sqrt(6)
        a = (m6 > 2.571 * se6) & (m6 >= 0.010)
        x3 = rng.normal(eff, sd, (N, 3)); m3 = x3.mean(1); se3 = x3.std(1, ddof=1) / np.sqrt(3)
        t3 = (m3 > 4.303 * se3) & (m3 >= 0.010)
        b = (np.sign(x3).sum(1) == 3) & (m3 >= 0.010) & (m3 > 2 * se3)
        print(f"  SD {sd:.4f}, true change {eff:.3f}: six draws, 95 % interval and floor {a.mean():.2f}; three draws, 95 % interval and floor {t3.mean():.2f}; three draws, B's rule {b.mean():.2f}")
print("Q2, four sets that are four draws of ONE thing (two called project, two called curves): every across difference of one sign and larger than both within differences")
z = rng.normal(0, 1, (N, 4)); p, c = z[:, :2], z[:, 2:]
across = np.stack([p[:, i] - c[:, j] for i in range(2) for j in range(2)], 1)
within = np.maximum(np.abs(p[:, 0] - p[:, 1]), np.abs(c[:, 0] - c[:, 1]))
ok = (np.abs(np.sign(across).sum(1)) == 4) & (np.abs(across).min(1) > within)
print(f"  {ok.mean():.4f} (design B says 0.091)")
for sd in (0.002, 0.004, 0.006):
    D = across.mean(1) * sd
    print(f"  with a scatter between sets of {sd} and the floor of 0.010 on the mean difference: {(ok & (np.abs(D) >= 0.010)).mean():.5f}")
