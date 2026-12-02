# Audit test check.
# Tested code context: cbff237
# Evidence: audit-evidence/recovery-independent-counts.txt
# Command: ../COMMANDS.md#c105
# Run from the project root using the project virtual environment.
# Assertions must be enabled.
if not __debug__:
    raise SystemExit("Run without Python -O/-OO; these checks use assertions.")

import json
import sys
from pathlib import Path
import requests

sys.path.insert(0, "scripts")
import common

baseline = json.loads(
    Path("audit-results/recovery-source-baseline.json").read_text()
)
expected = {
    "vertices": baseline["vertices"],
    "edges": baseline["edges"],
}

for label, url in (
    ("Original", "http://127.0.0.1:8080"),
    ("Recovered", "http://127.0.0.1:18090"),
):
    actual = {}
    for kind, query in (
        ("vertices", "g.V().count().next()"),
        ("edges", "g.E().count().next()"),
    ):
        response = requests.post(
            f"{url}/gremlin",
            auth=(common.USERNAME, common.ADMIN_PASSWORD),
            json={
                "gremlin": query,
                "aliases": {
                    "graph": "DEFAULT-hugegraph",
                    "g": "__g_DEFAULT-hugegraph",
                },
            },
            timeout=30,
        )
        response.raise_for_status()
        actual[kind] = response.json()["result"]["data"]

    assert actual == expected, f"FAIL: {label}: {actual} != {expected}"
    print(f"PASS: {label} matches baseline: {actual}")

print("PASS: original and recovered databases both answer authenticated queries")
