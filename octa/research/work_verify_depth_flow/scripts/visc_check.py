"""Pressure drop along one capillary segment for the measured speeds, by the in vivo viscosity law (Secomb & Pries 2013, Eqs 5-7)."""
import math


def c_exp(d: float) -> float:
    k = 1.0 / (1.0 + 1e-11 * d**12)
    return (0.8 + math.exp(-0.075 * d)) * (-1.0 + k) + k


def mu_vivo(d: float, hd: float) -> float:
    mu45 = 6.0 * math.exp(-0.085 * d) + 3.2 - 2.44 * math.exp(-0.06 * d**0.645)
    c = c_exp(d)
    f = (d / (d - 1.1)) ** 2
    return (1.0 + (mu45 - 1.0) * ((1 - hd) ** c - 1) / ((1 - 0.45) ** c - 1) * f) * f


def mu_vitro(d: float, hd: float) -> float:
    mu45 = 220.0 * math.exp(-1.3 * d) + 3.2 - 2.44 * math.exp(-0.06 * d**0.645)
    c = c_exp(d)
    return 1.0 + (mu45 - 1.0) * ((1 - hd) ** c - 1) / ((1 - 0.45) ** c - 1)


PLASMA = 1.0e-3  # Pa s ("about 1 cP", Secomb & Pries 2013)
print("D_um  HD   mu_rel_vivo mu_rel_vitro | dP over 230 um at bulk 1.0 mm/s (mmHg): vivo, vitro | over 447 um: vivo")
for d in (4.3, 4.6, 5.0, 5.8, 6.9, 7.6, 8.3):
    for hd in (0.25, 0.45):
        mv, mt = mu_vivo(d, hd), mu_vitro(d, hd)
        dp = lambda mu, length: 32 * mu * PLASMA * length * 1.0e-3 / (d * 1e-6) ** 2 / 133.322
        print(f"{d:4.1f} {hd:4.2f} {mv:10.2f} {mt:10.2f} | {dp(mv, 230e-6):7.1f} {dp(mt, 230e-6):7.1f} | {dp(mv, 447e-6):7.1f}")
# sanity values of the law
print("mu_rel_vivo(6, 0.45) =", round(mu_vivo(6, 0.45), 2), "; (10, 0.45) =", round(mu_vivo(10, 0.45), 2), "; (40, 0.45) =", round(mu_vivo(40, 0.45), 2))
