"""Sensor platform for Yeedi Cube."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import PERCENTAGE, UnitOfArea, UnitOfTime
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.typing import StateType

from .const import DOMAIN
from .entity import YeediCubeEntity
from .hub import YeediCubeHub


@dataclass(frozen=True, kw_only=True)
class YeediCubeSensorDescription(SensorEntityDescription):
    """Describe a Yeedi Cube sensor."""

    value_fn: Callable[[YeediCubeHub], StateType]


SENSORS: tuple[YeediCubeSensorDescription, ...] = (
    YeediCubeSensorDescription(
        key="battery",
        translation_key="battery",
        device_class=SensorDeviceClass.BATTERY,
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda hub: hub.data["battery"],
    ),
    YeediCubeSensorDescription(
        key="clean_report",
        translation_key="clean_report",
        icon="mdi:robot-vacuum",
        value_fn=lambda hub: hub.data["clean_report"],
    ),
    YeediCubeSensorDescription(
        key="charge_state",
        translation_key="charge_state",
        icon="mdi:power-plug",
        value_fn=lambda hub: hub.data["charge_state"],
    ),
    YeediCubeSensorDescription(
        key="clean_speed",
        translation_key="clean_speed",
        icon="mdi:fan",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda hub: hub.data["clean_speed"],
    ),
    YeediCubeSensorDescription(
        key="water_level",
        translation_key="water_level",
        icon="mdi:water-percent",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda hub: hub.data["water_level"],
    ),
    YeediCubeSensorDescription(
        key="mop_attached",
        translation_key="mop_attached",
        icon="mdi:water-outline",
        value_fn=lambda hub: "on" if hub.data["mop_attached"] else "off"
        if hub.data["mop_attached"] is not None
        else None,
    ),
    YeediCubeSensorDescription(
        key="lifespan_brush",
        translation_key="brush_life",
        icon="mdi:brush",
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda hub: hub.data["lifespan_brush"],
    ),
    YeediCubeSensorDescription(
        key="lifespan_filter",
        translation_key="filter_life",
        icon="mdi:air-filter",
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda hub: hub.data["lifespan_filter"],
    ),
    YeediCubeSensorDescription(
        key="lifespan_side_brush",
        translation_key="side_brush_life",
        icon="mdi:brush",
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda hub: hub.data["lifespan_side_brush"],
    ),
    YeediCubeSensorDescription(
        key="last_clean_area",
        translation_key="last_clean_area",
        icon="mdi:ruler-square",
        native_unit_of_measurement=UnitOfArea.SQUARE_METERS,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda hub: hub.data["last_clean_area"],
    ),
    YeediCubeSensorDescription(
        key="last_clean_time",
        translation_key="last_clean_time",
        device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.MINUTES,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda hub: hub.data["last_clean_time"],
    ),
    YeediCubeSensorDescription(
        key="total_clean_area",
        translation_key="total_clean_area",
        icon="mdi:ruler-square",
        native_unit_of_measurement=UnitOfArea.SQUARE_METERS,
        state_class=SensorStateClass.TOTAL_INCREASING,
        value_fn=lambda hub: hub.data["total_clean_area"],
    ),
    YeediCubeSensorDescription(
        key="total_clean_time",
        translation_key="total_clean_time",
        device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.MINUTES,
        state_class=SensorStateClass.TOTAL_INCREASING,
        value_fn=lambda hub: hub.data["total_clean_time"],
    ),
    YeediCubeSensorDescription(
        key="total_cleanings",
        translation_key="total_cleanings",
        icon="mdi:counter",
        state_class=SensorStateClass.TOTAL_INCREASING,
        value_fn=lambda hub: hub.data["total_cleanings"],
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Yeedi Cube sensors."""
    hub: YeediCubeHub = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([YeediCubeSensor(hub, description) for description in SENSORS])


class YeediCubeSensor(YeediCubeEntity, SensorEntity):
    """Yeedi Cube sensor."""

    entity_description: YeediCubeSensorDescription

    def __init__(
        self, hub: YeediCubeHub, description: YeediCubeSensorDescription
    ) -> None:
        """Initialize the sensor."""
        super().__init__(hub, description.key)
        self.entity_description = description

    @property
    def native_value(self) -> StateType:
        """Return the native value."""
        return self.entity_description.value_fn(self.hub)
