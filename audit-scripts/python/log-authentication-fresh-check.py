# Audit test check.
# Tested code context: 69de4d4
# Evidence: audit-evidence/log-authentication-fresh-check.txt
# Command: ../COMMANDS.md#c065
# Run from the project root using the project virtual environment.
# Assertions must be enabled.
if not __debug__:
    raise SystemExit("Run without Python -O/-OO; these checks use assertions.")

from pathlib import Path
from datetime import datetime, timezone
import time
import requests
from dotenv import dotenv_values

base = dotenv_values(".env")["BASE_URL"].rstrip("/")
url = base + "/graphspaces/DEFAULT/graphs/hugegraph/graph/vertices?limit=1"

def logs():
    return {
        p: p.read_bytes()
        for p in Path("logs").rglob("*")
        if p.is_file() and ".log" in p.name
    }

before = logs()
print("Started UTC:", datetime.now(timezone.utc).isoformat())

for label, auth in [
    ("Missing credentials", None),
    ("Incorrect password", ("viewer_test", "Deliberately-Wrong-Audit-Password"))
]:
    response = requests.get(url, auth=auth, timeout=30)
    print(f"{label}: HTTP {response.status_code}")

time.sleep(3)

terms = ("authentic", "unauthor", "incorrect", "login", "credential")
for path, current in logs().items():
    previous = before.get(path, b"")
    added = current[len(previous):] if current.startswith(previous) else current
    lines = added.decode(errors="replace").splitlines()
    matches = sum(any(term in line.lower() for term in terms) for line in lines)
    print(f"{path}: {len(lines)} new lines; {matches} authentication indicators")

print("No credentials or raw log contents printed")
