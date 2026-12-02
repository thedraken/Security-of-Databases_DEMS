# Audit test check.
# Tested code context: 69de4d4
# Evidence: audit-evidence/encryption-roundtrip.txt
# Command: ../COMMANDS.md#c054
# Run from the project root using the project virtual environment.
# Assertions must be enabled.
if not __debug__:
    raise SystemExit("Run without Python -O/-OO; these checks use assertions.")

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
