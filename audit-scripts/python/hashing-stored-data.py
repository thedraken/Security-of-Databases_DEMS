# Audit test check.
# Tested code context: 69de4d4
# Evidence: audit-evidence/hashing-stored-data.txt
# Command: ../COMMANDS.md#c058
# Run from the project root using the project virtual environment.
# Compatibility adjustment: Use pii._verify_secret in the updated helper; the initial helper used pii.verify_secret.
# Assertions must be enabled.
if not __debug__:
    raise SystemExit("Run without Python -O/-OO; these checks use assertions.")

import json
import sys
from pathlib import Path

sys.path.insert(0, "scripts")
import common
import pii

files = list(Path("data").glob("expected_safe*words.json"))
assert len(files) == 1, "Expected exactly one safe-word test-data file"
expected = json.loads(files[0].read_text())

people = common.request(
    common.GRAPH_URL, "GET",
    "/graph/vertices?label=person&limit=1000"
)["vertices"]

checked = 0
for person in people:
    props = person["properties"]
    name = props.get("name")
    if name not in expected:
        continue
    secret = expected[name]
    stored = props.get("safe_word")
    assert stored, "FAIL: expected stored hash missing"
    assert pii._verify_secret(secret, stored), "FAIL: correct secret rejected"
    assert not pii._verify_secret(secret + "-audit-wrong", stored), \
        "FAIL: incorrect secret accepted"
    checked += 1

assert checked == len(expected) > 0, "FAIL: sample coverage incomplete"
print(f"PASS: all {checked} stored sample hashes accept correct secrets")
print(f"PASS: all {checked} reject incorrect secrets")
print("No secrets or hashes printed")
