"""Write the case file and the two side files from the batch modules.

Usage: python3 build.py
"""

import importlib
import json
import os

import lib

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(REPO, "cases", "train", "curlsend.jsonl")

for name in ("b1", "b2", "b3", "b4"):
    if os.path.exists(os.path.join(HERE, name + ".py")):
        importlib.import_module(name)

main, wrong, alt = [], [], []
for number, entry in enumerate(lib.CASES, 1):
    case = dict(id="csend-%04d" % number, **entry["case"])
    main.append(case)
    for kind, target in (("wrong", wrong), ("alt", alt)):
        for index, command in enumerate(entry[kind], 1):
            target.append(dict(case, id="%s-%s%d" % (case["id"], kind[0], index), reference=command))

for path, cases in ((OUT, main), (os.path.join(HERE, "wrong.jsonl"), wrong), (os.path.join(HERE, "alt.jsonl"), alt)):
    with open(path, "w") as handle:
        for case in cases:
            handle.write(json.dumps(case, ensure_ascii=False) + "\n")
print(len(main), "cases,", len(wrong), "wrong,", len(alt), "alt")
