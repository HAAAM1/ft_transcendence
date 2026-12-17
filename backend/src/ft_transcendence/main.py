from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse

from ft_transcendence.database import (
    bootstrap_authorization,
    create_tables,
    get_session,
)

from ft_transcendence.routers.permissions import permission_router
from ft_transcendence.models.account import Account, AccountCreate
from ft_transcendence.models.profile import Profile
from ft_transcendence.routers.accounts import account_router
from ft_transcendence.routers.comments import comment_router
from ft_transcendence.routers.conversations import conversation_router
from ft_transcendence.routers.friendships import router as friendship_router
##from ft_transcendence.routers.messages import direct_router, message_router
from ft_transcendence.routers.post_likes import post_like_router
from ft_transcendence.routers.posts import account_post_router, post_router
from ft_transcendence.routers.profiles import profile_router, search_profile_router
from ft_transcendence.routers.replies import reply_router
from ft_transcendence.routers.sessions import session_router
from ft_transcendence.routers.bookmarks import post_bookmark_router
from ft_transcendence.routers.test_file_upload import file_upload

import asyncio
from ft_transcendence.SSE import hub
from ft_transcendence.routers.events import events_router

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


app = FastAPI(lifespan=lifespan, generate_unique_id_function=custom_generate_unique_id)

origins = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",  # Optional, good practice if you switch between localhost and IP
    "http://localhost:5173",
    "http://127.0.0.1:5173",  # Optional, good practice if you switch between localhost and IP
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(account_router)
app.include_router(profile_router)
app.include_router(session_router)
app.include_router(permission_router)
app.include_router(search_profile_router)
app.include_router(account_post_router)
app.include_router(post_router)
app.include_router(post_like_router)
app.include_router(comment_router)
app.include_router(reply_router)
app.include_router(post_bookmark_router)
app.include_router(friendship_router)
app.include_router(file_upload)
# app.include_router(conversation_router)
# app.include_router(direct_router)
# app.include_router(message_router)
# app.include_router(session_router)

app.include_router(events_router)


@app.get("/upload-test", include_in_schema=False)
def upload_test_page():
    return FileResponse(Path(__file__).parent / "static" / "upload.html")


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
