"""Enters the numbers of the second 3D experiment in the register of seeds, once, after the text is fixed."""
import json
from pathlib import Path
S = Path("SCRATCH"); R = S / "proto/three_d/seeds/seeds_register.md"; F = json.loads((S / "t3d/protocol/fixed.json").read_text()); text = R.read_text()
assert "second 3D experiment, the whole of it" not in text
R.write_text(text.rstrip("\n") + f"""

## Entered after the register was made: the second 3D experiment, the whole of it ({F['fixed at']})

The text and the code were fixed with the SHA-256 `{F['protocol']}` (`three_d/exp3d2/protocol/fixed.json`).
Its grower is a frozen copy of the package between two commits (`three_d/exp3d2/pkg`, digest `{F['package']}`),
which is another generator than any commit has: its eyes are not those of the same seeds elsewhere.

| entry | kind | numbers | what the experiment does with them | for a new test |
|---|---|---|---|---|
| E128 | eye | 558021 to 558044 | training eyes: 24 scans of each in each of two families | seen, cannot be a test eye |
| E129 | eye | 385011 to 385014 | development eyes: thresholds of the networks, numbers of the method without training; a pilot network was scored on them before the text was fixed | seen, cannot be a test eye |
| E130 | eye | 24 of 444001 to 444999, in the order of the SHA-256 of `digest/number` | test eyes: 2 scans each, read once. Which they are stands in `three_d/exp3d2/data/test_eyes.json` once they are derived; until then no number of the range was grown or looked at | the 24 are seen after the reading; the rest of the range stays free |
| T011 | training | 201 to 206, and 900 (a pilot of 2,000 steps) | the networks of both arms | may be used again, say so in the new text |

The scans of an eye are drawn from the numbers (eye, scan, family, stream) and have no seeds of their own.
""")
print("entered")
