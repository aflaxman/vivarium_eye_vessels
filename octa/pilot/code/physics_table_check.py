"""Experiment: can the response table of the thin-volume prototype's labels be made on a smaller field?

    py.sh physics_table_check.py SEED [SEED ...]

labels.response renders 15 straight vessels (five fields of three) on the full 3 mm pattern for every
preset, and the sampler changes the preset in nine acquisitions of ten. The vessels are straight and
0.86 mm apart; a field of 100 x 100 A-scans at the same pitch (0.987 mm) holds them 0.28 mm apart with
the same sampling, so it should give the same table at a ninth of the cost. This script makes both for
the acquisitions of the given eyes (physics_tables.full_table and small_table; both are stored) and
prints the largest differences.
"""

from __future__ import annotations

import sys
import time

import numpy as np

import common as c

sys.path.insert(0, str(c.PROTO / "physics"))
import physics_tables as pt  # noqa: E402


def main() -> None:
    worst_width, worst_peak = 0.0, 0.0
    for seed in [int(s) for s in sys.argv[1:]]:
        for a in range(c.ACQUISITIONS):
            preset, _ = pt.sampled(c.acquisition_seed(seed, a))
            start, cpu = time.time(), c.cpu_s()
            full = pt.full_table(preset)
            t_full, cpu_full = time.time() - start, c.cpu_s() - cpu
            start, cpu = time.time(), c.cpu_s()
            small = pt.small_table(preset)
            t_small, cpu_small = time.time() - start, c.cpu_s() - cpu
            same_rows = full["lumen_um"] == small["lumen_um"]
            width = np.abs(np.array(full["width_um"]) - np.array(small["width_um"])) if same_rows else np.array([np.nan])
            peak = np.abs(np.array(full["peak"]) - np.array(small["peak"])) if same_rows else np.array([np.nan])
            worst_width, worst_peak = max(worst_width, float(width.max())), max(worst_peak, float(peak.max()))
            c.say(c.sample_id(seed, a), f"beam {preset.beam_fwhm_um:.2f} smoothing {preset.export_smooth_px:.2f} gamma {preset.display_gamma:.2f}: same lumens {same_rows};",
                  f"largest difference in width {width.max():.3f} um (at lumen {full['lumen_um'][int(np.argmax(width))] if same_rows else '-'}), in peak {peak.max():.4f};",
                  f"3 mm field {t_full:.0f} s wall {cpu_full:.0f} s cpu (0 if it was stored), small field {t_small:.0f} s wall {cpu_small:.0f} s cpu; peak {c.peak_mb():.0f} MB")
            c.say("    width 3 mm  ", np.round(full["width_um"], 2).tolist())
            c.say("    width small ", np.round(small["width_um"], 2).tolist())
            c.say("    peak 3 mm   ", np.round(full["peak"], 3).tolist())
            c.say("    peak small  ", np.round(small["peak"], 3).tolist())
    c.say(f"largest difference over all: width {worst_width:.3f} um, peak {worst_peak:.4f}")


if __name__ == "__main__":
    main()
