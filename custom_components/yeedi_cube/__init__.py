"""Yeedi Cube custom integration."""

from __future__ import annotations

from pathlib import Path
import sys

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

from .const import DOMAIN, PLATFORMS
from .hub import YeediCubeHub

DEPS_PATH = Path(__file__).parent / "deps"
if str(DEPS_PATH) not in sys.path:
    sys.path.insert(0, str(DEPS_PATH))


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up Yeedi Cube from a config entry."""
    hub = YeediCubeHub(hass, entry)
    await hub.async_setup()

    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = hub
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a Yeedi Cube config entry."""
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    hub: YeediCubeHub | None = hass.data[DOMAIN].pop(entry.entry_id, None)

    if hub is not None:
        await hub.async_teardown()

    if not hass.data[DOMAIN]:
        hass.data.pop(DOMAIN)

    return unload_ok
