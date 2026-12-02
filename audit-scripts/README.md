# Audit test commands and scripts

This folder contains the test commands and Python checks used for the security audit documented in [`TESTING.md`](../TESTING.md).

| Tested code | Checks |
|---|---|
| `69de4d4` | Initial access-control, escalation, encryption/hashing, logging and local exposure checks |
| `cbff237` | Updated encryption helper retest, backup/recovery, retention, secondary storage and detection-query comparison |

The tested database was not regenerated after the code update. The results describe the original synthetic dataset: 251 vertices, 610 edges and 100 sessions. Local configuration qualifications remain in `TESTING.md`.

## How the text files were generated

Commands produced HTTP responses, Python assertion output, log-search results or output from the existing verification tools. `tee` saved the terminal output, for example:

```bash
python backup/restore.py verify \
  "$HOME/dems-backup/store/dems-20261202T012820Z-manual" \
  2>&1 | tee audit-results/backup-genuine-verify.txt
```

This invokes the backup verifier's completeness, trusted-signature and archive size/SHA-256 checks. `2>&1` includes diagnostic output. The actual restore and functional checks were separate tests.

The 24 selected evidence files are unchanged. Personal paths in three captures use `<PROJECT>` or `<BACKUP_BASE>`; test outcomes were retained.

## Files

- [`EVIDENCE_MAP.md`](EVIDENCE_MAP.md): each committed result linked to its command/check and tested commit.
- [`COMMANDS.md`](COMMANDS.md): REST/Gremlin requests, fixture preparation, cleanup, diagnostics and backup/recovery invocations.
- [`python/`](python/): 17 Python checks, initially run inline and now stored as individual files.
- [`MANUAL_CHECKS.md`](MANUAL_CHECKS.md): browser login, shared query history and Hubble diagnostic procedures.
- [`provenance.json`](provenance.json): command index and compatibility notes. Reference timestamps are not execution timestamps.

The existing [RBAC suite](../scripts/tests/test_rbac.py) and [backup/recovery tools](../backup/README.md) remain in their original project locations.

## Repeating checks

Run from the project root using the virtual environment and matching local configuration/data. Preserve the earlier evidence by using a new output filename:

```bash
set -o pipefail
mkdir -p audit-results
.venv/bin/python audit-scripts/python/encryption-after-update.py \
  2>&1 | tee audit-results/replay-encryption-after-update.txt
```

Assertions must remain enabled, so do not use Python `-O`/`-OO`. `pipefail` preserves a failing test's exit status. Compare `curl` HTTP responses with the intended policy; a successful `curl` exit alone does not mean authorization passed.

Two hashing files use the updated helper name `pii._verify_secret` instead of `pii.verify_secret`. Their headers identify the change. The assertion-enabled guard is also part of the standalone files. The corresponding `COMMANDS.md` entries retain the earlier invocations.

Probe/backup IDs, ports and time windows describe the tested setup. Create fresh disposable fixtures and update references before repeating mutation checks; do not replay `COMMANDS.md` wholesale. Some checks require generated data, logs/archives, keys, a backup set or the recovered instance. Temporary probe passwords use placeholders. Secrets and raw logs are excluded.

This folder documents the existing tests, not a new complete rerun. Browser screenshots are separate; source-review observations and untested areas remain as recorded in `TESTING.md`, `MANUAL_CHECKS.md` and `RISKS.md`.
