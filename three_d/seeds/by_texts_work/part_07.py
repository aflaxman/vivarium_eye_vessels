"""Part 7: what the task texts of the experiments (the workflow scripts beside the run notes) add:
eyes that a task named beforehand, where the experiment's own folder is closed or says less."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import S, e, s, write  # noqa: E402

WF = S + "/octa/tools/wf"
J = S + "/octa/design/judging"

ENTRIES = [
    e(
        "2001 to 2006; 2011, 2012",
        2001,
        2012,
        "eye",
        "grown and measured as fundus eyes at the start of the OCTA work (what the package draws in a field: "
        "'at least six default eyes (seeds 2001 to 2006)'; its checker was to use two eyes more, 2011 and "
        "2012); the judges were told that the eyes 2001 to 2006 have a sparse macula and wide calibers",
        "OCTA research stage: what the package draws today (code integration), 2 December",
        [
            s(WF + "/from_session/octa-data-and-code-wf_511ed3cf-40d.js", 48, "Measure on at least six default eyes (seeds 2001 to 2006) and report mean and spread between eyes:"),
            s(WF + "/from_session/octa-data-and-code-wf_511ed3cf-40d.js", 145, "on two of its eyes and on two eyes that it did not use (seeds 2011 and 2012)"),
            s(WF + "/judge-capillary-designs-restart.js", 29, "the eyes of seeds 2001 to 2006 have a sparse macula and wide calibers"),
            s(J + "/engineering.md", 17, "neither is one of the wide-caliber eyes 2001 to 2006."),
        ],
        "From the task texts: the report of that stage (octa/research) was not opened, so that these seeds were "
        "the ones used is what the task asked and what later texts say of them.",
    ),
    e(
        "6001 to 6008, 6101 to 6104, 6701, 6702, 6801 to 6804",
        6001,
        6804,
        "eye",
        "named by the task of E32's judge as the eyes of the rules for the whole prototype with the mended "
        "nerve-fibre bed (the run notes: '103 fields of 18 eyes, ten of them judging eyes the builder never built')",
        "E32, the mended nerve-fibre bed: its judge's eighteen eyes",
        [
            s(WF + "/round3-nfl-mend.js", 126, "on the eyes 6001 to 6008, 6101 to 6104, 6701, 6702 and 6801 to 6804"),
            s("RUNS", 920, "bed on no way, blind or an island in 103 fields of 18 eyes (ten of them judging eyes the builder never built);"),
        ],
        "Eighteen eyes in four groups. The judge's report lies in octa/round3 (closed).",
    ),
    e(
        "6001 to 6008",
        6001,
        6008,
        "eye",
        "reserved in writing by the task of the port's merge: 'the seeds 6001 to 6008 for other work' (with 9000 "
        "to 9023 for the instrument's fit): no run, test, example or document of that task uses them, beyond "
        "the port's reference tests of 6001 to 6003",
        "the port's merge into the development branch (decision D4 of its task)",
        [
            s(WF + "/merge-port-into-development.go.js", 52, "D4. The seeds 9000 to 9023 are kept for the instrument's fit and calibration and the seeds 6001 to 6008 for other work"),
            s(S + "/merge_port/contact.json", 414, "no run of mine used a seed from 6001 to 6008 or from 9000 to 9023 (the port's reference tests, which are part of the suite, hold 6001 to 6003)"),
        ],
    ),
]

if __name__ == "__main__":
    write("part_07", ENTRIES)
