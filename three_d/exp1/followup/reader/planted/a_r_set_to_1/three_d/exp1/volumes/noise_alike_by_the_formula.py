"""What the windows of a noise that is alike along depth give, by the formula alone: for a
rank correlation of neighbouring samples and a number of samples in a window, the rank
correlation at one to five samples apart in the middle of a zone, and how many values the
noise of one sample is then the largest of, as a multiple of K(s). No volume is made.

Usage: noise_alike_by_the_formula.py > noise_alike_by_the_formula.json
"""

from __future__ import annotations

import json


def rank_correlation(alpha: float) -> float:
    """Spearman's rho of two largest values that share the part ``alpha`` of their count."""
    return 3.0 * alpha / (4.0 - alpha)


def main() -> None:
    rows = []
    for corr in (0.5, 0.6, 0.67, 0.8):
        alpha = 4.0 * corr / (3.0 + corr)
        for window in range(2, 11):
            share = alpha / ((1.0 - alpha) * (window - 1))
            if share > 1.0:
                continue
            whole = 1.0 + share * (window - 1)
            apart = [
                round(rank_correlation(share * max(window - lag, 0) / whole), 3)
                for lag in range(1, 6)
            ]
            rows.append(
                {
                    "script": "volumes/noise_alike_by_the_formula.py",
                    "noise_corr": corr,
                    "samples_in_a_window": window,
                    "noise_corr_length_um": 12.5 * window,
                    "share_of_the_count_in_windows": round(share, 3),
                    "rank_correlation_at_1_to_5_samples_apart": apart,
                    "values_of_one_sample_as_a_multiple_of_K": round(whole, 2),
                }
            )
            break
    print(json.dumps(rows, indent=1))


if __name__ == "__main__":
    main()
