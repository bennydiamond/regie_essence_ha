from homeassistant.components.sensor import SensorEntity, SensorStateClass
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from .const import DOMAIN
from .utils import get_station_icon_path
import urllib.parse

async def async_setup_entry(hass, entry, async_add_entities):
    coordinator = hass.data[DOMAIN][entry.entry_id]
    sensors = []

    for station_id, station_data in coordinator.data.items():
        for price_info in station_data["properties"].get("Prices", []):
            gas_type = price_info["GasType"]
            if gas_type in station_data["requested_fuels"]:
                sensors.append(RegieEssenceSensor(coordinator, station_id, gas_type, entry.entry_id))

    async_add_entities(sensors)

class RegieEssenceSensor(CoordinatorEntity, SensorEntity):
    def __init__(self, coordinator, station_id, gas_type, entry_id):
        super().__init__(coordinator)
        self.station_id = station_id
        self.gas_type = gas_type

        station = self.coordinator.data[self.station_id]
        brand = station["properties"].get("brand", "Unknown")
        address = station["properties"].get("Address", "Unknown Address")
        postal_code = station["properties"].get("PostalCode", "")
        station_name = station["properties"].get("Name", "Station")
        lat = station["lat"]
        lon = station["lon"]

        self._attr_name = f"{gas_type}"
        self._attr_unique_id = f"price_{entry_id}_{station_id}_{gas_type}"
        self._attr_native_unit_of_measurement = "¢/L"
        self._attr_state_class = SensorStateClass.MEASUREMENT

        search_name = brand if brand not in ("Aucun", "Unknown") else station_name
        map_query = f"{search_name} {address}"
        encoded_query = urllib.parse.quote_plus(map_query)

        self._attr_device_info = {
            "identifiers": {(DOMAIN, station_id)},
            "name": station_name,
            "manufacturer": brand,
            "model": f"{address}, {postal_code}".strip(", "),
            # Use the Google Maps Search API format
            "configuration_url": f"https://www.google.com/maps/search/?api=1&query={encoded_query}"
        }

    @property
    def native_value(self):
        station = self.coordinator.data.get(self.station_id)
        if station:
            for price_info in station["properties"].get("Prices", []):
                if price_info["GasType"] == self.gas_type:
                    try:
                        return float(price_info["Price"].replace("¢", "").strip())
                    except (ValueError, AttributeError):
                        return None
        return None

    @property
    def icon(self):
        return "mdi:gas-station-in-use"

    @property
    def extra_state_attributes(self):
        station = self.coordinator.data.get(self.station_id)
        if station:
            props = station["properties"]
            return {
                "latitude": station["lat"],
                "longitude": station["lon"],
                "address": props.get("Address"),
                "status": props.get("Status")
            }
        return {}

    @property
    def entity_picture(self):
        """Affiche le logo de la station, ou None pour retomber sur l'icône MDI."""
        station = self.coordinator.data.get(self.station_id)
        if station:
            brand = station["properties"].get("brand", "")
            return get_station_icon_path(brand)
        return None
