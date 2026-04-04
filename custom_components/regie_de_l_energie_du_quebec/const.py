from homeassistant.const import Platform

DOMAIN = "regie_de_l_energie_du_quebec"
CONF_FUEL_TYPES = "fuel_types"

PLATFORMS = [Platform.SENSOR, Platform.BINARY_SENSOR]

GEOJSON_URL = "https://regieessencequebec.ca/stations.geojson.gz"
UPDATE_INTERVAL_MINUTES = 30

UNIT_CENTS_PER_LITER = "¢/L"
STATUS_OPERATIONAL = "En opération"

MAPS_BASE_URL = "https://www.google.com/maps/search/?api=1&query={}"

FUEL_CHOICES = [
    "Régulier",
    "Super",
    "Diesel"
]
