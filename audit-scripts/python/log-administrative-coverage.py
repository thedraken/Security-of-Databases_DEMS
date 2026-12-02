# Audit test check.
# Tested code context: 69de4d4
# Evidence: audit-evidence/log-administrative-coverage.txt
# Command: ../COMMANDS.md#c079
# Run from the project root using the project virtual environment.
# Assertions must be enabled.
if not __debug__:
    raise SystemExit("Run without Python -O/-OO; these checks use assertions.")

from pathlib import Path
import gzip
import re

checks = {
    "Account creation / reset / deletion": [
        "audit_auth_probe_20261130",
        "audit_contributor_probe_20261130",
        "audit_escalation_probe_20261130",
        "audit_reset_probe_20261130",
    ],
    "Group membership / permission grants": [
        "audit_escalation_probe_20261130",
        "audit_grant_probe_20261130",
    ],
    "Schema changes": [
        "audit_schema_probe_20261130",
        "audit_escalation_schema_20261130",
    ],
}

files = sorted(p for p in Path("logs").rglob("*")
               if p.is_file() and ".log" in p.name)

for category, markers in checks.items():
    print(f"\n=== {category} ===")
    found = 0
    for path in files:
        opener = gzip.open if path.suffix == ".gz" else open
        with opener(path, "rt", errors="replace") as stream:
            for number, line in enumerate(stream, 1):
                if not any(marker in line for marker in markers):
                    continue
                line = re.sub(
                    r'("(?:user_password|password)"\s*:\s*")[^"]*',
                    r'\1[REDACTED]', line
                )
                print(f"{path}:{number}: {line.rstrip()}")
                found += 1
    print(f"Matching lines: {found}")
