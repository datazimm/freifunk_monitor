"""Freifunk Monitor integration setup."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import aiohttp_client

from .api import MeshviewerClient
from .const import (
    CONF_COMMUNITY_NAME,
    CONF_NODES_URL,
    CONF_SCAN_INTERVAL,
    DEFAULT_SCAN_INTERVAL,
    DOMAIN,
    PLATFORMS,
)
from .coordinator import FreifunkCoordinator

PLATFORM_TYPES = [Platform.SENSOR, Platform.BINARY_SENSOR]


async def async_setup(hass: HomeAssistant, config: dict) -> bool:
    """Set up integration via config entries only."""
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up a community."""
    session = aiohttp_client.async_get_clientsession(hass)
    client = MeshviewerClient(session, entry.data[CONF_NODES_URL])
    coordinator = FreifunkCoordinator(
        hass,
        client,
        entry.data[CONF_COMMUNITY_NAME],
        entry.options.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL),
    )
    await coordinator.async_config_entry_first_refresh()
    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORM_TYPES)
    entry.async_on_unload(entry.add_update_listener(_async_update_listener))
    return True


async def _async_update_listener(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Reload when options change."""
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a community."""
    if unload_ok := await hass.config_entries.async_unload_platforms(entry, PLATFORM_TYPES):
        hass.data[DOMAIN].pop(entry.entry_id)
    return unload_ok
