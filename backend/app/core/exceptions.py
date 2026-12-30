from typing import Any

from fastapi import HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.core.messages_vi import translate


class DomainError(Exception):
    """A rule of the domain was broken. The handler below turns it into an HTTP error with a stable `code`."""

    status_code = 400
    code = "domain_error"

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class NotFound(DomainError):
    status_code = 404
    code = "not_found"


class Conflict(DomainError):
    status_code = 409
    code = "conflict"


class InvalidInput(DomainError):
    status_code = 422
    code = "invalid_input"


class Unauthorized(DomainError):
    status_code = 401
    code = "unauthorized"


class Forbidden(DomainError):
    status_code = 403
    code = "forbidden"


class TooManyRequests(DomainError):
    status_code = 429
    code = "rate_limited"


class Unavailable(DomainError):
    """An outside service the request depends on did not answer."""

    status_code = 503
    code = "unavailable"


async def domain_error_handler(request: Request, exc: Exception) -> JSONResponse:
    assert isinstance(exc, DomainError)
    detail = translate(exc.message, request.headers.get("accept-language", ""))
    return JSONResponse(status_code=exc.status_code, content={"detail": detail, "code": exc.code})


class PayloadTooLarge(HTTPException):
    """413. An HTTPException on purpose: FastAPI re-raises those from body parsing, where the body limit
    (app/core/body_limit.py) raises it mid-stream; any other exception there would become a 400."""

    def __init__(self, message: str = "The request body is too large") -> None:
        super().__init__(status_code=413, detail=message)


async def payload_too_large_handler(request: Request, exc: Exception) -> JSONResponse:
    assert isinstance(exc, PayloadTooLarge)
    detail = translate(str(exc.detail), request.headers.get("accept-language", ""))
    return JSONResponse(status_code=413, content={"detail": detail, "code": "payload_too_large"})


# 422 messages the frontend shows as they are: Vietnamese when the request asks for it (Accept-Language), else English
_MESSAGES: dict[str, tuple[str, str]] = {
    "missing": ("Thiếu thông tin bắt buộc", "This field is required"),
    "string_too_short": ("Cần ít nhất {min_length} ký tự", "At least {min_length} characters"),
    "string_too_long": ("Tối đa {max_length} ký tự", "At most {max_length} characters"),
    "too_short": ("Cần ít nhất {min_length} mục", "At least {min_length} items"),
    "too_long": ("Tối đa {max_length} mục", "At most {max_length} items"),
    "greater_than": ("Phải lớn hơn {gt}", "Must be greater than {gt}"),
    "greater_than_equal": ("Phải từ {ge} trở lên", "Must be {ge} or more"),
    "less_than": ("Phải nhỏ hơn {lt}", "Must be less than {lt}"),
    "less_than_equal": ("Tối đa là {le}", "Must be {le} or less"),
    "literal_error": ("Chỉ nhận một trong: {expected}", "Must be one of: {expected}"),
    "enum": ("Chỉ nhận một trong: {expected}", "Must be one of: {expected}"),
    "string_pattern_mismatch": ("Sai định dạng", "Wrong format"),
    "int_parsing": ("Phải là số nguyên", "Must be a whole number"),
    "float_parsing": ("Phải là số", "Must be a number"),
    "uuid_parsing": ("Mã không hợp lệ", "Not a valid id"),
    "date_from_datetime_parsing": ("Ngày không hợp lệ", "Not a valid date"),
    "json_invalid": ("Dữ liệu gửi lên không phải JSON hợp lệ", "The request body is not valid JSON"),
}


# The app's own validator messages (and email-validator's), in Vietnamese
_VALUE_ERRORS_VI = {
    "the password cannot start or end with a space": "Mật khẩu không được bắt đầu hoặc kết thúc bằng khoảng trắng",
    "the birth year is in the future": "Năm sinh không thể ở tương lai",
    "this field cannot be empty": "Không được để trống",
}


def _message(error: dict[str, Any], vietnamese: bool) -> str:
    kind = error["type"]
    if kind == "value_error":
        text = str(error["msg"]).removeprefix("Value error, ")
        if error["loc"] and error["loc"][-1] == "email":
            return "Email không hợp lệ" if vietnamese else "Not a valid email address"
        return _VALUE_ERRORS_VI.get(text, f"Giá trị không hợp lệ: {text}") if vietnamese else text
    if kind in ("too_short", "too_long") and error.get("ctx", {}).get("field_type") == "Value":
        kind = f"string_{kind}"  # a constrained str subtype (EmailStr) reports its length as a collection's
    known = _MESSAGES.get(kind)
    if known is None:  # anything else: pydantic's own (English) text
        return str(error["msg"])
    try:
        return known[0 if vietnamese else 1].format(**error.get("ctx", {}))
    except (KeyError, IndexError):
        return str(error["msg"])


async def validation_error_handler(request: Request, exc: Exception) -> JSONResponse:
    """422 in the same shape as FastAPI's (so the OpenAPI types stay true) with a readable `msg` per field, and
    without `input`: FastAPI echoes the rejected value back, a password included."""
    assert isinstance(exc, RequestValidationError)
    vietnamese = request.headers.get("accept-language", "").lower().startswith("vi")
    detail = [{"loc": list(e["loc"]), "msg": _message(e, vietnamese), "type": e["type"]} for e in exc.errors()]
    return JSONResponse(status_code=422, content={"detail": detail})
