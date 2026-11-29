import pytest
from vault import Vault


@pytest.fixture
def vault():
    return Vault()


def test_new_vault_is_empty(vault):
    assert vault.list_services() == []


def test_add_and_retrieve_credential(vault):
    vault.add_credential("Discord", "test_user", "dummy-password")
    assert vault.get_credential("Discord") == {"username": "test_user", "password": "dummy-password"}


def test_add_multiple_credentials(vault):
    vault.add_credential("Discord", "user1", "dummy-one")
    vault.add_credential("GitHub", "user2", "dummy-two")
    assert set(vault.list_services()) == {"Discord", "GitHub"}


def test_unknown_credential_returns_none(vault):
    assert vault.get_credential("Missing") is None


def test_update_credential(vault):
    vault.add_credential("Discord", "old_user", "old-dummy")
    vault.update_credential("Discord", "new_user", "new-dummy")
    assert vault.get_credential("Discord") == {"username": "new_user", "password": "new-dummy"}


def test_delete_credential(vault):
    vault.add_credential("Discord", "user", "dummy")
    vault.delete_credential("Discord")
    assert vault.get_credential("Discord") is None
    assert vault.list_services() == []


def test_duplicate_service_is_rejected(vault):
    vault.add_credential("Discord", "user", "dummy")
    with pytest.raises(ValueError):
        vault.add_credential("Discord", "another", "another-dummy")


def test_update_unknown_service_is_rejected(vault):
    with pytest.raises(KeyError):
        vault.update_credential("Missing", "user", "dummy")


def test_delete_unknown_service_is_rejected(vault):
    with pytest.raises(KeyError):
        vault.delete_credential("Missing")


def test_vault_instances_are_independent():
    first, second = Vault(), Vault()
    first.add_credential("Discord", "user", "dummy")
    assert second.list_services() == []
