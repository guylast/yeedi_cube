"""Yeedi Cube hardware capabilities."""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

from deebot_client.capabilities import CapabilitySetTypes, CapabilityWater
from deebot_client.commands.json.water_info import SetWaterInfo
from deebot_client.events import water_info

from . import kd0una

if TYPE_CHECKING:
    from deebot_client.models import StaticDeviceInfo


def get_device_info() -> StaticDeviceInfo:
    """Return device information for the Yeedi Cube hardware class."""
    info = kd0una.get_device_info()
    water_capability = info.capabilities.water
    if water_capability is None:
        return info

    return replace(
        info,
        capabilities=replace(
            info.capabilities,
            water=CapabilityWater(
                amount=CapabilitySetTypes(
                    event=water_info.WaterAmountEvent,
                    get=water_capability.amount.get,
                    set=SetWaterInfo,
                    types=(
                        water_info.WaterAmount.OFF,
                        water_info.WaterAmount.LOW,
                        water_info.WaterAmount.MEDIUM,
                        water_info.WaterAmount.HIGH,
                    ),
                ),
                mop_attached=water_capability.mop_attached,
            ),
        ),
    )
