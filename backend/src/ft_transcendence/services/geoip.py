import ipaddress
import maxminddb
from pathlib import Path

DATABASE_PATH = Path(__file__).parent.parent  / "data/geoip/dbip-city-lite-2026-12.mmdb" 

reader = None 

def open_geoip_database():
    global reader

    reader = maxminddb.open_database(DATABASE_PATH)

def close_geoip_database():
    global reader

    if reader is not None:
        reader.close()
        reader = None

def lookup_ip(reader, ip_address: str) -> dict | None:
    try:
        ip = ipaddress.ip_address(ip_address)
    except ValueError:
        return None

    result = reader.get(str(ip))

    if ip.is_private or ip.is_loopback:
        return None

    if result is None:
        return None

    return {
        "city": result.get("city", {}).get("names", {}).get("en"),
        "country": result.get("country", {}).get("names", {}).get("en"),
        "country_code": result.get("country", {}).get("iso_code"),
        "latitude": result.get("location", {}).get("latitude"),
        "longitude": result.get("location", {}).get("longitude"),
        "timezone": result.get("location", {}).get("time_zone"),
    }

