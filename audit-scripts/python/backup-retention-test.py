# Audit test check.
# Tested code context: cbff237
# Evidence: audit-evidence/backup-retention-test.txt
# Command: ../COMMANDS.md#c110
# Run from the project root using the project virtual environment.
# Assertions must be enabled.
if not __debug__:
    raise SystemExit("Run without Python -O/-OO; these checks use assertions.")

import json
import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path("backup").resolve()))
import common
import backup as backup_tool

config = common.load_config(Path.home() / "dems-backup/config.toml")
source = config.store / "dems-20261202T013449Z-scheduled"
original_store = config.store
assert source.is_dir(), "Scheduled backup not found"

with tempfile.TemporaryDirectory(
    prefix="retention-test-", dir=config.state
) as temporary:
    config.store = Path(temporary) / "store"
    config.store.mkdir(mode=0o700)
    assert config.store.resolve() != original_store.resolve()
    config.backup["keep_scheduled"] = 2
    config.secondary["enabled"] = False

    def fixture(second, reason="scheduled"):
        name = f"dems-20260101T0000{second:02d}Z-{reason}"
        folder = config.store / name
        shutil.copytree(source, folder)
        manifest_path = folder / common.MANIFEST
        manifest = json.loads(manifest_path.read_text())
        manifest.update(
            backup_id=name,
            reason=reason,
            created_utc=f"2026-01-01T00:00:{second:02d}+00:00",
        )
        manifest_path.write_text(json.dumps(manifest))
        (folder / common.SIGNATURE).unlink()
        backup_tool.sign(
            config, manifest_path, folder / common.SIGNATURE
        )
        common.verify_set(config, folder, name)
        return folder

    oldest = fixture(1)
    newest = [fixture(2), fixture(3)]
    manual = fixture(4, "manual")
    damaged = fixture(5)
    with (damaged / common.ARCHIVE).open("ab") as stream:
        stream.write(b"damage")
    unfinished = config.store / "dems-20260101T000006Z-scheduled.partial"
    unfinished.mkdir()

    backup_tool.apply_retention(config)

    assert not oldest.exists(), "Oldest valid scheduled copy remained"
    assert all(p.exists() for p in newest), "Newest scheduled copies removed"
    assert manual.exists(), "Manual copy removed"
    assert damaged.exists(), "Damaged copy removed"
    assert unfinished.exists(), "Unfinished copy removed"
    print("PASS: oldest valid scheduled copy removed")
    print("PASS: newest two valid scheduled copies retained")
    print("PASS: manual, damaged and unfinished copies preserved")
    print("Real backup store and configuration unchanged")
