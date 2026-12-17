import ipaddress
import maxminddb
from pathlib import Path
from urllib.request import urlopen
import requests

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

    if ip.is_private:
        try:
            response = requests.get("https://api.ipify.org", timeout=5)
            response.raise_for_status()
            ip = ipaddress.ip_address(response.text.strip())
        except (requests.RequestException, ValueError):
            return None

    result = reader.get(str(ip))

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