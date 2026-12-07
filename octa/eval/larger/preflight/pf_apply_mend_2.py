"""Mend 2, applied to a copy of lg_make_addendum.py (argument 1): the words of the gate's third stop rule, a point 17 of section 10, and what the reader of the stage ran (section 11)."""
import sys
from pathlib import Path
path = Path(sys.argv[1]); until = sys.argv[2]
src = path.read_text()
pairs = [
 ("The small network pre-trained on U with seed 0 again (must be the saved file bit for bit).",
  "The small network pre-trained on U with seed 0 again (must be the saved network bit for bit: every entry of its file, section 10, point 17)."),
 ("it is made to be held against the saved file and no cell starts from it",
  "it is made to be held against the saved network and no cell starts from it"),
 ("- the small network pre-trained on U with seed 0 by this experiment's route is not the saved file (SHA-256 `{plan['gate']['pretraining_check']['sha256']}`);",
  "- the small network pre-trained on U with seed 0 by this experiment's route is not the saved network bit for bit: an entry of its file's archive (the pickled structure, one of the 32 tensors, "
  "the version or byte-order entries) has other bytes than the same entry of the saved file (SHA-256 `{plan['gate']['pretraining_check']['sha256']}`); the two files themselves cannot have one "
  "SHA-256 (section 10, point 17);"),
]
for old, new in pairs:
    assert src.count(old) == 1, f"stands {src.count(old)} times: {old[:70]!r}"
    src = src.replace(old, new)
lines = src.split("\n")
i16 = [i for i, l in enumerate(lines) if l.startswith("16. **Not copied from E27d's folder**")]
assert len(i16) == 1
lines.insert(i16[0] + 1, "17. **The gate holds the saved NETWORK, not the SHA-256 of the saved file.** The design's stop rule reads 'is not the saved file (SHA-256 930f7e7f…)'. `torch.save` writes the name of "
 "the file, without its ending, as the folder of every entry of the archive that it makes, so a network written as `larger__precheck__U__octa500_3m__unet__s0.pt` cannot have the SHA-256 of "
 "`tbt__tbt_U_g1lumen_units_inner__octa500_3m__unet__s0.pt`, whatever its weights. The reader of this stage tried it before this text was fixed: the saved network, loaded and saved again under the "
 "gate's file name, has another SHA-256 (`7eccc42a…`) and the same 38 entries. The gate's check (`lg_tests.archive_entries`) therefore holds every entry of the archive, without that folder name, "
 "against the same entry of the saved file, byte for byte; a network with one weight moved by one step of float32 is refused (two planted checks in the section `weights`). This corrects a rule "
 "that no file of another name could have met; it widens nothing: a network that differs from the saved one in any bit of any tensor ends the queue as before.")
i11 = [i for i, l in enumerate(lines) if l.startswith("- Run after the text was fixed and before any training")]
assert len(i11) == 1
lines.insert(i11[0], "- Run by the independent reader of this stage before this text was fixed (`larger/preflight/`, 4 December 2026, 18:43 to " + until + " UTC), in a copy of the code: the planted tests "
 "without PyTorch; `lg_tests_torch.py` and `lg_tests_strict.py` (PyTorch loaded, NOTHING TRAINED; they read the real TRAINING and VALIDATION pictures through the guard as the builder's runs did, "
 "and one of them runs the saved network `C1_s0` over the ten validation eyes for a refusal; no score of a validation eye was printed or kept); the saved small network `U_s0` loaded and saved again "
 "under two file names (no picture); the gate's check on made-up records. The text that this one replaces (SHA-256 `0c179ff333b52a3e059f7c7611a88f6d58252c3776559f4eff3515782a502a18`, fixed at "
 "18:40 UTC) differs from it in the wording of the gate's third stop rule (sections 2.3, 3.1 and 3.2, and section 10, point 17) and in this point; no training ran under it.")
path.write_text("\n".join(lines))
print("mend 2 applied to", path)
