"""Connection hub for Yeedi Cube."""

from __future__ import annotations

import logging
from collections.abc import Callable
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_COUNTRY, CONF_PASSWORD, CONF_USERNAME
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .const import (
    CONF_AUTH_DOMAIN,
    CONF_DEVICE_CLASS,
    CONF_DEVICE_NICK,
    DEFAULT_AUTH_DOMAIN,
)
from .vendor import setup_vendor_path

LOGGER = logging.getLogger(__name__)

HA_STATES = {
    "IDLE": "idle",
    "CLEANING": "cleaning",
    "RETURNING": "returning",
    "DOCKED": "docked",
    "ERROR": "error",
    "PAUSED": "paused",
}


class YeediCubeHub:
    """Own the cloud connection and device state."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        """Initialize the hub."""
        self.hass = hass
        self.entry = entry
        self.device = None
        self.device_info: dict[str, Any] = {}
        self.data: dict[str, Any] = {
            "available": False,
            "state": None,
            "battery": None,
            "fan_speed": None,
            "water_amount": None,
            "mop_attached": None,
            "clean_report": None,
            "charge_state": None,
            "clean_speed": None,
            "water_level": None,
            "lifespan_brush": None,
            "lifespan_filter": None,
            "lifespan_side_brush": None,
            "last_clean_area": None,
            "last_clean_time": None,
            "total_clean_area": None,
            "total_clean_time": None,
            "total_cleanings": None,
            "error_code": None,
            "error": None,
        }
        self._listeners: set[Callable[[], None]] = set()
        self._unsubs: list[Callable[[], None]] = []
        self._mqtt = None

    @property
    def name(self) -> str:
        """Return the device name."""
        return (
            self.device_info.get("nick")
            or self.device_info.get("name")
            or "Yeedi Cube"
        )

    @property
    def unique_id(self) -> str:
        """Return a stable unique id root."""
        did = self.device_info.get("did") or self.entry.unique_id or self.entry.entry_id
        return f"yeedi_cube_{str(did)[-8:]}"

    @property
    def manufacturer(self) -> str:
        """Return manufacturer."""
        return self.device_info.get("company") or "Yeedi"

    @property
    def model(self) -> str:
        """Return model."""
        return self.device_info.get("class") or "Yeedi Cube"

    @property
    def fan_speed_options(self) -> list[str]:
        """Return supported fan speed options."""
        capability = getattr(
            getattr(self.device, "capabilities", None), "fan_speed", None
        )
        if capability is None:
            return []
        return [speed.name.lower() for speed in capability.types]

    @property
    def water_amount_options(self) -> list[str]:
        """Return supported water amount options."""
        capability = getattr(getattr(self.device, "capabilities", None), "water", None)
        if capability is None:
            return []
        amount = getattr(capability, "amount", None)
        return [water.name.lower() for water in getattr(amount, "types", ())]

    @callback
    def async_add_listener(self, listener: Callable[[], None]) -> Callable[[], None]:
        """Register a state listener."""
        self._listeners.add(listener)

        @callback
        def remove_listener() -> None:
            self._listeners.discard(listener)

        return remove_listener

    @callback
    def _notify(self) -> None:
        """Notify HA entities."""
        for listener in list(self._listeners):
            listener()

    async def async_setup(self) -> None:
        """Connect to Yeedi/Ecovacs cloud and subscribe to events."""
        setup_vendor_path()
        from deebot_client.api_client import ApiClient
        from deebot_client.authentication import Authenticator, create_rest_config
        from deebot_client.device import Device
        from deebot_client.events import (
            AvailabilityEvent,
            BatteryEvent,
            ErrorEvent,
            FanSpeedEvent,
            LifeSpanEvent,
            StateEvent,
            StatsEvent,
            TotalStatsEvent,
            water_info,
        )
        from deebot_client.mqtt_client import MqttClient, create_mqtt_config
        from deebot_client.util import md5

        data = self.entry.data
        country = data[CONF_COUNTRY].upper()
        # Keep the cloud client identity stable across restarts. Rotating this ID
        # makes Yeedi treat every Home Assistant startup as a different client.
        cloud_device_id = md5(f"home-assistant-{data[CONF_USERNAME]}")
        session = async_get_clientsession(self.hass)
        rest = create_rest_config(
            session=session,
            device_id=cloud_device_id,
            alpha_2_country=country,
            auth_domain=data.get(CONF_AUTH_DOMAIN, DEFAULT_AUTH_DOMAIN),
        )
        authenticator = Authenticator(rest, data[CONF_USERNAME], md5(data[CONF_PASSWORD]))

        devices = (await ApiClient(authenticator).get_devices()).mqtt
        device_info = self._select_device(devices)
        self.device_info = dict(device_info.api)
        self.device = Device(device_info, authenticator)
        self._mqtt = MqttClient(
            create_mqtt_config(device_id=cloud_device_id, country=country),
            authenticator,
        )
        await self.device.initialize(self._mqtt)

        async def on_state(event: StateEvent) -> None:
            state = HA_STATES[event.state.name]
            self.data["state"] = state
            self.data["clean_report"] = "idle" if state == "docked" else state
            self.data["charge_state"] = "charging" if state == "docked" else state
            self._notify()

        async def on_battery(event: BatteryEvent) -> None:
            self.data["battery"] = event.value
            self._notify()

        async def on_error(event: ErrorEvent) -> None:
            self.data["error_code"] = event.code
            self.data["error"] = event.description
            self._notify()

        async def on_availability(event: AvailabilityEvent) -> None:
            self.data["available"] = event.available
            self._notify()

        async def on_fan_speed(event: FanSpeedEvent) -> None:
            self.data["fan_speed"] = event.speed.name.lower()
            self.data["clean_speed"] = event.speed.value
            self._notify()

        async def on_water_amount(event: water_info.WaterAmountEvent) -> None:
            self.data["water_amount"] = event.value.name.lower()
            self.data["water_level"] = event.value.value
            self._notify()

        async def on_mop_attached(event: water_info.MopAttachedEvent) -> None:
            self.data["mop_attached"] = event.value
            self._notify()

        async def on_life_span(event: LifeSpanEvent) -> None:
            key_by_type = {
                "brush": "lifespan_brush",
                "heap": "lifespan_filter",
                "sideBrush": "lifespan_side_brush",
            }
            if key := key_by_type.get(event.type.value):
                self.data[key] = round(event.percent)
                self._notify()

        async def on_stats(event: StatsEvent) -> None:
            if event.area is not None:
                self.data["last_clean_area"] = event.area
            if event.time is not None:
                self.data["last_clean_time"] = round(event.time / 60, 1)
            self._notify()

        async def on_total_stats(event: TotalStatsEvent) -> None:
            self.data["total_clean_area"] = event.area
            self.data["total_clean_time"] = round(event.time / 60, 1)
            self.data["total_cleanings"] = event.cleanings
            self._notify()

        self._unsubs.extend(
            [
                self.device.events.subscribe(StateEvent, on_state),
                self.device.events.subscribe(BatteryEvent, on_battery),
                self.device.events.subscribe(ErrorEvent, on_error),
                self.device.events.subscribe(AvailabilityEvent, on_availability),
                self.device.events.subscribe(FanSpeedEvent, on_fan_speed),
                self.device.events.subscribe(
                    water_info.WaterAmountEvent, on_water_amount
                ),
                self.device.events.subscribe(water_info.MopAttachedEvent, on_mop_attached),
                self.device.events.subscribe(LifeSpanEvent, on_life_span),
                self.device.events.subscribe(StatsEvent, on_stats),
                self.device.events.subscribe(TotalStatsEvent, on_total_stats),
            ]
        )
        self.data["available"] = True

        for event_type in (
            StateEvent,
            BatteryEvent,
            ErrorEvent,
            FanSpeedEvent,
            water_info.WaterAmountEvent,
            water_info.MopAttachedEvent,
            LifeSpanEvent,
            StatsEvent,
            TotalStatsEvent,
        ):
            self.device.events.request_refresh(event_type)

    async def async_teardown(self) -> None:
        """Tear down the cloud device."""
        for unsub in self._unsubs:
            unsub()
        self._unsubs.clear()
        if self.device is not None:
            await self.device.teardown()
        self.data["available"] = False

    async def async_start(self) -> None:
        """Start cleaning."""
        from deebot_client.models import CleanAction

        await self._execute_clean(CleanAction.START)

    async def async_pause(self) -> None:
        """Pause cleaning."""
        from deebot_client.models import CleanAction

        await self._execute_clean(CleanAction.PAUSE)

    async def async_stop(self) -> None:
        """Stop cleaning."""
        from deebot_client.models import CleanAction

        await self._execute_clean(CleanAction.STOP)

    async def async_return_to_base(self) -> None:
        """Return to the base."""
        from deebot_client.commands.json.charge import Charge

        await self.device.execute_command(Charge())

    async def async_locate(self) -> None:
        """Play the locate sound."""
        from deebot_client.commands.json.play_sound import PlaySound

        await self.device.execute_command(PlaySound())

    async def async_set_fan_speed(self, speed: str) -> None:
        """Set fan speed."""
        await self.device.execute_command(self.device.capabilities.fan_speed.set(speed))

    async def async_set_water_amount(self, amount: str) -> None:
        """Set water amount."""
        await self.device.execute_command(self.device.capabilities.water.amount.set(amount))

    async def _execute_clean(self, action: Any) -> None:
        from deebot_client.commands.json.clean import Clean

        await self.device.execute_command(Clean(action))

    def _select_device(self, devices: list[Any]) -> Any:
        device_class = self.entry.data.get(CONF_DEVICE_CLASS)
        device_nick = self.entry.data.get(CONF_DEVICE_NICK)
        for device in devices:
            if device_class and device.api["class"] != device_class:
                continue
            if device_nick and device.api.get("nick") != device_nick:
                continue
            return device
        raise RuntimeError("No Yeedi/Ecovacs MQTT device matched the configured selectors")
