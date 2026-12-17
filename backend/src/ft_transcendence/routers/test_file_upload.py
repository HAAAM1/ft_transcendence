from os import SEEK_END

from fastapi import APIRouter, HTTPException, UploadFile, status
from PIL import Image

file_upload = APIRouter(prefix="/fileupload", tags=["fileupload"])

MAX_UPLOAD_BYTES = 10 * 1024 * 1024
MAX_PIXELS = 16_000_000
ALLOWED_FORMATS = ("PNG",)


@file_upload.post("")
def upload_image(file: UploadFile) -> dict[str, str | None]:
    image_file = file.file
    size_bytes = image_file.seek(0, SEEK_END)
    image_file.seek(0)
    if size_bytes > MAX_UPLOAD_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_CONTENT_TOO_LARGE,
            detail="Image exceeds 10 MiB",
        )

    try:
        with Image.open(image_file, formats=ALLOWED_FORMATS) as image:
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
            image.verify()

        image_file.seek(0)
        with Image.open(image_file, formats=ALLOWED_FORMATS) as image:
            image.load()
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

    return {"filename": file.filename}
