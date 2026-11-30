"""The evaluation report: what it measures, how it summarises, what it writes and says.

Most tests evaluate three small networks built by hand, which is enough to check the
arithmetic of the summaries and the files; one grows an eye of the default model through
its specification. Nothing is downloaded.
"""

import json
from pathlib import Path
from typing import Dict

import numpy as np
import pandas as pd
import pytest
from click.testing import CliRunner

from vivarium_eye_vessels.retina import ARTERY, VEIN
from vivarium_eye_vessels.retina import network as vessel_network
from vivarium_eye_vessels.vnv import anatomy, observation, report, simulation, structure

DISC = np.array([4.7, 0.5])


def small_eye(trunks: int, caliber_um: float) -> pd.DataFrame:
    """Straight trunks from the disc, alternately artery and vein, each with one side
    branch: a node table with landmarks, quick to draw and to measure."""
    rows = []

    def vessel(
        start: np.ndarray, end: np.ndarray, parent: int, diameter: float, vtype: int
    ) -> int:
        for point in np.linspace(start, end, 31)[1:]:
            rows.append((point[0], point[1], parent, diameter / 2000.0, vtype))
            parent = len(rows) - 1
        return parent

    for k in range(trunks):
        vtype = ARTERY if k % 2 == 0 else VEIN
        angle = 2.0 * np.pi * (k + 0.3) / trunks
        heading = np.array([np.cos(angle), np.sin(angle)])
        rows.append((DISC[0], DISC[1], -1, 0.05, vtype))
        middle = vessel(DISC, DISC + 2.5 * heading, len(rows) - 1, caliber_um, vtype)
        vessel(DISC + 2.5 * heading, DISC + 5.0 * heading, middle, 0.8 * caliber_um, vtype)
        side = np.array([-heading[1], heading[0]])
        vessel(DISC + 2.5 * heading, DISC + 2.5 * heading + 1.5 * side, middle, 40.0, vtype)
    nodes = pd.DataFrame(rows, columns=["x", "y", "parent", "radius", "vtype"])
    nodes["z"], nodes["layer"], nodes["link"] = 0.0, 0, -1
    nodes.attrs["anat"] = {"disc": list(DISC), "disc_radius": 0.9, "fovea": [0.0, 0.0]}
    return nodes


@pytest.fixture(scope="module")
def networks() -> Dict[str, pd.DataFrame]:
    return {
        "six": small_eye(6, 110.0),
        "eight": small_eye(8, 120.0),
        "ten": small_eye(10, 130.0),
    }


@pytest.fixture(scope="module")
def evaluation(networks: Dict[str, pd.DataFrame]) -> report.Evaluation:
    return report.measure(networks, model="three small eyes")


# ----------------------------------------------------------------------------
# measuring
# ----------------------------------------------------------------------------
def test_every_network_is_drawn_in_a_different_photograph_and_measured(
    evaluation: report.Evaluation, networks: Dict[str, pd.DataFrame]
) -> None:
    assert list(evaluation.frames) == list(networks)
    assert len(set(evaluation.frames.values())) == 3
    assert set(evaluation.frames.values()) <= set(observation.frames())
    assert list(evaluation.anatomy.index) == list(networks)
    assert list(evaluation.structure.columns) == list(structure.STATISTICS)
    assert set(anatomy.targets()) <= set(evaluation.anatomy.columns)

    # the values are those of the scorecard and of the statistics, one network at a time
    card = anatomy.anatomy_card(networks["eight"])
    assert (
        evaluation.anatomy.loc["eight", "disc_circle_arteries_all"]
        == card["disc_circle_arteries_all"]
        == 4
    )
    image = evaluation.images["eight"]
    assert image.binary.shape == observation.WORKING_SHAPE
    assert evaluation.structure.loc["eight", "vessel_area_share"] == pytest.approx(
        image.binary.sum() / image.fov.sum()
    )


def test_frames_are_taken_in_turn_and_unknown_frames_are_refused(
    networks: Dict[str, pd.DataFrame],
) -> None:
    eight = report.frames_for(8)
    assert len(set(eight)) == 8
    sides = [observation.frame_info(frame)["disc_on_right"] for frame in eight]
    assert 2 <= sum(sides) <= 6  # right and left eyes are both among them
    assert report.frames_for(17)[15] == report.frames_for(17)[0]

    with pytest.raises(ValueError, match="Unknown frame"):
        report.measure(networks, frames=["99_h"])
    with pytest.raises(ValueError, match="no network"):
        report.measure({})


def test_an_evaluation_is_the_same_every_time(
    evaluation: report.Evaluation, networks: Dict[str, pd.DataFrame]
) -> None:
    again = report.measure({"six": networks["six"]})

    assert again.frames["six"] == evaluation.frames["six"]
    assert np.array_equal(again.images["six"].binary, evaluation.images["six"].binary)
    pd.testing.assert_series_equal(
        again.structure.loc["six"], evaluation.structure.loc["six"]
    )


# ----------------------------------------------------------------------------
# summaries
# ----------------------------------------------------------------------------
def test_anatomy_summary_is_mean_and_standard_error_against_target(
    evaluation: report.Evaluation,
) -> None:
    summary = evaluation.anatomy_summary
    targets = anatomy.targets()
    assert list(summary.index) == list(targets)

    name = "disc_circle_arteries_all"
    values = evaluation.anatomy[name].to_numpy()  # 3, 4 and 5 arteries
    assert values.tolist() == [3.0, 4.0, 5.0]
    row = summary.loc[name]
    assert row["mean"] == pytest.approx(4.0)
    assert row["se"] == pytest.approx(values.std(ddof=1) / np.sqrt(3))
    assert row["se"] == pytest.approx(1.0 / np.sqrt(3))
    assert row["n"] == 3
    assert (
        row["target"] == targets[name].value and row["tolerance"] == targets[name].tolerance
    )
    assert row["deviation"] == pytest.approx(
        (4.0 - targets[name].value) / targets[name].tolerance
    )
    assert row["networks_beyond_two_tolerances"] == int(
        (np.abs(values - targets[name].value) > 2 * targets[name].tolerance).sum()
    )
    assert "HRF" in row["source"] and row["kind"] == "measured"


def test_a_quantity_that_no_network_allows_has_no_mean(evaluation: report.Evaluation) -> None:
    # three junctions per tree type are too few for a median, and trunks that keep
    # their caliber have no junction exponent
    row = evaluation.anatomy_summary.loc["junction_exponent_vein"]

    assert row["n"] == 0 and np.isnan(row["mean"]) and np.isnan(row["deviation"])
    per_network = pd.DataFrame({"avr": [0.7, np.nan, np.inf]}, index=["a", "b", "c"])
    one = report.summarise_anatomy(per_network).loc["avr"]
    assert (one["mean"], one["n"]) == (0.7, 1) and np.isnan(one["se"])


def test_structure_summary_is_mean_and_standard_error_against_real_eyes(
    evaluation: report.Evaluation,
) -> None:
    summary = evaluation.structure_summary
    real = structure.reference().summary()
    assert list(summary.index) == list(structure.STATISTICS)

    name = "vessel_area_share"
    values = evaluation.structure[name].to_numpy()
    row = summary.loc[name]
    assert row["mean"] == pytest.approx(values.mean())
    assert row["se"] == pytest.approx(values.std(ddof=1) / np.sqrt(len(values)))
    assert row["real_sd"] == pytest.approx(structure.reference().values[name].std(ddof=1))
    assert row["z"] == pytest.approx(
        (values.mean() - real.loc[name, "mean"]) / real.loc[name, "sd"]
    )
    # a few straight trunks are nothing like a retina, and the table says so
    assert not row["in_real_range"] and row["z"] < -3
    assert row["networks_outside"] == 3
    assert row["group"] == "density"


def test_a_statistic_on_the_edge_of_the_real_range_is_not_outside() -> None:
    real = structure.reference().summary()
    name = "caliber_p90_um"  # quantised: drawings read the largest real value exactly
    edge, spread = real.loc[name, "max"], real.loc[name, "sd"]
    last_digit = 4.0 * np.finfo(float).eps

    on_the_edge = pd.DataFrame({name: [edge, edge * (1.0 + last_digit)]}, index=["a", "b"])
    row = report.summarise_structure(on_the_edge).loc[name]
    assert row["in_real_range"] and row["networks_outside"] == 0

    beyond = pd.DataFrame({name: [edge, edge + spread, edge + 2 * spread]}, index=list("abc"))
    row = report.summarise_structure(beyond).loc[name]
    assert not row["in_real_range"] and row["networks_outside"] == 2
    unmeasured = report.summarise_structure(beyond).loc["wide_turning_deg"]
    assert unmeasured["in_real_range"] and unmeasured["networks_outside"] == 0


def test_counts_set_the_networks_beside_real_eyes_held_out(
    evaluation: report.Evaluation,
) -> None:
    counts = evaluation.counts()
    held_out = report.held_out_counts()

    assert counts["networks"] == 3
    assert counts["anatomy_beyond_two_tolerances"] <= counts["anatomy_beyond_one_tolerance"]
    assert counts["anatomy_beyond_one_tolerance"] <= counts["anatomy_quantities"]
    assert counts["statistics"] <= len(structure.STATISTICS)
    assert len(counts["statistics_outside_per_network"]) == 3
    assert counts["statistics_outside_per_real_eye_held_out"] == held_out
    assert len(held_out) == 15
    # by chance alone a real eye is outside the range of 14 others on about 2 in 15
    assert 1.0 < np.mean(held_out) < 0.25 * len(structure.STATISTICS)
    # the small eyes are outside on far more statistics than any real eye
    assert min(counts["statistics_outside_per_network"]) > max(held_out)


def test_there_is_no_composite_score(evaluation: report.Evaluation) -> None:
    names = (
        list(evaluation.anatomy_summary.columns)
        + list(evaluation.structure_summary.columns)
        + list(evaluation.counts())
    )
    assert not any(word in name for name in names for word in ("score", "total", "objective"))


# ----------------------------------------------------------------------------
# the report
# ----------------------------------------------------------------------------
def test_the_summary_opens_with_what_the_numbers_can_and_cannot_establish(
    evaluation: report.Evaluation,
) -> None:
    text = report.summary_markdown(evaluation)
    lines = text.splitlines()
    opening = " ".join(lines[:4])

    assert lines[0] == "# Evaluation of three small eyes"
    assert "diagnostics" in opening
    assert "blind panel" in opening and "arbiter of realism" in opening
    assert "no composite score" in opening and "optimised" in opening
    assert "## Anatomy scorecard" in text and "## Image statistics" in text
    assert "fewer than 8 networks" in text
    assert "a real eye held out" in text
    # what misses is listed with its target; what is on target is left to the tables
    assert "| vessel_area_share | density |" in text
    assert "| disc_fovea_distance_mm |" not in text


def test_the_report_directory(evaluation: report.Evaluation, tmp_path: Path) -> None:
    summary = report.write_report(evaluation, tmp_path / "report")
    output = summary.parent

    assert summary.read_text() == report.summary_markdown(evaluation)
    for name in (
        "anatomy_per_network.csv",
        "structure_per_network.csv",
        "anatomy_summary.csv",
        "structure_summary.csv",
        "report.json",
        "contact_sheet.png",
    ):
        assert (output / name).stat().st_size > 0, name
    assert len(list((output / "renders").glob("*.png"))) == 3

    table = pd.read_csv(output / "anatomy_summary.csv", index_col="quantity")
    assert {"mean", "se", "n", "target", "tolerance", "deviation", "source"} <= set(
        table.columns
    )
    table = pd.read_csv(output / "structure_summary.csv", index_col="statistic")
    assert {"mean", "se", "real_mean", "real_sd", "real_min", "real_max", "z"} <= set(
        table.columns
    )
    per_network = pd.read_csv(output / "structure_per_network.csv", index_col="network")
    assert list(per_network.index) == ["six", "eight", "ten"]

    record = json.loads((output / "report.json").read_text())
    assert record["um_per_native_px"] == observation.UM_PER_NATIVE_PX
    assert record["frames"] == evaluation.frames
    assert record["counts"]["networks"] == 3
    assert "arbiter of realism" in record["caveat"]

    # the node tables can be read back and give the same scorecard
    again = vessel_network.load_network(output / "networks" / "eight.parquet")
    assert anatomy.anatomy_card(again)["crae_um"] == pytest.approx(
        evaluation.anatomy.loc["eight", "crae_um"]
    )


def test_the_command_evaluates_saved_networks(
    networks: Dict[str, pd.DataFrame], tmp_path: Path
) -> None:
    paths = []
    for name in ("six", "eight"):
        path, _ = vessel_network.save_network(networks[name], tmp_path / f"{name}.parquet")
        paths.append(str(path))
    output = tmp_path / "out"
    arguments = ["--output-dir", str(output), "--frames", "03_h,06_h"]
    for path in paths:
        arguments += ["--network", path]

    result = CliRunner().invoke(report.main, arguments)

    assert result.exit_code == 0, result.output
    assert "2 networks" in result.output and "summary.md" in result.output
    record = json.loads((output / "report.json").read_text())
    assert record["frames"] == {"six": "03_h", "eight": "06_h"}
    assert (output / "summary.md").read_text().startswith("# Evaluation of 2 node tables")


def test_the_command_refuses_what_it_cannot_evaluate_before_it_grows_an_eye(
    networks: Dict[str, pd.DataFrame], tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def grown(*arguments: object, **options: object) -> pd.DataFrame:
        raise AssertionError("an eye was grown")

    monkeypatch.setattr(simulation, "grow_eye", grown)
    runner = CliRunner()
    output = ["--output-dir", str(tmp_path / "out")]
    result = runner.invoke(report.main, ["--seeds", "101,102", "--frames", "99_h", *output])
    assert result.exit_code == 2 and "Unknown frame '99_h'" in result.output
    result = runner.invoke(report.main, ["--seeds", "101,x", *output])
    assert result.exit_code == 2 and "'x'" in result.output
    with pytest.raises(ValueError, match="Unknown frame"):
        report.evaluate(tmp_path / "out", seeds=[101], frames=["99_h"])

    # two tables of one name would be evaluated as one network
    tables = []
    for run in ("run_a", "run_b"):
        (tmp_path / run).mkdir()
        tables.append(str(tmp_path / run / "eye.parquet"))
        vessel_network.save_network(networks["six"], tables[-1])
    result = runner.invoke(
        report.main, ["--network", tables[0], "--network", tables[1], *output]
    )
    assert result.exit_code == 2 and "Two node tables are called eye" in result.output
    # a table that has lost its description has no landmarks to be read by
    (tmp_path / "run_b" / "eye.json").unlink()
    result = runner.invoke(report.main, ["--network", tables[1], *output])
    assert result.exit_code == 2
    assert "has no landmarks" in result.output and "eye.json" in result.output
    assert not (tmp_path / "out").exists()
    with pytest.raises(ValueError, match="no landmarks"):
        structure.rendered_image(vessel_network.load_network(tables[1]), "03_h")


def test_the_command_takes_seeds_by_list_or_by_name(
    evaluation: report.Evaluation, monkeypatch: pytest.MonkeyPatch
) -> None:
    asked = []

    def evaluate(output_directory: str, **options: object) -> report.Evaluation:
        asked.append(options)
        return evaluation

    monkeypatch.setattr(report, "evaluate", evaluate)
    runner = CliRunner()
    assert runner.invoke(report.main, ["--seeds", "101, 102,"]).exit_code == 0
    assert asked[-1]["seeds"] == [101, 102]
    assert runner.invoke(report.main, ["--seeds", "thirty"]).exit_code == 0
    assert tuple(asked[-1]["seeds"]) == report.THIRTY_SEEDS
    # thirty different eyes, the eight of the default among them
    assert len(set(report.THIRTY_SEEDS)) == len(report.THIRTY_SEEDS) == 30
    assert set(report.DEFAULT_SEEDS) < set(report.THIRTY_SEEDS)


def test_the_summary_says_how_wide_a_draw_of_calibers_was_evaluated(
    networks: Dict[str, pd.DataFrame],
) -> None:
    """Eight eyes are a draw of the caliber trait: the report sets the spread of theirs
    beside that of the eyes of the model."""
    assert report.caliber_draw(networks) is None  # eyes built by hand carry no trait
    eyes = {}
    for (name, nodes), factor in zip(networks.items(), (0.9, 1.0, 1.1)):
        eyes[name] = nodes.copy()
        eyes[name].attrs = {
            "anat": {**nodes.attrs["anat"], "eye": {"caliber": factor}},
            "metadata": {"plexus_parameters": {"eye_caliber_sd": 0.055}},
        }
    draw = report.caliber_draw(eyes)
    assert (draw["smallest"], draw["largest"]) == (0.9, 1.1)
    assert draw["sd_log"] == pytest.approx(np.std(np.log([0.9, 1.0, 1.1]), ddof=1))
    # the variates of the trait are normal ones cut off at two standard deviations
    cut_off = np.clip(np.random.default_rng(0).normal(size=2_000_000), -2.0, 2.0).std()
    assert draw["model_sd_log"] == pytest.approx(0.055 * cut_off, rel=2e-3)
    assert draw["ratio"] == pytest.approx(draw["sd_log"] / draw["model_sd_log"])
    assert draw["ratio"] > 1.5
    assert report.caliber_draw({"one": eyes["six"]}) is None

    text = report.summary_markdown(report.measure(eyes, model="three eyes with a trait"))
    assert "caliber trait of these eyes: factors of 0.900 to 1.100" in text
    assert f"{draw['ratio']:.1f} times that of the eyes of the model" in text


def test_the_command_explains_itself() -> None:
    result = CliRunner().invoke(report.main, ["--help"])

    assert result.exit_code == 0
    assert "Usage:" in result.output
    assert "blind panel" in result.output
    assert ",".join(str(seed) for seed in report.DEFAULT_SEEDS) in result.output
    assert len(report.DEFAULT_SEEDS) >= report.MIN_NETWORKS == 8


def test_the_default_model_is_grown_from_its_specification(tmp_path: Path) -> None:
    evaluation = report.evaluate(tmp_path / "run", seeds=[11])

    assert list(evaluation.networks) == ["seed11"]
    assert evaluation.model == f"{simulation.DEFAULT_SPEC.name}, seeds 11"
    nodes = evaluation.networks["seed11"]
    assert {"x", "y", "parent", "radius", "vtype"} <= set(nodes.columns)
    assert "anat" in nodes.attrs
    assert (tmp_path / "run" / "summary.md").exists()
    assert (tmp_path / "run" / "networks" / "seed11.parquet").exists()
    # a grown eye has vessels where a retina has them: most of the scorecard is measured
    assert evaluation.anatomy_summary["mean"].notna().sum() > 35
    assert evaluation.structure_summary["mean"].notna().sum() > 25
