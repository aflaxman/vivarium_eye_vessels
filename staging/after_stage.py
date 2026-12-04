"""After stage.py, for a snapshot that follows a published one: keep what the checks of the earlier round mended.

Usage: after_stage.py STAGE_PARENT PUBLISHED_DIR FIRST_STAGED_MANIFEST MENDS_FILE [--dry-run]

STAGE_PARENT holds octa/ and the lists that stage.py wrote. PUBLISHED_DIR is the tree of the earlier snapshot as it
was pushed (with its MANIFEST.tsv). FIRST_STAGED_MANIFEST names every file of the earlier snapshot as stage.py had
staged it, before anything was mended (path, size, SHA-256); it is not published. MENDS_FILE is not published
either: it quotes what it takes out.

1. A file whose staged bytes are those that the earlier snapshot staged has not changed in the source. It takes the
   bytes of the published snapshot: what was mended there stays mended, to the byte, and a file that was not
   mended is the same file. If the published snapshot does not hold it, it was taken out after the last check and
   the deny list has to name it: the run ends with exit code 6.
2. A file that is new or has changed is mended by the rules of MENDS_FILE: replacements by regular expression
   (MENDS), and blocks of a document (a paragraph, a bullet with what hangs on it, a row of a table) that are
   replaced by a mark where a pattern stands in them (BLOCK_MENDS). Each rule may name the paths it is for.
   What a rule of RESIDUAL still finds afterwards in a block (the marks of cuts are not read) ends the run with
   exit code 7: such a file is mended by a new rule or named in the deny list.
3. MANIFEST.tsv is written again and held against the tree. CARRIED_OVER.tsv names the files that took mended
   bytes from the published snapshot, MENDED.tsv the files mended in this round, with the kind of mend.
"""
from __future__ import annotations

import fnmatch
import hashlib
import re
import sys
from pathlib import Path

stage, published = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
first_manifest, mends_file = Path(sys.argv[3]), Path(sys.argv[4])
dry_run = "--dry-run" in sys.argv[5:]
BLOCK_START = re.compile(r"^(\s*(?:[-*+]|\d+\.)\s+|\s*\||#{1,6}\s)")
LIST_PREFIX = re.compile(r"^(\s*(?:[-*+]|\d+\.)\s+)")
A_MARK = re.compile(r"\[Left out of this copy:[^\]\n]*\]")


def rows_of(path: Path) -> dict[str, tuple[str, str]]:
    rows = (line.split("\t") for line in path.read_text().splitlines() if line.strip())
    return {row[0]: (row[1], row[2]) for row in rows}


def for_path(rel: str, only: str | None) -> bool:
    return only is None or any(fnmatch.fnmatchcase(rel, pattern) for pattern in only.split(" "))


def mend_blocks(text: str, pattern: re.Pattern[str], mark: str) -> tuple[str, int]:
    """The text with every block in which the pattern stands replaced by the mark; headings are left alone."""
    lines, out, block, count = text.split("\n"), [], [], 0

    def close() -> None:
        nonlocal count
        if not block:
            return
        joined = re.sub(r"\s+", " ", "\n".join(block))
        if pattern.search(joined) and not block[0].startswith("#"):
            count += 1
            first = block[0]
            if first.lstrip().startswith("|"):
                out.append("| " + mark + " |" + " |" * max(0, first.count("|") - 2))
            else:
                prefix = LIST_PREFIX.match(first)
                out.append((prefix.group(1) if prefix else "") + mark)
        else:
            out.extend(block)
        block.clear()

    for line in lines:
        if not line.strip():
            close()
            out.append(line)
        elif BLOCK_START.match(line) and block:
            close()
            block.append(line)
        else:
            block.append(line)
    close()
    return "\n".join(out), count


def blocks_of(text: str) -> list[str]:
    """The blocks of a text, each on one line, without the marks of cuts."""
    out, block = [], []
    for line in A_MARK.sub("", text).split("\n"):
        if not line.strip() or (BLOCK_START.match(line) and block):
            if block:
                out.append(re.sub(r"\s+", " ", "\n".join(block)))
            block = [line] if line.strip() else []
        else:
            block.append(line)
    if block:
        out.append(re.sub(r"\s+", " ", "\n".join(block)))
    return out


space: dict = {}
exec(mends_file.read_text(), space)
mends = [(re.compile(pattern, re.S), new, why, only) for pattern, new, why, only in space.get("MENDS", [])]
block_mends = [(re.compile(pattern, re.I), mark, why, only) for pattern, mark, why, only in space.get("BLOCK_MENDS", [])]
residual = [(re.compile(pattern, re.I | re.S), only) for pattern, only in space.get("RESIDUAL", [])]

first = rows_of(first_manifest)
was_published = rows_of(published / "MANIFEST.tsv")
manifest = [line.split("\t") for line in (stage / "MANIFEST.tsv").read_text().splitlines()]
carried: list[str] = []
mended: dict[str, list[str]] = {}
left: list[str] = []
taken_out: list[str] = []
to_write: dict[str, bytes] = {}  # nothing is written before every check has passed
same = new_or_changed = 0
for row in manifest:
    rel, digest = row[0], row[2]
    path = stage / "octa" / rel
    if rel in first and first[rel][1] == digest:
        same += 1
        if rel not in was_published:
            taken_out.append(rel)
            continue
        if was_published[rel][1] != digest:
            data = (published / "octa" / rel).read_bytes()
            assert hashlib.sha256(data).hexdigest() == was_published[rel][1], rel
            carried.append(rel)
            to_write[rel] = data
            row[1], row[2] = str(len(data)), was_published[rel][1]
        continue
    new_or_changed += 1
    text = path.read_bytes().decode("utf-8")
    start = text
    for pattern, new, why, only in mends:
        if for_path(rel, only):
            text, count = pattern.subn(new if "\\1" in new else (lambda match, new=new: new), text)
            if count:
                mended.setdefault(rel, []).append(why)
    for pattern, mark, why, only in block_mends:
        if for_path(rel, only):
            text, count = mend_blocks(text, pattern, mark)
            if count:
                mended.setdefault(rel, []).append(why)
    rules = [pattern for pattern, only in residual if for_path(rel, only)]
    for block in blocks_of(text) if rules else []:
        for pattern in rules:
            if pattern.search(block):
                left.append(f"{rel}\t{pattern.pattern[:60]}\t{block[:80]}")
    if text != start:
        data = text.encode("utf-8")
        to_write[rel] = data
        row[1], row[2] = str(len(data)), hashlib.sha256(data).hexdigest()

print(f"{len(manifest)} files: {same} as the earlier snapshot staged them ({len(carried)} of them took mended bytes "
      f"of the published snapshot), {new_or_changed} new or changed ({len(mended)} of them mended)")
if taken_out:
    print("TAKEN OUT AFTER THE LAST CHECK OF THE EARLIER SNAPSHOT AND STAGED AGAIN:", *taken_out, sep="\n  ")
if left:
    print(f"LEFT AFTER THE MENDS ({len(left)}):", *sorted(set(left)), sep="\n  ")
if dry_run:
    print("dry run: nothing written")
    for rel, reasons in sorted(mended.items()):
        print("  ", rel, "|", "; ".join(dict.fromkeys(reasons)))
if taken_out:
    raise SystemExit(6)
if left:
    raise SystemExit(7)
if dry_run:
    raise SystemExit(0)
for rel, data in to_write.items():
    (stage / "octa" / rel).write_bytes(data)
(stage / "MANIFEST.tsv").write_text("".join("\t".join(row) + "\n" for row in manifest))
(stage / "CARRIED_OVER.tsv").write_text("".join(f"{rel}\n" for rel in carried))
(stage / "MENDED.tsv").write_text("".join(f"{rel}\t{'; '.join(dict.fromkeys(reasons))}\n" for rel, reasons in sorted(mended.items())))
left_out = (stage / "LEFT_OUT.md").read_text()
kept = re.compile(r"(?m)^Kept: [\d,]+ files, [\d.]+ MB\.$")
assert len(kept.findall(left_out)) == 1
(stage / "LEFT_OUT.md").write_text(kept.sub(
    f"Kept: {len(manifest)} files, {sum(int(row[1]) for row in manifest) / 1e6:.1f} MB.", left_out))
on_disk = sorted(p.relative_to(stage / "octa").as_posix() for p in (stage / "octa").rglob("*") if p.is_file())
assert on_disk == sorted(row[0] for row in manifest), "the manifest and the tree differ"
for row in manifest:
    data = (stage / "octa" / row[0]).read_bytes()
    assert str(len(data)) == row[1] and hashlib.sha256(data).hexdigest() == row[2], row[0]
print("manifest, sizes and checksums agree with the tree")
