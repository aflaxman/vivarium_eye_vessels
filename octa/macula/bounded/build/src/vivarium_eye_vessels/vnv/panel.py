"""The blind panel: simulated and real vessel masks, shuffled, for judges to tell apart.

Whether a simulated network looks like a retina is decided by judges who do not know
which pictures are real, not by a score: image statistics can sit inside the range of
real eyes for a picture that nobody would take for one. (The particle model that this
package shipped before did so on its 33 statistics; a blind panel rated its pictures 1.8
out of 10, against 9.3-9.5 for the expert masks of real eyes.) This module makes the
material of such a panel and scores what the judges return::

    from vivarium_eye_vessels.vnv import panel

    shown = panel.grow_networks(spec_path, seeds=[...])        # eyes nobody has seen
    coloured = panel.grow_networks(spec_path, seeds=[...])     # and others
    key = panel.write_panel("panel", "panel_key", bw=shown, av=coloured, seed=17)
    # ... every judge rates the tiles as their instructions say ...
    table = panel.score(panel.load_ratings(["ratings_clinician.json", ...]), key)

or, from the command line, ``vnv_blind_panel tiles --seeds ... --av-seeds ...`` and
``vnv_blind_panel score``.

**The tiles.** There are two sets: "bw", black vessels on white, and "av", arteries red
and veins blue, with green for what an artery/vein label leaves unassigned. What keeps
the test blind:

- Every simulated network is drawn through the observation model
  (:mod:`~vivarium_eye_vessels.vnv.observation`) in the frame of a real photograph chosen
  at random, by the labeller of that photograph. It then sits in the picture as real
  eyes do, fovea off the centre, as a right or a left eye; its thin vessels are broken
  and its strokes as wide as in that expert's label, its trunks end on the optic disc
  where they are lost in the cup, and its vessels are let go before the rim of the field.
  The tiles of one model differ as the real masks do, by the hand that drew them.
- In the "av" set a simulated eye is coloured as the experts of that photograph's
  artery/vein label would have coloured it, not by the true kind of its vessels: green
  on the optic disc, at crossings where that label uses green there, and on twigs that
  were not typed. A tile that showed green only where an artery lies on a vein would be
  known for a simulation by that alone. The picture is then made from the label images
  exactly as the tile of a real label is.
- Real masks keep their own frame, and get the same reduction.
- One field mask, the part of the frame inside the field of view of all 15 photographs,
  is laid over every tile, so the outline of the field cannot tell the sources apart.
- Nothing is mirrored or rotated.
- Tiles are named by random codes, unique over both sets, and written in the order of
  their names. The answer key goes to a directory of its own, which may not lie inside
  the directory that the judges are given.
- A network, and a real eye, is in one set only: a judge cannot match a black-and-white
  tile with its coloured version.
- An eye is shown once. A seed is an eye, with its landmarks, its traits and, where the
  growth parameters are the same, its trees: two tiles of one seed are a pair that a
  judge matches, after which their verdicts are no longer two. Two networks of one seed,
  with the same vessels, or with the same growth behind other courses and calibers of
  the vessels (the same tissue sites carrying the same flows, or the same flow at the
  roots of the two systems), are therefore refused, whatever they are called and
  whether or not they say what seed they are of; models that are compared get seeds
  of their own. The seeds are to be ones that nobody who judges, and nobody who tuned
  the model, has looked at: the command has no default for them.

The key records what was shown: for every simulated tile its seed, its frame and its
labeller, and the parameters and the package version with which its network was grown.

**The judges.** Three lenses, each with its own written instructions
(:func:`judge_instructions`): a retina specialist judges the anatomy, a vascular
morphologist the structure of the trees, and a forensic image analyst only asks whether
a tile is real or synthetic, by any cue. Each rates every tile for realism from 1 to 10
and calls it real or simulated.

**The score.** :func:`score` gives, per source, the mean realism and the share of
ratings that called the tile real. The real masks are the yardstick: a model passes when
its tiles are rated, and called real, as often as they are.
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import click
import numpy as np
import pandas as pd

from vivarium_eye_vessels.retina import network as vessel_network
from vivarium_eye_vessels.vnv import observation, reference_data, simulation

SETS = ("bw", "av")  # black vessels on white; arteries red, veins blue, unassigned green
SIMULATED, REAL = "simulated", "real"
VERDICTS = (REAL, SIMULATED)
REAL_SOURCE = "HRF"  # the source under which the expert masks are scored
DEFAULT_REAL_TILES = {"bw": 8, "av": 5}
KEY_FILE_NAME = "key.json"
ALL = "all"  # the pooled row of a score table: every judge, or both sets

# Characters that cannot be mistaken for one another when read off a file name
CODE_LETTERS = "ABCDEFGHJKLMNPQRSTUVWXYZ"
CODE_DIGITS = "23456789"

LENS_TITLES = {
    "clinician": "retina specialist",
    "morphologist": "vascular morphologist",
    "forensic": "forensic image analyst",
}
LENSES = {
    "clinician": (
        "You are a retina specialist. Judge the ANATOMY: the optic disc and how the trunks "
        "leave it (number, pairing, directions, what happens on the disc itself), the "
        "temporal arcades arching above and below the macula, the vessel-free centre and "
        "the small vessels converging on it, the nasal vessels, respect of the horizontal "
        "raphe temporal to the fovea, the overall layout a healthy posterior pole always "
        "has. In artery/vein tiles also judge whether the two trees relate as real ones do "
        "(paired trunks at the disc, alternation, interdigitating branches, crossings only "
        "between an artery and a vein)."
    ),
    "morphologist": (
        "You are a vascular morphologist. Judge the TREE STRUCTURE: whether calibers taper "
        "by branching (thick vessels carry large subtrees, no thick vessel ending abruptly "
        "or running long without branches), branching style (side branches off trunks, "
        "symmetric forks distally), branch angles, spacing of branches along trunks, "
        "smoothness and straightness of paths, evenness of space filling (holes, clumps, "
        "vessels running in parallel bundles), the fineness and continuity of the thinnest "
        "vessels, loops or crossings that a real tree would not have."
    ),
    "forensic": (
        "You are a forensic image analyst who has studied many real retinal vessel masks "
        "and many synthetic ones. Your only question is REAL OR SYNTHETIC, by any cue in "
        "the pattern: regularities no biological process would produce (too uniform "
        "spacing, repeated motifs, lattice or radial symmetry), irregularities no biology "
        "would produce (kinks, hooks, vessels that stop dead, abrupt caliber jumps), global "
        "statistics that feel off (density, hierarchy), and cues of hand labelling (broken "
        'thin vessels, uneven edges). Distinguish clearly between "synthetic because the '
        'DRAWING gives it away" and "synthetic because the VESSEL PATTERN is wrong": '
        "report both, but base the realism score on the vessel pattern."
    ),
}


@dataclass(frozen=True, eq=False)
class Network:
    """A simulated network offered to the panel."""

    source: str  # what its tile is scored under: the model, or the version of it
    name: str  # which network of that source, such as "seed11"
    nodes: pd.DataFrame  # the node table (mm)


# ----------------------------------------------------------------------------
# networks
# ----------------------------------------------------------------------------
def grow_networks(
    spec_path: str | Path, seeds: Iterable[int], source: str | None = None
) -> list[Network]:
    """One eye per seed, grown to completion with a model specification.

    ``source`` names the model in the answer key and in the scores; the default is the
    name of the specification file.
    """
    spec_path = Path(spec_path)
    return [
        Network(
            source or spec_path.stem,
            f"seed{int(seed)}",
            simulation.grow_eye(spec_path, int(seed)),
        )
        for seed in seeds
    ]


def load_networks(paths: Iterable[str | Path], source: str) -> list[Network]:
    """Node tables written by :func:`vivarium_eye_vessels.retina.network.save_network`."""
    return [
        Network(source, Path(path).name.split(".")[0], vessel_network.load_network(path))
        for path in paths
    ]


# ----------------------------------------------------------------------------
# tiles and key
# ----------------------------------------------------------------------------
def write_panel(
    tiles_directory: str | Path,
    key_directory: str | Path,
    bw: Sequence[Network] = (),
    av: Sequence[Network] = (),
    seed: int = 0,
    real_bw: int | Sequence[str] | None = None,
    real_av: int | Sequence[str] | None = None,
    params: dict | None = None,
    field: str = observation.DEFAULT_FIELD,
    scale: int = 2,
    download: bool = True,
    same_eye_twice: bool = False,
) -> dict[str, Any]:
    """Write the tiles of a blind panel, the judges' instructions and the answer key.

    ``bw`` and ``av`` are the simulated networks of the black-and-white and of the
    artery/vein set; those of the artery/vein set are shown as the artery/vein labeller
    of the observation model colours them. ``real_bw`` and ``real_av`` say which expert
    masks join them: a number of eyes, drawn at random and never the same eye in both
    sets, or their names (see ``observation.frames()``). The default is 8 and 5, and none
    in a set without simulated networks. ``seed`` fixes everything that is random: the
    real eyes, the frame and the labeller of every simulated network, and the code
    names. ``params`` and ``field`` go to :func:`observation.render`; ``scale`` enlarges
    every working pixel of a tile. Two networks of one seed, with the same vessels or
    with the same growth are refused unless ``same_eye_twice`` says that the panel is
    meant to show pairs.

    The tiles go to ``tiles_directory/bw`` and ``tiles_directory/av`` as
    ``tile_<code>.png`` and the instructions to
    ``tiles_directory/instructions_<lens>.md``; that directory is all a judge is given.
    The key goes to ``key_directory/key.json`` and is returned. Real masks that are
    neither cached nor, with ``download``, obtainable raise
    ``reference_data.ReferenceDataUnavailable``.
    """
    tiles_directory, key_directory = Path(tiles_directory), Path(key_directory)
    _check_directories(tiles_directory, key_directory)
    simulated = {"bw": list(bw), "av": list(av)}
    _check_networks(simulated, same_eye_twice)
    rng = np.random.default_rng(seed)
    wanted = {"bw": real_bw, "av": real_av}
    for set_name in SETS:
        if wanted[set_name] is None:
            wanted[set_name] = DEFAULT_REAL_TILES[set_name] if simulated[set_name] else 0
    real = _real_eyes(rng, wanted)
    field = observation.field_source(field)
    common = observation.common_fov(field)

    if not any(simulated[set_name] or real[set_name] for set_name in SETS):
        raise ValueError("A panel needs tiles: no networks and no real masks were given.")

    # the real masks first: when they cannot be had, nothing has been drawn in vain
    entries = []
    models: list[dict[str, Any]] = []
    for set_name in SETS:
        for name in real[set_name]:
            if set_name == "bw":
                images = {"all": observation.real_mask(name, download)}
            else:
                artery, vein = observation.real_artery_vein(name, download)
                images = {"label_artery": artery, "label_vein": vein}
            entry = {"set": set_name, "kind": REAL, "source": REAL_SOURCE, "name": name}
            entries.append((entry, _picture(set_name, images, common)))
    for set_name in SETS:
        for network in simulated[set_name]:
            frame = str(rng.choice(observation.frames()))
            labeller_seed = int(rng.integers(1 << 30))
            images = observation.render(
                network.nodes,
                frame,
                labeller_seed,
                params,
                field=field,
                labels=set_name == "av",
            )
            entry = {
                "set": set_name,
                "kind": SIMULATED,
                "source": network.source,
                "name": network.name,
                "frame": frame,
                "labeller_seed": labeller_seed,
                **_grown_with(network.nodes, models),
            }
            entries.append((entry, _picture(set_name, images, common)))

    tiles = dict(zip(_code_names(rng, len(entries)), entries))
    for code in sorted(tiles):
        entry, picture = tiles[code]
        directory = tiles_directory / entry["set"]
        directory.mkdir(parents=True, exist_ok=True)
        observation.save_image(picture, directory / f"tile_{code}.png", scale=scale)

    key = {
        "panel_seed": int(seed),
        "field_of_view": field,
        "um_per_native_px": observation.UM_PER_NATIVE_PX,
        "observation_parameters": observation.resolve_params(params),
        "package_version": vessel_network.package_version(),
        "models": models,
        "tiles": {code: tiles[code][0] for code in sorted(tiles)},
    }
    codes_of = {name: tile_codes(key, name) for name in SETS}
    for lens in LENSES:
        instructions = judge_instructions(lens, codes_of["bw"], codes_of["av"])
        (tiles_directory / f"instructions_{lens}.md").write_text(instructions)
    key_directory.mkdir(parents=True, exist_ok=True)
    with open(key_directory / KEY_FILE_NAME, "w") as f:
        json.dump(key, f, indent=1)
    return key


def tile_codes(key: Mapping[str, Any], set_name: str) -> list[str]:
    """The sorted code names of the tiles of one set."""
    return sorted(code for code, tile in key["tiles"].items() if tile["set"] == set_name)


def load_key(path: str | Path) -> dict[str, Any]:
    """The answer key of a panel, from ``key.json`` or from the directory that holds it."""
    path = Path(path)
    with open(path / KEY_FILE_NAME if path.is_dir() else path) as f:
        return json.load(f)


def _check_directories(tiles_directory: Path, key_directory: Path) -> None:
    tiles, key = tiles_directory.resolve(), key_directory.resolve()
    if key == tiles or tiles in key.parents:
        raise ValueError(
            f"The answer key may not be kept inside the directory the judges are given: "
            f"{key_directory} lies in {tiles_directory}."
        )
    existing = sorted(tiles_directory.glob("*/tile_*.png"))
    if existing:
        raise FileExistsError(
            f"{tiles_directory} already holds the tiles of a panel ({existing[0].name} and "
            f"{len(existing) - 1} more). Choose an empty directory, so that no tile is left "
            "without an entry in the key."
        )


def _check_networks(
    simulated: Mapping[str, Sequence[Network]], same_eye_twice: bool = False
) -> None:
    shown = [{(network.source, network.name) for network in simulated[name]} for name in SETS]
    for name, distinct in zip(SETS, shown):
        if len(distinct) < len(simulated[name]):
            raise ValueError(f"The {name} set has two networks of one source and name.")
    if shown[0] & shown[1]:
        raise ValueError(
            f"A network may be in one set only, or a judge could match the two tiles: "
            f"{sorted(shown[0] & shown[1])} are in both."
        )
    if same_eye_twice:
        return
    seen: dict[str, str] = {}
    for network in (network for name in SETS for network in simulated[name]):
        label = f"{network.source}/{network.name}"
        for eye in _eye_of(network.nodes):
            if eye in seen:
                raise ValueError(
                    f"{seen[eye]} and {label} are the same eye ({eye.split(':')[0]}): "
                    "a judge matches two tiles of one eye, and their verdicts are no "
                    "longer two. Give every model seeds of its own."
                )
            seen[eye] = label


def _eye_of(nodes: pd.DataFrame) -> list[str]:
    """What makes two node tables the same eye to a judge: the seed they were grown
    from, which fixes the landmarks and the traits of an eye whatever the model, the
    vessels themselves, and the growth behind them. Two geometries of one growth
    draw the same trees on other courses, and with other calibers they draw other
    vessels of them: where a table has the flows of its nodes, the tissue sites with
    their flows and the flows at the roots of the two systems say what was grown,
    whether or not the table names its seed. The flow at a root is the demand of all
    the tissue of the eye, which no parameter of the geometry changes."""
    seed = (nodes.attrs.get("metadata") or {}).get("seed")
    vessels = hashlib.sha256()
    for column in ("x", "y", "vtype", "parent"):
        vessels.update(np.ascontiguousarray(nodes[column].to_numpy()).tobytes())
    eye = [f"the same vessels:{vessels.hexdigest()}"]
    if {"site", "flow"} <= set(nodes.columns) and (nodes["site"] >= 0).any():
        at_sites = nodes[nodes["site"] >= 0].sort_values(["vtype", "site"])
        growth = hashlib.sha256()
        for column, kind in (("vtype", np.int64), ("site", np.int64), ("flow", np.float64)):
            growth.update(np.ascontiguousarray(at_sites[column].to_numpy(kind)).tobytes())
        eye.append(f"the same growth:{growth.hexdigest()}")
    if "flow" in nodes.columns:
        roots = nodes[nodes["parent"] < 0]
        flows = roots["flow"].to_numpy(np.float64)
        if len(flows) and bool(np.all(np.isfinite(flows) & (flows > 0.0))):
            at_roots = sorted(zip(roots["vtype"].tolist(), flows.tolist()))
            eye.append(f"the same growth:roots {at_roots}")
    return eye if seed is None else [f"seed {seed}:", *eye]


def _grown_with(nodes: pd.DataFrame, models: list[dict[str, Any]]) -> dict[str, Any]:
    """The seed of a network and the number of its model in ``models``, to which the
    parameters and the package version it was grown with are added if they are not
    there yet. Both are None for a table that does not say."""
    metadata = nodes.attrs.get("metadata") or {}
    model = {
        name: metadata[name]
        for name in ("plexus_parameters", "geometry_parameters", "package_version")
        if name in metadata
    }
    if not model:
        return {"seed": metadata.get("seed"), "model": None}
    model = json.loads(json.dumps(model, default=_plain))
    if model not in models:
        models.append(model)
    return {"seed": metadata.get("seed"), "model": models.index(model)}


def _plain(value: Any) -> Any:
    """A numpy value in its JSON form."""
    return value.tolist() if isinstance(value, (np.ndarray, np.generic)) else str(value)


def _real_eyes(
    rng: np.random.Generator, wanted: Mapping[str, int | Sequence[str]]
) -> dict[str, list[str]]:
    """The real eyes of each set: those named, and the numbers asked for drawn at random
    from the eyes that are left."""
    names = observation.frames()
    chosen: dict[str, list[str]] = {}
    for set_name in SETS:
        want = wanted[set_name]
        if isinstance(want, (int, np.integer)):
            continue
        chosen[set_name] = [str(name) for name in want]
        unknown = sorted(set(chosen[set_name]) - set(names))
        if unknown or len(set(chosen[set_name])) < len(chosen[set_name]):
            raise ValueError(
                f"The real eyes of the {set_name} set must be distinct names out of "
                f"{names}, got {chosen[set_name]}."
            )
    named = [name for eyes in chosen.values() for name in eyes]
    if len(set(named)) < len(named):
        raise ValueError("A real eye may be in one set only, or a judge could match the two.")
    free = [str(name) for name in rng.permutation([n for n in names if n not in named])]
    for set_name in SETS:
        if set_name in chosen:
            continue
        count = int(wanted[set_name])
        if count < 0 or count > len(free):
            raise ValueError(
                f"{count} real eyes were asked for in the {set_name} set, but only "
                f"{len(free)} of the {len(names)} are not in use."
            )
        chosen[set_name], free = sorted(free[:count]), free[count:]
    return chosen


def _picture(
    set_name: str, images: Mapping[str, np.ndarray], common: np.ndarray
) -> np.ndarray:
    """A tile as a picture, under the field mask that all tiles share. An artery/vein
    tile is made from label images, those of a real label or of a rendering alike."""
    if set_name == "bw":
        return observation.to_display(images["all"] & common, common)
    return observation.av_display(
        images["label_artery"] & common, images["label_vein"] & common, common
    )


def _code_names(rng: np.random.Generator, count: int) -> list[str]:
    codes = [letter + digit for letter in CODE_LETTERS for digit in CODE_DIGITS]
    if count > len(codes):
        raise ValueError(f"A panel holds at most {len(codes)} tiles, got {count}.")
    return [str(code) for code in rng.choice(codes, size=count, replace=False)]


# ----------------------------------------------------------------------------
# instructions
# ----------------------------------------------------------------------------
def judge_instructions(lens: str, bw_codes: Sequence[str], av_codes: Sequence[str]) -> str:
    """The written instructions of one judge (a lens of ``LENSES``), as Markdown.

    They name the tiles of both sets and the form of the answer, a JSON file that
    :func:`load_ratings` reads. They say nothing of where the tiles come from.
    """
    if lens not in LENSES:
        raise ValueError(f"Unknown lens {lens!r}. The lenses are {sorted(LENSES)}.")
    if not bw_codes and not av_codes:
        raise ValueError("There are no tiles to give instructions for.")
    material, listed = [], []
    if bw_codes:
        material.append(
            f"- `bw/` holds {len(bw_codes)} images named `tile_<code>.png`: binary vessel "
            "maps of the posterior pole of an eye (black vessels on white inside the "
            "camera's field of view, grey outside it)."
        )
        listed.append(f"bw: {', '.join(sorted(bw_codes))}")
    if av_codes:
        material.append(
            f"- `av/` holds {len(av_codes)} images named `tile_<code>.png`: vessel maps of "
            "the same kind in which arteries are red, veins are blue and green marks what "
            "the labeller left unassigned: typically the trunk on the optic disc, patches "
            "where an artery and a vein cross, and some thin twigs (how much green is used "
            "differs between labellers; the simulated tiles imitate this labelling as well)."
        )
        listed.append(f"av: {', '.join(sorted(av_codes))}")
    # every value describes what goes in its place: an example would point at a tile
    answer = {
        "judge": lens,
        "ratings": [
            {
                "set": "bw or av",
                "code": "the code of the tile",
                "realism": "a number from 1 to 10",
                "verdict": "real or simulated",
                "confidence": "a number from 0.5 to 1.0",
                "tells": "the visual evidence, in one or two sentences",
            }
        ],
        "clusters": [
            {
                "label": "a short name",
                "codes": ["the codes of its tiles"],
                "description": "the characteristic look of the cluster",
                "realism_rank": "1 for the most realistic cluster, 2 for the next",
                "what_would_make_it_real": "the two or three changes that would do most",
            }
        ],
        "overall": "how far the best simulated cluster is from the real tiles, and why",
    }
    sections = [
        f"# Blind realism panel: instructions for the {LENS_TITLES[lens]}",
        "You are a judge in a BLIND realism test of retinal vessel images.",
        "## The material",
        "\n".join(material),
        "Each image is EITHER a real expert-labelled vessel mask from a fundus photograph "
        "of a healthy human eye, OR the output of a vessel-growth simulation program "
        "passed through a model of the camera and of the expert's labelling. All tiles "
        "went through the same final processing and the same field mask; right and left "
        "eyes both occur, and the position of the eye in the frame varies from tile to "
        "tile, for real and simulated ones alike. The proportions of real and simulated "
        "are not disclosed, and the simulated tiles may come from more than one program, "
        "of different quality.",
        f"The tile codes are: {'; '.join(listed)}.",
        "## Your lens",
        LENSES[lens],
        "## Rules",
        "- Judge ONLY from the images. View every tile. Do not open, list or search any "
        "other file or directory, do not look for answer keys, logs or generator code, and "
        "do not run code that reads anything other than these tiles (you may crop or "
        "enlarge a tile to look at details).\n"
        "- First look through ALL tiles of a set once to calibrate (real healthy retinas "
        "share one consistent anatomy and texture; you do not know which they are, but "
        "they will resemble each other), then rate each tile.",
        "## What to report",
        "FOR EVERY TILE: the set, its code, a realism score from 1 to 10 for the VESSEL "
        "PATTERN (10 = I cannot fault it as a healthy human retina; 7 = plausible at a "
        "glance with identifiable flaws; 4 = clearly artificial but retina-like in layout; "
        "1 = not a retina), your verdict (real or simulated), your confidence in the "
        "verdict (0.5 = coin flip, 1.0 = certain), and the specific visual evidence in one "
        "or two sentences.",
        "THEN: group the tiles you believe are simulated into clusters that appear to come "
        "from the same program (give each a short label and its tile codes), describe each "
        "cluster's characteristic look, rank the clusters by realism (1 = most realistic) "
        "and say, for each, the two or three changes that would do most to make it pass as "
        "real. Finish with an overall statement: how far the best simulated cluster is "
        "from the real ones and what gives it away.",
        "## Form of the answer",
        f"One JSON file, `ratings_{lens}.json`, with one entry in `ratings` for every tile "
        "and one in `clusters` for every cluster. Below, every text in quotes describes "
        "the value that takes its place; numbers are written as numbers.",
        "```json\n" + json.dumps(answer, indent=1) + "\n```",
    ]
    return "\n\n".join(sections) + "\n"


# ----------------------------------------------------------------------------
# ratings and scores
# ----------------------------------------------------------------------------
def load_ratings(paths: Iterable[str | Path]) -> list[dict[str, Any]]:
    """The answers of the judges, one file each, in the form the instructions ask for.

    A file without a ``judge`` entry is named after itself (``ratings_<judge>.json``).
    """
    reports = []
    for path in paths:
        path = Path(path)
        with open(path) as f:
            report = json.load(f)
        if isinstance(report, list):
            report = {"ratings": report}
        report.setdefault("judge", path.stem.removeprefix("ratings_"))
        reports.append(report)
    return reports


def unblind(reports: Sequence[Mapping[str, Any]], key: Mapping[str, Any]) -> pd.DataFrame:
    """Every rating beside the truth about its tile.

    ``reports`` holds one mapping per judge with the entries ``judge`` and ``ratings``
    (each rating: ``code``, ``realism``, ``verdict``, and optionally ``set``,
    ``confidence`` and ``tells``). Returns one row per rating: ``judge``, ``set``,
    ``code``, ``realism``, ``verdict``, ``confidence``, ``tells``, and from the key
    ``kind``, ``source``, ``name``, plus ``correct``, whether the verdict is the kind.
    A rating of a tile that is not in the key, or of the same tile twice by one judge, is
    an error.
    """
    tiles = key["tiles"]
    rows = []
    for report in reports:
        judge = str(report["judge"])
        rated = set()
        for rating in report["ratings"]:
            code = str(rating["code"]).strip().upper().split(":")[-1]
            code = code.removeprefix("TILE_").removesuffix(".PNG")
            where = f"judge {judge!r}, tile {rating['code']!r}"
            if code not in tiles:
                raise ValueError(f"{where}: no such tile in the key.")
            tile = tiles[code]
            if rating.get("set") not in (None, tile["set"]):
                raise ValueError(f"{where}: the tile is in the {tile['set']} set.")
            if code in rated:
                raise ValueError(f"{where}: rated twice.")
            rated.add(code)
            verdict = str(rating["verdict"]).strip().lower()
            if verdict not in VERDICTS:
                raise ValueError(f"{where}: the verdict is one of {VERDICTS}.")
            realism = float(rating["realism"])
            if not 1.0 <= realism <= 10.0:
                raise ValueError(f"{where}: realism is rated from 1 to 10, got {realism}.")
            rows.append(
                {
                    "judge": judge,
                    "set": tile["set"],
                    "code": code,
                    "realism": realism,
                    "verdict": verdict,
                    "confidence": _confidence(rating.get("confidence"), where),
                    "tells": str(rating.get("tells", "")),
                    "kind": tile["kind"],
                    "source": tile["source"],
                    "name": tile["name"],
                    "correct": verdict == tile["kind"],
                }
            )
    columns = [
        "judge",
        "set",
        "code",
        "realism",
        "verdict",
        "confidence",
        "tells",
        "kind",
        "source",
        "name",
        "correct",
    ]
    return pd.DataFrame(rows, columns=columns)


def _confidence(given: Any, where: str) -> float:
    """The confidence of a rating as a number; one that was not given, or left empty,
    is not a number."""
    if given is None or (isinstance(given, str) and not given.strip()):
        return float("nan")
    try:
        return float(given)
    except (TypeError, ValueError):
        raise ValueError(f"{where}: the confidence is a number, got {given!r}.") from None


def score(reports: Sequence[Mapping[str, Any]], key: Mapping[str, Any]) -> pd.DataFrame:
    """Mean realism and share called real, per source.

    One row per ``set`` ("bw", "av", and "all" for both), ``source`` and ``judge`` (each
    judge, and "all" for the pooled ratings), with ``kind`` (real or simulated),
    ``n_tiles`` (tiles of that source in the set), ``n_ratings``, ``mean_realism``
    (1 to 10) and ``share_called_real``. Within a set and judge the sources are in order
    of realism, the best first. ``reports`` is as for :func:`unblind`.
    """
    ratings = unblind(reports, key)
    tiles = pd.DataFrame.from_dict(key["tiles"], orient="index")
    rows = []
    for set_name in (ALL, *SETS):
        in_set = ratings if set_name == ALL else ratings[ratings["set"] == set_name]
        shown = tiles if set_name == ALL else tiles[tiles["set"] == set_name]
        for judge in (ALL, *sorted(ratings["judge"].unique())):
            by_judge = in_set if judge == ALL else in_set[in_set["judge"] == judge]
            for (source, kind), group in by_judge.groupby(["source", "kind"], sort=True):
                rows.append(
                    {
                        "set": set_name,
                        "source": source,
                        "kind": kind,
                        "judge": judge,
                        "n_tiles": int((shown["source"] == source).sum()),
                        "n_ratings": int(len(group)),
                        "mean_realism": float(group["realism"].mean()),
                        "share_called_real": float((group["verdict"] == REAL).mean()),
                    }
                )
    columns = [
        "set",
        "source",
        "kind",
        "judge",
        "n_tiles",
        "n_ratings",
        "mean_realism",
        "share_called_real",
    ]
    table = pd.DataFrame(rows, columns=columns)
    order = pd.DataFrame(
        {
            "set": table["set"].map({name: k for k, name in enumerate((ALL, *SETS))}),
            "pooled": table["judge"] != ALL,
            "judge": table["judge"],
            "realism": -table["mean_realism"],
        }
    )
    order = order.sort_values(["set", "pooled", "judge", "realism"], kind="stable")
    return table.loc[order.index].reset_index(drop=True)


# ----------------------------------------------------------------------------
# command line
# ----------------------------------------------------------------------------
def _labelled(argument: str) -> tuple[str, Path]:
    """``LABEL=PATH`` as its two parts; a bare path is labelled with its file name."""
    if "=" in argument:
        label, path = argument.split("=", 1)
        return label, Path(path)
    return Path(argument).name.split(".")[0], Path(argument)


def _node_tables(path: Path) -> list[Path]:
    """A node table file, or the node tables of a directory."""
    if path.is_dir():
        return sorted(path.glob("*.parquet")) + sorted(path.glob("*.csv*"))
    return [path]


def _seeds_of_each(given: tuple[str, ...], n_specs: int, option: str) -> list[list[int]]:
    """The seeds of every specification from an option that is given once for all of
    them or once for each, in their order."""
    if len(given) not in (0, 1, n_specs):
        raise click.UsageError(
            f"{option} is given once, or once for each of the {n_specs} MODEL_SPECs in "
            f"their order; it was given {len(given)} times."
        )
    try:
        lists = [simulation.seed_list(text) for text in given]
    except ValueError as error:
        raise click.UsageError(f"{option}: {error}") from None
    if len(lists) == 1:
        return lists * n_specs
    return lists or [[] for _ in range(n_specs)]


@click.group()
def main() -> None:
    """Make the tiles of a blind realism panel, and score what its judges return."""


@main.command("tiles")
@click.argument("model_specs", nargs=-1)
@click.option(
    "--seeds",
    multiple=True,
    metavar="SEED,SEED,...",
    help="Seeds of the eyes that a MODEL_SPEC shows in black and white: once for each "
    "MODEL_SPEC, in their order. Use seeds that nobody who judges has looked at.",
)
@click.option(
    "--av-seeds",
    multiple=True,
    metavar="SEED,SEED,...",
    help="Seeds of the eyes that a MODEL_SPEC shows with arteries and veins coloured, "
    "given like --seeds. A seed is an eye and is shown once.",
)
@click.option(
    "--networks",
    multiple=True,
    metavar="LABEL=PATH",
    help="A saved node table, or a directory of them, for the black-and-white set.",
)
@click.option(
    "--av-networks",
    multiple=True,
    metavar="LABEL=PATH",
    help="A saved node table, or a directory of them, for the artery/vein set.",
)
@click.option(
    "--real-bw",
    default=None,
    type=click.IntRange(min=0),
    help=f"Real masks shown.  [default: {DEFAULT_REAL_TILES['bw']} beside simulated tiles]",
)
@click.option(
    "--real-av",
    default=None,
    type=click.IntRange(min=0),
    help="Real artery/vein labels shown.  "
    f"[default: {DEFAULT_REAL_TILES['av']} beside simulated tiles]",
)
@click.option("--panel-seed", default=0, show_default=True, help="Fixes all that is random.")
@click.option(
    "--same-eye-twice",
    is_flag=True,
    help="Allow two networks of one seed, of the same vessels or of the same growth: judges "
    "match such tiles, so their verdicts on them are not independent.",
)
@click.option(
    "--tiles-dir",
    default="blind_panel/tiles",
    show_default=True,
    type=click.Path(file_okay=False),
    help="What the judges are given: the tiles and the instructions.",
)
@click.option(
    "--key-dir",
    default="blind_panel_key",
    show_default=True,
    type=click.Path(file_okay=False),
    help="Where the answer key is kept: somewhere the judges cannot read.",
)
def tiles_command(
    model_specs: tuple[str, ...],
    seeds: tuple[str, ...],
    av_seeds: tuple[str, ...],
    networks: tuple[str, ...],
    av_networks: tuple[str, ...],
    real_bw: int | None,
    real_av: int | None,
    panel_seed: int,
    same_eye_twice: bool,
    tiles_dir: str,
    key_dir: str,
) -> None:
    """Write shuffled tiles of simulated and real vessel masks, and their answer key.

    Each MODEL_SPEC is a model specification, optionally as LABEL=PATH to name the model
    in the scores; without any, and without --networks, the default model is shown.
    The eyes that a specification shows are named by --seeds and --av-seeds.
    """
    if not model_specs and not networks and not av_networks:
        model_specs = (str(simulation.DEFAULT_SPEC),)
    specs = [_labelled(argument) for argument in model_specs]
    seeds_of = {
        "bw": _seeds_of_each(seeds, len(specs), "--seeds"),
        "av": _seeds_of_each(av_seeds, len(specs), "--av-seeds"),
    }
    # everything that can be refused is refused before an eye is grown
    grown = [seed for name in SETS for of_spec in seeds_of[name] for seed in of_spec]
    if specs and not grown:
        raise click.UsageError(
            "Give the seeds of the eyes to show with --seeds and --av-seeds: seeds that "
            "nobody who judges, and nobody who tuned the model, has looked at."
        )
    twice = sorted({seed for seed in grown if grown.count(seed) > 1})
    if twice and not same_eye_twice:
        raise click.UsageError(
            f"The seeds {twice} would be shown twice. A seed is an eye, and a judge "
            "matches two tiles of one eye: give every MODEL_SPEC, and each of the two "
            "sets, seeds of its own (--seeds and --av-seeds once per MODEL_SPEC)."
        )
    try:
        _check_directories(Path(tiles_dir), Path(key_dir))
    except ValueError as error:
        raise click.UsageError(str(error)) from None
    if real_bw or (real_bw is None and (networks or any(seeds_of["bw"]))):
        reference_data.fetch_hrf_masks()
    if real_av or (real_av is None and (av_networks or any(seeds_of["av"]))):
        reference_data.fetch_hrf_av_labels()

    shown: dict[str, list[Network]] = {"bw": [], "av": []}
    for number, (label, path) in enumerate(specs):
        for set_name in SETS:
            set_seeds = seeds_of[set_name][number]
            if set_seeds:
                click.echo(
                    f"Growing {len(set_seeds)} eyes of {label} for the {set_name} set ..."
                )
                shown[set_name] += grow_networks(path, set_seeds, label)
    for set_name, arguments in (("bw", networks), ("av", av_networks)):
        for argument in arguments:
            label, path = _labelled(argument)
            shown[set_name] += load_networks(_node_tables(path), label)
    try:
        _check_networks(shown, same_eye_twice)
    except ValueError as error:
        raise click.UsageError(str(error)) from None
    key = write_panel(
        tiles_dir,
        key_dir,
        bw=shown["bw"],
        av=shown["av"],
        seed=panel_seed,
        real_bw=real_bw,
        real_av=real_av,
        same_eye_twice=same_eye_twice,
    )
    counts = ", ".join(f"{len(tile_codes(key, name))} {name}" for name in SETS)
    click.echo(
        f"Wrote {counts} tiles and the instructions of {len(LENSES)} judges to {tiles_dir}"
    )
    click.echo(
        f"Wrote the answer key to {Path(key_dir) / KEY_FILE_NAME}: keep it where the "
        "judges cannot read it."
    )


@main.command("score")
@click.argument("ratings", nargs=-1, required=True, type=click.Path(exists=True))
@click.option(
    "--key",
    "key_path",
    required=True,
    type=click.Path(exists=True),
    help="The answer key: key.json, or the directory that holds it.",
)
@click.option(
    "-o",
    "--output",
    default=None,
    type=click.Path(dir_okay=False),
    help="Also write the scores and the unblinded ratings to this JSON file.",
)
def score_command(ratings: tuple[str, ...], key_path: str, output: str | None) -> None:
    """Score the RATINGS files of the judges against the answer key."""
    key = load_key(key_path)
    reports = load_ratings(ratings)
    table = score(reports, key)
    pooled = table[table["judge"] == ALL].drop(columns="judge")
    click.echo(pooled.to_string(index=False, float_format="{:.2f}".format))
    if output is not None:
        ratings_table = unblind(reports, key).astype(object)
        ratings_table = ratings_table.where(
            ratings_table.notna(), None
        )  # no confidence given
        record = {
            "scores": table.to_dict(orient="records"),
            "ratings": ratings_table.to_dict(orient="records"),
        }
        with open(output, "w") as f:
            json.dump(record, f, indent=1, allow_nan=False)
        click.echo(f"Wrote {output}")


if __name__ == "__main__":
    main()
