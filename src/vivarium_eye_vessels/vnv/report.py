"""Evaluation of a model in one call: anatomy scorecard and image statistics over seeds.

    vnv_report                                   # the default model, eight seeds
    vnv_report MODEL_SPEC --seeds 101,102,103,104,105,106,107,108 --output-dir out/run
    vnv_report --seeds thirty --output-dir out/thirty      # the thirty of the documents
    vnv_report --network eye_a.parquet --network eye_b.parquet --output-dir out/eyes

or, from Python::

    from vivarium_eye_vessels.vnv import report

    evaluation = report.evaluate("out/run")              # grows the default model
    evaluation = report.evaluate("out/eyes", networks={"a": nodes_a, "b": nodes_b})
    evaluation.anatomy_summary, evaluation.structure_summary

Every network is grown from a model specification (or taken as a node table), read by
the anatomy scorecard (:mod:`~vivarium_eye_vessels.vnv.anatomy`), drawn through the
observation model in the frame of a different real photograph and measured as an image
(:mod:`~vivarium_eye_vessels.vnv.structure`). The directory that is written holds:

- ``summary.md``: what was evaluated, how the eyes that were drawn compare with the
  eyes of the model in their caliber trait, and what stands out;
- ``anatomy_summary.csv``: per quantity, the mean over the networks and its standard
  error against target and tolerance, with the source of the target;
- ``structure_summary.csv``: per statistic, the mean over the networks and its standard
  error against the mean, standard deviation and range of the 15 real eyes;
- ``anatomy_per_network.csv`` and ``structure_per_network.csv``: the values behind them;
- ``report.json``: the model, the seeds, the frames, the image scale and the counts;
- ``contact_sheet.png`` and ``renders/``: the drawings that were measured, the sheet with
  the expert mask of the same photograph under each when the HRF masks are cached;
- ``networks/``: the node tables, for the blind panel or another look.

**What these numbers can and cannot establish.** They are diagnostics. A quantity far
from its target, or a statistic outside the range of real eyes, names a defect to look
at. The reverse does not hold: an earlier objective of 33 image statistics placed a
model inside the distribution of real eyes that a blind panel rated 1.8 out of 10
against 9.3-9.5 for real masks. Whether simulated eyes pass for real ones is decided by
the blind panel (:mod:`~vivarium_eye_vessels.vnv.panel`), not here. There is no
composite score, and no number in the report is meant to be optimised: a model tuned
until its table is clean has been fitted to the table.

Standard deviations use ddof = 1 throughout; the standard error of a mean over n
networks is the standard deviation over the square root of n. The default is eight
seeds: the mean of fewer does not separate a defect of the model from the luck of a
seed. Eight eyes are still a draw: the default seeds happen to differ in caliber
1.5 times as much as eyes of the model do, so their drawings differ more in their
amount of vessel, and the summary says how wide the draw of an evaluation is.
``THIRTY_SEEDS`` are the seeds of the larger evaluation in ``docs/validation.md``.
"""

from __future__ import annotations

import json
import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path

import click
import numpy as np
import pandas as pd

from vivarium_eye_vessels.retina import network as vessel_network
from vivarium_eye_vessels.retina import plexus
from vivarium_eye_vessels.vnv import (
    anatomy,
    contact_sheet,
    observation,
    reference_data,
    simulation,
    structure,
)

DEFAULT_SEEDS = (101, 102, 103, 104, 105, 106, 107, 108)
# The thirty seeds of the larger evaluation in docs/validation.md, in the order in which
# they were evaluated (the order gives every eye its frame and its labeller); the eight
# defaults are among them. `vnv_report --seeds thirty` evaluates them.
THIRTY_SEEDS = (
    *(15, 123456, 11, 202, 909, 4242),
    *DEFAULT_SEEDS,
    *(0, 41, 42, 97, 2718, 4096, 31415, 65536, 271828, 999983, 20261128),
    *(2147483647, 4294967295, 500, 777, 8675309),
)
NAMED_SEEDS = {"thirty": THIRTY_SEEDS}
MIN_NETWORKS = 8  # fewer are evaluated, and the summary says so
# Networks take the 15 photographs in steps of seven, which mixes right and left eyes
# and the two kinds of labeller among the first few.
FRAME_STRIDE = 7
SHEET_COLUMNS = 4

CAVEAT = (
    "These numbers are diagnostics. A quantity far from its target, or a statistic "
    "outside the range of real eyes, names a defect to look at. The reverse does not "
    "hold: a model can pass every check here and not look like a retina, as an earlier "
    "objective of 33 image statistics showed. Whether simulated eyes pass for real ones "
    "is decided by the blind panel (`vnv_blind_panel`), which is the arbiter of realism. "
    "There is no composite score, and no number in this report is to be optimised."
)


@dataclass(frozen=True)
class Evaluation:
    """What one evaluation measured.

    ``anatomy`` and ``structure`` have one row per network and one column per quantity
    or statistic; the two summaries have one row per quantity or statistic (see
    :func:`summarise_anatomy` and :func:`summarise_structure`). ``frames`` says in
    which photograph's frame each network was drawn, and ``images`` holds the drawings.
    """

    model: str
    networks: dict[str, pd.DataFrame]
    frames: dict[str, str]
    images: dict[str, structure.VesselImage]
    anatomy: pd.DataFrame
    structure: pd.DataFrame
    anatomy_summary: pd.DataFrame
    structure_summary: pd.DataFrame

    def counts(self) -> dict[str, float | int | list[int]]:
        """The counts the summary opens with: how many quantities miss their target by
        more than one and by more than two tolerances; how many statistics have a mean
        outside the range of real eyes; how many statistics each network, and each real
        eye held out of the reference, has outside that range."""
        deviation = self.anatomy_summary["deviation"].abs()
        per_network = [
            int((~structure.z_table(row.to_dict())["in_real_range"]).sum())
            for _, row in self.structure.iterrows()
        ]
        held_out = held_out_counts()
        return {
            "networks": len(self.networks),
            "anatomy_quantities": int(self.anatomy_summary["mean"].notna().sum()),
            "anatomy_beyond_one_tolerance": int((deviation > 1.0).sum()),
            "anatomy_beyond_two_tolerances": int((deviation > 2.0).sum()),
            "statistics": int(self.structure_summary["mean"].notna().sum()),
            "statistics_with_mean_outside_real_range": int(
                (~self.structure_summary["in_real_range"]).sum()
            ),
            "statistics_outside_per_network": per_network,
            "statistics_outside_per_real_eye_held_out": held_out,
        }


# ----------------------------------------------------------------------------
# networks and frames
# ----------------------------------------------------------------------------
def grow(
    spec_path: str | Path = simulation.DEFAULT_SPEC, seeds: Sequence[int] = DEFAULT_SEEDS
) -> dict[str, pd.DataFrame]:
    """One eye per seed, grown to completion with a model specification: node tables
    by name ("seed101")."""
    return {f"seed{int(seed)}": simulation.grow_eye(spec_path, int(seed)) for seed in seeds}


def frames_for(count: int) -> list[str]:
    """A different photograph for each of ``count`` networks, as far as the 15 go."""
    names = observation.frames()
    return [names[(FRAME_STRIDE * k) % len(names)] for k in range(count)]


def held_out_counts() -> list[int]:
    """For every real eye: the number of its statistics outside the range of the other
    14. A simulated eye cannot be expected to do better than this."""
    real = structure.reference()
    return [
        int(
            (
                ~structure.z_table(real.values.loc[frame].to_dict(), real.without(frame))[
                    "in_real_range"
                ]
            ).sum()
        )
        for frame in real.frames
    ]


def caliber_draw(networks: Mapping[str, pd.DataFrame]) -> dict[str, float] | None:
    """How wide a draw of the caliber trait a set of networks is.

    The trait of an eye is a factor on every lumen diameter
    (``attrs["anat"]["eye"]["caliber"]``). Returned are the smallest and the largest
    factor, the standard deviation of their logarithms (``sd_log``), that of the eyes
    of the model (``model_sd_log``: ``eye_caliber_sd`` of the parameters the networks
    were grown with, times the standard deviation of a normal variate cut off at
    ``plexus.VARIATION_LIMIT``) and the ratio of the two. None for fewer than two
    networks, and for networks that do not carry their trait or their parameters.
    """
    factors, spreads = [], set()
    for nodes in networks.values():
        eye = (nodes.attrs.get("anat") or {}).get("eye") or {}
        grown = (nodes.attrs.get("metadata") or {}).get("plexus_parameters") or {}
        if "caliber" not in eye or "eye_caliber_sd" not in grown:
            return None
        factors.append(float(eye["caliber"]))
        spreads.add(float(grown["eye_caliber_sd"]))
    if len(factors) < 2 or len(spreads) != 1:
        return None
    limit = plexus.VARIATION_LIMIT
    tail = 0.5 * math.erfc(limit / math.sqrt(2.0))
    density = math.exp(-0.5 * limit**2) / math.sqrt(2.0 * math.pi)
    cut_off_sd = math.sqrt(1.0 - 2.0 * limit * density - 2.0 * tail + 2.0 * limit**2 * tail)
    model = spreads.pop() * cut_off_sd
    drawn = float(np.std(np.log(factors), ddof=1))
    return {
        "smallest": min(factors),
        "largest": max(factors),
        "sd_log": drawn,
        "model_sd_log": model,
        "ratio": drawn / model if model > 0 else float("nan"),
    }


# ----------------------------------------------------------------------------
# measuring
# ----------------------------------------------------------------------------
def _mean_and_error(values: pd.Series) -> tuple[float, float, int]:
    """Mean, standard error (ddof = 1) and count of the values that were measured."""
    measured = values.dropna().to_numpy(dtype=float)
    measured = measured[np.isfinite(measured)]
    count = len(measured)
    if count == 0:
        return float("nan"), float("nan"), 0
    error = float(measured.std(ddof=1) / np.sqrt(count)) if count > 1 else float("nan")
    return float(measured.mean()), error, count


def summarise_anatomy(per_network: pd.DataFrame) -> pd.DataFrame:
    """Per quantity of the scorecard: ``mean`` over the networks, its standard error
    ``se`` and the number ``n`` of networks it was measured in, against ``target`` and
    ``tolerance``; ``deviation`` is mean minus target in tolerances and
    ``networks_beyond_two_tolerances`` counts single networks that far off. ``unit``,
    ``kind`` and ``source`` are those of the target.

    A quantity whose every value is infinite (a junction exponent where no daughter is
    narrower than its parent) has no mean; its ``n`` is zero.
    """
    rows = []
    for name, target in anatomy.targets().items():
        values = per_network[name] if name in per_network else pd.Series(dtype=float)
        mean, error, count = _mean_and_error(values)
        off = (values - target.value).abs() > 2.0 * target.tolerance
        rows.append(
            {
                "quantity": name,
                "mean": mean,
                "se": error,
                "n": count,
                "target": target.value,
                "tolerance": target.tolerance,
                "deviation": (mean - target.value) / target.tolerance,
                "networks_beyond_two_tolerances": int(off.sum()),
                "unit": target.unit,
                "kind": target.kind,
                "source": target.source,
            }
        )
    return pd.DataFrame(rows).set_index("quantity")


def summarise_structure(per_network: pd.DataFrame) -> pd.DataFrame:
    """Per image statistic: ``mean`` over the networks, its standard error ``se`` and
    the number ``n`` of networks it was measured in, against the real eyes
    (``real_mean``, ``real_sd``, ``real_min``, ``real_max``); ``z`` is the deviation of
    the mean from the real mean in real standard deviations, ``in_real_range`` says
    whether the mean lies within the range of the real eyes and ``networks_outside``
    counts the single networks that do not."""
    real = structure.reference().summary()
    rows = []
    for name, statistic in structure.STATISTICS.items():
        values = per_network[name] if name in per_network else pd.Series(dtype=float)
        mean, error, count = _mean_and_error(values)
        low, high = float(real.loc[name, "min"]), float(real.loc[name, "max"])
        rows.append(
            {
                "statistic": name,
                "group": statistic.group,
                "mean": mean,
                "se": error,
                "n": count,
                "real_mean": float(real.loc[name, "mean"]),
                "real_sd": float(real.loc[name, "sd"]),
                "real_min": low,
                "real_max": high,
                "z": (mean - float(real.loc[name, "mean"])) / float(real.loc[name, "sd"]),
                "in_real_range": structure.beyond_range(mean, low, high) == 0.0,
                "networks_outside": sum(
                    structure.beyond_range(float(value), low, high) != 0.0 for value in values
                ),
                "unit": statistic.unit,
            }
        )
    return pd.DataFrame(rows).set_index("statistic")


def measure(
    networks: Mapping[str, pd.DataFrame],
    frames: Sequence[str] | None = None,
    model: str = "node tables",
) -> Evaluation:
    """Scorecard and image statistics of node tables, without writing anything.

    Network number k is drawn in frame number k of ``frames`` (default:
    :func:`frames_for`; fewer frames than networks are taken in turn) with labeller
    seed k, so an evaluation of the same networks is the same every time.
    """
    networks = dict(networks)
    if not networks:
        raise ValueError("There is no network to evaluate.")
    chosen = list(frames) if frames else frames_for(len(networks))
    for frame in chosen:
        observation.frame_info(frame)  # an unknown frame is refused before any work
    drawn_in, images, cards, statistics = {}, {}, {}, {}
    for k, (name, nodes) in enumerate(networks.items()):
        frame = chosen[k % len(chosen)]
        image = structure.rendered_image(nodes, frame=frame, seed=k)
        drawn_in[name], images[name] = frame, image
        cards[name] = anatomy.anatomy_card(nodes)
        statistics[name] = structure.image_statistics(image)
    per_card = pd.DataFrame.from_dict(cards, orient="index").rename_axis("network")
    per_image = pd.DataFrame.from_dict(statistics, orient="index").rename_axis("network")
    return Evaluation(
        model=model,
        networks=networks,
        frames=drawn_in,
        images=images,
        anatomy=per_card,
        structure=per_image[list(structure.STATISTICS)],
        anatomy_summary=summarise_anatomy(per_card),
        structure_summary=summarise_structure(per_image),
    )


# ----------------------------------------------------------------------------
# writing
# ----------------------------------------------------------------------------
def _number(value: float, error: float | None = None) -> str:
    if not np.isfinite(value):
        return "not measured"
    text = f"{value:.4g}"
    return text if error is None or not np.isfinite(error) else f"{text} +/- {error:.2g}"


def summary_markdown(evaluation: Evaluation) -> str:
    """The summary of an evaluation: what the numbers are, what was evaluated, and what
    stands out in the scorecard and in the image statistics."""
    counts = evaluation.counts()
    per_network = counts["statistics_outside_per_network"]
    held_out = counts["statistics_outside_per_real_eye_held_out"]
    lines = [
        f"# Evaluation of {evaluation.model}",
        "",
        CAVEAT,
        "",
        "## What was evaluated",
        "",
        f"- {counts['networks']} networks: "
        + ", ".join(
            f"{name} (drawn as {frame})" for name, frame in evaluation.frames.items()
        ),
        f"- image scale: {observation.UM_PER_NATIVE_PX} um per pixel of a photograph "
        f"(uncertain by {observation.SCALE_RELATIVE_UNCERTAINTY:.0%}); lengths that "
        "anatomy fixes are in disc-fovea distances (DFD)",
        f"- package version: {vessel_network.package_version()}",
    ]
    draw = caliber_draw(evaluation.networks)
    if draw is not None:
        lines.append(
            f"- caliber trait of these eyes: factors of {draw['smallest']:.3f} to "
            f"{draw['largest']:.3f} on every lumen diameter. The standard deviation of "
            f"their logarithms is {draw['sd_log']:.3f}, {draw['ratio']:.1f} times that of "
            f"the eyes of the model ({draw['model_sd_log']:.3f}); the vessel area of a "
            "drawing goes as about the power 1.5 of the factor, so a wide draw shows "
            "more spread between drawings, and more statistics outside the range of "
            "real eyes, than the model has, and a narrow one less"
        )
    if counts["networks"] < MIN_NETWORKS:
        lines.append(
            f"- fewer than {MIN_NETWORKS} networks: the means below do not separate a "
            "defect of the model from the luck of a seed"
        )

    scorecard = evaluation.anatomy_summary
    off = scorecard[scorecard["deviation"].abs() > 1.0]
    off = off.reindex(off["deviation"].abs().sort_values(ascending=False).index)
    lines += [
        "",
        "## Anatomy scorecard",
        "",
        f"Of {counts['anatomy_quantities']} quantities measured on the networks, the "
        f"mean of {counts['anatomy_beyond_one_tolerance']} lies more than one tolerance "
        f"from its target, and of {counts['anatomy_beyond_two_tolerances']} more than "
        "two. A tolerance is the standard deviation between real eyes (for calibers, "
        "with the uncertainty of the image scale), so the mean of several networks "
        "should lie well inside it.",
    ]
    if len(off):
        lines += [
            "",
            "| quantity | mean +/- se | target +/- tolerance | deviation | unit | "
            "target from |",
            "|---|---|---|---|---|---|",
        ]
        lines += [
            f"| {name} | {_number(row['mean'], row['se'])} | "
            f"{_number(row['target'])} +/- {row['tolerance']:.2g} | "
            f"{row['deviation']:+.1f} | {row['unit']} | {row['kind']} |"
            for name, row in off.iterrows()
        ]
    unmeasured = list(scorecard.index[scorecard["n"] == 0])
    if unmeasured:
        lines += ["", "Not measured in any network: " + ", ".join(unmeasured) + "."]

    statistics = evaluation.structure_summary
    outside = statistics[~statistics["in_real_range"] | (statistics["networks_outside"] > 0)]
    outside = outside.reindex(outside["z"].abs().sort_values(ascending=False).index)
    lines += [
        "",
        "## Image statistics",
        "",
        f"Of {counts['statistics']} statistics of the drawings, the mean of "
        f"{counts['statistics_with_mean_outside_real_range']} lies outside the range of "
        "the 15 real eyes. A single network has "
        f"{np.mean(per_network):.1f} statistics outside that range on average "
        f"({min(per_network)} to {max(per_network)}); a real eye held out of the "
        f"reference has {np.mean(held_out):.1f} outside the range of the other 14 "
        f"({min(held_out)} to {max(held_out)}).",
    ]
    if len(outside):
        lines += [
            "",
            "| statistic | group | mean +/- se | real mean +/- sd | real range | z | "
            "networks outside |",
            "|---|---|---|---|---|---|---|",
        ]
        lines += [
            f"| {name} | {row['group']} | {_number(row['mean'], row['se'])} | "
            f"{_number(row['real_mean'])} +/- {row['real_sd']:.2g} | "
            f"{_number(row['real_min'])} to {_number(row['real_max'])} | {row['z']:+.1f} | "
            f"{row['networks_outside']} of {row['n']} |"
            for name, row in outside.iterrows()
        ]
    lines += [
        "",
        "## Files",
        "",
        "`anatomy_summary.csv` and `structure_summary.csv` hold every quantity and "
        "statistic with its target or reference and source; `anatomy_per_network.csv` and "
        "`structure_per_network.csv` the values of each network; `contact_sheet.png` and "
        "`renders/` the drawings that were measured; `networks/` the node tables.",
        "",
    ]
    return "\n".join(lines)


def _write_pictures(evaluation: Evaluation, output: Path) -> None:
    """The drawings that were measured: one picture each, and a sheet of all of them
    with the expert mask of the same photograph below each, where it is cached."""
    renders = output / "renders"
    renders.mkdir(exist_ok=True)
    simulated, real = [], []
    for name, image in evaluation.images.items():
        frame = evaluation.frames[name]
        picture = observation.to_display(image.binary, image.fov)
        observation.save_image(picture, renders / f"{name}_as_{frame}.png", scale=1)
        simulated.append((f"{name}, drawn as {frame}", picture))
        try:
            mask = observation.real_mask(frame, download=False) & image.fov
            real.append(
                (f"HRF {frame}, expert mask", observation.to_display(mask, image.fov))
            )
        except reference_data.ReferenceDataUnavailable:
            pass
    rows = []
    for first in range(0, len(simulated), SHEET_COLUMNS):
        rows.append(simulated[first : first + SHEET_COLUMNS])
        if len(real) == len(simulated):
            rows.append(real[first : first + SHEET_COLUMNS])
    heading = f"{evaluation.model}: the drawings that were measured"
    if len(real) == len(simulated):
        heading += ", each above the expert mask of the photograph whose frame it borrows"
    contact_sheet.write_sheet(output / "contact_sheet.png", heading, rows)


def write_report(evaluation: Evaluation, output_directory: str | Path) -> Path:
    """Write an evaluation as the directory the module docstring describes; returns the
    path of ``summary.md``."""
    output = Path(output_directory)
    output.mkdir(parents=True, exist_ok=True)
    evaluation.anatomy.to_csv(output / "anatomy_per_network.csv")
    evaluation.structure.to_csv(output / "structure_per_network.csv")
    evaluation.anatomy_summary.to_csv(output / "anatomy_summary.csv")
    evaluation.structure_summary.to_csv(output / "structure_summary.csv")
    tables = output / "networks"
    tables.mkdir(exist_ok=True)
    for name, nodes in evaluation.networks.items():
        vessel_network.save_network(nodes, tables / f"{name}.parquet")
    _write_pictures(evaluation, output)
    record = {
        "model": evaluation.model,
        "networks": list(evaluation.networks),
        "frames": evaluation.frames,
        "um_per_native_px": observation.UM_PER_NATIVE_PX,
        "scale_relative_uncertainty": observation.SCALE_RELATIVE_UNCERTAINTY,
        "observation_parameters": observation.resolve_params(),
        "field_of_view": observation.DEFAULT_FIELD,
        "package_version": vessel_network.package_version(),
        "caliber_draw": caliber_draw(evaluation.networks),
        "counts": evaluation.counts(),
        "caveat": CAVEAT,
    }
    with open(output / "report.json", "w") as f:
        json.dump(record, f, indent=2)
    summary = output / "summary.md"
    summary.write_text(summary_markdown(evaluation))
    return summary


def evaluate(
    output_directory: str | Path,
    spec_path: str | Path = simulation.DEFAULT_SPEC,
    seeds: Sequence[int] = DEFAULT_SEEDS,
    networks: Mapping[str, pd.DataFrame] | None = None,
    frames: Sequence[str] | None = None,
) -> Evaluation:
    """Evaluate a model and write the report.

    Grows one eye per seed with the specification, or takes ``networks`` (node tables
    by name) instead; measures them (:func:`measure`) and writes ``output_directory``
    (:func:`write_report`). An unknown frame is refused before an eye is grown.
    """
    for frame in frames or ():
        observation.frame_info(frame)
    if networks is None:
        networks = grow(spec_path, seeds)
        model = f"{Path(spec_path).name}, seeds {', '.join(str(int(seed)) for seed in seeds)}"
    else:
        model = f"{len(networks)} node tables"
    evaluation = measure(networks, frames, model)
    write_report(evaluation, output_directory)
    return evaluation


# ----------------------------------------------------------------------------
# command line
# ----------------------------------------------------------------------------
@click.command()
@click.argument("model_spec", required=False, type=click.Path(exists=True, dir_okay=False))
@click.option(
    "--seeds",
    default=",".join(str(seed) for seed in DEFAULT_SEEDS),
    show_default=True,
    help='Comma-separated seeds, one eye each, or "thirty" for the thirty seeds of the '
    "larger evaluation in docs/validation.md.",
)
@click.option(
    "--network",
    "network_paths",
    multiple=True,
    type=click.Path(exists=True, dir_okay=False),
    help="A node table written by retina.network.save_network; give it several times "
    "to evaluate these networks instead of growing any.",
)
@click.option(
    "--frames",
    default=None,
    help="Comma-separated HRF photographs (such as 03_h,06_h) whose frames the networks "
    "are drawn in, in turn. Default: a different one for each network.",
)
@click.option("--output-dir", default="vnv_report", show_default=True, type=click.Path())
def main(
    model_spec: str | None,
    seeds: str,
    network_paths: tuple[str, ...],
    frames: str | None,
    output_dir: str,
) -> None:
    """Evaluate MODEL_SPEC (the default model if left out): anatomy scorecard and image
    statistics over several seeds, written to a directory with a summary.

    The numbers are diagnostics; the blind panel (vnv_blind_panel) is the arbiter of
    realism, and no single score is to be optimised.
    """
    frame_list = [frame.strip() for frame in frames.split(",")] if frames else None
    try:
        if network_paths:
            evaluation = evaluate(
                output_dir, networks=_named_tables(network_paths), frames=frame_list
            )
        else:
            named = NAMED_SEEDS.get(seeds.strip().lower())
            evaluation = evaluate(
                output_dir,
                spec_path=model_spec or simulation.DEFAULT_SPEC,
                seeds=simulation.seed_list(seeds) if named is None else named,
                frames=frame_list,
            )
    except ValueError as error:
        raise click.UsageError(str(error)) from None
    counts = evaluation.counts()
    click.echo(
        f"{counts['networks']} networks: {counts['anatomy_beyond_one_tolerance']} of "
        f"{counts['anatomy_quantities']} anatomical quantities more than one tolerance "
        f"from target; {counts['statistics_with_mean_outside_real_range']} of "
        f"{counts['statistics']} image statistics outside the range of real eyes. "
        f"Wrote {Path(output_dir) / 'summary.md'}"
    )


def _named_tables(paths: Sequence[str]) -> dict[str, pd.DataFrame]:
    """Node tables by the name of their file. Two files of one name, and a table that
    has lost its description, are refused: the first would be evaluated as one
    network, and the second has no landmarks to be read by."""
    networks: dict[str, pd.DataFrame] = {}
    for path in paths:
        name = Path(path).name.split(".")[0]
        if name in networks:
            raise ValueError(
                f"Two node tables are called {name}: a network is named after its file, "
                "so give the files different names."
            )
        networks[name] = vessel_network.load_network(path)
        if not networks[name].attrs.get("anat"):
            raise ValueError(
                f"{path} has no landmarks: the description that save_network writes "
                f"beside a table ({name}.json) is missing."
            )
    return networks


if __name__ == "__main__":
    main()
