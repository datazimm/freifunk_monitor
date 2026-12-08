"""Node availability entities."""

from __future__ import annotations

from homeassistant.components.binary_sensor import BinarySensorEntity, BinarySensorDeviceClass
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
        NodeOnlineSensor(coordinator, entry.entry_id, entry.data[CONF_COMMUNITY_NAME], node_id)
        for node_id in selected
        if node_id in coordinator.data
    )


class NodeOnlineSensor(CoordinatorEntity[FreifunkCoordinator], BinarySensorEntity):
    """Represent whether a node is online."""

    _attr_device_class = BinarySensorDeviceClass.CONNECTIVITY

    def __init__(self, coordinator, entry_id, community, node_id):
        super().__init__(coordinator)
        self.node_id = node_id
        self.community = community
        self._attr_unique_id = f"{entry_id}_{node_id}_online"
        self._attr_name = f"{coordinator.data[node_id]['hostname']} online"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, f"{entry_id}_{node_id}")},
            name=coordinator.data[node_id]["hostname"],
            manufacturer="Freifunk",
            model=community,
        )

    @property
    def is_on(self):
        return self.coordinator.data.get(self.node_id, {}).get("online", False)

    @property
    def extra_state_attributes(self):
        node = self.coordinator.data.get(self.node_id, {})
        return {
            "community": self.community,
            "node_id": self.node_id,
            "latitude": node.get("latitude"),
            "longitude": node.get("longitude"),
            "last_seen": node.get("last_seen"),
            "hardware": node.get("hardware"),
            "firmware": node.get("firmware"),
        }
