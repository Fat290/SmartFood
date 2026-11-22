import asyncio
from pathlib import Path
from urllib.parse import urlparse

import cloudinary
import cloudinary.uploader

from app.core.config import settings
from app.modules.recognition.domain.ports import ImageStorage


class CloudinaryImageStorage:
    """Photos in Cloudinary under sfg/<folder>; the database keeps only the secure URL."""

    def __init__(self, url: str) -> None:
        # cloudinary://<api_key>:<api_secret>@<cloud_name>; the SDK has no public setter that takes the URL
        parsed = urlparse(url)
        if parsed.scheme != "cloudinary" or not (parsed.username and parsed.password and parsed.hostname):
            raise ValueError("CLOUDINARY_URL must look like cloudinary://<api_key>:<api_secret>@<cloud_name>")
        cloudinary.config(cloud_name=parsed.hostname, api_key=parsed.username, api_secret=parsed.password, secure=True)

    async def save(self, data: bytes, filename: str, content_type: str, folder: str = "scans") -> str:
        # The SDK is synchronous: run it off the event loop
        result = await asyncio.to_thread(
            cloudinary.uploader.upload, data, folder=f"sfg/{folder}", public_id=Path(filename).stem, resource_type="image"
        )
        return str(result["secure_url"])


class LocalImageStorage:
    """Dev fallback without CLOUDINARY_URL: files in backend/media, served by the API at /media."""

    def __init__(self, directory: str, base_url: str) -> None:
        self.directory = Path(directory)
        self.base_url = base_url.rstrip("/")

    async def save(self, data: bytes, filename: str, content_type: str, folder: str = "scans") -> str:
        target = self.directory / folder / filename
        target.parent.mkdir(parents=True, exist_ok=True)
        await asyncio.to_thread(target.write_bytes, data)
        return f"{self.base_url}/media/{folder}/{filename}"


def get_storage() -> ImageStorage:
    if settings.cloudinary_url:
        return CloudinaryImageStorage(settings.cloudinary_url)
    return LocalImageStorage(settings.media_dir, settings.public_base_url)
