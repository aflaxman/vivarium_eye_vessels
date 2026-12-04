"""Apparent widening when the signal follows the overlap law fitted by Su 2016 (their Eq. 5).

s(o) = o / (B * (1 - o) + o), o = fraction of a Gaussian beam that lies on the lumen, B = 0.32 / 0.47 / 0.63
(their Table 2). Read-outs as in widening_check.py. Pure Python.
"""
import math

from widening_check import XS, derivative_width, half_max_width, overlap


def main() -> None:
    widths = [4, 6, 8, 12, 20, 30, 40, 60]
    for fwhm in (8.6, 15.0):
        print(f"beam FWHM {fwhm} um; apparent minus true width (um) for lumen widths {widths}")
        for b in (1.0, 0.63, 0.47, 0.32, 0.1):
            row_d, row_h, centre = [], [], []
            for width in widths:
                o = [overlap(x, width, fwhm) for x in XS]
                signal = [value / (b * (1.0 - value) + value) if value > 0 else 0.0 for value in o]
                row_d.append(derivative_width(signal) - width)
                row_h.append(half_max_width(signal) - width)
                centre.append(max(signal))
            print(f"  B={b:4.2f} derivative extrema: " + " ".join(f"{v:5.1f}" for v in row_d))
            print(f"  B={b:4.2f} half maximum      : " + " ".join(f"{v:5.1f}" for v in row_h))
            print(f"  B={b:4.2f} centre value      : " + " ".join(f"{v:5.2f}" for v in centre))


if __name__ == "__main__":
    main()
