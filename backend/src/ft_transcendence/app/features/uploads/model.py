from datetime import datetime

from sqlalchemy import CheckConstraint
from sqlmodel import Field, SQLModel

from ft_transcendence.app.common.id import IdMixin
from ft_transcendence.app.common.utils import time_now


class UploadedFileBase(IdMixin, SQLModel):
    created_at: datetime = Field(default_factory=time_now)


class UploadedFile(UploadedFileBase, table=True):
    __tablename__ = "uploaded_files"
    __table_args__ = (
        CheckConstraint(
            "profile_id IS NULL OR post_id IS NULL",
            name="ck_uploaded_file_single_parent",
        ),
    )

    path: str = Field(unique=True)
    deleted: bool = Field(default=False)
    profile_id: int | None = Field(default=None, foreign_key="profiles.account_id", unique=True, ondelete="SET NULL")
    post_id: int | None = Field(default=None, foreign_key="posts.id", unique=True, ondelete="SET NULL")


# Unlike images, audio rows cascade away entirely. Queue the filename even
# when PostgreSQL deletes a whole conversation as part of account deletion.
QUEUE_DELETED_AUDIO = (
    """
CREATE OR REPLACE FUNCTION queue_deleted_audio() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
    INSERT INTO uploaded_files (path, created_at, deleted)
    VALUES ('uploads/audio/' || OLD.filename, CURRENT_TIMESTAMP, TRUE)
    ON CONFLICT (path) DO NOTHING;
    RETURN OLD;
END;
$$;
""",
    """
CREATE OR REPLACE TRIGGER queue_deleted_audio
AFTER DELETE ON message_audio
FOR EACH ROW EXECUTE FUNCTION queue_deleted_audio();
""",
)
