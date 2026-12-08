"""Meshviewer API client."""

from __future__ import annotations

import asyncio
from typing import Any
from urllib.parse import urlparse

import aiohttp


class FreifunkApiError(Exception):
    """Raised when a community API cannot be read or parsed."""


def validate_nodes_url(url: str) -> str:
    """Validate and normalize a public HTTP(S) nodes.json URL."""
    parsed = urlparse(url.strip())
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise ValueError("Bitte eine gültige HTTP- oder HTTPS-URL angeben.")
    return url.strip()


class MeshviewerClient:
    """Read a Meshviewer-compatible nodes.json endpoint."""

    def __init__(self, session: aiohttp.ClientSession, url: str) -> None:
        self._session = session
        self._url = validate_nodes_url(url)

    async def async_get_nodes(self) -> list[dict[str, Any]]:
        """Return normalized node records."""
        try:
            async with asyncio.timeout(20):
                async with self._session.get(self._url) as response:
                    response.raise_for_status()
                    payload = await response.json(content_type=None)
        except (aiohttp.ClientError, TimeoutError, ValueError) as err:
            raise FreifunkApiError(f"Fehler beim Abrufen von {self._url}: {err}") from err

        if not isinstance(payload, dict) or not isinstance(payload.get("nodes"), list):
            raise FreifunkApiError("Die Antwort enthält kein gültiges Meshviewer-Format (nodes-Array).")

        nodes: list[dict[str, Any]] = []
        for item in payload["nodes"]:
            if not isinstance(item, dict):
                continue
            node = item.get("node") if isinstance(item.get("node"), dict) else item
            info = node.get("nodeinfo") if isinstance(node.get("nodeinfo"), dict) else {}
            location = info.get("location") if isinstance(info.get("location"), dict) else {}
            flags = node.get("flags") if isinstance(node.get("flags"), dict) else {}
            stats = node.get("statistics") if isinstance(node.get("statistics"), dict) else {}
            software = info.get("software") if isinstance(info.get("software"), dict) else {}
            firmware = software.get("firmware")
            firmware_name = firmware.get("name") if isinstance(firmware, dict) else None
            node_id = info.get("node_id") or item.get("id")
            hostname = info.get("hostname") or item.get("hostname") or node_id
            if not node_id:
                continue
            nodes.append({
                "id": str(node_id),
                "hostname": str(hostname or node_id),
                "online": bool(flags.get("online", False)),
                "clients": stats.get("clients"),
                "latitude": location.get("latitude"),
                "longitude": location.get("longitude"),
                "city": location.get("city"),
                "last_seen": node.get("lastseen") or node.get("last_seen"),
                "hardware": info.get("hardware"),
                "firmware": firmware_name,
            })
        return nodes
