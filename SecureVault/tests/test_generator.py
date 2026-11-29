import string
import pytest
from generator import generate_password


@pytest.mark.parametrize("length", [12, 16, 24, 32])
def test_requested_length(length):
    password = generate_password(length)
    assert isinstance(password, str)
    assert len(password) == length


def test_default_length():
    assert len(generate_password()) == 16


def test_only_allowed_characters():
    allowed = set(string.ascii_letters + string.digits + string.punctuation)
    assert set(generate_password(64)) <= allowed


def test_rejects_too_short_passwords():
    with pytest.raises(ValueError):
        generate_password(8)


def test_rejects_negative_length():
    with pytest.raises(ValueError):
        generate_password(-1)


def test_successive_passwords_usually_differ():
    assert len({generate_password(24) for _ in range(10)}) == 10
