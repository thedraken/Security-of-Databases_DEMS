# Audit test check.
# Tested code context: cbff237
# Evidence: audit-evidence/backup-missing-key.txt
# Command: ../COMMANDS.md#c108
# Run from the project root using the project virtual environment.
# Assertions must be enabled.
if not __debug__:
    raise SystemExit("Run without Python -O/-OO; these checks use assertions.")

from pathlib import Path
import subprocess
import tempfile

archive = (
    Path.home()
    / "dems-backup/store/dems-20261202T012820Z-manual/data.tar.gz.gpg"
)

with tempfile.TemporaryDirectory(prefix="dems-no-key-") as home:
    result = subprocess.run(
        [
            "gpg", "--homedir", home,
            "--batch", "--no-tty",
            "--status-fd", "1",
            "--output", "/dev/null",
            "--decrypt", str(archive),
        ],
        capture_output=True,
        text=True,
    )
    statuses = result.stdout.splitlines()
    assert result.returncode != 0, "FAIL: decryption unexpectedly succeeded"
    assert any("NO_SECKEY" in line for line in statuses), (
        "INCONCLUSIVE: command failed without confirming a missing secret key"
    )
    print("PASS: genuine backup cannot be decrypted with an empty keyring")
    print("GnuPG confirmed: required private key is absent")
    print("No decrypted data or secrets printed")
