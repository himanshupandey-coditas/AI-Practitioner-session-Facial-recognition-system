import base64
import hashlib
import hmac
import secrets

from cryptography.fernet import Fernet

from app import config


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.scrypt(password.encode(), salt=salt, n=2**14, r=8, p=1)
    return base64.b64encode(salt + digest).decode()


def check_password(password: str, stored: str) -> bool:
    raw = base64.b64decode(stored)
    digest = hashlib.scrypt(password.encode(), salt=raw[:16], n=2**14, r=8, p=1)
    return hmac.compare_digest(digest, raw[16:])


def encrypt(plain: bytes) -> bytes:
    return Fernet(config.DATA_KEY).encrypt(plain)


def decrypt(token: bytes) -> bytes:
    return Fernet(config.DATA_KEY).decrypt(token)


def sign(text: str) -> str:
    return hmac.new(config.SECRET_KEY.encode(), text.encode(), hashlib.sha256).hexdigest()[:16]
