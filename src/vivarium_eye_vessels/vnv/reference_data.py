"""Download and cache expert-labeled vessel masks from public datasets.

Currently supports the healthy subset of the HRF (High-Resolution Fundus)
image database: 15 fundus photographs of healthy eyes with binary vessel
segmentations hand-labeled by experts, the masks of the camera's field of
view in those photographs, and the artery/vein labels of the same 15 eyes.

    Budai A, Bock R, Maier A, Hornegger J, Michelson G. Robust Vessel
    Segmentation in Fundus Images. Int J Biomed Imaging, 2013.
    https://www5.cs.fau.de/research/data/fundus-images/

    Hemelings R, Elen B, Stalmans I, Van Keer K, De Boever P, Blaschko MB.
    Artery-vein segmentation in fundus images using a fully convolutional
    network. Comput Med Imaging Graph, 2019.
    https://github.com/rubenhx/av-segmentation

The dataset is free for research use. Files are cached locally (default
``~/.cache/vivarium_eye_vessels``, override with the ``VEV_DATA_DIR``
environment variable) and are not committed to this repository.

Every ``fetch_hrf_*`` function returns the cached files when they are there
and downloads them otherwise. With ``download=False`` it only looks in the
cache. The vessel masks and the artery/vein labels are fetched by whatever
shows or measures a real eye. The field-of-view masks are fetched by
:func:`fetch_hrf_fov_masks` alone: drawings and measurements use the
analytic field of the packaged frames unless they are asked for the
dataset's own. Data that is neither cached nor obtainable raises
:class:`ReferenceDataUnavailable`, a ``FileNotFoundError`` whose message
says where the files come from and where they belong, so that code which can
do without the data (figures, tests) has one exception to catch.
"""

import http.client
import os
import shutil
import urllib.request
import zipfile
from pathlib import Path

import numpy as np
from PIL import Image

HRF_URL = "https://www5.cs.fau.de/fileadmin/research/datasets/fundus-images/"
HRF_SEGMENTATION_URL = HRF_URL + "healthy_manualsegm.zip"
HRF_FOV_URL = HRF_URL + "healthy_fovmask.zip"
HRF_NAMES = tuple(f"{number:02d}_h" for number in range(1, 16))

DOWNLOAD_TIMEOUT_SECONDS = 60


class ReferenceDataUnavailable(FileNotFoundError):
    """Reference data that is not in the cache and could not be downloaded."""


def get_cache_dir() -> Path:
    root = os.environ.get("VEV_DATA_DIR", "~/.cache/vivarium_eye_vessels")
    return Path(root).expanduser()


def fetch_hrf_masks(download: bool = True) -> list[Path]:
    """Paths to the expert vessel masks of the HRF healthy eyes (``NN_h.tif``)."""
    return _fetch_archive(
        HRF_SEGMENTATION_URL,
        get_cache_dir() / "hrf_healthy_manualsegm",
        "HRF healthy vessel masks",
        download,
    )


def fetch_hrf_fov_masks(download: bool = True) -> list[Path]:
    """Paths to the field-of-view masks of the HRF healthy eyes (``NN_h_mask.tif``).

    A field-of-view mask marks the part of the 3504 x 2336 frame that the
    camera imaged: a circle cut by the frame at the top and the bottom, with
    a small orientation tab at its upper right.
    """
    return _fetch_archive(
        HRF_FOV_URL,
        get_cache_dir() / "hrf_healthy_fovmask",
        "HRF healthy field-of-view masks",
        download,
    )


def hrf_mask_path(name: str, download: bool = True) -> Path:
    """Path to the expert vessel mask of one HRF healthy eye (a name of ``HRF_NAMES``)."""
    return _named(fetch_hrf_masks(download), f"{name}.tif", "HRF healthy vessel masks")


def hrf_fov_mask_path(name: str, download: bool = True) -> Path:
    """Path to the field-of-view mask of one HRF healthy eye (a name of ``HRF_NAMES``)."""
    return _named(
        fetch_hrf_fov_masks(download), f"{name}_mask.tif", "HRF healthy field-of-view masks"
    )


def _named(paths: list[Path], file_name: str, description: str) -> Path:
    """The file called ``file_name`` among ``paths``, which a partial cache may lack."""
    for path in paths:
        if path.name == file_name:
            return path
    raise ReferenceDataUnavailable(
        f"{file_name} is not among the cached {description} in {paths[0].parent}. "
        "Empty that directory to have all of them downloaded again."
    )


def _fetch_archive(url: str, cache: Path, description: str, download: bool) -> list[Path]:
    """The ``.tif`` files of one archive of the HRF database, downloaded if needed."""
    files = sorted(cache.glob("*.tif"))
    if files:
        return files
    if not download:
        raise ReferenceDataUnavailable(_not_cached(description, cache, url))

    archive = cache / Path(url).name
    print(f"Downloading {description} to {cache} ...")
    _download(url, archive, description)
    try:
        with zipfile.ZipFile(archive) as zf:
            zf.extractall(cache)
    except zipfile.BadZipFile as error:
        raise ReferenceDataUnavailable(
            f"The archive of the {description} downloaded from {url} is not a zip file. "
            f"Extract the archive into {cache} by hand."
        ) from error
    finally:
        archive.unlink(missing_ok=True)

    files = sorted(cache.glob("*.tif"))
    if not files:
        raise ReferenceDataUnavailable(
            f"No .tif files found after extracting the {description} to {cache}"
        )
    return files


def _download(url: str, destination: Path, description: str) -> None:
    """Fetch ``url`` to ``destination``, which exists afterwards only if all of it arrived."""
    destination.parent.mkdir(parents=True, exist_ok=True)
    partial = destination.with_name(destination.name + ".part")
    try:
        with urllib.request.urlopen(url, timeout=DOWNLOAD_TIMEOUT_SECONDS) as response:
            with open(partial, "wb") as f:
                shutil.copyfileobj(response, f)
    except (OSError, http.client.HTTPException) as error:
        partial.unlink(missing_ok=True)
        raise ReferenceDataUnavailable(
            f"The {description} could not be downloaded from {url} ({error}). Without "
            f"network access, fetch the file elsewhere and put its contents into "
            f"{destination.parent}."
        ) from error
    partial.replace(destination)


def _not_cached(description: str, cache: Path, url: str) -> str:
    return (
        f"The {description} are not cached under {cache}. They are downloaded from {url} "
        "when the function is called with download=True."
    )


def load_mask(path: Path) -> np.ndarray:
    """Load a vessel mask as a binary-ish uint8 array."""
    with Image.open(path) as image:
        return np.array(image.convert("L"))


def load_fov_mask(path: Path) -> np.ndarray:
    """A field-of-view mask as a boolean array, True where the camera imaged."""
    return load_mask(path) > 0


HRF_AV_URL = "https://raw.githubusercontent.com/rubenhx/av-segmentation/master/HRF_AV_GT/"


def fetch_hrf_av_labels(download: bool = True) -> list[Path]:
    """Download (if needed) and return the artery/vein labels of the HRF healthy eyes.

    Hemelings et al. labeled every vessel pixel of the 45 HRF images as
    artery or vein, or left it in a third class of its own, and
    published the labels as supplementary material to their 2019 paper (see
    the module docstring). The 15 healthy eyes' labels partition the HRF
    healthy masks pixel for pixel -- same images, same vessel pixels -- so
    the artery/vein targets are read on the very eyes the other fundus
    targets come from. Cached beside the masks; label ``NN_h_AVmanual.png``
    pairs with mask ``NN_h.tif``.
    """
    cache = get_cache_dir() / "hrf_av_gt"
    description = "HRF artery/vein labels"
    labels = [cache / f"{name}_AVmanual.png" for name in HRF_NAMES]
    missing = [path for path in labels if not path.exists()]
    if not missing:
        return labels
    if not download:
        raise ReferenceDataUnavailable(_not_cached(description, cache, HRF_AV_URL))
    print(f"Downloading {description} to {cache} ...")
    for path in missing:
        _download(HRF_AV_URL + path.name, path, description)
    return labels


def hrf_av_label_path(name: str, download: bool = True) -> Path:
    """Path to the artery/vein label of one HRF healthy eye (a name of ``HRF_NAMES``)."""
    return _named(
        fetch_hrf_av_labels(download), f"{name}_AVmanual.png", "HRF artery/vein labels"
    )


def load_av_label(path: Path) -> tuple[np.ndarray, np.ndarray]:
    """An artery/vein label as two boolean masks, (artery, vein).

    The labels color arteries red and veins blue. Green is what the experts
    left unassigned: the trunks on the optic disc, patches where an artery
    and a vein cross, and whole twigs. A green pixel is in both masks, which
    says that its kind is not known, not that it is both.
    """
    with Image.open(path) as image:
        rgb = np.asarray(image.convert("RGB")) > 127
    red, green, blue = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    return red | green, blue | green
