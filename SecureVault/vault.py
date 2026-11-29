"""In-memory credential model. Never use this as unencrypted disk storage."""


class Vault:
    def __init__(self):
        self._credentials: dict[str, dict[str, str]] = {}

    def add_credential(self, service: str, username: str, password: str) -> None:
        self._validate(service, username, password)
        if service in self._credentials:
            raise ValueError(f"A credential for '{service}' already exists.")
        self._credentials[service] = {"username": username, "password": password}

    def get_credential(self, service: str) -> dict[str, str] | None:
        credential = self._credentials.get(service)
        return credential.copy() if credential is not None else None

    def list_services(self) -> list[str]:
        return sorted(self._credentials, key=str.casefold)

    def update_credential(self, service: str, username: str, password: str) -> None:
        if service not in self._credentials:
            raise KeyError(f"Unknown service: {service}")
        self._validate(service, username, password)
        self._credentials[service] = {"username": username, "password": password}

    def delete_credential(self, service: str) -> None:
        if service not in self._credentials:
            raise KeyError(f"Unknown service: {service}")
        del self._credentials[service]

    def to_dict(self) -> dict[str, dict[str, str]]:
        return {service: values.copy() for service, values in self._credentials.items()}

    @classmethod
    def from_dict(cls, data: dict) -> "Vault":
        if not isinstance(data, dict):
            raise ValueError("Invalid vault contents.")
        vault = cls()
        for service, record in data.items():
            if not isinstance(record, dict) or set(record) != {"username", "password"}:
                raise ValueError("Invalid vault record.")
            vault.add_credential(service, record["username"], record["password"])
        return vault

    @staticmethod
    def _validate(service: str, username: str, password: str) -> None:
        if not isinstance(service, str) or not service.strip():
            raise ValueError("Service name is required.")
        if not isinstance(username, str) or not username.strip():
            raise ValueError("Username is required.")
        if not isinstance(password, str) or not password:
            raise ValueError("Password is required.")
