"""Node client-count entities."""

from __future__ import annotations

from homeassistant.components.sensor import SensorEntity, SensorDeviceClass
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import CONF_COMMUNITY_NAME, CONF_SELECTED_NODES, DOMAIN
from .coordinator import FreifunkCoordinator


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities
) -> None:
    coordinator: FreifunkCoordinator = hass.data[DOMAIN][entry.entry_id]
    selected = entry.options.get(CONF_SELECTED_NODES, list(coordinator.data))
    async_add_entities(
        NodeClientsSensor(coordinator, entry.entry_id, entry.data[CONF_COMMUNITY_NAME], node_id)
        for node_id in selected
        if node_id in coordinator.data
    )


class NodeClientsSensor(CoordinatorEntity[FreifunkCoordinator], SensorEntity):
    """Represent the number of connected clients."""

    _attr_native_unit_of_measurement = "clients"
    _attr_icon = "mdi:account-multiple"

    def __init__(self, coordinator, entry_id, community, node_id):
        super().__init__(coordinator)
        self.node_id = node_id
        self._attr_unique_id = f"{entry_id}_{node_id}_clients"
        self._attr_name = f"{coordinator.data[node_id]['hostname']} clients"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, f"{entry_id}_{node_id}")},
            name=coordinator.data[node_id]["hostname"],
            manufacturer="Freifunk",
            model=community,
        )

    @property
    def native_value(self):
        return self.coordinator.data.get(self.node_id, {}).get("clients")

    @property
    def extra_state_attributes(self):
        node = self.coordinator.data.get(self.node_id, {})
        return {
            "community": self.coordinator.community_name,
            "node_id": self.node_id,
            "latitude": node.get("latitude"),
            "longitude": node.get("longitude"),
            "online": node.get("online"),
        }
