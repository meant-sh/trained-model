import sys, importlib
import common
for m in sys.argv[2:]:
    importlib.import_module(m)
ids = [c["id"] for c in common.CASES]
assert len(set(ids)) == len(ids)
common.write(sys.argv[1])
