import time
from pathlib import Path

from sqlalchemy import and_, or_
from sqlmodel import select

from ft_transcendence.app.core.database import engine, get_session
from ft_transcendence.app.features import registry  # noqa: F401
from ft_transcendence.app.features.uploads.model import UploadedFile

UPLOADS = Path("uploads")


def cleanup_uploads() -> None:
    # Deleting a post or profile leaves its file without an owner.
    orphaned = and_(UploadedFile.profile_id.is_(None), UploadedFile.post_id.is_(None))
    with get_session() as db:
        files = db.exec(select(UploadedFile).where(or_(UploadedFile.deleted, orphaned)))
        for file in files:
            # Avatars store a filename. Posts and audio already include "uploads/".
            path = UPLOADS / file.path.removeprefix("uploads/")
            try:
                path.unlink(missing_ok=True)
            except OSError:
                continue
            db.delete(file)
        db.commit()


if __name__ == "__main__":
    while True:
        cleanup_uploads()
        time.sleep(60)
