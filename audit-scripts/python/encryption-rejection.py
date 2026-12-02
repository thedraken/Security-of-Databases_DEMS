# Audit test check.
# Tested code context: 69de4d4
# Evidence: audit-evidence/encryption-rejection.txt
# Command: ../COMMANDS.md#c055
# Run from the project root using the project virtual environment.
# Assertions must be enabled.
if not __debug__:
    raise SystemExit("Run without Python -O/-OO; these checks use assertions.")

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
