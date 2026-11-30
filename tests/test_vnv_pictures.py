"""The commands that make pictures of a model: contact sheets and the growth animation.

The default model is run with a coarse plexus, an eye in about a second. Nothing is
downloaded: what needs the HRF data is skipped when the data is not cached, and the
sheets of the default model are also made without any.
"""

import json
import urllib.error
from pathlib import Path
from typing import Any, Dict, List, Tuple

import numpy as np
import pandas as pd
import pytest
import yaml
from click.testing import CliRunner
from PIL import Image

from vivarium_eye_vessels.retina import ARTERY, VEIN, network, plexus
from vivarium_eye_vessels.vnv import animate, contact_sheet
from vivarium_eye_vessels.vnv import observation as obs
from vivarium_eye_vessels.vnv import reference_data, simulation

# mm between tissue sites: about a quarter of the sites of the default plexus
COARSE_PLEXUS = {"h": 0.4, "h_macula": 0.3, "h_coarse": 1.0}


@pytest.fixture(scope="module")
def coarse_spec(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """The default model specification with a plexus of few sites."""
    known = set(plexus.PARAMS)
    assert set(COARSE_PLEXUS) <= known, "the engine no longer has these parameters"
    spec = yaml.safe_load(simulation.DEFAULT_SPEC.read_text())
    spec["configuration"]["retinal_vasculature"]["plexus"].update(COARSE_PLEXUS)
    path = tmp_path_factory.mktemp("specification") / "coarse.yaml"
    path.write_text(yaml.safe_dump(spec))
    return path


def without_reference_data(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """An empty cache and no network."""

    def unreachable(*args: object, **kwargs: object) -> None:
        raise urllib.error.URLError("no route to host")

    monkeypatch.setenv("VEV_DATA_DIR", str(tmp_path / "empty_cache"))
    monkeypatch.setattr(reference_data.urllib.request, "urlopen", unreachable)


def cached_hrf() -> None:
    try:
        reference_data.fetch_hrf_masks(download=False)
        reference_data.fetch_hrf_av_labels(download=False)
    except reference_data.ReferenceDataUnavailable as error:
        pytest.skip(f"not cached: {error}")


def sheet(path: Path) -> np.ndarray:
    with Image.open(path) as image:
        return np.array(image.convert("RGB"))


def cell(image: np.ndarray, row: int, column: int) -> np.ndarray:
    """The picture in one cell of a sheet."""
    left, top = contact_sheet.picture_corner(row, column)
    height, width = obs.WORKING_SHAPE
    return image[top : top + height, left : left + width]


def as_rgb(picture: np.ndarray) -> np.ndarray:
    return picture if picture.ndim == 3 else np.repeat(picture[:, :, None], 3, axis=2)


# ----------------------------------------------------------------------------
# which model
# ----------------------------------------------------------------------------
def test_a_specification_without_the_vasculature_is_refused(tmp_path: Path) -> None:
    spec = yaml.safe_load(simulation.DEFAULT_SPEC.read_text())
    spec["components"] = {}
    path = tmp_path / "no_vasculature.yaml"
    path.write_text(yaml.safe_dump(spec))
    with pytest.raises(ValueError, match="no RetinalVasculature"):
        contact_sheet.contact_sheet(path, [3], ["03_h"], tmp_path / "sheets")
    with pytest.raises(ValueError, match="no RetinalVasculature"):
        animate.growth_frames(path, max_steps=2)


# ----------------------------------------------------------------------------
# sheets
# ----------------------------------------------------------------------------
def test_a_sheet_holds_its_pictures_pixel_for_pixel(tmp_path: Path) -> None:
    rng = np.random.default_rng(0)
    fov = obs.working_fov("07_h", "analytic")

    def speckle() -> np.ndarray:
        return rng.random(obs.WORKING_SHAPE) < 0.3  # single pixels: lost by any resampling

    grey = [obs.to_display(speckle() & fov, fov) for _ in range(3)]
    colour = [obs.av_display(speckle() & fov, speckle() & fov, fov) for _ in range(2)]
    rows = [
        [(f"black and white {k}", picture) for k, picture in enumerate(grey)],
        [(f"colour {k}", picture) for k, picture in enumerate(colour)],
    ]
    path = tmp_path / "sheet.png"
    contact_sheet.write_sheet(path, "A heading " * 40, rows)

    image = sheet(path)
    width, height = contact_sheet.sheet_size(2, 3)
    assert image.shape == (height, width, 3)
    for column, picture in enumerate(grey):
        assert np.array_equal(cell(image, 0, column), as_rgb(picture))
    for column, picture in enumerate(colour):
        assert np.array_equal(cell(image, 1, column), picture)
    assert (cell(image, 1, 2) == 255).all()  # the cell without a picture is left white
    assert (image[-contact_sheet.MARGIN :] == 255).all()
    left, top = contact_sheet.picture_corner(0, 0)
    assert (
        image[top - contact_sheet.TITLE_HEIGHT : top, left : left + 400] < 128
    ).any()  # a title

    with pytest.raises(ValueError, match="A picture of a sheet"):
        contact_sheet.write_sheet(path, "heading", [[("small", grey[0][:100])]])


def test_contact_sheets_of_the_default_model_need_no_reference_data(
    coarse_spec: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    without_reference_data(tmp_path, monkeypatch)
    grown: List[Dict[str, Any]] = []
    grow = contact_sheet.simulated_eye

    def grow_and_keep(*arguments: Any) -> Dict[str, Any]:
        grown.append(grow(*arguments))
        return grown[-1]

    monkeypatch.setattr(contact_sheet, "simulated_eye", grow_and_keep)
    output = tmp_path / "sheets"
    arguments = [str(coarse_spec), "--seeds", "3,4", "--frames", "07_h,02_h"]
    result = CliRunner().invoke(contact_sheet.main, arguments + ["--output-dir", str(output)])
    assert result.exit_code == 0, result.output
    assert "drawn without the expert masks" in result.output
    assert sorted(path.name for path in output.iterdir()) == [
        "contact_sheet.json",
        "contact_sheet.png",
        "contact_sheet_av.png",
    ]

    record = json.loads((output / "contact_sheet.json").read_text())
    assert record["model_spec"] == "coarse.yaml" and record["field_of_view"] == "analytic"
    assert record["um_per_working_px"] == pytest.approx(20.8)
    assert record["observation_parameters"] == obs.PARAMS
    assert record["sheets"] == ["contact_sheet.png", "contact_sheet_av.png"]
    eyes = record["eyes"]
    assert [(eye["seed"], eye["frame"], eye["disc_on_right"]) for eye in eyes] == [
        (3, "07_h", True),
        (4, "02_h", False),
    ]
    for eye in eyes:
        assert eye["vessel_nodes"] > 100 and eye["vessel_length_mm"] > 100
        assert 0.0 < eye["area_density"] < 0.5 and 0.0 < eye["artery_area_share"] < 1.0
        assert eye["labeller_seed"] == eye["seed"]
        assert "real_area_density" not in eye and "images" not in eye

    # one row of simulated eyes, each the rendering of its seed in its frame
    black, colour = sheet(output / "contact_sheet.png"), sheet(
        output / "contact_sheet_av.png"
    )
    width, height = contact_sheet.sheet_size(1, 2)
    assert black.shape == colour.shape == (height, width, 3)
    for column, eye in enumerate(grown):
        images = eye["images"]
        assert (eye["seed"], eye["frame"]) == (eyes[column]["seed"], eyes[column]["frame"])
        assert np.array_equal(images["fov"], obs.working_fov(eye["frame"], "analytic"))
        assert images["all"].any() and not (images["all"] & ~images["fov"]).any()
        assert np.array_equal(
            cell(black, 0, column), as_rgb(obs.to_display(images["all"], images["fov"]))
        )
        assert np.array_equal(
            cell(colour, 0, column),
            obs.av_display(images["artery"], images["vein"], images["fov"]),
        )
        # the coloured sheet shows what the model grew, every vessel by its true kind:
        # no labeller has coloured it, and green is only where an artery lies on a vein
        assert set(images) == {"all", "artery", "vein", "fov"}
        green = (cell(colour, 0, column) == obs.BOTH_RGB).all(axis=2)
        assert np.array_equal(green, images["artery"] & images["vein"])
    assert not np.array_equal(cell(black, 0, 0), cell(black, 0, 1))


def test_contact_sheet_shows_the_expert_masks_of_the_same_photographs(
    coarse_spec: Path, tmp_path: Path
) -> None:
    cached_hrf()
    record = contact_sheet.contact_sheet(coarse_spec, [3], ["12_h"], tmp_path)
    eye = record["eyes"][0]
    assert 0.07 < eye["real_area_density"] < 0.15
    assert 0.4 < eye["real_artery_area_share"] < 0.6
    assert json.loads((tmp_path / "contact_sheet.json").read_text()) == record

    fov = obs.working_fov("12_h")
    black, colour = sheet(tmp_path / "contact_sheet.png"), sheet(
        tmp_path / "contact_sheet_av.png"
    )
    width, height = contact_sheet.sheet_size(2, 1)
    assert black.shape == colour.shape == (height, width, 3)
    mask = obs.real_mask("12_h", download=False) & fov
    assert np.array_equal(cell(black, 1, 0), as_rgb(obs.to_display(mask, fov)))
    artery, vein = (tree & fov for tree in obs.real_artery_vein("12_h", download=False))
    assert np.array_equal(cell(colour, 1, 0), obs.av_display(artery, vein, fov))
    # the simulated eye above it is under the same field of view
    outside = cell(black, 1, 0) == obs.OUTSIDE_FIELD_GREY
    assert np.array_equal(cell(black, 0, 0) == obs.OUTSIDE_FIELD_GREY, outside)


def test_an_unknown_frame_is_refused_before_anything_is_grown(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="Unknown frame"):
        contact_sheet.contact_sheet(tmp_path / "no_such_spec.yaml", [3], ["16_h"], tmp_path)
    assert list(tmp_path.iterdir()) == []


def test_contact_sheet_command_draws_the_default_model_unless_told_otherwise(
    coarse_spec: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    calls: List[Tuple[Any, ...]] = []

    def drawn(*arguments: Any) -> Dict[str, Any]:
        calls.append(arguments)
        return {"sheets": ["contact_sheet.png", "contact_sheet_av.png"]}

    monkeypatch.setattr(contact_sheet, "contact_sheet", drawn)
    runner = CliRunner()
    result = runner.invoke(contact_sheet.main, ["--output-dir", str(tmp_path)])
    assert result.exit_code == 0, result.output
    assert "contact_sheet_av.png" in result.output
    arguments = [str(coarse_spec), "--seeds", "1,2", "--frames", "05_h"]
    result = runner.invoke(contact_sheet.main, arguments + ["--output-dir", str(tmp_path)])
    assert result.exit_code == 0, result.output

    assert calls == [
        (
            simulation.DEFAULT_SPEC,
            [11, 202, 909, 4242],
            ["03_h", "06_h", "09_h", "14_h"],
            tmp_path,
        ),
        (coarse_spec, [1, 2], ["05_h"], tmp_path),
    ]


# ----------------------------------------------------------------------------
# the growth animation
# ----------------------------------------------------------------------------
def straight(
    start: Tuple[float, float], end: Tuple[float, float], vtype: int
) -> pd.DataFrame:
    """A wide straight vessel (mm) as a node table."""
    along = np.linspace(0.0, 1.0, 11)
    return pd.DataFrame(
        {
            "x": start[0] + along * (end[0] - start[0]),
            "y": start[1] + along * (end[1] - start[1]),
            "z": 0.0,
            "parent": np.arange(len(along)) - 1,
            "radius": 0.25,
            "vtype": vtype,
            "layer": 0,
            "link": -1,
        }
    )


def two_vessels() -> pd.DataFrame:
    artery = straight((-6.0, 4.0), (6.0, 4.0), ARTERY)
    vein = straight((-6.0, -4.0), (6.0, -4.0), VEIN)
    vein["parent"] = np.where(vein["parent"] >= 0, vein["parent"] + len(artery), -1)
    vein.index = vein.index + len(artery)
    nodes = pd.concat([artery, vein])
    nodes.attrs["anat"] = {"disc": [4.7, 0.5], "disc_radius": 0.85, "fovea": [0.0, 0.0]}
    return nodes


def channels(image: Image.Image) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Red, green and blue of a frame, without the corner that holds the legend.

    The corner is taken generously: where the legend's letters fall depends on the font
    rasteriser, by a few pixels from one installation to the next.
    """
    pixels = np.asarray(image, dtype=int).copy()
    height, width = pixels.shape[:2]
    pixels[: height // 6, -(2 * width) // 5 :] = 255
    return pixels[:, :, 0], pixels[:, :, 1], pixels[:, :, 2]


def reddish(image: Image.Image) -> np.ndarray:
    red, green, blue = channels(image)
    return (red > 180) & (green < 130) & (blue < 130)


def bluish(image: Image.Image) -> np.ndarray:
    red, green, blue = channels(image)
    return (blue > 170) & (red < 110)


def greyish(image: Image.Image) -> np.ndarray:
    """Neither white nor coloured: tissue dots, landmarks and captions."""
    red, green, blue = channels(image)
    return (np.maximum(red, blue) < 250) & (abs(red - green) < 12) & (abs(green - blue) < 12)


def test_the_view_is_centred_on_the_field_of_a_fundus_photograph() -> None:
    x, y, radius = animate.camera_field()
    # the photographs are centred a little above the fovea
    assert abs(x) < 0.5 and 0.0 < y < 1.0
    assert 2 * radius == pytest.approx(17.0, abs=0.1)  # mm: 3260 px of 5.2 um
    assert radius < animate.DEFAULT_VIEW_MM


def test_a_frame_shows_arteries_veins_and_the_tissue_not_reached_yet() -> None:
    size, view = 200, 10.0
    center_x, center_y, _ = animate.camera_field()

    def pixel(x: float, y: float) -> Tuple[int, int]:
        """Row and column of a place (mm) in the frame."""
        column = (x - (center_x - view)) / (2 * view) * size
        row = ((center_y + view) - y) / (2 * view) * size
        return int(row), int(column)

    # tissue that no vessel has reached, every 0.1 mm of a square of 1 mm
    patch = np.stack(
        np.meshgrid(np.arange(-7.5, -6.5, 0.1), np.arange(-0.5, 0.5, 0.1)), axis=-1
    )
    frame = animate.render_vessel_frame(two_vessels(), 12.0, size, view, patch.reshape(-1, 2))
    assert frame.size == (size, size) and frame.mode == "RGB"
    assert reddish(frame)[pixel(0.0, 4.0)] and not bluish(frame)[pixel(0.0, 4.0)]
    assert bluish(frame)[pixel(0.0, -4.0)] and not reddish(frame)[pixel(0.0, -4.0)]
    # a vessel of 0.5 mm is 5 pixels wide at this magnification, and 12 mm long
    assert reddish(frame).sum() == pytest.approx(5 * 120, rel=0.25)
    assert bluish(frame).sum() == pytest.approx(5 * 120, rel=0.25)
    (top, left), (bottom, right) = pixel(-7.3, 0.2), pixel(-6.8, -0.3)
    assert greyish(frame)[top:bottom, left:right].all()

    anatomy = two_vessels().attrs["anat"]
    before = animate.render_vessel_frame(network.empty_network(anatomy), 0.0, size, view)
    assert reddish(before).sum() == bluish(before).sum() == 0
    assert not greyish(before)[top:bottom, left:right].any()
    assert greyish(before).any()  # landmarks and captions are there from the start
    # the rim of the optic disc: a circle around the place of the disc, which is white
    row, column = pixel(*anatomy["disc"])
    assert not greyish(before)[row, column]
    assert greyish(before)[row - 12 : row + 12, column - 12 : column + 12].any()


def test_growth_frames_follow_development(coarse_spec: Path) -> None:
    frames = animate.growth_frames(
        coarse_spec, seed=3, steps_per_frame=12, max_steps=30, size=240
    )
    assert (
        len(frames) == 4
    )  # before the first step, after 12, 24 and the last of the 30 steps
    assert all(frame.size == (240, 240) for frame in frames)
    vessels = [int(reddish(frame).sum() + bluish(frame).sum()) for frame in frames]
    assert vessels[0] < vessels[1] < vessels[2] < vessels[3]

    # before the first step the eye has the vessels of its nerve head and no others; they
    # are thin, and a larger frame shows them at their calibers
    size, view = 960, animate.DEFAULT_VIEW_MM
    (before,) = animate.growth_frames(coarse_spec, seed=3, max_steps=0, size=size)
    sim = simulation.build_vasculature_simulation(coarse_spec, seed=3)
    anatomy = simulation.get_vasculature(sim).state["anat"]
    center_x, center_y, _ = animate.camera_field()
    disc_column = (anatomy["disc"][0] - (center_x - view)) / (2 * view) * size
    disc_row = ((center_y + view) - anatomy["disc"][1]) / (2 * view) * size
    disc_radius = anatomy["disc_radius"] / (2 * view) * size
    for vessel in (reddish(before), bluish(before)):
        rows, columns = np.nonzero(vessel)
        assert len(rows) > 30
        assert (np.hypot(columns - disc_column, rows - disc_row) < disc_radius).all()

    grown = animate.growth_frames(coarse_spec, seed=3, steps_per_frame=60, size=240)
    assert len(grown) >= 3
    assert reddish(grown[-1]).sum() + bluish(grown[-1]).sum() > 2 * vessels[-1]
    assert reddish(grown[-1]).any() and bluish(grown[-1]).any()
    # the tissue is grey until the plexus reaches it
    assert greyish(grown[0]).sum() > greyish(grown[-1]).sum() + 300


def test_a_gif_loops_and_holds_its_last_frame(tmp_path: Path) -> None:
    frames = [Image.new("RGB", (40, 30), (k * 60, 0, 0)) for k in range(4)]
    path = tmp_path / "pictures" / "growth.gif"
    animate.write_gif(frames, path, fps=10)
    with Image.open(path) as gif:
        assert gif.n_frames == 4 and gif.size == (40, 30) and gif.info["loop"] == 0
        durations = []
        for k in range(gif.n_frames):
            gif.seek(k)
            durations.append(gif.info["duration"])
    assert durations == [100, 100, 100, 2000]


def test_growth_animation_command(coarse_spec: Path, tmp_path: Path) -> None:
    runner = CliRunner()
    path = tmp_path / "growth.gif"
    arguments = ["-o", str(path), "--steps", "6", "--steps-per-frame", "3", "--size", "120"]
    result = runner.invoke(animate.main, [str(coarse_spec), "--seed", "3"] + arguments)
    assert result.exit_code == 0, result.output
    assert "Wrote 3 frames" in result.output
    with Image.open(path) as gif:
        assert gif.n_frames == 3 and gif.size == (120, 120)

    result = runner.invoke(animate.main, [str(coarse_spec), "--steps-per-frame", "0"])
    assert result.exit_code == 2 and "--steps-per-frame" in result.output


@pytest.mark.parametrize(
    "arguments, named",
    [
        (["-o", "growth"], "ends in .gif"),
        (["-o", "growth.png"], "ends in .gif"),
        (["--fps", "0"], "--fps"),
        (["--size", "0"], "--size"),
        (["--view-mm", "0"], "--view-mm"),
        (["--steps", "-1"], "--steps"),
        (["--seed", "-1"], "--seed"),
    ],
)
def test_the_animation_refuses_what_it_cannot_draw_before_an_eye_is_grown(
    arguments: List[str],
    named: str,
    coarse_spec: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def grow(*given: Any, **options: Any) -> List[Image.Image]:
        raise AssertionError("an eye was grown")

    monkeypatch.setattr(animate, "growth_frames", grow)
    monkeypatch.chdir(tmp_path)
    result = CliRunner().invoke(animate.main, [str(coarse_spec), *arguments])
    assert result.exit_code == 2 and isinstance(result.exception, SystemExit)
    assert named in result.output
    assert not list(tmp_path.iterdir())
