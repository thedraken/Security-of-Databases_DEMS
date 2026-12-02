# Audit test commands

Commands used for the 30 November–2 December security audit of commits 69de4d4 and cbff237. This is a command record, not an instruction to replay the entire file.

The code context is shown for each command. Saved evidence and TESTING.md establish the observed results. The command record includes diagnostic and earlier failed attempts alongside the final checks.

Probe IDs, backup IDs, ports, log windows and paths describe that local run. Create fresh disposable fixtures and update references before repeating mutation tests. Temporary probe passwords have been replaced with placeholders. Browser procedures are described in MANUAL_CHECKS.md. Passwords entered at prompts are not reproduced here.

Initial attempts which returned errors are retained where relevant. Do not interpret the presence of a command as a passing result. The early log scans did not include every compressed archive; later archive-aware searches corrected that scope.

## C001

Tested code context: `69de4d4`

```bash
mkdir -p audit-results
python -m pytest scripts/tests/ -v --tb=short --junitxml=audit-results/rbac-initial.xml
```

## C002

Tested code context: `69de4d4`

Historical output: `commit.txt`, `rbac-initial.txt`

```bash
mkdir -p audit-results
git rev-parse HEAD > audit-results/commit.txt
python -m pytest scripts/tests/ -v --tb=short \
  --junitxml=audit-results/rbac-initial.xml \
  2>&1 | tee audit-results/rbac-initial.txt
```

## C003

Tested code context: `69de4d4`

Historical output: `contributor-schema-create.txt`

```bash
curl -sS -i --user contributor_test \
  -X POST \
  http://localhost:8080/graphspaces/DEFAULT/graphs/hugegraph/schema/propertykeys \
  -H 'Content-Type: application/json' \
  -d '{"name":"audit_schema_probe_20261130","data_type":"TEXT","cardinality":"SINGLE"}' \
  | tee audit-results/contributor-schema-create.txt
```

## C004

Tested code context: `69de4d4`

Historical output: `project-admin-schema-create.txt`

```bash
curl -sS -i --user project_admin_test \
  -X POST \
  http://localhost:8080/graphspaces/DEFAULT/graphs/hugegraph/schema/propertykeys \
  -H 'Content-Type: application/json' \
  -d '{"name":"audit_schema_probe_20261130","data_type":"TEXT","cardinality":"SINGLE"}' \
  | tee audit-results/project-admin-schema-create.txt
```

## C005

Tested code context: `69de4d4`

Historical output: `project-admin-schema-verify.txt`

```bash
curl -sS -i --user project_admin_test \
  http://localhost:8080/graphspaces/DEFAULT/graphs/hugegraph/schema/propertykeys/audit_schema_probe_20261130 \
  | tee audit-results/project-admin-schema-verify.txt
```

## C006

Tested code context: `69de4d4`

Historical output: `project-admin-schema-cleanup.txt`

```bash
curl -sS -i --user project_admin_test \
  -X DELETE \
  http://localhost:8080/graphspaces/DEFAULT/graphs/hugegraph/schema/propertykeys/audit_schema_probe_20261130 \
  | tee audit-results/project-admin-schema-cleanup.txt
```

## C007

Tested code context: `69de4d4`

Historical output: `schema-cleanup-verify.txt`

```bash
curl -sS -i --user project_admin_test \
  http://localhost:8080/graphspaces/DEFAULT/graphs/hugegraph/schema/propertykeys/audit_schema_probe_20261130 \
  | tee audit-results/schema-cleanup-verify.txt
```

## C008

Tested code context: `69de4d4`

Historical output: `project-admin-list-users.txt`

```bash
curl -sS -i --user project_admin_test \
  http://localhost:8080/graphspaces/DEFAULT/auth/users \
  | tee audit-results/project-admin-list-users.txt
```

## C009

Tested code context: `69de4d4`

Historical output: `project-admin-read-admin.txt`

```bash
curl -sS -i --user project_admin_test \
  http://localhost:8080/graphspaces/DEFAULT/auth/users/admin \
  | tee audit-results/project-admin-read-admin.txt
```

## C010

Tested code context: `69de4d4`

Historical output: `project-admin-create-user.txt`

```bash
curl -sS -i --user project_admin_test \
  -X POST \
  http://localhost:8080/graphspaces/DEFAULT/auth/users \
  -H 'Content-Type: application/json' \
  -d '{"user_name":"audit_auth_probe_20261130","user_password":"<TEMPORARY-PROBE-PASSWORD>"}' \
  | tee audit-results/project-admin-create-user.txt
```

## C011

Tested code context: `69de4d4`

Historical output: `auth-probe-cleanup.txt`

```bash
curl -sS -i --user admin \
  -X DELETE \
  'http://localhost:8080/graphspaces/DEFAULT/auth/users/-27%3Aaudit_auth_probe_20261130' \
  | tee audit-results/auth-probe-cleanup.txt
```

## C012

Tested code context: `69de4d4`

Historical output: `contributor-create-user.txt`

```bash
curl -sS -i --user contributor_test \
  -X POST \
  http://localhost:8080/graphspaces/DEFAULT/auth/users \
  -H 'Content-Type: application/json' \
  -d '{"user_name":"audit_contributor_probe_20261130","user_password":"<TEMPORARY-PROBE-PASSWORD>"}' \
  | tee audit-results/contributor-create-user.txt
```

## C013

Tested code context: `69de4d4`

Historical output: `contributor-probe-cleanup.txt`

```bash
curl -sS -i --user admin \
  -X DELETE \
  'http://localhost:8080/graphspaces/DEFAULT/auth/users/-27%3Aaudit_contributor_probe_20261130' \
  | tee audit-results/contributor-probe-cleanup.txt
```

## C014

Tested code context: `69de4d4`

Historical output: `server-version.json`

```bash
curl -sS http://localhost:8080/versions \
  | tee audit-results/server-version.json
```

## C015

Tested code context: `69de4d4`

Historical output: `unauthenticated-read.txt`

```bash
curl -sS -i \
  'http://localhost:8080/graphspaces/DEFAULT/graphs/hugegraph/graph/vertices?limit=1' \
  | tee audit-results/unauthenticated-read.txt
```

## C016

Tested code context: `69de4d4`

Historical output: `incorrect-password-read.txt`

```bash
curl -sS -i --user viewer_test \
  'http://localhost:8080/graphspaces/DEFAULT/graphs/hugegraph/graph/vertices?limit=1' \
  | tee audit-results/incorrect-password-read.txt
```

## C017

Tested code context: `69de4d4`

Historical output: `viewer-authenticated-read.txt`

```bash
curl -sS -i --user viewer_test \
  'http://localhost:8080/graphspaces/DEFAULT/graphs/hugegraph/graph/vertices?limit=1' \
  | tee audit-results/viewer-authenticated-read.txt
```

## C018

Tested code context: `69de4d4`

Historical output: `https-interface.txt`

```bash
curl -sS -I https://localhost:8443 \
  | tee audit-results/https-interface.txt
```

## C019

Tested code context: `69de4d4`

Historical output: `http-interface-redirect.txt`

```bash
curl -sS -I http://localhost:8088 \
  | tee audit-results/http-interface-redirect.txt
```

## C020

Tested code context: `69de4d4`

Historical output: `service-exposure.txt`

```bash
docker compose -p dems_hugegraph \
  -f hugegraph/docker/docker-compose.yml ps \
  | tee audit-results/service-exposure.txt
```

## C021

Tested code context: `69de4d4`

Historical output: `escalation-probe-create.txt`

```bash
curl -sS -i --user contributor_test \
  -X POST \
  http://localhost:8080/graphspaces/DEFAULT/auth/users \
  -H 'Content-Type: application/json' \
  -d '{"user_name":"audit_escalation_probe_20261130","user_password":"<TEMPORARY-PROBE-PASSWORD>"}' \
  | tee audit-results/escalation-probe-create.txt
```

## C022

Tested code context: `69de4d4`

Historical output: `escalation-schema-before.txt`

```bash
curl -sS -i --user audit_escalation_probe_20261130 \
  -X POST \
  http://localhost:8080/graphspaces/DEFAULT/graphs/hugegraph/schema/propertykeys \
  -H 'Content-Type: application/json' \
  -d '{"name":"audit_escalation_schema_20261130","data_type":"TEXT","cardinality":"SINGLE"}' \
  | tee audit-results/escalation-schema-before.txt
```

## C023

Tested code context: `69de4d4`

Historical output: `escalation-schema-before-retry.txt`

```bash
curl -sS -i \
  --user 'audit_escalation_probe_20261130:<TEMPORARY-PROBE-PASSWORD>' \
  -X POST \
  http://localhost:8080/graphspaces/DEFAULT/graphs/hugegraph/schema/propertykeys \
  -H 'Content-Type: application/json' \
  -d '{"name":"audit_escalation_schema_20261130","data_type":"TEXT","cardinality":"SINGLE"}' \
  | tee audit-results/escalation-schema-before-retry.txt
```

## C024

Tested code context: `69de4d4`

Historical output: `contributor-escalation-membership.txt`

```bash
curl -sS -i --user contributor_test \
  -X POST \
  http://localhost:8080/graphspaces/DEFAULT/auth/belongs \
  -H 'Content-Type: application/json' \
  -d '{"user":"-27:audit_escalation_probe_20261130","group":"-33:project_admin"}' \
  | tee audit-results/contributor-escalation-membership.txt
```

## C025

Tested code context: `69de4d4`

Historical output: `project-admin-escalation-membership.txt`

```bash
curl -sS -i --user project_admin_test \
  -X POST \
  http://localhost:8080/graphspaces/DEFAULT/auth/belongs \
  -H 'Content-Type: application/json' \
  -d '{"user":"-27:audit_escalation_probe_20261130","group":"-33:project_admin"}' \
  | tee audit-results/project-admin-escalation-membership.txt
```

## C026

Tested code context: `69de4d4`

Historical output: `escalation-schema-after.txt`

```bash
curl -sS -i \
  --user 'audit_escalation_probe_20261130:<TEMPORARY-PROBE-PASSWORD>' \
  -X POST \
  http://localhost:8080/graphspaces/DEFAULT/graphs/hugegraph/schema/propertykeys \
  -H 'Content-Type: application/json' \
  -d '{"name":"audit_escalation_schema_20261130","data_type":"TEXT","cardinality":"SINGLE"}' \
  | tee audit-results/escalation-schema-after.txt
```

## C027

Tested code context: `69de4d4`

Historical output: `escalation-probe-cleanup.txt`

```bash
curl -sS -i --user admin \
  -X DELETE \
  'http://localhost:8080/graphspaces/DEFAULT/auth/users/-27%3Aaudit_escalation_probe_20261130' \
  | tee audit-results/escalation-probe-cleanup.txt
```

## C028

Tested code context: `69de4d4`

Historical output: `integrity-device-create.txt`

```bash
curl -sS -i --user contributor_test \
  -X POST \
  http://localhost:8080/graphspaces/DEFAULT/graphs/hugegraph/graph/vertices \
  -H 'Content-Type: application/json' \
  -d '{"label":"device","properties":{"name":"audit_integrity_probe_20261130","asset_id":"AUDIT-20261130","status":"active","type":"laptop"}}' \
  | tee audit-results/integrity-device-create.txt
```

## C029

Tested code context: `69de4d4`

Historical output: `viewer-update-device.txt`

```bash
curl -sS -i --user viewer_test \
  -X PUT \
  'http://localhost:8080/graphspaces/DEFAULT/graphs/hugegraph/graph/vertices/1192048537278349312?action=append' \
  -H 'Content-Type: application/json' \
  -d '{"properties":{"status":"audit_changed"}}' \
  | tee audit-results/viewer-update-device.txt
```

## C030

Tested code context: `69de4d4`

Historical output: `viewer-update-state-check.txt`

```bash
curl -sS -i --user viewer_test \
  http://localhost:8080/graphspaces/DEFAULT/graphs/hugegraph/graph/vertices/1192048537278349312 \
  | tee audit-results/viewer-update-state-check.txt
```

## C031

Tested code context: `69de4d4`

Historical output: `contributor-update-device.txt`

```bash
curl -sS -i --user contributor_test \
  -X PUT \
  'http://localhost:8080/graphspaces/DEFAULT/graphs/hugegraph/graph/vertices/1192048537278349312?action=append' \
  -H 'Content-Type: application/json' \
  -d '{"properties":{"status":"audit_changed"}}' \
  | tee audit-results/contributor-update-device.txt
```

## C032

Tested code context: `69de4d4`

Historical output: `integrity-device-cleanup.txt`

```bash
curl -sS -i --user contributor_test \
  -X DELETE \
  http://localhost:8080/graphspaces/DEFAULT/graphs/hugegraph/graph/vertices/1192048537278349312 \
  | tee audit-results/integrity-device-cleanup.txt
```

## C033

Tested code context: `69de4d4`

Historical output: `gremlin-device-create.txt`

```bash
curl -sS -i --user contributor_test \
  -X POST \
  http://localhost:8080/graphspaces/DEFAULT/graphs/hugegraph/graph/vertices \
  -H 'Content-Type: application/json' \
  -d '{"label":"device","properties":{"name":"audit_gremlin_probe_20261130","asset_id":"AUDIT-GREMLIN-20261130","status":"active","type":"laptop"}}' \
  | tee audit-results/gremlin-device-create.txt
```

## C034

Tested code context: `69de4d4`

Historical output: `viewer-gremlin-update.txt`

```bash
curl -sS -i --user viewer_test \
  -X POST http://localhost:8080/gremlin \
  -H 'Content-Type: application/json' \
  -d '{"gremlin":"g.V(1192049695644450816L).property(\"status\",\"audit_changed\").iterate()","aliases":{"graph":"DEFAULT-hugegraph","g":"__g_DEFAULT-hugegraph"}}' \
  | tee audit-results/viewer-gremlin-update.txt
```

## C035

Tested code context: `69de4d4`

Historical output: `viewer-gremlin-state-check.txt`

```bash
curl -sS -i --user viewer_test \
  http://localhost:8080/graphspaces/DEFAULT/graphs/hugegraph/graph/vertices/1192049695644450816 \
  | tee audit-results/viewer-gremlin-state-check.txt
```

## C036

Tested code context: `69de4d4`

Historical output: `contributor-gremlin-update.txt`

```bash
curl -sS -i --user contributor_test \
  -X POST http://localhost:8080/gremlin \
  -H 'Content-Type: application/json' \
  -d '{"gremlin":"g.V(1192049695644450816L).property(\"status\",\"audit_changed\").iterate()","aliases":{"graph":"DEFAULT-hugegraph","g":"__g_DEFAULT-hugegraph"}}' \
  | tee audit-results/contributor-gremlin-update.txt
```

## C037

Tested code context: `69de4d4`

Historical output: `contributor-gremlin-state-check.txt`

```bash
curl -sS -i --user viewer_test \
  http://localhost:8080/graphspaces/DEFAULT/graphs/hugegraph/graph/vertices/1192049695644450816 \
  | tee audit-results/contributor-gremlin-state-check.txt
```

## C038

Tested code context: `69de4d4`

Historical output: `gremlin-device-cleanup.txt`

```bash
curl -sS -i --user contributor_test \
  -X DELETE \
  http://localhost:8080/graphspaces/DEFAULT/graphs/hugegraph/graph/vertices/1192049695644450816 \
  | tee audit-results/gremlin-device-cleanup.txt
```

## C039

Tested code context: `69de4d4`

Historical output: `grant-probe-group-create.txt`

```bash
curl -sS -i --user admin \
  -X POST http://localhost:8080/auth/groups \
  -H 'Content-Type: application/json' \
  -d '{"group_name":"audit_grant_probe_20261130","group_description":"Temporary empty group for permission-boundary testing"}' \
  | tee audit-results/grant-probe-group-create.txt
```

## C040

Tested code context: `69de4d4`

Historical output: `grant-target-ids.txt`

```bash
curl -sS --user admin \
  http://localhost:8080/graphspaces/DEFAULT/auth/targets \
  | python -c 'import json,sys; d=json.load(sys.stdin); print(json.dumps([{"name":t["target_name"],"id":t["id"]} for t in d.get("targets",[])], indent=2))' \
  | tee audit-results/grant-target-ids.txt
```

## C041

Tested code context: `69de4d4`

Historical output: `contributor-direct-grant.txt`

```bash
curl -sS -i --user contributor_test \
  -X POST http://localhost:8080/graphspaces/DEFAULT/auth/accesses \
  -H 'Content-Type: application/json' \
  -d '{"group":"-33:audit_grant_probe_20261130","target":"-43:graph_schema","access_permission":"WRITE"}' \
  | tee audit-results/contributor-direct-grant.txt
```

## C042

Tested code context: `69de4d4`

Historical output: `project-admin-direct-grant.txt`

```bash
curl -sS -i --user project_admin_test \
  -X POST http://localhost:8080/graphspaces/DEFAULT/auth/accesses \
  -H 'Content-Type: application/json' \
  -d '{"group":"-33:audit_grant_probe_20261130","target":"-43:graph_schema","access_permission":"WRITE"}' \
  | tee audit-results/project-admin-direct-grant.txt
```

## C043

Tested code context: `69de4d4`

Historical output: `direct-grant-state-check.txt`

```bash
curl -sS --user admin \
  'http://localhost:8080/graphspaces/DEFAULT/auth/accesses?limit=1000' \
  | python -c 'import json,sys; d=json.load(sys.stdin); assert "accesses" in d, d; print(json.dumps([a for a in d["accesses"] if str(a.get("group")) == "-33:audit_grant_probe_20261130"], indent=2))' \
  | tee audit-results/direct-grant-state-check.txt
```

## C044

Tested code context: `69de4d4`

Historical output: `admin-direct-grant-control.txt`

```bash
curl -sS -i --user admin \
  -X POST http://localhost:8080/graphspaces/DEFAULT/auth/accesses \
  -H 'Content-Type: application/json' \
  -d '{"group":"-33:audit_grant_probe_20261130","target":"-43:graph_schema","access_permission":"WRITE"}' \
  | tee audit-results/admin-direct-grant-control.txt
```

## C045

Tested code context: `69de4d4`

Historical output: `direct-grant-cleanup.txt`

```bash
curl -sS -i --user admin \
  -X DELETE \
  'http://localhost:8080/graphspaces/DEFAULT/auth/accesses/S-33%3Aaudit_grant_probe_20261130%3E-54%3E-54%3E12%3ES-43%3Agraph_schema' \
  | tee audit-results/direct-grant-cleanup.txt
```

## C046

Tested code context: `69de4d4`

Historical output: `grant-probe-group-cleanup.txt`

```bash
curl -sS -i --user admin \
  -X DELETE \
  'http://localhost:8080/auth/groups/-33%3Aaudit_grant_probe_20261130' \
  | tee audit-results/grant-probe-group-cleanup.txt
```

## C047

Tested code context: `69de4d4`

Historical output: `reset-probe-create.txt`

```bash
curl -sS -i --user admin \
  -X POST http://localhost:8080/graphspaces/DEFAULT/auth/users \
  -H 'Content-Type: application/json' \
  -d '{"user_name":"audit_reset_probe_20261130","user_password":"<TEMPORARY-PROBE-PASSWORD>"}' \
  | tee audit-results/reset-probe-create.txt
```

## C048

Tested code context: `69de4d4`

Historical output: `reset-probe-auth-before.txt`

```bash
curl -sS -i \
  --user 'audit_reset_probe_20261130:<TEMPORARY-PROBE-PASSWORD>' \
  'http://localhost:8080/graphspaces/DEFAULT/graphs/hugegraph/graph/vertices?limit=1' \
  | tee audit-results/reset-probe-auth-before.txt
```

## C049

Tested code context: `69de4d4`

Historical output: `contributor-reset-other-user.txt`

```bash
curl -sS -i --user contributor_test \
  -X PUT \
  'http://localhost:8080/graphspaces/DEFAULT/auth/users/-27%3Aaudit_reset_probe_20261130' \
  -H 'Content-Type: application/json' \
  -d '{"user_password":"<TEMPORARY-PROBE-PASSWORD>"}' \
  | tee audit-results/contributor-reset-other-user.txt
```

## C050

Tested code context: `69de4d4`

Historical output: `project-admin-reset-other-user.txt`

```bash
curl -sS -i --user project_admin_test \
  -X PUT \
  'http://localhost:8080/graphspaces/DEFAULT/auth/users/-27%3Aaudit_reset_probe_20261130' \
  -H 'Content-Type: application/json' \
  -d '{"user_password":"<TEMPORARY-PROBE-PASSWORD>"}' \
  | tee audit-results/project-admin-reset-other-user.txt
```

## C051

Tested code context: `69de4d4`

Historical output: `reset-original-password-after.txt`

```bash
curl -sS -i \
  --user 'audit_reset_probe_20261130:<TEMPORARY-PROBE-PASSWORD>' \
  'http://localhost:8080/graphspaces/DEFAULT/graphs/hugegraph/graph/vertices?limit=1' \
  | tee audit-results/reset-original-password-after.txt
```

## C052

Tested code context: `69de4d4`

Historical output: `reset-proposed-password-after.txt`

```bash
curl -sS -i \
  --user 'audit_reset_probe_20261130:<TEMPORARY-PROBE-PASSWORD>' \
  'http://localhost:8080/graphspaces/DEFAULT/graphs/hugegraph/graph/vertices?limit=1' \
  | tee audit-results/reset-proposed-password-after.txt
```

## C053

Tested code context: `69de4d4`

Historical output: `reset-probe-cleanup.txt`

```bash
curl -sS -i --user admin \
  -X DELETE \
  'http://localhost:8080/graphspaces/DEFAULT/auth/users/-27%3Aaudit_reset_probe_20261130' \
  | tee audit-results/reset-probe-cleanup.txt
```

## C054

Tested code context: `69de4d4`

Historical output: `encryption-roundtrip.txt`

Python check: [python/encryption-roundtrip.py](python/encryption-roundtrip.py)

```bash
python - <<'PY' | tee audit-results/encryption-roundtrip.txt
import sys
sys.path.insert(0, "scripts")
import pii

original = "audit-test-value"
encrypted = pii.encrypt(original)
recovered = pii.decrypt(encrypted)

assert encrypted != original, "FAIL: plaintext returned"
assert recovered == original, "FAIL: decryption mismatch"
print("PASS: encrypted output differs from plaintext")
print("PASS: correct key recovers the original value")
PY
```

## C055

Tested code context: `69de4d4`

Historical output: `encryption-rejection.txt`

Python check: [python/encryption-rejection.py](python/encryption-rejection.py)

```bash
python - <<'PY' | tee audit-results/encryption-rejection.txt
import os
import sys
import base64
from cryptography.fernet import Fernet

sys.path.insert(0, "scripts")
import pii

token = pii.encrypt("audit-test-value")
original_key = os.environ[pii.KEY_NAME]

def expect_rejection(label, value):
    try:
        pii.decrypt(value)
    except RuntimeError as error:
        if "wrong key or tampered data" not in str(error):
            raise
        print(f"PASS: {label} rejected")
    else:
        raise AssertionError(f"FAIL: {label} accepted")

try:
    os.environ[pii.KEY_NAME] = Fernet.generate_key().decode()
    expect_rejection("wrong key", token)
finally:
    os.environ[pii.KEY_NAME] = original_key

raw = bytearray(base64.urlsafe_b64decode(token))
raw[len(raw) // 2] ^= 1
tampered = base64.urlsafe_b64encode(raw).decode()
expect_rejection("tampered ciphertext", tampered)

assert pii.decrypt(token) == "audit-test-value"
print("PASS: original ciphertext still decrypts")
PY
```

## C056

Tested code context: `69de4d4`

Historical output: `encryption-stored-data.txt`

Python check: [python/encryption-stored-data.py](python/encryption-stored-data.py)

```bash
python - <<'PY' | tee audit-results/encryption-stored-data.txt
import sys
sys.path.insert(0, "scripts")
import common
import pii

people = common.request(
    common.GRAPH_URL, "GET",
    "/graph/vertices?label=person&limit=1000"
)["vertices"]

checked = 0
for person in people:
    token = person.get("properties", {}).get("pii")
    if not token:
        continue
    plaintext = pii.decrypt(token)
    assert token != plaintext, "FAIL: stored value equals plaintext"
    checked += 1

assert checked > 0, "FAIL: no encrypted sample values found"
print(f"PASS: {checked} stored PII values retrieved and decrypted")
print("No plaintext values or encryption keys printed")
PY
```

## C057

Tested code context: `69de4d4`

Historical output: `hashing-helper.txt`

Python check: [python/hashing-helper.py](python/hashing-helper.py)

```bash
python - <<'PY' | tee audit-results/hashing-helper.txt
import sys
sys.path.insert(0, "scripts")
import pii

secret = "audit-test-secret"
first = pii.hash_secret(secret)
second = pii.hash_secret(secret)

assert pii.verify_secret(secret, first), "FAIL: correct secret rejected"
print("PASS: correct secret accepted")

assert not pii.verify_secret("incorrect-secret", first), "FAIL: wrong secret accepted"
print("PASS: incorrect secret rejected")

assert first != second, "FAIL: repeated hashing produced identical values"
assert pii.verify_secret(secret, second), "FAIL: second hash invalid"
print("PASS: same secret produces different salted hashes; both verify")
PY
```

## C058

Tested code context: `69de4d4`

Historical output: `hashing-stored-data.txt`

Python check: [python/hashing-stored-data.py](python/hashing-stored-data.py)

```bash
python - <<'PY' | tee audit-results/hashing-stored-data.txt
import json
import sys
from pathlib import Path

sys.path.insert(0, "scripts")
import common
import pii

files = list(Path("data").glob("expected_safe*words.json"))
assert len(files) == 1, "Expected exactly one safe-word test-data file"
expected = json.loads(files[0].read_text())

people = common.request(
    common.GRAPH_URL, "GET",
    "/graph/vertices?label=person&limit=1000"
)["vertices"]

checked = 0
for person in people:
    props = person["properties"]
    name = props.get("name")
    if name not in expected:
        continue
    secret = expected[name]
    stored = props.get("safe_word")
    assert stored, "FAIL: expected stored hash missing"
    assert pii.verify_secret(secret, stored), "FAIL: correct secret rejected"
    assert not pii.verify_secret(secret + "-audit-wrong", stored), \
        "FAIL: incorrect secret accepted"
    checked += 1

assert checked == len(expected) > 0, "FAIL: sample coverage incomplete"
print(f"PASS: all {checked} stored sample hashes accept correct secrets")
print(f"PASS: all {checked} reject incorrect secrets")
print("No secrets or hashes printed")
PY
```

## C059

Tested code context: `69de4d4`

Historical output: `log-file-inventory.txt`

```bash
find logs -maxdepth 2 -type f -name '*.log*' -exec ls -lh {} \; \
  | tee audit-results/log-file-inventory.txt
```

## C060

Tested code context: `69de4d4`

Historical output: `tracked-sensitive-files.txt`

```bash
git ls-files -- .env data logs \
  hugegraph/docker/conf/caddy/certs \
  | tee audit-results/tracked-sensitive-files.txt
```

## C061

Tested code context: `69de4d4`

Historical output: `data-field-inventory.txt`

Python check: [python/data-field-inventory.py](python/data-field-inventory.py)

```bash
python - <<'PY' | tee audit-results/data-field-inventory.txt
import json
from pathlib import Path

schema = json.loads(Path("json/graph_schema.json").read_text())
for vertex in schema["vertices"]:
    print(f'{vertex["name"]}: {", ".join(vertex["properties"])}')
PY
```

## C062

Tested code context: `69de4d4`

Historical output: `encryption-coverage.txt`

```bash
{
  echo "=== Mac storage encryption ==="
  fdesetup status

  echo "=== Local secret-file permissions ==="
  ls -l .env hugegraph/docker/conf/caddy/certs/localhost-key.pem

  echo "=== Configured connection addresses ==="
  grep '^BASE_URL=' .env
  cat hugegraph/docker/conf/caddy/Caddyfile
} 2>&1 | tee audit-results/encryption-coverage.txt
```

## C063

Tested code context: `69de4d4`

Historical output: `log-sample.txt`

```bash
{
  echo "=== Directory permissions ==="
  ls -ld logs logs/2026-11

  echo "=== Recent audit entries ==="
  tail -n 12 logs/audit-hugegraph-server.log

  echo "=== Recent slow-query entries ==="
  tail -n 6 logs/slow_query.log
} 2>&1 | tee audit-results/log-sample.txt
```

## C064

Tested code context: `69de4d4`

Historical output: `log-denied-and-authentication.txt`

```bash
{
  echo "=== Denied authorisation events ==="
  grep -Ei 'denied|forbidden|not allowed' \
    logs/audit-hugegraph-server.log | tail -n 12

  echo "=== Authentication failure indicators ==="
  find logs -maxdepth 2 -type f -name '*.log*' \
    -exec grep -Ein \
    'authentication failed|incorrect username|incorrect password|missing authentication|unauthorized|login failed' \
    {} + | tail -n 12
} 2>&1 | tee audit-results/log-denied-and-authentication.txt
```

## C065

Tested code context: `69de4d4`

Historical output: `log-authentication-fresh-check.txt`

Python check: [python/log-authentication-fresh-check.py](python/log-authentication-fresh-check.py)

```bash
python - <<'PY' | tee audit-results/log-authentication-fresh-check.txt
from pathlib import Path
from datetime import datetime, timezone
import time
import requests
from dotenv import dotenv_values

base = dotenv_values(".env")["BASE_URL"].rstrip("/")
url = base + "/graphspaces/DEFAULT/graphs/hugegraph/graph/vertices?limit=1"

def logs():
    return {
        p: p.read_bytes()
        for p in Path("logs").rglob("*")
        if p.is_file() and ".log" in p.name
    }

before = logs()
print("Started UTC:", datetime.now(timezone.utc).isoformat())

for label, auth in [
    ("Missing credentials", None),
    ("Incorrect password", ("viewer_test", "Deliberately-Wrong-Audit-Password"))
]:
    response = requests.get(url, auth=auth, timeout=30)
    print(f"{label}: HTTP {response.status_code}")

time.sleep(3)

terms = ("authentic", "unauthor", "incorrect", "login", "credential")
for path, current in logs().items():
    previous = before.get(path, b"")
    added = current[len(previous):] if current.startswith(previous) else current
    lines = added.decode(errors="replace").splitlines()
    matches = sum(any(term in line.lower() for term in terms) for line in lines)
    print(f"{path}: {len(lines)} new lines; {matches} authentication indicators")

print("No credentials or raw log contents printed")
PY
```

## C066

Tested code context: `69de4d4`

Historical output: `log-modification-correlation.txt`

```bash
grep -nE '1192048537278349312|1192049695644450816' \
  logs/audit-hugegraph-server.log \
  | tee audit-results/log-modification-correlation.txt
```

## C067

Tested code context: `69de4d4`

Historical output: `log-modification-correlation-all.txt`

```bash
find logs -type f -name '*audit*' \
  -exec grep -nHE \
  '1192048537278349312|1192049695644450816' {} + \
  | tee audit-results/log-modification-correlation-all.txt
```

## C068

Tested code context: `69de4d4`

Historical output: `logging-probe-start.txt`

```bash
{
  date -u '+Test started: %Y-%m-%d %H:%M:%S UTC'
  wc -l logs/audit-hugegraph-server.log logs/slow_query.log
} | tee audit-results/logging-probe-start.txt
```

## C069

Tested code context: `69de4d4`

Historical output: `logging-device-create.txt`

```bash
curl -sS -i --user contributor_test \
  -X POST \
  http://localhost:8080/graphspaces/DEFAULT/graphs/hugegraph/graph/vertices \
  -H 'Content-Type: application/json' \
  -d '{"label":"device","properties":{"name":"audit_logging_probe_20261201","asset_id":"AUDIT-LOG-20261201","status":"active","type":"laptop"}}' \
  | tee audit-results/logging-device-create.txt
```

## C070

Tested code context: `69de4d4`

Historical output: `logging-viewer-update.txt`

```bash
curl -sS -i --user viewer_test \
  -X PUT \
  'http://localhost:8080/graphspaces/DEFAULT/graphs/hugegraph/graph/vertices/1192572051773194240?action=append' \
  -H 'Content-Type: application/json' \
  -d '{"properties":{"status":"viewer_changed"}}' \
  | tee audit-results/logging-viewer-update.txt
```

## C071

Tested code context: `69de4d4`

Historical output: `logging-viewer-state.txt`

```bash
curl -sS -i --user viewer_test \
  http://localhost:8080/graphspaces/DEFAULT/graphs/hugegraph/graph/vertices/1192572051773194240 \
  | tee audit-results/logging-viewer-state.txt
```

## C072

Tested code context: `69de4d4`

Historical output: `logging-probe-events-initial.txt`

```bash
grep -nE '1192572051773194240|audit_logging_probe_20261201' \
  logs/audit-hugegraph-server.log logs/slow_query.log \
  | tee audit-results/logging-probe-events-initial.txt
```

## C073

Tested code context: `69de4d4`

Historical output: `logging-contributor-update.txt`

```bash
curl -sS -i --user contributor_test \
  -X PUT \
  'http://localhost:8080/graphspaces/DEFAULT/graphs/hugegraph/graph/vertices/1192572051773194240?action=append' \
  -H 'Content-Type: application/json' \
  -d '{"properties":{"status":"contributor_changed"}}' \
  | tee audit-results/logging-contributor-update.txt
```

## C074

Tested code context: `69de4d4`

Historical output: `logging-contributor-state.txt`

```bash
curl -sS -i --user viewer_test \
  http://localhost:8080/graphspaces/DEFAULT/graphs/hugegraph/graph/vertices/1192572051773194240 \
  | tee audit-results/logging-contributor-state.txt
```

## C075

Tested code context: `69de4d4`

Historical output: `logging-probe-events-final.txt`

```bash
grep -nE '1192572051773194240|audit_logging_probe_20261201' \
  logs/audit-hugegraph-server.log logs/slow_query.log \
  | tee audit-results/logging-probe-events-final.txt
```

## C076

Tested code context: `69de4d4`

Historical output: `logging-device-cleanup.txt`

```bash
curl -sS -i --user contributor_test \
  -X DELETE \
  http://localhost:8080/graphspaces/DEFAULT/graphs/hugegraph/graph/vertices/1192572051773194240 \
  | tee audit-results/logging-device-cleanup.txt
```

## C077

Tested code context: `69de4d4`

Historical output: `logging-probe-complete.txt`

```bash
grep -n '1192572051773194240' \
  logs/audit-hugegraph-server.log \
  | tee audit-results/logging-probe-complete.txt
```

## C078

Tested code context: `69de4d4`

Historical output: `authentication-console-window.txt`

```bash
docker compose -p dems_hugegraph \
  -f hugegraph/docker/docker-compose.yml \
  logs --no-color --since '2026-12-01T20:36:50Z' \
  --until '2026-12-01T20:37:10Z' server \
  2>&1 | tee audit-results/authentication-console-window.txt
```

## C079

Tested code context: `69de4d4`

Historical output: `log-administrative-coverage.txt`

Python check: [python/log-administrative-coverage.py](python/log-administrative-coverage.py)

```bash
python - <<'PY' | tee audit-results/log-administrative-coverage.txt
from pathlib import Path
import gzip
import re

checks = {
    "Account creation / reset / deletion": [
        "audit_auth_probe_20261130",
        "audit_contributor_probe_20261130",
        "audit_escalation_probe_20261130",
        "audit_reset_probe_20261130",
    ],
    "Group membership / permission grants": [
        "audit_escalation_probe_20261130",
        "audit_grant_probe_20261130",
    ],
    "Schema changes": [
        "audit_schema_probe_20261130",
        "audit_escalation_schema_20261130",
    ],
}

files = sorted(p for p in Path("logs").rglob("*")
               if p.is_file() and ".log" in p.name)

for category, markers in checks.items():
    print(f"\n=== {category} ===")
    found = 0
    for path in files:
        opener = gzip.open if path.suffix == ".gz" else open
        with opener(path, "rt", errors="replace") as stream:
            for number, line in enumerate(stream, 1):
                if not any(marker in line for marker in markers):
                    continue
                line = re.sub(
                    r'("(?:user_password|password)"\s*:\s*")[^"]*',
                    r'\1[REDACTED]', line
                )
                print(f"{path}:{number}: {line.rstrip()}")
                found += 1
    print(f"Matching lines: {found}")
PY
```

## C080

Tested code context: `69de4d4`

Historical output: `logging-user-create.txt`

```bash
curl -sS -i --user admin \
  -X POST http://localhost:8080/graphspaces/DEFAULT/auth/users \
  -H 'Content-Type: application/json' \
  -d '{"user_name":"audit_logging_user_20261201","user_password":"<TEMPORARY-PROBE-PASSWORD>"}' \
  | tee audit-results/logging-user-create.txt
```

## C081

Tested code context: `69de4d4`

Historical output: `logging-user-delete.txt`

```bash
curl -sS -i --user admin \
  -X DELETE \
  'http://localhost:8080/graphspaces/DEFAULT/auth/users/-27%3Aaudit_logging_user_20261201' \
  | tee audit-results/logging-user-delete.txt
```

## C082

Tested code context: `69de4d4`

Historical output: `logging-user-events.txt`

```bash
grep -n 'audit_logging_user_20261201' \
  logs/audit-hugegraph-server.log \
  | tee audit-results/logging-user-events.txt
```

## C083

Tested code context: `69de4d4`

Historical output: `log-continuity-check.txt`

```bash
{
  date -u
  ls -liT logs
  wc -l logs/audit-hugegraph-server.log
  docker compose -p dems_hugegraph \
    -f hugegraph/docker/docker-compose.yml ps
} 2>&1 | tee audit-results/log-continuity-check.txt
```

## C084

Tested code context: `69de4d4`

Historical output: `log-files-recursive.txt`

```bash
find logs -type f -name '*.log*' -exec ls -lhT {} \; \
  | tee audit-results/log-files-recursive.txt
```

## C085

Tested code context: `69de4d4`

Historical output: `log-archive-inventory.txt`

```bash
find logs/2026-11 logs/2026-12 -type f -exec ls -lhT {} + \
  | tee audit-results/log-archive-inventory.txt
```

## C086

Tested code context: `69de4d4`

Historical output: `logging-user-events-with-archives.txt`

Python check: [python/logging-user-events-with-archives.py](python/logging-user-events-with-archives.py)

```bash
python - <<'PY' | tee audit-results/logging-user-events-with-archives.txt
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
PY
```

## C087

Tested code context: `69de4d4`

Historical output: `user-management-audit-context.txt`

```bash
cat logs/audit-hugegraph-server.log \
  | tee audit-results/user-management-audit-context.txt
```

## C088

Tested code context: `69de4d4`

Historical output: `authentication-log-search-complete.txt`

Python check: [python/authentication-log-search-complete.py](python/authentication-log-search-complete.py)

```bash
python - <<'PY' | tee audit-results/authentication-log-search-complete.txt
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
PY
```

## C089

Tested code context: `69de4d4`

Historical output: `hubble-origin-after-fix.txt`

```bash
curl -sS -D - -o /dev/null \
  -H 'Origin: https://localhost:8443' \
  https://localhost:8443/assets/main--91qBUKY.js \
  | tee audit-results/hubble-origin-after-fix.txt
```

## C090

Tested code context: `69de4d4`

Historical output: `browser-login-console.txt`

```bash
docker compose -p dems_hugegraph \
  -f hugegraph/docker/docker-compose.yml \
  logs --no-color --timestamps --since 10m hubble server \
  2>&1 | tee audit-results/browser-login-console.txt
```

## C091

Tested code context: `69de4d4`

Historical output: `browser-login-log-locations.txt`

```bash
{
  echo "=== Recent database audit entries ==="
  tail -n 35 logs/audit-hugegraph-server.log

  echo "=== Hubble log-file locations ==="
  docker compose -p dems_hugegraph \
    -f hugegraph/docker/docker-compose.yml \
    exec -T hubble sh -c \
    'find /hubble -type f \( -name "*.log" -o -name "*.log.*" -o -name "*.gz" \)'
} 2>&1 | tee audit-results/browser-login-log-locations.txt
```

## C092

Tested code context: `69de4d4`

Historical output: `hubble-browser-login-window.txt`

```bash
docker compose -p dems_hugegraph \
  -f hugegraph/docker/docker-compose.yml \
  exec -T hubble sh -c \
  "grep -E '2026-12-02T05:59:|2026-12-02T06:00:|2026-12-02 05:59:|2026-12-02 06:00:' /hubble/logs/hugegraph-hubble.log" \
  | tee audit-results/hubble-browser-login-window.txt
```

## C093

Tested code context: `69de4d4`

Historical output: `log-access-permissions.txt`

```bash
{
  echo "=== Parent directories and ACLs ==="
  ls -lde "$HOME" "$HOME/Downloads" "$HOME/Downloads/DB" \
    "$PWD" "$PWD/logs"

  echo "=== Current log permissions and ACLs ==="
  ls -le logs/audit-hugegraph-server.log logs/slow_query.log
} 2>&1 | tee audit-results/log-access-permissions.txt
```

## C094

Tested code context: `69de4d4`

Historical output: `log-rotation-retention-config.txt`

```bash
docker compose -p dems_hugegraph \
  -f hugegraph/docker/docker-compose.yml \
  exec -T server sh -c \
  'grep -nE "Rolling|fileName|filePattern|Policies|Triggering|Rollover|Delete|IfLastModified|IfAccumulated|age=|max=|append=" /hugegraph-server/conf/log4j2.xml' \
  | tee audit-results/log-rotation-retention-config.txt
```

## C095

Tested code context: `69de4d4`

Historical output: `audit-log-retention-detail.txt`

```bash
docker compose -p dems_hugegraph \
  -f hugegraph/docker/docker-compose.yml \
  exec -T server sh -c \
  'sed -n "56,78p" /hugegraph-server/conf/log4j2.xml' \
  | tee audit-results/audit-log-retention-detail.txt
```

## C096

Tested code context: `cbff237`

Historical output: `backup-prerequisites.txt`

```bash
{
  python --version
  for tool in gpg gpgv gpgconf pinentry sftp ssh-keygen; do
    command -v "$tool" || echo "MISSING: $tool"
  done
} 2>&1 | tee audit-results/backup-prerequisites.txt
```

## C097

Tested code context: `cbff237`

Historical output: `backup-tools-and-image.txt`

```bash
{
  echo "=== Backup tools ==="
  gpg --version | head -n 2
  command -v gpgv gpgconf pinentry

  echo "=== Running server image ==="
  docker inspect dems_hugegraph-server-1 --format '{{.Image}}'
  docker image inspect \
    "$(docker inspect dems_hugegraph-server-1 --format '{{.Image}}')" \
    --format '{{json .RepoDigests}}'
} 2>&1 | tee audit-results/backup-tools-and-image.txt
```

## C098

Tested code context: `cbff237`

Historical output: `recovery-source-baseline.json`

Python check: [python/recovery-source-baseline.py](python/recovery-source-baseline.py)

```bash
python - <<'PY' | tee audit-results/recovery-source-baseline.json
import json
import sys
from datetime import datetime, timezone

import requests

sys.path.insert(0, "scripts")
import common

response = requests.post(
    f"{common.BASE_URL.rstrip('/')}/gremlin",
    auth=(common.USERNAME, common.ADMIN_PASSWORD),
    json={
        "gremlin": "g.V().count().next()",
        "aliases": {"graph": "DEFAULT-hugegraph", "g": "__g_DEFAULT-hugegraph"},
    },
    timeout=30,
)
response.raise_for_status()
vertices = response.json()["result"]["data"]

response = requests.post(
    f"{common.BASE_URL.rstrip('/')}/gremlin",
    auth=(common.USERNAME, common.ADMIN_PASSWORD),
    json={
        "gremlin": "g.E().count().next()",
        "aliases": {"graph": "DEFAULT-hugegraph", "g": "__g_DEFAULT-hugegraph"},
    },
    timeout=30,
)
response.raise_for_status()
edges = response.json()["result"]["data"]

print(json.dumps({
    "recorded_utc": datetime.now(timezone.utc).isoformat(),
    "vertices": vertices,
    "edges": edges,
}, indent=2))
PY
```

## C099

Tested code context: `cbff237`

```bash
python backup/backup.py run
```

## C100

Tested code context: `cbff237`

Historical output: `backup-genuine-verify.txt`

```bash
python backup/restore.py verify \
  "$HOME/dems-backup/store/dems-20261202T012820Z-manual" \
  2>&1 | tee audit-results/backup-genuine-verify.txt
```

## C101

Tested code context: `cbff237`

```bash
python - <<'PY'
from pathlib import Path
import shutil

source = Path.home() / "dems-backup/store/dems-20261202T012820Z-manual"
copy = Path.home() / "dems-backup/state/tamper-test/dems-20261202T012820Z-manual"

assert not copy.exists(), "Test copy already exists; stop and inspect."
copy.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
shutil.copytree(source, copy)

archive = copy / "data.tar.gz.gpg"
with archive.open("r+b") as stream:
    position = archive.stat().st_size // 2
    stream.seek(position)
    original = stream.read(1)
    assert original, "Archive is empty."
    stream.seek(position)
    stream.write(bytes([original[0] ^ 1]))

print("Changed one byte in the test copy; genuine backup untouched.")
PY
```

## C102

Tested code context: `cbff237`

Historical output: `backup-tampered-verify.txt`

```bash
python backup/restore.py verify \
  "$HOME/dems-backup/state/tamper-test/dems-20261202T012820Z-manual" \
  2>&1 | tee audit-results/backup-tampered-verify.txt
```

## C103

Tested code context: `cbff237`

Historical output: `recovery-restore.txt`

```bash
python backup/restore.py restore \
  "$HOME/dems-backup/store/dems-20261202T012820Z-manual" \
  --name nen_audit \
  --secrets "$PWD/.env" \
  2>&1 | tee audit-results/recovery-restore.txt
```

## C104

Tested code context: `cbff237`

Historical output: `recovery-restore.txt`

```bash
python backup/restore.py restore \
  "$HOME/dems-backup/store/dems-20261202T012820Z-manual" \
  --name nen-audit \
  --secrets "$PWD/.env" \
  2>&1 | tee audit-results/recovery-restore.txt
```

## C105

Tested code context: `cbff237`

Historical output: `recovery-independent-counts.txt`

Python check: [python/recovery-independent-counts.py](python/recovery-independent-counts.py)

```bash
python - <<'PY' | tee audit-results/recovery-independent-counts.txt
import json
import sys
from pathlib import Path
import requests

sys.path.insert(0, "scripts")
import common

baseline = json.loads(
    Path("audit-results/recovery-source-baseline.json").read_text()
)
expected = {
    "vertices": baseline["vertices"],
    "edges": baseline["edges"],
}

for label, url in (
    ("Original", "http://127.0.0.1:8080"),
    ("Recovered", "http://127.0.0.1:18090"),
):
    actual = {}
    for kind, query in (
        ("vertices", "g.V().count().next()"),
        ("edges", "g.E().count().next()"),
    ):
        response = requests.post(
            f"{url}/gremlin",
            auth=(common.USERNAME, common.ADMIN_PASSWORD),
            json={
                "gremlin": query,
                "aliases": {
                    "graph": "DEFAULT-hugegraph",
                    "g": "__g_DEFAULT-hugegraph",
                },
            },
            timeout=30,
        )
        response.raise_for_status()
        actual[kind] = response.json()["result"]["data"]

    assert actual == expected, f"FAIL: {label}: {actual} != {expected}"
    print(f"PASS: {label} matches baseline: {actual}")

print("PASS: original and recovered databases both answer authenticated queries")
PY
```

## C106

Tested code context: `cbff237`

```bash
python - <<'PY'
from pathlib import Path
import shutil

source = Path.home() / "dems-backup/store/dems-20261202T012820Z-manual"
target = Path.home() / "dems-backup/state/manifest-test" / source.name

assert not target.exists(), "Test copy already exists; stop and inspect."
target.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
shutil.copytree(source, target)

with (target / "manifest.json").open("ab") as stream:
    stream.write(b"\n ")

print("Changed the copied manifest; genuine backup untouched.")
PY
```

## C107

Tested code context: `cbff237`

Historical output: `backup-manifest-tampered.txt`

```bash
python backup/restore.py verify \
  "$HOME/dems-backup/state/manifest-test/dems-20261202T012820Z-manual" \
  2>&1 | tee audit-results/backup-manifest-tampered.txt
```

## C108

Tested code context: `cbff237`

Historical output: `backup-missing-key.txt`

Python check: [python/backup-missing-key.py](python/backup-missing-key.py)

```bash
python - <<'PY' | tee audit-results/backup-missing-key.txt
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
PY
```

## C109

Tested code context: `cbff237`

```bash
python backup/backup.py run --reason scheduled
```

## C110

Tested code context: `cbff237`

Historical output: `backup-retention-test.txt`

Python check: [python/backup-retention-test.py](python/backup-retention-test.py)

```bash
python - <<'PY' 2>&1 | tee audit-results/backup-retention-test.txt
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
PY
```

## C111

Tested code context: `cbff237`

Historical output: `secondary-storage-status.txt`

```bash
BACKUP_BASE="$HOME/dems-backup" \
  docker compose -f backup/sftp/compose.yml ps \
  | tee audit-results/secondary-storage-status.txt
```

## C112

Tested code context: `cbff237`

```bash
python - <<'PY'
from pathlib import Path
import tomllib

path = Path.home() / "dems-backup/config.toml"
text = path.read_text()
config = tomllib.loads(text)
assert config["secondary"]["enabled"] is False, "Already enabled; stop and inspect."
before, section = text.split("[secondary]", 1)
assert section.count("enabled = false") == 1, "Unexpected configuration."
path.write_text(before + "[secondary]" + section.replace(
    "enabled = false", "enabled = true", 1
))
print("Secondary storage enabled; other settings unchanged.")
PY
```

## C113

Tested code context: `cbff237`

Historical output: `secondary-transfer.txt`

```bash
python backup/backup.py transfer \
  2>&1 | tee audit-results/secondary-transfer.txt
```

## C114

Tested code context: `cbff237`

Historical output: `secondary-fetch.txt`

```bash
python backup/restore.py fetch dems-20261202T012820Z-manual \
  2>&1 | tee audit-results/secondary-fetch.txt
```

## C115

Tested code context: `cbff237`

Historical output: `secondary-fetched-verify.txt`

```bash
python backup/restore.py verify \
  "$HOME/dems-backup/fetched/dems-20261202T012820Z-manual" \
  2>&1 | tee audit-results/secondary-fetched-verify.txt
```

## C116

Tested code context: `cbff237`

Historical output: `secondary-write-protection.txt`

Python check: [python/secondary-write-protection.py](python/secondary-write-protection.py)

```bash
python - <<'PY' 2>&1 | tee audit-results/secondary-write-protection.txt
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
PY
```

## C117

Tested code context: `cbff237`

Historical output: `encryption-after-update.txt`

Python check: [python/encryption-after-update.py](python/encryption-after-update.py)

```bash
python - <<'PY' | tee audit-results/encryption-after-update.txt
import os
import sys
from cryptography.fernet import Fernet

sys.path.insert(0, "scripts")
import pii

value = "audit-after-update"
token = pii.encrypt(value)
assert token != value
assert pii.decrypt(token) == value
print("PASS: encryption roundtrip")

key = os.environ[pii.KEY_NAME]
try:
    os.environ[pii.KEY_NAME] = Fernet.generate_key().decode()
    try:
        pii.decrypt(token)
    except RuntimeError:
        print("PASS: wrong key rejected")
    else:
        raise AssertionError("Wrong key accepted")
finally:
    os.environ[pii.KEY_NAME] = key

first = pii.hash_secret(value)
second = pii.hash_secret(value)
assert first != second
assert pii._verify_secret(value, first)
assert pii._verify_secret(value, second)
assert not pii._verify_secret("incorrect-value", first)
print("PASS: salted hashes verify correct values and reject incorrect values")
print("No keys, hashes or plaintext database values printed")
PY
```

## C118

Tested code context: `cbff237`

Historical output: `violation-query-comparison.txt`

Python check: [python/violation-query-comparison.py](python/violation-query-comparison.py)

```bash
python - <<'PY' | tee audit-results/violation-query-comparison.txt
import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import requests

sys.path.insert(0, "scripts")
import common

expected = json.loads(Path("data/expected_violations.json").read_text())
assert expected, "Expected-violation file is empty"

query = """
g.V().hasLabel('person').out('has_account').as('a').
  in('session_created_by').as('s').
  out('session_used_service').as('svc').
  not(select('a').out('has_role').
      out('grants_permission').out('applies_to').where(eq('svc'))).
  project('username','service','opened').
    by(select('a').values('username')).
    by(select('svc').values('name')).
    by(select('s').values('date_opened').map{it.get().getTime()})
"""

response = requests.post(
    f"{common.BASE_URL.rstrip('/')}/gremlin",
    auth=(common.USERNAME, common.ADMIN_PASSWORD),
    json={
        "gremlin": query,
        "aliases": {"graph": "DEFAULT-hugegraph", "g": "__g_DEFAULT-hugegraph"},
    },
    timeout=30,
)
response.raise_for_status()
body = response.json()
assert body["status"]["code"] == 200, "Gremlin query failed"
found = body["result"]["data"]

def expected_key(row):
    moment = datetime.strptime(
        row["date_opened"], "%Y-%m-%d %H:%M:%S"
    ).replace(tzinfo=timezone.utc)
    return row["username"], row["service"], int(moment.timestamp() * 1000)

wanted = Counter(expected_key(row) for row in expected)
actual = Counter(
    (row["username"], row["service"], int(row["opened"]))
    for row in found
)

missing = sum((wanted - actual).values())
extra = sum((actual - wanted).values())
print(f"Expected cases: {sum(wanted.values())}")
print(f"Detected cases: {sum(actual.values())}")
print(f"Missing cases: {missing}")
print(f"Unexpected cases: {extra}")
assert missing == extra == 0, "FAIL: detected cases differ from expected cases"
print("PASS: detected cases exactly match the planted violations")
print("No individual records or credentials printed")
PY
```

## C119

Tested code context: `cbff237`

Historical output: `evidence-inventory.txt`

```bash
{
  echo "=== Git state ==="
  git status --short
  git rev-parse HEAD

  echo "=== Saved audit evidence ==="
  find audit-results -maxdepth 2 -type f | sort

  echo "=== Recovery reports ==="
  find "$HOME/dems-backup/state/reports" -maxdepth 1 -type f | sort
} 2>&1 | tee audit-results/evidence-inventory.txt
```

## C120

Tested code context: `69de4d4`

```bash
ls -l .env
git check-ignore -v .env data/ logs/ \
  hugegraph/docker/conf/caddy/certs/localhost-key.pem
```

## C121

Tested code context: `69de4d4`

```bash
curl -sS -i \
  https://localhost:8443/assets/main-D8Vjpc6E.css \
  | head -n 25
```

## C122

Tested code context: `69de4d4`

```bash
curl -sS https://localhost:8443/ \
  | grep -Eo '(src|href)="[^"]+\.(js|css)[^"]*"'
```

## C123

Tested code context: `69de4d4`

```bash
curl -sS -I https://localhost:8443/assets/main--91qBUKY.js
curl -sS -I https://localhost:8443/assets/main-D8VjpCdE.css
```

## C124

Tested code context: `69de4d4`

```bash
curl -sS -D - -o /dev/null \
  -H 'Origin: https://localhost:8443' \
  https://localhost:8443/assets/main--91qBUKY.js
```

## C125

Tested code context: `69de4d4`

```bash
curl -sS -D - -o /dev/null \
  https://localhost:8443/assets/main--91qBUKY.js
```

## C126

Tested code context: `69de4d4`

```bash
{
  echo "=== Hubble configuration ==="
  cat hugegraph/docker/conf/hubble/standalone.properties

  echo "=== Caddy configuration ==="
  cat hugegraph/docker/conf/caddy/Caddyfile
}
```

## C127

Tested code context: `69de4d4`

```groovy
g.V().hasLabel('person').limit(1).count() // AUDIT_HISTORY_20261201
```
