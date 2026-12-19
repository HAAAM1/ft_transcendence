from sqlmodel import SQLModel


class PostLikeStatus(SQLModel):
    post_id: int
    like_count: int


