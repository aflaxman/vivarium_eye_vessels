"""Put the mended text of step 0 together.

The text is made of two kinds of pieces, in the order of ``PIECES``: ranges of lines of
the draft that stay as they are, and the new pieces in this folder. Digests that the new
pieces name are not typed: those that the draft held are taken from the draft and held
against the files, the others are taken from the files. The time of writing and the free
space of the disk are read from the clock and from ``df`` here, in this command.

It reads the draft, the originals whose digests it takes, and the pieces. It writes one
file, the mended text. It builds nothing of the step.
"""

from __future__ import annotations

import hashlib
import re
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
STEP = HERE.parent
SCRATCH = STEP.parents[2]
DRAFT = STEP / "draft" / "text_of_step_0.md"
OUT = STEP / "text_of_step_0.md"
EXP1 = SCRATCH / "three_d" / "exp1"
GROWER = SCRATCH / "wt" / "eyes_8afc4d2"

# ("draft", first line, last line, the words its first line begins with) or ("new", file);
# the third entry of a new piece is the text that joins it to the piece before.
PIECES: list[tuple] = [
    ("new", "part_01_head.md", ""),
    ("draft", 16, 31, "## 0. Places, words"),
    ("new", "part_02_places_words.md", "\n"),
    ("draft", 65, 106, "### 0.3 The ten rules"),
    ("new", "part_02b_rulings.md", "\n\n"),
    ("new", "part_03_section_1.md", "\n\n"),
    ("draft", 137, 144, "## 2. Inputs held by digest"),
    ("new", "part_04_grower.md", "\n\n"),
    ("draft", 158, 182, "### 2.2 The maker"),
    ("new", "part_05_harness_head.md", "\n\n"),
    ("draft", 188, 194, "| original under `S/three_d/exp1/harness`"),
    ("new", "v2_06_harness_rest.md", "\n\n"),
    ("draft", 239, 245, "### 2.6 How a copy is made"),
    ("draft", 247, 262, "## 3. Eyes and seeds"),
    ("new", "v2_07_seeds_eyes.md", "\n\n"),
    ("draft", 341, 361, "## 4. Volumes and the checks"),
    ("new", "v2_08_volumes_checks.md", "\n\n"),
    ("draft", 446, 446, "## 5. The count"),
    ("new", "v2_08b_count_head.md", "\n\n"),
    ("draft", 448, 495, "**On which eyes.**"),
    ("new", "v2_08c_second_count.md", "\n\n"),
    ("new", "v2_09_section_6.md", "\n\n"),
    ("new", "v2_10_section_7.md", "\n\n"),
    ("new", "v2_11_section_8.md", "\n\n"),
    ("new", "v2_12_section_9.md", "\n\n"),
    ("new", "v2_13_section_10.md", "\n\n"),
    ("new", "v2_14_section_11.md", "\n\n"),
    ("draft", 973, 986, "## 12. How this step answers"),
    ("new", "v2_15_a10_rest.md", "\n\n"),
    ("new", "v2_17_section_13.md", "\n\n"),
    ("new", "v2_18_section_14.md", "\n\n"),
]


def sha256_of(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def from_draft(text: str, pattern: str) -> str:
    found = re.findall(pattern, text)
    if len(set(found)) != 1:
        raise SystemExit(f"The draft does not hold exactly one digest for {pattern!r}: {found}")
    return found[0]


def main() -> int:
    draft_text = DRAFT.read_text()
    lines = draft_text.split("\n")
    hexes = "([0-9a-f]{64})"

    # digests that the draft held, each held against its file
    held = {
        "SHA_places": (rf"\| `places\.py`, `{hexes}`", EXP1 / "harness" / "places.py"),
        "SHA_train": (rf"\| `train\.py`, `{hexes}`", EXP1 / "harness" / "train.py"),
        "SHA_evaluate": (rf"\| `evaluate\.py`, `{hexes}`", EXP1 / "harness" / "evaluate.py"),
        "SHA_make_cache": (
            rf"\| `make_cache\.py`, `{hexes}`",
            EXP1 / "harness" / "make_cache.py",
        ),
        "SHA_PROTOCOL": (rf"`protocol\.md` `{hexes}`", EXP1 / "protocol" / "protocol.md"),
        "SHA_ADDENDUM_1": (rf"`addendum_1\.md` `{hexes}`", EXP1 / "protocol" / "addendum_1.md"),
        "SHA_ADDENDUM_2": (rf"`addendum_2\.md` `{hexes}`", EXP1 / "protocol" / "addendum_2.md"),
    }
    values: dict[str, str] = {}
    for name, (pattern, path) in held.items():
        values[name] = from_draft(draft_text, pattern)
        if sha256_of(path) != values[name]:
            raise SystemExit(f"{path} does not have the digest that the draft names.")

    values["SHA_GROWER"] = from_draft(draft_text, rf"source: `{hexes}`\. That digest is")
    made = subprocess.run(
        "LC_ALL=C find vivarium_eye_vessels -type f | LC_ALL=C sort | "
        "LC_ALL=C xargs sha256sum | sha256sum",
        shell=True,
        cwd=GROWER / "src",
        capture_output=True,
        text=True,
        check=True,
    ).stdout.split()[0]
    if made != values["SHA_GROWER"]:
        raise SystemExit("The source of the grower does not have the digest that the draft names.")

    # digests that the draft did not hold, from the files
    page = SCRATCH / "for_the_owner" / "options_for_a_second_3d_test.md"
    memo = SCRATCH / "three_d/exp2_options/memo/options_for_the_owner.md"
    if page.read_bytes() != memo.read_bytes():
        raise SystemExit("The page that went to the owner and the memo do not have the same bytes.")
    values["SHA_DRAFT"] = sha256_of(DRAFT)
    values["SHA_JUDGEMENT"] = sha256_of(SCRATCH / "three_d/exp2_options/memo/judgement.md")
    values["SHA_PAGE"] = sha256_of(page)
    values["SHA_RULINGS"] = sha256_of(STEP / "RULINGS_OF_THE_COORDINATOR_0959.md")
    values["SHA_REF_PARAMS"] = sha256_of(GROWER / "tests/reference/params.json")
    values["SHA_REF_LAYERS"] = sha256_of(GROWER / "tests/reference/layer_params.json")
    values["SHA_SEARCH"] = sha256_of(SCRATCH / "three_d/seeds/register_work/search_range.sh")
    values["SHA_DRAWN_TXT"] = sha256_of(STEP / "attack_validity" / "drawn_numbers.txt")

    # the clock and the disk, read here
    values["WRITTEN"] = time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime())
    free_mb = int(
        subprocess.run(
            ["df", "-BM", "--output=avail", "/"], capture_output=True, text=True, check=True
        )
        .stdout.split()[-1]
        .rstrip("M")
    )
    values["DF_GB"] = f"{free_mb / 1000:.1f}"
    values["DF_TIME"] = time.strftime("%H:%M:%S UTC on %-d %B %Y", time.gmtime())

    text = ""
    for piece in PIECES:
        if piece[0] == "draft":
            _, first, last, begins = piece
            block = lines[first - 1 : last]
            if not block[0].startswith(begins) or not block[-1].strip():
                raise SystemExit(f"The draft's lines {first} to {last} are not what was meant.")
            if lines[first - 2].strip() or lines[last].strip():
                raise SystemExit(f"The draft's lines {first} to {last} do not stand between blanks.")
            text += ("\n\n" if text else "") + "\n".join(block)
        else:
            _, name, joint = piece
            text += joint + (HERE / name).read_text().strip("\n")
    for name, value in values.items():
        text = text.replace(f"@@{name}@@", value)
    left = re.findall(r"@@[A-Za-z_0-9]+@@", text)
    if left:
        raise SystemExit(f"Not filled: {sorted(set(left))}")
    OUT.write_text(text + "\n")
    print(f"{OUT}")
    print(f"sha256 {sha256_of(OUT)}  words {len(text.split())}  lines {text.count(chr(10)) + 1}")
    print({name: value for name, value in values.items() if not name.startswith("SHA")})
    return 0


if __name__ == "__main__":
    sys.exit(main())
