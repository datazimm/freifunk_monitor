# Freifunk Monitor

Home Assistant custom integration for monitoring selected Freifunk nodes across multiple communities.

> **Early development:** this version supports both legacy `nodes.json` and compact `meshviewer.json` endpoints (including the format published by Freifunk Aachen). Community-directory discovery and additional API adapters are planned.

## Features

- Configure multiple Freifunk communities by name and public `nodes.json` or `meshviewer.json` URL.
- Fetch node inventories and select individual nodes by hostname / node ID.
- Change the monitored node selection later in the integration options.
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

To change the selection later, open **Settings → Devices & services → Freifunk Monitor → Configure (gear icon)** and adjust **Monitored nodes**. Save the changes; Home Assistant reloads the community with only the selected nodes. You can add multiple communities by adding the integration again. Each community is configured independently.

## Supported node data

The integration accepts a JSON document with a top-level `nodes` array. Legacy entries may wrap details in `node.nodeinfo`, `node.flags`, and `node.statistics`. Compact Meshviewer entries may instead use flat fields such as `node_id`, `hostname`, `is_online`, `clients`, `location.latitude/longitude`, and `firmware.release`.

Sample:

<img width="558" height="388" alt="grafik" src="https://github.com/user-attachments/assets/9e1c2f4b-022e-4639-aed5-8b1da4f5b7ad" />


## Development

Contributions and reports are welcome. Please include the community API format (without private credentials) when requesting support for another backend.
