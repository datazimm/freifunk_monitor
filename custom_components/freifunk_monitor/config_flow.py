"""Config flow for Freifunk Monitor."""

from __future__ import annotations

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.helpers import (
    aiohttp_client,
    device_registry as dr,
    entity_registry as er,
    selector,
)

from .api import FreifunkApiError, MeshviewerClient, validate_nodes_url
from .const import (
    CONF_COMMUNITY_NAME,
    CONF_NODES_URL,
    CONF_SCAN_INTERVAL,
    CONF_SELECTED_NODES,
    DEFAULT_SCAN_INTERVAL,
    DOMAIN,
    MAX_SCAN_INTERVAL,
    MIN_SCAN_INTERVAL,
)


def _node_choices(nodes):
    """Build readable selector labels for nodes."""
    return [
        {
            "value": node_id,
            "label": (
                f"{node.get('city')} · {node.get('hostname')} ({node_id})"
                if node.get("city")
                else f"{node.get('hostname', node_id)} ({node_id})"
            ),
        }
        for node_id, node in nodes.items()
    ]


class FreifunkMonitorConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow."""

    VERSION = 1

    async def async_step_user(self, user_input=None):
        errors = {}
        if user_input is not None:
            try:
                url = validate_nodes_url(user_input[CONF_NODES_URL])
                client = MeshviewerClient(aiohttp_client.async_get_clientsession(self.hass), url)
                nodes = await client.async_get_nodes()
            except (ValueError, FreifunkApiError):
                errors["base"] = "cannot_connect"
            else:
                if not nodes:
                    errors["base"] = "no_nodes"
                else:
                    await self.async_set_unique_id(url.lower())
                    self._abort_if_unique_id_configured()
                    self._community = user_input[CONF_COMMUNITY_NAME].strip()
                    self._url = url
                    self._nodes = nodes
                    return await self.async_step_select_nodes()

        schema = vol.Schema({
            vol.Required(CONF_COMMUNITY_NAME): str,
            vol.Required(CONF_NODES_URL): str,
        })
        return self.async_show_form(step_id="user", data_schema=schema, errors=errors)

    async def async_step_select_nodes(self, user_input=None):
        if user_input is not None:
            return self.async_create_entry(
                title=self._community,
                data={
                    CONF_COMMUNITY_NAME: self._community,
                    CONF_NODES_URL: self._url,
                },
                options={
                    CONF_SELECTED_NODES: user_input[CONF_SELECTED_NODES],
                    CONF_SCAN_INTERVAL: DEFAULT_SCAN_INTERVAL,
                },
            )

        choices = {
            node["id"]: (
                f'{node["city"]} · {node["hostname"]} ({node["id"]})'
                if node.get("city")
                else f'{node["hostname"]} ({node["id"]})'
            )
            for node in self._nodes
        }
        schema = vol.Schema({
            vol.Required(CONF_SELECTED_NODES): selector.SelectSelector(
                selector.SelectSelectorConfig(
                    options=[
                        {"value": key, "label": label}
                        for key, label in choices.items()
                    ],
                    multiple=True,
                    mode=selector.SelectSelectorMode.DROPDOWN,
                )
            )
        })
        return self.async_show_form(step_id="select_nodes", data_schema=schema)

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        """Create the options flow."""
        return FreifunkOptionsFlow()


class FreifunkOptionsFlow(config_entries.OptionsFlow):
    """Manage polling and selected nodes."""

    async def async_step_init(self, user_input=None):
        if user_input is not None:
            selected = set(user_input.get(CONF_SELECTED_NODES, []))
            entry_id = self.config_entry.entry_id
            entity_registry = er.async_get(self.hass)
            device_registry = dr.async_get(self.hass)
            coordinator = self.hass.data[DOMAIN][entry_id]
            all_node_ids = set(coordinator.data)

            # Remove entities and devices for every node that was deselected.
            for node_id in all_node_ids - selected:
                node_identifier = f"{entry_id}_{node_id}"
                stale_unique_ids = {
                    f"{node_identifier}_clients",
                    f"{node_identifier}_online",
                    f"{node_identifier}_location",
                }
                device_ids = set()

                for entity_entry in er.async_entries_for_config_entry(
                    entity_registry, entry_id
                ):
                    if entity_entry.unique_id in stale_unique_ids:
                        if entity_entry.device_id:
                            device_ids.add(entity_entry.device_id)
                        entity_registry.async_remove(entity_entry.entity_id)

                device = device_registry.async_get_device(
                    identifiers={(DOMAIN, node_identifier)}
                )
                if device is not None:
                    device_ids.add(device.id)

                for device_id in device_ids:
                    device_registry.async_remove_device(device_id)

            return self.async_create_entry(
                title="",
                data={
                    CONF_SELECTED_NODES: list(selected),
                    CONF_SCAN_INTERVAL: user_input[CONF_SCAN_INTERVAL],
                },
            )

        current = self.config_entry.options
        coordinator = self.hass.data[DOMAIN][self.config_entry.entry_id]
        choices = _node_choices(coordinator.data)
        schema = vol.Schema({
            vol.Optional(
                CONF_SELECTED_NODES,
                default=current.get(CONF_SELECTED_NODES, list(coordinator.data)),
            ): selector.SelectSelector(
                selector.SelectSelectorConfig(
                    options=choices,
                    multiple=True,
                    mode=selector.SelectSelectorMode.DROPDOWN,
                )
            ),
            vol.Required(
                CONF_SCAN_INTERVAL,
                default=current.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL),
            ): vol.All(
                vol.Coerce(int),
                vol.Range(min=MIN_SCAN_INTERVAL, max=MAX_SCAN_INTERVAL),
            ),
        })
        return self.async_show_form(step_id="init", data_schema=schema)
