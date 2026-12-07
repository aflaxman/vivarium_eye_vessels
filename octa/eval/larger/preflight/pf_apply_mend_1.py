"""Mend 1, applied to a copy of lg_tests.py (argument 1): the gate holds the NETWORK against the saved one, entry for entry of the archive, not the file's SHA-256."""
import sys
from pathlib import Path
path = Path(sys.argv[1])
src = path.read_text()
a = "import types\n"
b = "import types\nimport zipfile\n"
old = '''        got = hashlib.sha256(file.read_bytes()).hexdigest()
        s.check(f"the file is the saved network bit for bit (SHA-256 {gt['pretraining_check']['sha256'][:8]}...)", got == gt["pretraining_check"]["sha256"] == pre["weights"]["sha256"], got)
'''
new = '''        got = hashlib.sha256(file.read_bytes()).hexdigest()
        saved = Path(plan["starts"][TEST]["unet"]["U_s0"]["file"])
        s.check(f"the file is the one its record names, and the saved file it is held against has the plan's SHA-256 ({gt['pretraining_check']['sha256'][:8]}...)",
                got == pre["weights"]["sha256"] and hashlib.sha256(saved.read_bytes()).hexdigest() == gt["pretraining_check"]["sha256"] == plan["starts"][TEST]["unet"]["U_s0"]["sha256"], got)
        mine, saved_entries = archive_entries(file), archive_entries(saved)
        other = sorted(k for k in set(mine) | set(saved_entries) if mine.get(k) != saved_entries.get(k))
        s.check(f"the network is the saved network bit for bit: each of the {len(saved_entries)} entries of the saved file's archive (the pickled structure, every tensor, the version and "
                "byte-order entries) has the same bytes in this file; the two files cannot have one SHA-256, because torch.save writes the name of the file into the path of every entry",
                not other and len(mine) == len(saved_entries) > 0, f"entries that differ: {other[:6]}")
'''
fn_old = '''def gate_section() -> bool:
'''
fn_new = '''def archive_entries(path: Path) -> dict[str, str]:
    """The SHA-256 of every entry of a file that torch.save wrote, under the entry's path WITHOUT its first folder. torch.save names
    that folder after the file, so one network saved under two file names gives two files of different bytes with the same entries."""
    with zipfile.ZipFile(path) as z:
        return {name.split("/", 1)[1]: hashlib.sha256(z.read(name)).hexdigest() for name in z.namelist()}


def gate_section() -> bool:
'''
for x, y in ((a, b), (old, new), (fn_old, fn_new)):
    assert src.count(x) == 1, f"the text to replace stands {src.count(x)} times: {x[:60]!r}"
    src = src.replace(x, y)
path.write_text(src)
print("mend 1 applied to", path)
