"""Write the result of the maintainer's proposal as JSON: the summary, the proposal by
its headings, and the numbers of the three probes.

    python -B make_result.py STAGE_DIRECTORY WRITTEN_AT
"""

from __future__ import annotations

import json
import re
import sys
from typing import Any


def main(stage: str, written_at: str) -> None:
    own = f"{stage}/design_maintainer"
    with open(f"{stage}/design_maintainer.md") as file:
        text = file.read()
    sections: dict[str, str] = {}
    name = "head"
    for line in text.split("\n"):
        heading = re.match(r"^## (.*)$", line)
        if heading:
            name = heading.group(1)
            sections[name] = ""
        else:
            sections[name] = sections.get(name, "") + line + "\n"
    probes: dict[str, Any] = {}
    for probe in ("probe_files", "probe_bands", "probe_shown"):
        with open(f"{own}/{probe}_eye6001_plex_3mm.json") as file:
            probes[probe] = json.load(file)
    with open(f"{own}/summary.json") as file:
        summary = json.load(file)
    result = {
        **summary,
        "written_utc": written_at,
        "lines_of_the_proposal": text.count("\n") + 1,
        "probes": probes,
        "the_proposal_by_its_headings": sections,
    }
    with open(f"{stage}/design_maintainer.json", "w") as file:
        json.dump(result, file, indent=1)
        file.write("\n")
    print(len(json.dumps(result)), "bytes;", len(sections), "headings")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
