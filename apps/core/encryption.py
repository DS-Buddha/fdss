"""
Encryption utilities for HIPAA-compliant field-level encryption
"""

from cryptography.fernet import Fernet
from django.conf import settings
import base64
import hashlib


def get_encryption_key():
    """
    Get or generate encryption key from settings
    For production, this should come from environment variable
    """
    key = settings.ENCRYPTION_KEY
    # Ensure key is 32 bytes for Fernet
    if len(key) < 32:
        key = key + '=' * (32 - len(key))
    elif len(key) > 32:
        key = key[:32]

    # Convert to URL-safe base64
    key_bytes = key.encode('utf-8')
    hashed_key = hashlib.sha256(key_bytes).digest()
    return base64.urlsafe_b64encode(hashed_key)


def encrypt_value(value):
    """
    Encrypt a string value using Fernet symmetric encryption

    Args:
        value (str): The value to encrypt

    Returns:
        str: Base64-encoded encrypted value
    """
    if not value:
        return value

    key = get_encryption_key()
    f = Fernet(key)
    encrypted = f.encrypt(value.encode('utf-8'))
    return encrypted.decode('utf-8')


def decrypt_value(encrypted_value):
    """
    Decrypt a Fernet-encrypted value

    Args:
        encrypted_value (str): The encrypted value

    Returns:
        str: Decrypted value
    """
    if not encrypted_value:
        return encrypted_value

    try:
        key = get_encryption_key()
        f = Fernet(key)
        decrypted = f.decrypt(encrypted_value.encode('utf-8'))
        return decrypted.decode('utf-8')
    except Exception:
        # If decryption fails, return the original value
        # This handles cases where data might not be encrypted yet
        return encrypted_value


class EncryptedTextField:
    """
    Custom descriptor for encrypted text fields
    This allows transparent encryption/decryption
    """

    def __init__(self, field_name):
        self.field_name = f"_encrypted_{field_name}"

    def __get__(self, instance, owner):
        if instance is None:
            return self
        encrypted = getattr(instance, self.field_name, None)
        if encrypted:
            return decrypt_value(encrypted)
        return encrypted

    def __set__(self, instance, value):
        if value:
            encrypted = encrypt_value(value)
            setattr(instance, self.field_name, encrypted)
        else:
            setattr(instance, self.field_name, value)
