"""Request guards: rate limits, admin token, and the phone-webhook check."""

import hmac
import logging

from fastapi import HTTPException, Request
from limits import parse
from limits.storage import MemoryStorage
from limits.strategies import MovingWindowRateLimiter
from twilio.request_validator import RequestValidator

from core.config import settings

logger = logging.getLogger(__name__)

# ponytail: in-process counters; move to Redis storage if you run >1 worker.
_limiter = MovingWindowRateLimiter(MemoryStorage())


def check_rate(spec: str, *key: str) -> None:
    if not _limiter.hit(parse(spec), *key):
        raise HTTPException(status_code=429, detail="Too many requests. Please wait a minute.")


def rate_limit(spec: str):
    """Per-client-IP limit, as a FastAPI dependency."""
    def dep(request: Request):
        check_rate(spec, request.url.path, request.client.host if request.client else "?")
    return dep


def require_admin(request: Request) -> None:
    """Operator-only endpoints. Disabled entirely when ADMIN_TOKEN is unset."""
    sent = request.headers.get("x-admin-token", "")
    if not settings.admin_token or not hmac.compare_digest(sent.encode(), settings.admin_token.encode()):
        raise HTTPException(status_code=403, detail="Admin token required")


def _is_simulator_number(number: str) -> bool:
    """The simulator may only act as the demo citizen or a reserved fake number."""
    digits = "".join(c for c in number if c.isdigit())[-10:]
    return digits == "9876543210" or digits.startswith("00000")


async def voice_guard(request: Request) -> None:
    """
    Every phone webhook is either the browser keypad simulator (sandboxed: fake
    numbers, no paid APIs) or Twilio (signature checked outside development).
    """
    request.state.simulator = False
    if request.method != "POST":
        return
    form = await request.form()
    call_sid = str(form.get("CallSid", ""))

    if request.headers.get("x-simulator") == "1":
        check_rate("120/minute", "sim", request.client.host if request.client else "?")
        number = str(form.get("From", ""))
        if not call_sid.startswith("sim-") or not _is_simulator_number(number):
            raise HTTPException(status_code=403, detail="Not a simulator call")
        request.state.simulator = True
        return

    if not settings.is_production:
        return
    url = str(request.url)
    if settings.public_base_url:
        query = f"?{request.url.query}" if request.url.query else ""
        url = settings.public_base_url.rstrip("/") + request.url.path + query
    signature = request.headers.get("x-twilio-signature", "")
    if (call_sid.startswith("sim-") or not settings.twilio_auth_token
            or not RequestValidator(settings.twilio_auth_token).validate(url, dict(form), signature)):
        raise HTTPException(status_code=403, detail="Invalid Twilio signature")
