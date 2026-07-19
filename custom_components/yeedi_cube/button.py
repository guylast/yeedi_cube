"""Button platform for Yeedi Cube."""

from __future__ import annotations

from dataclasses import dataclass

from homeassistant.components.button import ButtonEntity, ButtonEntityDescription
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN
from .entity import YeediCubeEntity
from .hub import YeediCubeHub


@dataclass(frozen=True, kw_only=True)
class YeediCubeButtonDescription(ButtonEntityDescription):
    """Describe a Yeedi Cube button."""

    command: str


BUTTONS: tuple[YeediCubeButtonDescription, ...] = (
    YeediCubeButtonDescription(
        key="pause",
        translation_key="pause",
        icon="mdi:pause",
        command="pause",
    ),
    YeediCubeButtonDescription(
        key="locate",
        translation_key="locate",
        icon="mdi:map-marker-question",
        command="locate",
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Yeedi Cube buttons."""
    hub: YeediCubeHub = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([YeediCubeButton(hub, description) for description in BUTTONS])


class YeediCubeButton(YeediCubeEntity, ButtonEntity):
    """Yeedi Cube button."""

    entity_description: YeediCubeButtonDescription

    def __init__(
        self, hub: YeediCubeHub, description: YeediCubeButtonDescription
    ) -> None:
        """Initialize the button."""
        super().__init__(hub, description.key)
        self.entity_description = description

    async def async_press(self) -> None:
        """Handle the button press."""
        if self.entity_description.command == "pause":
            await self.hub.async_pause()
        else:
            await self.hub.async_locate()
