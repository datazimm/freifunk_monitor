# Freifunk Monitor

Home Assistant custom integration for monitoring selected Freifunk nodes across multiple communities.

> **Early development:** this first version is a foundation. It supports communities that publish a Meshviewer-compatible `nodes.json` endpoint. Community-directory discovery and additional API adapters are planned.

## Features

- Configure multiple Freifunk communities by name and public `nodes.json` URL.
- Fetch node inventories and select individual nodes by hostname / node ID.
- Create availability and client-count sensors for selected nodes.
- Publish GPS-based device tracker entities for Home Assistant's map, plus coordinates and community metadata on sensors.
- Poll every 5 minutes by default (configurable).

## Installation

### HACS (custom repository)

1. In HACS, open **Integrations**.
2. Open the menu and choose **Custom repositories**.
3. Add `https://github.com/datazimm/freifunk_monitor` as an **Integration**.
4. Install **Freifunk Monitor** and restart Home Assistant.

### Manual

Copy `custom_components/freifunk_monitor` into your Home Assistant `config/custom_components/` directory and restart.

## Configuration

1. Go to **Settings → Devices & services → Add integration**.
2. Search for **Freifunk Monitor**.
3. Enter a community name and its public Meshviewer `nodes.json` URL.
4. Search the node selector by city or hostname and select the nodes you want to monitor. Nodes with published coordinates also appear as map entities.

You can add multiple communities by adding the integration again. Each community is configured independently.

## Supported node data

The integration currently expects a Meshviewer-style JSON document with a top-level `nodes` array. Each entry should contain `node.nodeinfo.node_id`, `node.nodeinfo.hostname`, optional `node.nodeinfo.location.latitude/longitude`, `node.flags.online`, and optional `node.statistics.clients`.

## Development

Contributions and reports are welcome. Please include the community API format (without private credentials) when requesting support for another backend.
