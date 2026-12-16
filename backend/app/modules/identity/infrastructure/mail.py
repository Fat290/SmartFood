"""Mail over SMTP with STARTTLS (a Gmail account with an app password, or any provider on port 587)."""

import logging
import smtplib
import ssl
from email.message import EmailMessage
from typing import Literal

from app.core.config import settings

log = logging.getLogger(__name__)

Kind = Literal["reset", "verify", "exists", "unlinked"]

# (subject, text) per kind and language; {code} is the 6-digit code of the first two
_MAILS: dict[Kind, dict[str, tuple[str, str]]] = {
    "reset": {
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
    },
    "verify": {
        "vi": (
            "Mã xác nhận email: {code}",
            """Mã xác nhận email Smart Food Guardian của bạn là {code}.

Nhập mã vào ứng dụng trong 15 phút để dùng email này đăng nhập bằng mật khẩu. Nếu không phải bạn, hãy bỏ qua thư này.
""",
        ),
        "en": (
            "Email confirmation code: {code}",
            """Your Smart Food Guardian email confirmation code is {code}.

Enter it in the app within 15 minutes to sign in with this email and a password. If it was not you, ignore this mail.
""",
        ),
    },
    "exists": {
        "vi": (
            "Email này đã có tài khoản",
            """Ai đó vừa đăng ký Smart Food Guardian bằng email này, nhưng email đã có tài khoản với mật khẩu.

Hãy đăng nhập, hoặc chọn "Quên mật khẩu" nếu bạn không nhớ. Nếu không phải bạn, hãy bỏ qua thư này: không có gì thay đổi.
""",
        ),
        "en": (
            "This email already has an account",
            """Someone just signed up to Smart Food Guardian with this email, but it already has an account with a password.

Sign in, or choose "Forgot password" if you do not remember it. If it was not you, ignore this mail: nothing changed.
""",
        ),
    },
    "unlinked": {
        "vi": (
            "Mật khẩu cũ đã được gỡ",
            """Tài khoản Smart Food Guardian của bạn vừa đăng nhập bằng Google. Mật khẩu của tài khoản chưa từng được xác nhận qua email nên đã được gỡ, và các thiết bị đăng nhập bằng nó đã bị đăng xuất.

Bạn có thể đặt mật khẩu mới trong Cài đặt, mục Bảo mật.
""",
        ),
        "en": (
            "Your old password was removed",
            """Your Smart Food Guardian account just signed in with Google. Its password had never been confirmed by email, so it was removed and the devices signed in with it were signed out.

You can set a new password in Settings, under Security.
""",
        ),
    },
}


def configured() -> bool:
    return bool(settings.smtp_user and settings.smtp_password)


def available() -> bool:
    """Outside production the code goes to the server log when no mailbox is set, to try the flow without one."""
    return configured() or settings.env != "production"


def send(to: str, kind: Kind, language: str, code: str = "") -> None:
    """Blocking: call it in a thread."""
    if not settings.smtp_user or not settings.smtp_password:
        if settings.env != "production":
            log.warning("No SMTP account set. %s mail for %s, code: %s", kind, to, code or "-")
        return
    subject, text = _MAILS[kind]["vi" if language == "vi" else "en"]
    mail = EmailMessage()
    mail["Subject"], mail["From"], mail["To"] = subject.format(code=code), f"Smart Food Guardian <{settings.smtp_user}>", to
    mail.set_content(text.format(code=code))
    with smtplib.SMTP(settings.smtp_host, settings.smtp_port, timeout=20) as smtp:
        smtp.starttls(context=ssl.create_default_context())
        smtp.login(settings.smtp_user, settings.smtp_password)
        smtp.send_message(mail)
