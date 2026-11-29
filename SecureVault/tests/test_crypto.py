import pytest
from crypto import derive_key, encrypt, decrypt


def test_derived_key_is_32_bytes():
    key = derive_key("example master password", b"salt-for-testing")
    assert isinstance(key, bytes)
    assert len(key) == 32


def test_same_password_and_salt_produce_same_key():
    salt = b"same-test-salt"
    assert derive_key("master", salt) == derive_key("master", salt)


def test_different_salts_produce_different_keys():
    assert derive_key("master", b"salt-number-one") != derive_key("master", b"salt-number-two")


def test_encrypt_decrypt_round_trip():
    key = derive_key("master", b"test-salt-123456")
    plaintext = b"Dummy credentials for testing only"
    ciphertext = encrypt(plaintext, key)
    assert ciphertext != plaintext
    assert decrypt(ciphertext, key) == plaintext


def test_encryption_uses_fresh_nonce():
    key = derive_key("master", b"test-salt-123456")
    assert encrypt(b"same message", key) != encrypt(b"same message", key)


def test_wrong_key_cannot_decrypt():
    key1 = derive_key("correct", b"test-salt-123456")
    key2 = derive_key("incorrect", b"test-salt-123456")
    with pytest.raises(Exception):
        decrypt(encrypt(b"private test data", key1), key2)


def test_tampered_ciphertext_is_rejected():
    key = derive_key("master", b"test-salt-123456")
    ciphertext = bytearray(encrypt(b"private test data", key))
    ciphertext[-1] ^= 1
    with pytest.raises(Exception):
        decrypt(bytes(ciphertext), key)


def test_empty_plaintext_round_trip():
    key = derive_key("master", b"test-salt-123456")
    assert decrypt(encrypt(b"", key), key) == b""
