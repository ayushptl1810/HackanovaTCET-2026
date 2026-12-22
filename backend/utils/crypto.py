"""
Cryptographic helpers for phone number hashing and PIN management.

- Phone numbers: HMAC-SHA256 for deterministic lookup (never stored raw).
- PINs: bcrypt with cost factor 12.
"""

import hashlib
import hmac
import logging

import bcrypt

from core.config import settings

logger = logging.getLogger(__name__)

# Must be set in production (enforced in core.config).
_HMAC_SECRET = settings.phone_hmac_secret.encode()


# ---------------------------------------------------------------------------
# Phone HMAC (deterministic lookup key)
# ---------------------------------------------------------------------------

def phone_to_hmac(phone: str) -> str:
    """Return a hex HMAC-SHA256 digest of the phone number."""
    # Last 10 digits, so web "98765 43210" and Twilio "+919876543210" are one person.
    normalised = "".join(c for c in phone if c.isdigit())[-10:]
    return hmac.new(_HMAC_SECRET, normalised.encode(), hashlib.sha256).hexdigest()


# ---------------------------------------------------------------------------
# PIN hashing (bcrypt, cost 12)
# ---------------------------------------------------------------------------

def hash_pin(pin: str) -> str:
    """Hash a 6-digit PIN with bcrypt (cost 12). Returns UTF-8 hash string."""
    return bcrypt.hashpw(pin.encode(), bcrypt.gensalt(rounds=12)).decode()


def verify_pin(pin: str, pin_hash: str) -> bool:
    """Constant-time comparison of entered PIN against stored bcrypt hash."""
    try:
        return bcrypt.checkpw(pin.encode(), pin_hash.encode())
    except Exception as exc:
        logger.warning("PIN verification error: %s", exc)
        return False
