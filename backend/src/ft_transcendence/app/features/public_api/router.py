from typing import Annotated, Any

from fastapi import APIRouter, Form, Query, Request, Response, status
from fastapi.openapi.docs import get_redoc_html, get_swagger_ui_html
from fastapi.openapi.utils import get_openapi
from fastapi.responses import HTMLResponse, JSONResponse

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
from ft_transcendence.app.features.public_api.description import (
    COMMON_RESPONSES,
    PUBLIC_API_DESCRIPTION,
    PUBLIC_API_TITLE,
    PUBLIC_API_VERSION,
)
from ft_transcendence.app.features.public_api.service import (
    create_post,
    delete_post,
    get_post,
)
from ft_transcendence.app.features.societies import service as society_service
from ft_transcendence.app.features.societies.schema import (
    PaginatedSocieties,
    PaginatedSocietyMembers,
    SocietyCreate,
    SocietyMemberAdd,
    SocietyMemberRead,
    SocietyMemberRoleUpdate,
    SocietyRead,
    SocietyUpdate,
)

public_api_router = APIRouter(prefix="/api/v1", tags=["Public API"])
_public_openapi_schema: dict[str, Any] | None = None


def get_public_openapi_schema() -> dict[str, Any]:
    """Build and cache an OpenAPI schema scoped exclusively to /api/v1 routes."""
    global _public_openapi_schema
    if _public_openapi_schema is None:
        _public_openapi_schema = get_openapi(
            title=PUBLIC_API_TITLE,
            version=PUBLIC_API_VERSION,
            description=PUBLIC_API_DESCRIPTION,
            routes=public_api_router.routes,
        )
    return _public_openapi_schema


@public_api_router.get("/openapi.json", include_in_schema=False)
def public_api_openapi() -> JSONResponse:
    """Serve the isolated OpenAPI specification for the Public API."""
    return JSONResponse(get_public_openapi_schema())


@public_api_router.get("/docs", include_in_schema=False)
def public_api_swagger_ui() -> HTMLResponse:
    """Serve Swagger UI scoped exclusively to the Public API."""
    return get_swagger_ui_html(
        openapi_url="/api/v1/openapi.json",
        title="ft_transcendence Public API — Swagger UI",
    )


@public_api_router.get("/redoc", include_in_schema=False)
def public_api_redoc() -> HTMLResponse:
    """Serve ReDoc scoped exclusively to the Public API."""
    return get_redoc_html(
        openapi_url="/api/v1/openapi.json",
        title="ft_transcendence Public API — ReDoc",
    )


@public_api_router.get(
    "/posts",
    response_model=PaginatedPosts,
    summary="List key owner's posts",
    responses=COMMON_RESPONSES,
)
@limiter.shared_limit("60/minute", scope="public-api")
def list_posts(
    request: Request,
    api_key: APIKeyDep,
    db: SessionDep,
    _: APIKeyPostsReadPermissionDep,
    cursor: str | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
) -> PaginatedPosts:
    """Return cursor-paginated top-level posts authored by the API key owner."""
    return paginate_posts(
        db,
        repository.list_posts(api_key.account_id),
        api_key.account_id,
        cursor,
        limit,
    )


@public_api_router.get(
    "/posts/{post_id}",
    response_model=PostRead,
    summary="Get a post by ID",
    responses=COMMON_RESPONSES,
)
@limiter.shared_limit("60/minute", scope="public-api")
def read_post(
    request: Request,
    post_id: int,
    api_key: APIKeyDep,
    db: SessionDep,
    _: APIKeyPostsReadPermissionDep,
) -> PostRead:
    """Retrieve a single post owned by the API key account."""
    return get_post(db, api_key, post_id)


@public_api_router.post(
    "/posts",
    response_model=PostRead,
    status_code=status.HTTP_201_CREATED,
    summary="Create a post",
    responses=COMMON_RESPONSES,
)
@limiter.shared_limit("60/minute", scope="public-api")
def create_post_route(
    request: Request,
    payload: PostCreate,
    api_key: APIKeyDep,
    db: SessionDep,
    _: APIKeyPostsCreatePermissionDep,
) -> PostRead:
    """Create a new top-level post for the API key owner."""
    return create_post(db, api_key, payload)


@public_api_router.delete(
    "/posts/{post_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a post",
    responses=COMMON_RESPONSES,
)
@limiter.shared_limit("60/minute", scope="public-api")
def delete_post_route(
    request: Request,
    post_id: int,
    api_key: APIKeyDep,
    db: SessionDep,
    _: APIKeyPostsDeletePermissionDep,
) -> Response:
    """Delete a post owned by the API key account."""
    delete_post(db, api_key, post_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@public_api_router.get(
    "/societies",
    response_model=PaginatedSocieties,
    summary="Search public societies",
    responses=COMMON_RESPONSES,
)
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
    """List or search public societies with cursor pagination."""
    return society_service.list_societies(db, account.id, q, cursor, limit, public_only=True)


@public_api_router.get(
    "/me/societies",
    response_model=PaginatedSocieties,
    summary="List my societies",
    responses=COMMON_RESPONSES,
)
@limiter.shared_limit("60/minute", scope="public-api")
def api_list_my_societies(
    request: Request,
    account: APIKeyAccountDep,
    db: SessionDep,
    _: APIKeySocietiesReadPermissionDep,
    cursor: str | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
) -> PaginatedSocieties:
    """List societies the API key account belongs to."""
    return society_service.list_my_societies(db, account.id, cursor, limit)


@public_api_router.get(
    "/societies/{society_id}",
    response_model=SocietyRead,
    summary="Get a society by ID",
    responses=COMMON_RESPONSES,
)
@limiter.shared_limit("60/minute", scope="public-api")
def api_get_society(
    request: Request,
    society_id: int,
    account: APIKeyAccountDep,
    db: SessionDep,
    _: APIKeySocietiesReadPermissionDep,
) -> SocietyRead:
    """Retrieve society details (private societies require membership)."""
    return society_service.get_society(db, society_id, account.id)


@public_api_router.post(
    "/societies",
    response_model=SocietyRead,
    status_code=status.HTTP_201_CREATED,
    summary="Create a society",
    responses=COMMON_RESPONSES,
)
@limiter.shared_limit("60/minute", scope="public-api")
def api_create_society(
    request: Request,
    payload: SocietyCreate,
    account: APIKeyAccountDep,
    db: SessionDep,
    _: APIKeySocietiesCreatePermissionDep,
) -> SocietyRead:
    """Create a new society; the API key owner becomes the society owner."""
    return society_service.create_society(db, account, payload)


@public_api_router.put(
    "/societies/{society_id}",
    response_model=SocietyRead,
    summary="Update a society",
    responses=COMMON_RESPONSES,
)
@limiter.shared_limit("60/minute", scope="public-api")
def api_update_society(
    request: Request,
    society_id: int,
    payload: SocietyUpdate,
    account: APIKeyAccountDep,
    db: SessionDep,
    _: APIKeySocietiesUpdatePermissionDep,
) -> SocietyRead:
    """Edit a society as owner or moderator (only the owner can change visibility)."""
    return society_service.update_society(db, society_id, account, payload)


@public_api_router.delete(
    "/societies/{society_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a society",
    responses=COMMON_RESPONSES,
)
@limiter.shared_limit("60/minute", scope="public-api")
def api_delete_society(
    request: Request,
    society_id: int,
    account: APIKeyAccountDep,
    db: SessionDep,
    _: APIKeySocietiesDeletePermissionDep,
) -> Response:
    """Delete a society as its owner or a site admin."""
    society_service.delete_society(db, society_id, account)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@public_api_router.get(
    "/societies/{society_id}/members",
    response_model=PaginatedSocietyMembers,
    summary="List society members",
    responses=COMMON_RESPONSES,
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
    """List members and roles of a society."""
    return society_service.list_members(db, society_id, account.id, cursor, limit)


@public_api_router.post(
    "/societies/{society_id}/join",
    response_model=SocietyMemberRead,
    status_code=status.HTTP_201_CREATED,
    summary="Join a public society",
    responses=COMMON_RESPONSES,
)
@limiter.shared_limit("60/minute", scope="public-api")
def api_join_society(
    request: Request,
    society_id: int,
    account: APIKeyAccountDep,
    db: SessionDep,
    _: APIKeySocietiesReadPermissionDep,
) -> SocietyMemberRead:
    """Join a public society as a regular member."""
    return society_service.join_society(db, society_id, account.id)


@public_api_router.delete(
    "/societies/{society_id}/membership",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Leave a society",
    responses=COMMON_RESPONSES,
)
@limiter.shared_limit("60/minute", scope="public-api")
def api_leave_society(
    request: Request,
    society_id: int,
    account: APIKeyAccountDep,
    db: SessionDep,
    _: APIKeySocietiesReadPermissionDep,
) -> Response:
    """Leave a society (owners must transfer ownership or delete the society first)."""
    society_service.leave_society(db, society_id, account.id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@public_api_router.post(
    "/societies/{society_id}/members",
    response_model=SocietyMemberRead,
    status_code=status.HTTP_201_CREATED,
    summary="Add a society member",
    responses=COMMON_RESPONSES,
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
    """Add an account to a society as an owner or moderator."""
    return society_service.add_member(db, society_id, account.id, payload)


@public_api_router.put(
    "/societies/{society_id}/members/{account_id}",
    response_model=SocietyMemberRead,
    summary="Update a member's society role",
    responses=COMMON_RESPONSES,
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
    """Promote/demote a member or transfer society ownership (owner only)."""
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
    summary="Remove a society member",
    responses=COMMON_RESPONSES,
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
    """Remove a member from a society as an owner or moderator."""
    society_service.remove_member(db, society_id, account_id, account.id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@public_api_router.get(
    "/societies/{society_id}/posts",
    response_model=PaginatedPosts,
    summary="List society posts",
    responses=COMMON_RESPONSES,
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
    """List top-level posts inside a society."""
    return society_service.list_society_posts(db, society_id, account.id, cursor, limit)


@public_api_router.post(
    "/societies/{society_id}/posts",
    response_model=PostRead,
    status_code=status.HTTP_201_CREATED,
    summary="Create a society post",
    responses=COMMON_RESPONSES,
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
    """Publish a post inside a society (members only)."""
    return society_service.create_society_post(db, society_id, account.id, payload)


@public_api_router.delete(
    "/societies/{society_id}/posts/{post_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a society post",
    responses=COMMON_RESPONSES,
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
    """Delete a society post (author, society owner/moderator, or site admin)."""
    society_service.delete_society_post(db, society_id, post_id, account)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
