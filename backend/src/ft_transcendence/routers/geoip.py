from fastapi import APIRouter, HTTPException, status
from sqlmodel import select

from ft_transcendence.dependencies import AuthenticatedSessionDep ,SessionDep
from ft_transcendence.models.session_location import SessionLocation
from ft_transcendence.services import geoip

geoip_router = APIRouter(
    prefix="/geoip",
    tags=["geoip"],
)


@geoip_router.get("/location")
def get_location(
    auth_session: AuthenticatedSessionDep,
    db: SessionDep,
):
    statement = select(SessionLocation)
    
    location = db.exec(statement).all()

    if location is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Location information not found",
        )

    return location