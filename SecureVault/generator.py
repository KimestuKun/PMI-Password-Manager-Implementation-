"""Cryptographically secure password generation."""

import secrets
import string

ALPHABET = string.ascii_letters + string.digits + string.punctuation


def generate_password(length: int = 16) -> str:
    if not isinstance(length, int) or isinstance(length, bool):
        raise TypeError("Password length must be an integer.")
    if length < 12:
        raise ValueError("Password length must be at least 12 characters.")
    if length > 1024:
        raise ValueError("Password length cannot exceed 1024 characters.")
    return "".join(secrets.choice(ALPHABET) for _ in range(length))
