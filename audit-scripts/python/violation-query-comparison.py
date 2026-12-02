# Audit test check.
# Tested code context: cbff237
# Evidence: audit-evidence/violation-query-comparison.txt
# Command: ../COMMANDS.md#c118
# Run from the project root using the project virtual environment.
# Assertions must be enabled.
if not __debug__:
    raise SystemExit("Run without Python -O/-OO; these checks use assertions.")

import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import requests

sys.path.insert(0, "scripts")
import common

expected = json.loads(Path("data/expected_violations.json").read_text())
assert expected, "Expected-violation file is empty"

query = """
g.V().hasLabel('person').out('has_account').as('a').
  in('session_created_by').as('s').
  out('session_used_service').as('svc').
  not(select('a').out('has_role').
      out('grants_permission').out('applies_to').where(eq('svc'))).
  project('username','service','opened').
    by(select('a').values('username')).
    by(select('svc').values('name')).
    by(select('s').values('date_opened').map{it.get().getTime()})
"""

response = requests.post(
    f"{common.BASE_URL.rstrip('/')}/gremlin",
    auth=(common.USERNAME, common.ADMIN_PASSWORD),
    json={
        "gremlin": query,
        "aliases": {"graph": "DEFAULT-hugegraph", "g": "__g_DEFAULT-hugegraph"},
    },
    timeout=30,
)
response.raise_for_status()
body = response.json()
assert body["status"]["code"] == 200, "Gremlin query failed"
found = body["result"]["data"]

def expected_key(row):
    moment = datetime.strptime(
        row["date_opened"], "%Y-%m-%d %H:%M:%S"
    ).replace(tzinfo=timezone.utc)
    return row["username"], row["service"], int(moment.timestamp() * 1000)

wanted = Counter(expected_key(row) for row in expected)
actual = Counter(
    (row["username"], row["service"], int(row["opened"]))
    for row in found
)

missing = sum((wanted - actual).values())
extra = sum((actual - wanted).values())
print(f"Expected cases: {sum(wanted.values())}")
print(f"Detected cases: {sum(actual.values())}")
print(f"Missing cases: {missing}")
print(f"Unexpected cases: {extra}")
assert missing == extra == 0, "FAIL: detected cases differ from expected cases"
print("PASS: detected cases exactly match the planted violations")
print("No individual records or credentials printed")
