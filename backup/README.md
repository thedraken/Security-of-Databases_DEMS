# Backup and recovery

Full cold physical backup of the HugeGraph data volume and recovery into a separate Docker project.
Tested with HugeGraph 1.8.0 (standalone, RocksDB) on Linux in WSL 2 (Windows 11) and on macOS with Docker Desktop. A backup made on macOS (ARM64) was also recovered on a different computer, Windows 11 with WSL 2 (AMD64). The test record below lists the datasets and computers; details are in [TESTING.md](../TESTING.md).

**Platforms.** Windows (WSL 2) is the main environment: backup, scheduling and recovery were all run there. On macOS, manual backup and recovery were run and the backup was recovered elsewhere; a scheduler on macOS was not tested. Native Linux was not tested. Run the commands in a Linux environment (WSL 2, Linux, or macOS with the tools listed under Setup).

## Architecture

```
Backup    stop server -> tar | gzip | GPG encryption -> start server -> sign and publish the set
          -> local store (primary) -> SFTP container (secondary, verifies before publishing)
Recovery  verify signature and SHA-256 -> decrypt -> new volume -> compare all files
          -> new server on localhost -> functional checks -> administrator review
```

**Why cold physical backup?** Stopping HugeGraph allows a stable copy of all three RocksDB stores and their write-ahead logs, preserving graph data, schema, indexes, RBAC and password hashes. Native snapshots do not guarantee cross-store consistency under concurrent changes; tests also found stale authentication state after snapshot resume until restart. Logical export was evaluated through source analysis only: its authentication restore resets passwords for newly restored users. Cold backup trades service availability and storage space for simpler, faithful recovery.

- **Included:** the complete data volume; the server image digest and repository commit are recorded.
- **Keep separately:** backup-time `.env` values (especially the Fernet key for `pii`), compatible image and repository configuration, Hubble data and query history, logs and TLS certificates.

## Security

- **Encryption:** GPG public-key encryption. The backup process uses the recovery public key; decryption requires the passphrase-protected private key. Both key environments are on the same host. No unencrypted archive is written to disk.
- **Signature and integrity:** a signed manifest records the size and SHA-256 of the archive and of every file
  in it. Only trusted, pinned signing keys are accepted. A restored volume is compared file by file.
- **Isolation:** backups use no database password. Helper containers have no network and no Docker log. Keys
  and backups stay outside the repository in owner-only folders.

A set is `<base>/store/dems-<UTC time>-<manual|scheduled>/` with `data.tar.gz.gpg`, `manifest.json` and
`manifest.json.sig`. Folders ending in `.partial` are unfinished and cannot be restored.

## Policy and objectives

A daily scheduled backup, plus a manual one before significant changes. The newest **14 scheduled sets are kept
locally** and **30 on secondary storage**. Retention counts and removes only complete, signed, undamaged
scheduled sets; manual and damaged sets stay. With secondary storage enabled, untransferred local sets stay too.

| Objective (not a guarantee) | Value |
|---|---|
| Recovery point (RPO) | 24 hours |
| Planned downtime per backup | At most 60 seconds |
| Recovery time (RTO), automated part | At most 5 minutes |
| Recovery time, whole manual process with keys and review | At most 30 minutes (not measured) |

Recovery returns data to the selected backup point. The 24-hour RPO depends on successful daily backups; missed jobs increase potential data loss. No automatic alerts are implemented. **Measured** on 30 November 2026 (one Windows 11 laptop with WSL 2, synthetic data, 47 MB of database
files, 3.9 MB archive): the server was healthy again 23 s after a backup began to stop it (test requests failed
for 17 s); one recovery with checks took 49 s, another 86 s with little free memory. Larger data takes longer.

### Test record

| Test | Dataset | Backup downtime | Recovery | Checks |
|---|---|---|---|---|
| Windows 11, WSL 2, 30 November 2026 | synthetic, 47 MB of database files, 3.9 MB archive | 17 s of failed requests (healthy again after 23 s) | 49 s (86 s with little free memory) | not recorded here |
| Windows 11 laptop, WSL 2 and Docker, 2 December 2026 (latest smoke test) | synthetic data, 260 vertices, 657 edges, 109 sessions | 20.2 s | 47 s | 23 checks: 22 passed, 0 failed, 1 administrator review item (12 sessions that violate the authorisation rule) |
| macOS with a local Docker deployment, 2 December 2026 (team member's review, pull request #2) | synthetic data, 251 vertices, 610 edges, 100 sessions (older data, before the shared-device scenario) | 13.1 s | 36.8 s | 23 checks: 22 passed, 0 failed, 1 administrator review item (8 violating sessions) |
| **Cross-machine:** backup on macOS (Docker Desktop, ARM64), recovery on a Windows 11 laptop with WSL 2 (AMD64), 2 December 2026 | the macOS database of the previous row (251 vertices, 610 edges, 100 sessions), a new backup of 71 archive entries (346,992 bytes) | 8.8 s (reported by the sender) | 50.9 s for recovery and start-up; 54.3 s including the 3.4 s of verification | 23 checks: 22 passed, 0 failed, 0 not tested, 1 administrator review item (8 violating sessions, the expected count); verification passed |

These are single runs. They show that backup and recovery worked in these environments; they are not a benchmark, and the timings must not be compared with each other because the datasets, computers and Docker setups differ. The macOS figures were reported by the team member who ran that test and were not repeated by us. The first two recoveries ran on the same computer as the backup. In the cross-machine run the signature, the archive checksum and all 71 archive entries were verified on the second computer, the server image was the same pinned multi-platform image (arm64 variant on the source, amd64 variant on the recovery computer), the printed counts equal the sender's figures, and the verifier checked the logins, schema names, indexes, access rules (not property filters), 20 of 20 `pii` values and the format of 20 safe word hashes (the original words were not verified). It covers one direction (macOS to Windows/WSL) with one dataset; it does not show recovery in other combinations or with larger data. The latest WSL smoke test used throw-away test keys and had secondary storage disabled; secondary storage was tested in earlier WSL experiments and in the macOS review.

## Setup

Requirements: Linux, WSL 2 or macOS, Python 3.11+, Git, Docker with Compose (usable **without `sudo`**), `gpg`,
`gpgv`, `pinentry`, `sftp` and `ssh-keygen` (Ubuntu:
`sudo apt install gnupg gpgv pinentry-curses openssh-client`; macOS with Homebrew: `brew install python gnupg pinentry git`), and the database set up as in the main README.
Keep repository and backup folder on the Linux file system (not `/mnt/c`). Run commands from the repository.

```bash
# Python environment for the recovery checks (scripts/setup_environment.sh also creates it)
python3 -m venv .venv && .venv/bin/pip install -r scripts/requirements.txt
# Helper image (backup and recovery never pull images themselves)
docker pull alpine@sha256:f59abe656b692d901e184be3445e084786602108599d2a51d229c0f5a48c71bf
# Digest of your server image
docker image inspect "$(docker inspect dems_hugegraph-server-1 --format '{{.Image}}')" --format '{{index .RepoDigests 0}}'
# Keys and configuration; GPG asks for a passphrase for the recovery key
python3 backup/setup_keys.py --base ~/dems-backup
```

Then check `~/dems-backup/config.toml`:

- `[source] project` and `volume` must match your database; the defaults match `scripts/create_docker.sh`.
- `[images] server` must equal your image digest. The project uses the tag `latest`; only the default digest
  was tested.
- `[backup] keep_scheduled` sets the local retention.

For another configuration file, put `--config` **before** the command, or set `DEMS_BACKUP_CONFIG`:
`python3 backup/backup.py --config /path/to/config.toml run`.

### Secondary storage (SFTP)

```bash
BACKUP_BASE=$HOME/dems-backup docker compose -f backup/sftp/compose.yml up -d --build
```

Then set `enabled = true` under `[secondary]`. `BACKUP_BASE` is your base folder; port 2222 must be free; the
first build downloads an Alpine image and packages; `KEEP_SCHEDULED` (default 30) sets its retention.

The upload account uses an SSH key and can write only to `incoming/`. The server moves an upload out of its
reach, verifies signature and checksum on its own copy and publishes that copy read-only. The client downloads
it and compares. This storage is on the **same computer**: a simulation, **not** a 3-2-1 backup.

## Backup and transfer

```bash
python3 backup/backup.py run                      # manual backup; scheduled jobs add --reason scheduled
python3 backup/backup.py transfer                 # send sets not yet on secondary storage
python3 backup/backup.py recover-source           # start a server left stopped by an interrupted job
```

The tool checks keys, images, free space and server health before any downtime. A server that was already stopped stays stopped. Healthy means healthy in Docker and answering `GET /versions` on its published port; it
does not prove that data queries work. The log is `<base>/state/backup.log`.

**Failures.** After an error or a handled stop signal (Ctrl+C, `SIGTERM`), the tool attempts to restart a server that was originally running. After `SIGKILL`, power loss or WSL termination, automatic restart is not guaranteed: run `recover-source` (the next backup also attempts this first). If Docker starts the server without its network
(for example after the port was taken), run the printed `docker network connect` command, check the database,
then run `recover-source`.

| Exit code | `backup.py` | `restore.py restore` |
|---|---|---|
| 0 | Success | Recovered, functional checks passed; review still required |
| 1 | Failed; server returned to its earlier state | Failed; after failed checks **do not use** the database |
| 2 | Refused before any change | Refused before anything was created |
| 3 | Local backup complete, secondary storage failed | - |
| 4 | **Critical:** server could not be restarted | - |
| 5 | - | Recovered, but checks incomplete or not run |

## Scheduling

Scheduled jobs need no passphrase or input.

**Windows with WSL** (timers inside WSL do not run while WSL is stopped). In PowerShell, adjust distribution,
path and time:

```powershell
$a = New-ScheduledTaskAction -Execute "wsl.exe" -Argument "-d Ubuntu --cd /home/NAME/Security-of-Databases_DEMS --exec /usr/bin/python3 backup/backup.py run --reason scheduled"
$t = New-ScheduledTaskTrigger -Daily -At 12:00
$s = New-ScheduledTaskSettingsSet -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries
Register-ScheduledTask -TaskName "DEMS backup" -Action $a -Trigger $t -Settings $s
```

- Run now: `Start-ScheduledTask -TaskName "DEMS backup"`. Result:
  `Get-ScheduledTaskInfo -TaskName "DEMS backup"` (`LastTaskResult` is the exit code; 267009 running, 267014
  ended). Remove: `Unregister-ScheduledTask -TaskName "DEMS backup" -Confirm:$false`.
- The task runs only while you are signed in. Ending it interrupts the backup; in a test with WSL running, the
  server was started again.
- A task starts WSL if needed but can fail if Docker or the database are not ready. If WSL stops during a job,
  use `recover-source`.

**Linux:** adjust `WorkingDirectory` and time in `backup/systemd/` (add `--config` to both commands if needed),
copy both files to `~/.config/systemd/user/`, and run
`systemctl --user daemon-reload && systemctl --user enable --now dems-backup.timer`. Without a login session,
user timers need `loginctl enable-linger`.

## Recovery

Needed: the recovery key and passphrase, trusted signing key and fingerprints, repository and locally available server/helper images matching the configured digests. For functional verification, supply the `.env` values valid at backup time, including the original passwords and Fernet key.

```bash
python3 backup/restore.py fetch <backup-id>       # only from secondary storage; then use <base>/fetched/<backup-id>
python3 backup/restore.py verify ~/dems-backup/store/<backup-id>
.venv/bin/python backup/restore.py restore ~/dems-backup/store/<backup-id> --name test1 --secrets /path/to/saved.env
# repeat the checks on the running recovery
.venv/bin/python backup/verify_restore.py --port 18090 --secrets /path/to/saved.env
```

`verify` checks the signed manifest and encrypted archive checksum; it does not decrypt the archive. `restore` also validates decrypted contents, creates project `dems_recovery_<name>` with a new volume and starts it on
`127.0.0.1:18090` (`--port` changes this). Existing containers and volumes are never written to. The server gets
a new token secret; the passwords stored in the backup stay valid. Reports are in `<base>/state/reports/`.

### Verification and administrator review

The result states **physical recovery** (files identical, server started), **functional verification**
(`passed`, `incomplete`, `failed`, or `not run` without `--secrets`) and **administrator review** (always
required). The checks cover logins; schema **names only**; data counts (not compared with the source); a sample
per index with data; users, groups, permissions and targets (not property filters); a refused viewer write;
`pii` decryption; and the **format only** of safe word hashes. Decide on every `REVIEW` entry.

**Review before any use:** old passwords, accounts and permissions are back. Compare them with what is intended
today, remove revoked accounts, change passwords and rotate leaked secrets. Keep the server on localhost until
then. Replacing the project database is a separate, manual decision.

Recovery resources are not deleted automatically. To remove a recovery, run both commands, then remove its generated environment file. Replace placeholders before executing:

```bash
docker compose -p dems_recovery_<name> --env-file <base>/state/recovery/dems_recovery_<name>.env -f backup/compose.recovery.yml down -v
docker volume rm dems_recovery_<name>_server-data   # DELETES the recovered database; "down -v" keeps it
```

## Keys

`<base>` holds `operator/` (the **private signing key** without passphrase, valid 2 years; the recovery public key; SSH key),
`admin/` (passphrase-protected recovery private key), `trust/` (`signers.gpg`, the **public signature verification key**) and `sftp/`. Both
roles are on one computer: **logical, not physical** separation. Only the public verification key is shared with a recovery computer. The private signing key is not needed for recovery and must not be handed over. Keep protected, independent copies of the exported recovery key, its passphrase (stored separately), `trust/signers.gpg`, the fingerprints in `config.toml`, backup-time secrets and the revocation certificate in `admin/gnupg/openpgp-revocs.d/`:

```bash
gpg --homedir ~/dems-backup/admin/gnupg --armor --output /media/offline/recovery-private.asc --export-secret-keys
```

**Recovery on another computer** (done once, from macOS to Windows with WSL 2). Never take keys or fingerprints from a backup set or the storage server. A public signing key may arrive with the package, but compare its fingerprint with the one the sender gave you through a **separate** channel. Send the private recovery key and its passphrase separately from the package and from each other, and do not keep them in a synchronised or Git folder.

```bash
install -d -m 700 ~/recovery-keys ~/dems-backup ~/dems-backup/trust
export GPG_TTY="$(tty)"                            # the passphrase prompt needs an interactive terminal
gpg --homedir ~/recovery-keys --import recovery-private.asc
cp backup/config.example.toml ~/dems-backup/config.toml     # or the configuration sent with the package
docker pull <server image with the digest in config.toml>   # restore never pulls images itself
docker pull alpine@sha256:f59abe656b692d901e184be3445e084786602108599d2a51d229c0f5a48c71bf
# backup-time `.env` values: decrypt the file sent encrypted to the recovery key, owner-only, outside Git
gpg --homedir ~/recovery-keys --output saved.env --decrypt backup-time.env.gpg
```

Put `signers.gpg` into `~/dems-backup/trust/`, fill in `recipient`, `signing` and `trusted_signers` from your trusted records, and set the matching image digests. In the one test the server image was a multi-platform digest and Docker chose the variant of the recovery computer. Copy the encrypted backup set (its folder name must be the backup ID), run `verify` and then `restore` with `--keys ~/recovery-keys`, in a new base folder and with a new `--name`, so that no existing database, key or recovery is touched.

- **Recovery key or passphrase lost:** existing backups cannot be recovered without another usable copy of the key and passphrase. Create new keys and back up.
- **Recovery key leaked:** treat old archives as exposed; create a new key and backup, then review retention and securely dispose of obsolete copies as appropriate.
- **Signing key expiry:** sets signed by an expired key are refused. Extend the key in time, export its public part again to
  both `signers.gpg` files (`trust/`, `sftp/`) and restart the storage container. Expiry handling and key extension have not been tested in practice.
- **Signing key leaked:** replace it in `trusted_signers` and both `signers.gpg` files, restart the storage
  container and back up. Sets signed by the old key are then refused.

## Limitations

- One standalone server; downtime and size grow with the data. Do not back up during schema or account changes.
- Only a recovery proves that an archive can be decrypted.
- One recovery key, no off-site or immutable copy. Whoever controls the backup computer can sign false backups.
- Secondary storage runs on the same computer. It simulates a second location and does not protect against the loss of that computer (prototype limitation).
- Key management is manual: no automated key rotation or expiry reminder is implemented (from code reading). The signing key is valid for 2 years, and sets signed by an expired key are refused until the key is extended (see Keys; not tested). The recovery key and its passphrase must be kept by you.
- Application secrets are not part of the backup: keep the `.env` values valid at backup time (including the Fernet key for `pii`), the TLS certificate and Hubble data separately, and keep them matching the backup.
- Tests observed the HugeGraph image briefly exposing the administrator password and/or token secret in startup `sed` arguments. Restrict host and Docker access; this upstream exposure remains unresolved.
- The upload account has no quota and can upload again an old genuine set that retention removed.
- Stored corruption is detected during verification, retrieval or scheduled-set retention; no continuous integrity monitoring is provided.
- Damaged sets, `.partial` folders and untransferred sets use disk space.
- A second interruption during `restore` can leave the recovery server running (`docker ps`).
- A data volume with a native snapshot folder is refused.
- Not tested: systemd timer, cold WSL start by a task, a scheduler on macOS, power loss, full disk, recovery from Windows to macOS or on native Linux, large
  data, the live project database. Recovery on a different computer was tested once, with one dataset (see the test record).

**For production:** separate and off-site storage with immutable copies (3-2-1), offline or vault-held
recovery keys with a second recipient, a protected signing key, monitoring and alerts, regular recovery drills,
and TLS for any remote access.
