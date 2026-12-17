from os import SEEK_END
from pathlib import Path
from uuid import uuid7

from fastapi import HTTPException, UploadFile, status
from PIL import Image, ImageOps


MAX_UPLOAD_BYTES = 10 * 1024 * 1024
MAX_UPLOAD_BYTES_AVATAR = 10 * 1024 * 1024
MAX_PIXELS = 16_000_000
ALLOWED_AVATAR_FORMATS = ("PNG", "JPEG", "WEBP")


def save_avatar(file_avatar: UploadFile) -> Path:
    image_file = file_avatar.file
    size_bytes = image_file.seek(0, SEEK_END)
    image_file.seek(0)

    if size_bytes > MAX_UPLOAD_BYTES_AVATAR:
        raise HTTPException(
            status_code=status.HTTP_413_CONTENT_TOO_LARGE,
            detail="Image exceeds 10 MiB",
        )

    try:
        with Image.open(image_file, formats=ALLOWED_AVATAR_FORMATS) as image:
            image.verify()

        image_file.seek(0)
        with Image.open(image_file, formats=ALLOWED_AVATAR_FORMATS) as image:
            if image.width * image.height > MAX_PIXELS:
                raise HTTPException(
                    status_code=status.HTTP_413_CONTENT_TOO_LARGE,
                    detail="Image has too many pixels",
                )
            if getattr(image, "is_animated", False):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Use a static PNG image",
                )

            image.load()

            rgba_image = image.convert("RGBA")
            avatar = ImageOps.fit(rgba_image, (256, 256), method=Image.Resampling.LANCZOS)

    except Image.DecompressionBombError as exc:
        raise HTTPException(
            status_code=status.HTTP_413_CONTENT_TOO_LARGE,
            detail="Image has too many pixels",
        ) from exc
    except (OSError, SyntaxError, ValueError) as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid PNG image",
        ) from exc
    filename = uuid7().hex
    destination = Path("uploads") / f"{filename}.png"
    destination.parent.mkdir(parents=True, exist_ok=True)
    avatar.save(destination, format="PNG")
    return destination


# @file_upload.post("")
# def upload_image(file: UploadFile) -> dict[str, Path]:
#     destination =  save_avatar(file, )
#     return {"filename": destination}
