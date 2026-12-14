from fastapi import APIRouter, HTTPException, status

from ft_transcendence.services import geoip

geoip_router = APIRouter(
    prefix="/geoip",
    tags=["geoip"],
)


@geoip_router.get("/{ip_address}")
def get_ip_location(ip_address: str):
    result = geoip.lookup_ip(geoip.reader, ip_address)

    if result is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Location not found",
        )

    return result