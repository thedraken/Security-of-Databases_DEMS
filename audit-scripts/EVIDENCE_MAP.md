# Evidence to generating commands

Links map the committed evidence to its generating commands and tested code context. Prerequisite fixture creation and earlier failed attempts are retained in the command record. Re-running a command creates new observations, not the historical result.

| Evidence | Tested code | Generator |
|---|---|---|
| [backup-genuine-verify.txt](../audit-evidence/backup-genuine-verify.txt) | `cbff237` | [C100](COMMANDS.md#c100) |
| [backup-manifest-tampered.txt](../audit-evidence/backup-manifest-tampered.txt) | `cbff237` | [C107](COMMANDS.md#c107) |
| [backup-missing-key.txt](../audit-evidence/backup-missing-key.txt) | `cbff237` | [C108](COMMANDS.md#c108) / [Python](python/backup-missing-key.py) |
| [backup-retention-test.txt](../audit-evidence/backup-retention-test.txt) | `cbff237` | [C110](COMMANDS.md#c110) / [Python](python/backup-retention-test.py) |
| [backup-tampered-verify.txt](../audit-evidence/backup-tampered-verify.txt) | `cbff237` | [C102](COMMANDS.md#c102) |
| [cross-machine-recovery-environment.txt](../audit-evidence/cross-machine-recovery-environment.txt) | `2ab87d9` | Recovery computer facts; see [Cross-machine recovery](#cross-machine-recovery) |
| [cross-machine-recovery-handoff.json](../audit-evidence/cross-machine-recovery-handoff.json) | `2ab87d9` | Written by the sender's backup package; see [Cross-machine recovery](#cross-machine-recovery) |
| [cross-machine-recovery-report.json](../audit-evidence/cross-machine-recovery-report.json) | `2ab87d9` | Report written by `restore.py restore`; see [Cross-machine recovery](#cross-machine-recovery) |
| [cross-machine-recovery-restore.txt](../audit-evidence/cross-machine-recovery-restore.txt) | `2ab87d9` | `restore.py verify` and `restore.py restore`; see [Cross-machine recovery](#cross-machine-recovery) |
| [cross-machine-recovery-sender-log.txt](../audit-evidence/cross-machine-recovery-sender-log.txt) | `2ab87d9` | Log of the sender's backup tool; see [Cross-machine recovery](#cross-machine-recovery) |
| [direct-grant-state-check.txt](../audit-evidence/direct-grant-state-check.txt) | `69de4d4` | [C043](COMMANDS.md#c043) |
| [encryption-after-update.txt](../audit-evidence/encryption-after-update.txt) | `cbff237` | [C117](COMMANDS.md#c117) / [Python](python/encryption-after-update.py) |
| [encryption-coverage.txt](../audit-evidence/encryption-coverage.txt) | `69de4d4` | [C062](COMMANDS.md#c062) |
| [encryption-rejection.txt](../audit-evidence/encryption-rejection.txt) | `69de4d4` | [C055](COMMANDS.md#c055) / [Python](python/encryption-rejection.py) |
| [encryption-roundtrip.txt](../audit-evidence/encryption-roundtrip.txt) | `69de4d4` | [C054](COMMANDS.md#c054) / [Python](python/encryption-roundtrip.py) |
| [encryption-stored-data.txt](../audit-evidence/encryption-stored-data.txt) | `69de4d4` | [C056](COMMANDS.md#c056) / [Python](python/encryption-stored-data.py) |
| [hashing-helper.txt](../audit-evidence/hashing-helper.txt) | `69de4d4` | [C057](COMMANDS.md#c057) / [Python](python/hashing-helper.py) |
| [hashing-stored-data.txt](../audit-evidence/hashing-stored-data.txt) | `69de4d4` | [C058](COMMANDS.md#c058) / [Python](python/hashing-stored-data.py) |
| [logging-probe-complete.txt](../audit-evidence/logging-probe-complete.txt) | `69de4d4` | [C077](COMMANDS.md#c077) |
| [rbac-initial.txt](../audit-evidence/rbac-initial.txt) | `69de4d4` | [C002](COMMANDS.md#c002) |
| [recovery-independent-counts.txt](../audit-evidence/recovery-independent-counts.txt) | `cbff237` | [C105](COMMANDS.md#c105) / [Python](python/recovery-independent-counts.py) |
| [recovery-restore.txt](../audit-evidence/recovery-restore.txt) | `cbff237` | [C103](COMMANDS.md#c103), [C104](COMMANDS.md#c104) |
| [recovery-source-baseline.json](../audit-evidence/recovery-source-baseline.json) | `cbff237` | [C098](COMMANDS.md#c098) / [Python](python/recovery-source-baseline.py) |
| [secondary-fetch.txt](../audit-evidence/secondary-fetch.txt) | `cbff237` | [C114](COMMANDS.md#c114) |
| [secondary-fetched-verify.txt](../audit-evidence/secondary-fetched-verify.txt) | `cbff237` | [C115](COMMANDS.md#c115) |
| [secondary-transfer.txt](../audit-evidence/secondary-transfer.txt) | `cbff237` | [C113](COMMANDS.md#c113) |
| [secondary-write-protection.txt](../audit-evidence/secondary-write-protection.txt) | `cbff237` | [C116](COMMANDS.md#c116) / [Python](python/secondary-write-protection.py) |
| [server-version.json](../audit-evidence/server-version.json) | `69de4d4` | [C014](COMMANDS.md#c014) |
| [violation-query-comparison.txt](../audit-evidence/violation-query-comparison.txt) | `cbff237` | [C118](COMMANDS.md#c118) / [Python](python/violation-query-comparison.py) |

## Cross-machine recovery

The `cross-machine-recovery-*` files record the recovery of a backup made on macOS on a different computer (Windows 11, WSL 2) on 2 December 2026. They were produced after the command record above was written, so they have no `C` number. The recovery used the existing `restore.py verify` and `restore.py restore` commands as described in [backup/README.md](../backup/README.md) (Recovery on another computer), and the results are summarised in [TESTING.md](../TESTING.md). `cross-machine-recovery-handoff.json` and `cross-machine-recovery-sender-log.txt` come from the sender's package. Tested code `2ab87d9` is the commit of the backup tool named in that package.
