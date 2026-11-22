"""Verify a Google Identity Services ID token (the `credential` the Sign in with Google button returns)."""

from google.auth.transport import requests as google_requests
from google.oauth2 import id_token

from app.core.config import settings
from app.core.exceptions import InvalidInput, Unauthorized
from app.modules.identity.domain.entities import GoogleIdentity

# shortcut: google-auth downloads Google's certificates on every verify (one HTTPS call per sign-in); cache them
# (e.g. a CacheControl session) if sign-ins ever become frequent
_transport = google_requests.Request()


def verify_token(token: str) -> GoogleIdentity:
    """Blocking (fetches Google's certificates): call it in a thread. Checks signature, expiry, issuer and that the
    token was issued for our client id."""
    if not settings.google_client_id:
        raise InvalidInput("Google sign-in is not configured on this server")
    try:
        info = id_token.verify_oauth2_token(token, _transport, settings.google_client_id)
    except ValueError as exc:
        raise Unauthorized("Invalid Google sign-in, try again") from exc
    if not info.get("email_verified"):
        raise Unauthorized("This Google account's email is not verified")
    email = str(info["email"]).lower()
    return GoogleIdentity(sub=str(info["sub"]), email=email, name=str(info.get("name") or email.split("@")[0]))
