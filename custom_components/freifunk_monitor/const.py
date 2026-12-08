"""Constants for the Freifunk Monitor integration."""

from datetime import timedelta

from homeassistant.const import Platform

DOMAIN = "freifunk_monitor"
CONF_COMMUNITY_NAME = "community_name"
CONF_NODES_URL = "nodes_url"
CONF_SELECTED_NODES = "selected_nodes"
CONF_SCAN_INTERVAL = "scan_interval"

DEFAULT_SCAN_INTERVAL = 5
MIN_SCAN_INTERVAL = 1
MAX_SCAN_INTERVAL = 60
DEFAULT_UPDATE_INTERVAL = timedelta(minutes=DEFAULT_SCAN_INTERVAL)

PLATFORMS = [Platform.SENSOR, Platform.BINARY_SENSOR, Platform.DEVICE_TRACKER]
