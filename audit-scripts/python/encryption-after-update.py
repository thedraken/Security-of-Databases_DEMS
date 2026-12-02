# Audit test check.
# Tested code context: cbff237
# Evidence: audit-evidence/encryption-after-update.txt
# Command: ../COMMANDS.md#c117
# Run from the project root using the project virtual environment.
# Assertions must be enabled.
if not __debug__:
    raise SystemExit("Run without Python -O/-OO; these checks use assertions.")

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
