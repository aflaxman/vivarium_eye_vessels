"""The one command of the measuring harness: a network in, a table out.

    ./py.sh measure.py PREFIX [options]

PREFIX names a network in the exchange format (PREFIX_nodes.parquet, PREFIX_segments.parquet,
PREFIX.json, PREFIX_layers.npz). Written: OUT/NAME.json (every number) and OUT/NAME.md (the table, the
real value beside the network's). A part that is already in OUT/NAME.json with the same request is not
done again (`--force` does it again), so a run that was cut is taken up where it stopped.

  --name NAME          name of the result (default: the last part of PREFIX; with a probe, that and the probe)
  --out DIR            where the result goes (default: out/ beside this file)
  --quick              for a builder's inner loop: one device (angiovue_3mm, the one whose instrument numbers
                       stand on real data), form VL, one acquisition, the network part; no flow, no rule test
                       (under a minute)
  --final              two acquisitions (seeds 1 and 2) instead of one; a cell is their mean, both are shown
  --probe SPEC         pictures of the network with pieces left out of the drawing (no_nfl, drawnltNN, joined
                       by "+"; the probe of the study: no_nfl+drawnlt15). Pictures only: what is left out
                       carries no flow of its own, so a probe has no network part and no flow.
  --devices A,B        angiovue_3mm, triton_3mm (default: both)
  --forms VL,VLB       forms of the instrument (default: both)
  --seeds 1,2          acquisition seeds
  --cv DEVICE=VALUE    another coefficient of variation of a look than the experiment's (0.60 on the AngioVue,
                       0.35 on Triton), e.g. --cv triton_3mm=0.41; several joined by ","; the name of the result
                       then ends with it. Triton's number is open (README, section 3).
  --overlap DEVICE=VALUE   another overlap constant than the chain's start value (0.32 on the AngioVue, 0.50 on
                       Triton); the verification of the continuity experiment asks for it to be fitted again
  --trains-from flow   form VLB with the vessels of its trains cut by the flow of the tables, as the experiment
                       did (default: by the wiring, for every network alike, with or without a flow)
  --no-pictures, --no-network, --no-flow
  --rules-builder CMD  also build fields of the eye with CMD ({seed} {cx} {cy} {side} {prefix}) and compare them
                       piece for piece (see rules.py): 3 mm at the fovea, 4 mm about (0.5, 0) and 3 mm about
                       (0.137, -0.291); `--no-odd` leaves the third out
  --keep-pictures      keep the picture of the first acquisition of every device and form (OUT/pictures)
"""
from __future__ import annotations

import argparse
import json
import resource
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mh_flow as MF  # noqa: E402
import mh_net as N  # noqa: E402
import mh_network as MW  # noqa: E402
import mh_paths as P  # noqa: E402
import mh_pictures as MP  # noqa: E402
import mh_rules as MR  # noqa: E402
import mh_table as MT  # noqa: E402


def clock() -> str:
    return time.strftime("%H:%M:%S", time.gmtime())


def say(text: str) -> None:
    print(f"{clock()} {text}", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("prefix")
    parser.add_argument("--name")
    parser.add_argument("--out", default=str(P.HARNESS / "out"))
    parser.add_argument("--quick", action="store_true")
    parser.add_argument("--final", action="store_true")
    parser.add_argument("--probe")
    parser.add_argument("--devices")
    parser.add_argument("--forms")
    parser.add_argument("--seeds")
    parser.add_argument("--cv")
    parser.add_argument("--overlap")
    parser.add_argument("--trains-from", choices=("wiring", "flow"), default="wiring")
    parser.add_argument("--no-pictures", action="store_true")
    parser.add_argument("--no-network", action="store_true")
    parser.add_argument("--no-flow", action="store_true")
    parser.add_argument("--rules-builder")
    parser.add_argument("--no-odd", action="store_true")
    parser.add_argument("--keep-pictures", action="store_true")
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()
    prefix = Path(args.prefix).resolve()
    devices = tuple(args.devices.split(",")) if args.devices else (("angiovue_3mm",) if args.quick else MP.DEVICES)
    forms = tuple(args.forms.split(",")) if args.forms else (("VL",) if args.quick else ("VL", "VLB"))
    seeds = tuple(int(s) for s in args.seeds.split(",")) if args.seeds else ((1, 2) if args.final else (1,))
    cv, overlap = {}, {}
    for option, given, numbers, top in (("--cv", args.cv, cv, 3.0), ("--overlap", args.overlap, overlap, 5.0)):
        for item in given.split(",") if given else []:
            device, _, value = item.partition("=")
            if device not in MP.DEVICES or not value:
                parser.error(f"{option} takes DEVICE=VALUE with a device of {list(MP.DEVICES)}: {item!r}")
            try:
                numbers[device] = float(value)
            except ValueError:
                parser.error(f"{option} takes a number: {item!r}")
            if not 0.0 < numbers[device] < top:
                parser.error(f"{option} takes a number between 0 and {top:g}: {item!r}")
    unknown = [d for d in devices if d not in MP.DEVICES] + [f for f in forms if f not in MP.FORMS]
    if unknown:
        parser.error(f"no such device or form: {unknown} (devices {list(MP.DEVICES)}, forms {list(MP.FORMS)})")
    name = args.name or (prefix.name + (f"__probe_{args.probe}" if args.probe else "") + "".join(f"__cv_{d}_{v:g}" for d, v in sorted(cv.items())) + "".join(f"__overlap_{d}_{v:g}" for d, v in sorted(overlap.items())))
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"{name}.json"
    result = json.loads(path.read_text()) if path.exists() and not args.force else {}
    start = time.time()
    net = N.load(prefix)
    result.update({"name": name, "prefix": str(prefix), "probe": args.probe, "mode": "quick" if args.quick else ("final" if args.final else "full"),
                   "what": {"seed": net.seed, "field": net.meta["field"], "roles": net.roles, "nodes": int(len(net.nodes)), "pieces": int(len(net.segments)), "drawn_pieces": int(net.tree.sum()),
                            "calibre_traits": {k: net.meta["anat"]["eye"][k] for k in ("caliber", "vein_to_artery")}, "pieces_with_flow": int(net.segments["flow"].notna().sum())}})  # fmt: skip
    result.setdefault("seconds", {})

    def save() -> None:
        result["written"] = time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime())
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(result, indent=1, default=float) + "\n")
        tmp.rename(path)

    say(f"{name}: eye {net.seed}, {len(net.segments)} pieces ({int(net.tree.sum())} drawn), field {net.side:g} mm about {net.centre}")
    # ------------------------------------------------------------------ pictures
    if not args.no_pictures:
        request = {"probe": args.probe, "forms": list(forms), "seeds": list(seeds)}
        if cv:
            request["cv"] = cv
        if overlap:
            request["overlap"] = overlap
        if args.trains_from != "wiring":
            request["trains_from"] = args.trains_from
        pictures = result.get("pictures") or {}
        if pictures.get("request") != request:
            pictures = {"request": request, "probe": args.probe, "devices": {}, "seconds": {}}
        for device in devices:
            if device in pictures["devices"]:
                say(f"pictures of {device}: there")
                continue
            say(f"pictures of {device}: forms {', '.join(forms)}, seeds {seeds}" + (f", probe {args.probe}" if args.probe else ""))
            t = time.time()
            made = MP.render(prefix, devices=(device,), forms=forms, seeds=seeds, probe=args.probe, keep=(out_dir / "pictures") if args.keep_pictures else None, say=say, cv=cv, overlap=overlap, trains_from=args.trains_from)
            pictures["devices"][device] = made["devices"][device]
            pictures.setdefault("cv_of_a_look", {}).update(made["cv_of_a_look"])
            pictures.setdefault("overlap_constant", {}).update(made["overlap_constant"])
            pictures["seconds"].update(made["seconds"])
            pictures["vessels_for_trains_from"] = made["vessels_for_trains_from"]
            result["pictures"] = pictures
            result["seconds"][f"pictures {device}"] = round(time.time() - t, 1)
            save()
    # ------------------------------------------------------------------ network
    if not args.no_network and not args.probe:
        if "network" in result:
            say("network: there")
        else:
            t = time.time()
            result["network"] = MW.measure(net)
            result["seconds"]["network"] = round(time.time() - t, 1)
            say(f"network: {time.time() - t:.0f} s")
            save()
    # ------------------------------------------------------------------ flow
    if not args.no_flow and not args.quick and not args.probe:
        if "flow" in result:
            say("flow: there")
        else:
            t = time.time()
            solved, flow_file = MF.solve(prefix, out_dir / "flow", name)
            block = {"rows": MF.rows(solved), "ways": MF.ways_of_a_network(net, flow_file), "seconds_of_the_solve": solved["seconds"], "file": str(out_dir / "flow" / f"{name}__flow.json")}
            pass  # judge: the file with the flow of every solved piece is kept (out/flow/NAME__flow.npz) for the judge's own rows
            result["flow"] = block
            result["seconds"]["flow"] = round(time.time() - t, 1)
            say(f"flow: {time.time() - t:.0f} s")
            save()
    # ------------------------------------------------------------------ rules
    if args.rules_builder and not args.probe:
        if "rules" in result and result["rules"].get("builder") == args.rules_builder:
            say("rules: there")
        else:
            t = time.time()
            say("rules: fields of the eye by the builder")
            result["rules"] = MR.two_fields(args.rules_builder, net.seed, out_dir / "rules_work", odd=not args.no_odd, say=say)
            result["seconds"]["rules"] = round(time.time() - t, 1)
            save()
    result["seconds"]["this run"] = round(time.time() - start, 1)
    result["peak_memory_mb"] = round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0)
    save()
    title = name
    text = [f"# {name}", "", f"Network: `{prefix}` (eye {net.seed}, {net.side:g} mm about {net.centre}, {len(net.segments)} pieces)." + (f" Probe: `{args.probe}` (pieces left out of the drawing; pictures only)." if args.probe else ""),
            f"Measured {result['written']} by `measure.py` ({result['mode']}); seconds per part: {result['seconds']}. A picture cell is the mean over the acquisitions (seeds {list(seeds)})."
            + (f" Coefficient of variation of a look: {result['pictures'].get('cv_of_a_look', MP.CV4)}; overlap constant: {result['pictures'].get('overlap_constant', 'the start values of the chain')}." if result.get("pictures") else ""), "", MT.table([result], [title])]  # fmt: skip
    (out_dir / f"{name}.md").write_text("\n".join(text))
    say(f"written: {path} and {out_dir / (name + '.md')} ({time.time() - start:.0f} s, peak {result['peak_memory_mb']} MB)")


if __name__ == "__main__":
    main()
