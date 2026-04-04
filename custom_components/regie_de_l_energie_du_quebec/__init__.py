import logging
import gzip
import json
from datetime import timedelta

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.util.location import distance
from homeassistant.const import Platform
from homeassistant.components.http import StaticPathConfig

from .const import DOMAIN, CONF_FUEL_TYPES

_LOGGER = logging.getLogger(__name__)
PLATFORMS = [Platform.SENSOR, Platform.BINARY_SENSOR]

async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    hass.data.setdefault(DOMAIN, {})

    await hass.http.async_register_static_paths([
        StaticPathConfig(
            "/regie_icons",
            hass.config.path("custom_components/regie_de_l_energie_du_quebec/station_icons"),
            True
        )
    ])

    async def async_update_data():
        session = async_get_clientsession(hass)

        # Point to the specific .gz file
        async with session.get("https://regieessencequebec.ca/stations.geojson.gz") as resp:
            raw_data = await resp.read()

        # Robust GZIP decompression in case server headers don't handle it natively
        try:
            decompressed = gzip.decompress(raw_data)
            data = json.loads(decompressed)
        except (OSError, gzip.BadGzipFile):
            # Fallback just in case the file is not actually compressed
            data = json.loads(raw_data)

        matched_stations = {}

        # Extract map selector values
        location = entry.data["location"]
        lat_center = location["latitude"]
        lon_center = location["longitude"]
        radius_m = location["radius"] # Map selector provides radius in meters natively
        fuels = entry.data[CONF_FUEL_TYPES]

        for feature in data.get("features", []):
            coords = feature["geometry"]["coordinates"]

            # GeoJSON specification is strictly [longitude, latitude]
            lon = coords[0]
            lat = coords[1]
            props = feature["properties"]

            # Distance calculation function requires (lat1, lon1, lat2, lon2)
            dist = distance(lat, lon, lat_center, lon_center)

            if dist is not None and dist <= radius_m:
                station_id = f"{lat}_{lon}"
                if station_id not in matched_stations:
                    matched_stations[station_id] = {
                        "lat": lat,
                        "lon": lon,
                        "properties": props,
                        "requested_fuels": set(fuels)
                    }
        return matched_stations

    coordinator = DataUpdateCoordinator(
        hass,
        _LOGGER,
        name=f"Regie Essence {entry.title}",
        update_method=async_update_data,
        update_interval=timedelta(minutes=30),
    )

    await coordinator.async_config_entry_first_refresh()
    hass.data[DOMAIN][entry.entry_id] = coordinator

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True

async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        hass.data[DOMAIN].pop(entry.entry_id)
    return unload_ok
