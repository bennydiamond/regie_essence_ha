import unicodedata
import re

def get_station_icon_path(brand: str) -> str | None:
    """Fuzzy match du nom de la bannière vers le fichier PNG correspondant."""
    if not brand or brand.lower() in ("aucun", "unknown"):
        return None

    # Enlève les accents (ex: Pétro-T -> Petro-T)
    normalized = unicodedata.normalize('NFKD', brand).encode('ASCII', 'ignore').decode('utf-8')
    # Met en minuscules et supprime tout ce qui n'est pas alphanumérique (Petro-T -> petrot)
    normalized = re.sub(r'[^a-z0-9]', '', normalized.lower())

    supported_icons = {
        "belisle", "canadiantire", "costco", "couchetard", "crevier",
        "eko", "esso", "harnois", "irving", "mobil", "petrocanada",
        "petroplus", "petrot", "shell", "sonic", "ultramar"
    }

    # Correspondance exacte après nettoyage
    if normalized in supported_icons:
        return f"/regie_icons/{normalized}.png"

    # Fuzzy Fallback: Si le nom nettoyé contient le nom du fichier (ou vice-versa)
    for icon in supported_icons:
        if icon in normalized or normalized in icon:
            return f"/regie_icons/{icon}.png"

    return None
