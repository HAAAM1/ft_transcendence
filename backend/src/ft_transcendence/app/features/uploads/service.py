from os import SEEK_END
from pathlib import Path
from uuid import uuid7

from fastapi import HTTPException, UploadFile
from PIL import Image, ImageOps, ImageSequence

AVATAR_DIR = Path("uploads")
POST_IMAGE_DIR = AVATAR_DIR / "posts"
AUDIO_DIR = AVATAR_DIR / "audio"
AUDIO_TYPES = {"audio/webm": "webm", "audio/ogg": "ogg", "audio/mp4": "mp4"}
AVATAR_FORMATS = ("PNG", "JPEG", "WEBP")
POST_FORMATS = (*AVATAR_FORMATS, "GIF")
PLAYBACK_FIELDS = ("duration", "loop", "default_image")
MAX_UPLOAD_BYTES = 10 * 1024 * 1024
MAX_PIXELS = 16_000_000
MAX_ANIMATION_PIXELS = 32_000_000
MAX_FRAMES = 300


def _clean_frame(frame: Image.Image) -> Image.Image:
    """Apply orientation and transparency before dropping private metadata."""
    clean = ImageOps.exif_transpose(frame)
    if frame.format == "GIF" or "transparency" in clean.info:
        clean = clean.convert("RGBA")
    clean.info = {key: clean.info[key] for key in PLAYBACK_FIELDS if key in clean.info}
    return clean


def _read_image(upload: UploadFile, *, avatar: bool) -> tuple[str, list[Image.Image]]:
    stream = upload.file
    if stream.seek(0, SEEK_END) > MAX_UPLOAD_BYTES:
        raise HTTPException(413, "Image exceeds 10 MiB")

    formats = AVATAR_FORMATS if avatar else POST_FORMATS
    try:
        with Image.open(stream, formats=formats) as image:
            image.verify()

        # Pillow requires reopening the image after verify().
        with Image.open(stream, formats=formats) as image:
            if image.format is None or image.format not in formats:
                raise ValueError("Unsupported image format")
            canvas = image.size
            pixels = image.width * image.height
            count = getattr(image, "n_frames", 1)
            if pixels > MAX_PIXELS:
                raise HTTPException(413, "Image has too many pixels")
            if avatar and count > 1:
                raise HTTPException(400, "Use a static PNG, JPEG, or WebP image")
            if count > MAX_FRAMES or pixels * count > MAX_ANIMATION_PIXELS:
                raise HTTPException(413, "Animation is too large")

            frames = []
            for frame in ImageSequence.Iterator(image):
                if frame.size != canvas:
                    raise ValueError("Frame exceeds the declared canvas")
                frames.append(_clean_frame(frame))
            if len(frames) != count:
                raise ValueError("Incomplete animation")
            return image.format, frames
    except Image.DecompressionBombError as exc:
        raise HTTPException(413, "Image has too many pixels") from exc
    except (EOFError, OSError, SyntaxError, ValueError, IndexError) as exc:
        raise HTTPException(400, "Invalid or unsupported image") from exc


def _save_options(fmt: str, frames: list[Image.Image]) -> dict[str, object]:
    if fmt == "JPEG":
        return {"quality": 95}
    if fmt == "WEBP":
        # WebP needs explicit timing. GIF and PNG read it from each frame.
        return {
            "lossless": True,
            "loop": frames[0].info.get("loop", 0),
            "duration": [frame.info.get("duration", 0) for frame in frames],
        }
    if fmt == "GIF" and len(frames) > 1:
        return {"disposal": 2}  # Clear the canvas between frames.
    return {}


def _save(directory: Path, fmt: str, frames: list[Image.Image]) -> Path:
    directory.mkdir(parents=True, exist_ok=True)
    extension = "jpg" if fmt == "JPEG" else fmt.lower()
    destination = directory / f"{uuid7().hex}.{extension}"
    first, *rest = frames
    try:
        first.save(
            destination,
            save_all=bool(rest),
            append_images=rest,
            **_save_options(fmt, frames),
        )
    except ValueError as exc:
        raise HTTPException(400, "Invalid or unsupported image") from exc
    except OSError:
        destination.unlink(missing_ok=True)
        raise
    return destination


def save_avatar(file_avatar: UploadFile) -> Path:
    _, frames = _read_image(file_avatar, avatar=True)
    avatar = ImageOps.fit(
        frames[0].convert("RGBA"), (256, 256), method=Image.Resampling.LANCZOS
    )
    return _save(AVATAR_DIR, "PNG", [avatar])


def save_post_image(upload: UploadFile) -> Path:
    fmt, frames = _read_image(upload, avatar=False)
    return _save(POST_IMAGE_DIR, fmt, frames)


def save_audio(upload: UploadFile) -> Path:
    media_type = (upload.content_type or "").split(";")[0].strip().lower()
    extension = AUDIO_TYPES.get(media_type)
    if not extension:
        raise HTTPException(415, "Use WebM, Ogg or MP4 audio")

    data = upload.file.read(MAX_UPLOAD_BYTES + 1)
    if len(data) > MAX_UPLOAD_BYTES:
        raise HTTPException(413, "Audio exceeds 10 MiB")
    if not (
        (extension == "webm" and data.startswith(b"\x1a\x45\xdf\xa3"))
        or (extension == "ogg" and data.startswith(b"OggS"))
        or (extension == "mp4" and data[4:8] == b"ftyp")
    ):
        raise HTTPException(400, "Invalid audio file")

    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    path = AUDIO_DIR / f"{uuid7().hex}.{extension}"
    path.write_bytes(data)
    return path
