"""Encryption of user-supplied API keys before they are stored in SQLite."""
import base64
import hashlib

from cryptography.fernet import Fernet, InvalidToken

PREFIX = "enc:"


def _fernet(secret):
    digest = hashlib.sha256(secret.encode("utf-8")).digest()
    return Fernet(base64.urlsafe_b64encode(digest))


def encrypt_key(api_key, secret):
    """Return an encrypted, prefixed value. An empty key stays empty."""
    if not api_key:
        return ""
    return PREFIX + _fernet(secret).encrypt(api_key.encode("utf-8")).decode("ascii")


def decrypt_key(stored, secret):
    """Return the plain key.

    Values without the prefix were saved by older versions and are returned as they are.
    If SECRET_KEY changed, the value cannot be read and the user must enter the key again.
    """
    if not stored or not stored.startswith(PREFIX):
        return stored or ""
    try:
        return _fernet(secret).decrypt(stored[len(PREFIX):].encode("ascii")).decode("utf-8")
    except InvalidToken:
        return ""
