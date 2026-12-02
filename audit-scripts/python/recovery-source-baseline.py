# Audit test check.
# Tested code context: cbff237
# Evidence: audit-evidence/recovery-source-baseline.json
# Command: ../COMMANDS.md#c098
# Run from the project root using the project virtual environment.
# Assertions must be enabled.
if not __debug__:
    raise SystemExit("Run without Python -O/-OO; these checks use assertions.")

import json
import sys
from datetime import datetime, timezone

import requests

sys.path.insert(0, "scripts")
import common

response = requests.post(
    f"{common.BASE_URL.rstrip('/')}/gremlin",
    auth=(common.USERNAME, common.ADMIN_PASSWORD),
    json={
        "gremlin": "g.V().count().next()",
        "aliases": {"graph": "DEFAULT-hugegraph", "g": "__g_DEFAULT-hugegraph"},
    },
    timeout=30,
)
response.raise_for_status()
vertices = response.json()["result"]["data"]

response = requests.post(
    f"{common.BASE_URL.rstrip('/')}/gremlin",
    auth=(common.USERNAME, common.ADMIN_PASSWORD),
    json={
        "gremlin": "g.E().count().next()",
        "aliases": {"graph": "DEFAULT-hugegraph", "g": "__g_DEFAULT-hugegraph"},
    },
    timeout=30,
)
response.raise_for_status()
edges = response.json()["result"]["data"]

print(json.dumps({
    "recorded_utc": datetime.now(timezone.utc).isoformat(),
    "vertices": vertices,
    "edges": edges,
}, indent=2))
