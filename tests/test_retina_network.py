"""The utilities over the vessel node table, and the anatomy of a generated eye.

Segments, summary, voxel volume and files are checked on small hand-made networks and
on a coarse eye. The anatomy tests look at the eye of the default model that the session
grows once (``default_eye`` in conftest.py) and state what a retina has to look like
whatever engine grew it.
"""

import json
from importlib import metadata as importlib_metadata
from pathlib import Path
from typing import Any, List, Optional

import numpy as np
import pandas as pd
import pytest

from vivarium_eye_vessels.retina import (
    ARTERY,
    VEIN,
    VESSEL_TYPES,
    geometry,
    network,
    plexus,
)

# mm between tissue sites: about a quarter of the sites of the default plexus
COARSE_PLEXUS = {"h": 0.4, "h_macula": 0.3, "h_coarse": 1.0}
assert set(COARSE_PLEXUS) <= set(plexus.PARAMS), "the engine no longer has these parameters"
SEED = 11


@pytest.fixture(scope="module")
def coarse_eye() -> pd.DataFrame:
    return network.generate(SEED, COARSE_PLEXUS)


def vessel(points: list, radius: float, vessel_type: int = ARTERY) -> pd.DataFrame:
    """An unbranched vessel through ``points`` (x, y, z) as a node table."""
    points = np.asarray(points, dtype=float)
    return pd.DataFrame(
        {
            "x": points[:, 0],
            "y": points[:, 1],
            "z": points[:, 2],
            "parent": np.arange(len(points)) - 1,
            "radius": radius,
            "vtype": vessel_type,
        }
    )


def lumen_volume(nodes: pd.DataFrame, vessel_type: int) -> float:
    table = network.segments(nodes)
    table = table[table["vtype"] == vessel_type]
    return float((np.pi * table["radius"] ** 2 * table["length"]).sum())


############
# Segments #
############


def test_segments_run_from_parent_to_node(coarse_eye: pd.DataFrame) -> None:
    table = network.segments(coarse_eye)
    with_parent = coarse_eye[coarse_eye["parent"] >= 0]
    assert len(table) == len(with_parent)
    assert list(table["node"]) == list(with_parent.index)

    upstream = coarse_eye.loc[table["parent"]]
    for axis in "xyz":
        np.testing.assert_array_equal(table[f"{axis}0"], upstream[axis].to_numpy())
        np.testing.assert_array_equal(table[f"{axis}1"], with_parent[axis].to_numpy())
    np.testing.assert_allclose(
        table["length"],
        np.sqrt(sum((table[f"{axis}1"] - table[f"{axis}0"]) ** 2 for axis in "xyz")),
    )
    for column in ("radius", "vtype", "flow"):
        np.testing.assert_array_equal(table[column], with_parent[column].to_numpy())
    assert (upstream["vtype"].to_numpy() == table["vtype"].to_numpy()).all()


def test_segments_of_a_table_without_depth_or_flow() -> None:
    flat = vessel([(0, 0, 0), (3, 4, 0)], radius=0.02).drop(columns="z")
    table = network.segments(flat)
    assert table["length"].tolist() == [5.0]
    assert table["z0"].tolist() == table["z1"].tolist() == [0.0]
    assert table["flow"].isna().all()


def test_segments_refuse_a_table_with_missing_parents() -> None:
    broken = vessel([(0, 0, 0), (1, 0, 0)], radius=0.02)
    broken.loc[1, "parent"] = 7
    with pytest.raises(ValueError, match="parents"):
        network.segments(broken)


###########
# Summary #
###########


def test_summary_of_a_small_tree() -> None:
    # a trunk of length 1 that forks into branches of length 1 and 2
    tree = pd.DataFrame(
        {
            "x": [0.0, 1.0, 1.0, 3.0],
            "y": [0.0, 0.0, 1.0, 0.0],
            "z": 0.0,
            "parent": [-1, 0, 1, 1],
            "radius": [0.05, 0.05, 0.03, 0.04],
            "vtype": VEIN,
        }
    )
    result = network.summary(tree)
    assert result["nodes"] == 4 and result["segments"] == 3 and result["roots"] == 1
    assert result["branch_points"] == 1 and result["terminals"] == 2
    assert result["length_mm"] == result["vein_length_mm"] == pytest.approx(4.0)
    assert result["artery_segments"] == 0 and result["artery_length_mm"] == 0
    assert (result["min_radius_mm"], result["max_radius_mm"]) == (0.03, 0.05)


def test_summary_of_an_eye(coarse_eye: pd.DataFrame) -> None:
    result = network.summary(coarse_eye)
    assert result["nodes"] == len(coarse_eye)
    assert result["segments"] == result["nodes"] - result["roots"]
    assert result["segments"] == result["artery_segments"] + result["vein_segments"]
    assert result["length_mm"] == pytest.approx(
        result["artery_length_mm"] + result["vein_length_mm"]
    )
    assert result["artery_length_mm"] > 0 and result["vein_length_mm"] > 0
    assert 0 < result["min_radius_mm"] < result["max_radius_mm"]
    json.dumps(result)


def test_an_empty_network_is_a_node_table_without_rows() -> None:
    landmarks = {"disc": (4.7, 0.5), "disc_radius": 0.85, "fovea": (0, 0)}
    empty = network.empty_network(landmarks)
    assert len(empty) == 0
    assert {name: empty[name].dtype for name in empty} == {
        name: np.dtype(dtype) for name, dtype in network.NODE_DTYPES.items()
    }
    assert empty.attrs["anat"] == {
        "disc": [4.7, 0.5],
        "disc_radius": 0.85,
        "fovea": [0.0, 0.0],
    }
    # the cup and the traits of an eye that has them are kept, as plain numbers
    of_an_eye = {
        **landmarks,
        "cup_radius": np.float64(0.5),
        "eye": {"caliber": np.float64(1.05), "vein_to_artery": 1},
        "roots": {ARTERY: np.zeros(2)},
    }
    carried = network.empty_network(of_an_eye).attrs["anat"]
    assert carried == {
        **empty.attrs["anat"],
        "cup_radius": 0.5,
        "eye": {"caliber": 1.05, "vein_to_artery": 1.0},
    }
    assert type(carried["cup_radius"]) is float
    assert all(type(value) is float for value in carried["eye"].values())
    json.dumps(carried)
    assert network.summary(empty)["length_mm"] == 0
    assert network.summary(empty)["max_radius_mm"] is None
    assert len(network.segments(empty)) == 0
    assert not network.to_volume(empty, shape=(4, 4, 2)).any()


##########
# Volume #
##########


def test_volume_has_the_stated_shape_and_holds_the_lumen(coarse_eye: pd.DataFrame) -> None:
    shape, extent = (120, 100, 10), ((-9.0, 9.0), (-7.5, 7.5), (-0.75, 0.75))
    volume = network.to_volume(coarse_eye, shape, extent)
    assert volume.shape == (len(VESSEL_TYPES), *shape) and volume.dtype == np.float32
    assert volume.min() >= 0 and volume.max() <= 1
    voxel_volume = np.prod([(high - low) / n for (low, high), n in zip(extent, shape)])

    table = network.segments(coarse_eye)
    ends = table[["x0", "x1", "y0", "y1"]].abs()
    inside = (ends[["x0", "x1"]].max(axis=1) < 9.0) & (ends[["y0", "y1"]].max(axis=1) < 7.5)
    lumen = np.pi * table["radius"] ** 2 * table["length"]
    for channel, vessel_type in enumerate(VESSEL_TYPES):
        assert volume[channel].any()
        expected = lumen[inside & (table["vtype"] == vessel_type)].sum()
        measured = volume[channel].sum(dtype=float) * voxel_volume
        # vessels that leave the block add a little, overlaps at branch points take a little
        assert measured == pytest.approx(expected, rel=0.05)
    assert not np.array_equal(volume[0], volume[1])


def test_volume_respects_the_lumen_radius() -> None:
    extent = ((-0.5, 1.5), (-0.5, 0.5), (-0.5, 0.5))
    shape = (40, 20, 20)  # 0.05 mm voxels
    voxel_volume = 0.05**3
    volumes = {}
    for radius in (0.02, 0.04, 0.1):
        nodes = vessel([(0.013, -0.21, 0.07), (0.94, 0.317, -0.11)], radius)
        volume = network.to_volume(nodes, shape, extent)
        volumes[radius] = volume[0].sum(dtype=float) * voxel_volume
        assert volumes[radius] == pytest.approx(lumen_volume(nodes, ARTERY), rel=0.03)
        assert not volume[1].any()
    assert volumes[0.04] == pytest.approx(4 * volumes[0.02], rel=0.01)

    # across a wide vessel the lumen is full in the middle and absent beyond its wall
    wide = network.to_volume(vessel([(0, 0, 0), (1, 0, 0)], 0.15), shape, extent)[0]
    y = -0.5 + 0.05 * (np.arange(20) + 0.5)
    section = wide[20, :, 9]
    assert (section[np.abs(y) < 0.08] > 0.95).all()
    assert (section[np.abs(y) > 0.2] == 0).all()


def test_a_vessel_on_a_voxel_boundary_is_shared_evenly() -> None:
    extent = ((-0.5, 1.5), (-0.5, 0.5), (-0.5, 0.5))
    for radius in (0.01, 0.05, 0.1):
        volume = network.to_volume(
            vessel([(0, 0, 0), (1, 0, 0)], radius), (40, 20, 20), extent
        )
        below, above = volume[0][:, :, 9].sum(dtype=float), volume[0][:, :, 10].sum(
            dtype=float
        )
        assert below > 0 and below == pytest.approx(above)
        left, right = volume[0][:, 9, :].sum(dtype=float), volume[0][:, 10, :].sum(
            dtype=float
        )
        assert left == pytest.approx(right)


def test_volume_of_thin_layers_keeps_the_round_lumen() -> None:
    # 0.05 mm voxels in the plane, ten times thinner in depth
    shape, extent = (40, 20, 60), ((-0.5, 1.5), (-0.5, 0.5), (-0.15, 0.15))
    nodes = vessel([(0.013, -0.21, 0.0), (0.94, 0.317, 0.0)], 0.1)
    volume = network.to_volume(nodes, shape, extent)[0]
    voxel_volume = 0.05 * 0.05 * 0.005
    assert volume.sum(dtype=float) * voxel_volume == pytest.approx(
        lumen_volume(nodes, ARTERY), rel=0.03
    )
    # the lumen is as deep as it is wide: 0.1 mm either side of the axis
    z = -0.15 + 0.005 * (np.arange(60) + 0.5)
    per_layer = volume.sum(axis=(0, 1))
    assert (per_layer[np.abs(z) < 0.09] > 0).all() and (
        per_layer[np.abs(z) > 0.105] == 0
    ).all()
    np.testing.assert_allclose(per_layer, per_layer[::-1], rtol=1e-5)
    # and widest in the middle, as a circle is
    assert per_layer[30] > 2 * per_layer[11] > 0


def test_volume_does_not_depend_on_how_its_points_are_batched(
    coarse_eye: pd.DataFrame, monkeypatch: pytest.MonkeyPatch
) -> None:
    shape, extent = (90, 90, 12), ((-9.0, 9.0), (-9.0, 9.0), (-0.3, 0.3))
    in_one_go = network.to_volume(coarse_eye, shape, extent)
    monkeypatch.setattr(network, "POINTS_PER_BATCH", 2_000)
    np.testing.assert_allclose(
        network.to_volume(coarse_eye, shape, extent), in_one_go, atol=1e-5
    )


def test_volume_has_one_channel_per_type_and_leaves_out_what_is_outside() -> None:
    artery = vessel([(0, 0, 0), (1, 0, 0)], 0.03, ARTERY)
    vein_outside = vessel([(5, 5, 0), (6, 5, 0)], 0.03, VEIN)
    vein_outside.index += len(artery)
    vein_outside["parent"] = [-1, len(artery)]
    volume = network.to_volume(
        pd.concat([artery, vein_outside]),
        (20, 10, 10),
        ((-0.5, 1.5), (-0.5, 0.5), (-0.5, 0.5)),
    )
    assert volume[0].any() and not volume[1].any()


def test_volume_arguments_are_checked() -> None:
    nodes = vessel([(0, 0, 0), (1, 0, 0)], 0.03)
    with pytest.raises(ValueError, match="shape"):
        network.to_volume(nodes, shape=(10, 10))
    with pytest.raises(ValueError, match="extent"):
        network.to_volume(nodes, extent=((1.0, -1.0), (-1.0, 1.0), (-1.0, 1.0)))
    with pytest.raises(ValueError, match="samples_per_voxel"):
        network.to_volume(nodes, shape=(4, 4, 4), samples_per_voxel=0)
    for shape in [(10, 0, 4), (10.5, 10, 4), "abc", 5]:
        with pytest.raises(ValueError, match="shape must be three positive voxel counts"):
            network.volume_block(shape, network.DEFAULT_VOLUME_EXTENT)
    for extent in [((-1.0, 1.0), (-1.0, 1.0)), ((-1, 1), (-1, 1), (0, 1, 2)), None]:
        with pytest.raises(ValueError, match="extent must be three"):
            network.volume_block(network.DEFAULT_VOLUME_SHAPE, extent)
    shape, bounds = network.volume_block([4.0, 5, 6], [[-1, 1], [-1, 1], [0, 1]])
    assert shape == (4, 5, 6) and all(isinstance(count, int) for count in shape)
    assert bounds.tolist() == [[-1.0, 1.0], [-1.0, 1.0], [0.0, 1.0]]


def test_default_volume_is_a_block_of_isotropic_voxels_around_the_fovea() -> None:
    extent = np.array(network.DEFAULT_VOLUME_EXTENT)
    voxel = (extent[:, 1] - extent[:, 0]) / np.array(network.DEFAULT_VOLUME_SHAPE)
    assert np.allclose(voxel, voxel[0])
    assert np.allclose(extent.mean(axis=1), 0)


def test_volume_file_round_trip(coarse_eye: pd.DataFrame, tmp_path: Path) -> None:
    shape, extent = (60, 60, 6), ((-9.0, 9.0), (-9.0, 9.0), (-0.9, 0.9))
    volume = network.to_volume(coarse_eye, shape, extent)
    path = network.save_volume(volume, tmp_path / "eye", extent, coarse_eye.attrs["metadata"])
    assert path == tmp_path / "eye.npz"

    loaded, details = network.load_volume(path)
    np.testing.assert_array_equal(loaded, volume)
    np.testing.assert_array_equal(details["extent"], np.array(extent))
    np.testing.assert_allclose(details["voxel_size"], [0.3, 0.3, 0.3])
    assert details["metadata"]["seed"] == SEED and details["metadata"]["units"] == "mm"
    with np.load(path) as arrays:
        np.testing.assert_array_equal(arrays["artery"], volume[0])
        np.testing.assert_array_equal(arrays["vein"], volume[1])


#########
# Files #
#########


def test_generated_eye_carries_its_provenance(coarse_eye: pd.DataFrame) -> None:
    metadata = coarse_eye.attrs["metadata"]
    assert metadata["seed"] == SEED
    assert metadata["development_complete"] is True
    assert metadata["step"] > 0 and metadata["developmental_time_days"] > 0
    assert metadata["plexus_parameters"] == {**plexus.PARAMS, **COARSE_PLEXUS}
    assert metadata["geometry_parameters"] == geometry.GEOMETRY_PARAMS
    assert metadata["package_version"] == network.package_version()


class Installation:
    """What the installation of a package records of it: its version, and the files
    that it put in place, each at a path."""

    def __init__(self, version: str, files: Optional[List[Path]]) -> None:
        self.version = version
        self._files = files

    @property
    def files(self) -> Optional[List[importlib_metadata.PackagePath]]:
        if self._files is None:
            return None
        return [importlib_metadata.PackagePath(*path.parts[-3:]) for path in self._files]

    def locate_file(self, path: Any) -> Path:
        (located,) = [file for file in self._files if file.parts[-3:] == Path(path).parts]
        return located


def test_a_version_is_that_of_the_running_code_only_where_it_runs_as_installed(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """The version that an installation records says which code is running where the
    running module is one of the files that the installation put in place, and
    nowhere else: not where the package is installed in place, not where another copy
    of its source is run, and not where it is not installed."""
    here = Path(network.__file__)
    elsewhere = tmp_path / "site-packages" / "vivarium_eye_vessels" / "retina" / "network.py"
    in_place = tmp_path / "site-packages" / "__editable__.vivarium_eye_vessels-1.2.dev3.pth"
    record = tmp_path / "site-packages" / "vivarium_eye_vessels-1.2.dev3.dist-info" / "RECORD"

    def installed(installation: Optional[Installation]) -> None:
        def distribution(name: str) -> Installation:
            assert name == "vivarium_eye_vessels"
            if installation is None:
                raise importlib_metadata.PackageNotFoundError(name)
            return installation

        monkeypatch.setattr(network.importlib_metadata, "distribution", distribution)
        monkeypatch.setattr(
            network.importlib_metadata, "version", lambda name: distribution(name).version
        )

    installed(Installation("1.2.dev3+g0123abc", [record, here, here.with_name("plexus.py")]))
    assert network.package_version() == "1.2.dev3+g0123abc" and network.runs_as_installed()
    # installed in place: the installation holds a pointer to the source, not the modules
    installed(Installation("1.2.dev3+g0123abc", [record, in_place]))
    assert network.package_version() == "1.2.dev3+g0123abc"
    assert not network.runs_as_installed()
    # another copy of the source is run than the one that was installed
    installed(Installation("1.2.dev3+g0123abc", [record, elsewhere]))
    assert not network.runs_as_installed()
    # an installation that does not say which files are its own
    installed(Installation("1.2.dev3", None))
    assert network.package_version() == "1.2.dev3" and not network.runs_as_installed()
    # not installed at all: no version
    installed(None)
    assert network.package_version() == network.NO_VERSION == "unknown"
    assert not network.runs_as_installed()


def test_the_package_under_test_knows_how_it_is_installed() -> None:
    """Here, whatever "here" is: installed, installed in place or run from its source."""
    try:
        installation = importlib_metadata.distribution("vivarium_eye_vessels")
    except importlib_metadata.PackageNotFoundError:
        assert network.package_version() == network.NO_VERSION
        assert not network.runs_as_installed()
        return
    assert network.package_version() == installation.version
    own = [
        Path(installation.locate_file(file)).resolve()
        for file in installation.files or []
        if file.name == "network.py"
    ]
    assert network.runs_as_installed() == (Path(network.__file__).resolve() in own)


def test_generation_refuses_what_the_engine_does_not_know() -> None:
    """A misspelt parameter would give the eye of the defaults without a word, and a
    misspelt one of the geometry only after the eye has been grown."""
    with pytest.raises(ValueError, match=r"growth engine.*\['hh'\]"):
        network.generate(SEED, {"hh": 0.4})
    with pytest.raises(ValueError, match=r"vessel geometry.*\['twigg'\]"):
        network.generate(SEED, COARSE_PLEXUS, {"twigg": (0.485, 23.5)})
    with pytest.raises(ValueError, match="seed of an eye"):
        network.generate(-1, COARSE_PLEXUS)


def test_generation_refuses_a_list_of_the_wrong_length(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    with pytest.raises(ValueError, match="'disc' of the growth engine takes 2 values"):
        network.generate(SEED, {**COARSE_PLEXUS, "disc": (4.7,)})

    def grown(*args: object, **kwargs: object) -> None:
        raise AssertionError("the eye was grown before its geometry was checked")

    monkeypatch.setattr(plexus, "run", grown)
    with pytest.raises(ValueError, match="'twig' of the vessel geometry takes 2 values"):
        network.generate(SEED, COARSE_PLEXUS, {"twig": (0.485,)})


def test_parameters_of_both_kinds_reach_the_generated_eye(coarse_eye: pd.DataFrame) -> None:
    cut_short = {**COARSE_PLEXUS, "max_steps": 30}
    young = network.generate(SEED, cut_short)
    assert young.attrs["metadata"]["step"] == 30 < coarse_eye.attrs["metadata"]["step"]
    assert young.attrs["metadata"]["plexus_parameters"]["max_steps"] == 30
    assert len(young) < 0.5 * len(coarse_eye)
    assert young.attrs["anat"] == coarse_eye.attrs["anat"]

    thicker = network.generate(SEED, cut_short, {"twig": (0.485, 30.0)})
    assert thicker.attrs["metadata"]["geometry_parameters"]["twig"] == (0.485, 30.0)
    assert thicker["radius"].median() > 1.1 * young["radius"].median()
    assert thicker.attrs["anat"] == young.attrs["anat"]


@pytest.mark.parametrize("file_name", ["eye.parquet", "eye.csv", "eye.csv.gz"])
def test_network_file_round_trip(
    coarse_eye: pd.DataFrame, tmp_path: Path, file_name: str
) -> None:
    table_path, description_path = network.save_network(
        coarse_eye, tmp_path / file_name, {"note": "a test"}
    )
    assert table_path == tmp_path / file_name and description_path == tmp_path / "eye.json"

    loaded = network.load_network(table_path)
    pd.testing.assert_frame_equal(
        loaded, coarse_eye, check_exact=file_name.endswith("parquet")
    )
    assert loaded.attrs["anat"] == coarse_eye.attrs["anat"]
    assert loaded.attrs["stats"] == coarse_eye.attrs["stats"]

    with open(description_path) as f:
        description = json.load(f)
    assert description == loaded.attrs["metadata"]
    # the landmarks and the traits of the eye are in the description
    anatomy = description["anatomy"]
    assert set(anatomy) == {"disc", "disc_radius", "fovea", "cup_radius", "eye"}
    assert 0 < anatomy["cup_radius"] < anatomy["disc_radius"]
    assert {"caliber", "vein_to_artery"} <= set(anatomy["eye"])
    assert all(isinstance(value, float) for value in anatomy["eye"].values())
    assert description["table"] == file_name and description["note"] == "a test"
    assert description["seed"] == SEED
    assert description["developmental_time_days"] > 0 and description["development_complete"]
    assert description["package_version"] == network.package_version()
    assert description["units"] == network.UNITS
    assert description["summary"] == network.summary(coarse_eye)
    # every parameter is in the description, tuples written as lists
    assert description["plexus_parameters"]["h"] == COARSE_PLEXUS["h"]
    for written, defaults in (
        (description["plexus_parameters"], {**plexus.PARAMS, **COARSE_PLEXUS}),
        (description["geometry_parameters"], geometry.GEOMETRY_PARAMS),
    ):
        assert set(written) == set(defaults)
        for name, value in defaults.items():
            assert written[name] == (list(value) if isinstance(value, tuple) else value)
    assert any(isinstance(value, tuple) for value in plexus.PARAMS.values())

    # a table saved again from what was loaded describes itself the same way
    again_directory = tmp_path / "again"
    again_directory.mkdir()
    _, again_path = network.save_network(loaded, again_directory / file_name)
    with open(again_path) as f:
        assert json.load(f) == description
    # and under another name it names the file that it describes
    renamed = f"copy_of_{file_name}"
    _, renamed_path = network.save_network(loaded, again_directory / renamed)
    with open(renamed_path) as f:
        assert json.load(f) == {**description, "table": renamed}
    assert (
        network.load_network(again_directory / renamed).attrs["metadata"]["table"] == renamed
    )


def test_a_table_without_description_still_loads(
    coarse_eye: pd.DataFrame, tmp_path: Path
) -> None:
    table_path, description_path = network.save_network(coarse_eye, tmp_path / "eye.parquet")
    description_path.unlink()
    loaded = network.load_network(table_path)
    pd.testing.assert_frame_equal(loaded, coarse_eye)
    assert loaded.attrs == {}


def test_node_tables_are_parquet_or_csv(coarse_eye: pd.DataFrame, tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="parquet"):
        network.save_network(coarse_eye, tmp_path / "eye.pkl")


###########
# Anatomy #
###########


def distance_to_segments(table: pd.DataFrame, point: np.ndarray) -> np.ndarray:
    start = table[["x0", "y0"]].to_numpy()
    along = table[["x1", "y1"]].to_numpy() - start
    position = ((point - start) * along).sum(axis=1) / np.maximum(
        (along**2).sum(axis=1), 1e-30
    )
    nearest = start + np.clip(position, 0, 1)[:, None] * along
    return np.linalg.norm(nearest - point, axis=1)


def test_the_fovea_has_an_avascular_centre_and_fine_vessels_around_it(
    default_eye: pd.DataFrame,
) -> None:
    table = network.segments(default_eye)
    fovea = np.array(default_eye.attrs["anat"]["fovea"])
    distance = distance_to_segments(table, fovea)
    diameter = 2 * table["radius"].to_numpy()
    # no vessel of any caliber in the avascular zone, 0.5 to 1.1 mm across in an eye
    assert distance.min() > 0.25
    # the macula around it is not empty, and what comes near the fovea is thin
    assert distance.min() < 0.8
    assert (diameter[distance < 1.0] <= 0.050).all()
    # the trunks keep their distance: they arch around the macula
    assert distance[diameter > 0.080].min() > 2.0


def test_both_systems_reach_all_four_quadrants_around_the_disc(
    default_eye: pd.DataFrame,
) -> None:
    disc = np.array(default_eye.attrs["anat"]["disc"])
    beyond_the_disc = (
        np.hypot(default_eye["x"] - disc[0], default_eye["y"] - disc[1])
        > default_eye.attrs["anat"]["disc_radius"]
    )
    for vessel_type in VESSEL_TYPES:
        vessels = default_eye[beyond_the_disc & (default_eye["vtype"] == vessel_type)]
        for nasal in (False, True):
            for superior in (False, True):
                in_quadrant = ((vessels["x"] > disc[0]) == nasal) & (
                    (vessels["y"] > disc[1]) == superior
                )
                assert in_quadrant.any(), (vessel_type, nasal, superior)


def test_the_widest_vessels_are_at_the_disc(default_eye: pd.DataFrame) -> None:
    anatomy = default_eye.attrs["anat"]
    for vessel_type in VESSEL_TYPES:
        vessels = default_eye[default_eye["vtype"] == vessel_type]
        widest = vessels.loc[vessels["radius"].idxmax()]
        distance = np.hypot(
            widest["x"] - anatomy["disc"][0], widest["y"] - anatomy["disc"][1]
        )
        assert distance <= 1.5 * anatomy["disc_radius"]
        # arterioles and venules, not arteries of another organ: tens of micrometres
        assert 0.02 < widest["radius"] < 0.2


def test_supplied_tissue_does_not_depend_on_the_resolution(
    default_eye: pd.DataFrame, coarse_eye: pd.DataFrame
) -> None:
    """Flow is tissue area, so a coarser plexus must give the trunks the same flow."""
    for vessel_type in VESSEL_TYPES:
        fine = default_eye.loc[default_eye["vtype"] == vessel_type, "flow"].max()
        coarse = coarse_eye.loc[coarse_eye["vtype"] == vessel_type, "flow"].max()
        assert coarse == pytest.approx(fine, rel=0.15)
