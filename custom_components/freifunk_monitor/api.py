"""Meshviewer API client supporting legacy and compact Meshviewer JSON."""

from __future__ import annotations

import asyncio
from typing import Any
from urllib.parse import urlparse

import aiohttp


class FreifunkApiError(Exception):
    """Raised when a community API cannot be read or parsed."""


def validate_nodes_url(url: str) -> str:
    """Validate and normalize a public HTTP(S) nodes.json or meshviewer.json URL."""
    parsed = urlparse(url.strip())
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise ValueError("Bitte eine gültige HTTP- oder HTTPS-URL angeben.")
    return url.strip()


def _as_dict(value: Any) -> dict[str, Any]:
    """Return a dictionary or an empty dictionary."""
    return value if isinstance(value, dict) else {}


def _first_not_none(*values: Any) -> Any:
    """Return the first value that is not None."""
    return next((value for value in values if value is not None), None)


class MeshviewerClient:
    """Read legacy nodes.json and compact meshviewer.json endpoints."""

    def __init__(self, session: aiohttp.ClientSession, url: str) -> None:
        self._session = session
        self._url = validate_nodes_url(url)

    async def async_get_nodes(self) -> list[dict[str, Any]]:
        """Return normalized node records from a Meshviewer JSON document."""
        try:
            async with asyncio.timeout(20):
                async with self._session.get(self._url) as response:
                    response.raise_for_status()
                    payload = await response.json(content_type=None)
        except (aiohttp.ClientError, TimeoutError, ValueError) as err:
            raise FreifunkApiError(f"Fehler beim Abrufen von {self._url}: {err}") from err

        if not isinstance(payload, dict) or not isinstance(payload.get("nodes"), list):
            raise FreifunkApiError(
                "Die Antwort enthält kein gültiges Meshviewer-Format (nodes-Array)."
            )

        nodes: list[dict[str, Any]] = []
        for item in payload["nodes"]:
            if not isinstance(item, dict):
                continue

            # Legacy nodes.json commonly wraps nodeinfo/flags/statistics in "node".
            # Compact meshviewer.json (used by Freifunk Aachen) stores fields flat.
            node = _as_dict(item.get("node")) or item
            info = _as_dict(node.get("nodeinfo"))
            flags = _as_dict(node.get("flags"))
            stats = _as_dict(node.get("statistics"))
            location = _as_dict(info.get("location")) or _as_dict(node.get("location"))
            software = _as_dict(info.get("software"))
            firmware = _as_dict(software.get("firmware")) or _as_dict(node.get("firmware"))

            node_id = _first_not_none(info.get("node_id"), node.get("node_id"), item.get("id"))
            if not node_id:
                continue

            hostname = _first_not_none(
                info.get("hostname"), node.get("hostname"), item.get("hostname"), node_id
            )
            online = _first_not_none(flags.get("online"), node.get("is_online"), False)
            clients = _first_not_none(stats.get("clients"), node.get("clients"))
            latitude = _first_not_none(location.get("latitude"), location.get("lat"))
            longitude = _first_not_none(location.get("longitude"), location.get("lon"))
            city = _first_not_none(location.get("city"), node.get("city"))

            nodes.append({
                "id": str(node_id),
                "hostname": str(hostname),
                "online": bool(online),
                "clients": clients,
                "latitude": latitude,
                "longitude": longitude,
                "city": city,
                "last_seen": _first_not_none(
                    node.get("lastseen"), node.get("last_seen"), node.get("lastseen")
                ),
                "hardware": _first_not_none(
                    info.get("hardware"), node.get("model"), node.get("hardware")
                ),
                "firmware": _first_not_none(
                    firmware.get("release"), firmware.get("name"), node.get("firmware")
                ),
                "is_gateway": _first_not_none(node.get("is_gateway"), flags.get("gateway")),
                "domain": node.get("domain"),
            })

        return nodes
