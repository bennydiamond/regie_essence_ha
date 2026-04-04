from homeassistant.components.binary_sensor import BinarySensorEntity
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from .const import DOMAIN
from .utils import get_station_icon_path
import urllib.parse

async def async_setup_entry(hass, entry, async_add_entities):
    coordinator = hass.data[DOMAIN][entry.entry_id]
    sensors = []

    for station_id, station_data in coordinator.data.items():
        sensors.append(RegieEssenceStatus(coordinator, station_id, entry.entry_id))

        for price_info in station_data["properties"].get("Prices", []):
            gas_type = price_info["GasType"]
            if gas_type in station_data["requested_fuels"]:
                sensors.append(RegieEssenceAvailability(coordinator, station_id, gas_type, entry.entry_id))

    async_add_entities(sensors)

class RegieEssenceStatus(CoordinatorEntity, BinarySensorEntity):
    def __init__(self, coordinator, station_id, entry_id):
        super().__init__(coordinator)
        self.station_id = station_id

        station = self.coordinator.data[self.station_id]
        brand = station["properties"].get("brand", "Unknown")
        address = station["properties"].get("Address", "Unknown Address")
        postal_code = station["properties"].get("PostalCode", "")
        station_name = station["properties"].get("Name", "Station")
        lat = station["lat"]
        lon = station["lon"]

        self._attr_name = "Station in Operation" # Or "Station en fonction" for French
        self._attr_unique_id = f"status_{entry_id}_{station_id}"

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
    def is_on(self):
        """Returns True only if the station is 'En opération'."""
        station = self.coordinator.data.get(self.station_id)
        if station:
            status = station["properties"].get("Status", "")
            return status == "En opération"
        return False

    @property
    def icon(self):
        if self.is_on:
            return "mdi:store-check"
        return "mdi:store-remove"

    @property
    def entity_picture(self):
        """Affiche le logo de la station, ou None pour retomber sur l'icône MDI."""
        station = self.coordinator.data.get(self.station_id)
        if station:
            brand = station["properties"].get("brand", "")
            return get_station_icon_path(brand)
        return None


class RegieEssenceAvailability(CoordinatorEntity, BinarySensorEntity):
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

        self._attr_name = f"{gas_type} Available"
        self._attr_unique_id = f"avail_{entry_id}_{station_id}_{gas_type}"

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
    def is_on(self):
        station = self.coordinator.data.get(self.station_id)
        if station:
            for price_info in station["properties"].get("Prices", []):
                if price_info["GasType"] == self.gas_type:
                    return price_info.get("IsAvailable", False)
        return False

    @property
    def icon(self):
        if self.is_on:
            return "mdi:gas-station"
        return "mdi:gas-station-off"

    @property
    def entity_picture(self):
        """Affiche le logo de la station, ou None pour retomber sur l'icône MDI."""
        station = self.coordinator.data.get(self.station_id)
        if station:
            brand = station["properties"].get("brand", "")
            return get_station_icon_path(brand)
        return None
