import sqlite3
import pytest
from database import SecureVaultStore, VaultError

MASTER = "a fictional master passphrase"


def test_persists_encrypted_credentials_after_restart(tmp_path):
    db = tmp_path / "vault.db"
    with SecureVaultStore(db) as store:
        store.create(MASTER)
        store.add_credential("GitHub", "fake_user", "fake-secret-98765")
        store.lock()
        with pytest.raises(VaultError):
            store.list_services()
    file_bytes = db.read_bytes()
    assert b"fake_user" not in file_bytes
    assert b"fake-secret-98765" not in file_bytes
    with SecureVaultStore(db) as reopened:
        reopened.unlock(MASTER)
        assert reopened.get_credential("GitHub") == {"username": "fake_user", "password": "fake-secret-98765"}


def test_wrong_password_fails(tmp_path):
    with SecureVaultStore(tmp_path / "vault.db") as store:
        store.create(MASTER)
        store.lock()
        with pytest.raises(VaultError):
            store.unlock("definitely incorrect")
        assert not store.is_unlocked


def test_tampering_fails_authentication(tmp_path):
    path = tmp_path / "vault.db"
    with SecureVaultStore(path) as store:
        store.create(MASTER)
    conn = sqlite3.connect(path)
    ciphertext = bytearray(conn.execute("SELECT payload FROM secure_vault").fetchone()[0])
    ciphertext[-1] ^= 1
    conn.execute("UPDATE secure_vault SET payload = ?", (bytes(ciphertext),))
    conn.commit()
    conn.close()
    with SecureVaultStore(path) as store:
        with pytest.raises(VaultError):
            store.unlock(MASTER)


def test_modifications_are_persisted(tmp_path):
    path = tmp_path / "vault.db"
    with SecureVaultStore(path) as store:
        store.create(MASTER)
        store.add_credential("Discord", "old", "fake1")
        store.update_credential("Discord", "new", "fake2")
        store.add_credential("Example", "fake", "fake3")
        store.delete_credential("Example")
    with SecureVaultStore(path) as store:
        store.unlock(MASTER)
        assert store.list_services() == ["Discord"]
        assert store.get_credential("Discord")["password"] == "fake2"
