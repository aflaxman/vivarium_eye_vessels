"""Append the verification's sources and searches to plexuses.sources.json and plexuses.searches.json (entries are only added)."""
import json
import sys
from pathlib import Path

research = Path(sys.argv[1])
work = Path(sys.argv[2])
cit = json.loads((work / "new_citations.json").read_text())
TAG = "[added in verification] "


def src(pmid: str, read_as: str, says: str, url: str | None = None) -> dict:
    c = cit[pmid]
    if url is None:
        url = f"https://pmc.ncbi.nlm.nih.gov/articles/{c['pmc']}/" if c["pmc"] else f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/"
    return {"citation": c["citation"], "doi": c["doi"], "pmid": pmid, "url": url, "read_as": read_as, "what_it_says": TAG + says,
            "topic": "plexuses"}


new_sources = [
    src("29049718", "full text",
        "AngioVue montage of 8 x 8 mm on the disc in 10 healthy eyes: density of the radial peripapillary capillary plexus follows NFL thickness "
        "(R2 0.85) by a stacked-layer curve: none below an NFL thickness of 17.9 um, ceiling 84% of pixels, 19% apparent area density per 9 um "
        "layer at 15 um resolution, half the ceiling (42%) at 48 um; dense bed to about 5.0 mm superotemporally and 5.5 mm inferotemporally "
        "from the disc centre and above and below the macula."),
    src("25414179", "full text",
        "AOSLO fluorescein angiography within 800 um of the foveal centre in 16 healthy eyes (21 to 29 y): capillary length per area 42.0 +- 4.2 "
        "mm-1 (33 to 50) over 300 to 800 um, 35 mm-1 at 300 to 400 um, 46 mm-1 at 400 to 800 um; men 45.0 +- 3.0, women 40.0 +- 2.0; inferior "
        "44.0 +- 4.2, temporal 39.0 +- 5.4; rises with inner retinal thickness up to about 100 um; fellow eyes agree. (PubMed Central page read "
        "directly.)"),
    src("21228372", "abstract",
        "Dual-conjugate adaptive optics in 5 healthy subjects: FAZ area 0.302 +- 0.100 mm2; capillary length per area 38.0 +- 4.0 mm-1 from the "
        "FAZ to 500 um and 36.4 +- 4.0 mm-1 to 750 um from the foveal centre; no difference between quadrants."),
    src("42929705", "full text",
        "Population-based (Gutenberg Health Study), 1004 Caucasian adults of 45 to 84 y, Spectralis OCTA 10 x 10 deg, FAZ of the total retina "
        "measured manually: 0.27 +- 0.12 mm2, 5th to 95th percentile 0.08 to 0.47; women +0.04 mm2 (95% CI 0.03 to 0.06); -0.02 mm2 per mm of "
        "axial length, -0.01 after correction for magnification (P = 0.002); no association with age."),
    src("35580772", "abstract",
        "Population-based (Singapore Malay Eye Study), 1184 eyes of 749 adults over 50 y, Optovue OCTA: FAZ area 0.32 +- 0.11 mm2, perimeter "
        "2.14 +- 0.38 mm; superficial vessel density 45.1 +- 4.2%, deep 44.4 +- 5.2%; larger FAZ in women and in shorter eyes."),
    src("42878569", "full text",
        "PLEX Elite 200 kHz montage of 3 x 3 mm scans to 9 mm temporal, 10 healthy control eyes: flow-pixel density at 1 to 3 / 4 to 6 / 7 to 9 "
        "mm: SVP 38.2 +- 4.3 / 24.4 +- 4.1 / 20.6 +- 4.2%; ICP 27.8 +- 4.1 / 13.7 +- 5.5 / 4.1 +- 2.9%; DCP 30.6 +- 5.1 / 22.4 +- 7.0 / 22.7 "
        "+- 5.2%; the DCP plateaus beyond about 6 mm; the ICP is nearly absent at 7 to 9 mm. Same slabs as Lavia 2020, levels 5 to 12 points "
        "higher."),
    src("34003897", "full text",
        "12 x 12 mm swept-source OCTA, superficial slab; 35 healthy control eyes: periarterial capillary-free zone area over artery area 0.83 +- "
        "0.16 beside first-order arteries (calibre 94.1 +- 16.1 um) and 1.14 +- 0.29 beside second-order arteries (62.4 +- 9.4 um). Its "
        "Discussion quotes (not opened at source) an older histological zone width of 50 um posteriorly and 120 um peripherally and Mase "
        "2016's zone areas of 0.050 +- 0.007 and 0.070 +- 0.009 mm2 per 0.5 x 0.5 mm beside first- and second-order branches."),
    src("32712135", "full text",
        "Review by the projection-resolved OCTA group (section 6 read): the NFL plexus is absent where the NFL is thinner than 18 um and stacks "
        "about every 47 um where it is thick; the lower limit of the ganglion cell layer plexus is 67% of the GCL + IPL thickness below the "
        "NFL/GCL border; ICP and DCP merge peripherally where the INL is thin; the plexuses form one ring at the fovea and the FAZ should be "
        "measured on the whole inner retina; the capillary network is neither strictly serial nor parallel."),
    src("23492950", "abstract",
        "Adaptive optics imaging of parafoveal capillaries: lumen calibre 7.31 +- 1.59 um in 8 healthy control eyes against 6.27 +- 1.63 um in "
        "8 eyes with nonproliferative diabetic retinopathy."),
    src("39816155", "full text",
        "AOSLO in healthy eyes, two locations (within 2.5 deg and 4.5 to 8.5 deg of the fovea): baseline lumen of the analysed capillaries 6.0 "
        "+- 1.5 um, of arterioles 14.4 +- 4.8 um. (Results searched for diameters only.)"),
    src("32994535", "full text",
        "AOSLO in nine healthy young subjects: baseline diameters of the measured capillaries 6.01 to 9.17 um, arterioles 13.66 to 32.09 um, "
        "venules 17.22 to 41.24 um (a few selected vessels). (Searched for diameters only.)"),
    src("31226248", "abstract",
        "Graders tell retinal veins from arteries on AngioVue en face slabs with 94.7 +- 2.6% accuracy when they mark veins by the vortices of "
        "the deep capillary plexus, 75.4 +- 6.0% with the periarterial capillary-free zone alone, 50.4 +- 17.0% unaided."),
    src("28097291", "abstract",
        "One normal eye on three OCTA instruments against one histological section: default slabs for the superficial plexus include the deep "
        "plexus in the central macula on all three; none follows the anatomical layers."),
    src("31530831", "full text",
        "Confocal stacks of radial peripapillary capillaries from 62 human donor retinas (9 to 84 y), shape measures against age; no capillary "
        "lengths or spacings found in the text searched."),
]

log = [json.loads(line) for line in (work / "search_log.jsonl").read_text().splitlines() if line.strip()]
opened_for = {
    "foveal avascular zone AND population-based": "titles of 15; full text of 42929705 (Welzel 2026, PMC13722972); abstract of 35580772 (Teo 2022)",
    "retinal capillary diameter AND adaptive optics": "titles of 7; full texts of 39816155 (PMC11729286) and 38404337 (already in the list)",
    "(parafoveal OR perifoveal) capillar*": "titles of 4; abstract of 23492950 (Lombardo 2013); full text of 32994535 (PMC7524838); 24688827 not available as XML",
    "intermediate capillary plexus AND (peripheral": "titles of 9; full text of 42878569 (Torres-Villaros 2026, PMC13676227)",
    "projection-resolved optical coherence tomography angiography AND three plexuses": "title of 1; none opened",
    "(periarterial OR periarteriolar": "titles of 8; full text of 34003897 (Tang 2021, PMC7881276)",
    "deep capillary plexus AND (vortex OR vortices)": "titles of 2; none relevant",
    "radial peripapillary capillaries AND (distribution": "titles of 3; full text of 29049718 (Jia 2017, PMC5637456)",
    "retinal arteries veins differentiation": "none",
    "adaptive optics optical coherence tomography angiography retinal capillary plexuses depth": "title of 1; not relevant",
    "Spaide RF[Author]": "abstract of 28097291",
    "(differentiat* OR identif* OR classif*)": "titles of 6; abstract of 31226248 (Xu 2019)",
    "retina AND capillar* AND (intercapillary": "titles of 2; none opened",
    "human retina AND capillary AND (three-dimensional": "titles of 4; full text of 31530831 (Barbosa 2019, PMC6748979)",
    "Hwang TS[Author]": "titles of 6; full text of 32712135 (Hormel 2021, PMC7855241, NCBI efetch)",
    "(intermediate capillary plexus OR middle capillary plexus)": "titles of first 15; none new opened",
    "foveal avascular zone AND (histology": "titles of first 12; full text of 25414179 (Pinhas 2014, PMC4266074, PubMed Central page)",
    "Popovic Z[Author]": "abstract of 21228372",
    "Kurokawa K[Author]": "titles of 2; none opened",
    "retinal vessel density AND histology": "titles of 5; abstract of 26098464 (Tan 2015)",
}
new_searches = [
    {"tool": "PubMed search_articles (verification)", "query": "adaptive optics retinal capillary lumen diameter healthy parafoveal", "results": 0,
     "opened": "none (all terms must match)"},
    {"tool": "PubMed search_articles (verification)",
     "query": "foveal avascular zone normative optical coherence tomography angiography population-based healthy adults area", "results": 0,
     "opened": "none (all terms must match)"},
    {"tool": "PubMed search_articles (verification)", "query": "adaptive optics capillary lumen diameter retina human", "results": 5,
     "opened": "titles of 41189782, 37221708, 34787666 (38404337 and 27409463 already in the list)"},
    {"tool": "PubMed search_articles (verification)", "query": "foveal avascular zone[Title] AND normative AND angiography", "results": 11,
     "opened": "titles of all 11; 42929705 opened later"},
]
for entry in log:
    opened = next((v for k, v in opened_for.items() if entry["query"].startswith(k)), "titles only")
    new_searches.append({"tool": "PubMed E-utilities esearch and esummary via curl (verification)", "query": entry["query"],
                         "results": entry["results"], "opened": opened})
new_searches += [
    {"tool": "PubMed get_article_metadata (verification)",
     "query": "PMIDs 27454659, 25447563, 20688746, 29332122, 30193305, 29448042, 29075766, 27792812, 27409475, 26423672, 28622398, 32016665, "
              "27997512, 26469532, 30535425, 29114842, 1556592, 7556462, 26237197, 2376631, 20505200", "results": 21,
     "opened": "abstracts of all 21, compared with the report's quotations"},
    {"tool": "PubMed convert_article_ids (verification)", "query": "29 PMIDs of the abstract-only sources", "results": 29,
     "opened": "PubMed Central ids exist only for 29367891, 1556592, 4959937"},
    {"tool": "PubMed get_full_text_article (verification)", "query": "PMC6132062; PMC3175997; PMC3339921", "results": 3,
     "opened": "full text of PMC6132062 (Balaratnasingam 2018); PMC3175997 (Wang 2011) and PMC3339921 (Dubis 2012) returned abstracts only"},
    {"tool": "Europe PMC REST fullTextXML via curl (verification)",
     "query": "PMC5301488, PMC7443114, PMC4529151, PMC6992636, PMC6010462, PMC6071478, PMC7415320, PMC6166903, PMC5469394, PMC6031610, "
              "PMC4968918, PMC6892442, PMC10353743, PMC10575526, PMC10890884, PMC2744910, PMC7873504, PMC6358199, PMC9560651, PMC11226425, "
              "PMC9172017, PMC3072121, PMC13722972, PMC11729286, PMC7524838, PMC13676227, PMC7881276, PMC5637456, PMC6748979", "results": 29,
     "opened": "all 29 fetched again and searched for the report's numbers; error 500 for PMC6132062, PMC3348263, PMC2868418, PMC3339921, "
               "PMC4214206, PMC11621524, PMC3658155, PMC6612596, PMC3175997, PMC3959854, PMC4266074, PMC7855241"},
    {"tool": "NCBI efetch db=pmc and PubMed Central pages via curl (verification)",
     "query": "PMC6612596, PMC3348263, PMC3658155, PMC6132062, PMC5777177, PMC7855241 (efetch XML); PMC2868418, PMC4214206, PMC11621524, "
              "PMC4266074 (pages); PMC3339921, PMC3175997, PMC506341, PMC6575794", "results": 10,
     "opened": "full texts of Rosen 2019, Chui 2012, Provis 2013, Balaratnasingam 2018, Chen 2018, Hormel 2021, Tam 2010, Chui 2014, "
               "Heidarzadeh 2024, Pinhas 2014; a browser check blocked PMC3339921 (Dubis 2012), PMC3175997 (Wang 2011) and PMC506341 "
               "(Henkind 1967); PMC6575794 (Snodderly 1992) gave the abstract only"},
    {"tool": "curl (university repository)", "query": "accepted manuscripts of Tan 2012 and Chan 2012 at api.research-repository.uwa.edu.au",
     "results": 2, "opened": "both PDFs downloaded again and read (pdftotext); Chan 2012 Table 2 recomputed"},
    {"tool": "Europe PMC REST supplementaryFiles via curl (verification)", "query": "PMC6166903 and PMC5469394 (table images)", "results": 2,
     "opened": "Tables 1 and 2 of Linderman 2018 and of Linderman 2017 read as images"},
    {"tool": "WebFetch (verification)", "query": "https://pmc.ncbi.nlm.nih.gov/articles/PMC3175997/ (Wang 2011), verbatim-quote prompt",
     "results": 1, "opened": "quotations on capillary diameter, subjects and bed thickness (page-reading tool, not seen directly)"},
    {"tool": "WebFetch (verification)", "query": "https://pmc.ncbi.nlm.nih.gov/articles/PMC3339921/ (Dubis 2012), verbatim-quote prompt",
     "results": 1, "opened": "quotations on FAZ and pit sizes and correlations (page-reading tool, not seen directly)"},
    {"tool": "WebSearch (verification)",
     "query": "deep capillary plexus vortex number per square millimeter healthy human OCTA \"vortices\" collecting venule spacing quantified",
     "results": 10, "opened": "none; no source quantifies vortices"},
    {"tool": "curl (publisher and archive sites, verification)",
     "query": "doi.org/10.1167/iovs.15-18877 and 10.1167/iovs.17-22036 (ARVO); bjo.bmj.com PDF of Henkind 1967; jneurosci.org PDF of Snodderly "
              "1992; europepmc.org PDF render of PMC506341 and PMC6575794; europepmc.org table images; NCBI open-access file service",
     "results": 0, "opened": "none: script stub, error 403 or 404, or no PDF returned"},
]

for name, new, key in (("plexuses.sources.json", new_sources, "citation"), ("plexuses.searches.json", new_searches, "query")):
    path = research / name
    old = json.loads(path.read_text())
    n_before = len(old)
    have = {(e.get(key), e.get("tool")) for e in old}
    add = [e for e in new if (e.get(key), e.get("tool")) not in have]
    merged = old + add
    path.write_text(json.dumps(merged, indent=1, ensure_ascii=False) + "\n")
    check = json.loads(path.read_text())
    assert check[:n_before] == old and len(check) == n_before + len(add)
    print(name, "before", n_before, "added", len(add), "after", len(check))
