# Audit test check.
# Tested code context: 69de4d4
# Evidence: audit-evidence/hashing-helper.txt
# Command: ../COMMANDS.md#c057
# Run from the project root using the project virtual environment.
# Compatibility adjustment: Use pii._verify_secret in the updated helper; the initial helper used pii.verify_secret.
# Assertions must be enabled.
if not __debug__:
    raise SystemExit("Run without Python -O/-OO; these checks use assertions.")

import sys
sys.path.insert(0, "scripts")
import pii

secret = "audit-test-secret"
first = pii.hash_secret(secret)
second = pii.hash_secret(secret)

assert pii._verify_secret(secret, first), "FAIL: correct secret rejected"
print("PASS: correct secret accepted")

assert not pii._verify_secret("incorrect-secret", first), "FAIL: wrong secret accepted"
print("PASS: incorrect secret rejected")

assert first != second, "FAIL: repeated hashing produced identical values"
assert pii._verify_secret(secret, second), "FAIL: second hash invalid"
print("PASS: same secret produces different salted hashes; both verify")
