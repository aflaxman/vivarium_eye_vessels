"""The report on the capillary beds: that it runs, and that it says what it found.

The command is run once, on a field of 1.2 mm of two eyes, with one network of another
maker beside them: the same field of the first eye, saved and read again. The numbers
of a bed are diagnostics, and no test here asks one of them to lie anywhere. What is
asked is that the report measures what it says, under both rules for what a network
draws of the node table and with the blood of every field, reads a row as its words
say, keeps what it found and goes on where a run was cut. Its small parts (the reading
of a row, the rows over eyes, the reach of two builds, a picture) are held to tables
and vessels that are written out by hand, whose answer is known.

Every test runs with numpy raising where it would otherwise warn, as it does in a
simulation.
"""

import dataclasses
import json
import math
import os
import re
import shutil
from pathlib import Path
from typing import Any, Iterator, Sequence

import numpy as np
import pandas as pd
import pytest
from click.testing import CliRunner
from conftest import CAPILLARY_EYE_SEED, DEFAULT_EYE_SEED, Eye
from PIL import Image
from reference import convert, sources

from vivarium_eye_vessels.retina import bed_params, capillaries, interchange, network
from vivarium_eye_vessels.retina.interchange import DEEP, NFL_BED, SUPERFICIAL
from vivarium_eye_vessels.vnv import capillary_anatomy as ca
from vivarium_eye_vessels.vnv import capillary_report as cr

SMALL_FIELD = "0,0,1.2"
SMALL_NAME = "1.2 mm at (0, 0)"
ANOTHER_MAKER = "networks of another maker"
READINGS = {"inside", "near", "outside", "reported", "not measured"}
# The roles of the format that the vessels drawn by hand have, and the depth of a bed, mm
KEPT, CAPILLARY, RADIAL = 0, 7, 10
DEPTH = {NFL_BED: 0.015, SUPERFICIAL: 0.067, DEEP: 0.157}
# What the second measurement is made to say of one row, in a file written for the run
MEASURED_ROW = {
    "number": 18,
    "quantity": "length over chord of a capillary",
    "combined": "1.17 / 1.16 / 1.11",
    "verdict": "inside",
}

Vessel = tuple[tuple[float, float], tuple[float, float], int, int, float]


@pytest.fixture(autouse=True)
def numpy_raises_as_in_a_simulation() -> Iterator[None]:
    """Vivarium makes numpy raise, for the whole process, where it would otherwise warn
    or carry on. Every test here runs in that state."""
    with np.errstate(all="raise"):
        yield


@dataclasses.dataclass(frozen=True)
class Run:
    """One run of the command: the directory that it wrote, what it printed, and what
    it was given: the directory with the network of another maker and the report of
    the measurement."""

    directory: Path
    said: str
    another: Path
    measured: Path

    def table(self, name: str) -> pd.DataFrame:
        return pd.read_csv(self.directory / name)

    def values(self) -> pd.DataFrame:
        return pd.read_csv(self.directory / "values.csv", index_col=[0, 1, 2])

    def record(self, name: str) -> dict[str, Any]:
        return dict(json.loads((self.directory / name).read_text(encoding="utf-8")))

    def summary(self) -> str:
        return (self.directory / "summary.md").read_text(encoding="utf-8")


# The parameters of the beds under which every row of the node table is drawn.
EVERY_ROW_DRAWN = {"stems": 0}


@pytest.fixture(scope="module")
def small_run(
    tmp_path_factory: pytest.TempPathFactory, grown_default_eye: Eye, capillary_eye: Eye
) -> Run:
    """The command on a field of 1.2 mm at the fovea of two eyes, which are the two
    eyes that the tests have grown. Beside them it is given the same field of the
    first eye as a network of another maker, in the files of the exchange format, and
    a report of a measurement with one row."""
    eyes = {DEFAULT_EYE_SEED: grown_default_eye, CAPILLARY_EYE_SEED: capillary_eye}
    base = tmp_path_factory.mktemp("capillary_report")
    another = base / "another"
    another.mkdir()
    measured = base / "measured.json"
    measured.write_text(json.dumps({"table": [MEASURED_ROW]}), encoding="utf-8")
    arguments = ["--seeds", f"{DEFAULT_EYE_SEED},{CAPILLARY_EYE_SEED}"]
    arguments += ["--field", SMALL_FIELD, "--no-far-fields", "--pictures", "1"]
    arguments += ["--zone-eyes", "3", "--networks", str(another)]
    arguments += ["--measured", str(measured), "--output-dir", str(base / "report")]
    with np.errstate(all="raise"), pytest.MonkeyPatch.context() as patch:
        parts = capillaries.network(
            *grown_default_eye, (0.0, 0.0), 1.2, EVERY_ROW_DRAWN, flow=True
        )
        interchange.save(another / "first_eye", *parts)
        patch.setattr(cr, "grown", lambda seed: eyes[seed])
        result = CliRunner().invoke(cr.main, arguments, catch_exceptions=False)
    assert result.exit_code == 0, result.output
    return Run(base / "report", result.output, another, measured)


def by_hand(vessels: Sequence[Vessel], side: float = 1.0, margin: float = 0.1) -> ca.Network:
    """A network about the fovea of straight vessels that are written out by hand: each
    is its two ends (x and y, mm), its role, its bed and the radius of its lumen (mm)."""
    places = sorted(
        {
            (float(x), float(y), DEPTH[bed])
            for start, end, _, bed, _ in vessels
            for x, y in (start, end)
        }
    )
    at = {place: number for number, place in enumerate(places)}
    nodes = pd.DataFrame(places, columns=["x", "y", "depth"])
    nodes = nodes.assign(pressure=np.nan, tree_node=-1).astype(interchange.NODE_COLUMNS)
    rows = []
    for strand, (start, end, role, bed, radius) in enumerate(vessels):
        a, b = sorted(at[float(x), float(y), DEPTH[bed]] for x, y in (start, end))
        kind = interchange.ROLE_KINDS[role][0]
        rows.append((a, b, radius, kind, bed, role, np.nan, np.nan, strand, -1, -1))
    segments = pd.DataFrame(sorted(rows), columns=list(interchange.SEGMENT_COLUMNS))
    described = {"field": {"centre": [0.0, 0.0], "side": side, "margin": margin}}
    return ca.network(nodes, segments.astype(interchange.SEGMENT_COLUMNS), described)


# ----------------------------------------------------------------------------
# the command on a small field of two eyes
# ----------------------------------------------------------------------------
def test_the_command_runs_on_a_small_field_of_two_eyes(small_run: Run) -> None:
    """The command writes what its module says, of every eye under both rules for what
    a network draws of the node table."""
    directory = small_run.directory
    written = ("summary.md", "values.csv", "rows.csv", "reach_and_cost.csv")
    for name in (*written, "report.json", "refused.json"):
        assert (directory / name).is_file(), name
    record = small_run.record("report.json")
    assert record["seeds"] == [DEFAULT_EYE_SEED, CAPILLARY_EYE_SEED]
    assert record["fields"] == [SMALL_NAME] and record["far_fields"] == []
    assert record["reach_halo"] == cr.REACH_HALO and record["caveat"] == cr.CAVEAT
    rules = [cr.EVERY_ROW, cr.STEMS]
    assert record["tables"] == rules

    values = small_run.values()
    assert list(values.index.names) == ["field", "table", "eye"]
    eyes = [f"eye {DEFAULT_EYE_SEED}", f"eye {CAPILLARY_EYE_SEED}"]
    assert list(values.index) == [(SMALL_NAME, rule, eye) for eye in eyes for rule in rules]
    assert f"{len(values)} networks measured" in small_run.said
    kept = sorted(path.name for path in (directory / "networks").glob("*.json"))
    assert len(kept) == len(values) + 1

    summary = small_run.summary()
    assert summary.startswith("# The capillary beds, measured\n") and cr.CAVEAT in summary
    heads = [line for line in summary.splitlines() if line.startswith("## ")]
    assert [head[3:5] for head in heads[1:6]] == ["1.", "2.", "3.", "4.", "5."]
    assert heads[0] == "## What was run" and heads[-1] == "## Files"


def test_a_row_is_read_and_nothing_is_added_up(small_run: Run) -> None:
    """Every number of every target is a row with its reading, and there is no row and
    no line that counts or adds them. A row that reads outside fails nothing: the run
    that these tests read ended well with such rows in it."""
    rows = small_run.table("rows.csv")
    assert set(rows["reading"]) <= READINGS
    tables = [*small_run.record("report.json")["tables"], ANOTHER_MAKER]
    assert list(dict.fromkeys(rows["table"])) == tables
    for rule, of_table in rows.groupby("table", sort=False):
        assert list(of_table["key"]) == [row.key for row in cr.ROWS], rule
    assert rows["reading"].isin(["near", "outside"]).any()
    summary = small_run.summary()
    assert re.search(r"\d+ of \d+ (rows|targets|numbers|quantities)", summary) is None
    assert not re.search(r"(?i)\b(score|passed|failed|in total)\b", summary)
    assert set(small_run.record("report.json")) == {
        "seeds",
        "fields",
        "far_fields",
        "tables",
        "side_trees",
        "reach_halo",
        "default_halo",
        "wider_halo",
        "package_version",
        "runs_as_installed",
        "measured_by",
        "built_by",
        "load_at_the_start",
        "load_at_the_end",
        "shows",
        "zone_of_eyes_not_grown",
        "second_measurement",
        "caveat",
    }


def test_what_a_field_does_not_hold_is_not_measured_and_says_why(small_run: Run) -> None:
    """The ring from 0.5 to 1.4 mm and the window at 2 mm nasal do not lie in a field
    of 1.2 mm: their rows are not measured, and the reason is kept with the field and
    the eye. What the field holds is measured in both eyes."""
    refused = small_run.record("refused.json")
    of_the_first = refused[f"{SMALL_NAME} | {cr.EVERY_ROW} | eye {DEFAULT_EYE_SEED}"]
    ring = of_the_first["the beds in the ring 0.5 to 1.4 mm"]
    assert "0.5 to 1.4 mm" in ring and "field of 1.2 mm at (0, 0)" in ring
    window = of_the_first["lengths and lumens in the window at 2 mm nasal"]
    assert "window of 1 mm at (2, 0)" in window and "x from -1 to 1" in window

    rows = small_run.table("rows.csv")
    rows = rows[rows["table"] == cr.EVERY_ROW].set_index("key")
    for key in ("A9.ratio", "A1.bed1", "M2.bed2", "K1.Optovue"):
        assert rows.loc[key, "reading"] == "not measured" and rows.loc[key, "n"] == 0, key
        assert math.isnan(rows.loc[key, "mean"])
    for key in (
        "A7.length_over_chord",
        "D2.area_mm2",
        "H5.in_the_field_alone",
        "H5.largest",
        "L2.bed1",
    ):
        assert rows.loc[key, "n"] == 2 and math.isfinite(rows.loc[key, "sd"]), key
    # the area of the zone over eyes that are not grown stands with the first field
    assert rows.loc["D1.mean", "n"] == 3 and rows.loc["D1.mean", "reading"] in READINGS
    assert small_run.record("report.json")["zone_of_eyes_not_grown"]["eyes"] == 3


def test_every_field_is_built_under_both_rules_and_with_its_blood(small_run: Run) -> None:
    """Every eye is built with every row of its node table drawn and again with kept
    segments and stems, each time with its flow solved: the rows of the flow are
    measured on every network, with the pressure that the solve needed at the arterial
    roots beside that of the tree, and the field with stems has fewer pieces than the
    same field with every row drawn. No network is refused a measurement for want of
    a flow, the one of another maker among them, which was saved with its blood and
    with every row drawn."""
    cost, values = small_run.table("reach_and_cost.csv"), small_run.values()
    assert set(cost["table"]) == {cr.EVERY_ROW, cr.STEMS}
    flow = ["F1.out_of_balance", "F7.needed", "F7.tree", "F8.share"]
    assert values[flow].notna().all().all()
    for eye in (DEFAULT_EYE_SEED, CAPILLARY_EYE_SEED):
        pieces = cost[cost["eye"] == eye].set_index("table")["pieces"]
        assert 0 < pieces[cr.STEMS] < pieces[cr.EVERY_ROW], eye
    # a measurement of the flow is refused for its place alone, the ring that a field
    # of 1.2 mm does not hold
    in_the_ring = "flow: the capillaries by lumen in the ring 0.5 to 1.4 mm"
    for network, reasons in small_run.record("refused.json").items():
        assert "flow: pressures" not in reasons, network
        assert not [why for why in reasons.values() if "was not solved" in why], network
        assert "0.5 to 1.4 mm" in reasons[in_the_ring], network

    saved = ca.load(small_run.another / "first_eye")
    assert not (saved.role == ca.STEM).any() and np.isfinite(saved.flow).any()


def test_no_field_of_a_report_has_side_trees_whatever_the_default_is(
    small_run: Run, grown_default_eye: Eye, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The rows of the report were set on beds without side trees. Every build of a run is
    asked for without them: the build that is measured, those with less and with more
    tissue about the field, the one in a process of its own and the one with thick layers,
    under both rules. So a default of the beds that is changed changes no report, which is
    asked with the default at 1 and a stand-in that builds nothing. The report says so: in
    what was run, in the record of every network, in its summary and in the help."""
    monkeypatch.setitem(bed_params.PARAMS, "side_trees", 1)
    assert bed_params.parameters({})["side_trees"] == 1
    parts = interchange.load(small_run.another / "first_eye")
    asked: list[tuple[str, dict[str, Any]]] = []

    def build(state: Any, table: Any, *given: Any, flow: bool) -> Any:
        centre, side, params, layers = given
        asked.append(("thick" if layers is not None else "here", params))
        return parts

    def alone(eye: Eye, centre: Any, side: float, params: dict[str, Any]) -> dict[str, float]:
        asked.append(("alone", params))
        return {"seconds": 1.0, "peak_bytes": 1.0}

    monkeypatch.setattr(cr.capillaries, "network", build)
    monkeypatch.setattr(cr, "cost_in_a_process", alone)
    field = cr.field_of(SMALL_FIELD)
    found = cr.evaluate(
        seeds=(DEFAULT_EYE_SEED,),
        fields=(field,),
        far_fields=(dataclasses.replace(field, name="shows C7", shows=("C7",)),),
        pictures=0,
        zone_eyes=0,
        grow=lambda seed: grown_default_eye,
    )
    # two fields under two rules with three halos each, one of the rules in a process as
    # well, and the second field with thick layers
    where = [name for name, _ in asked]
    assert (where.count("here"), where.count("alone"), where.count("thick")) == (12, 2, 1)
    assert {bed_params.parameters(params)["side_trees"] for _, params in asked} == {0}
    assert {params["stems"] for _, params in asked} == {0, 1}
    assert found.settings["side_trees"] == 0
    line = "- side trees: none, in every field, whatever the default of the beds is"
    assert line in cr.summary_markdown(found).splitlines()

    # and the report that the command wrote, of networks that were built
    assert line in small_run.summary().splitlines()
    assert small_run.record("report.json")["side_trees"] == 0
    records = sorted((small_run.directory / "networks").glob("eye_*.json"))
    assert len(records) == 4
    for path in records:
        record = json.loads(path.read_text(encoding="utf-8"))
        assert record["made_with"]["side_trees"] == 0, path.name
    said = " ".join(CliRunner().invoke(cr.main, ["--help"]).output.split())
    assert "build fields of them with their capillary beds, without side trees," in said


# A small field away from the fovea, at the place of the temporal field of the report:
# it shows what that far field shows, the cover of the deeper beds (C7) among it.
FAR_AND_SMALL = cr.Field("1.5 mm at (-4.24, 4.24)", (-4.24, 4.24), 1.5, cr.TEMPORAL.shows)


def test_a_field_away_from_the_fovea_is_built_under_both_rules(capillary_eye: Eye) -> None:
    """A far field of the report is built under every rule for what a network draws of
    the node table, as the fields at the fovea are, and of the first eye a far field
    that shows the cover of the deeper beds once more, under the first rule and with
    thick layers: ``reach_and_cost`` has one row for each of the three builds, in that
    order, and no other."""
    said: list[str] = []

    found = cr.evaluate(
        seeds=(CAPILLARY_EYE_SEED,),
        fields=(),
        far_fields=(FAR_AND_SMALL,),
        reach_halo=None,
        pictures=0,
        memory=False,
        zone_eyes=0,
        grow=lambda seed: capillary_eye,
        say=said.append,
    )

    assert "C7" in FAR_AND_SMALL.shows
    thick = f"{FAR_AND_SMALL.name}, {cr.THICK}"
    built = [
        (FAR_AND_SMALL.name, cr.EVERY_ROW),
        (FAR_AND_SMALL.name, cr.STEMS),
        (thick, cr.EVERY_ROW),
    ]
    cost = found.reach_and_cost
    assert list(zip(cost["field"], cost["table"])) == built
    assert set(cost["eye"]) == {CAPILLARY_EYE_SEED}
    assert (cost["nodes"] > 0).all() and (cost["pieces"] > 0).all()
    # with stems a field draws less of the node table, away from the fovea as at it
    pieces = cost.set_index(["field", "table"])["pieces"]
    assert pieces[FAR_AND_SMALL.name, cr.STEMS] < pieces[FAR_AND_SMALL.name, cr.EVERY_ROW]
    # every build is measured, and the run says what it built and of which fields
    assert sorted(found.summaries) == sorted(built)
    assert found.settings["fields"] == []
    assert found.settings["far_fields"] == [FAR_AND_SMALL.name, thick]
    assert [line for line in said if "growing" in line] == [
        f"eye {CAPILLARY_EYE_SEED}: growing"
    ]


def test_the_network_of_another_maker_is_measured_as_the_field_that_it_is(
    small_run: Run,
) -> None:
    """The network that the command was given first is the small field of the first
    eye with every row drawn, saved and read again. The functions of the package give
    on it, number for number, what they give on that field as it was built, but for
    what a network keeps of the node table, which the files of a network do not hold.
    Beside its rows stands what the report of the measurement says."""
    rows = small_run.table("rows.csv")
    of_another = rows[rows["table"] == ANOTHER_MAKER].set_index("key")
    assert set(of_another["field"]) == {SMALL_NAME} and of_another["n"].max() == 1
    built = small_run.values().loc[(SMALL_NAME, cr.EVERY_ROW, f"eye {DEFAULT_EYE_SEED}")]
    compared = 0
    for row in cr.ROWS:
        if row.target in ("G5", "D1") or row.key in cr.OVER_EYES:
            continue
        mine = built.get(row.key, math.nan)
        np.testing.assert_array_equal(of_another.loc[row.key, "mean"], mine, err_msg=row.key)
        compared += bool(np.isfinite(mine))
    assert compared > 50
    assert of_another.loc["G5.segments", "reading"] == "not measured"

    refused = small_run.record("refused.json")[f"{SMALL_NAME} | {ANOTHER_MAKER} | first_eye"]
    assert "node table" in refused["what a network keeps of the node table"]
    said = small_run.record("report.json")["second_measurement"]["A7"]
    assert said == [
        {
            "quantity": MEASURED_ROW["quantity"],
            "measured": MEASURED_ROW["combined"],
            "verdict": MEASURED_ROW["verdict"],
        }
    ]
    line = 'Second measurement, "length over chord of a capillary": 1.17 / 1.16 / 1.11.'
    assert f"{line} Its verdict: inside." in small_run.summary()
    assert "measuring first_eye" in small_run.said


def test_the_reach_and_the_cost_of_every_build_are_kept(small_run: Run) -> None:
    """Every network has a row with what it holds, the seconds of its build and of the
    build with less tissue about it, and what the two builds do not share; the first
    field of the first eye was also built in a process of its own."""
    cost, values = small_run.table("reach_and_cost.csv"), small_run.values()
    assert len(cost) == len(values)
    assert (cost[["nodes", "pieces"]] > 0).all().all()
    assert (cost[["seconds", "seconds_with_less"]] > 0).all().all()
    counted = [
        f"{part}.{what}"
        for part in ("beds", "nerve_fibre_bed", "drawn")
        for what in ("without", "another_lumen")
    ]
    assert (cost[counted] >= 0).all().all()
    # what differs lies in what is saved: at most half the field and the margin inside
    differs = cost[counted].sum(axis=1) > 0
    assert (cost["reach_mm"].notna() == differs).all()
    farthest = cr.REACH_HALO + 0.6 + 0.4
    assert cost.loc[differs, "reach_mm"].between(cr.REACH_HALO, farthest).all()
    alone = cost["peak_gb"].notna()
    assert list(cost.index[alone]) == [0]
    assert cost.loc[0, "peak_gb"] > 0 and cost.loc[0, "seconds_alone"] > 0
    summary = small_run.summary()
    default = capillaries.PARAMS["halo"]
    assert f"with a halo of {cr.REACH_HALO:g} mm, where a field has {default:g} mm" in summary
    assert f"It is a reach from a halo of {cr.REACH_HALO:g} mm" in summary
    assert "no difference between two builds with the default halo" in summary
    assert "In a process of its own" in summary
    assert "a field of 3 mm in at most 20 s and 1 GB" in summary
    # the fields of the first eye were built a third time, with a wider halo, and held
    # against their default build: under both rules nothing differs
    record = small_run.record("report.json")
    assert record["default_halo"] == default
    assert record["wider_halo"] == pytest.approx(default + cr.WIDER_BY)
    third = cost["wider.differ"].notna()
    assert list(cost.loc[third, "eye"]) == [DEFAULT_EYE_SEED] * 2
    assert set(cost.loc[third, "table"]) == {cr.EVERY_ROW, cr.STEMS}
    assert (cost.loc[third, "wider.halo"] == record["wider_halo"]).all()
    assert (cost.loc[third, "wider.differ"] == 0).all()
    assert cost.loc[third, "wider.reach_mm"].isna().all()
    assert (cost.loc[third, "seconds_with_more"] > 0).all()
    assert f"a third time with a halo of {record['wider_halo']:g} mm" in summary
    assert f"| {SMALL_NAME} | {cr.STEMS} | 0 | none |" in summary


def test_the_pictures_are_the_lumens_of_the_first_eye(small_run: Run) -> None:
    """Pictures are drawn of the first eye alone, a superficial and a deep one under
    every rule: white where a lumen of the bed labels lies, at 3 um per pixel. That of
    the build with every row drawn is the picture of the same field as the network of
    another maker has it."""
    pictures = sorted(path.name for path in (small_run.directory / "pictures").glob("*"))
    rules = small_run.record("report.json")["tables"]
    stem = f"eye{DEFAULT_EYE_SEED}_1.2_mm_at_0_0"
    assert pictures == sorted(
        f"{stem}_{rule.replace(' ', '_')}_{of_beds}.png"
        for rule in rules
        for of_beds in cr.PICTURES
    )
    saved = ca.load(small_run.another / "first_eye")
    for of_beds, beds in cr.PICTURES.items():
        name = f"{stem}_{cr.EVERY_ROW.replace(' ', '_')}_{of_beds}.png"
        with Image.open(small_run.directory / "pictures" / name) as file:
            assert file.mode == "L"
            drawn = np.array(file)
        assert drawn.shape == (400, 400) and set(np.unique(drawn)) == {0, 255}
        np.testing.assert_array_equal(drawn, cr.picture(saved, beds))
    assert "no images of an instrument" in small_run.summary()


class Grown(Exception):
    """An eye was asked for."""


def test_a_run_goes_on_with_what_an_earlier_run_kept(small_run: Run, tmp_path: Path) -> None:
    """A second run in the directory of the first measures nothing again and grows no
    eye, and it writes the same report. A record that was made with other settings is
    not taken: the run then asks for the eye."""
    directory = tmp_path / "report"
    shutil.copytree(small_run.directory, directory)
    said: list[str] = []

    def grow(seed: int) -> Eye:
        raise Grown(seed)

    asked: dict[str, Any] = dict(
        seeds=(DEFAULT_EYE_SEED, CAPILLARY_EYE_SEED),
        fields=(cr.field_of(SMALL_FIELD),),
        far_fields=(),
        networks=small_run.another,
        measured=small_run.measured,
        pictures=1,
        zone_eyes=3,
        resume=True,
        grow=grow,
    )
    again = cr.evaluate(directory, say=said.append, **asked)
    assert not [line for line in said if "growing" in line or "measuring" in line]
    assert sum("as an earlier run found it" in line for line in said) == len(again.values)
    pd.testing.assert_frame_equal(
        pd.read_csv(directory / "values.csv", index_col=[0, 1, 2]),
        small_run.values(),
        check_exact=True,
    )
    for name in ("rows.csv", "reach_and_cost.csv", "refused.json"):
        assert (directory / name).read_bytes() == (small_run.directory / name).read_bytes()
    for name, pixels in again.pictures.items():
        with Image.open(small_run.directory / "pictures" / f"{name}.png") as file:
            np.testing.assert_array_equal(pixels, np.array(file))
    assert len(again.pictures) == len(list((directory / "pictures").glob("*.png")))

    def but_for_the_load(text: str) -> list[str]:
        return [
            line for line in text.splitlines() if not line.startswith("- the machine had")
        ]

    again_summary = (directory / "summary.md").read_text(encoding="utf-8")
    assert but_for_the_load(again_summary) == but_for_the_load(small_run.summary())

    with pytest.raises(Grown):
        cr.evaluate(directory, **{**asked, "reach_halo": None})
    # without going on with it, a directory that holds an earlier run is refused
    # before an eye is asked for
    with pytest.raises(ValueError, match="holds what an earlier run of the report left"):
        cr.evaluate(directory, **{**asked, "resume": False})


def test_a_record_of_other_code_is_measured_again_and_the_run_says_so(
    small_run: Run, tmp_path: Path
) -> None:
    """A record that an earlier run kept carries the SHA-256 of the source of the two
    modules that measure and of the modules that build a field, beside the version of
    the package. The version cannot tell two states of an installation in place apart,
    so a record with another digest is not taken: the run says that other code made
    it and asks for the eye again, while the records of this code are taken."""
    directory = tmp_path / "report"
    shutil.copytree(small_run.directory, directory)
    records = sorted((directory / "networks").glob("eye_*.json"))
    assert len(records) == 4
    measured_by, built_by = cr.code_that_measures(), cr.code_that_builds()
    assert len(measured_by) == len(built_by) == 64 and measured_by != built_by
    for path in (*records, *(directory / "networks").glob("another_maker_*.json")):
        made_with = json.loads(path.read_text(encoding="utf-8"))["made_with"]
        assert made_with["measured_by"] == measured_by, path.name
        assert made_with["package_version"] == network.package_version()
        assert ("built_by" in made_with) == path.name.startswith("eye_")
    assert small_run.record("report.json")["measured_by"] == measured_by
    assert small_run.record("report.json")["built_by"] == built_by
    assert f"measuring modules {measured_by[:12]}" in small_run.summary()

    # the last record, of the second eye, as other measuring code would have left it
    changed = json.loads(records[-1].read_text(encoding="utf-8"))
    changed["made_with"]["measured_by"] = "0" * 64
    records[-1].write_text(json.dumps(changed), encoding="utf-8")
    said: list[str] = []

    def grow(seed: int) -> Eye:
        raise Grown(seed)

    asked: dict[str, Any] = dict(
        seeds=(DEFAULT_EYE_SEED, CAPILLARY_EYE_SEED),
        fields=(cr.field_of(SMALL_FIELD),),
        far_fields=(),
        networks=small_run.another,
        measured=small_run.measured,
        pictures=1,
        zone_eyes=3,
        resume=True,
        grow=grow,
    )
    with pytest.raises(Grown, match=str(CAPILLARY_EYE_SEED)):
        cr.evaluate(directory, say=said.append, **asked)
    assert sum("as an earlier run found it" in line for line in said) == 3
    assert said[-1] == f"eye {CAPILLARY_EYE_SEED}: growing"
    assert said[-2].startswith(f"eye {CAPILLARY_EYE_SEED}: {SMALL_NAME}, ")
    assert said[-2].endswith(
        ": an earlier run kept it with other code than this run has; it is built and "
        "measured again"
    )
    # other settings are told from other code, and a record whose picture is gone
    name = f"eye {DEFAULT_EYE_SEED} {SMALL_NAME} {cr.EVERY_ROW}"
    kept = cr._record_file(directory, name)
    assert kept is not None and kept in records
    again = json.loads(kept.read_text(encoding="utf-8"))["made_with"]
    record, why_not = cr._recorded(directory, name, again, True)
    assert record is not None and why_not == ""
    assert cr._recorded(directory, name, again, False) == (None, "")
    assert cr._recorded(directory, name, {**again, "stems": 7}, True) == (
        None,
        "other settings than this run has",
    )
    assert cr._recorded(directory, name, {**again, "built_by": "1" * 64}, True) == (
        None,
        "other code than this run has",
    )
    for picture in (directory / "pictures").glob("*.png"):
        picture.unlink()
    assert cr._recorded(directory, name, again, True) == (
        None,
        "pictures that are no longer there",
    )


def test_the_summary_says_where_the_version_is_not_that_of_the_code_that_ran() -> None:
    """The version that a summary prints is the one that the installation of the
    package records. Where the package was installed in place or run from another copy
    of its source, that is not known to be the version of the code that ran, and the
    summary says so, as the README of a dataset does; where it was run without an
    installation it names no version."""
    digests = {"measured_by": "ab" * 32, "built_by": "cd" * 32}
    installed = cr._made_with(
        {"package_version": "1.2.3", "runs_as_installed": True, **digests}
    )
    assert installed.startswith("- package: version 1.2.3 (SHA-256 of the source: ")
    assert "measuring modules abababababab; modules of the eye and its beds cdcdcdcdcdcd" in (
        installed
    )
    in_place = cr._made_with({"package_version": "1.2.3", "runs_as_installed": False})
    assert in_place == (
        "- package: its installation records version 1.2.3, but the package was installed "
        "in place or run from another copy of its source, so the code that ran may be "
        "newer than that version"
    )
    without = cr._made_with({"package_version": network.NO_VERSION})
    assert "without an installation, and so without a version" in without
    # a run says of itself which of the three it is
    settings = cr.evaluate(seeds=(), zone_eyes=0).settings
    assert settings["runs_as_installed"] is network.runs_as_installed()
    assert settings["package_version"] == network.package_version()
    line = cr._made_with(settings)
    assert line in cr.summary_markdown(cr.Evaluation(settings=settings))
    assert ("may be newer than that version" in line) == (
        settings["package_version"] != network.NO_VERSION and not network.runs_as_installed()
    )


# ----------------------------------------------------------------------------
# rows, tolerances and readings
# ----------------------------------------------------------------------------
def test_every_target_has_its_rows_and_every_tolerance_stands_in_its_target() -> None:
    """The rows are of the targets of the measuring module and of no others, each
    number under a key of its own, and the numbers of a tolerance are numbers that the
    text of its target states. Every target is read on a field."""
    assert {row.target for row in cr.ROWS} == set(ca.TARGETS)
    keys = [row.key for row in cr.ROWS]
    assert len(keys) == len(set(keys))
    assert all(row.key.startswith(f"{row.target}.") for row in cr.ROWS)
    for row in cr.ROWS:
        if row.tolerance is None:
            continue
        assert not row.beside, row.key
        assert row.tolerance.low <= row.tolerance.high, row.key
        target = ca.TARGETS[row.target]
        text = f"{target.value}; {target.tolerance}"
        for stated in row.tolerance.stated:
            assert re.search(rf"(?<![\d.,]){re.escape(stated)}(?![\d]|[.,]\d)", text), (
                row.key,
                stated,
                text,
            )
    shown = {name for named in (*cr.FIELDS, *cr.FAR_FIELDS) for name in named.shows}
    assert shown | {"D1"} == set(ca.TARGETS)
    for names in (cr.SECOND_MEASUREMENT, cr.READ_OTHERWISE, cr.SECOND_READING, cr.SET_ON):
        assert set(names) <= set(ca.TARGETS)
    assert set(cr.NOT_CARRIED) == {"L2", "H1", "D3", "D7"}
    # a row is read as its number was measured: the largest part of a bed is joined
    # through the field alone, and the reading through the whole network stands beside
    of_key = {row.key: row for row in cr.ROWS}
    measured, beside = of_key["H5.in_the_field_alone"], of_key["H5.largest"]
    assert measured.tolerance is not None and measured.tolerance.stated == ("0.95",)
    assert not measured.beside and beside.beside and beside.tolerance is None
    assert set(cr.OVER_EYES) <= set(keys)
    assert cr.TABLES == {cr.EVERY_ROW: 0, cr.STEMS: 1}
    assert cr.DEFAULT_SEEDS == tuple(range(2001, 2009))


def test_a_tolerance_is_made_of_the_numbers_of_a_text() -> None:
    """A tolerance has both of its ends, says how far a value lies outside, and is
    made of a value with a distance or with a share, of two ends, or of one."""
    about = cr.within("4,940", percent="25")
    assert (about.low, about.high) == (3705.0, 6175.0) and about.stated == ("4,940", "25 %")
    assert about.beyond(3705.0) == 0 and about.beyond(6200.0) == 25.0
    assert about.beyond(3700.0) == 5.0 and about.words() == "3705 to 6175"
    near = cr.within("0.78", by="0.08")
    assert near.low == pytest.approx(0.70) and near.high == pytest.approx(0.86)
    assert cr.between("28", "37").words() == "28 to 37"
    assert cr.at_most("0.10").words() == "at most 0.1" and cr.at_most("0").beyond(-3.0) == 0
    assert cr.at_least("0.95").words() == "at least 0.95"
    assert cr.at_least("0.95").beyond(0.9) == pytest.approx(0.05)
    closed = cr.answered("yes")
    assert (closed.beyond(1.0), closed.beyond(0.0), closed.stated) == (0, 1.0, ("yes",))
    with pytest.raises(ValueError, match="a distance or a share"):
        cr.within("1", by="0.1", percent="10")
    with pytest.raises(ValueError, match="a distance or a share"):
        cr.within("1")


def test_the_reading_of_a_number_is_of_its_mean_against_the_tolerance() -> None:
    """Inside; near, when the mean lies outside by less than the spread between the
    eyes; outside; reported without a tolerance; not measured without a number."""
    band = cr.between("28", "37")
    assert cr.reading(33.0, 2.0, band) == "inside"
    assert cr.reading(28.0, math.nan, band) == "inside" == cr.reading(37.0, 0.0, band)
    assert cr.reading(38.0, 2.0, band) == "near"
    assert cr.reading(39.0, 2.0, band) == "outside" == cr.reading(26.0, 2.0, band)
    assert cr.reading(38.0, math.nan, band) == "outside"
    assert cr.reading(38.0, 2.0, None) == "reported"
    assert (
        cr.reading(math.nan, 2.0, band) == "not measured" == cr.reading(math.nan, 0.0, None)
    )


def test_the_rows_over_eyes_are_means_spreads_and_counts() -> None:
    """A row has the mean of the eyes that have the number, the standard deviation
    between them, the least and the most, and the eyes outside the tolerance, which a
    mean inside it does not show. The spread of a bed between eyes and the quartiles
    of the long axis are taken over the eyes."""
    values = pd.DataFrame(
        {
            "B1.bed1": [30.0, 33.0, 36.0, math.nan],
            "F6.ratio": [0.50, 0.52, 0.99, 0.79],
            "H5.in_the_field_alone": [0.90, 0.92, 0.94, 0.92],
            "H5.largest": [0.96, 0.97, 0.98, 0.97],
            "ring.bed1": [20.0, 25.0, 30.0, 25.0],
            "ring.bed2": [10.0, 10.0, 10.0, 10.0],
            "ring.bed3": [30.0, 25.0, 20.0, 25.0],
            "D2.long_axis_deg": [10.0, 20.0, 40.0, 80.0],
        },
        index=[f"eye {number}" for number in range(4)],
    )
    rows = cr.summarise(values)
    assert list(rows.index) == [row.key for row in cr.ROWS]
    first = rows.loc["B1.bed1"]
    assert (first["mean"], first["sd"], first["n"]) == (33.0, 3.0, 3)
    assert (first["least"], first["most"], first["eyes_outside"]) == (30.0, 36.0, 0)
    assert first["reading"] == "inside" and first["tolerance"] == "28 to 37"
    assert (first["target"], first["unit"], bool(first["beside"])) == ("B1", "mm/mm2", False)

    speed = rows.loc["F6.ratio"]
    assert speed["mean"] == pytest.approx(0.70) and speed["reading"] == "inside"
    assert speed["eyes_outside"] == 3 and speed["n"] == 4
    part = rows.loc["H5.in_the_field_alone"]
    assert part["mean"] == pytest.approx(0.92)
    assert part["sd"] == pytest.approx(math.sqrt(0.0008 / 3))
    assert part["reading"] == "outside" and part["eyes_outside"] == 4
    # the other reading of the same quantity is no part of the target and is not read
    other = rows.loc["H5.largest"]
    assert other["mean"] == pytest.approx(0.97) and bool(other["beside"])
    assert other["reading"] == "reported"

    assert rows.loc["A8.bed1", "mean"] == pytest.approx(np.std([20, 25, 30, 25], ddof=1) / 25)
    assert rows.loc["A8.bed2", "mean"] == 0 and rows.loc["A8.bed1", "n"] == 4
    assert rows.loc["A8.sum", "mean"] == 0 and rows.loc["A8.sum", "reading"] == "reported"
    assert math.isnan(rows.loc["A8.bed1", "sd"])
    axis = rows.loc["D2.long_axis_iqr"]
    assert axis["mean"] == pytest.approx(32.5) and axis["reading"] == "outside"
    assert rows.loc["A1.bed1", "reading"] == "not measured" and rows.loc["A1.bed1", "n"] == 0

    assert cr.over_eyes(values.iloc[:1]) == pytest.approx(
        {key: math.nan for key in cr.OVER_EYES}, nan_ok=True
    )
    of_two = cr.summarise(values, ("B1", "D1"), {"D1.mean": (0.27, 300), "D1.sd": (0.2, 300)})
    assert list(of_two.index) == ["B1.bed1", "D1.mean", "D1.sd"]
    assert (of_two.loc["D1.mean", "mean"], of_two.loc["D1.mean", "n"]) == (0.27, 300)
    assert of_two.loc["D1.mean", "reading"] == "inside"
    assert of_two.loc["D1.sd", "reading"] == "outside"


def test_where_a_bed_falls_below_a_share_of_its_plateau() -> None:
    """The intermediate bed in rings of half a millimetre, against a plateau of 20 mm
    per mm2: it passes 26 % between the rings at 4.25 and 4.75 mm and 10 % between
    those at 4.75 and 5.25 mm, in proportion."""
    profile = {
        "outward.3.5-4": 10.0,
        "outward.4-4.5": 6.0,
        "outward.4.5-5": 4.0,
        "outward.5-5.5": 1.0,
        "outward.5.5-6": math.nan,
        "C7.bed2": 3.0,
    }
    found = cr.falls_below(profile, 20.0)
    assert found == pytest.approx(
        {
            "C3.below26": 4.45,
            "C3.below10": 4.75 + 0.5 * 2 / 3,
            "C3.followed_to": 5.5,
            "C3.share.4.5-5": 0.2,
            "C3.share.6-6.5": math.nan,
            "C3.share.7.5-8": math.nan,
        },
        nan_ok=True,
    )
    high = cr.falls_below({"outward.3.5-4": 10.0, "outward.4-4.5": 6.0}, 20.0)
    assert math.isnan(high["C3.below26"]) and math.isnan(high["C3.below10"])
    for nothing in (cr.falls_below({}, 20.0), cr.falls_below(profile, math.nan)):
        assert set(nothing) == set(found) and all(math.isnan(v) for v in nothing.values())
    assert math.isnan(cr.falls_below(profile, 0.0)["C3.below10"])


# ----------------------------------------------------------------------------
# the reach of two builds, and a picture
# ----------------------------------------------------------------------------
def test_the_reach_is_the_farthest_piece_that_two_builds_do_not_share() -> None:
    """Two builds of a field of 1 mm with a margin of 0.1 mm, drawn by hand. They share
    a capillary and a drawn artery. The default build alone has a capillary 0.1 mm
    inside the edge of what is saved; a capillary 0.25 mm inside has another lumen in
    the two; and the smaller build alone has a capillary of the nerve fibre layer
    0.05 mm inside. With a halo of 0.6 mm the rules reached 0.85 mm."""
    thin, wide = 0.003, 0.004
    shared: list[Vessel] = [
        ((-0.3, 0.0), (0.3, 0.0), CAPILLARY, SUPERFICIAL, thin),
        ((0.0, -0.4), (0.0, 0.4), KEPT, SUPERFICIAL, 0.020),
        ((-0.2, 0.3), (0.2, 0.3), RADIAL, NFL_BED, thin),
    ]
    default = by_hand(
        [
            *shared,
            ((0.5, 0.1), (0.5, 0.2), CAPILLARY, SUPERFICIAL, thin),
            ((0.1, -0.35), (0.3, -0.35), CAPILLARY, DEEP, thin),
        ]
    )
    less = by_hand(
        [
            *shared,
            ((0.1, -0.35), (0.3, -0.35), CAPILLARY, DEEP, wide),
            ((-0.55, 0.1), (-0.55, 0.3), RADIAL, NFL_BED, thin),
        ]
    )
    found = cr.reach(less, default, 0.6)
    assert found == pytest.approx(
        {
            "beds.without": 1,
            "beds.another_lumen": 1,
            "beds.reach_mm": 0.6 + 0.25,
            "nerve_fibre_bed.without": 1,
            "nerve_fibre_bed.another_lumen": 0,
            "nerve_fibre_bed.reach_mm": 0.6 + 0.05,
            "drawn.without": 0,
            "drawn.another_lumen": 0,
            "drawn.reach_mm": math.nan,
            "reach_mm": 0.85,
        },
        nan_ok=True,
    )
    same = cr.reach(default, default, 0.6)
    assert math.isnan(same["reach_mm"]) and same["beds.without"] == 0
    assert same["beds.another_lumen"] == same["drawn.without"] == 0
    # a piece is the same piece whichever of its ends is written first
    turned = by_hand(
        [(end, start, role, bed, radius) for start, end, role, bed, radius in shared]
    )
    assert math.isnan(cr.reach(turned, by_hand(shared), 0.6)["reach_mm"])
    with pytest.raises(ValueError, match="two builds of one field"):
        cr.reach(by_hand(shared, side=1.2), default, 0.6)


def test_a_reach_that_comes_near_the_halo_of_a_field_is_a_reason_to_raise_it() -> None:
    """The summary gives the largest reach with its field, and how much more the halo
    is with which a field is built by default. Where the reach comes within 0.1 mm of
    that halo, or passes it, the summary says that this is a reason to raise the halo,
    and where it leaves more room it does not. Held on a table of two builds that is
    written by hand, with the reach of 1.083 mm that the fields of eight eyes gave:
    against a halo of 1.5 mm and of 1.19 mm nothing is said, against one of 1.18 mm
    and of 1.0 mm it is; and where no field differs, every reach is under the halo of
    the second builds."""
    field = "4 mm at (0.5, 0)"
    cost = pd.DataFrame(
        {
            "eye": [2001, 2005],
            "field": [field] * 2,
            "table": [cr.STEMS] * 2,
            "beds.without": [12, 0],
            "nerve_fibre_bed.without": [3, 4],
            "drawn.without": [0, 0],
            "reach_mm": [1.083, 0.949],
            "beds.reach_mm": [0.823, math.nan],
            "nerve_fibre_bed.reach_mm": [1.083, 0.949],
            "drawn.reach_mm": [math.nan, math.nan],
            "seconds": [14.0, 15.0],
            "pieces": [250_000, 260_000],
        }
    )
    assert cr.ROOM_TO_SPARE == 0.1
    to_raise = "is a reason to raise that halo"
    for default, said in ((1.5, False), (1.19, False), (1.18, True), (1.0, True)):
        settings = {"reach_halo": cr.REACH_HALO, "default_halo": default}
        told = "\n".join(cr._reach_and_cost_lines(cost, settings))
        assert f"The largest reach is 1.08 mm ({field}, {cr.STEMS}, eye 2001)." in told
        more = f"{default - 1.083:.3g}"
        assert f"The default halo of {default:g} mm is {more} mm more than that." in told
        assert (to_raise in told) == said, default
        assert (
            f"| {field} | {cr.STEMS} | 2 | 2 | 1.08 | 0.823 | 1.08 | under 0.6 | 15 |" in told
        )

    nothing = cost.assign(
        **{name: math.nan for name in cost.columns if name.endswith("reach_mm")}
    )
    told = "\n".join(cr._reach_and_cost_lines(nothing, {"reach_halo": cr.REACH_HALO}))
    assert "No field differs: every reach is under 0.6 mm." in told
    assert to_raise not in told and "The largest reach" not in told


def test_a_picture_is_the_lumens_of_the_chosen_bed_labels() -> None:
    """A field of 1 mm at 10 um per pixel, with a superficial vessel of 30 um that runs
    along y = 0.205 mm and a deep one that runs along x = -0.205 mm: each stands in the
    picture of its bed label alone, three pixels wide, row 0 superior."""
    net = by_hand(
        [
            ((-0.3, 0.205), (0.3, 0.205), CAPILLARY, SUPERFICIAL, 0.015),
            ((-0.205, -0.3), (-0.205, 0.1), CAPILLARY, DEEP, 0.015),
        ]
    )
    superficial = cr.picture(net, cr.PICTURES["superficial"], um_per_pixel=10.0)
    deep = cr.picture(net, cr.PICTURES["deep"], um_per_pixel=10.0)
    assert superficial.shape == deep.shape == (100, 100)
    assert superficial.dtype == np.uint8 and set(np.unique(superficial)) == {0, 255}
    rows, columns = np.nonzero(superficial)
    assert set(rows) == {28, 29, 30} and (superficial[28:31, 21:79] == 255).all()
    assert columns.min() in (18, 19, 20) and columns.max() in (79, 80, 81)
    rows, columns = np.nonzero(deep)
    assert set(columns) == {28, 29, 30} and (deep[41:79, 28:31] == 255).all()
    assert rows.min() in (38, 39, 40) and rows.max() in (79, 80, 81)
    both = cr.picture(net, (SUPERFICIAL, DEEP), um_per_pixel=10.0)
    np.testing.assert_array_equal(both, np.maximum(superficial, deep))
    assert not cr.picture(net, (NFL_BED,), um_per_pixel=10.0).any()
    assert cr.picture(net, cr.PICTURES["deep"]).shape == (333, 333)


# ----------------------------------------------------------------------------
# what the command is given
# ----------------------------------------------------------------------------
def test_the_report_of_a_measurement_is_read_by_target(tmp_path: Path) -> None:
    """The rows of the report of the second measurement stand under the targets that
    they measure, in the words of that report; what is no such report is refused."""
    path = tmp_path / "report.json"
    table = [
        {
            "number": 44,
            "quantity": "band at the zone",
            "combined": "33.6 ± 2.5",
            "verdict": "ok",
        },
        {"number": 72, "quantity": "lumens through lumens", "combined": "6 of 623"},
        {"number": 500, "quantity": "of no target", "combined": "1"},
    ]
    path.write_text(json.dumps({"table": table}), encoding="utf-8")
    found = cr.second_measurement(path)
    assert set(found) == set(cr.SECOND_MEASUREMENT)
    assert found["B1"] == [
        {"quantity": "band at the zone", "measured": "33.6 ± 2.5", "verdict": "ok"}
    ]
    through = {"quantity": "lumens through lumens", "measured": "6 of 623", "verdict": ""}
    assert found["G4"] == [through] == found["H1"] and found["A1"] == []

    for text in ("no JSON", json.dumps({"rows": []}), json.dumps({"table": [{"n": 1}]})):
        path.write_text(text, encoding="utf-8")
        with pytest.raises(ValueError, match="is not the report of a measurement"):
            cr.second_measurement(path)
    with pytest.raises(ValueError, match="is not the report of a measurement"):
        cr.second_measurement(tmp_path / "nothing.json")


def test_what_the_command_cannot_run_is_a_usage_error(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Seeds and fields that are none, a field that does not lie on the fine mesh on
    which the beds are grown, a directory without a network, a file that is no report,
    an output directory that cannot take files and one that holds an earlier run are
    refused before an eye is grown, each with what is wrong."""

    def no_eye(seed: int) -> Eye:
        pytest.fail(f"the eye of seed {seed} is grown")

    monkeypatch.setattr(cr, "grown", no_eye)
    empty = tmp_path / "empty"
    empty.mkdir()
    no_report = tmp_path / "no_report.json"
    no_report.write_text("{}", encoding="utf-8")
    out = ["--output-dir", str(tmp_path / "out")]
    wrong = {
        ("--seeds", "eleven"): "eleven",
        ("--seeds", "3-1"): "3-1",
        ("--field", "0,0"): "A field is X,Y,SIDE",
        ("--field", "0,0,wide"): "A field is X,Y,SIDE",
        ("--field", "0,0,-1"): "a side above 0",
        ("--field=nan,0,1"): "two finite numbers",
        ("--field", "0,0,40"): "A field of 40.0 mm at (0.0, 0.0) with its margin",
        ("--field", "2.4,0,12"): "does not lie on the finely meshed part of the retina",
        ("--field", "0,0,1", "--field", "9,0,3"): "A field of 3.0 mm at (9.0, 0.0)",
        ("--networks", str(empty)): "holds no network of the exchange format",
        ("--measured", str(no_report)): "is not the report of a measurement",
        ("--pictures", "-1"): "-1",
    }
    for arguments, message in wrong.items():
        given = [arguments] if isinstance(arguments, str) else list(arguments)
        result = CliRunner().invoke(cr.main, [*given, *out])
        assert result.exit_code == 2, (arguments, result.output)
        assert message in result.output and "Usage:" in result.output, arguments
    assert not (tmp_path / "out").exists()

    # an output directory that cannot take files: a file, and a directory below one
    a_file = tmp_path / "a_file"
    a_file.write_text("no directory", encoding="utf-8")
    for no_directory in (a_file, a_file / "below"):
        result = CliRunner().invoke(cr.main, ["--output-dir", str(no_directory)])
        assert result.exit_code == 2, result.output
        assert f"The output directory {no_directory} cannot be made or written" in (
            result.output
        )
    assert a_file.read_text(encoding="utf-8") == "no directory"
    with pytest.raises(ValueError, match="cannot be made or written to"):
        cr.evaluate(a_file / "below", seeds=())
    if os.name == "posix" and os.geteuid() != 0:
        locked = tmp_path / "locked"
        locked.mkdir(mode=0o500)
        result = CliRunner().invoke(cr.main, ["--output-dir", str(locked)])
        assert result.exit_code == 2 and "cannot be made or written to" in result.output

    # a directory that holds what an earlier run left, unless the run goes on with it
    for left in ("summary.md", "networks", "pictures", "report.json"):
        earlier = tmp_path / f"earlier_{left}"
        earlier.mkdir()
        (earlier / left).mkdir() if "." not in left else (earlier / left).write_text("")
        result = CliRunner().invoke(cr.main, ["--output-dir", str(earlier)])
        assert result.exit_code == 2, result.output
        assert f"holds what an earlier run of the report left ({left})" in result.output
        assert "--resume" in result.output
        assert cr.prepared_directory(earlier, resume=True) == earlier
    # a directory that holds other files is taken, and so is a new one below new ones
    other = tmp_path / "other"
    other.mkdir()
    (other / "notes.txt").write_text("mine", encoding="utf-8")
    assert cr.prepared_directory(other) == other
    new = tmp_path / "new" / "below"
    assert cr.prepared_directory(new) == new and new.is_dir() and not any(new.iterdir())
    assert cr.DEFAULT_DIRECTORY == "vnv_capillary_report"
    (default,) = (option for option in cr.main.params if option.name == "output_dir")
    assert default.default == cr.DEFAULT_DIRECTORY

    with pytest.raises(ValueError, match="holds no network of the exchange format"):
        cr.network_names(empty)
    for rules in ((), ("every twig",), (cr.EVERY_ROW, "every twig")):
        with pytest.raises(ValueError, match="The rules for what a network draws are"):
            cr.evaluate(seeds=(), tables=rules, zone_eyes=0)
    nothing = cr.evaluate(seeds=(), zone_eyes=0)
    assert nothing.values.empty and not nothing.summaries and not nothing.pictures
    assert "## 2. The eyes of the package" in cr.summary_markdown(nothing)


def test_the_functions_of_the_report_refuse_in_words_what_they_cannot_use(
    tmp_path: Path,
) -> None:
    """What is no eye, no network, no table of values, no run, no field and no seed is
    refused with a ``ValueError`` that says what was asked for, where Python would
    otherwise say that a tuple has no attribute or divide by zero; and a picture is
    drawn of bed labels that the format has, at a pixel size above 0."""
    net = by_hand([((-0.3, 0.0), (0.3, 0.0), CAPILLARY, SUPERFICIAL, 0.003)])
    parts = (pd.DataFrame(), pd.DataFrame(), dict(net.meta), {})
    not_an_eye: list[Any] = [None, ({"seed": 1},), ("state", "table"), ({}, None)]
    for no_eye in not_an_eye:
        with pytest.raises(ValueError, match="An eye of the report is its growth state"):
            cr.build(no_eye, (0.0, 0.0), 1.0)
        with pytest.raises(ValueError, match="An eye of the report is its growth state"):
            cr.cost_in_a_process(no_eye, (0.0, 0.0), 1.0)
    for no_network in (parts, None, "a network"):
        with pytest.raises(ValueError, match="measures a network of the exchange format"):
            cr.measure(no_network)  # type: ignore[arg-type]
        with pytest.raises(ValueError, match="A picture is drawn of a network"):
            cr.picture(no_network, [SUPERFICIAL])  # type: ignore[arg-type]
        with pytest.raises(ValueError, match="The reach is taken on two networks"):
            cr.reach(net, no_network, 0.6)  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="node table of the eye of a network is a DataFrame"):
        cr.measure(net, "the table")  # type: ignore[arg-type]
    for no_halo in ("x", -0.1, math.inf, None, True):
        with pytest.raises(ValueError, match="a distance from 0 mm up"):
            cr.reach(net, net, no_halo)  # type: ignore[arg-type]
    no_labels: list[Any] = [[9], [-1], [SUPERFICIAL, 5], [], 1, ["deep"], [1.5]]
    for no_label in no_labels:
        with pytest.raises(ValueError, match="bed labels of a picture are some of"):
            cr.picture(net, no_label)
    for no_size in (0, 0.0, -3.0, math.nan, math.inf, "3", None, True):
        with pytest.raises(ValueError, match="A pixel of a picture has a size above 0 um"):
            cr.picture(net, [SUPERFICIAL], um_per_pixel=no_size)  # type: ignore[arg-type]
    assert cr.picture(net, (NFL_BED, SUPERFICIAL, 4), um_per_pixel=10).shape == (100, 100)

    for no_table in (None, {"A1.bed1": [1.0]}, [1.0]):
        with pytest.raises(ValueError, match="taken of a table of values, a DataFrame"):
            cr.summarise(no_table)  # type: ignore[arg-type]
    assert len(cr.summarise(pd.DataFrame())) == len(cr.ROWS)
    for no_run in (None, {}, "summary"):
        with pytest.raises(ValueError, match="written of what a run found"):
            cr.write_report(no_run, tmp_path / "not_written")  # type: ignore[arg-type]
        with pytest.raises(ValueError, match="written of what a run found"):
            cr.summary_markdown(no_run)  # type: ignore[arg-type]
    assert not (tmp_path / "not_written").exists()

    no_fields: list[Any] = [[(0, 0, 1)], ["0,0,1"], [cr.FOVEA, None], cr.FOVEA.name]
    for no_field in no_fields:
        with pytest.raises(ValueError, match="The fields of a run are given as"):
            cr.evaluate(seeds=(), fields=no_field, zone_eyes=0)
        with pytest.raises(ValueError, match="away from the fovea are given as"):
            cr.evaluate(seeds=(), far_fields=no_field, zone_eyes=0)
    # one field alone is a field
    assert cr.evaluate(seeds=(), fields=cr.FOVEA, zone_eyes=0).settings["fields"] == [
        cr.FOVEA.name
    ]
    for no_seeds in ("11", b"11", 11, [1.5], ["11"], None):
        with pytest.raises(ValueError, match="given by their seeds, whole numbers"):
            cr.evaluate(seeds=no_seeds, zone_eyes=0)  # type: ignore[arg-type]
    assert cr.evaluate(seeds=np.array([], dtype=int), zone_eyes=0).settings["seeds"] == []
    # a field off the fine mesh is refused where the run grows its eyes itself
    far_out = cr.field_of("0,0,40")
    with pytest.raises(ValueError, match="does not lie on the finely meshed part"):
        cr.evaluate(seeds=(), fields=(far_out,), zone_eyes=0)
    with pytest.raises(ValueError, match="does not lie on the finely meshed part"):
        cr.on_the_fine_mesh([cr.FOVEA, far_out])
    cr.on_the_fine_mesh([*cr.FIELDS, *cr.FAR_FIELDS, cr.field_of("0,0,12")])


def test_a_report_takes_no_network_that_was_built_with_side_trees(tmp_path: Path) -> None:
    """The rows of a report were set on beds without side trees. A directory that holds a
    network whose description says that it has them is refused by the name of that network, on
    the command line and by ``evaluate``, before anything is measured or written. A network
    without them is taken, and so is one whose entry is empty; a description that cannot be
    read is left to the door of the format."""
    for name, said in {
        "a_plain": '{"seed": 1}',
        "b_with_none": '{"seed": 1, "side_trees": {}}',
        "c_broken": '{"seed": 1',
    }.items():
        (tmp_path / f"{name}_nodes.parquet").write_bytes(b"")
        (tmp_path / f"{name}.json").write_text(said, encoding="utf-8")
    (tmp_path / "d_without_nodes_nodes.parquet").write_bytes(b"")
    taken = ["a_plain", "b_with_none", "c_broken", "d_without_nodes"]
    assert cr.network_names(tmp_path) == taken

    (tmp_path / "with_them_nodes.parquet").write_bytes(b"")
    said = '{"seed": 1, "side_trees": {"forest": {"trees": 3}}}'
    (tmp_path / "with_them.json").write_text(said, encoding="utf-8")
    message = "The network with_them of .* was built with side trees"
    with pytest.raises(ValueError, match=message):
        cr.network_names(tmp_path)
    with pytest.raises(ValueError, match=message):
        cr.evaluate(seeds=(), networks=tmp_path, zone_eyes=0)
    out = tmp_path / "report"
    asked = ["--networks", str(tmp_path), "--output-dir", str(out), "--seeds", "1"]
    result = CliRunner().invoke(cr.main, asked)
    assert result.exit_code == 2 and "was built with side trees" in result.output
    assert not out.exists()


def test_a_field_is_a_square_at_a_point_or_on_the_nerve_head() -> None:
    """A field of the command line shows every target; one of the report stands at a
    point or on the nerve head of the eye that it is built of."""
    named = cr.field_of(" -4.24, 4.24 ,3 ")
    assert (named.name, named.centre, named.side) == (
        "3 mm at (-4.24, 4.24)",
        (-4.24, 4.24),
        3.0,
    )
    assert named.shows == tuple(ca.TARGETS)
    anatomy = {"disc": np.array([4.4, 0.3]), "fovea": (0.0, 0.0)}
    assert cr.DISC.centre_of(anatomy) == (4.4, 0.3)
    assert cr.NASAL.centre_of(anatomy) == (0.5, 0.0) and cr.NASAL.side == 4.0
    assert cr.FIELDS == (cr.FOVEA, cr.NASAL) and cr.FOVEA.side == 3.0
    assert cr.FAR_FIELDS == (cr.WIDE, cr.DISC, cr.TEMPORAL)
    with pytest.raises(ValueError, match="at a point .x, y. in mm or at 'disc'"):
        cr.Field("of the macula", "macula", 3.0, ()).centre_of(anatomy)


# ----------------------------------------------------------------------------
# the networks on which the pattern was measured
# ----------------------------------------------------------------------------
def test_a_reference_network_is_given_in_the_format_and_measured(tmp_path: Path) -> None:
    """With the reference files: the network that the generator of the pattern saved
    for one eye is written in the exchange format, with the layers of that eye, and
    the functions of the report measure it as a field of 3 mm at the fovea."""
    if sources.missing():
        pytest.skip("the reference networks of the pattern are not cached")
    seed = sources.EYES[1]
    written = convert.as_networks(tmp_path, [seed], say=lambda line: None)
    assert [path.name for path in written] == [f"eye{seed}_{sources.FIELD}"]
    assert cr.network_names(tmp_path) == [f"eye{seed}_{sources.FIELD}"]
    net = ca.load(written[0])
    assert (net.centre, net.side, net.meta["seed"]) == ((0.0, 0.0), 3.0, seed)
    # a strand is a vessel between two junctions: where two made pieces meet and
    # nothing else stands, the vessel goes on in one strand, and the pieces of a
    # strand hang together through such nodes
    made = np.flatnonzero(net.made)
    assert (net.strand[made] >= 0).all() and (net.strand[net.drawn] == -1).all()
    ends = np.concatenate([net.a[made], net.b[made]])
    strand = np.concatenate([net.strand[made], net.strand[made]])
    goes_on = (np.bincount(ends, minlength=net.node_count) == 2) & ~net.touched(net.drawn)
    order = np.argsort(ends, kind="stable")
    pairs = strand[order][goes_on[ends[order]]].reshape(-1, 2)
    assert len(pairs) > 50_000 and (pairs[:, 0] == pairs[:, 1]).all()
    pieces = np.bincount(net.strand[made])
    joints = np.bincount(pairs[:, 0], minlength=len(pieces))
    assert (pieces > 0).all() and (joints >= pieces - 1).all()
    found = cr.measure(net)
    assert "what a network keeps of the node table" in found.refused
    for key in ("ring.bed1", "D2.area_mm2", "E4.per_mm2", "H5.largest", "I1.within_20um"):
        assert math.isfinite(found.values[key]), key
    # what the second measurement found to be none in every field, the package finds none
    for name in ("blind_ends", "islands", "on_no_way", "arteries_only", "veins_only"):
        assert found.values[f"H9.{name}"] == 0, name
