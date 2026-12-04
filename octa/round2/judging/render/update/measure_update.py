"""What the update did, by measures that are not the renderer's own: version 1's forms and the new forms on the
same networks, measured as the real pictures were.

    python -I -B measure_update.py DEVICE NET [NET ...] [variants=all,loss,vl,vlb,vl_fd15,vlb_fd15]
        -> out/measured__DEVICE.jsonl (a row per variant, network and slab; a variant that is in the file is skipped)
           renders/DEVICE/VARIANT/NET__s1__SLAB.png (the pictures, for the sheets)
           out/cost__DEVICE.jsonl (seconds of scene, acquisitions and labels; where the labels sit on the pictures)

NET: units_6001 ... units_6004 (round 1 "units", eyes that no number was fitted on), lobules_6001, sprouts_6001,
fitted_6001 (eye 6001 of each design of round 2).
Variants: all, loss: the forms of version 1 (every capillary; after the stand-in loss) on the network as
delivered: "before". vl, vlb: the new forms on the network as delivered. vl_fd15, vlb_fd15: the new forms on the
network without its drawn vessels under 15 um and without the bed of the nerve fibre layer (the switches).
vl_td75, vlb_td75: a probe of the deep slab, not a switch of the renderer: the network as delivered without a
quarter of the capillary strands of the intermediate and deep beds (those whose place hash is under 0.25; what
hangs on them is left as it is), under the new forms: what a deep slab with three quarters of its line looks like.
Measures: the continuity colleague's `run_measure.measure_scan` (cont_measures.py and the tracer, in the ring of
0.5 to 1.4 mm) and the measuring judge's whole measurement with the additions of `instrument_stats.py`
(keys with the prefix judge_). One noise seed (1); one process; one scene alive at a time.
"""
from __future__ import annotations

import json
import resource
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
RENDER = HERE.parent
OCTA = HERE.parents[3]
sys.path.insert(0, str(HERE))
import octa_render as R  # noqa: E402

sys.path.append(str(RENDER))
import instrument_stats as st  # noqa: E402

sys.path.append(str(OCTA / "continuity" / "real" / "code"))
import run_measure as rm  # noqa: E402

NETS = {
    **{f"units_{eye}": OCTA / "continuity" / "model" / "work" / "nets" / f"units_{eye}_3" for eye in (6001, 6002, 6003, 6004)},
    "lobules_6001": OCTA / "round2" / "lobules" / "networks" / "6001_fovea3mm",
    "sprouts_6001": OCTA / "round2" / "sprouts" / "networks" / "eye6001_3mm_fovea",
    "fitted_6001": OCTA / "round2" / "fitted" / "networks" / "6001_fovea3mm",
}
VARIANTS = {
    "all": ("all", {}), "loss": ("loss", {}), "vl": ("vl", {}), "vlb": ("vlb", {}),
    "vl_fd15": ("vl", dict(drawn_cut_um=15, nerve_fibre_bed=False)), "vlb_fd15": ("vlb", dict(drawn_cut_um=15, nerve_fibre_bed=False)),
    "vl_td75": ("vl", dict(probe="td75")), "vlb_td75": ("vlb", dict(probe="td75")),
}  # fmt: skip
GROUPS = ({}, dict(drawn_cut_um=15, nerve_fibre_bed=False), dict(probe="td75"))


def deep_probe(net: R.Network) -> R.Network:
    """The network without a quarter of the capillary strands of the intermediate and deep beds (beds 2 and
    3), chosen by the hash of their place in the tissue. A probe: what is left out carries blood."""
    seg = net.segments
    strand = R.strands(seg, len(net.nodes))
    u = R.strand_hash(net.nodes, seg, strand)
    out = (strand >= 0) & np.isin(seg["bed"].to_numpy(), (2, 3)) & (u < 0.25)
    deep = (strand >= 0) & np.isin(seg["bed"].to_numpy(), (2, 3))
    record = dict(R.switch_record(), drawn="td75", left_out={"probe": "a quarter of the capillary strands of beds 2 and 3", "pieces": int(out.sum()), "pieces_of": int(deep.sum())})
    return R.Network(net.nodes, seg[~out].reset_index(drop=True), net.meta, net.layers, net.prefix, net.coded, kept=np.nonzero(~out)[0], switches=record)
CHECKED = (("lumen_superficial", "superficial"), ("centreline_superficial", "superficial"), ("visible_superficial", "superficial"), ("traced_superficial", "superficial"), ("lumen_deep", "deep"), ("centreline_deep", "deep"), ("visible_deep", "deep"))
SEED = 1


def done(path: Path) -> set:
    if not path.exists():
        return set()
    return {(r["variant"], r["net"]) for r in map(json.loads, path.read_text().splitlines()) if r.get("last")}


def main() -> None:
    args = [a for a in sys.argv[1:] if "=" not in a]
    options = dict(a.split("=") for a in sys.argv[1:] if "=" in a)
    device, nets = args[0], args[1:]
    variants = options.get("variants", "all,loss,vl,vlb,vl_fd15,vlb_fd15,vl_td75,vlb_td75").split(",")
    um = R.DEVICES[device].pitch_um
    rows_path, cost_path = HERE / "out" / f"measured__{device}.jsonl", HERE / "out" / f"cost__{device}.jsonl"
    for net_name in nets:
        have = done(rows_path)
        todo = [v for v in variants if (v, net_name) not in have]
        if not todo:
            print(f"{device} {net_name}: nothing to do", flush=True)
            continue
        net = R.load_network(NETS[net_name])
        for switches in GROUPS:
            group = [v for v in todo if VARIANTS[v][1] == switches]
            if not group:
                continue
            start = time.time()
            trains = any(VARIANTS[v][0] == "vlb" for v in group)
            scene = R.build_scene(deep_probe(net), device, trains=trains) if "probe" in switches else R.build_scene(net, device, trains=trains, **switches)
            cost = {"device": device, "net": net_name, "switches": scene.switches, "trains": trains, "scene_seconds": scene.seconds, "scene_wall_seconds": round(time.time() - start, 1), "segments_drawn": scene.counts["drawn"],
                    "trains_counts": scene.counts.get("trains"), "acquisition_seconds": {}, "label_seconds": {}, "labels_on_pictures": {}}  # fmt: skip
            for variant in group:
                form = VARIANTS[variant][0]
                t0 = time.time()
                shot = R.render(scene, SEED, form)
                cost["acquisition_seconds"][variant] = round(time.time() - t0, 2)
                if form in ("vl", "vlb", "all") and variant not in ("vlb_fd15", "vl_td75", "vlb_td75"):
                    t0 = time.time()
                    lab = R.labels(scene, shot)
                    cost["label_seconds"][variant] = round(time.time() - t0, 2)
                    cost["labels_on_pictures"][variant] = {label: {k: round(v, 3) for k, v in R.registration(lab[label].astype(float), shot.images[slab]).items()} for label, slab in CHECKED}
                    cost["labels_on_pictures"][variant]["visible_share"] = {slab: float(lab[f"visible_{slab}"].sum() / max(lab[f"centreline_{slab}"].sum(), 1)) for slab in ("superficial", "deep")}
                    del lab
                folder = HERE / "renders" / device / variant
                folder.mkdir(parents=True, exist_ok=True)
                for slab, img in shot.images.items():
                    Image.fromarray(img).save(folder / f"{net_name}__s{SEED}__{slab}.png")
                t0 = time.time()
                pictures = {slab: np.asarray(shot.images[slab]) for slab in ("superficial", "deep")}
                results, _ = rm.measure_scan(pictures, um, device)
                t_cont = time.time() - t0
                t0 = time.time()
                try:
                    judged = st.scan_statistics({slab: img.astype(np.float32) for slab, img in shot.images.items()}, um, device)
                except Exception as error:  # the judge's rules can fail on a picture without wide vessels
                    judged = {slab: {"failed": repr(error)} for slab in shot.images}
                t_judge = time.time() - t0
                base = {"variant": variant, "net": net_name, "design": net_name.split("_")[0], "eye": net_name.split("_")[1], "device": device, "seed": SEED, "form": form, "switches": scene.switches.get("drawn"),
                        "white_v": shot.record.get("white_v"), "plateau_gain": shot.record.get("plateau_gain")}  # fmt: skip
                with rows_path.open("a") as handle:
                    slabs = list(results)
                    for i, slab in enumerate(slabs):
                        row = {**base, "slab": slab, **results[slab], **{f"judge_{k}": v for k, v in judged.get(slab, {}).items()}, "last": False}
                        handle.write(json.dumps(row, default=float) + "\n")
                    handle.write(json.dumps({**base, "slab": "all", **{f"judge_{k}": v for k, v in judged.get("all", {}).items()}, "last": True}, default=float) + "\n")
                sup = results["superficial"]
                print(f"{device} {net_name} {variant}: acquisition {cost['acquisition_seconds'][variant]} s, measures {t_cont:.0f} + {t_judge:.0f} s | sup: cut for 15 mm {sup.get('cut_for_15mm')}, rater {sup['cc_rater_rule']:.3f}, bead {sup.get('bead_cv', float('nan')):.3f}, floor {sup['floor_level']:.3f} / {sup['floor_grain']:.3f}"
                      f" | deep: cut {results['deep'].get('cut_for_15mm')}, rater {results['deep']['cc_rater_rule']:.3f}", flush=True)  # fmt: skip
            cost["peak_memory_mb"] = round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0)
            with cost_path.open("a") as handle:
                handle.write(json.dumps(cost, default=float) + "\n")
            del scene
    print(f"{device}: done, peak memory {round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0)} MB", flush=True)


if __name__ == "__main__":
    main()
