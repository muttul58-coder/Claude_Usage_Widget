"""API key management with secure storage using keyring."""

from typing import Optional

import keyring

from .constants import KEYRING_SERVICE, KEYRING_USERNAME


def save_api_key(api_key: str) -> None:
    """Save API key securely using the OS keyring."""
    keyring.set_password(KEYRING_SERVICE, KEYRING_USERNAME, api_key)


def load_api_key() -> Optional[str]:
    """Load API key from the OS keyring."""
    return keyring.get_password(KEYRING_SERVICE, KEYRING_USERNAME)


def delete_api_key() -> None:
    """Delete API key from the OS keyring."""
    try:
        keyring.delete_password(KEYRING_SERVICE, KEYRING_USERNAME)
    except keyring.errors.PasswordDeleteError:
        pass
