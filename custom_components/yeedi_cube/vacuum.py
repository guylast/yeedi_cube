"""Vacuum platform for Yeedi Cube."""

from __future__ import annotations

from homeassistant.components.vacuum import StateVacuumEntity, VacuumEntityFeature
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN
from .entity import YeediCubeEntity
from .hub import YeediCubeHub


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Yeedi Cube vacuum entity."""
    hub: YeediCubeHub = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([YeediCubeVacuum(hub)])


class YeediCubeVacuum(YeediCubeEntity, StateVacuumEntity):
    """Yeedi Cube vacuum entity."""

    _attr_name = None
    _attr_supported_features = (
        VacuumEntityFeature.START
        | VacuumEntityFeature.PAUSE
        | VacuumEntityFeature.STOP
        | VacuumEntityFeature.RETURN_HOME
        | VacuumEntityFeature.LOCATE
        | VacuumEntityFeature.FAN_SPEED
    )

    def __init__(self, hub: YeediCubeHub) -> None:
        """Initialize the vacuum."""
        super().__init__(hub, "vacuum")

    @property
    def state(self) -> str | None:
        """Return the vacuum state."""
        return self.hub.data["state"]

    @property
    def battery_level(self) -> int | None:
        """Return battery level."""
        return self.hub.data["battery"]

    @property
    def fan_speed(self) -> str | None:
        """Return fan speed."""
        return self.hub.data["fan_speed"]

    @property
    def fan_speed_list(self) -> list[str]:
        """Return supported fan speeds."""
        return self.hub.fan_speed_options

    @property
    def extra_state_attributes(self) -> dict[str, object | None]:
        """Return extra state attributes."""
        return {
            "error_code": self.hub.data["error_code"],
            "error": self.hub.data["error"],
            "water_amount": self.hub.data["water_amount"],
            "mop_attached": self.hub.data["mop_attached"],
        }

    async def async_start(self) -> None:
        """Start cleaning."""
        await self.hub.async_start()

    async def async_pause(self) -> None:
        """Pause cleaning."""
        await self.hub.async_pause()

    async def async_stop(self, **kwargs: object) -> None:
        """Stop cleaning."""
        await self.hub.async_stop()

    async def async_return_to_base(self, **kwargs: object) -> None:
        """Return to base."""
        await self.hub.async_return_to_base()

    async def async_locate(self, **kwargs: object) -> None:
        """Locate the vacuum."""
        await self.hub.async_locate()

    async def async_set_fan_speed(self, fan_speed: str, **kwargs: object) -> None:
        """Set fan speed."""
        await self.hub.async_set_fan_speed(fan_speed)
