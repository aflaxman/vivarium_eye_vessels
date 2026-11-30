"""The blind panel: shuffled tiles, an answer key kept apart, instructions and scores.

The networks are built by hand, so the tests do not depend on the growth engine (one
test grows a coarse eye through a model specification). Nothing is downloaded: what
needs the HRF data is skipped when the data is not cached.
"""

import filecmp
import json
import re
from pathlib import Path
from typing import Any, Dict, List, Tuple

import numpy as np
import pandas as pd
import pytest
import yaml
from click.testing import CliRunner
from PIL import Image

from vivarium_eye_vessels.retina import ARTERY, VEIN, geometry, network, plexus
from vivarium_eye_vessels.vnv import observation as obs
from vivarium_eye_vessels.vnv import panel, reference_data, simulation

FIELD = "analytic"  # the same pictures whether or not the HRF data is cached
TILE_NAME = re.compile(r"^tile_[A-HJ-NP-Z][2-9]\.png$")
# mm between tissue sites: about a quarter of the sites of the default plexus
COARSE_PLEXUS = {"h": 0.4, "h_macula": 0.3, "h_coarse": 1.0}


def toy_network(seed: int, vessels: int = 10) -> pd.DataFrame:
    """Straight vessels that leave the optic disc in random directions, thinning as they go."""
    rng = np.random.default_rng(seed)
    disc = np.array([4.7, 0.5])
    tables, offset = [], 0
    for k in range(vessels):
        angle = rng.uniform(0.0, 2.0 * np.pi)
        along = np.linspace(0.0, rng.uniform(5.0, 12.0), 40)
        table = pd.DataFrame(
            {
                "x": disc[0] + along * np.cos(angle),
                "y": disc[1] + along * np.sin(angle),
                "z": 0.0,
                "parent": np.r_[-1, offset + np.arange(len(along) - 1)],
                "radius": np.linspace(0.05, 0.012, len(along)),
                "vtype": ARTERY if k % 2 == 0 else VEIN,
                "layer": 0,
                "link": -1,
            },
            index=offset + np.arange(len(along)),
        )
        tables.append(table)
        offset += len(along)
    nodes = pd.concat(tables)
    nodes.attrs["anat"] = {"disc": disc.tolist(), "disc_radius": 0.85, "fovea": [0.0, 0.0]}
    return nodes


def networks(source: str, seeds: Tuple[int, ...]) -> List[panel.Network]:
    return [panel.Network(source, f"seed{seed}", toy_network(seed)) for seed in seeds]


BW = networks("model", (1, 2)) + networks("candidate", (3,))
AV = networks("model", (4,)) + networks("candidate", (5,))


def write(tmp_path: Path, name: str, seed: int = 7, **options: Any) -> Dict[str, Any]:
    options = {"bw": BW, "av": AV, "real_bw": 0, "real_av": 0, "field": FIELD, **options}
    return panel.write_panel(
        tmp_path / name / "tiles", tmp_path / name / "key", seed=seed, **options
    )


@pytest.fixture(scope="module")
def written(tmp_path_factory: pytest.TempPathFactory) -> Tuple[Path, Dict[str, Any]]:
    """A panel of simulated tiles only, and the directory it was written under."""
    root = tmp_path_factory.mktemp("panel")
    return root / "first", write(root, "first")


def tile_files(directory: Path) -> Dict[str, List[str]]:
    return {
        name: sorted(path.name for path in (directory / "tiles" / name).iterdir())
        for name in panel.SETS
    }


def picture(directory: Path, key: Dict[str, Any], code: str) -> np.ndarray:
    with Image.open(
        directory / "tiles" / key["tiles"][code]["set"] / f"tile_{code}.png"
    ) as image:
        return np.array(image)


def cached_hrf() -> None:
    try:
        reference_data.fetch_hrf_masks(download=False)
        reference_data.fetch_hrf_av_labels(download=False)
    except reference_data.ReferenceDataUnavailable as error:
        pytest.skip(f"not cached: {error}")


# ----------------------------------------------------------------------------
# tiles and key
# ----------------------------------------------------------------------------
def test_the_key_names_every_tile_and_every_tile_is_in_the_key(
    written: Tuple[Path, Dict[str, Any]],
) -> None:
    directory, key = written
    files = tile_files(directory)
    for name in panel.SETS:
        assert files[name] == [f"tile_{code}.png" for code in panel.tile_codes(key, name)]
    assert len(key["tiles"]) == len(BW) + len(AV)
    assert len(set(key["tiles"])) == len(key["tiles"])  # a code names one tile of the panel

    shown = sorted(
        (tile["set"], tile["source"], tile["name"]) for tile in key["tiles"].values()
    )
    offered = [("bw", n.source, n.name) for n in BW] + [("av", n.source, n.name) for n in AV]
    assert shown == sorted(offered)
    for tile in key["tiles"].values():
        assert tile["kind"] == panel.SIMULATED
        assert tile["frame"] in obs.frames()
        assert isinstance(tile["labeller_seed"], int)

    # the key on disk is the key returned, and it is not where the judges look
    assert panel.load_key(directory / "key") == key
    assert panel.load_key(directory / "key" / panel.KEY_FILE_NAME) == key
    beside_the_tiles = sorted(path.name for path in (directory / "tiles").iterdir())
    assert beside_the_tiles == ["av", "bw"] + [
        f"instructions_{lens}.md" for lens in sorted(panel.LENSES)
    ]
    assert key["panel_seed"] == 7 and key["field_of_view"] == FIELD
    assert key["um_per_native_px"] == obs.UM_PER_NATIVE_PX
    assert key["observation_parameters"] == obs.PARAMS


def test_nothing_a_judge_can_read_names_a_source(
    written: Tuple[Path, Dict[str, Any]],
) -> None:
    directory, key = written
    told = {"model", "candidate", "seed", panel.REAL_SOURCE}
    told |= {tile["frame"] for tile in key["tiles"].values()}
    for path in (directory / "tiles").rglob("*"):
        if path.suffix == ".png":
            assert TILE_NAME.match(path.name), path.name
            with Image.open(path) as image:
                assert not image.info  # no text in the file either
        assert not any(word in path.name for word in told), path.name
    for lens in panel.LENSES:
        text = (directory / "tiles" / f"instructions_{lens}.md").read_text()
        assert not any(word in text for word in ("candidate", "seed", "_h"))


def without_drawing(monkeypatch: pytest.MonkeyPatch) -> List[Dict[str, Any]]:
    """Have the panel show blank renderings: for tests of what it chooses and records.
    Returns the list that the renderings asked for are added to."""
    asked: List[Dict[str, Any]] = []

    def blank(
        nodes: pd.DataFrame,
        frame: str,
        seed: int,
        params: Any = None,
        field: str = FIELD,
        labels: bool = True,
    ) -> Dict[str, np.ndarray]:
        asked.append({"frame": frame, "seed": seed, "labels": labels})
        empty = np.zeros(obs.WORKING_SHAPE, dtype=bool)
        images = {
            "all": empty,
            "artery": empty,
            "vein": empty,
            "fov": obs.working_fov(frame, field),
        }
        if labels:
            images.update({"label_artery": empty, "label_vein": empty, "unassigned": empty})
        return images

    monkeypatch.setattr(obs, "render", blank)
    return asked


def test_the_same_seed_gives_the_same_panel_and_another_seed_another(
    written: Tuple[Path, Dict[str, Any]], tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    directory, key = written
    again = write(tmp_path, "again")
    assert again == key
    for name in panel.SETS:
        same, different, errors = filecmp.cmpfiles(
            directory / "tiles" / name,
            tmp_path / "again" / "tiles" / name,
            tile_files(directory)[name],
            shallow=False,
        )
        assert (different, errors) == ([], []) and len(same) == len(
            tile_files(directory)[name]
        )

    def chosen(a_key: Dict[str, Any], entry: str) -> List[Tuple[str, str, Any]]:
        tiles = a_key["tiles"].values()
        return sorted((tile["source"], tile["name"], tile[entry]) for tile in tiles)

    without_drawing(monkeypatch)
    other = write(tmp_path, "other", seed=8)
    assert set(other["tiles"]) != set(key["tiles"])
    assert chosen(other, "frame") != chosen(key, "frame")
    assert chosen(other, "labeller_seed") != chosen(key, "labeller_seed")


def test_all_tiles_share_one_field_mask(written: Tuple[Path, Dict[str, Any]]) -> None:
    directory, key = written
    common = obs.common_fov(FIELD)
    outside = np.kron(~common, np.ones((2, 2), dtype=bool))  # tiles are enlarged twice
    for code, tile in key["tiles"].items():
        image = picture(directory, key, code)
        grey = image == obs.OUTSIDE_FIELD_GREY
        if tile["set"] == "av":
            assert image.shape == outside.shape + (3,)
            grey = grey.all(axis=2)
        else:
            assert image.shape == outside.shape
        assert np.array_equal(grey, outside), code
        assert (image[~outside] != 255).any(), code  # and vessels inside it


def test_a_simulated_tile_is_the_rendering_that_the_key_describes(
    written: Tuple[Path, Dict[str, Any]],
) -> None:
    directory, key = written
    common = obs.common_fov(FIELD)
    by_name = {(n.source, n.name): n for n in BW + AV}
    for code, tile in key["tiles"].items():
        nodes = by_name[tile["source"], tile["name"]].nodes
        images = obs.render(nodes, tile["frame"], tile["labeller_seed"], field=FIELD)
        if tile["set"] == "bw":
            expected = obs.to_display(images["all"] & common, common)
        else:
            expected = obs.label_display(images, common)
        assert np.array_equal(picture(directory, key, code)[::2, ::2], expected), code


def test_a_simulated_artery_vein_tile_has_the_colours_of_a_labeller(
    written: Tuple[Path, Dict[str, Any]],
) -> None:
    directory, key = written
    common = obs.common_fov(FIELD)
    by_name = {(n.source, n.name): n for n in AV}
    assert panel.tile_codes(key, "av")
    for code in panel.tile_codes(key, "av"):
        tile = key["tiles"][code]
        nodes = by_name[tile["source"], tile["name"]].nodes
        images = obs.render(nodes, tile["frame"], tile["labeller_seed"], field=FIELD)
        shown = picture(directory, key, code)[::2, ::2]
        green = (shown == obs.BOTH_RGB).all(axis=2)
        assert np.array_equal(green, images["unassigned"] & common)
        # more is green than the places where an artery lies on a vein: the trunks on
        # the optic disc are, as in the label of a real eye
        overlaps = images["artery"] & images["vein"] & common
        assert overlaps.any() and green.sum() > 1.5 * overlaps.sum()
        by_true_kind = obs.av_display(
            images["artery"] & common, images["vein"] & common, common
        )
        assert not np.array_equal(shown, by_true_kind)
        # every pixel that is drawn has a colour, and nothing else has
        coloured = (shown != 255).any(axis=2) & common
        assert np.array_equal(
            coloured, (images["label_artery"] | images["label_vein"]) & common
        )


def test_a_label_is_asked_for_where_it_is_shown(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    asked = without_drawing(monkeypatch)
    key = write(tmp_path, "asked")
    shown = {
        (tile["frame"], tile["labeller_seed"]): tile["set"] for tile in key["tiles"].values()
    }
    assert len(asked) == len(BW) + len(AV)
    for rendering in asked:
        in_set = shown[rendering["frame"], rendering["seed"]]
        assert rendering["labels"] == (in_set == "av")


def test_every_tile_is_drawn_by_the_labeller_of_its_frame_unless_parameters_are_given(
    written: Tuple[Path, Dict[str, Any]], tmp_path: Path
) -> None:
    directory, key = written
    common = obs.common_fov(FIELD)
    # the labeller without what it knows of the nerve head and of the rim of the field
    blind_to_places = {"cup_depth": 0.0, "rim_stop_thin": 0.0, "rim_stop_wide": 0.0}
    given = write(tmp_path, "given", params=blind_to_places)
    assert given["observation_parameters"] == obs.resolve_params(blind_to_places)
    assert given["tiles"] == key["tiles"]  # the same eyes in the same frames
    by_name = {(n.source, n.name): n for n in BW + AV}
    more_is_drawn = 0
    for code, tile in key["tiles"].items():
        nodes = by_name[tile["source"], tile["name"]].nodes
        frame, seed = tile["frame"], tile["labeller_seed"]
        images = obs.render(nodes, frame, seed, blind_to_places, field=FIELD)
        shown = picture(tmp_path / "given", given, code)[::2, ::2]
        if tile["set"] == "av":
            assert np.array_equal(shown, obs.label_display(images, common))
            continue
        assert np.array_equal(shown, obs.to_display(images["all"] & common, common))
        # the labeller of the frame draws the same vessels, but for those it loses in
        # the cup and lets go before the rim
        usual = picture(directory, key, code)[::2, ::2]
        assert not ((usual == 0) & (shown != 0)).any()
        more_is_drawn += int(((shown == 0) & (usual != 0)).sum())
    assert more_is_drawn > 0


def test_frames_are_drawn_at_random_so_both_eyes_occur(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    without_drawing(monkeypatch)
    many = networks("model", tuple(range(20, 60)))
    key = write(tmp_path, "many", bw=many, av=[])
    frames = [tile["frame"] for tile in key["tiles"].values()]
    assert len(set(frames)) > 10
    sides = [obs.frame_info(frame)["disc_on_right"] for frame in frames]
    assert 10 < sum(sides) < 30
    assert len({tile["labeller_seed"] for tile in key["tiles"].values()}) == len(many)
    assert (
        panel.tile_codes(key, "av") == []
        and not (tmp_path / "many" / "tiles" / "av").exists()
    )


def test_real_masks_keep_their_own_frame(tmp_path: Path) -> None:
    cached_hrf()
    key = write(
        tmp_path,
        "named",
        bw=BW[:1],
        av=AV[:1],
        real_bw=["07_h"],
        real_av=["03_h"],
    )
    assert key["field_of_view"] == FIELD == obs.DEFAULT_FIELD
    common = obs.common_fov()
    real = {
        tile["name"]: code
        for code, tile in key["tiles"].items()
        if tile["kind"] == panel.REAL
    }
    assert sorted(real) == ["03_h", "07_h"]
    for name, code in real.items():
        assert key["tiles"][code] == {
            "set": "bw" if name == "07_h" else "av",
            "kind": panel.REAL,
            "source": panel.REAL_SOURCE,
            "name": name,
        }
    mask = obs.real_mask("07_h", download=False) & common
    shown = picture(tmp_path / "named", key, real["07_h"])[::2, ::2]
    assert np.array_equal(shown, obs.to_display(mask, common))
    artery, vein = obs.real_artery_vein("03_h", download=False)
    shown = picture(tmp_path / "named", key, real["03_h"])[::2, ::2]
    assert np.array_equal(shown, obs.av_display(artery & common, vein & common, common))
    # which is how the label of a rendering is drawn
    as_rendered = {"label_artery": artery, "label_vein": vein, "fov": obs.working_fov("03_h")}
    assert np.array_equal(shown, obs.label_display(as_rendered, common))


def test_real_eyes_are_drawn_at_random_and_none_is_in_both_sets(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    without_drawing(monkeypatch)
    blank = np.zeros(obs.WORKING_SHAPE, dtype=bool)

    def blank_mask(name: str, download: bool = True) -> np.ndarray:
        return blank

    def blank_label(name: str, download: bool = True) -> Tuple[np.ndarray, np.ndarray]:
        return blank, blank

    monkeypatch.setattr(obs, "real_mask", blank_mask)
    monkeypatch.setattr(obs, "real_artery_vein", blank_label)

    def real_eyes(key: Dict[str, Any]) -> Dict[str, List[str]]:
        tiles = key["tiles"].values()
        return {
            name: sorted(
                t["name"] for t in tiles if t["kind"] == panel.REAL and t["set"] == name
            )
            for name in panel.SETS
        }

    eyes = real_eyes(write(tmp_path, "default", real_bw=None, real_av=None))
    assert len(eyes["bw"]) == panel.DEFAULT_REAL_TILES["bw"] == 8
    assert len(eyes["av"]) == panel.DEFAULT_REAL_TILES["av"] == 5
    assert set(eyes["bw"] + eyes["av"]) <= set(obs.frames())
    assert len(set(eyes["bw"] + eyes["av"])) == 13
    other = real_eyes(write(tmp_path, "other", seed=8, real_bw=None, real_av=None))
    assert (other["bw"], other["av"]) != (eyes["bw"], eyes["av"])

    # a set without simulated tiles gets no real ones unless they are asked for
    eyes = real_eyes(write(tmp_path, "bw_only", av=[], real_bw=None, real_av=None))
    assert (len(eyes["bw"]), eyes["av"]) == (8, [])
    eyes = real_eyes(write(tmp_path, "mixed", real_bw=["01_h", "02_h"], real_av=13))
    assert eyes["bw"] == ["01_h", "02_h"] and len(eyes["av"]) == 13
    assert not set(eyes["bw"]) & set(eyes["av"])


def test_real_masks_that_cannot_be_had_leave_nothing_behind(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("VEV_DATA_DIR", str(tmp_path / "empty_cache"))
    with pytest.raises(reference_data.ReferenceDataUnavailable):
        write(tmp_path, "no_data", real_bw=2, download=False)
    with pytest.raises(reference_data.ReferenceDataUnavailable):
        write(tmp_path, "no_data", real_av=["03_h"], download=False)
    assert not (tmp_path / "no_data" / "key").exists()
    assert not list((tmp_path / "no_data").rglob("tile_*.png"))
    # without real masks the panel needs no data at all, whatever field it is asked for
    # by default
    key = panel.write_panel(
        tmp_path / "no_data" / "tiles", tmp_path / "no_data" / "key", bw=BW[:1], real_bw=0
    )
    assert key["field_of_view"] == "analytic" and len(key["tiles"]) == 1
    with pytest.raises(reference_data.ReferenceDataUnavailable):
        write(tmp_path, "no_field", bw=BW[:1], av=[], field="real")


def test_the_key_is_kept_apart_and_a_used_directory_is_refused(
    written: Tuple[Path, Dict[str, Any]], tmp_path: Path
) -> None:
    directory, _ = written
    tiles = tmp_path / "tiles"
    for key_directory in (tiles, tiles / "key", tiles / "bw" / "answers"):
        with pytest.raises(ValueError, match="may not be kept inside"):
            panel.write_panel(tiles, key_directory, bw=BW[:1], real_bw=0, field=FIELD)
    assert not tiles.exists()

    with pytest.raises(FileExistsError, match="already holds the tiles"):
        panel.write_panel(
            directory / "tiles", tmp_path / "key", bw=BW[:1], real_bw=0, field=FIELD
        )
    with pytest.raises(ValueError, match="needs tiles"):
        panel.write_panel(tiles, tmp_path / "key", real_bw=0, real_av=0, field=FIELD)


def test_a_network_and_a_real_eye_are_in_one_set_only(tmp_path: Path) -> None:
    tiles, key = tmp_path / "tiles", tmp_path / "key"
    with pytest.raises(ValueError, match="one set only"):
        panel.write_panel(tiles, key, bw=BW, av=BW[:1], real_bw=0, real_av=0, field=FIELD)
    with pytest.raises(ValueError, match="two networks of one source and name"):
        panel.write_panel(tiles, key, bw=BW + BW[:1], real_bw=0, field=FIELD)
    with pytest.raises(ValueError, match="one set only"):
        panel.write_panel(
            tiles, key, bw=BW, av=AV, real_bw=["07_h"], real_av=["07_h"], field=FIELD
        )
    with pytest.raises(ValueError, match="distinct names"):
        panel.write_panel(tiles, key, bw=BW, real_bw=["16_h"], field=FIELD)
    with pytest.raises(ValueError, match="real eyes were asked for"):
        panel.write_panel(tiles, key, bw=BW, av=AV, real_bw=10, real_av=6, field=FIELD)
    assert not tiles.exists() and not key.exists()


def grown_network(source: str, seed: int, shape: int | None = None) -> panel.Network:
    """A toy network that says it was grown from ``seed``, as an eye of a model does;
    its vessels are those of ``shape`` (default: of the seed)."""
    nodes = toy_network(seed if shape is None else shape)
    nodes.attrs["metadata"] = {
        "seed": seed,
        "plexus_parameters": {"h": 0.2, "disc": (4.7, 0.5)},
        "geometry_parameters": {
            "q_min": 0.07,
            "couple_spread": 1.0 if source == "A" else 0.8,
        },
        "package_version": "1.2.3",
    }
    return panel.Network(source, f"seed{seed}", nodes)


@pytest.fixture(scope="module")
def coarse_growth() -> Dict[str, Any]:
    """The grown state of one coarse eye, of which several geometries are drawn."""
    return plexus.run(5, COARSE_PLEXUS)


def other_caliber_anchor() -> Tuple[float, float]:
    """The anchor of the caliber law at the thinnest visible twig, 6.5 um wider."""
    flow, caliber = geometry.GEOMETRY_PARAMS["twig"]
    return (flow, caliber + 6.5)


def test_an_eye_is_shown_once_whatever_it_is_called(
    tmp_path: Path, coarse_growth: Dict[str, Any]
) -> None:
    """Two tiles of one seed are a pair that a judge matches: the landmarks and traits
    of an eye come from its seed, and with the same growth parameters so do its trees.
    In the third panel of this model 20 of 25 verdicts rested on such pairs."""
    tiles, key = tmp_path / "tiles", tmp_path / "key"
    options = dict(real_bw=0, real_av=0, field=FIELD)
    # two models that share their growth and differ in their geometry, on the same seed
    pair = [grown_network("A", 5), grown_network("B", 5, shape=6)]
    with pytest.raises(ValueError, match=r"A/seed5 and B/seed5 are the same eye \(seed 5\)"):
        panel.write_panel(tiles, key, bw=pair, **options)
    with pytest.raises(ValueError, match="the same eye"):
        panel.write_panel(tiles, key, bw=pair[:1], av=pair[1:], **options)
    # one network under two names, with nothing to say what seed it is of
    same = [
        panel.Network("A", "one", toy_network(1)),
        panel.Network("B", "other", toy_network(1)),
    ]
    with pytest.raises(
        ValueError, match=r"A/one and B/other are the same eye \(the same vessels\)"
    ):
        panel.write_panel(tiles, key, bw=same, **options)
    # two geometries of one growth, from tables that do not say what seed they are of:
    # the same tissue sites with the same flows, on other courses
    state = coarse_growth
    courses = [
        panel.Network(source, "eye", geometry.vessel_nodes(state, {"couple_spread": spread}))
        for source, spread in (("A", 1.0), ("B", 0.8))
    ]
    assert not np.array_equal(courses[0].nodes["x"], courses[1].nodes["x"])
    with pytest.raises(
        ValueError, match=r"A/eye and B/eye are the same eye \(the same growth\)"
    ):
        panel.write_panel(tiles, key, bw=courses, **options)
    # and two caliber laws of one growth, which draw other vessels of it and give its
    # site nodes other flows: the roots of both carry the demand of the same tissue
    calibers = [
        panel.Network(source, "eye", geometry.vessel_nodes(state, {"twig": anchor}))
        for source, anchor in (
            ("A", geometry.GEOMETRY_PARAMS["twig"]),
            ("B", other_caliber_anchor()),
        )
    ]
    assert len(calibers[0].nodes) != len(calibers[1].nodes)
    at_sites = [
        shown.nodes.query("site >= 0").sort_values(["vtype", "site"])["flow"].to_numpy()
        for shown in calibers
    ]
    assert not np.array_equal(*at_sites)
    with pytest.raises(
        ValueError, match=r"A/eye and B/eye are the same eye \(the same growth\)"
    ):
        panel.write_panel(tiles, key, bw=calibers, **options)
    with pytest.raises(ValueError, match="the same eye"):
        panel.write_panel(tiles, key, bw=calibers[:1], av=calibers[1:], **options)
    assert not tiles.exists() and not key.exists()
    # another eye is another growth: its tissue asks its roots for another flow
    another = geometry.vessel_nodes(plexus.run(6, COARSE_PLEXUS))
    two_eyes = panel.write_panel(
        tmp_path / "two" / "tiles",
        tmp_path / "two" / "key",
        bw=[calibers[0], panel.Network("C", "eye", another)],
        **options,
    )
    assert len(two_eyes["tiles"]) == 2

    # seeds of their own are what a panel wants; a pair has to be asked for
    apart = panel.write_panel(
        tiles, key, bw=[grown_network("A", 5), grown_network("B", 6)], **options
    )
    assert len(apart["tiles"]) == 2
    asked_for = panel.write_panel(
        tmp_path / "pair" / "tiles",
        tmp_path / "pair" / "key",
        bw=pair,
        same_eye_twice=True,
        **options,
    )
    assert len(asked_for["tiles"]) == 2


def test_the_key_says_what_was_shown_and_how_it_was_grown(tmp_path: Path) -> None:
    shown = [grown_network("A", 5), grown_network("A", 6), grown_network("B", 7)]
    key = write(tmp_path, "recorded", bw=shown, av=AV[:1])
    assert key["package_version"] == network.package_version()
    # the parameters once per model, and with every tile its seed and its model
    assert len(key["models"]) == 2
    by_name = {(tile["source"], tile["name"]): tile for tile in key["tiles"].values()}
    for eye in shown:
        tile = by_name[eye.source, eye.name]
        assert tile["seed"] == eye.nodes.attrs["metadata"]["seed"]
        model = key["models"][tile["model"]]
        assert model["plexus_parameters"] == {"h": 0.2, "disc": [4.7, 0.5]}
        assert model["geometry_parameters"]["couple_spread"] == (
            1.0 if eye.source == "A" else 0.8
        )
        assert model["package_version"] == "1.2.3"
    assert by_name["A", "seed5"]["model"] == by_name["A", "seed6"]["model"]
    assert by_name["A", "seed5"]["model"] != by_name["B", "seed7"]["model"]
    # a table that does not say how it was grown is recorded as such
    unknown = by_name[AV[0].source, AV[0].name]
    assert unknown["seed"] is None and unknown["model"] is None
    assert json.loads(json.dumps(key)) == panel.load_key(tmp_path / "recorded" / "key")


def test_a_real_mask_is_shown_as_it_is(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The tile of a real eye is its mask under the common field, pixel for pixel:
    checked on a mask that needs no data."""
    rng = np.random.default_rng(3)
    mask = rng.random(obs.WORKING_SHAPE) < 0.2
    artery, vein = mask & (rng.random(mask.shape) < 0.6), mask & (
        rng.random(mask.shape) < 0.6
    )

    monkeypatch.setattr(obs, "real_mask", lambda name, download=True: mask)
    monkeypatch.setattr(obs, "real_artery_vein", lambda name, download=True: (artery, vein))
    key = write(tmp_path, "real", bw=BW[:1], av=AV[:1], real_bw=["07_h"], real_av=["03_h"])
    common = obs.common_fov(FIELD)
    real = {
        tile["set"]: code for code, tile in key["tiles"].items() if tile["kind"] == panel.REAL
    }
    shown = picture(tmp_path / "real", key, real["bw"])[::2, ::2]
    assert np.array_equal(shown, obs.to_display(mask & common, common))
    assert np.array_equal(shown == 0, mask & common)
    shown = picture(tmp_path / "real", key, real["av"])[::2, ::2]
    assert np.array_equal(shown, obs.av_display(artery & common, vein & common, common))


def test_the_code_of_a_tile_says_nothing_of_its_kind(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Tiles are written in the order of their codes. The real tiles are made first:
    codes handed out in that order would put them first in every listing."""
    without_drawing(monkeypatch)
    blank = np.zeros(obs.WORKING_SHAPE, dtype=bool)
    monkeypatch.setattr(obs, "real_mask", lambda name, download=True: blank)
    monkeypatch.setattr(obs, "real_artery_vein", lambda name, download=True: (blank, blank))
    many = networks("model", tuple(range(20, 28)))
    for seed in (1, 2, 3, 4):
        key = write(tmp_path, f"codes{seed}", seed=seed, bw=many, av=[], real_bw=8)
        kinds = [key["tiles"][code]["kind"] for code in panel.tile_codes(key, "bw")]
        assert sorted(kinds) == [panel.REAL] * 8 + [panel.SIMULATED] * 8
        around = kinds + kinds[:1]
        changes = sum(first != second for first, second in zip(around, around[1:]))
        # in the order of the entries, from any start, the kinds would change twice
        assert changes > 2, (seed, kinds)


# ----------------------------------------------------------------------------
# instructions
# ----------------------------------------------------------------------------
def test_every_judge_gets_a_lens_the_tiles_and_the_form_of_the_answer(
    written: Tuple[Path, Dict[str, Any]],
) -> None:
    directory, key = written
    assert sorted(panel.LENSES) == ["clinician", "forensic", "morphologist"]
    for lens, description in panel.LENSES.items():
        text = (directory / "tiles" / f"instructions_{lens}.md").read_text()
        assert text == panel.judge_instructions(
            lens, panel.tile_codes(key, "bw"), panel.tile_codes(key, "av")
        )
        assert description in text and panel.LENS_TITLES[lens] in text
        assert all(other not in text for name, other in panel.LENSES.items() if name != lens)
        for code in key["tiles"]:
            assert code in text
        assert (
            f"`bw/` holds {len(BW)} images" in text
            and f"`av/` holds {len(AV)} images" in text
        )
        assert f"ratings_{lens}.json" in text
        assert "Judge ONLY from the images" in text and "not disclosed" in text
        # green is described as what it is in every tile, real or simulated
        assert "green marks what the labeller left unassigned" in text
        assert "the simulated tiles imitate this labelling" in text
        # the form names no tile, and an answer filled into it is what the scoring reads
        form = json.loads(text.split("```json\n")[1].split("\n```")[0])
        assert form["judge"] == lens
        assert set(form) == {"judge", "ratings", "clusters", "overall"}
        assert not any(code in json.dumps(form) for code in key["tiles"])
        code = panel.tile_codes(key, "av")[0]
        answer = {"set": "av", "code": code, "realism": 6, "verdict": "simulated"}
        filled = {**form["ratings"][0], **answer, "confidence": 0.8}
        assert set(filled) == set(form["ratings"][0])
        rated = panel.unblind([{**form, "ratings": [filled]}], key).iloc[0]
        assert (rated["judge"], rated["code"], rated["realism"]) == (lens, code, 6.0)
        assert rated["correct"] and rated["confidence"] == 0.8

    only_bw = panel.judge_instructions("forensic", ["A2", "B3"], [])
    assert "`bw/` holds 2 images" in only_bw and "`av/`" not in only_bw
    only_av = panel.judge_instructions("clinician", [], ["C4"])
    assert "`av/` holds 1 images" in only_av and "`bw/`" not in only_av
    with pytest.raises(ValueError, match="Unknown lens"):
        panel.judge_instructions("optimist", ["A2"], [])
    with pytest.raises(ValueError, match="no tiles"):
        panel.judge_instructions("forensic", [], [])


# ----------------------------------------------------------------------------
# scores
# ----------------------------------------------------------------------------
KEY = {
    "tiles": {
        "A2": {"set": "bw", "kind": "real", "source": "HRF", "name": "07_h"},
        "B3": {"set": "bw", "kind": "simulated", "source": "model", "name": "seed1"},
        "C4": {"set": "bw", "kind": "simulated", "source": "model", "name": "seed2"},
        "D5": {"set": "av", "kind": "real", "source": "HRF", "name": "03_h"},
        "E6": {"set": "av", "kind": "simulated", "source": "model", "name": "seed3"},
        "F7": {"set": "av", "kind": "simulated", "source": "candidate", "name": "seed3"},
    }
}


def rating(code: str, realism: float, verdict: str, **more: Any) -> Dict[str, Any]:
    return {
        "set": KEY["tiles"][code]["set"],
        "code": code,
        "realism": realism,
        "verdict": verdict,
        **more,
    }


REPORTS = [
    {
        "judge": "clinician",
        "ratings": [
            rating("A2", 9, "real", confidence=0.9, tells="arcades arch around the macula"),
            rating("B3", 3, "simulated", confidence=0.8),
            rating("C4", 6, "real"),
            rating("D5", 10, "real"),
            rating("E6", 2, "simulated"),
            rating("F7", 8, "real"),
        ],
    },
    {
        "judge": "forensic",
        "ratings": [
            rating("A2", 7, "simulated"),
            rating("B3", 5, "simulated"),
            rating("D5", 9, "real"),
            rating("E6", 4, "simulated"),
            rating("F7", 6, "simulated"),
        ],
    },
]


def row(table: pd.DataFrame, set_name: str, source: str, judge: str) -> pd.Series:
    found = table[
        (table["set"] == set_name) & (table["source"] == source) & (table["judge"] == judge)
    ]
    assert len(found) == 1
    return found.iloc[0]


def test_scores_are_mean_realism_and_share_called_real_per_source() -> None:
    table = panel.score(REPORTS, KEY)
    assert list(table.columns) == [
        "set",
        "source",
        "kind",
        "judge",
        "n_tiles",
        "n_ratings",
        "mean_realism",
        "share_called_real",
    ]
    pooled = row(table, "all", "model", "all")
    assert pooled["kind"] == "simulated"
    assert (pooled["n_tiles"], pooled["n_ratings"]) == (3, 5)  # one judge skipped C4
    assert pooled["mean_realism"] == pytest.approx((3 + 6 + 2 + 5 + 4) / 5)
    assert pooled["share_called_real"] == pytest.approx(1 / 5)
    real = row(table, "all", "HRF", "all")
    assert (real["kind"], real["n_tiles"], real["n_ratings"]) == ("real", 2, 4)
    assert real["mean_realism"] == pytest.approx((9 + 10 + 7 + 9) / 4)
    assert real["share_called_real"] == pytest.approx(3 / 4)

    by_set = row(table, "bw", "model", "all")
    assert (by_set["n_tiles"], by_set["n_ratings"]) == (2, 3)
    assert by_set["mean_realism"] == pytest.approx((3 + 6 + 5) / 3)
    one_judge = row(table, "av", "candidate", "clinician")
    assert (one_judge["n_tiles"], one_judge["n_ratings"]) == (1, 1)
    assert (one_judge["mean_realism"], one_judge["share_called_real"]) == (8.0, 1.0)
    assert row(table, "all", "HRF", "forensic")["share_called_real"] == pytest.approx(1 / 2)

    # both sets pooled first, all judges before each judge, and the best source first
    assert list(table["set"].unique()) == ["all", "bw", "av"]
    first = table[(table["set"] == "all") & (table["judge"] == "all")]
    assert list(first.index) == [0, 1, 2]
    assert list(first["source"]) == ["HRF", "candidate", "model"]
    assert list(first["mean_realism"]) == sorted(first["mean_realism"], reverse=True)
    assert list(table[table["set"] == "all"]["judge"].unique()) == [
        "all",
        "clinician",
        "forensic",
    ]


def test_ratings_are_unblinded_against_the_key() -> None:
    ratings = panel.unblind(REPORTS, KEY)
    assert len(ratings) == 11
    first = ratings.iloc[0]
    assert (first["judge"], first["code"], first["set"]) == ("clinician", "A2", "bw")
    assert (first["kind"], first["source"], first["name"]) == ("real", "HRF", "07_h")
    assert first["correct"] and first["confidence"] == 0.9
    assert first["tells"] == "arcades arch around the macula"
    wrong = ratings[(ratings["judge"] == "forensic") & (ratings["code"] == "A2")].iloc[0]
    assert not wrong["correct"] and np.isnan(wrong["confidence"]) and wrong["tells"] == ""
    assert ratings["correct"].sum() == 8

    # a code is read however a judge wrote it
    loose = [
        {
            "judge": "j",
            "ratings": [{"code": " bw:tile_a2.png", "realism": 5, "verdict": "Real"}],
        }
    ]
    assert panel.unblind(loose, KEY).loc[0, ["code", "verdict", "set"]].tolist() == [
        "A2",
        "real",
        "bw",
    ]
    assert panel.score([], KEY).empty

    # a confidence that was left empty, as a spreadsheet leaves a cell, is none
    for empty in (None, "", "  "):
        left_out = [{"judge": "j", "ratings": [rating("A2", 5, "real", confidence=empty)]}]
        assert np.isnan(panel.unblind(left_out, KEY).loc[0, "confidence"])
        assert panel.score(left_out, KEY).loc[0, "mean_realism"] == 5.0
    with pytest.raises(ValueError, match=r"judge 'j', tile 'A2': the confidence is a number"):
        panel.unblind(
            [{"judge": "j", "ratings": [rating("A2", 5, "real", confidence="high")]}], KEY
        )


@pytest.mark.parametrize(
    "bad, message",
    [
        ({"code": "Z9", "realism": 5, "verdict": "real"}, "no such tile"),
        ({"set": "av", "code": "A2", "realism": 5, "verdict": "real"}, "is in the bw set"),
        ({"code": "A2", "realism": 5, "verdict": "genuine"}, "the verdict is one of"),
        ({"code": "A2", "realism": 11, "verdict": "real"}, "from 1 to 10"),
    ],
)
def test_ratings_that_cannot_be_scored_are_refused(bad: Dict[str, Any], message: str) -> None:
    with pytest.raises(ValueError, match=message):
        panel.score([{"judge": "careless", "ratings": [bad]}], KEY)


def test_a_tile_rated_twice_by_one_judge_is_refused() -> None:
    twice = [rating("A2", 9, "real"), rating("A2", 3, "simulated")]
    with pytest.raises(ValueError, match="rated twice"):
        panel.score([{"judge": "careless", "ratings": twice}], KEY)


def test_ratings_are_read_from_the_files_the_instructions_ask_for(tmp_path: Path) -> None:
    named = tmp_path / "ratings_clinician.json"
    named.write_text(json.dumps({"ratings": REPORTS[0]["ratings"], "overall": "close"}))
    listed = tmp_path / "second_opinion.json"
    listed.write_text(json.dumps(REPORTS[1]["ratings"]))
    explicit = tmp_path / "ratings_x.json"
    explicit.write_text(json.dumps({"judge": "morphologist", "ratings": []}))
    reports = panel.load_ratings([named, listed, explicit])
    assert [report["judge"] for report in reports] == [
        "clinician",
        "second_opinion",
        "morphologist",
    ]
    assert reports[0]["overall"] == "close"
    assert len(panel.unblind(reports, KEY)) == 11


# ----------------------------------------------------------------------------
# networks and the command line
# ----------------------------------------------------------------------------
def test_networks_are_grown_from_a_specification_and_seeds(tmp_path: Path) -> None:
    known = set(plexus.PARAMS)
    assert set(COARSE_PLEXUS) <= known, "the engine no longer has these parameters"
    spec = yaml.safe_load(simulation.DEFAULT_SPEC.read_text())
    spec["configuration"]["retinal_vasculature"]["plexus"].update(COARSE_PLEXUS)
    spec_path = tmp_path / "coarse.yaml"
    spec_path.write_text(yaml.safe_dump(spec))

    grown = panel.grow_networks(spec_path, [3]) + panel.grow_networks(spec_path, [4], "v2")
    assert [(n.source, n.name) for n in grown] == [("coarse", "seed3"), ("v2", "seed4")]
    for eye in grown:
        assert len(eye.nodes) > 100 and set(eye.nodes["vtype"]) == {ARTERY, VEIN}
        assert eye.nodes.attrs["metadata"]["development_complete"]
    assert grown[0].nodes.attrs["metadata"]["seed"] == 3
    assert not grown[0].nodes[["x", "y"]].equals(grown[1].nodes[["x", "y"]])

    spec["components"] = {}
    spec_path.write_text(yaml.safe_dump(spec))
    with pytest.raises(ValueError, match="no RetinalVasculature"):
        panel.grow_networks(spec_path, [1])


def test_command_line_writes_a_panel_and_scores_it(tmp_path: Path) -> None:
    saved = tmp_path / "saved"
    saved.mkdir()
    for seed in (1, 2):
        network.save_network(toy_network(seed), saved / f"eye{seed}.parquet")
    network.save_network(toy_network(3), tmp_path / "coloured.csv")
    tiles, key_directory = tmp_path / "panel" / "tiles", tmp_path / "panel" / "key"
    runner = CliRunner()
    arguments = [
        "tiles",
        "--networks",
        f"candidate={saved}",
        "--av-networks",
        str(tmp_path / "coloured.csv"),
    ]
    arguments += ["--real-bw", "0", "--real-av", "0", "--panel-seed", "5"]
    arguments += ["--tiles-dir", str(tiles), "--key-dir", str(key_directory)]
    result = runner.invoke(panel.main, arguments)
    assert result.exit_code == 0, result.output
    assert "2 bw, 1 av tiles" in result.output

    key = panel.load_key(key_directory)
    assert key["panel_seed"] == 5
    shown = sorted((t["set"], t["source"], t["name"]) for t in key["tiles"].values())
    assert shown == [
        ("av", "coloured", "coloured"),
        ("bw", "candidate", "eye1"),
        ("bw", "candidate", "eye2"),
    ]
    assert sorted(path.name for path in (tiles / "bw").iterdir()) == [
        f"tile_{code}.png" for code in panel.tile_codes(key, "bw")
    ]

    answers = [
        {"set": tile["set"], "code": code, "realism": 4, "verdict": "simulated"}
        for code, tile in key["tiles"].items()
    ]
    ratings = tmp_path / "ratings_forensic.json"
    ratings.write_text(json.dumps({"judge": "forensic", "ratings": answers}))
    scores = tmp_path / "scores.json"
    result = runner.invoke(
        panel.main, ["score", str(ratings), "--key", str(key_directory), "-o", str(scores)]
    )
    assert result.exit_code == 0, result.output
    assert "candidate" in result.output and "share_called_real" in result.output
    assert "NaN" not in scores.read_text()
    record = json.loads(scores.read_text())
    assert len(record["ratings"]) == 3 and all(r["correct"] for r in record["ratings"])
    assert all(r["confidence"] is None for r in record["ratings"])  # none was given
    pooled = [r for r in record["scores"] if r["set"] == "all" and r["judge"] == "all"]
    assert {r["source"]: r["mean_realism"] for r in pooled} == {
        "candidate": 4.0,
        "coloured": 4.0,
    }
    assert all(r["share_called_real"] == 0.0 for r in pooled)

    # a second panel does not overwrite the first
    result = runner.invoke(panel.main, arguments)
    assert result.exit_code != 0 and isinstance(result.exception, FileExistsError)


def test_the_command_wants_seeds_of_its_own_for_every_model(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The seeds of a panel are chosen by whoever runs it, and no eye is shown twice:
    both are settled before an eye is grown."""
    grown: List[Tuple[str, List[int], str]] = []

    def grow(
        spec_path: Path, seeds: List[int], source: str | None = None
    ) -> List[panel.Network]:
        grown.append((Path(spec_path).name, list(seeds), str(source)))
        return [grown_network(str(source), seed) for seed in seeds]

    monkeypatch.setattr(panel, "grow_networks", grow)
    first, second = tmp_path / "a.yaml", tmp_path / "b.yaml"
    for path in (first, second):
        path.write_text(simulation.DEFAULT_SPEC.read_text())
    runner = CliRunner()

    def tiles(name: str, *arguments: str) -> Any:
        where = [
            "--tiles-dir",
            str(tmp_path / name / "tiles"),
            "--key-dir",
            str(tmp_path / name / "key"),
        ]
        return runner.invoke(
            panel.main, ["tiles", *arguments, "--real-bw", "0", "--real-av", "0", *where]
        )

    # no seeds: the command has none of its own
    result = tiles("none")
    assert result.exit_code == 2 and "--seeds" in result.output and "nobody" in result.output
    # one list of seeds for two models would show every eye twice
    result = tiles("shared", f"A={first}", f"B={second}", "--seeds", "5,6")
    assert result.exit_code == 2 and "[5, 6] would be shown twice" in result.output
    # and so would a seed in both sets
    result = tiles("both_sets", f"A={first}", "--seeds", "5,6", "--av-seeds", "6")
    assert result.exit_code == 2 and "[6] would be shown twice" in result.output
    result = tiles(
        "count", f"A={first}", f"B={second}", "--seeds", "1", "--seeds", "2", "--seeds", "3"
    )
    assert result.exit_code == 2 and "once for each of the 2 MODEL_SPECs" in result.output
    result = tiles("word", f"A={first}", "--seeds", "5,six")
    assert result.exit_code == 2 and "'six'" in result.output
    assert grown == [] and not list(tmp_path.rglob("tile_*.png"))

    result = tiles(
        "apart",
        f"A={first}",
        f"B={second}",
        "--seeds",
        "5, 6,",
        "--seeds",
        "7",
        "--av-seeds",
        "8",
        "--av-seeds",
        "9",
    )
    assert result.exit_code == 0, result.output
    assert grown == [
        ("a.yaml", [5, 6], "A"),
        ("a.yaml", [8], "A"),
        ("b.yaml", [7], "B"),
        ("b.yaml", [9], "B"),
    ]
    assert "keep it where the judges cannot read it" in result.output
    key = panel.load_key(tmp_path / "apart" / "key")
    shown = sorted(
        (tile["set"], tile["source"], tile["seed"]) for tile in key["tiles"].values()
    )
    assert shown == [
        ("av", "A", 8),
        ("av", "B", 9),
        ("bw", "A", 5),
        ("bw", "A", 6),
        ("bw", "B", 7),
    ]
    # a pair that is wanted has to be asked for
    grown.clear()
    result = tiles("pair", f"A={first}", f"B={second}", "--seeds", "5", "--same-eye-twice")
    assert result.exit_code == 0, result.output
    assert grown == [("a.yaml", [5], "A"), ("b.yaml", [5], "B")]


def test_the_default_key_directory_is_not_beside_the_tiles() -> None:
    options = {option.name: option.default for option in panel.tiles_command.params}
    tiles, key = Path(options["tiles_dir"]), Path(options["key_dir"])
    assert tiles.parent != key.parent and tiles.parent not in key.parents


def test_the_command_refuses_a_key_inside_the_tiles_as_it_refuses_the_rest(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """With one line that says why, before an eye is grown."""

    def grow(*arguments: Any, **options: Any) -> List[panel.Network]:
        raise AssertionError("an eye was grown")

    monkeypatch.setattr(panel, "grow_networks", grow)
    tiles = tmp_path / "tiles"
    result = CliRunner().invoke(
        panel.main,
        ["tiles", "--seeds", "5", "--tiles-dir", str(tiles), "--key-dir", str(tiles / "key")],
    )
    assert result.exit_code == 2 and isinstance(result.exception, SystemExit)
    assert "may not be kept inside" in result.output
    assert not tiles.exists()


def test_the_command_refuses_saved_tables_of_one_eye_as_it_refuses_the_rest(
    tmp_path: Path, coarse_growth: Dict[str, Any]
) -> None:
    """Node tables that say nothing of their seed are known for one eye when they have
    been read: the command answers with one line then too, and draws nothing."""
    anchors = {"first": geometry.GEOMETRY_PARAMS["twig"], "second": other_caliber_anchor()}
    for name, anchor in anchors.items():
        nodes = geometry.vessel_nodes(coarse_growth, {"twig": anchor})
        assert "metadata" not in nodes.attrs
        (tmp_path / name).mkdir()
        network.save_network(nodes, tmp_path / name / "eye.parquet")
    tiles = tmp_path / "tiles"
    arguments = ["tiles", "--real-bw", "0", "--tiles-dir", str(tiles)]
    arguments += ["--key-dir", str(tmp_path / "key")]
    for label, name in (("X", "first"), ("Y", "second")):
        arguments += ["--networks", f"{label}={tmp_path / name}"]
    result = CliRunner().invoke(panel.main, arguments)
    assert result.exit_code == 2 and isinstance(result.exception, SystemExit)
    assert "X/eye and Y/eye are the same eye (the same growth)" in result.output
    assert not tiles.exists() and not (tmp_path / "key").exists()

    # a pair that is wanted has to be asked for
    result = CliRunner().invoke(panel.main, arguments + ["--same-eye-twice"])
    assert result.exit_code == 0, result.output
    assert len(list(tiles.glob("bw/tile_*.png"))) == 2
