"""Base entity for Yeedi Cube."""

from __future__ import annotations

from homeassistant.helpers.entity import Entity

from .hub import YeediCubeHub


class YeediCubeEntity(Entity):
    """Base Yeedi Cube entity."""

    _attr_has_entity_name = True

    def __init__(self, hub: YeediCubeHub, key: str) -> None:
        """Initialize the entity."""
        self.hub = hub
        self._attr_unique_id = f"{hub.unique_id}_{key}"
        self._attr_device_info = {
            "identifiers": {("yeedi_cube", hub.unique_id)},
            "manufacturer": hub.manufacturer,
            "model": hub.model,
            "name": hub.name,
        }

    @property
    def available(self) -> bool:
        """Return if the entity is available."""
        return bool(self.hub.data["available"])

    async def async_added_to_hass(self) -> None:
        """Register for hub updates."""
        self.async_on_remove(self.hub.async_add_listener(self.async_write_ha_state))
