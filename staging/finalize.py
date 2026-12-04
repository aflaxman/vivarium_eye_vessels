"""Take files out of an assembled tree after its last check, and bring its lists and its README into line.

Usage: finalize.py FINAL_DIR REMOVALS_FILE
REMOVALS_FILE: one path per line, relative to FINAL_DIR/octa (lines that start with # are ignored). Nothing is
added but the list of what was taken out, and no other file of octa/ is changed, so the tree that is pushed is the
tree that was checked, less these files (and with the mends of mend_final.py, if that was run before).
"""
import re
import shutil
import sys
from pathlib import Path

final = Path(sys.argv[1]).resolve()
removals = [line.strip() for line in Path(sys.argv[2]).read_text().splitlines() if line.strip() and not line.startswith("#")]
gone = set(removals)
rows = [line.split("\t") for line in (final / "MANIFEST.tsv").read_text().splitlines()]
known = {row[0] for row in rows}
missing = [path for path in removals if path not in known]
if missing:
    raise SystemExit(f"not in the manifest: {missing}")
for path in removals:
    (final / "octa" / path).unlink()
for folder in sorted((p for p in (final / "octa").rglob("*") if p.is_dir()), reverse=True):
    if not any(folder.iterdir()):
        folder.rmdir()
for cache in list(final.rglob("__pycache__")):
    shutil.rmtree(cache)
rows = [row for row in rows if row[0] not in gone]
(final / "MANIFEST.tsv").write_text("".join("\t".join(row) + "\n" for row in rows))
(final / "staging" / "left_out_after_the_last_check.txt").write_text("".join(f"{path}\n" for path in removals))

# the lists of what the staging replaced, cut and listed name files that are gone now
staging = final / "staging"
counts: dict[str, tuple[int, int]] = {}
for name, column in (("names_replaced.tsv", 0), ("addresses_removed.tsv", 0), ("passages_cut.tsv", 0), ("LISTED.tsv", 1)):
    kept = [line for line in (staging / name).read_text().splitlines() if line.split("\t")[column] not in gone]
    (staging / name).write_text("".join(f"{line}\n" for line in kept))
    files = {line.split("\t")[column] for line in kept}
    places = sum(int(line.split("\t")[-1]) for line in kept) if name != "passages_cut.tsv" else len(kept)
    counts[name] = (len(files), places)
left_out = (final / "LEFT_OUT.md").read_text()
for name, pattern, wording in (
        ("addresses_removed.tsv", r"Addresses of persons were replaced by '<address removed>' in \d+ files \(\d+ places\)\.",
         "Addresses of persons were replaced by '<address removed>' in {} files ({} places)."),
        ("names_replaced.tsv", r"(Names of scans and subjects of real data sets were replaced by '[^']*' in )\d+ files \(\d+ places\)\.",
         None)):
    files, places = counts[name]
    assert len(re.findall(pattern, left_out)) == 1, name
    if wording is None:
        left_out = re.sub(pattern, lambda m: f"{m.group(1)}{files} files ({places} places).", left_out)
    else:
        left_out = re.sub(pattern, wording.format(files, places), left_out)
left_out = re.sub(r"(?m)^Kept: [\d,]+ files, [\d.]+ MB\.$",
                  f"Kept: {len(rows)} files, {sum(int(row[1]) for row in rows) / 1e6:.1f} MB.", left_out)
left_out += (f"\nAfter the last check of the copy {len(removals)} more files were left out "
             f"(`staging/left_out_after_the_last_check.txt`) and others were mended "
             f"(`staging/mended_after_the_last_check.tsv`); the counts above are those of the copy as it is.\n")
(final / "LEFT_OUT.md").write_text(left_out)

readme = (final / "README.md").read_text()
sentence = re.compile(r"holds [\d,]+ files \(\d+ MB\)")
assert len(sentence.findall(readme)) == 1
readme = sentence.sub(f"holds {len(rows):,} files ({sum(int(row[1]) for row in rows) / 1e6:.0f} MB)", readme)
(final / "README.md").write_text(readme)

import hashlib
on_disk = sorted(p.relative_to(final / "octa").as_posix() for p in (final / "octa").rglob("*") if p.is_file())
assert on_disk == sorted(row[0] for row in rows), "the manifest and the tree differ"
for row in rows:
    data = (final / "octa" / row[0]).read_bytes()
    assert str(len(data)) == row[1] and hashlib.sha256(data).hexdigest() == row[2], row[0]
outside = sorted(p.relative_to(final).as_posix() for p in final.rglob("*") if p.is_file() and (final / "octa") not in p.parents)
print(f"removed {len(removals)}; {len(rows)} files of octa/ remain; manifest, sizes and checksums agree")
print("files beside octa/:", outside)
