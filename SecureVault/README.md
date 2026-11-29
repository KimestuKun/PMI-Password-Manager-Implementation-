# SecureVault — Python GUI Password Manager (Classroom Project)

SecureVault is a local **Tkinter GUI application** for storing fictional credentials in an **AES-256-GCM encrypted SQLite vault**. The master password is used with **Argon2id** to derive a 256-bit key. This project is an educational demonstration and **must not be used for real passwords**.

## Setup

Python 3.10+ with Tkinter installed is required. From the project folder:

```bash
python -m pip install -r requirements.txt
python main.py
```

On some Linux distributions, Tkinter must be installed using the system package manager (e.g. `sudo apt install python3-tk`).

## Features

- Create and unlock a master-password-protected vault (12+ character master password)
- Add, view, update and delete fictional credentials
- Generate strong random passwords using Python `secrets`
- Lock vault explicitly; access is cleared when the application exits
- Automatically save every modification to an encrypted SQLite database
- Detect incorrect master passwords and modified encrypted vault data
- Tests for the original API plus SQLite persistence, failed unlocking, and tampering

## How it works

1. Enter a master password to create a vault.
2. SecureVault generates a 16-byte salt and derives a 32-byte key with Argon2id.
3. The entire credentials JSON document is encrypted using AES-256-GCM with a freshly generated 12-byte nonce each time it is saved.
4. SQLite saves only the **salt** and the **nonce + authenticated ciphertext**. Service names, usernames, and passwords are not stored as plaintext rows.
5. Unlocking derives the same key and authenticates/decrypts the vault. A wrong password or modified ciphertext causes an error.

Data is saved by default to `~/.securevault_demo/securevault.db` (in your user profile, not inside this source folder). **Back up this file only as encrypted data**, and remember your master password: there is no recovery/reset mechanism. To start a fresh demo, close SecureVault and delete that database file. Passwords are not exported in plaintext.

## Tests

```bash
python -m pytest -q
```

The original `Vault`, `derive_key`, `encrypt`, `decrypt`, and `generate_password` interfaces are preserved. `Vault()` remains an in-memory object for isolated unit tests; `SecureVaultStore` manages persistence and locking.

## Threat model and limitations

Designed for an attacker who steals the closed SQLite database but lacks the master password. AES-GCM detects modification to ciphertext, while Argon2id increases the cost of offline password guessing. This demo does **not** defend against malware, a compromised OS, keyloggers, a user with an unlocked session, deletion or rollback of the vault, or a weak master password. Python cannot guarantee zeroization of immutable strings or key bytes. SQLite file metadata, size and access patterns are not hidden. There is no automatic lock timeout, recovery mechanism, audit, or external security review. Use **fake test credentials only**.

## Files

- `main.py` — Tkinter GUI
- `vault.py` — in-memory credential model
- `crypto.py` — Argon2id and AES-GCM
- `generator.py` — random password generator
- `database.py` — encrypted SQLite persistence
- `tests/` — unit and integration tests
