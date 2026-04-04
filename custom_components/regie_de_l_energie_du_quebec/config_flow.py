import voluptuous as vol
from homeassistant import config_entries
from homeassistant.const import CONF_NAME
from homeassistant.helpers.selector import (
    LocationSelector,
    LocationSelectorConfig,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
)

from .const import DOMAIN, CONF_FUEL_TYPES, FUEL_CHOICES

class RegieEssenceConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        if user_input is not None:
            return self.async_create_entry(title=user_input[CONF_NAME], data=user_input)

        default_location = {
            "latitude": self.hass.config.latitude,
            "longitude": self.hass.config.longitude,
            "radius": 15000
        }

        data_schema = vol.Schema({
            vol.Required(CONF_NAME, default="My Area"): str,

            # This generates the interactive Map with a radius slider
            vol.Required("location", default=default_location): LocationSelector(
                LocationSelectorConfig(radius=True)
            ),

            # This generates a modern dropdown with checkboxes for fuel types
            vol.Required(CONF_FUEL_TYPES, default=["Régulier"]): SelectSelector(
                SelectSelectorConfig(
                    options=FUEL_CHOICES,
                    multiple=True,
                    mode=SelectSelectorMode.DROPDOWN
                )
            )
        })

        return self.async_show_form(
            step_id="user",
            data_schema=data_schema
        )
