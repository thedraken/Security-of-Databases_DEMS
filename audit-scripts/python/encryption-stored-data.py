# Audit test check.
# Tested code context: 69de4d4
# Evidence: audit-evidence/encryption-stored-data.txt
# Command: ../COMMANDS.md#c056
# Run from the project root using the project virtual environment.
# Assertions must be enabled.
if not __debug__:
    raise SystemExit("Run without Python -O/-OO; these checks use assertions.")

import sys
sys.path.insert(0, "scripts")
import common
import pii

people = common.request(
    common.GRAPH_URL, "GET",
    "/graph/vertices?label=person&limit=1000"
)["vertices"]

checked = 0
for person in people:
    token = person.get("properties", {}).get("pii")
    if not token:
        continue
    plaintext = pii.decrypt(token)
    assert token != plaintext, "FAIL: stored value equals plaintext"
    checked += 1

assert checked > 0, "FAIL: no encrypted sample values found"
print(f"PASS: {checked} stored PII values retrieved and decrypted")
print("No plaintext values or encryption keys printed")
