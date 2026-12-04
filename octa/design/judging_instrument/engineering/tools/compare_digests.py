"""Compare two digest files of tools/determinism.py: which entries differ."""
import json, sys
a, b = json.load(open(sys.argv[1])), json.load(open(sys.argv[2]))
keys = sorted(set(a) | set(b))
skip = lambda k: k.startswith("_") or k.startswith("randomise.") or k in ("network_tables_unchanged", "signal_cache_entries_after_4_renders") or k.endswith(".alone") or k.endswith(".outer_volume")
shared = [k for k in keys if k in a and k in b and not skip(k)]
different = [k for k in shared if a[k] != b[k]]
print(f"{sys.argv[1].split('/')[-1]} against {sys.argv[2].split('/')[-1]}: {len(shared)} entries in both, {len(different)} differ; only in first {len([k for k in keys if k not in b and not skip(k)])}, only in second {len([k for k in keys if k not in a and not skip(k)])}")
for k in different[:40]:
    print("   differs:", k)
for k in keys:
    if skip(k) and not k.startswith("_"):
        print("   ", k, "=", (a.get(k), b.get(k)))
