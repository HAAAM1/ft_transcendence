import ipaddress
import maxminddb


DATABASE_PATH = "../data/geoip/dbip-city-lite-2026-12.mmdb"


def lookup_ip(ip_address: str):
    try:
        ip = ipaddress.ip_address(ip_address)
    except ValueError:
        return None

    with maxminddb.open_database(DATABASE_PATH) as reader:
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
    }


print(lookup_ip("8.8.8.8"))