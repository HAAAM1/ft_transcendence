from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.routing import APIRoute
from fastapi.responses import FileResponse
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from ft_transcendence.app.core.database import (
    bootstrap_authorization,
    create_tables,
    get_session,
)
from ft_transcendence.app.features import registry as _model_registry  # noqa: F401
from ft_transcendence.app.features.auth.model import ExternalIdentity
from ft_transcendence.app.features.authorization.router import permission_router
from ft_transcendence.app.features.accounts.model import Account
from ft_transcendence.app.features.accounts.schema import AccountCreate
from ft_transcendence.app.features.profiles.model import Profile
from ft_transcendence.app.features.analytics.router import analytics_router
from ft_transcendence.app.features.accounts.router import account_router
from ft_transcendence.app.features.profiles.router import (
    profile_router,
    search_profile_router,
)
from ft_transcendence.app.features.comments.router import comment_router
from ft_transcendence.app.features.messages.router import (
    conversation_router,
    direct_router,
    message_router,
)
from ft_transcendence.app.features.friends.router import router as friendship_router
from ft_transcendence.app.features.likes.router import (
    liked_posts_router,
    post_like_router,
)
from ft_transcendence.app.features.posts.router import account_post_router, post_router
from ft_transcendence.app.features.feed.router import feed_router
from ft_transcendence.app.features.auth.router import session_router
from ft_transcendence.app.features.bookmarks.router import (
    bookmark_router,
    post_bookmark_router,
)
from ft_transcendence.app.features.api_keys.router import api_key_router
from ft_transcendence.app.features.public_api.router import public_api_router
from ft_transcendence.app.features.societies.router import society_router
from ft_transcendence.app.common.rate_limit import limiter

import asyncio
from ft_transcendence.app.features.events.hub import hub
from ft_transcendence.app.features.events.router import events_router
from ft_transcendence.app.features.notifications.router import notification_router

@asynccontextmanager
async def lifespan(_: FastAPI):
    hub.bind_loop(asyncio.get_running_loop())
    create_tables()
    with get_session() as session:
        bootstrap_authorization(session)
    yield

from fastapi.middleware.cors import CORSMiddleware


def custom_generate_unique_id(route: APIRoute) -> str:
    return route.name


app = FastAPI(
    lifespan=lifespan,
    generate_unique_id_function=custom_generate_unique_id
)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

origins = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(account_router)
app.include_router(analytics_router)
app.include_router(profile_router)
app.include_router(session_router)
app.include_router(permission_router)
app.include_router(search_profile_router)
app.include_router(account_post_router)
app.include_router(feed_router)
app.include_router(liked_posts_router)
app.include_router(post_router)
app.include_router(post_like_router)
app.include_router(comment_router)
app.include_router(post_bookmark_router)
app.include_router(bookmark_router)
app.include_router(friendship_router)
app.include_router(api_key_router)
app.include_router(public_api_router)
app.include_router(society_router)
app.include_router(conversation_router)
app.include_router(direct_router)
app.include_router(message_router)


app.include_router(events_router)
app.include_router(notification_router)


def create_account():
    """
        a demo on how to create an account  
    """
    with get_session() as session:
        profile = Profile(
            display_name="Johnathan Smithson",
        )
        validated_data = AccountCreate(
            email="john.doe@example.com", 
            password="supersecretpassword123"
        )

        user = Account(
            **validated_data.model_dump(exclude={"password"}),
            password_hash="hashed_password_string",
            profile=profile
        )
        session.add(user)
        session.commit()
        session.refresh(user)
        print(user)

def main():
    create_tables()

if __name__ == "__main__":
    main()
