import logging
from datetime import timedelta

from homeassistant.const import CONF_PASSWORD, CONF_USERNAME, Platform
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import Cloud

DOMAIN = "hicomfort_k100"
PLATFORMS = [Platform.SENSOR]
LOGGER = logging.getLogger(__name__)


async def async_setup_entry(hass, entry):
    client = await hass.async_add_executor_job(
        Cloud, entry.data[CONF_USERNAME], entry.data[CONF_PASSWORD]
    )

    async def update():
        try:
            return await hass.async_add_executor_job(client.read)
        except Exception as exc:
            raise UpdateFailed(f"Hi, Comfort cloud request failed ({type(exc).__name__})") from None

    coordinator = DataUpdateCoordinator(
        hass, LOGGER, name=DOMAIN, config_entry=entry,
        update_method=update, update_interval=timedelta(minutes=5),
    )
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass, entry):
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
