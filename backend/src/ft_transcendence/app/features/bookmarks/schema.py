from sqlmodel import SQLModel


class BookmarkStatus(SQLModel):
    post_id: int
    bookmarked: bool
