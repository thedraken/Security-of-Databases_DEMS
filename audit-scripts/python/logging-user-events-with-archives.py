# Audit test check.
# Tested code context: 69de4d4
# Evidence: audit-evidence/logging-user-events-with-archives.txt
# Command: ../COMMANDS.md#c086
# Run from the project root using the project virtual environment.
# Assertions must be enabled.
if not __debug__:
    raise SystemExit("Run without Python -O/-OO; these checks use assertions.")

from pathlib import Path
import gzip

marker = "audit_logging_user_20261201"
for path in sorted(Path("logs").rglob("*audit*")):
    if not path.is_file():
        continue
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", errors="replace") as stream:
        for number, line in enumerate(stream, 1):
            if marker in line:
                print(f"{path}:{number}: {line.rstrip()}")
