"""Stage 3: networks through the thin-volume instrument prototype ("physics"), AngioVue 3 mm preset.

    py.sh 03_render_physics.py responses                       the response tables of all 128 acquisitions
    py.sh 03_render_physics.py render NETWORK SEED [SEED ...]   pictures and labels of the eyes
    py.sh 03_render_physics.py verify NETWORK SEED             checks on one eye (nothing is written to the sets)

For every eye four acquisitions, each drawn with the prototype's own sampler (octa_instrument.randomise)
from a generator seeded with the acquisition seed (common.acquisition_seed: the same for every network),
and rendered with that seed. The superficial slab and the deep complex of the AngioVue rule go to
sets/NETWORK_physics_svc and sets/NETWORK_physics_dvc; even seeds are mirrored. An acquisition whose
record (work/records/render_physics_NETWORK_<id>.json) and files exist is skipped.

Labels (label_rules.py and sets.md say why each is what it is):
  all     the prototype's policy "giarratano_all", its own code
  thick   the prototype's policy "rose_thick", its own code
  thin    centre lines of the vessels that the prototype's policies "rose_thin" and "rose_thick" choose,
          drawn by the pilot's drawer (one pixel wide, on the pixel that holds the point)
  large   the pilot's rule (label_rules.large_vessels), strokes 2.3 px wide
  deep slab, thin   the pilot's rule (label_rules.deep_ring), centre lines
As in the prototype's own label code, labels are drawn in the geometry of the eye; the few scan lines
that an acquisition displaced in one of its two merged volumes are not followed.

No file of the prototype is changed. Four things are done from here:
  - the volume reaches 250 um below the inner limiting membrane instead of 205 um (the module value
    INNER_BOTTOM_UM): the prototype's 205 um fits its stand-in layers (deep slab down to 190 um); in the
    layer models of the capillary designs the deep slab reaches down to 230 um, and with 205 um its lower
    part was cut off over a fifth of the field (log.md, 01:38);
  - the layer model is the eye's (DesignLayers below): the five inner boundaries and the pigment
    epithelium of the capillary design; the boundaries between them and below, which only set the
    reflectance of tissue under the deep slab, at the shares that the prototype's own table has;
  - the lumen of an eye on the fine canvas, which does not depend on the acquisition, is kept between
    its four acquisitions (rasterise_wide, thin_samples and thin_bin are wrapped and their results held
    as sparse arrays; `verify` shows that the pictures are the same to the last bit);
  - the response table that the labels need is made per preset in a run of its own (`responses`),
    because the sampler changes the preset in nine acquisitions of ten (physics_tables.py).
"""

from __future__ import annotations

import hashlib
import os
import sys
import time
from pathlib import Path

import numpy as np
from scipy import sparse

import common as c
import label_rules as lr

sys.path.insert(0, str(c.PROTO / "physics"))
import labels as lb  # noqa: E402  (the prototype's)
import octa_instrument as oi  # noqa: E402  (the prototype's)

import interchange as ix  # noqa: E402
import physics_tables as pt  # noqa: E402

PRESET = pt.PRESET
SLABS = ("superficial", "deep_complex")  # what the AngioVue shows as superficial and as deep
TABLE_KIND = "small"  # which response table the labels use: physics_tables.small_table (log.md, 01:20) or "full"
THRESHOLD = 0.08  # labels.make's default: least peak signal of a vessel that a grader still draws
VOLUME_BOTTOM_UM = 250.0  # lower end of the rendered volume (the prototype's own value: 205)
oi.INNER_BOTTOM_UM = VOLUME_BOTTOM_UM
# shares of the outer retina (OPL/ONL border to pigment epithelium) at which the prototype's own layer
# table (181, 206, 250, 275, 310 um) has the end of Henle's fibres, the ELM and the ellipsoid zone
OUTER_SHARES = {"HFL_ONL": (206.0 - 181.0) / 129.0, "ELM": (250.0 - 181.0) / 129.0, "EZ": (275.0 - 181.0) / 129.0}
INNER_KEYS = {"NFL_GCL": "nfl", "GCL_IPL": "gcl", "IPL_INL": "ipl", "INL_OPL": "inl", "OPL_ONL": "opl", "RPE": "rpe"}


class DesignLayers(oi.LayerModel):
    """The layer model of the eye, as the capillary design gives it, behind the prototype's interface."""

    def __init__(self, bounds: lr.Bounds) -> None:
        super().__init__()
        self.bounds = bounds

    def boundary(self, name: str, x_mm: np.ndarray, y_mm: np.ndarray) -> np.ndarray:
        x, y = np.broadcast_arrays(np.asarray(x_mm, dtype=float), np.asarray(y_mm, dtype=float))
        if name == "ILM":
            return np.zeros(x.shape)
        if name in INNER_KEYS:
            return 1000.0 * self.bounds.at(INNER_KEYS[name], x, y)
        opl, rpe = 1000.0 * self.bounds.at("opl", x, y), 1000.0 * self.bounds.at("rpe", x, y)
        if name in OUTER_SHARES:
            return opl + OUTER_SHARES[name] * (rpe - opl)
        if name == "BM":
            return rpe + 20.0
        raise KeyError(f"the layer model of a capillary design has no boundary {name!r}")


# ----------------------------------------------------------------------------- one eye's lumen, kept


class SparseBins(dict):
    """The result of rasterise_wide (depth bin -> lumen fill of the canvas, uint8) held sparse; reading
    a bin gives the full array again."""

    def __getitem__(self, k):
        return dict.__getitem__(self, k).toarray()


class LumenMemo:
    """Keeps what octa_instrument computes from the network alone (the segment arrays, the lumen fill of
    the wide segments per depth bin, the deposit of the thin ones per bin) for the acquisitions of one
    eye. Only calls with the eye's own tables are kept; every other call (the straight vessels of a
    response table) goes through untouched. Fills are held as sparse arrays; after the first acquisition
    the sample points of the thin segments are dropped (`slim`), because every bin is then stored."""

    def __init__(self) -> None:
        self.original = {name: getattr(oi, name) for name in ("prepare", "rasterise_wide", "thin_samples", "thin_bin")}
        self.clear()
        oi.prepare, oi.rasterise_wide, oi.thin_samples, oi.thin_bin = self.prepare, self.rasterise_wide, self.thin_samples, self.thin_bin

    def clear(self, nodes=None, segments=None) -> None:
        self.nodes, self.segments = nodes, segments
        self.nets: dict = {}
        self.kept: dict = {}
        self.sample_ids: dict = {}

    def remove(self) -> None:
        for name, function in self.original.items():
            setattr(oi, name, function)

    @staticmethod
    def _signature(*arrays: np.ndarray) -> str:
        digest = hashlib.sha1()
        for a in arrays:
            digest.update(np.ascontiguousarray(a).tobytes())
        return digest.hexdigest()

    def _is_mine(self, net: dict) -> bool:
        return any(net is kept for kept in self.nets.values())

    def prepare(self, nodes, segments, centre, side, margin_mm):
        if nodes is self.nodes and segments is self.segments:
            key = (tuple(centre), float(side), float(margin_mm))
            if key not in self.nets:
                self.nets[key] = self.original["prepare"](nodes, segments, centre, side, margin_mm)
            return self.nets[key]
        return self.original["prepare"](nodes, segments, centre, side, margin_mm)

    def rasterise_wide(self, net, which, weight, canvas):
        if not self._is_mine(net):
            return self.original["rasterise_wide"](net, which, weight, canvas)
        key = ("wide", id(net), self._signature(which, weight), canvas.left, canvas.top, canvas.pitch, canvas.size)
        if key not in self.kept:
            dense = self.original["rasterise_wide"](net, which, weight, canvas)
            self.kept[key] = SparseBins({k: sparse.csr_matrix(fill) for k, fill in dense.items()})
        return self.kept[key]

    def thin_samples(self, net, which, weight, canvas):
        if not self._is_mine(net):
            return self.original["thin_samples"](net, which, weight, canvas)
        key = ("thin", id(net), self._signature(which, weight), canvas.left, canvas.top, canvas.pitch, canvas.size)
        if key not in self.kept:
            self.kept[key] = self.original["thin_samples"](net, which, weight, canvas)
            self.sample_ids[id(self.kept[key])] = key
        return self.kept[key]

    def thin_bin(self, samples, k, canvas):
        owner = self.sample_ids.get(id(samples))
        if owner is None or self.kept.get(owner) is not samples:
            return self.original["thin_bin"](samples, k, canvas)
        key = ("bin", owner, int(k))
        if key not in self.kept:
            if samples.get("slim"):
                raise RuntimeError(f"depth bin {k} of the thin segments was not stored before the sample points were dropped")
            fill = self.original["thin_bin"](samples, k, canvas)
            self.kept[key] = None if fill is None else sparse.csr_matrix(fill)
        stored = self.kept[key]
        return None if stored is None else stored.toarray()  # a fresh array: the caller clips it in place

    def slim(self) -> None:
        """After an acquisition: the sample points are needed no more, only the depth bins they occupy."""
        for key in [k for k in self.kept if k[0] == "thin"]:
            samples = self.kept[key]
            if samples.get("slim"):
                continue
            stub = {"k0": np.unique(samples["k0"]), "slim": True}
            del self.sample_ids[id(samples)]
            self.kept[key] = stub
            self.sample_ids[id(stub)] = key

    def megabytes(self) -> float:
        total = 0
        for key, value in self.kept.items():
            if key[0] == "wide":
                total += sum(m.data.nbytes + m.indices.nbytes + m.indptr.nbytes for m in dict.values(value))
            elif key[0] == "thin":
                total += sum(v.nbytes for v in value.values() if isinstance(v, np.ndarray))
            elif value is not None:
                total += value.data.nbytes + value.indices.nbytes + value.indptr.nbytes
        return total / 1e6


# ----------------------------------------------------------------------------- response tables


def response_table(preset: oi.Preset) -> dict:
    return pt.stored_table(preset, TABLE_KIND)


def all_responses() -> None:
    made = 0
    for seed in c.SEEDS:
        for a in range(c.ACQUISITIONS):
            preset, _ = pt.sampled(c.acquisition_seed(seed, a))
            if pt.path_of(preset, TABLE_KIND).exists():
                continue
            start, cpu = time.time(), c.cpu_s()
            table = pt.small_table(preset) if TABLE_KIND == "small" else pt.full_table(preset)
            made += 1
            c.say("response", c.sample_id(seed, a), f"beam {preset.beam_fwhm_um:.2f} um, smoothing {preset.export_smooth_px:.2f} px, gamma {preset.display_gamma:.2f}:",
                  f"a lumen of 6 um is drawn {np.interp(6.0, table['lumen_um'], table['width_um']):.1f} um wide, peak {np.interp(6.0, table['lumen_um'], table['peak']):.2f};",
                  f"{time.time() - start:.0f} s wall, {c.cpu_s() - cpu:.0f} s cpu, peak {c.peak_mb():.0f} MB")
    c.say("response tables made now:", made, "; stored:", len(list(pt.RESPONSES.glob(f"{TABLE_KIND}_*.json"))))


# ----------------------------------------------------------------------------- labels


def prototype_policies(out: dict, layers: DesignLayers, preset: oi.Preset, table: dict, names: tuple[str, ...]) -> dict:
    """The lines of labels.make that choose and draw the named policies of the superficial slab (the
    whole function also draws eight other maps that the pilot does not use; `verify` compares)."""
    net, pixels, side = out["net"], preset.export_px, preset.field_mm
    diameter = 2.0 * net["radius"]
    drawn_width = np.interp(diameter, table["lumen_um"], table["width_um"])
    drawn_width = np.where(diameter > table["lumen_um"][-1], diameter + (table["width_um"][-1] - table["lumen_um"][-1]), drawn_width)
    peak = np.interp(diameter, table["lumen_um"], table["peak"]) * oi.flow_response(net["speed"], preset)
    member = lb.in_slab(net, layers, preset.slabs["superficial"])
    um = 1000.0 * side / pixels
    deep_first = np.argsort(-0.5 * (net["za"] + net["zb"]))
    ones = np.ones(len(diameter), np.uint8)
    seen = member & (peak >= THRESHOLD)
    result = {"member": member, "seen": seen}
    for name in names:
        policy = lb.POLICIES[name]
        chosen = seen & (diameter >= policy["min_diameter_um"]) & (diameter < policy.get("max_diameter_um", np.inf))
        chosen &= peak >= policy.get("min_peak", 0.0)
        result[name + "_chosen"] = chosen
        if not policy["lines"]:
            stroke = np.maximum(drawn_width, policy["min_stroke_px"] * um)
            result[name] = lb._reduce(lb._draw(net, chosen, stroke, ones, deep_first, c.CENTRE, side, pixels)) >= 0.5
    return result


def make_labels(out: dict, layers: DesignLayers, preset: oi.Preset, table: dict, mine: lr.Net, with_prototype_large: bool = False) -> tuple[dict, dict]:
    names = ("giarratano_all", "rose_thick", "rose_thin") + (("octa500_large",) if with_prototype_large else ())
    proto = prototype_policies(out, layers, preset, table, names)
    net = out["net"]
    xa, ya, xb, yb = (net[k] / 1000.0 for k in ("xa", "ya", "xb", "yb"))
    traced = proto["rose_thin_chosen"] | proto["rose_thick_chosen"]
    ring, ring_info = lr.deep_ring(mine)
    large = lr.large_vessels(mine)
    labels = {
        "svc": {
            "all": proto["giarratano_all"],
            "thick": proto["rose_thick"],
            "thin": lr.draw_lines(xa, ya, xb, yb, traced),
            "large": lr.draw_strokes(mine.xa, mine.ya, mine.xb, mine.yb, large, lr.LARGE_STROKE_PX),
        },
        "dvc": {"thin": lr.draw_lines(mine.xa, mine.ya, mine.xb, mine.yb, ring)},
    }
    field = mine.in_field(c.CENTRE)
    info = dict(
        ring=ring_info,
        segments_in_superficial_slab=int(proto["member"].sum()),
        segments_seen=int(proto["seen"].sum()),
        thin_lines_of_capillary_policy_mm_per_mm2=lr.line_length_mm_per_mm2(lr.draw_lines(xa, ya, xb, yb, proto["rose_thin_chosen"])),
        large_vessels_mm_per_mm2=float(mine.length[large & field].sum() / c.SIDE_MM**2),
        large_lumen_outside_superficial_slab_mm_per_mm2=float(mine.length[(2000.0 * mine.radius >= lr.LARGE_LUMEN_UM) & (mine.slab != 0) & field].sum() / c.SIDE_MM**2),
        ring_vessels_mm_per_mm2_of_image=float(mine.length[ring & field].sum() / c.SIDE_MM**2),
    )
    if with_prototype_large:
        info["prototype_octa500_large_fraction"] = float(proto["octa500_large"].mean())
    return labels, info


def fractions(labels: dict) -> dict:
    svc, dvc = labels["svc"], labels["dvc"]
    return dict(
        all=float(svc["all"].mean()),
        large=float(svc["large"].mean()),
        thick=float(svc["thick"].mean()),
        thin=float(svc["thin"].mean()),
        thick_or_thin=float((svc["thick"] | svc["thin"]).mean()),
        thin_off_thick=float((svc["thin"] & ~svc["thick"]).mean()),
        thin_mm_per_mm2=lr.line_length_mm_per_mm2(svc["thin"]),
        deep_thin=float(dvc["thin"].mean()),
        deep_thin_grown=float(lr.grown(dvc["thin"]).mean()),
        deep_thin_mm_per_mm2=lr.line_length_mm_per_mm2(dvc["thin"]),
    )


# ----------------------------------------------------------------------------- render


def load_network(network: str, seed: int):
    prefix = c.network_prefix(network, seed)
    nodes, segments, meta = ix.load(prefix)
    bounds = lr.Bounds(f"{prefix}_bounds.npz")
    return nodes, segments, meta, bounds


def files_of(network: str, sample: str) -> list[Path]:
    svc, dvc = c.SETS / c.set_name(network, "physics", "svc"), c.SETS / c.set_name(network, "physics", "dvc")
    return [svc / "images" / f"{sample}.png", dvc / "images" / f"{sample}.png", dvc / "labels" / "thin" / f"{sample}.png"] + [
        svc / "labels" / name / f"{sample}.png" for name in c.SVC_LABELS
    ]


def strengths_record(preset: oi.Preset, strengths: oi.Strengths) -> dict:
    changed = {k: getattr(preset, k) for k in ("beam_fwhm_um", "export_smooth_px", "display_hi", "display_gamma", "display_lo", "removal", "removal_residual")}
    return dict(strengths=dict(strengths.__dict__), preset=changed, clean=bool(strengths == oi.Strengths.clean()))


def deepest_slab_um(bounds: lr.Bounds) -> float:
    """Depth of the lower end of the deep slab where it is deepest in the field (with the 0.1 mm the instrument reads beyond it)."""
    axis = np.linspace(-c.SIDE_MM / 2 - 0.1, c.SIDE_MM / 2 + 0.1, 321)
    gx, gy = np.meshgrid(c.CENTRE[0] + axis, c.CENTRE[1] + axis)
    return float(1000.0 * bounds.slab_limits(gx, gy)[1].max())


def render_once(nodes, segments, layers: DesignLayers, preset: oi.Preset, strengths: oi.Strengths, acquisition_seed: int) -> dict:
    """octa_instrument.render, of which only the pictures, the segment arrays and the events are kept
    (the volumes go at once: they are a third of a gigabyte)."""
    out = oi.render(nodes, segments, layers, preset, centre=c.CENTRE, seed=acquisition_seed, strengths=strengths, slabs=SLABS)
    del out["acquired"]
    return out


def render_eye(network: str, seed: int, memo: LumenMemo) -> None:
    todo = [a for a in range(c.ACQUISITIONS)
            if not ((c.RECORDS / f"render_physics_{network}_{c.sample_id(seed, a)}.json").exists() and all(p.exists() for p in files_of(network, c.sample_id(seed, a))))]
    if not todo:
        return
    nodes, segments, meta, bounds = load_network(network, seed)
    layers = DesignLayers(bounds)
    mine = lr.read_net(nodes, segments, bounds, c.CENTRE)
    memo.clear(nodes, segments)
    flip = c.mirrored(seed)
    deepest = deepest_slab_um(bounds)
    if deepest + 10.0 > VOLUME_BOTTOM_UM:
        raise ValueError(f"{network} {seed}: the deep slab reaches {deepest:.0f} um, the volume ends at {VOLUME_BOTTOM_UM:.0f} um")
    for a in todo:
        sample, aseed = c.sample_id(seed, a), c.acquisition_seed(seed, a)
        wall, cpu, load = time.time(), c.cpu_s(), os.getloadavg()[0]
        preset, strengths = pt.sampled(aseed)
        table = response_table(preset)
        out = render_once(nodes, segments, layers, preset, strengths, aseed)
        memo.slim()
        t_render = time.time() - wall
        labels, info = make_labels(out, layers, preset, table, mine)
        t_labels = time.time() - wall - t_render
        pictures = {"svc": out["slabs"]["superficial"]["picture"], "dvc": out["slabs"]["deep_complex"]["picture"]}
        orient = (lambda array: np.ascontiguousarray(array[:, ::-1])) if flip else (lambda array: array)
        paths = files_of(network, sample)
        c.save_png(paths[0], orient(pictures["svc"]))
        c.save_png(paths[1], orient(pictures["dvc"]))
        c.save_png(paths[2], orient(labels["dvc"]["thin"]))
        for name, path in zip(c.SVC_LABELS, paths[3:]):
            c.save_png(path, orient(labels["svc"][name]))
        record = dict(
            network=network, instrument="physics", seed=seed, acquisition=a, sample=sample, acquisition_seed=aseed, mirrored=flip,
            **strengths_record(preset, strengths), events=out["events"], fractions=fractions(labels), info=info, response_table=TABLE_KIND,
            grey_mean=dict(svc=float(pictures["svc"].mean()), dvc=float(pictures["dvc"].mean())),
            grey_p99=dict(svc=float(np.percentile(pictures["svc"], 99)), dvc=float(np.percentile(pictures["dvc"], 99))),
            segments_rendered=int(len(out["net"]["radius"])), kept_lumen_mb=round(memo.megabytes(), 1), volume_bottom_um=VOLUME_BOTTOM_UM,
            deep_slab_deepest_um=round(deepest, 1),
            seconds=dict(render=round(t_render, 1), labels=round(t_labels, 1), all=round(time.time() - wall, 1)),
            cpu_s=round(c.cpu_s() - cpu, 1), peak_mb=round(c.peak_mb()), load_start=round(load, 1),
        )
        c.write_json(c.RECORDS / f"render_physics_{network}_{sample}.json", record)
        f = record["fractions"]
        c.say("physics", network, sample, f"render {t_render:.0f} s labels {t_labels:.0f} s cpu {record['cpu_s']:.0f} s peak {record['peak_mb']} MB load {load:.1f};",
              f"all {f['all']:.3f} large {f['large']:.3f} thick|thin {f['thick_or_thin']:.3f} deep grown {f['deep_thin_grown']:.3f}")
        del out
    memo.clear()


# ----------------------------------------------------------------------------- verify


def verify(network: str, seed: int) -> None:
    """On one eye: (1) the kept lumen gives the same pictures as the prototype alone; (2) the lines taken
    from labels.make give the labels that labels.make gives; (3) the slab of every segment is the same by
    the prototype's rule on the layer model and by label_rules; (4) the label lies on the picture."""
    nodes, segments, meta, bounds = load_network(network, seed)
    layers = DesignLayers(bounds)
    mine = lr.read_net(nodes, segments, bounds, c.CENTRE)
    a = 1  # the acquisition used; any would do
    aseed = c.acquisition_seed(seed, a)
    preset, strengths = pt.sampled(aseed)
    c.say("verify", network, seed, "acquisition", a, strengths_record(preset, strengths))
    c.say(f"  volume to {oi.INNER_BOTTOM_UM:.0f} um ({oi.bin_count()} bins); the deep slab of this eye reaches {deepest_slab_um(bounds):.1f} um")
    make_table = pt.small_table if TABLE_KIND == "small" else pt.full_table  # made here if the responses stage has not run
    table = make_table(preset)

    def pictures_of(out: dict) -> dict:
        return {(slab, key): out["slabs"][slab][key].copy() for slab in SLABS for key in ("picture", "decorrelation", "signal")}

    start = time.time()
    plain_out = oi.render(nodes, segments, layers, preset, centre=c.CENTRE, seed=aseed, strengths=strengths, slabs=SLABS)
    t_plain = time.time() - start
    plain = pictures_of(plain_out)
    whole_start = time.time()
    whole = lb.make(plain_out, layers, preset, "superficial", meta=meta, centre=c.CENTRE, table=table)
    t_whole = time.time() - whole_start
    del plain_out["acquired"]
    c.say(f"  prototype alone: render {t_plain:.1f} s, labels.make {t_whole:.1f} s, peak {c.peak_mb():.0f} MB")

    memo = LumenMemo()
    memo.clear(nodes, segments)
    times = []
    for attempt in ("first", "second", "third"):
        start = time.time()
        out = render_once(nodes, segments, layers, preset, strengths, aseed)
        memo.slim()
        times.append(time.time() - start)
        same = all(np.array_equal(plain[key], out["slabs"][key[0]][key[1]]) for key in plain)
        c.say(f"  (1) with the kept lumen, {attempt} render: pictures, decorrelation and signal of both slabs identical to the prototype alone: {same}")
        assert same
    c.say(f"  (1) seconds with the kept lumen: {[round(t, 1) for t in times]}; kept {memo.megabytes():.0f} MB; peak of the process {c.peak_mb():.0f} MB")

    start = time.time()
    proto = prototype_policies(plain_out, layers, preset, table, ("giarratano_all", "rose_thick", "rose_thin", "octa500_large"))
    t_part = time.time() - start
    for name in ("giarratano_all", "rose_thick", "octa500_large"):
        same = np.array_equal(whole[name], proto[name])
        c.say(f"  (2) {name}: identical to labels.make {same}; fraction {whole[name].mean():.4f}")
        assert same
    lines = lb.centre_lines(plain_out["net"], proto["rose_thin_chosen"], c.CENTRE, preset.field_mm, preset.export_px)["line"]
    c.say(f"  (2) rose_thin: the chosen segments drawn by the prototype's centre_lines give labels.make's lines: {np.array_equal(lines, whole['rose_thin'])};",
          f"fraction {whole['rose_thin'].mean():.4f}, {whole['rose_thin_length_mm_per_mm2']:.1f} mm/mm2; the part used {t_part:.1f} s")
    assert np.array_equal(lines, whole["rose_thin"])

    net = plain_out["net"]
    xm, ym, zm = (0.5 * (net[k + "a"] + net[k + "b"]) / 1000.0 for k in "xyz")
    by_rules = bounds.slab_of(xm, ym, zm)
    for index, slab in enumerate(SLABS):
        by_prototype = lb.in_slab(net, layers, preset.slabs[slab])
        differ = int((by_prototype != (by_rules == index)).sum())
        c.say(f"  (3) {slab}: {int(by_prototype.sum())} segments by the prototype's rule, {differ} differ from label_rules")
        assert differ == 0
    c.say(f"  (3) below both slabs: {int((by_rules == 2).sum())} segments; by bed in the superficial slab:",
          {int(b): int(((by_rules == 0) & (net['bed'] == b)).sum()) for b in np.unique(net["bed"])}, "in the deep complex:",
          {int(b): int(((by_rules == 1) & (net['bed'] == b)).sum()) for b in np.unique(net["bed"])})

    labels, info = make_labels(plain_out, layers, preset, table, mine, with_prototype_large=True)
    c.say("  fractions", {k: round(v, 4) for k, v in fractions(labels).items()})
    c.say("  info", info)
    # (4) registration: a clean acquisition of the same eye, mean grey under each label at shifts of -2 to 2 pixels
    clean = render_once(nodes, segments, layers, PRESET, oi.Strengths.clean(), aseed)
    clean_labels, _ = make_labels(clean, layers, PRESET, make_table(PRESET), mine)
    for slab, picture_key, names in (("svc", "superficial", c.SVC_LABELS), ("dvc", "deep_complex", c.DVC_LABELS)):
        picture = clean["slabs"][picture_key]["picture"].astype(float)
        for name in names:
            mask = clean_labels[slab][name]
            if not mask.any():
                c.say(f"  (4) {slab} {name}: empty label")
                continue
            shifts = {(dr, dc): float(picture[np.roll(np.roll(mask, dr, axis=0), dc, axis=1)].mean()) for dr in range(-2, 3) for dc in range(-2, 3)}
            best = max(shifts, key=shifts.get)
            c.say(f"  (4) {slab} {name}: grey under the label {shifts[(0, 0)]:.1f}; highest at shift (rows, columns) {best}: {shifts[best]:.1f};",
                  f"at (0,-1) {shifts[(0, -1)]:.1f} (0,1) {shifts[(0, 1)]:.1f} (-1,0) {shifts[(-1, 0)]:.1f} (1,0) {shifts[(1, 0)]:.1f}")
    memo.remove()
    c.say(f"  peak of the process {c.peak_mb():.0f} MB")


def main() -> None:
    mode = sys.argv[1]
    if mode == "responses":
        all_responses()
    elif mode == "render":
        network, seeds = sys.argv[2], [int(s) for s in sys.argv[3:]]
        memo = LumenMemo()
        for seed in seeds:
            render_eye(network, seed, memo)
    elif mode == "verify":
        verify(sys.argv[2], int(sys.argv[3]))
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
