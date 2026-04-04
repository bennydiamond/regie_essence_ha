import unicodedata
import re

def get_station_icon_path(brand: str) -> str | None:
    """Fuzzy matching of station brand name to icon"""
    if not brand or brand.lower() in ("aucun", "unknown"):
        return None

    normalized = unicodedata.normalize('NFKD', brand).encode('ASCII', 'ignore').decode('utf-8')
    normalized = re.sub(r'[^a-z0-9]', '', normalized.lower())

    supported_icons = {
        "belisle", "canadiantire", "costco", "couchetard", "crevier",
        "eko", "esso", "harnois", "irving", "mobil", "petrocanada",
        "petroplus", "petrot", "shell", "sonic", "ultramar"
    }

    if normalized in supported_icons:
        return f"/regie_icons/{normalized}.png"

    for icon in supported_icons:
        if icon in normalized or normalized in icon:
            return f"/regie_icons/{icon}.png"

    return None

def parse_price(price_str: str | None) -> float | None:
    """Clean and convert price data into float"""
    if not price_str:
        return None
    try:
        clean_value = re.sub(r'[^\d.]', '', str(price_str).replace(',', '.'))
        return float(clean_value)
    except (ValueError, TypeError):
        return None
