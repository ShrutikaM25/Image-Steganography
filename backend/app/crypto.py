from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2
import base64
import os

def derive_key(password: str, salt: bytes = None) -> tuple[bytes, bytes]:
    """Derive encryption key from password using PBKDF2"""
    if salt is None:
        salt = os.urandom(16)

    kdf = PBKDF2(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=100000,
    )
    key = base64.urlsafe_b64encode(kdf.derive(password.encode()))
    return key, salt

def encrypt_message(message: str, password: str) -> tuple[str, str]:
    """
    Encrypt message with password
    Returns: (encrypted_message, salt) - both base64 encoded
    """
    key, salt = derive_key(password)
    f = Fernet(key)
    encrypted = f.encrypt(message.encode())
    return base64.b64encode(encrypted).decode(), base64.b64encode(salt).decode()

def decrypt_message(encrypted_message: str, password: str, salt: str) -> str:
    """
    Decrypt message with password and salt
    """
    salt = base64.b64decode(salt)
    key, _ = derive_key(password, salt)
    f = Fernet(key)
    decrypted = f.decrypt(base64.b64decode(encrypted_message))
    return decrypted.decode()
