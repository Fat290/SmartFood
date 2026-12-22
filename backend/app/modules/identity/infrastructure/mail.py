"""Mail over SMTP with STARTTLS (a Gmail account with an app password, or any provider on port 587)."""

import logging
import smtplib
import ssl
from email.message import EmailMessage
from html import escape
from pathlib import Path
from typing import Literal

from app.core.config import settings

log = logging.getLogger(__name__)

Kind = Literal["reset", "verify", "confirm", "exists", "unlinked"]

# (subject, heading, lead, after) per kind and language; {code} is the 6-digit code, shown between lead and after
_MAILS: dict[Kind, dict[str, tuple[str, str, str, tuple[str, ...]]]] = {
    "reset": {
        "vi": (
            "Mã đặt lại mật khẩu: {code}",
            "Đặt lại mật khẩu",
            "Mã đặt lại mật khẩu Smart Food Guardian:",
            ("Mã dùng được 15 phút.", "Không phải bạn yêu cầu? Cứ bỏ qua thư này, mật khẩu vẫn giữ nguyên."),
        ),
        "en": (
            "Password reset code: {code}",
            "Reset your password",
            "Your Smart Food Guardian password reset code:",
            ("It works for 15 minutes.", "Didn't ask for this? Just ignore it; your password hasn't changed."),
        ),
    },
    "verify": {
        "vi": (
            "Mã xác nhận email: {code}",
            "Xác nhận email",
            "Mã xác nhận email Smart Food Guardian:",
            ("Nhập mã vào app trong 15 phút để đăng nhập bằng email này và mật khẩu.", "Không phải bạn? Cứ bỏ qua thư này."),
        ),
        "en": (
            "Email confirmation code: {code}",
            "Confirm your email",
            "Your Smart Food Guardian email confirmation code:",
            ("Enter it in the app within 15 minutes to sign in with this email and a password.", "Wasn't you? Just ignore this mail."),
        ),
    },
    "confirm": {
        "vi": (
            "Mã xác nhận thay đổi tài khoản: {code}",
            "Xác nhận thay đổi tài khoản",
            "Có người đang đổi mật khẩu, liên kết hoặc gỡ Google, hay xoá tài khoản Smart Food Guardian của bạn. Mã xác nhận:",
            ("Mã dùng được 15 phút.", "Không phải bạn? Đừng đưa mã cho ai và hãy đổi mật khẩu. Không có mã thì không gì thay đổi."),
        ),
        "en": (
            "Code to confirm an account change: {code}",
            "Confirm an account change",
            "Someone is changing your password, linking or unlinking Google, or deleting your Smart Food Guardian account. Your code:",
            ("It works for 15 minutes.", "Wasn't you? Don't share the code, and change your password. Nothing changes without it."),
        ),
    },
    "exists": {
        "vi": (
            "Email này đã có tài khoản",
            "Email này đã có tài khoản",
            "Có người vừa đăng ký Smart Food Guardian bằng email này, nhưng email đã có tài khoản.",
            ('Hãy đăng nhập, hoặc bấm "Quên mật khẩu?" nếu không nhớ.', "Không phải bạn? Cứ bỏ qua thư này, không có gì thay đổi."),
        ),
        "en": (
            "This email already has an account",
            "This email already has an account",
            "Someone just signed up to Smart Food Guardian with this email, but it already has an account.",
            ('Sign in, or tap "Forgot password?" if you don\'t remember it.', "Wasn't you? Just ignore this mail; nothing changed."),
        ),
    },
    "unlinked": {
        "vi": (
            "Mật khẩu cũ đã được gỡ",
            "Mật khẩu cũ đã được gỡ",
            "Tài khoản Smart Food Guardian của bạn vừa đăng nhập bằng Google. Mật khẩu cũ chưa từng được xác nhận qua email nên đã được gỡ, các thiết bị dùng mật khẩu đó cũng đã bị đăng xuất.",
            ("Bạn đặt mật khẩu mới được trong Cài đặt › Bảo mật.",),
        ),
        "en": (
            "Your old password was removed",
            "Your old password was removed",
            "Your Smart Food Guardian account just signed in with Google. Its old password was never confirmed by email, so we removed it and signed out the devices using it.",
            ("You can set a new password in Settings › Security.",),
        ),
    },
}

# The app's icon goes inside the mail (user decision 2026-12-22): a linked image stays hidden until the reader allows it
_LOGO = (Path(__file__).parent / "mail_logo.png").read_bytes()
_LOGO_ID = "sfg-logo@smartfoodguardian"
# Mail clients keep only inline styles and tables; the app's look (white card, ink text, lime chip) in those terms
_FONT = "font-family:'Be Vietnam Pro',-apple-system,'Segoe UI',Roboto,Helvetica,Arial,sans-serif;"
_ROW = f"padding:12px 32px 0;{_FONT}font-size:15px;line-height:22px;color:#333338;"


def _html(language: str, heading: str, lead: str, code: str, after: tuple[str, ...]) -> str:
    rows = [f'<tr><td style="padding:24px 32px 0;{_FONT}font-size:22px;line-height:30px;font-weight:600;color:#1C1C1E;">{escape(heading)}</td></tr>', f'<tr><td style="{_ROW}">{escape(lead)}</td></tr>']
    if code:
        rows.append(
            '<tr><td style="padding:20px 32px 8px;"><div style="background:#E4F35C;border-radius:16px;padding:18px 0 18px 10px;text-align:center;'
            f'{_FONT}font-size:34px;line-height:40px;font-weight:600;letter-spacing:10px;color:#1C1C1E;">{escape(code)}</div></td></tr>'
        )
    rows += [f'<tr><td style="{_ROW}">{escape(p)}</td></tr>' for p in after]
    return f"""<!DOCTYPE html>
<html lang="{language}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="light"><title>{escape(heading)}</title></head>
<body style="margin:0;padding:0;background:#F2F0EB;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="background:#F2F0EB;"><tr><td align="center" style="padding:32px 16px;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="max-width:480px;background:#FFFFFF;border-radius:24px;">
<tr><td style="padding:32px 32px 0;"><table role="presentation" cellpadding="0" cellspacing="0" border="0"><tr>
<td style="vertical-align:middle;"><img src="cid:{_LOGO_ID}" width="40" height="40" alt="" style="display:block;border:0;border-radius:12px;"></td>
<td style="padding-left:12px;vertical-align:middle;{_FONT}font-size:15px;line-height:20px;font-weight:600;color:#1C1C1E;">Smart Food Guardian</td>
</tr></table></td></tr>
{"".join(rows)}
<tr><td style="padding:0 0 32px;"></td></tr>
</table></td></tr></table>
</body></html>"""


def message(to: str, kind: Kind, language: str, code: str = "") -> EmailMessage:
    """The mail as plain text and as HTML with the icon inside, for clients that show either."""
    language = "vi" if language == "vi" else "en"
    subject, heading, lead, after = _MAILS[kind][language]
    mail = EmailMessage()
    mail["Subject"], mail["From"], mail["To"] = subject.format(code=code), f"Smart Food Guardian <{settings.smtp_user}>", to
    mail.set_content("\n\n".join([lead, *([code] if code else []), *after]) + "\n")
    mail.add_alternative(_html(language, heading, lead, code, after), subtype="html")
    html_part = mail.get_body(("html",))
    assert html_part is not None  # just added
    html_part.add_related(_LOGO, "image", "png", cid=f"<{_LOGO_ID}>", filename="logo.png")
    return mail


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
    mail = message(to, kind, language, code)
    with smtplib.SMTP(settings.smtp_host, settings.smtp_port, timeout=20) as smtp:
        smtp.starttls(context=ssl.create_default_context())
        smtp.login(settings.smtp_user, settings.smtp_password)
        smtp.send_message(mail)
