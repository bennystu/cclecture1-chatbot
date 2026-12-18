"""Add the good_reply notes (all cases) and ideal_reply (tuning half only) to the draft; write test_set.json."""

import json
from pathlib import Path

cases = json.loads(Path("scratch/test_set_draft.json").read_text())
notes = json.loads(Path("scratch/notes.json").read_text())
assert {c["id"] for c in cases} == set(notes), "every case needs a note"
for c in cases:
    c.update(notes[c["id"]])
    assert ("ideal_reply" in c) == (c["half"] == "tuning"), f"{c['id']}: ideal answers are for the tuning half only"
Path("test_set.json").write_text(json.dumps(cases, indent=1, ensure_ascii=False) + "\n")
print(len(cases), "cases written to test_set.json")
