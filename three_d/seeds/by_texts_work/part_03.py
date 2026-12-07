"""Part 3: the design stage of the OCTA work (2 and 3 December): three capillary designs, two
instrument designs, their judges and panels. Everything under octa/design."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import S, e, s, write  # noqa: E402

D = S + "/octa/design"
J = D + "/judging"
JI = D + "/judging_instrument"

ENTRIES = [
    e(
        "2001, 57",
        57,
        2001,
        "eye",
        "grown; capillary networks built by each of the three first designs (mesh, units, growth: 3 mm at the "
        "fovea of both, 6 mm at the fovea of 2001, 4.5 mm on the disc of 57, 3 mm temporal-superior in 2001); "
        "rendered by both instrument prototypes; looked at by the designers, the judges and two blind panels of "
        "OCTA tiles (AI vision models)",
        "design stage of the capillary model and of the instrument (E-numbers of 2 and 3 December)",
        [
            s(J + "/anatomy.md", 12, "- **The networks.** Each design delivered five networks: 3 x 3 mm at the fovea of eye 2001 and of"),
            s(J + "/panel.md", 32, "- Simulated: the networks of mesh, units and growth for seeds 2001 and 57, and the stand-in"),
            s(JI + "/measure.md", 132, "6 mm) and the nine of the capillary designs \"mesh\", \"units\" and \"growth\" (seeds 2001 and 57 at 3 mm at the fovea,"),
            s(JI + "/panel.md", 13, "3 mm fields, eyes 2001 and 57, of each capillary design: mesh, units, growth) x 2 prototypes x 2 presets"),
            s(D + "/units/design.md", 136, "**Prototype against targets** (seeds 2001 / 57; all 74 rows and definitions in `measured.json`"),
        ],
        "Two single eyes. The anatomy judge calls 2001 'an unusual eye (sparse capillaries, wide calibres ...)'.",
    ),
    e(
        "2003",
        2003,
        2003,
        "eye",
        "grown; a stand-in network at 3 mm rendered by both instrument prototypes and shown in the panel of the "
        "capillary designs; one of the eight eyes on which the mesh design measured its window at 2 mm nasal",
        "design stage: stand-in networks of the instrument designs; mesh design",
        [
            s(J + "/panel.md", 33, "for seeds 2001 and 2003, each through the instrument prototype with the presets"),
            s(JI + "/measure.md", 131, "Both prototypes were given the same twelve networks: the three stand-ins (eyes 2001 and 2003 at 3 mm, eye 2001 at"),
            s(D + "/mesh/design.md", 158, "windows of 0.64 mm in eight eyes (seeds 2001, 57, 2003, 11 to 15)"),
        ],
    ),
    e(
        "1 to 6",
        1,
        6,
        "eye",
        "grown; capillary networks of the three first designs built on 4 mm fields at (0.5, 0) and measured by "
        "the anatomy judge ('8 eyes' are 2001, 57 and 1 to 6)",
        "design stage: anatomy judge of the capillary designs",
        [
            s(J + "/anatomy.md", 19, "seeds 1 to 6. For seeds 1 to 6 and 57, 4 x 4 mm fields at (0.5, 0) were used: 'growth' delivered"),
            s(J + "/anatomy.md", 297, "and are not repeated here. \"8 eyes\" are eyes 2001, 57 and 1 to 6."),
        ],
    ),
    e(
        "11 to 15",
        11,
        15,
        "eye",
        "grown; mesh networks built and measured at 2 mm nasal (with 2001, 57 and 2003)",
        "design stage: the mesh design's own measurements",
        [s(D + "/mesh/design.md", 158, "At 2 mm nasal: windows of 0.64 mm in eight eyes (seeds 2001, 57, 2003, 11 to 15)")],
    ),
    e(
        "1 to 208",
        1,
        208,
        "eye",
        "grown in full, each with a mesh network on 1.7 mm at the fovea, for the area of the avascular zone",
        "design stage: the mesh design's statistic of the avascular zone",
        [
            s(D + "/mesh/design.md", 158, "Avascular zone: 208 eyes (seeds 1 to 208), each grown in full and its network built on 1.7 mm at the fovea"),
            s(J + "/anatomy_work/designers_claims.txt", 118, "[mesh 29] Area of the avascular zone, all beds projected, 208 grown eyes (seeds 1 to 208)"),
        ],
        "A statistic over many eyes; no text says that anybody looked at single eyes of it.",
    ),
    e(
        "1 to 4000",
        1,
        4000,
        "eye",
        "anatomy drawn for the designed outline of the avascular zone and the pit; NOT grown",
        "design stage: the mesh design's trait population",
        [
            s(D + "/mesh/design.md", 158, "the designed outline alone was also evaluated for 4,000 seeds without growth (area 0.282 +- 0.100 mm^2)"),
            s(D + "/mesh/proto/measure.py", 504, "for seed in range(1, count + 1):"),
            s(D + "/mesh/proto/measure.py", 499, "def trait_population(count: int = 4000) -> dict:"),
        ],
        "The text gives the count; the range 1 to 4000 is from the script that it names (measure.py).",
    ),
    e(
        "0 to 219",
        0,
        219,
        "eye",
        "anatomy drawn for the planned zone and the layer model of the growth design ('220 eyes'); NOT grown",
        "design stage: the growth design's population numbers",
        [
            s(D + "/growth/work/measured_table.md", 14, "(layer model, 220 eyes; SD 11 to 13); on the graph of 8 grown eyes 57 / 102 / 138"),
            s(D + "/growth/proto/population.py", 149, "def run(count: int = 220) -> dict[str, Any]:"),
            s(D + "/growth/proto/population.py", 151, "for seed in range(count):"),
        ],
        "The text gives the count; the range 0 to 219 is from the script (population.py).",
    ),
    e(
        "3011, 4242",
        3011,
        4242,
        "eye",
        "grown (plexus.run and network.vessel_network); all three capillary prototypes run on them in every "
        "field by the engineering judge; used again by the writer, the attacker and the answerer of capillary "
        "specification 2",
        "design stage: engineering judge of the capillary designs; capillary specification 2",
        [
            s(J + "/engineering.md", 17, "- **Eyes.** Seeds 3011 and 4242, grown once with `plexus.run` and `network.vessel_network` and handed to all three (`eyes/`)."),
            s(J + "/spec_attack.md", 21, "- **Eyes.** The eight grown eyes of average calibre that the author used for E5 (3001 to 3006,"),
            s(J + "/spec_attack.md", 22, "3011, 4242), read from `spec_work/eyes/`; 300 eyes that are not grown for one count; seed 57"),
        ],
        "Two single eyes, 3011 and 4242 (not a range).",
    ),
    e(
        "3001 to 3006",
        3001,
        3006,
        "eye",
        "grown ('eight grown eyes of average calibre' with 3011 and 4242) and used for the experiments of "
        "capillary specification 2 (E5 and later), by its attacker and by its answerer (2 and 3 December). The "
        "same six seeds were given to a checker of experiment E28 on 4 December as 'eyes that nobody has used'",
        "design stage: capillary specification 2, its attack and its answers",
        [
            s(J + "/spec_attack.md", 21, "- **Eyes.** The eight grown eyes of average calibre that the author used for E5 (3001 to 3006,"),
            s(J + "/spec_answers.md", 286, "Checked: X6. Eye 3003 at the cap of 0.93: 0.137 mm of drawn vessel inside the outline, up to"),
            s(J + "/spec_answers.md", 514, "file for that run shows the same (eye 3006: 4 nodes of the ring with another degree than 2),"),
        ],
    ),
    e(
        "5001 to 5016",
        5001,
        5016,
        "eye",
        "grown (5 s each) by the answerer of capillary specification 2, with the eight eyes on disk: 24 grown eyes",
        "design stage: answers to the attack on capillary specification 2",
        [
            s(J + "/spec_answers_log.md", 194, "Part 1, 24 grown eyes (the eight on disk and seeds 5001 to 5016, grown here, 5 s each)."),
            s(J + "/spec_answers.md", 288, "0.874 of the engine's radius (eye 5003), 0.881 (3003), 0.965 in the median."),
        ],
    ),
    e(
        "5001 to 5040",
        5001,
        5040,
        "eye",
        "landmarks drawn from plexus.anatomy for the three layer models against a sector table; NOT grown "
        "('40 eyes that nobody grew'); 5001 to 5016 were grown later by the answerer",
        "design stage: capillary specification 2, experiment E7 on the layer models",
        [s(J + "/spec_log.md", 101, "`e6_result.json`. 40 eyes that nobody grew (seeds 5001 to 5040, landmarks from")],
    ),
    e(
        "101, 102, 103 (Triton) and 201, 202, 203 (Zeiss)",
        101,
        203,
        "scan",
        "used as the instrument's seed of the simulated tiles of the panel of the capillary designs, one for "
        "each of the eyes 2001, 57 and 2003 and device",
        "design stage: blind panel of the capillary designs (AI vision models as judges)",
        [s(J + "/panel_work/LOG.md", 121, "(Triton 101, 102, 103 and Zeiss 201, 202, 203 for eyes 2001, 57, 2003). Displacements 0.04")],
        "Six single numbers, not the range 101 to 203. The numbers 101 to 108 are eye seeds elsewhere (other entries).",
    ),
    e(
        "20261203",
        20261203,
        20261203,
        "draw",
        "used: shuffle of the real pictures and the draw of the displacement of the simulated fields in the "
        "panel of the capillary designs; the choice of the real eyes of the panel of the instrument designs; a "
        "hash seed in the check of the engine study (E21)",
        "design stage panels (3 December); engine check",
        [
            s(J + "/panel_work/LOG.md", 118, "blurred); AROMA: 80 of 90. Shuffled with seed 20261203, the first 8 of each taken."),
            s(JI + "/panel_work/LOG.md", 101, "## 01:00 Real eyes chosen (scripts/select_real.py -> real_selection.json; seed 20261203)"),
            s(S + "/octa/macula/engine_verify/log.md", 48, "study's number); instrumented == plain (hash seeds 101 and 20261203)."),
        ],
        "The date of the day as a number; no eye has it.",
    ),
    e(
        "1, 2, 3",
        1,
        3,
        "scan",
        "used as noise seeds of the instrument prototypes on the twelve design networks (measure judge: seeds 1 "
        "to 3 on every network; engineering judge: seed 1, and seeds 1 and 2 on a field without vessels)",
        "design stage: judges of the instrument designs",
        [
            s(JI + "/measure.md", 153, "acquisition (`strengths=None`) and its fitted presets, noise seeds 1, 2 and 3 on every network (six more for the thin"),
            s(JI + "/engineering.md", 31, "nominal preset and strengths, seed 1, three slabs (superficial, deep complex, all) with every label."),
            s(JI + "/engineering.md", 80, "- **Different seeds are independent.** A field without vessels, seeds 1 and 2: correlation of the background 0.001, -0.004, -0.003"),
        ],
    ),
    e(
        "7, 8",
        7,
        8,
        "scan",
        "used as noise seeds by the engineering judge of the instrument designs (speckle on wide vessels; "
        "determinism with seed 7)",
        "design stage: engineering judge of the instrument designs",
        [
            s(JI + "/engineering.md", 80, "Speckle on wide vessels, seeds 7 and 8: 0.027 (8,032 pixels)."),
            s(JI + "/engineering/LOG.md", 110, "**Determinism (`tools/determinism.py`, units_fovea3, AngioVue 3 mm, seed 7; `out/determinism/`).**"),
        ],
    ),
    e(
        "4101 + i for tile i in 0..47, raised by 100 for each refused rendering (4101 to 4148; 4207; 4226 to 4726 in steps of 100)",
        4101,
        4726,
        "scan",
        "used as noise seeds of the 48 rendered tiles of the panel of the instrument designs; a rendering that "
        "was no good scan was rendered again with the seed raised by 100 (4107 refused, 4207 kept; 4126 to 4626 "
        "refused, 4726 kept)",
        "design stage: blind panel of the instrument designs (AI vision models as judges)",
        [
            s(JI + "/panel_work/LOG.md", 96, "Tile i gets the noise seed 4101 + i; a rendering that is not a good scan (blink, band of changed gain, a line"),
            s(JI + "/panel_work/LOG.md", 136, "seed 4107 drew a blink; seed 4207 kept."),
            s(JI + "/panel_work/LOG.md", 162, "in 4. Worst case export mesh 2001 Triton deep: seeds 4126 to 4626 refused, 4726 kept."),
        ],
        "Which tiles were raised, and how often, stands in the record renders.json of the panel (not opened); "
        "the texts name only these two cases and '14 of 38' export tiles and '1 of 25' physics tiles refused.",
    ),
]

if __name__ == "__main__":
    write("part_03", ENTRIES)
