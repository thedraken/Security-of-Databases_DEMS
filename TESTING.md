# Security testing

This record summarises security checks, results, supporting evidence and coverage limitations. It includes the existing RBAC suite, additional targeted checks, and backup/recovery verification.

## Versions and scope

- Initial security testing: `69de4d4706d8a8ebc192856abeaeba449c0b17a7`.
- Updated code, encryption helper retest, backup/recovery and query comparison: `cbff237e0ccc001f17dd4af58ea8f08afd1eac1f`.
- Local macOS/Docker deployment, synthetic data; HugeGraph core 1.8.0. Updating code did not regenerate the database: baseline 251 vertices, 610 edges and 100 sessions.
- A local Hubble forwarded-header workaround was used before adopting/reviewing the team's update. Final deployment of the team proxy configuration has not been independently confirmed here.
- Selected evidence is in `audit-evidence/`. Raw local responses, logs, keys and archives are deliberately excluded from this contribution.

## Results

| Area | Procedure and result | Evidence / qualification |
|---|---|---|
| Existing RBAC suite | Ran the existing five-role pytest suite: 5 passed. | `audit-evidence/rbac-initial.txt`; five parametrized tests, not five individual permission comparisons. |
| Authentication | Missing/incorrect credentials returned 401; correct viewer credentials returned 200. | `unauthenticated-read.txt`, `incorrect-password-read.txt`, `viewer-authenticated-read.txt` retained locally. |
| Schema authorization | Contributor create denied 403; project admin create accepted, read confirmed, deletion confirmed by subsequent 404. | Local schema probe responses; temporary property removed. |
| Account creation | Contributor and project admin received 201 creating native database users. | Confirmed policy mismatch. Viewer success was separately reported in team discussion; it was not independently retested in this audit. |
| Membership escalation | Contributor/project admin could not assign probe user to project-admin group: 403. Probe schema write remained denied. | Local membership and before/after responses; probe removed. |
| Direct permission grant | Both roles denied; administrator positive control succeeded; no grant after denied attempts. | `audit-evidence/direct-grant-state-check.txt`; temporary grant/group removed. |
| Other-user password reset | Both roles denied. Original password still authenticated; proposed password failed authentication. | Local reset responses; temporary account removed. |
| REST/Gremlin integrity | Viewer updates denied and readback unchanged; contributor updates succeeded and readback changed. | Local paired operation/readback responses; temporary devices removed. |
| Field encryption | Roundtrip and stored PII decryption passed; wrong key/tampered ciphertext rejected. | `audit-evidence/encryption-*.txt`; all 20 stored PII values tested initially. Updated helper roundtrip/wrong-key retested. |
| Safe-word hashing | Correct/incorrect candidates, random salts, and all 20 stored sample secrets checked initially. Updated helper retest passed. | `audit-evidence/hashing-*.txt`, `encryption-after-update.txt`. No secret values printed. |
| Exposure/TLS | HTTPS interface responded without bypassing certificate verification; HTTP UI redirected; published ports loopback-bound. | `https-interface.txt`, `http-interface-redirect.txt`, `service-exposure.txt`. Local API/internal connections still HTTP. |
| Activity logging | Fresh create/read/update/delete and denied update correlated with actor/time/resource. Independent readback checked actual state. | `audit-evidence/logging-probe-complete.txt`. Permission decisions alone are not transaction-commit proof. |
| Authentication logging | Tested rejected requests and searched current/archived logs and relevant console windows; no explicit authentication-failure event found. Successful browser `/auth/login` observed. | Scoped finding, not proof that no component ever records failures. |
| Administrative logging | Fresh admin create/delete succeeded, but inspected audit entries lacked explicit operation/outcome and clear created-account identification. | Local `user-management-audit-context.txt`; endpoint/requester logging is partial coverage. |
| Query-history confidentiality | A fresh different-user session saw/loaded another user's statement/status; executing restricted query was denied. | Screenshots retained separately. Team-known issue, independently reproduced; final-version retest pending. |
| Detection query | Matched account/service/session-time against expected cases: 8 detected, 0 missing, 0 unexpected. | `audit-evidence/violation-query-comparison.txt`; only current dataset/rule covered. |
| Manual backup | Full encrypted physical backup published; source reported healthy after 13.1-second outage. | Backup tool's local log; completed backup ID `dems-20261202T012820Z-manual`. |
| Signature/checksum | Genuine set accepted; one-byte archive change rejected; manifest whitespace change rejected. | `audit-evidence/backup-*-verify.txt`, `backup-manifest-tampered.txt`. Disposable copies only. |
| Decryption key | Genuine archive could not decrypt with empty keyring; GnuPG reported NO_SECKEY. | `audit-evidence/backup-missing-key.txt`. Wrong passphrase separately untested. |
| Isolated recovery | Archive inventory matched all 48 entries; new volume filled/compared; functional verifier ran 23 checks: 22 passed, 0 failed, 1 review. | `audit-evidence/recovery-restore.txt`. Reported physical recovery 36.8 seconds. Review entry: 8 planted violations. |
| Independent recovery comparison | Original and recovered instances both matched saved 251-vertex/610-edge baseline. | `audit-evidence/recovery-source-baseline.json`, `recovery-independent-counts.txt`. Counts supplement file/functional checks. |
| Cross-machine recovery | Backup made on macOS (ARM64), recovered on a different computer, Windows 11 with WSL 2 (AMD64). Signature, archive checksum and all 71 inventory entries verified; 23 checks performed: 22 passed, 0 failed, 0 not tested, 1 administrator review item (8 violating sessions, matching the expected count); functional verification passed. Recovery and start-up 50.9 s; 54.3 s including verification. | `audit-evidence/cross-machine-recovery-*`; see the section below. One run, one direction, one dataset; timings are not a benchmark. |
| Scheduled-job command | Manual invocation with `--reason scheduled` succeeded; source outage reported 13.0 seconds. | Local backup log. Does not demonstrate automatic scheduler triggering. |
| Local retention | Real retention function exercised in disposable signed fixtures with keep-two: oldest valid scheduled removed, newest two kept; manual/damaged/partial sets preserved. | `audit-evidence/backup-retention-test.txt`. Real store/config unchanged; secondary disabled for this fixture test. |
| Secondary storage | Both sets uploaded, downloaded/compared and published; explicit fetch verified signature/checksum. | `audit-evidence/secondary-transfer.txt`, `secondary-fetch.txt`, `secondary-fetched-verify.txt`. Same-host storage. |
| Secondary write protection | Upload account's attempt to overwrite published manifest with identical bytes denied. | `audit-evidence/secondary-write-protection.txt`. Does not establish host-admin immutability or all-path protection. |

## Cross-machine recovery (2 December 2026)

Procedure: the macOS team member made a new cold backup (ID `dems-20261202T192104Z-manual`) and sent the encrypted set, the signed manifest, the public signing key, a configuration without secrets and the backup-time credentials encrypted to the recovery key. The recovery key and its passphrase were sent separately. On the Windows 11 / WSL 2 laptop the existing `restore.py verify` and `restore.py restore` ran into a new, isolated Docker project (`dems_recovery_teamcheck`, `127.0.0.1:18091`) with the backup-time values for the functional verifier. No existing deployment, volume or key was used.

| Item | Result | Source |
|---|---|---|
| Source | macOS, Docker Desktop, `linux/arm64` image platform; 251 vertices, 610 edges, 100 sessions (the older dataset of the macOS row above, not the 260/657/109 dataset) | `cross-machine-recovery-handoff.json`; reported by the sender |
| Destination | Windows 11, AMD64 CPU, WSL 2 (Ubuntu 24.04), Docker 29.1.3; the same pinned image digest, `amd64` variant | `cross-machine-recovery-environment.txt` |
| Package checks | ZIP SHA-256 matched the sender's separate file; signing key fingerprint identical in the key file, configuration, manifest and README, and confirmed by the sender through a separate channel (stated by the recovery operator) | environment file |
| Backup (sender) | 8.8 s outage; 346,992-byte archive; 71 entries; secondary copy verified | `cross-machine-recovery-sender-log.txt` |
| Recovery | Signature and checksum verified; decrypted content equal to the signed inventory (71 entries); new volume compared; server started and healthy. Recovery and start-up took 50.9 s (0.3 s content check, 5.4 s extraction and comparison, 44.1 s start); with the 3.4 s of functional verification the total was 54.3 s | `cross-machine-recovery-restore.txt`, `cross-machine-recovery-report.json` |
| Functional verification | Passed: 23 checks performed, 22 passed, 0 failed, 0 not tested, 1 administrator review item. Counts read by the verifier: 251 vertices, 610 edges, 100 sessions; 8 sessions violate the authorisation rule, which matches the expected count of 8 (a count match; individual violations were not matched by identity). Schema names, 16 of 16 index samples, logins, access rules (names, resource types and labels, not property filters) and a refused viewer write passed; 20 of 20 `pii` values decrypted; 20 of 20 safe words have the scrypt hash format (original words not verified) | restore output |
| After the test | Only the recovered server was stopped, gracefully; container, volume, network and all received files were kept | environment file |

Qualifications:
- The recovery used `restore.py`, `verify_restore.py`, `common.py`, `compose.recovery.yml`, `secondary.py`, `json/rbac.json` and `json/graph_schema.json`. These files are identical (compared by SHA-256) at `624d0ce` and at commit `2ab87d9` of the pull request branch, which the sender used.
- The HugeGraph data files written on ARM64 were read on AMD64 without error in this single run; this does not establish compatibility for other versions, platforms or larger data.
- 54.3 s includes the functional checks. Timings are single measurements on different computers and datasets, not benchmarks.
- Recovery on a different computer needs interactive entry of the recovery key passphrase; it was entered manually and is not recorded anywhere. No key, passphrase, credential file, archive or generated environment file is part of the evidence.
- The recovered instance was not promoted. As required by the tool, the users, permissions and passwords of backup time are active in it and need an administrator review before any use.

## Coverage limits and review

Different-machine recovery was tested once (macOS to Windows/WSL, one dataset). No automatic scheduler execution on Mac, secondary retention exercise, large-load benchmark, full-disk/power-loss drill, exhaustive escalation assessment or complete schema-definition comparison. Recovery checks safe-word format, not original candidate verification; earlier live-data tests covered those candidates. Database-design points in RISKS.md are source-review observations unless explicitly tested above. The new shared-device generator example was not loaded into the tested dataset.

Recovered backup-time users/permissions require administrator review before use; the recovered instance was not promoted to replace the original.
