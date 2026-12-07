"""What an assembled tree holds that the published tree does not hold with the same bytes, over every file of both.

Usage: delta_tree.py PUBLISHED_DIR FINAL_DIR OUT_DIR
PUBLISHED_DIR is a checkout of the branch as it is public (its .git is not read). Writes delta_new.txt (paths the
published tree does not have), delta_changed.txt (paths whose bytes differ), delta_gone.txt (paths of the published
tree that are no longer there) and delta_by_folder.tsv (top folder, new, changed, gone, same). Paths are relative
to the root of the tree. delta.py does the same from two manifests of octa/ alone.
"""
import hashlib
import sys
from collections import Counter
from pathlib import Path

published, final, out = (Path(arg).resolve() for arg in sys.argv[1:4])
out.mkdir(parents=True, exist_ok=True)


def digests(root: Path) -> dict[str, str]:
    found = {}
    for path in sorted(root.rglob("*")):
        rel = path.relative_to(root)
        if rel.parts[0] == ".git" or not path.is_file():
            continue
        found[rel.as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
    return found


old, new = digests(published), digests(final)
added = sorted(set(new) - set(old))
changed = sorted(p for p in new if p in old and new[p] != old[p])
gone = sorted(set(old) - set(new))
(out / "delta_new.txt").write_text("".join(f"{p}\n" for p in added))
(out / "delta_changed.txt").write_text("".join(f"{p}\n" for p in changed))
(out / "delta_gone.txt").write_text("".join(f"{p}\n" for p in gone))
top = lambda p: p.split("/")[0] if "/" in p else "(top)"
counts = {name: Counter(top(p) for p in paths) for name, paths in
          (("new", added), ("changed", changed), ("gone", gone), ("same", [p for p in new if p in old and new[p] == old[p]]))}
folders = sorted({f for c in counts.values() for f in c})
(out / "delta_by_folder.tsv").write_text("folder\tnew\tchanged\tgone\tsame\n" + "".join(
    f"{f}\t{counts['new'][f]}\t{counts['changed'][f]}\t{counts['gone'][f]}\t{counts['same'][f]}\n" for f in folders))
print(f"published {len(old)} files, final {len(new)} files: new {len(added)}, changed {len(changed)}, gone {len(gone)}, "
      f"same bytes {len(new) - len(added) - len(changed)}")
for f in folders:
    print(f"  {f}: new {counts['new'][f]}, changed {counts['changed'][f]}, gone {counts['gone'][f]}, same {counts['same'][f]}")
