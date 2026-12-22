from sqlalchemy import func, or_
from sqlmodel import Session, select

from ft_transcendence.app.features.authorization.model import Role
from ft_transcendence.app.features.bookmarks.model import Bookmark
from ft_transcendence.app.features.likes.model import PostLike
from ft_transcendence.app.features.posts.model import Post
from ft_transcendence.app.features.profiles.model import Profile
from ft_transcendence.app.features.societies.model import Society, SocietyMember


def visible_posts(viewer_id: int):
    public_societies = select(Society.id).where(Society.is_public.is_(True))
    memberships = select(SocietyMember.society_id).where(SocietyMember.account_id == viewer_id)
    return select(Post).where(
        or_(
            Post.society_id.is_(None),
            Post.society_id.in_(public_societies),
            Post.society_id.in_(memberships),
        )
    )


def get_post(db: Session, post_id: int) -> Post | None:
    return db.get(Post, post_id)


def save_post(db: Session, post: Post) -> Post:
    db.add(post)
    db.commit()
    db.refresh(post)
    return post


def delete_post(db: Session, post: Post) -> None:
    db.delete(post)
    db.commit()


def get_profile(db: Session, account_id: int) -> Profile | None:
    return db.get(Profile, account_id)


def get_role(db: Session, role_id: int) -> Role | None:
    return db.get(Role, role_id)


def get_society(db: Session, society_id: int) -> Society | None:
    return db.get(Society, society_id)


def get_society_member(
    db: Session,
    society_id: int,
    account_id: int,
) -> SocietyMember | None:
    return db.exec(
        select(SocietyMember).where(
            SocietyMember.society_id == society_id,
            SocietyMember.account_id == account_id,
        )
    ).first()


def get_post_page(db: Session, statement, limit: int) -> tuple[list[Post], bool]:
    rows = db.exec(statement.limit(limit + 1)).all()
    return rows[:limit], len(rows) > limit


def get_profiles_by_account_id(db: Session, account_ids: set[int]) -> dict[int, Profile]:
    profiles = db.exec(
        select(Profile).where(Profile.account_id.in_(account_ids))
    ).all()
    return {profile.account_id: profile for profile in profiles}


def get_like_counts(db: Session, post_ids: list[int]) -> dict[int, int]:
    return dict(
        db.exec(
            select(PostLike.post_id, func.count(PostLike.id))
            .where(PostLike.post_id.in_(post_ids))
            .group_by(PostLike.post_id)
        ).all()
    )


def get_comment_counts(db: Session, post_ids: list[int]) -> dict[int, int]:
    return dict(
        db.exec(
            select(Post.parent_id, func.count(Post.id))
            .where(Post.parent_id.in_(post_ids))
            .group_by(Post.parent_id)
        ).all()
    )


def get_liked_post_ids(db: Session, post_ids: list[int], account_id: int) -> set[int]:
    return set(
        db.exec(
            select(PostLike.post_id).where(
                PostLike.post_id.in_(post_ids),
                PostLike.account_id == account_id,
            )
        ).all()
    )


def get_bookmarked_post_ids(db: Session, post_ids: list[int], account_id: int) -> set[int]:
    return set(
        db.exec(
            select(Bookmark.post_id).where(
                Bookmark.post_id.in_(post_ids),
                Bookmark.account_id == account_id,
            )
        ).all()
    )
