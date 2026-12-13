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
