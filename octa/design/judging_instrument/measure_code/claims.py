"""The designers' claims that I could not reproduce, written by hand from the results
(work/tables/*.json, work/bench_*.json, work/insitu.json, work/renders/*/records.jsonl).

    python -I claims.py  -> work/claims.json

Each entry: designer, claim (with the designer's numbers), what I measured, verdict.
Numbers that depend on runs still to come are filled from the result files where they exist.
"""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE.parent / "work"


def cost_text() -> dict:
    """Seconds and peak memory of single clean runs on the stand-ins (jobs cost3, cost6p, cost3m, cost6m)."""
    out = {}
    for proto in ("physics", "export"):
        for tag in ("cost3", "cost6p", "cost3m", "cost6m"):
            path = WORK / "renders" / tag / proto / "records.jsonl"
            if path.exists():
                rows = [json.loads(line) for line in path.read_text().splitlines()]
                out[f"{proto}/{tag}"] = {"seconds": [r["seconds"] for r in rows], "peak_mb": max(r["peak_rss_mb"] for r in rows), "segments": rows[0]["segments_in_field"], "net": rows[0]["net"], "preset": rows[0]["preset"]}
    return out


def main() -> None:
    cost = cost_text()

    def c(key: str) -> str:
        e = cost.get(key)
        if e is None:
            return "not run"
        return f"{min(e['seconds']):.1f} to {max(e['seconds']):.1f} s, peak {e['peak_mb'] / 1024:.2f} GB ({e['net']}, {e['segments']} segments in the field)"

    claims = [
        {
            "designer": "both",
            "claim": "Rendered slabs are 30 to 40 % darker than real ones because of the stand-in's capillaries (thin volume: 'rendered medians are 30 to 40 % low ... stand-in capillaries of 5.6 um lumen peak at 0.3 of the plateau'; export: brightest structures of deep slabs 144 against 180, 'depends on the network').",
            "measured": "Median grey of the superficial slab, stand-in / the three designs / real: thin volume 27 / 24 to 27 / 46 (AngioVue), 46 / 38 to 44 / 63 (Triton), 28 / 26 to 27 / 43 (PLEX); export 68 / 74 to 78 / 46, 66 / 72 to 76 / 63, 64 / 70 to 76 / 43. Only the thin-volume prototype is dark, the designs' networks (lumens 6.1 to 6.8 um) are as dark as the stand-in, and the export prototype is too bright on the same networks. Deep slabs: real deep exports are shown about 1.25 times brighter than the same structures in the combined slab (39 ROSE-1 scans).",
            "verdict": "Not reproduced as a cause. The darkness is the thin-volume instrument's (axial gate of 18 um: a lone 6 um capillary reads 0.23 of the plateau, 0.52 in the export prototype); the dim deep slabs are in good part a display factor.",
        },
        {
            "designer": "thin volume",
            "claim": "Peak of thin vessels / plateau: 0.669 rendered against 0.640 real (AngioVue, meets), 0.654 against 0.561 (Triton, near), 0.633 against 0.643 (PLEX, meets).",
            "measured": "Capillary ridges by my rule on the same stand-in: 0.300 against 0.556 real (AngioVue), 0.371 against 0.513 (Triton), 0.464 against 0.514 (PLEX). His rule keeps only ridges whose flanks both fall by half the peak, which leaves out the capillary mesh; his own text says capillaries peak at 0.3.",
            "verdict": "Not reproduced. The typical capillary of his AngioVue rendering is about half as bright as a real one.",
        },
        {
            "designer": "thin volume",
            "claim": "Median grey of the superficial slab 27.5 against 46 (AngioVue), 45.5 against 63 (Triton), 28 against 43 (PLEX): verdict 'near'.",
            "measured": "The numbers are right (27, 46, 28). They are 3.9, 4.6 and 3.4 SDs of the real pictures below the real median (41 %, 27 %, 35 %).",
            "verdict": "Numbers reproduced, verdict not: these are misses.",
        },
        {
            "designer": "thin volume",
            "claim": "Needs from the vessel model: anatomical lumens of 7 to 8 um; 'with lumens times 1.35 the superficial median grey rises from 27 to 37 (real 46)'.",
            "measured": "27 to 37 on the stand-in is reproduced exactly. On the designs' networks without speeds: 38 to 44 at times 1.2, 43 to 50 at times 1.35; every capillary 8 um: 40 to 44. But the slab of both complexes, right as built (64 to 68 against 67), then reads 82 to 93 and its density 0.71 to 0.79 against 0.49.",
            "verdict": "Reproduced for the superficial slab; as a cure it fails, because the same lumens make the combined slab 25 to 40 % too bright.",
        },
        {
            "designer": "thin volume",
            "claim": "Grain of wide vessels (SD of grey / plateau) 0.193 against 0.159 (AngioVue), 0.126 against 0.103 (Triton), 0.228 against 0.198 (PLEX): meets.",
            "measured": "Coefficient of variation along the centre line of wide vessels: 0.141 against 0.098 real (AngioVue, +3.8 SD), 0.074 against 0.062 (Triton, near), 0.149 against 0.076 (PLEX, +5.1 SD); on the designs' networks 0.137 to 0.146, 0.079 to 0.085, 0.112 to 0.151.",
            "verdict": "Not reproduced for AngioVue and PLEX: wide vessels are 40 to 100 % too grainy along their course.",
        },
        {
            "designer": "thin volume",
            "claim": "Bench, brightness: a round vessel of 5 / 8 / 15 / 30 um peaks at 0.24 / 0.45 / 0.78 / 0.97 of the plateau (AngioVue 3 mm).",
            "measured": "0.19 / 0.33 / 0.68 / 0.96 at the depth of the superficial bed (62 um), 0.23 / 0.41 / 0.72 / 0.97 at 115 um, 0.18 / 0.32 / 0.67 / 0.95 at 157 um (peak above the surroundings over the plateau, noise-free export).",
            "verdict": "Reproduced only at the depth of the intermediate bed; in the superficial and deep beds a capillary is 0.05 to 0.13 dimmer than he states (his B scales with the reflectance of the layer).",
        },
        {
            "designer": "thin volume",
            "claim": "Bench, Yao 2021: Otsu width minus lumen +6.0 um at 3 mm (near the published +4.7) and +6.6 um at 6 mm.",
            "measured": "+3.8 um noise-free and -1.0 um with its nominal noise at 10 um sampling; +8.1 and +2.7 um at 18 um sampling. At half height its vessels of 45 and 75 um are +0.7 and -0.6 um wider than their lumen.",
            "verdict": "Not reproduced. Otsu's threshold depends on what else the picture holds; with noise its wide vessels come out narrower than their lumen.",
        },
        {
            "designer": "both",
            "claim": "Smallest drawn width 15 um (13 um without smoothing or in the smallest noisy piece) against Mo's 11 um: misses.",
            "measured": "Phantoms: 14.5 um (thin volume) and 15.0 um (export) noise-free, reproduced. But read as Mo read (export enlarged eight times, steepest points), the narrowest capillary ridge of a real ROSE-1 picture is 11.3 um (median of 39 pictures) and of a rendering 11.7 to 11.9 um (thin volume) and 11.4 to 11.7 um (export); a line one pixel wide reads 10/9 pixel = 11.0 um. Smallest noisy phantom piece read the same way: 10.0 um and 12.5 um.",
            "verdict": "The miss is not a miss: 11 um is the pixel of the 304 grid, and both prototypes have it.",
        },
        {
            "designer": "export",
            "claim": "Mo's widening is met: +5.5 um (SD 0.9) for lumens of 14 um and more.",
            "measured": "Reproduced for those lumens (+5.3 to +5.4 um). Over lumens distributed like Mo's (mean 14.2 um): +6.2 to +6.6 um with a slope of -0.15 to -0.17 um per um (+10 um at 3.6 um, +5 um at 38.7 um); inside a rendered eye more (section 5.9). Mo found no dependence on the lumen.",
            "verdict": "Met for the wide half of Mo's sample only; the widening is not independent of the lumen in either prototype.",
        },
        {
            "designer": "export",
            "claim": "Deep slabs: brightest structures 144 against 180 (AngioVue) and 149 against 196 (Triton); depends on the network.",
            "measured": "99th percentile of the deep slab: real 203 and 215; stand-in 170 and 176; the designs' networks 181 to 190 and 192 to 208 (near). In real ROSE-1 scans the deep export is about 1.25 times brighter than the same structures in the export of both complexes; in this prototype 1.0 times.",
            "verdict": "Partly reproduced: the designs' networks close half of the gap, the rest is the display scale of the deep slab.",
        },
        {
            "designer": "export",
            "claim": "Motion lines, AngioVue 3 mm: real 0.00 bright rows per picture (no detectable lines to fit on).",
            "measured": "My detector (validated on planted lines, section 7) finds 0.31 line events per picture along rows in ROSE-1 (0.08 bright lines, 0.23 breaks) and 0.33 along columns.",
            "verdict": "Not reproduced: real AngioVue pictures hold breaks at about one picture in four.",
        },
        {
            "designer": "export",
            "claim": "Cost at 3 mm: scene 1.0 to 1.5 s, acquisition 0.5 to 0.6 s, peak memory 0.4 GB; at 6 mm scene 1.8 to 3.5 s, acquisition 0.6 to 1.4 s, 0.4 to 0.7 GB.",
            "measured": f"One process, scene and acquisition together: stand-in 3 mm {c('export/cost3')}; stand-in 6 mm (PLEX) {c('export/cost6p')}; design 'mesh' 3 mm {c('export/cost3m')}; design 'mesh' 6 mm (PLEX) {c('export/cost6m')}.",
            "verdict": "Reproduced on the stand-ins (0.9 s per acquisition once the scene exists, 0.37 and 0.67 GB); on the designs' networks 2 to 20 s and up to 0.9 GB.",
        },
        {
            "designer": "thin volume",
            "claim": "Cost: 3.7 to 4.8 s at 3 mm and 7.7 to 12.1 s at 6 mm per call; peak memory 0.71 to 0.87 GB at 3 mm, 1.0 to 1.6 GB at 6 mm.",
            "measured": f"One process: stand-in 3 mm {c('physics/cost3')}; stand-in 6 mm (PLEX) {c('physics/cost6p')}. On the designs' networks (50,000 to 99,000 segments in the field at 3 mm, 214,000 to 370,000 at 6 mm) a call took 18 to 43 s at 3 mm and 43 to 70 s at 6 mm, with a peak of 1.2 and 2.1 GB over a batch (machine shared, load 3 to 6).",
            "verdict": "Memory reproduced on the stand-ins (0.84 and 1.54 GB), time about twice his on this shared machine; on the designs' networks, which hold five times the segments, three to five times the time and 2.1 GB at 6 mm, above the 2 GB asked of one process.",
        },
    ]
    (WORK / "claims.json").write_text(json.dumps(claims, indent=1) + "\n")
    print(len(claims), "claims written")


if __name__ == "__main__":
    main()
