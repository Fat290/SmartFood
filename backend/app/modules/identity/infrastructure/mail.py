"""Mail over SMTP with STARTTLS (a Gmail account with an app password, or any provider on port 587)."""

import logging
import smtplib
import ssl
from email.message import EmailMessage

from app.core.config import settings

log = logging.getLogger(__name__)

_RESET = {
    "vi": (
        "Mã đặt lại mật khẩu: {code}",
        """Mã đặt lại mật khẩu Smart Food Guardian của bạn là {code}.

Mã dùng được trong 15 phút. Nếu bạn không yêu cầu, hãy bỏ qua thư này: mật khẩu của bạn không đổi.
""",
    ),
    "en": (
        "Password reset code: {code}",
        """Your Smart Food Guardian password reset code is {code}.

It works for 15 minutes. If you did not ask for it, ignore this mail: your password has not changed.
""",
    ),
}


def configured() -> bool:
    return bool(settings.smtp_user and settings.smtp_password)


def available() -> bool:
    """Outside production the code goes to the server log when no mailbox is set, to try the flow without one."""
    return configured() or settings.env != "production"


def send_reset_code(to: str, code: str, language: str) -> None:
    """Blocking: call it in a thread."""
    if not settings.smtp_user or not settings.smtp_password:
        if settings.env != "production":
            log.warning("No SMTP account set. Password reset code for %s: %s", to, code)
        return
    subject, text = _RESET[language]
    mail = EmailMessage()
    mail["Subject"], mail["From"], mail["To"] = subject.format(code=code), f"Smart Food Guardian <{settings.smtp_user}>", to
    mail.set_content(text.format(code=code))
    with smtplib.SMTP(settings.smtp_host, settings.smtp_port, timeout=20) as smtp:
        smtp.starttls(context=ssl.create_default_context())
        smtp.login(settings.smtp_user, settings.smtp_password)
        smtp.send_message(mail)
