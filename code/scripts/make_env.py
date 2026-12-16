"""Creates .env with random secrets and passwords. Never commit that file."""
import base64
import secrets
import sys
from pathlib import Path

path = Path(__file__).resolve().parent.parent / ".env"
if path.exists():
    sys.exit(".env already exists; delete it first to create a new one")
values = {
    "POSTGRES_PASSWORD": secrets.token_hex(16),
    "SECRET_KEY": secrets.token_hex(32),
    "DATA_KEY": base64.urlsafe_b64encode(secrets.token_bytes(32)).decode(),
    "ADMIN_PASSWORD": secrets.token_urlsafe(12),
    "GUARD_PASSWORD": secrets.token_urlsafe(12),
    "RECRUITER_PASSWORD": secrets.token_urlsafe(12),
    "DEMO_MODE": "true",
    "DEMO_SEED_CONSENT": "true",
}
path.write_text("".join(f"{k}={v}\n" for k, v in values.items()))
print("Created .env. Sign-in passwords for admin, guard and recruiter are in that file.")
