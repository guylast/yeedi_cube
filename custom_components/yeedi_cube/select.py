"""Select platform for Yeedi Cube."""

from __future__ import annotations

from dataclasses import dataclass

from homeassistant.components.select import SelectEntity, SelectEntityDescription
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN
from .entity import YeediCubeEntity
from .hub import YeediCubeHub


@dataclass(frozen=True, kw_only=True)
class YeediCubeSelectDescription(SelectEntityDescription):
    """Describe a Yeedi Cube select."""

    data_key: str


SELECTS: tuple[YeediCubeSelectDescription, ...] = (
    YeediCubeSelectDescription(
        key="fan_speed",
        translation_key="fan_speed",
        icon="mdi:fan",
        data_key="fan_speed",
    ),
    YeediCubeSelectDescription(
        key="water_amount",
        translation_key="water_amount",
        icon="mdi:water-percent",
        data_key="water_amount",
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Yeedi Cube selects."""
    hub: YeediCubeHub = hass.data[DOMAIN][entry.entry_id]
    entities = []
    if hub.fan_speed_options:
        entities.append(YeediCubeSelect(hub, SELECTS[0]))
    if hub.water_amount_options:
        entities.append(YeediCubeSelect(hub, SELECTS[1]))
    async_add_entities(entities)


class YeediCubeSelect(YeediCubeEntity, SelectEntity):
    """Yeedi Cube select."""

    entity_description: YeediCubeSelectDescription

    def __init__(
        self, hub: YeediCubeHub, description: YeediCubeSelectDescription
    ) -> None:
        """Initialize the select."""
        super().__init__(hub, description.key)
        self.entity_description = description

    @property
    def current_option(self) -> str | None:
        """Return the selected option."""
        return self.hub.data[self.entity_description.data_key]

    @property
    def options(self) -> list[str]:
        """Return options."""
        if self.entity_description.key == "fan_speed":
            return self.hub.fan_speed_options
        return self.hub.water_amount_options

    async def async_select_option(self, option: str) -> None:
        """Select an option."""
        if self.entity_description.key == "fan_speed":
            await self.hub.async_set_fan_speed(option)
        else:
            await self.hub.async_set_water_amount(option)
