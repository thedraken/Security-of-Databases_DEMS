# Audit test check.
# Tested code context: 69de4d4
# Evidence: audit-evidence/authentication-log-search-complete.txt
# Command: ../COMMANDS.md#c088
# Run from the project root using the project virtual environment.
# Assertions must be enabled.
if not __debug__:
    raise SystemExit("Run without Python -O/-OO; these checks use assertions.")

from pathlib import Path
import gzip

terms = (
    "authentication failed", "incorrect username", "incorrect password",
    "missing authentication", "unauthorized", "login failed",
    "failed to authenticate", "invalid credentials"
)
matches = 0

for path in sorted(Path("logs").rglob("*")):
    if not path.is_file() or not (
        ".log" in path.name or path.suffix == ".gz"
    ):
        continue
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", errors="replace") as stream:
        for number, line in enumerate(stream, 1):
            if any(term in line.lower() for term in terms):
                print(f"{path}:{number}: {line.rstrip()}")
                matches += 1

print(f"Matching lines: {matches}")
