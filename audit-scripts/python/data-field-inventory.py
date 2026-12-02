# Audit test check.
# Tested code context: 69de4d4
# Evidence: audit-evidence/data-field-inventory.txt
# Command: ../COMMANDS.md#c061
# Run from the project root using the project virtual environment.
# Assertions must be enabled.
if not __debug__:
    raise SystemExit("Run without Python -O/-OO; these checks use assertions.")

import json
from pathlib import Path

schema = json.loads(Path("json/graph_schema.json").read_text())
for vertex in schema["vertices"]:
    print(f'{vertex["name"]}: {", ".join(vertex["properties"])}')
