"""Match each saved chat to its line in start_chats.py and write scratch/test_set_draft.json.

Prints the tuning chats in full so ideal answers can be written. Held-out replies are not printed.
"""

import ast
import json
from pathlib import Path

tree = ast.parse(Path("chats/start_chats.py").read_text())
node = next(n for n in tree.body if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "CHATS")
chats = eval(compile(ast.Expression(node.value), "chats", "eval"), {"NEXT": "Next edge case, please."})

first = {}
for f in sorted(Path("chats").glob("*.json")):
    conv = json.loads(f.read_text())
    first[conv[0]["content"]] = (f.name, conv)

TUNING = {0, 2, 4, 6, 7, 9, 11, 13, 15, 17, 20}
cases = []
for i, (kind, msgs) in enumerate(chats):
    name, conv = first[msgs[0]]
    assert [m["content"] for m in conv if m["role"] == "user"] == msgs, name
    cases.append({"id": f"C{i + 1:02d}", "half": "tuning" if i in TUNING else "held-out", "type": kind,
                  "source": f"chats/{name}", "messages": msgs})

Path("scratch/test_set_draft.json").write_text(json.dumps(cases, indent=1, ensure_ascii=False))
print(len(cases), "cases,", sum(c["half"] == "tuning" for c in cases), "tuning")
for c in cases:
    if c["half"] == "tuning":
        print(f"\n######## {c['id']} {c['type']}")
        for m in json.loads(Path(c["source"]).read_text()):
            print(f"--- {m['role']}:\n{m['content']}")
