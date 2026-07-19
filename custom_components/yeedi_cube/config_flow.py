"""Config flow for Yeedi Cube."""

from __future__ import annotations

import logging
from typing import Any

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.const import CONF_COUNTRY, CONF_PASSWORD, CONF_USERNAME
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .const import (
    CONF_AUTH_DOMAIN,
    CONF_DEVICE_CLASS,
    CONF_DEVICE_NICK,
    DEFAULT_AUTH_DOMAIN,
    DEFAULT_COUNTRY,
    DOMAIN,
)
from .vendor import setup_vendor_path

LOGGER = logging.getLogger(__name__)


class CannotConnect(Exception):
    """Error to indicate we cannot connect."""


class MissingLibrary(Exception):
    """Error to indicate the deebot_client package is unavailable."""


async def _async_validate_input(hass: HomeAssistant, data: dict[str, Any]) -> dict[str, Any]:
    """Validate credentials and return entry title info."""
    setup_vendor_path()
    try:
        from deebot_client.api_client import ApiClient
        from deebot_client.authentication import Authenticator, create_rest_config
        from deebot_client.util import md5
    except ImportError as err:
        raise MissingLibrary from err

    session = async_get_clientsession(hass)
    rest = create_rest_config(
        session=session,
        device_id=md5(f"home-assistant-{data[CONF_USERNAME]}"),
        alpha_2_country=data[CONF_COUNTRY].upper(),
        auth_domain=data[CONF_AUTH_DOMAIN],
    )
    authenticator = Authenticator(rest, data[CONF_USERNAME], md5(data[CONF_PASSWORD]))

    try:
        devices = (await ApiClient(authenticator).get_devices()).mqtt
    except Exception as err:  # noqa: BLE001 - surface this as a config-flow error.
        LOGGER.debug("Could not connect to Yeedi/Ecovacs account", exc_info=err)
        raise CannotConnect from err

    device_class = data.get(CONF_DEVICE_CLASS)
    device_nick = data.get(CONF_DEVICE_NICK)
    selected = None
    for device in devices:
        if device_class and device.api["class"] != device_class:
            continue
        if device_nick and device.api.get("nick") != device_nick:
            continue
        selected = device
        break

    if selected is None:
        raise CannotConnect

    return {
        "title": selected.api.get("nick") or selected.api.get("name") or "Yeedi Cube",
        "device_id": selected.api["did"],
    }


class YeediCubeConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Yeedi Cube."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> config_entries.FlowResult:
        """Handle the initial step."""
        errors: dict[str, str] = {}

        if user_input is not None:
            user_input[CONF_COUNTRY] = user_input[CONF_COUNTRY].upper()
            user_input.setdefault(CONF_AUTH_DOMAIN, DEFAULT_AUTH_DOMAIN)

            try:
                info = await _async_validate_input(self.hass, user_input)
            except MissingLibrary:
                errors["base"] = "missing_library"
            except CannotConnect:
                errors["base"] = "cannot_connect"
            except Exception:  # noqa: BLE001
                LOGGER.exception("Unexpected exception during Yeedi Cube setup")
                errors["base"] = "unknown"
            else:
                await self.async_set_unique_id(info["device_id"])
                self._abort_if_unique_id_configured()
                return self.async_create_entry(title=info["title"], data=user_input)

        schema = vol.Schema(
            {
                vol.Required(CONF_USERNAME): str,
                vol.Required(CONF_PASSWORD): str,
                vol.Required(CONF_COUNTRY, default=DEFAULT_COUNTRY): str,
                vol.Required(CONF_AUTH_DOMAIN, default=DEFAULT_AUTH_DOMAIN): str,
                vol.Optional(CONF_DEVICE_CLASS, default="6r6dbt"): str,
                vol.Optional(CONF_DEVICE_NICK): str,
            }
        )
        return self.async_show_form(step_id="user", data_schema=schema, errors=errors)
