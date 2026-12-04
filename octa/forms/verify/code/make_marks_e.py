"""The marks of the answer that depend on the network renderings, written from out/net__DEVICE.json so that no
number is copied by hand.    python make_marks_e.py   -> out/marks_more.json (merged with what is there)
"""
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "out"
d = {dev: json.loads((OUT / f"net__{dev}.json").read_text()) for dev in ("triton_3mm", "angiovue_3mm")}
PROP = ("W-D17 pub", "W-I1 pub", "W-D17 fit", "W-I1 fit")


def sd(dev: str, stat: str, form: str) -> float:
    return d[dev]["stats"][stat][form]["in_sd"]


def mean(dev: str, stat: str, form: str) -> float:
    return d[dev]["stats"][stat][form]["mean"]


def span(dev: str, stat: str, forms=PROP, what=sd, fmt="{:+.1f}") -> str:
    values = [what(dev, stat, f) for f in forms]
    return f"{fmt.format(min(values))} to {fmt.format(max(values))}"


def between(dev: str, stat: str, forms=PROP, what=sd, fmt="{:+.1f}") -> str:
    values = [what(dev, stat, f) for f in forms]
    return f"between {fmt.format(min(values))} and {fmt.format(max(values))}"


T, A = "triton_3mm", "angiovue_3mm"
eyes = ", ".join(d[T]["eyes"])
table = (OUT / "net_table.md").read_text()
marks = {}
marks["E_BRIEF"] = (
    f"Round 3's eyes {d[T]['eyes'][0]} to {d[T]['eyes'][-1]}\n"
    "   under version 1's `all`, version 2's `vl` and the proposal, at equal length of line,\n"
    f"   in SDs between real pictures. Triton: the judge's beading {sd(T, 'ridge_beading_cv', 'vl'):+.1f} under `vl`, {span(T, 'ridge_beading_cv')} under the proposal ({sd(T, 'ridge_beading_cv', 'all'):+.1f} under `all`);\n"
    f"   the beading along strands {sd(T, 'bead_cv', 'vl'):+.1f}, {span(T, 'bead_cv')} ({sd(T, 'bead_cv', 'all'):+.1f}); the closed share {mean(T, 'closed_share', 'vl'):.2f}, {span(T, 'closed_share', what=mean, fmt='{:.2f}')} ({mean(T, 'closed_share', 'all'):.2f}) for a real {d[T]['stats']['closed_share']['real_mean']:.2f}.\n"
    f"   AngioVue: the judge's beading {sd(A, 'ridge_beading_cv', 'vl'):+.1f}, {span(A, 'ridge_beading_cv')} ({sd(A, 'ridge_beading_cv', 'all'):+.1f}); the closed share {mean(A, 'closed_share', 'vl'):.2f}, {span(A, 'closed_share', what=mean, fmt='{:.2f}')} ({mean(A, 'closed_share', 'all'):.2f}) for a real {d[A]['stats']['closed_share']['real_mean']:.2f}.\n"
    "   The proposal's network pictures are where version 1's were, or less beaded. Better than under `vl`: the free\n"
    "   ends on the Triton, nothing else. The renderer update's own test of the form with D17 (\"v\") on round 1's\n"
    "   networks had given the same. Part of the distance between the CV fitted on real layouts and the one fitted\n"
    "   on networks may be bias of the real-layout fit (points 4 and 5), part what a network lacks of the beading\n"
    "   that a real layout has without any speckle."
)
marks["E_FULL"] = (
    f"Round 3's refined networks (`octa/round3/combined/networks`, eyes {eyes}, 3 mm about the fovea) through the\n"
    "colleagues' tool (`forms.network_scene`, `forms.acquire`; their test holds it equal, pixel for pixel, to version 1's\n"
    "`all` and version 2's `vl`), one seed: `all` with version 1's display; `vl`; and the proposal with D17 and with I1, at the\n"
    "published constant (the entry of 8.2: AngioVue CV 0.52 / 0.50 with 0.32, P 1; Triton 0.30 / 0.28 with 0.50, P 3) and at the\n"
    "fitted constant (0.23 / 0.19; 0.59 / 0.48), with `vl`'s display. Measured with the project's measures (`stats.measure` of the\n"
    "tool: the judge's and the continuity measures, the latter at the cut that leaves 15 mm/mm2 of line) against the\n"
    "fit's rows of the real pictures (`out/net__triton_3mm.md`, `out/net__angiovue_3mm.md`).\n\n"
    + table
    + "\n"
    f"- **What moves from `vl` to the proposal, and is spoiled.** The judge's beading: on the Triton from {sd(T, 'ridge_beading_cv', 'vl'):+.1f} SD\n"
    f"  to {between(T, 'ridge_beading_cv')}, on the AngioVue from {sd(A, 'ridge_beading_cv', 'vl'):+.1f} to {between(A, 'ridge_beading_cv')}. The beading along\n"
    f"  strands: from {sd(T, 'bead_cv', 'vl'):+.1f} to {between(T, 'bead_cv')}, and from {sd(A, 'bead_cv', 'vl'):+.1f} to {between(A, 'bead_cv')}. My beading on the\n"
    f"  same pictures: from {d[T]['stats']['my_beading']['vl']:.3f} to {min(d[T]['stats']['my_beading'][f] for f in PROP):.3f} - {max(d[T]['stats']['my_beading'][f] for f in PROP):.3f}, and from {d[A]['stats']['my_beading']['vl']:.3f} to {min(d[A]['stats']['my_beading'][f] for f in PROP):.3f} - {max(d[A]['stats']['my_beading'][f] for f in PROP):.3f}. The closure of the bed at equal\n"
    f"  length: closed share from {mean(T, 'closed_share', 'vl'):.2f} to {between(T, 'closed_share', what=mean, fmt='{:.2f}')} (real {d[T]['stats']['closed_share']['real_mean']:.2f}), and from {mean(A, 'closed_share', 'vl'):.2f} to\n"
    f"  {between(A, 'closed_share', what=mean, fmt='{:.2f}')} (real {d[A]['stats']['closed_share']['real_mean']:.2f}); the depth of gaps from {sd(T, 'gap_depth', 'vl'):+.1f} SD to {between(T, 'gap_depth')}, and from {sd(A, 'gap_depth', 'vl'):+.1f}\n"
    f"  to {between(A, 'gap_depth')}; on the AngioVue the share of the largest piece from {sd(A, 'largest_piece', 'vl'):+.1f} SD to {between(A, 'largest_piece')}.\n"
    "  These are the statistics the form `vl` was built for (open beds, beaded capillaries).\n"
    f"- **Against version 1's `all`** the proposal is less beaded (judge's {sd(T, 'ridge_beading_cv', 'all'):+.1f} and {sd(A, 'ridge_beading_cv', 'all'):+.1f} under `all`) and about as closed ({mean(T, 'closed_share', 'all'):.2f} and\n"
    f"  {mean(A, 'closed_share', 'all'):.2f} under `all`).\n"
    f"- **What gets better against `vl`**: the free ends on the Triton ({sd(T, 'ends_per_mm', 'vl'):+.1f} to {between(T, 'ends_per_mm')} SD). On the AngioVue\n"
    f"  nothing by as much as 1 SD (ridges over V {sd(A, 'ridge_over_V', 'vl'):+.1f} to {between(A, 'ridge_over_V')}; free ends {sd(A, 'ends_per_mm', 'vl'):+.1f} to {between(A, 'ends_per_mm')}), and the width of\n"
    f"  ridges gets worse at the published constant ({sd(A, 'ridge_fwhm_um', 'vl'):+.1f} to {between(A, 'ridge_fwhm_um', PROP[:2])}) and stays right at the fitted one ({span(A, 'ridge_fwhm_um', PROP[2:])}).\n"
    f"  The grain of wide vessels stays within {max(abs(sd(dev, 'wide_grain_cv', f)) for dev in (T, A) for f in PROP + ('all', 'vl')):.1f} SD under every form.\n"
    f"- **The floor.** With `vl`'s display (a scale that grows, `scale_per_um`) the floor of these network pictures is\n"
    f"  {span(T, 'floor_level', ('vl',) + PROP)} SD too high on the Triton and {span(A, 'floor_level', ('vl',) + PROP)} on the AngioVue, where version 1's display has {sd(T, 'floor_level', 'all'):+.1f} and {sd(A, 'floor_level', 'all'):+.1f}:\n"
    "  on networks that hold thin vessels between the lines the growth is counted twice.\n"
    "- **The renderer update had run the same test on other networks** (round 1 \"units\"; `octa/round2/judging/render/update.md`,\n"
    "  section 2.5): its form \"v\" (D17, the law of I2, CV 0.30, the published constant: my \"W-D17, published B\" on the\n"
    "  Triton) gave a judge's beading of 0.126 for `vl`'s 0.153 and a real 0.159, and a closed share of 0.324 for 0.265 and a\n"
    "  real 0.157. Two sets of networks, one answer.\n"
    "- **Reading** (a hypothesis as to the cause, a finding as to the fact): on a real layout most of the beading is\n"
    "  the layout's own (stage 1: with the speckle off the judge's beading keeps 58 % on regions and 85 % on Triton\n"
    "  scans), so a fit on real layouts needs little speckle; a network has less of that, and the form fitted on\n"
    "  networks had put it into the CV. Whichever is right about the instrument, the proposal's CV with today's\n"
    f"  networks gives pre-training pictures whose capillaries are smoother than real ones by {abs(max(sd(dev, 'ridge_beading_cv', f) for dev in (T, A) for f in PROP)):.1f} to {abs(min(sd(dev, 'ridge_beading_cv', f) for dev in (T, A) for f in PROP)):.1f} SD of\n"
    f"  the real spread and whose beds are more closed by {min(sd(dev, 'closed_share', f) for dev in (T, A) for f in PROP):.1f} to {max(sd(dev, 'closed_share', f) for dev in (T, A) for f in PROP):.1f} SD, which is the fault that the\n"
    "  continuity experiment set out to mend. And part of the distance between the two CVs may be bias of the\n"
    "  real-layout fit: on planted truths the variant returned the Triton's CV 0.04 and 0.10 low, and a tracer's\n"
    "  layout reads it 0.04 to 0.1 low (3.2, 3.3); the Triton's 0.30 with those is 0.30 to about 0.45, which holds\n"
    "  the 0.41 that was fitted on networks."
)
marks["E_SIX"] = (
    f"lose {abs(min(sd(T, 'ridge_beading_cv', f) for f in PROP) - sd(T, 'ridge_beading_cv', 'vl')):.1f} SD of the judge's beading against `vl` on the Triton and "
    f"{abs(min(sd(A, 'ridge_beading_cv', f) for f in PROP) - sd(A, 'ridge_beading_cv', 'vl')):.1f} on the AngioVue (at most), and the beds close again "
    f"(closed share {span(T, 'closed_share', what=mean, fmt='{:.2f}')} and {span(A, 'closed_share', what=mean, fmt='{:.2f}')} for a real {d[T]['stats']['closed_share']['real_mean']:.2f} and {d[A]['stats']['closed_share']['real_mean']:.2f})."
)
marks["E_LIMIT"] = f"{len(d[T]['eyes'])} eyes on the Triton and {len(d[A]['eyes'])} on the AngioVue,"
marks["FLOOR"] = f"{span(T, 'floor_level', ('vl',) + PROP)} (Triton) and {span(A, 'floor_level', ('vl',) + PROP)} (AngioVue)"
marks["FLOOR1"] = f"{sd(T, 'floor_level', 'all'):+.1f} and {sd(A, 'floor_level', 'all'):+.1f}"
path = OUT / "marks_more.json"
old = json.loads(path.read_text()) if path.exists() else {}
old.update(marks)
path.write_text(json.dumps(old, indent=1) + "\n")
print(marks["E_BRIEF"])
print(marks["E_SIX"])
print(marks["FLOOR"], "|", marks["FLOOR1"])
