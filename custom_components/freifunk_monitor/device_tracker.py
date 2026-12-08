"""Map-compatible node location entities."""

from __future__ import annotations

from homeassistant.components.device_tracker import SourceType, TrackerEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import CONF_COMMUNITY_NAME, CONF_SELECTED_NODES, DOMAIN
from .coordinator import FreifunkCoordinator


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities
) -> None:
    """Set up map entities for selected nodes with known coordinates."""
    coordinator: FreifunkCoordinator = hass.data[DOMAIN][entry.entry_id]
    selected = entry.options.get(CONF_SELECTED_NODES, list(coordinator.data))
    async_add_entities(
        NodeTracker(coordinator, entry.entry_id, entry.data[CONF_COMMUNITY_NAME], node_id)
        for node_id in selected
        if node_id in coordinator.data
        and coordinator.data[node_id].get("latitude") is not None
        and coordinator.data[node_id].get("longitude") is not None
    )


class NodeTracker(CoordinatorEntity[FreifunkCoordinator], TrackerEntity):
    """Represent a Freifunk node on Home Assistant maps."""

    _attr_source_type = SourceType.GPS

    def __init__(self, coordinator, entry_id, community, node_id):
        super().__init__(coordinator)
        self.node_id = node_id
        self._attr_unique_id = f"{entry_id}_{node_id}_location"
        self._attr_name = f"{coordinator.data[node_id]['hostname']} location"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, f"{entry_id}_{node_id}")},
            name=coordinator.data[node_id]["hostname"],
            manufacturer="Freifunk",
            model=community,
        )

    @property
    def latitude(self):
        return self.coordinator.data.get(self.node_id, {}).get("latitude")

    @property
    def longitude(self):
        return self.coordinator.data.get(self.node_id, {}).get("longitude")

    @property
    def is_connected(self):
        return self.coordinator.data.get(self.node_id, {}).get("online", False)

    @property
    def extra_state_attributes(self):
        node = self.coordinator.data.get(self.node_id, {})
        return {
            "community": self.coordinator.community_name,
            "node_id": self.node_id,
            "hostname": node.get("hostname"),
            "city": node.get("city"),
            "clients": node.get("clients"),
        }
