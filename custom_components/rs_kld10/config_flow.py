"""Config flow for RS-KLD10 Star Projector integration."""

from __future__ import annotations

import re
from typing import Any

import voluptuous as vol

from homeassistant.components.bluetooth import (
    BluetoothServiceInfoBleak,
    async_discovered_service_info,
)
from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.const import CONF_ADDRESS, CONF_NAME
from homeassistant.helpers.device_registry import format_mac

from .const import DOMAIN, KNOWN_LOCAL_NAMES, SERVICE_UUID

MAC_REGEX = re.compile(r"^([0-9A-Fa-f]{2}[:-]){5}([0-9A-Fa-f]{2})$")


MAX_DISCOVERY_NAME_LEN = 64


def _clean_ble_name(raw_name: str | None) -> str:
    """Strip non-printable characters and bound BLE advertised local_name length."""
    if not raw_name:
        return ""
    printable = "".join(ch for ch in raw_name if ch.isprintable()).strip()
    return printable[:MAX_DISCOVERY_NAME_LEN]


def _is_supported_device(discovery_info: BluetoothServiceInfoBleak) -> bool:
    """Return True if discovery_info matches an RS-KLD10 projector."""
    name = _clean_ble_name(discovery_info.name).upper()
    if any(name.startswith(prefix.upper()) for prefix in KNOWN_LOCAL_NAMES):
        return True
    service_uuids = [u.lower() for u in (discovery_info.service_uuids or [])]
    return SERVICE_UUID in service_uuids and "KLD10" in name


class RSKLD10ConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a config flow for RS-KLD10 Star Projector."""

    VERSION = 1

    def __init__(self) -> None:
        """Initialize the config flow."""
        self._discovery_info: BluetoothServiceInfoBleak | None = None
        self._discovered_devices: dict[str, str] = {}

    async def async_step_bluetooth(
        self, discovery_info: BluetoothServiceInfoBleak
    ) -> ConfigFlowResult:
        """Handle automatic Bluetooth discovery via HA adapter or BLE Proxy."""
        await self.async_set_unique_id(format_mac(discovery_info.address))
        self._abort_if_unique_id_configured()
        self._discovery_info = discovery_info
        clean_name = _clean_ble_name(discovery_info.name)
        title = clean_name or f"RS-KLD10 ({discovery_info.address})"
        self.context["title_placeholders"] = {"name": title}
        return await self.async_step_bluetooth_confirm()

    async def async_step_bluetooth_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Confirm Bluetooth discovery."""
        assert self._discovery_info is not None
        clean_name = _clean_ble_name(self._discovery_info.name)
        title = (
            clean_name
            or f"Mini Dinosaur Egg ({self._discovery_info.address[-5:]})"
        )
        if user_input is not None:
            return self.async_create_entry(
                title=user_input.get(CONF_NAME, title),
                data={
                    CONF_ADDRESS: self._discovery_info.address.upper(),
                },
            )

        self._set_confirm_only()
        return self.async_show_form(
            step_id="bluetooth_confirm",
            data_schema=vol.Schema(
                {
                    vol.Optional(CONF_NAME, default="Mini Dinosaur Egg"): str,
                }
            ),
            description_placeholders={
                "name": title,
                "address": self._discovery_info.address,
            },
        )

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle a flow initialized manually by the user."""
        errors: dict[str, str] = {}

        if user_input is not None:
            raw_address = user_input[CONF_ADDRESS].strip().replace("-", ":").upper()
            if not MAC_REGEX.match(raw_address):
                errors[CONF_ADDRESS] = "invalid_address"
            else:
                await self.async_set_unique_id(format_mac(raw_address))
                self._abort_if_unique_id_configured()
                name = (
                    user_input.get(CONF_NAME, "").strip()
                    or self._discovered_devices.get(raw_address)
                    or "Mini Dinosaur Egg"
                )
                return self.async_create_entry(
                    title=name,
                    data={CONF_ADDRESS: raw_address},
                )

        current_ids = self._async_current_ids()
        for info in async_discovered_service_info(self.hass, connectable=True):
            uid = format_mac(info.address)
            if uid in current_ids:
                continue
            if _is_supported_device(info):
                addr = info.address.upper()
                clean_name = _clean_ble_name(info.name) or "RS-KLD10"
                self._discovered_devices[addr] = f"{clean_name} ({addr})"

        if self._discovered_devices and not errors:
            default_addr = next(iter(self._discovered_devices))
            address_field: Any = vol.In(
                {
                    **self._discovered_devices,
                }
            )
            # Still allow typing a manual MAC by offering a text fallback step if needed,
            # or use str with suggested value so both discovered & manual MACs work cleanly:
            schema = vol.Schema(
                {
                    vol.Required(CONF_ADDRESS, default=default_addr): str,
                    vol.Optional(CONF_NAME, default="Mini Dinosaur Egg"): str,
                }
            )
        else:
            schema = vol.Schema(
                {
                    vol.Required(CONF_ADDRESS): str,
                    vol.Optional(CONF_NAME, default="Mini Dinosaur Egg"): str,
                }
            )

        return self.async_show_form(
            step_id="user",
            data_schema=schema,
            errors=errors,
            description_placeholders={
                "discovered": (
                    ", ".join(self._discovered_devices.values())
                    if self._discovered_devices
                    else "None currently advertising in range (enter MAC address manually, e.g. 58:42:00:01:4F:C0)"
                )
            },
        )
