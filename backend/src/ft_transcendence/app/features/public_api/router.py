from typing import Annotated

from fastapi import APIRouter, Form, Query, Request, Response, status

from ft_transcendence.app.common.rate_limit import limiter
from ft_transcendence.app.common.types import TrimmedStr
from ft_transcendence.app.core.dependencies import SessionDep
from ft_transcendence.app.features.api_keys.dependencies import (
    APIKeyAccountDep,
    APIKeyDep,
    APIKeyPostsCreatePermissionDep,
    APIKeyPostsDeletePermissionDep,
    APIKeyPostsReadPermissionDep,
    APIKeySocietiesCreatePermissionDep,
    APIKeySocietiesDeletePermissionDep,
    APIKeySocietiesReadPermissionDep,
    APIKeySocietiesUpdatePermissionDep,
)
from ft_transcendence.app.features.posts.schema import (
    PaginatedPosts,
    PostCreate,
    PostRead,
)
from ft_transcendence.app.features.posts.service import paginate_posts
from ft_transcendence.app.features.public_api import repository
from ft_transcendence.app.features.public_api.schema import PublicPostReplace
from ft_transcendence.app.features.public_api.service import (
    create_post,
    delete_post,
    get_post,
    replace_post,
)
from ft_transcendence.app.features.societies import service as society_service
from ft_transcendence.app.features.societies.schema import (
    PaginatedSocieties,
    PaginatedSocietyMembers,
    SocietyCreate,
    SocietyMemberAdd,
    SocietyMemberRead,
    SocietyMemberRoleUpdate,
    SocietyPostUpdate,
    SocietyRead,
    SocietyUpdate,
)

public_api_router = APIRouter(prefix="/api/v1", tags=["Public API"])


@public_api_router.get("/posts", response_model=PaginatedPosts)
@limiter.shared_limit("60/minute", scope="public-api")
def list_posts(
    request: Request,
    api_key: APIKeyDep,
    db: SessionDep,
    _: APIKeyPostsReadPermissionDep,
    cursor: str | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
) -> PaginatedPosts:
    return paginate_posts(
        db,
        repository.list_posts(api_key.account_id),
        api_key.account_id,
        cursor,
        limit,
    )


@public_api_router.get("/posts/{post_id}", response_model=PostRead)
@limiter.shared_limit("60/minute", scope="public-api")
def read_post(
    request: Request,
    post_id: int,
    api_key: APIKeyDep,
    db: SessionDep,
    _: APIKeyPostsReadPermissionDep,
) -> PostRead:
    return get_post(db, api_key, post_id)


@public_api_router.post("/posts", response_model=PostRead, status_code=status.HTTP_201_CREATED)
@limiter.shared_limit("60/minute", scope="public-api")
def create_post_route(
    request: Request,
    payload: PostCreate,
    api_key: APIKeyDep,
    db: SessionDep,
    _: APIKeyPostsCreatePermissionDep,
) -> PostRead:
    return create_post(db, api_key, payload)


@public_api_router.put("/posts/{post_id}", response_model=PostRead)
@limiter.shared_limit("60/minute", scope="public-api")
def replace_post_route(
    request: Request,
    post_id: int,
    payload: PublicPostReplace,
    api_key: APIKeyDep,
    db: SessionDep,
    _: APIKeyPostsCreatePermissionDep,
) -> PostRead:
    return replace_post(db, api_key, post_id, payload)


@public_api_router.delete("/posts/{post_id}", status_code=status.HTTP_204_NO_CONTENT)
@limiter.shared_limit("60/minute", scope="public-api")
def delete_post_route(
    request: Request,
    post_id: int,
    api_key: APIKeyDep,
    db: SessionDep,
    _: APIKeyPostsDeletePermissionDep,
) -> Response:
    delete_post(db, api_key, post_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@public_api_router.get("/societies", response_model=PaginatedSocieties)
@limiter.shared_limit("60/minute", scope="public-api")
def api_list_societies(
    request: Request,
    account: APIKeyAccountDep,
    db: SessionDep,
    _: APIKeySocietiesReadPermissionDep,
    q: Annotated[TrimmedStr | None, Query(max_length=80)] = None,
    cursor: str | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
) -> PaginatedSocieties:
    return society_service.list_societies(db, account.id, q, cursor, limit, public_only=True)


@public_api_router.get("/me/societies", response_model=PaginatedSocieties)
@limiter.shared_limit("60/minute", scope="public-api")
def api_list_my_societies(
    request: Request,
    account: APIKeyAccountDep,
    db: SessionDep,
    _: APIKeySocietiesReadPermissionDep,
    cursor: str | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
) -> PaginatedSocieties:
    return society_service.list_my_societies(db, account.id, cursor, limit)


@public_api_router.get("/societies/{society_id}", response_model=SocietyRead)
@limiter.shared_limit("60/minute", scope="public-api")
def api_get_society(
    request: Request,
    society_id: int,
    account: APIKeyAccountDep,
    db: SessionDep,
    _: APIKeySocietiesReadPermissionDep,
) -> SocietyRead:
    return society_service.get_society(db, society_id, account.id)


@public_api_router.post(
    "/societies",
    response_model=SocietyRead,
    status_code=status.HTTP_201_CREATED,
)
@limiter.shared_limit("60/minute", scope="public-api")
def api_create_society(
    request: Request,
    payload: SocietyCreate,
    account: APIKeyAccountDep,
    db: SessionDep,
    _: APIKeySocietiesCreatePermissionDep,
) -> SocietyRead:
    return society_service.create_society(db, account, payload)


@public_api_router.put("/societies/{society_id}", response_model=SocietyRead)
@limiter.shared_limit("60/minute", scope="public-api")
def api_update_society(
    request: Request,
    society_id: int,
    payload: SocietyUpdate,
    account: APIKeyAccountDep,
    db: SessionDep,
    _: APIKeySocietiesUpdatePermissionDep,
) -> SocietyRead:
    return society_service.update_society(db, society_id, account, payload)


@public_api_router.delete(
    "/societies/{society_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
@limiter.shared_limit("60/minute", scope="public-api")
def api_delete_society(
    request: Request,
    society_id: int,
    account: APIKeyAccountDep,
    db: SessionDep,
    _: APIKeySocietiesDeletePermissionDep,
) -> Response:
    society_service.delete_society(db, society_id, account)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@public_api_router.get(
    "/societies/{society_id}/members",
    response_model=PaginatedSocietyMembers,
)
@limiter.shared_limit("60/minute", scope="public-api")
def api_list_members(
    request: Request,
    society_id: int,
    account: APIKeyAccountDep,
    db: SessionDep,
    _: APIKeySocietiesReadPermissionDep,
    cursor: str | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
) -> PaginatedSocietyMembers:
    return society_service.list_members(db, society_id, account.id, cursor, limit)


@public_api_router.post(
    "/societies/{society_id}/join",
    response_model=SocietyMemberRead,
    status_code=status.HTTP_201_CREATED,
)
@limiter.shared_limit("60/minute", scope="public-api")
def api_join_society(
    request: Request,
    society_id: int,
    account: APIKeyAccountDep,
    db: SessionDep,
    _: APIKeySocietiesReadPermissionDep,
) -> SocietyMemberRead:
    return society_service.join_society(db, society_id, account.id)


@public_api_router.delete(
    "/societies/{society_id}/membership",
    status_code=status.HTTP_204_NO_CONTENT,
)
@limiter.shared_limit("60/minute", scope="public-api")
def api_leave_society(
    request: Request,
    society_id: int,
    account: APIKeyAccountDep,
    db: SessionDep,
    _: APIKeySocietiesReadPermissionDep,
) -> Response:
    society_service.leave_society(db, society_id, account.id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@public_api_router.post(
    "/societies/{society_id}/members",
    response_model=SocietyMemberRead,
    status_code=status.HTTP_201_CREATED,
)
@limiter.shared_limit("60/minute", scope="public-api")
def api_add_member(
    request: Request,
    society_id: int,
    payload: SocietyMemberAdd,
    account: APIKeyAccountDep,
    db: SessionDep,
    _: APIKeySocietiesUpdatePermissionDep,
) -> SocietyMemberRead:
    return society_service.add_member(db, society_id, account.id, payload)


@public_api_router.put(
    "/societies/{society_id}/members/{account_id}",
    response_model=SocietyMemberRead,
)
@limiter.shared_limit("60/minute", scope="public-api")
def api_update_member_role(
    request: Request,
    society_id: int,
    account_id: int,
    payload: SocietyMemberRoleUpdate,
    account: APIKeyAccountDep,
    db: SessionDep,
    _: APIKeySocietiesUpdatePermissionDep,
) -> SocietyMemberRead:
    return society_service.update_member_role(
        db,
        society_id,
        account_id,
        account.id,
        payload,
    )


@public_api_router.delete(
    "/societies/{society_id}/members/{account_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
@limiter.shared_limit("60/minute", scope="public-api")
def api_remove_member(
    request: Request,
    society_id: int,
    account_id: int,
    account: APIKeyAccountDep,
    db: SessionDep,
    _: APIKeySocietiesUpdatePermissionDep,
) -> Response:
    society_service.remove_member(db, society_id, account_id, account.id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@public_api_router.get(
    "/societies/{society_id}/posts",
    response_model=PaginatedPosts,
)
@limiter.shared_limit("60/minute", scope="public-api")
def api_list_society_posts(
    request: Request,
    society_id: int,
    account: APIKeyAccountDep,
    db: SessionDep,
    _: APIKeyPostsReadPermissionDep,
    cursor: str | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
) -> PaginatedPosts:
    return society_service.list_society_posts(db, society_id, account.id, cursor, limit)


@public_api_router.post(
    "/societies/{society_id}/posts",
    response_model=PostRead,
    status_code=status.HTTP_201_CREATED,
)
@limiter.shared_limit("60/minute", scope="public-api")
def api_create_society_post(
    request: Request,
    society_id: int,
    payload: Annotated[PostCreate, Form(media_type="multipart/form-data")],
    account: APIKeyAccountDep,
    db: SessionDep,
    _: APIKeyPostsCreatePermissionDep,
) -> PostRead:
    return society_service.create_society_post(db, society_id, account.id, payload)


@public_api_router.put(
    "/societies/{society_id}/posts/{post_id}",
    response_model=PostRead,
)
@limiter.shared_limit("60/minute", scope="public-api")
def api_update_society_post(
    request: Request,
    society_id: int,
    post_id: int,
    payload: SocietyPostUpdate,
    account: APIKeyAccountDep,
    db: SessionDep,
    _: APIKeyPostsCreatePermissionDep,
) -> PostRead:
    return society_service.update_society_post(
        db,
        society_id,
        post_id,
        account.id,
        payload,
    )


@public_api_router.delete(
    "/societies/{society_id}/posts/{post_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
@limiter.shared_limit("60/minute", scope="public-api")
def api_delete_society_post(
    request: Request,
    society_id: int,
    post_id: int,
    account: APIKeyAccountDep,
    db: SessionDep,
    _: APIKeyPostsDeletePermissionDep,
) -> Response:
    society_service.delete_society_post(db, society_id, post_id, account)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
