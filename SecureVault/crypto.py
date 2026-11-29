# Authenticated encryption and password-based key derivation for SecureVault.

import os

# hash_secret_raw is performing password key derivation
from argon2.low_level import Type, hash_secret_raw
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

SALT_SIZE = 16
NONCE_SIZE = 12
KEY_SIZE = 32

# Argon2id settings: 64 MiB, three iterations, one lane.
ARGON2_TIME_COST = 3
ARGON2_MEMORY_COST = 65536
ARGON2_PARALLELISM = 1


def derive_key(master_password: str, salt: bytes) -> bytes:

    # Derive a 256-bit key using Argon2id; never persist the master password.
    if not isinstance(master_password, str) or not master_password:
        raise ValueError("A nonempty master password is required.")
    
    if not isinstance(salt, bytes) or len(salt) < 8:
        raise ValueError("Salt must contain at least eight bytes.")
    
    return hash_secret_raw(
        secret=master_password.encode("utf-8"),
        salt=salt,
        time_cost=ARGON2_TIME_COST,
        memory_cost=ARGON2_MEMORY_COST,
        parallelism=ARGON2_PARALLELISM,
        hash_len=KEY_SIZE,
        type=Type.ID,
    )


def encrypt(plaintext: bytes, key: bytes) -> bytes:
    """Return random 96-bit nonce followed by AES-GCM ciphertext + 128-bit tag."""
    if not isinstance(plaintext, bytes):
        raise TypeError("Plaintext must be bytes.")
    if not isinstance(key, bytes) or len(key) != KEY_SIZE:
        raise ValueError("An AES-256 key must contain 32 bytes.")
    nonce = os.urandom(NONCE_SIZE)
    return nonce + AESGCM(key).encrypt(nonce, plaintext, None)


def decrypt(ciphertext: bytes, key: bytes) -> bytes:
    """Verify authentication before returning decrypted bytes."""
    if not isinstance(ciphertext, bytes) or len(ciphertext) < NONCE_SIZE + 16:
        raise ValueError("Invalid encrypted payload.")
    if not isinstance(key, bytes) or len(key) != KEY_SIZE:
        raise ValueError("An AES-256 key must contain 32 bytes.")
    return AESGCM(key).decrypt(ciphertext[:NONCE_SIZE], ciphertext[NONCE_SIZE:], None)
