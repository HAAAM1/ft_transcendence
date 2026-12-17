from os import SEEK_END
from pathlib import Path
from uuid import uuid7

from fastapi import HTTPException, UploadFile, status
from PIL import Image, ImageOps


MAX_UPLOAD_BYTES = 10 * 1024 * 1024
AVATAR_DIR = Path("uploads")
MAX_PIXELS = 16_000_000
ALLOWED_IMAGE_FORMATS = ("PNG", "JPEG", "WEBP")


def _read_image(upload: UploadFile) -> Image.Image:
    image_file = upload.file
    size_bytes = image_file.seek(0, SEEK_END)
    image_file.seek(0)

    if size_bytes > MAX_UPLOAD_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_CONTENT_TOO_LARGE,
            detail="Image exceeds 10 MiB",
        )

    try:
        with Image.open(image_file, formats=ALLOWED_IMAGE_FORMATS) as image:
            image.verify()

        image_file.seek(0)
        with Image.open(image_file, formats=ALLOWED_IMAGE_FORMATS) as image:
            if image.width * image.height > MAX_PIXELS:
                raise HTTPException(
                    status_code=status.HTTP_413_CONTENT_TOO_LARGE,
                    detail="Image has too many pixels",
                )
            if getattr(image, "is_animated", False):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Use a static PNG, JPEG, or WebP image",
                )

            image.load()

            return ImageOps.exif_transpose(image).convert("RGBA")

    except Image.DecompressionBombError as exc:
        raise HTTPException(
            status_code=status.HTTP_413_CONTENT_TOO_LARGE,
            detail="Image has too many pixels",
        ) from exc
    except (OSError, SyntaxError, ValueError) as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or unsupported image",
        ) from exc


def _save_png(image: Image.Image, directory: Path) -> Path:
    destination = directory / f"{uuid7().hex}.png"
    directory.mkdir(parents=True, exist_ok=True)
    try:
        image.save(destination, format="PNG")
    except OSError:
        destination.unlink(missing_ok=True)
        raise
    return destination


def save_avatar(file_avatar: UploadFile) -> Path:
    image = _read_image(file_avatar)
    avatar = ImageOps.fit(image, (256, 256), method=Image.Resampling.LANCZOS)
    return _save_png(avatar, AVATAR_DIR)
