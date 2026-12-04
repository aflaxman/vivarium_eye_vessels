"""Build claims_checked.json from the colleague's claims table and the verdicts of this check.

Usage: python -I build_checked.py CLAIMS_JSON SOURCES_JSON OUT_JSON
Refuses to write when a row of the claims table has no verdict, a verdict names no row, or a corrected row lacks
"was" / "is". Prints the counts.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from verdicts import VERDICTS  # noqa: E402

DOI = "https://doi.org/"

REPORT_LEVEL = [
    {
        "where": "section 1, item 3; section 7c",
        "statement": "About 2 % of traced tubes carry no red cell",
        "finding": "The source gives eight tubes and no denominator (row Q4-02): a lower bound, not an estimate.",
    },
    {
        "where": "section 1, item 3; section 4; section 7c",
        "statement": "a fall of retinal flow by more than half removes 4 % of the skeleton",
        "finding": "Does not follow: flow after 15 minutes of oxygen, angiograms after one minute (rows Q3-06, Q3-07).",
    },
    {
        "where": "section 1, item 4; section 3",
        "statement": "What goes missing is not the thin capillary",
        "finding": "Among capillaries calibre does not decide (10.2 against 10.1 um; 7.4 against 7.0 um); the pig paper itself "
        "reports that vessels under 10 um are the ones underrepresented (row Q2-08).",
    },
    {
        "where": "section 1, item 5; section 2; section 7g",
        "statement": "every background pixel of a real AngioVue image lies in a small cell of 1200 um2",
        "finding": "The equality of summed area and background is an identity of the method; the picture is a dilated skeleton "
        "of a full-thickness slab (row Q1-21). For the superficial slab the evidence is Kraker 2020: a five-frame average "
        "has about 1890 background regions of 2003 um2 in 8.0 mm2 (row Q1-23).",
    },
    {
        "where": "section 2, free ends per length",
        "statement": "26.8 per mm of skeleton in one AngioVue frame, 14.8 after five and 11.7 after ten frames",
        "finding": "These include about 34 ends per ROI at the ROI border; interior about 23, 11 and 8 per mm (row Q1-06). In Mo "
        "2017 'one frame' is the reference frame picked as the best of ten; in Schmidt 2019 the best of ten and the "
        "first frame acquired give the same 32 %.",
    },
    {
        "where": "section 7f",
        "statement": "What a device slab contains is uncertain by a factor of two",
        "finding": "A factor of 1.1 to 1.5 (rows Q5-11, Q2-04). The larger uncertainty is the pipeline: one bed, one device, "
        "13.6 mm-1 (Mase 2016) and 22.6 to 25.0 mm-1 (Mo 2017) (row Q5-10).",
    },
    {
        "where": "section 7e",
        "statement": "it is worth checking which width the 8.6 um of the chain is",
        "finding": "Answered by Su 2016 (PMC page extract): 'the focal beam diameter (1/e2) was found to be 14.6 um, and the FWHM "
        "diameter was 8.6 um'. The chain's 8.6 um and the published 14.6 um are one beam.",
    },
    {
        "where": "section 7h",
        "statement": "On Cirrus and PLEX Elite a single frame carries false vessel pieces; a chain that only removes signal "
        "cannot give the first",
        "finding": "Not shown. The authors name fewer discontinuities and 'artefactual spines'; the averaged picture is a "
        "re-imported registered stack (row Q1-08). Rough vessel edges alone lengthen a skeleton by spurs.",
    },
    {
        "where": "section 4, speed",
        "statement": "At the 3.3 to 10 ms of commercial devices even the slower of the two example capillaries is at 95 % or more",
        "finding": "94.5 % at 3.3 ms; the example values are not in the text of Hwang 2025. The decay rate was measured on a "
        "research swept source (four healthy subjects); for AngioVue hardware the phantom of Su 2016 saturates at "
        "5.8 mm/s, a conflict the earlier notes already record (row Q3-03).",
    },
    {
        "where": "section 2, repeatability",
        "statement": "The decay constant of single segments repeats with a coefficient of variation of 0.16 to 0.19",
        "finding": "Mean and median over four repeated volumes of one healthy subject (row Q1-19).",
    },
]

CONCLUSIONS = [
    "Mechanism c (segments of low red-cell flux). The report's verdict 'few segments are dark, a few per cent' rests on "
    "human arguments that do not carry after the check: the 1.8 % is a ratio the source does not give and a lower bound "
    "(Ding 2026); '-4 % of skeleton for a fall of flow by more than half' joins a flow measured after 15 minutes of oxygen "
    "with angiograms taken after one minute (Werkmeister 2015, Abdolahi 2021); the constant density at longer interscan "
    "times is a binary density of five-scan averages in the central 1.5 mm (Kaizu 2022); the 0.06 mm per mm2 comes from "
    "pictures that a denoiser trained on angiograms has passed (Gao 2025). What still speaks against many dark segments is "
    "the device total that repeats to 3 % (Khan 2020), stalls under 2 % in animals, and, next to the FAZ only, lengths that "
    "agree with adaptive optics within 4 to 6 % (Mo 2016, skeletons cleaned by an expert, mostly diseased eyes). Away from "
    "the FAZ, at the 0.5 to 1.5 mm of the test regions, the share of capillary segments that one acquisition does not show "
    "as wholes has no upper bound in human data; it has to stay an open quantity, not be taken as a few per cent.",
    "Mechanism f, superficial slab at 0.5 to 1.5 mm. The argument against a surplus, 'what a device slab contains is "
    "uncertain by a factor of two', shrinks to a factor of 1.1 to 1.5 (35 to 48 % of thresholded area by sector against "
    "32 % of crossings; the 40.5 % of Kaizu 2017 is of about 42 chosen vessels with an unsure depth label). What limits "
    "the comparison is the pipeline: one bed on one device gives 13.6 and 22.6 to 25.0 mm-1 in two publications. A rendered "
    "length can be judged against a published one only through the same pipeline; 'open' stays, for another reason.",
    "Conclusion g (the two measures depend on processing) stands, with other evidence: the Szpernal equality is an identity "
    "of the method on a dilated skeleton of a full-thickness slab; the superficial-slab evidence is Kraker 2020 (five-frame "
    "average: about 1890 background regions of 2003 um2 in 8.0 mm2, 233 end points per mm2). The end points per mm from Mo "
    "2017 include about 34 border ends per ROI (interior about 23, 11 and 8 per mm at 1, 5 and 10 frames), and its 'one "
    "frame' is the reference frame picked as the best of ten, so a usual acquisition of that slab is more broken than "
    "its baseline (in Schmidt 2019 the best of ten and the first frame acquired give the same 32 %).",
    "Added conclusion h (a single Cirrus or PLEX Elite frame carries false vessel pieces that a chain which only removes "
    "signal cannot give) is not supported as stated: the authors name fewer discontinuities and 'artefactual spines', and "
    "the averaged picture is a re-imported registered stack. This evidence does not call for a false-vessel term: rough "
    "vessel edges alone lengthen a skeleton by spurs.",
    "Short answer 4 changes from 'what goes missing is not the thin capillary' to: among capillaries calibre does not "
    "predict which one is missed, but vessels under 10 um as a class are the ones underrepresented (Yu PK 2021, abstract).",
    "Short answer 1 is narrower than written: 'one acquisition holds 90 % of the length' rests on one study (Mo 2017, best "
    "of ten frames, adaptive threshold on a picture resized six times); the agreement with adaptive optics next to the FAZ "
    "(Mo 2016) is that of skeletons cleaned by an expert in a group of 4 healthy and 11 diseased eyes.",
    "The check asked for in mechanism e is closed: 8.6 um is the full width at half maximum and 14.6 um the 1/e2 diameter "
    "of the same AngioVue beam (Su 2016), so the beam of the chain agrees with the published resolution.",
    "Unchanged and still unresolved: 'speed hardly sets brightness' comes from a research swept source and from Canon "
    "averages; on AngioVue hardware the only calibration is a phantom that saturates at 5.8 mm/s.",
]

MISSING = [
    {
        "finding": "Four devices on the same 19 healthy eyes, single acquisitions, graded: continuity of small vessels in the "
        "superficial slab (score -100 to 100) and number of successive bifurcations that can be followed from a main branch "
        "towards the capillary end.",
        "number": "continuity: Cirrus 74, AngioVue 53, Triton 16, Spectralis prototype -58; bifurcations: AngioVue 2.5 +- 1.2, "
        "Cirrus 2 +- 0.9, Triton 1.3 +- 0.7, Spectralis 0.5 +- 0.6; AngioTool density 46.5 to 48.7 % on all four",
        "source": "Munk et al. 2017, PLoS One 12:e0177059, " + DOI + "10.1371/journal.pone.0177059",
        "read": "full text",
        "bears_on": "Partly fills 'not found 1' (Triton, Spectralis): a published per-device measure of continuity in one "
        "acquisition, simple to apply to renderings; mechanisms a and e, conclusion g.",
    },
    {
        "finding": "Share of the parafoveal ring (1 to 3 mm, FAZ and large vessels left out) that lies more than 30 um from the "
        "nearest vessel skeleton, AngioVue, single acquisitions, 15 normal eyes (47 +- 22 years). The paper shows in a "
        "figure that one discontinuity merges two intercapillary areas into one large one while the distance map hardly "
        "changes.",
        "number": "superficial 3.8 +- 1.1 %, deep 3.2 +- 0.6 %, full retina 2.7 +- 0.7 % (3x3 mm); 8.1 +- 1.9 % parafovea on 6x6 mm; "
        "test-retest SD 0.54 points",
        "source": "Chen et al. 2021, Am J Ophthalmol 222:256, " + DOI + "10.1016/j.ajo.2020.09.007",
        "read": "full text (author manuscript)",
        "bears_on": "A measure of open ground that does not depend on cells being closed, with healthy values for one "
        "acquisition; conclusion g; mechanism f (the bed of one acquisition is dense by this measure).",
    },
    {
        "finding": "ANIMAL. Plasma tracers show more of the microvasculature than red cells do: 'the low hematocrit and long "
        "latency between RBCs in capillaries make these OCTA signals discontinuous'.",
        "number": "41 % more microvasculature in healthy mouse skin after a plasma contrast agent (59 % in tumours)",
        "source": "Si et al. 2018, ACS Nano 12:11986, " + DOI + "10.1021/acsnano.8b03862",
        "read": "abstract",
        "bears_on": "Mechanisms b and c (for): the one in vivo number for what a red-cell angiogram lacks against plasma; skin, "
        "not retina.",
    },
    {
        "finding": "ANIMAL (mouse cortex, Doppler OCT, not angiography): single red cells pass as separate phase spikes; a plasma "
        "tracer raises the share of the capillary bed with measurable flow.",
        "number": "fill factor 17.63 % to 58.21 %",
        "source": "Pan et al. 2014, Neuroimage 103:492, " + DOI + "10.1016/j.neuroimage.2014.08.051",
        "read": "full text (author manuscript)",
        "bears_on": "Mechanism b (for, as a statement about what one OCT voxel sees of single-file cells).",
    },
    {
        "finding": "ANIMAL (rat retina): 'Post-contrast OCT angiograms show increased and more homogenous signal in retinal "
        "microvasculature'; capillaries that dive enhance most. Mouse brain: 'capillaries where red blood cells are flowing "
        "slowly and discontinuously'.",
        "number": "none",
        "source": "Bernucci et al. 2018, Biomed Opt Express 9:1020, " + DOI + "10.1364/BOE.9.001020; Tang et al. 2019, J Biomed "
        "Opt 24:036005, " + DOI + "10.1117/1.JBO.24.3.036005",
        "read": "PMC page extract; abstract",
        "bears_on": "Mechanisms b, c and d (for, qualitative): the red-cell signal of the retinal bed is uneven between "
        "capillaries.",
    },
    {
        "finding": "Beam of the AngioVue hardware in a model eye: 1/e2 diameter 14.6 um, full width at half maximum 8.6 um.",
        "number": "14.6 um and 8.6 um",
        "source": "Su et al. 2016, J Biomed Opt 21:086015, " + DOI + "10.1117/1.JBO.21.8.086015",
        "read": "PMC page extract",
        "bears_on": "Mechanism e: closes the question the report leaves open.",
    },
    {
        "finding": "Canon HS100, 33 eyes with branch vein occlusion, five cubes averaged: length density and fractal dimension fall, "
        "diameter index rises, area density does not change; fewer microaneurysms after averaging.",
        "number": "direction only (abstract)",
        "source": "Uji et al. 2020, Graefes Arch Clin Exp Ophthalmol 258:1639, " + DOI + "10.1007/s00417-020-04713-9",
        "read": "abstract",
        "bears_on": "Mechanism a; same direction as Cirrus on a third device; diseased eyes.",
    },
]

NOT_CHECKABLE = [
    "Numbers of Uji 2017 and Uji 2018 (Cirrus, nine frames): no values in the abstracts, no open full text, and none of the "
    "open articles that cite them quotes a value.",
    "Arya 2018 beyond its abstract (which three devices; whether 'within 1 %' is relative).",
    "An 2018 beyond its abstract (how the density of 'vascular structures' was measured).",
    "The number of lines of the grid in An 2021 (supplementary figure; the publisher's site refuses the request), on which "
    "the 13 mm-1 of the superficial bed depends.",
    "The connectivity values of Wang J 2017 (part of row Q3-13) and the one arrest in 92 capillaries of Gu 2018 (part of row "
    "Q4-07): the publisher gives PubMed Central no XML and the pages were not opened.",
    "The example decay rates 0.88 and 1.99 per ms (row Q3-03): not in the text of Hwang 2025.",
    "The exact region of the 42.0 mm-1 of Pinhas 2014 ('the central 400 um' excluded): the page extract does not settle it.",
    "Values that the sources give only in figures: Kawai 2021, Kadomoto 2020, Yuan 2024.",
    "Tan 2015 (not used in a row): abstract only.",
]

NEW_SOURCES = {
    "Munk2017": ("Munk MR et al. 2017. OCT-angiography: A qualitative and quantitative comparison of 4 OCT-A devices. PLoS One 12:e0177059", "10.1371/journal.pone.0177059"),
    "ChenS2021": ("Chen S et al. 2021. Geometric Perfusion Deficits: A Novel OCT Angiography Biomarker for Diabetic Retinopathy Based on Oxygen Diffusion. Am J Ophthalmol 222:256-270", "10.1016/j.ajo.2020.09.007"),
    "Si2018": ("Si P et al. 2018. Gold Nanoprisms as Optical Coherence Tomography Contrast Agents in the Second Near-Infrared Window for Enhanced Angiography in Live Animals. ACS Nano 12:11986-11994", "10.1021/acsnano.8b03862"),
    "Pan2014": ("Pan Y et al. 2014. Ultrasensitive detection of 3D cerebral microvascular network dynamics in vivo. Neuroimage 103:492-501", "10.1016/j.neuroimage.2014.08.051"),
    "Bernucci2018": ("Bernucci MT, Merkle CW, Srinivasan VJ. 2018. Investigation of artifacts in retinal and choroidal OCT angiography with a contrast agent. Biomed Opt Express 9:1020-1040", "10.1364/BOE.9.001020"),
    "Tang2019": ("Tang J et al. 2019. Normalized field autocorrelation function-based optical coherence tomography three-dimensional angiography. J Biomed Opt 24:036005", "10.1117/1.JBO.24.3.036005"),
    "Uji2020": ("Uji A et al. 2020. Effect of image averaging on optical coherence tomography angiography data in eyes with branch retinal vein occlusion. Graefes Arch Clin Exp Ophthalmol 258:1639-1648", "10.1007/s00417-020-04713-9"),
}

SEARCHES = [
    "PubMed: optical coherence tomography angiography image averaging Triton vessel density (4 hits, the colleague's four)",
    "PubMed: Spectralis OCT angiography averaging multiple en face images retinal capillary (0)",
    "PubMed: (OCT angiography OR OCTA) AND (Spectralis OR Triton OR OCTARA) AND (averaging OR averaged) AND (retinal OR capillary) (4; none compares one acquisition with an average in healthy eyes)",
    "PubMed: Munk OCT-angiography qualitative quantitative comparison devices (1: Munk 2017)",
    "PubMed: Bernucci Srinivasan contrast agent optical coherence tomography angiography artifacts (1: Bernucci 2018)",
    "PubMed: capillary velocimetry optical coherence tomography red blood cell passage (1: Tang 2017)",
    "PubMed: (OCTA) AND (averaging OR averaged) AND (endpoints OR connectivity OR continuity OR discontinu*) AND retina* (11; new: Uji 2020, Cheng 2021)",
    "PubMed: (optical coherence tomography angiography) AND capillar* AND (erythrocyte* OR red blood cell*) AND (gap* OR intermittent OR single-file OR sparse OR discontinu*) (3: Tang 2019, Si 2018, Wang 2024)",
    "PubMed: Intralipid optical coherence tomography capillary (angiography OR Doppler) (hematocrit OR latency OR red blood cells) (4: Pan 2014 new)",
    "PubMed: \"geometric perfusion deficits\" (14: Chen 2021)",
    "PubMed: (OCT angiography) AND capillar* AND (repeated OR consecutive OR sequential scans) AND (intermittent OR variab* OR fluctuat*) AND (healthy OR normal) (1; device totals only)",
    "PubMed: Nesper Fawzi parafoveal capillary vascular anatomy connectivity (1: Nesper 2018, already held by the earlier research)",
    "Four queries with too many terms returned nothing and were replaced by the ones above.",
]


def main() -> None:
    claims = json.loads(Path(sys.argv[1]).read_text())
    sources = {s["key"]: s for s in json.loads(Path(sys.argv[2]).read_text())}
    ids = [c["id"] for c in claims]
    missing = [i for i in ids if i not in VERDICTS]
    extra = [i for i in VERDICTS if i not in ids]
    if missing or extra:
        raise SystemExit(f"rows without verdict: {missing}; verdicts without row: {extra}")
    rows = []
    for claim in claims:
        verdict = VERDICTS[claim["id"]]
        if verdict["status"] not in ("confirmed", "corrected", "not_checkable"):
            raise SystemExit(f"{claim['id']}: unknown status {verdict['status']}")
        if verdict["status"] == "corrected" and not (verdict.get("was") and verdict.get("is")):
            raise SystemExit(f"{claim['id']}: corrected without was / is")
        row = {
            "id": claim["id"],
            "claim": claim["claim"],
            "number": claim["number"],
            "source": claim["source"],
            "source_links": [DOI + sources[k]["doi"] for k in claim["source_keys"] if sources.get(k, {}).get("doi")],
            "read_by_colleague": claim["read"],
            "derived_by_colleague": claim["derived_here"],
            "bears_on": claim["bears_on"],
            "status": verdict["status"],
            "read_in_this_check": verdict["how"],
            "found_in_source": verdict["evidence"],
        }
        if verdict["status"] == "corrected":
            row["was"] = verdict["was"]
            row["is"] = verdict["is"]
        if verdict.get("note"):
            row["note"] = verdict["note"]
        rows.append(row)
    counts = {s: sum(1 for r in rows if r["status"] == s) for s in ("confirmed", "corrected", "not_checkable")}
    out = {
        "about": {
            "what": "Re-reading of the literature report on what one OCT angiography acquisition shows of the capillary bed. "
            "Every row of the colleague's claims table with a verdict; statements of the report that change; what a "
            "search of an hour added.",
            "date": "2026-12-03",
            "attribution": "Based on articles retrieved from PubMed and PubMed Central; the link of each article is with its row.",
            "how": "54 full texts fetched from PubMed Central by identifier for this check (scripts/get.py; 51 of the "
            "report's sources and three new ones) and searched for the passage and the table of each number; the data "
            "table of Mo 2017 downloaded again from the publisher and summarised with an own reader "
            "(scripts/mo2017_s1.py); eight articles whose publishers give PubMed Central no XML read as page extracts "
            "with verbatim quotes asked for (a small model makes the extract, so these are one step from the text); "
            "16 abstracts from PubMed; Chan 2012 from the authors' accepted manuscript kept by the earlier research.",
            "rows": len(rows),
            "counts": counts,
            "note_on_files": "No report.md was written for this check: the instructions under which this agent runs forbid "
            "it to write report files in Markdown, and the colleague's log records that the same rule stopped "
            "the writing tool there. The written account is in this file and in the structured answer of the "
            "step; the running log is log.md beside it.",
        },
        "claims": rows,
        "report_statements_that_change": REPORT_LEVEL,
        "conclusions_that_change": CONCLUSIONS,
        "missing_found_within_an_hour": MISSING,
        "not_checkable": NOT_CHECKABLE,
        "sources_added": [{"key": k, "citation": v[0], "link": DOI + v[1]} for k, v in NEW_SOURCES.items()],
        "searches": SEARCHES,
    }
    Path(sys.argv[3]).write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    print(counts, "rows", len(rows))


if __name__ == "__main__":
    main()
