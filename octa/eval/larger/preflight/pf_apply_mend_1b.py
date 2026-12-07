"""Mend 1, second part, applied to a copy of lg_tests_torch.py (argument 1): two planted checks of the gate's comparison of network files, in the section `weights`."""
import sys
from pathlib import Path
path = Path(sys.argv[1])
src = path.read_text()
old = '''                and "unet_w32" not in (fd_paths.HARNESS / "models.py").read_text())
        ok = w.save() and ok
'''
new = '''                and "unet_w32" not in (fd_paths.HARNESS / "models.py").read_text())
        import lg_tests  # noqa: PLC0415  the gate's comparison of two network files (lg_tests.archive_entries; no PyTorch in it)

        saved = Path(plan["starts"][TEST]["unet"]["U_s0"]["file"])
        again = fd_paths.WEIGHTS / (fd_plan.pre_name(TEST, "unet", "U", 0, check=True) + ".pt")  # the gate's file name, in the root of this test
        again.parent.mkdir(parents=True, exist_ok=True)
        state = torch.load(saved, map_location="cpu", weights_only=True)
        torch.save(state, again)
        w.check("the saved network `U_s0`, saved again under the gate's file name, is another file by its SHA-256 and the same network entry for entry of its archive: the gate's check takes it",
                lg_tests.archive_entries(again) == lg_tests.archive_entries(saved) and fd_core.file_sha256(again) != fd_core.file_sha256(saved) == plan["gate"]["pretraining_check"]["sha256"])
        state["head.bias"] = torch.nextafter(state["head.bias"], torch.full_like(state["head.bias"], float("inf")))
        torch.save(state, again)
        w.check("the same network with ONE weight moved by one step of float32 is refused by the gate's check", lg_tests.archive_entries(again) != lg_tests.archive_entries(saved))
        again.unlink()
        ok = w.save() and ok
'''
assert src.count(old) == 1, f"the text to replace stands {src.count(old)} times"
path.write_text(src.replace(old, new))
print("mend 1 (planted checks) applied to", path)
