from dataclasses import dataclass

from django.conf import settings
from django.core import signing


@dataclass(frozen=True)
class EmailVerificationToken:
    user_id: int
    email: str


def make_email_verification_token(*, user_id: int, email: str) -> str:
    payload = {"user_id": user_id, "email": email}
    return signing.dumps(payload, salt="accounts.email_verification", compress=True)


def parse_email_verification_token(token: str, *, max_age_seconds: int = 60 * 60 * 24) -> EmailVerificationToken:
    payload = signing.loads(
        token,
        salt="accounts.email_verification",
        max_age=max_age_seconds,
    )
    return EmailVerificationToken(user_id=int(payload["user_id"]), email=str(payload["email"]))

