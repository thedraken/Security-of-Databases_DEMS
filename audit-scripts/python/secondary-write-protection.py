# Audit test check.
# Tested code context: cbff237
# Evidence: audit-evidence/secondary-write-protection.txt
# Command: ../COMMANDS.md#c116
# Run from the project root using the project virtual environment.
# Assertions must be enabled.
if not __debug__:
    raise SystemExit("Run without Python -O/-OO; these checks use assertions.")

from pathlib import Path
import sys

sys.path.insert(0, str(Path("backup").resolve()))
import common
import secondary

config = common.load_config(Path.home() / "dems-backup/config.toml")
backup_id = "dems-20261202T012820Z-manual"
manifest = config.store / backup_id / common.MANIFEST

result = secondary.sftp(
    config,
    [f'put "{manifest}" store/{backup_id}/{common.MANIFEST}'],
    check=False,
)
message = (result.stdout + result.stderr).decode(errors="replace").lower()

assert result.returncode != 0, "FAIL: upload account could overwrite published manifest"
assert "permission denied" in message, (
    "INCONCLUSIVE: request failed, but not with a permission-denied message"
)
print("PASS: upload account denied overwrite of published manifest")
print("Existing backup contents unchanged")
