"""Data update coordinator."""

from __future__ import annotations

from datetime import timedelta
import logging
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import FreifunkApiError, MeshviewerClient
from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)


class FreifunkCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Coordinate updates for one configured community."""

    def __init__(
        self,
        hass: HomeAssistant,
        client: MeshviewerClient,
        community_name: str,
        scan_interval: int,
    ) -> None:
        self.client = client
        self.community_name = community_name
        super().__init__(
            hass,
            _LOGGER,
            name=f"{DOMAIN}_{community_name}",
            update_interval=timedelta(minutes=scan_interval),
        )

    async def _async_update_data(self) -> dict[str, Any]:
        try:
            nodes = await self.client.async_get_nodes()
        except FreifunkApiError as err:
            raise UpdateFailed(str(err)) from err
        return {node["id"]: node for node in nodes}
