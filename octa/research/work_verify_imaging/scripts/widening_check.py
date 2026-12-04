"""Apparent width of a straight lumen after a Gaussian beam, for two signal laws and two read-out rules.

Checks whether a linear blur can give the widening that the report expects (about +5 um at every calibre,
floor near 11 um). Profile: beam-lumen overlap fraction o(x) for a top-hat lumen of width w and a Gaussian
beam of given FWHM. Signals: linear (s = o) and saturating (s = 1 - exp(-k * o)). Width read-outs:
distance between the extrema of ds/dx (the rule of Mo 2016) and width at half of the centre value.
Pure Python, no dependencies.
"""
import math

STEP = 0.02
XS = [-80.0 + STEP * i for i in range(int(160.0 / STEP) + 1)]


def overlap(x: float, width: float, fwhm: float) -> float:
    sigma = fwhm / 2.3548
    scale = sigma * math.sqrt(2)
    return 0.5 * (math.erf((x + width / 2) / scale) - math.erf((x - width / 2) / scale))


def derivative_width(signal: list[float]) -> float:
    grad = [(signal[i + 1] - signal[i - 1]) / (2 * STEP) for i in range(1, len(signal) - 1)]
    rising = max(range(len(grad)), key=grad.__getitem__)
    falling = min(range(len(grad)), key=grad.__getitem__)
    return XS[falling + 1] - XS[rising + 1]


def half_max_width(signal: list[float]) -> float:
    level = 0.5 * max(signal)
    above = [x for x, value in zip(XS, signal) if value >= level]
    return above[-1] - above[0]


def main() -> None:
    widths = [4, 6, 8, 12, 20, 30, 40, 60]
    for fwhm in (8.6, 15.0, 20.0):
        print(f"beam FWHM {fwhm} um; apparent minus true width (um) for lumen widths {widths}")
        for label, gain in (("linear", None), ("saturating k=3", 3.0), ("saturating k=10", 10.0)):
            row_d, row_h = [], []
            for width in widths:
                o = [overlap(x, width, fwhm) for x in XS]
                signal = o if gain is None else [1.0 - math.exp(-gain * value) for value in o]
                row_d.append(derivative_width(signal) - width)
                row_h.append(half_max_width(signal) - width)
            print(f"  {label:16s} derivative extrema: " + " ".join(f"{v:5.1f}" for v in row_d))
            print(f"  {label:16s} half maximum      : " + " ".join(f"{v:5.1f}" for v in row_h))


if __name__ == "__main__":
    main()
