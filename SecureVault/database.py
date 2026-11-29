"""SQLite persistence: the entire vault JSON is authenticated and encrypted."""

import json
import os
import sqlite3
from pathlib import Path

from cryptography.exceptions import InvalidTag

from crypto import SALT_SIZE, decrypt, derive_key, encrypt
from vault import Vault


class VaultError(Exception):
    """Vault authentication, format, or integrity error."""


class SecureVaultStore:
    """One encrypted vault per SQLite database file.

    Plaintext credential fields are never written to SQLite. Only the salt and
    nonce-prefixed authenticated ciphertext are persisted.
    """

    def __init__(self, database_path: str | Path):
        self.path = Path(database_path).expanduser()
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._connection = sqlite3.connect(self.path)
        # DELETE journal mode avoids WAL side files; DB rows are encrypted either way.
        self._connection.execute("PRAGMA journal_mode=DELETE")
        self._connection.execute("""
            CREATE TABLE IF NOT EXISTS secure_vault (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                salt BLOB NOT NULL,
                payload BLOB NOT NULL
            )
        """)
        self._connection.commit()
        self._key: bytes | None = None
        self._vault: Vault | None = None

    @property
    def is_unlocked(self) -> bool:
        return self._vault is not None and self._key is not None

    @property
    def exists(self) -> bool:
        row = self._connection.execute("SELECT 1 FROM secure_vault WHERE id=1").fetchone()
        return row is not None

    def create(self, master_password: str) -> None:
        if self.exists:
            raise VaultError("A vault already exists in this database.")
        if not isinstance(master_password, str) or len(master_password) < 12:
            raise ValueError("Choose a master password with at least 12 characters.")
        salt = os.urandom(SALT_SIZE)
        key = derive_key(master_password, salt)
        vault = Vault()
        payload = self._serialize(vault, key)
        with self._connection:
            self._connection.execute(
                "INSERT INTO secure_vault (id, salt, payload) VALUES (1, ?, ?)",
                (salt, payload),
            )
        self._key, self._vault = key, vault

    def unlock(self, master_password: str) -> None:
        row = self._connection.execute("SELECT salt, payload FROM secure_vault WHERE id=1").fetchone()
        if row is None:
            raise VaultError("No vault exists. Create one first.")
        salt, payload = row
        try:
            key = derive_key(master_password, salt)
            plaintext = decrypt(payload, key)
            contents = json.loads(plaintext.decode("utf-8"))
            vault = Vault.from_dict(contents)
        except (InvalidTag, ValueError, TypeError, UnicodeDecodeError, json.JSONDecodeError) as exc:
            self.lock()
            raise VaultError("Incorrect master password or vault data was modified.") from exc
        self._key, self._vault = key, vault

    def lock(self) -> None:
        # Python doesn't guarantee secure erasure of immutable strings/bytes.
        self._vault = None
        self._key = None

    def list_services(self) -> list[str]:
        return self._require_unlocked().list_services()

    def get_credential(self, service: str) -> dict[str, str] | None:
        return self._require_unlocked().get_credential(service)

    def add_credential(self, service: str, username: str, password: str) -> None:
        self._mutate("add_credential", service, username, password)

    def update_credential(self, service: str, username: str, password: str) -> None:
        self._mutate("update_credential", service, username, password)

    def delete_credential(self, service: str) -> None:
        self._mutate("delete_credential", service)

    def _mutate(self, method: str, *args) -> None:
        current = self._require_unlocked()
        updated = Vault.from_dict(current.to_dict())
        getattr(updated, method)(*args)
        payload = self._serialize(updated, self._key)
        with self._connection:
            self._connection.execute("UPDATE secure_vault SET payload=? WHERE id=1", (payload,))
        self._vault = updated

    @staticmethod
    def _serialize(vault: Vault, key: bytes) -> bytes:
        data = json.dumps(vault.to_dict(), ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        return encrypt(data, key)

    def _require_unlocked(self) -> Vault:
        if not self.is_unlocked:
            raise VaultError("Vault is locked. Unlock it first.")
        return self._vault

    def close(self) -> None:
        self.lock()
        self._connection.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        self.close()
