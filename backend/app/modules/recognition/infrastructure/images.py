import io

from PIL import Image, ImageOps, UnidentifiedImageError

from app.core.exceptions import InvalidInput
from app.modules.recognition.domain.entities import Box

ALLOWED = {"JPEG": "image/jpeg", "PNG": "image/png", "WEBP": "image/webp"}
MAX_SIDE = 1920  # enough for detection; keeps the stored photo, the model input and its memory small
# A 50 MP phone photo still passes; a 10 MB PNG can declare far more pixels than that (solid colour compresses
# to almost nothing) and would take hundreds of MB of RAM to decode
MAX_PIXELS = 50_000_000


def clean_image(data: bytes) -> tuple[bytes, str]:
    """Decode, apply the EXIF rotation, drop every metadata block (EXIF, GPS, XMP) and re-encode as JPEG.
    backend/CLAUDE.md: EXIF is stripped immediately on upload, before the photo is stored or sent anywhere.
    The format is read from the bytes, not trusted from the client's content type. CPU-bound: call it in a thread."""
    try:
        with Image.open(io.BytesIO(data)) as img:  # reads the header only, so the size check below costs nothing
            if img.format not in ALLOWED:
                raise InvalidInput("Upload a JPEG, PNG or WebP photo")
            if img.width * img.height > MAX_PIXELS:
                raise InvalidInput("The photo has too many pixels; take it again or send a smaller one")
            img.load()
            upright = ImageOps.exif_transpose(img).convert("RGB")
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError) as exc:
        raise InvalidInput("The file is not a readable image") from exc
    upright.thumbnail((MAX_SIDE, MAX_SIDE))
    out = io.BytesIO()
    upright.save(out, format="JPEG", quality=88)  # a fresh image: no info dict, no exif= argument, so no metadata
    return out.getvalue(), "image/jpeg"


def square(image: bytes, side: int) -> bytes:
    """The middle of a cleaned photo as a square JPEG, for a profile picture."""
    out = io.BytesIO()
    with Image.open(io.BytesIO(image)) as img:
        ImageOps.fit(img, (side, side)).save(out, format="JPEG", quality=88)
    return out.getvalue()


def framed(
    image: bytes, share: float, x: float = 0.5, y: float = 0.5, width: float | None = None, height: float | None = None, smallest: float = 0
) -> bytes:
    """The frame the freshness tab judges, centred on (x, y) as shares of the photo's width and height (the middle by
    default) and moved back inside the photo where it would stick out. Its sides are `width` and `height` shares of
    the photo's width and height, at least `smallest` of its shorter side; either left out: `share` of the shorter
    side. A frame that is not square gets borders in its own mean colour to make it one, as the model takes a square
    and would otherwise squash the food (user decision 2026-12-16)."""
    with Image.open(io.BytesIO(image)) as img:
        w, h = img.size
        short = min(w, h)
        fw = share * short if width is None else min(max(width * w, smallest * short), w)
        fh = share * short if height is None else min(max(height * h, smallest * short), h)
        left = min(max(x * w - fw / 2, 0), w - fw)
        top = min(max(y * h - fh / 2, 0), h - fh)
        part = img.convert("RGB").crop((round(left), round(top), round(left + fw), round(top + fh)))
    side = max(part.size)
    if part.width != part.height:
        mean = part.resize((1, 1), Image.Resampling.BOX).getpixel((0, 0))
        square_ = Image.new("RGB", (side, side), mean)  # type: ignore[arg-type]
        square_.paste(part, ((side - part.width) // 2, (side - part.height) // 2))
        part = square_
    out = io.BytesIO()
    part.save(out, format="JPEG", quality=90)
    return out.getvalue()


def crop(image: bytes, box: Box, pad: float = 0.05) -> bytes:
    """The JPEG of one detection, its normalised box grown by `pad` of its size on each side (clamped to the photo)."""
    with Image.open(io.BytesIO(image)) as img:
        w, h = img.size
        dx, dy = box.width * pad, box.height * pad
        left, top = max(0.0, box.x - dx), max(0.0, box.y - dy)
        right, bottom = min(1.0, box.x + box.width + dx), min(1.0, box.y + box.height + dy)
        part = img.convert("RGB").crop((round(left * w), round(top * h), round(right * w), round(bottom * h)))
    out = io.BytesIO()
    part.save(out, format="JPEG", quality=90)
    return out.getvalue()
