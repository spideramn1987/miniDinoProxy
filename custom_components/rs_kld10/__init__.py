"""The RS-KLD10 ('Mini Dinosaur Egg') Star Projector BLE integration."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

import voluptuous as vol

from homeassistant.components import bluetooth
from homeassistant.components.bluetooth.match import ADDRESS, BluetoothCallbackMatcher
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_ADDRESS, Platform
from homeassistant.core import HomeAssistant, ServiceCall, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import config_validation as cv, device_registry as dr

from .client import RSKLD10Coordinator
from .const import (
    CARD_VERSION,
    DOMAIN,
    FRONTEND_URL_PATH,
    SERVICE_SEND_RAW_COMMAND,
    SERVICE_SET_CUSTOM_SCENE,
    SERVICE_SET_DUAL_COLOR,
    SERVICE_SET_PRESET_SCENE,
)

_LOGGER = logging.getLogger(__name__)

PLATFORMS: list[Platform] = [
    Platform.LIGHT,
    Platform.SWITCH,
    Platform.SELECT,
    Platform.NUMBER,
    Platform.BUTTON,
    Platform.SENSOR,
]

DATA_COORDINATORS = "coordinators"
DATA_FRONTEND_LOADED = "frontend_loaded"


def _parse_hex_color(value: str) -> tuple[int, int, int]:
    """Parse '#RRGGBB' or 'RRGGBB' into an (R, G, B) tuple."""
    cleaned = value.strip().lstrip("#")
    if len(cleaned) != 6:
        raise ValueError(f"Expected 6-digit hex color, got {value!r}")
    return (
        int(cleaned[0:2], 16),
        int(cleaned[2:4], 16),
        int(cleaned[4:6], 16),
    )


async def _async_register_frontend_card(hass: HomeAssistant) -> None:
    """Serve and auto-register the bundled custom:rs-kld10-card Lovelace module."""
    domain_data = hass.data.setdefault(DOMAIN, {})
    if domain_data.get(DATA_FRONTEND_LOADED):
        return

    card_path = Path(__file__).parent / "frontend" / "rs-kld10-card.js"
    if not card_path.is_file():
        return

    try:
        if hasattr(hass, "http") and hass.http is not None:
            try:
                from homeassistant.components.http import StaticPathConfig

                await hass.http.async_register_static_paths(
                    [StaticPathConfig(FRONTEND_URL_PATH, str(card_path), True)]
                )
            except ImportError:
                hass.http.register_static_path(
                    FRONTEND_URL_PATH, str(card_path), cache_headers=True
                )

            from homeassistant.components.frontend import add_extra_js_url

            add_extra_js_url(hass, f"{FRONTEND_URL_PATH}?v={CARD_VERSION}")
            domain_data[DATA_FRONTEND_LOADED] = True
            _LOGGER.info(
                "Registered RS-KLD10 Lovelace card at %s", FRONTEND_URL_PATH
            )
    except Exception as err:  # noqa: BLE001
        _LOGGER.debug(
            "Skipping automatic frontend card registration (load manually if desired): %s",
            err,
        )


def _resolve_target_coordinators(
    hass: HomeAssistant, call: ServiceCall
) -> list[RSKLD10Coordinator]:
    """Resolve target RSKLD10Coordinator(s) from optional device_id or return all."""
    coordinators: dict[str, RSKLD10Coordinator] = hass.data.get(DOMAIN, {}).get(
        DATA_COORDINATORS, {}
    )
    if not coordinators:
        raise HomeAssistantError("No RS-KLD10 devices are configured")

    device_id: str | None = call.data.get("device_id")
    if not device_id:
        return list(coordinators.values())

    dev_reg = dr.async_get(hass)
    device = dev_reg.async_get(device_id)
    if device:
        for entry_id in device.config_entries:
            if entry_id in coordinators:
                return [coordinators[entry_id]]

    raise HomeAssistantError(f"RS-KLD10 device {device_id} not found")


def _async_register_services(hass: HomeAssistant) -> None:
    """Register domain services once."""
    if hass.services.has_service(DOMAIN, SERVICE_SET_DUAL_COLOR):
        return

    async def _handle_set_dual_color(call: ServiceCall) -> None:
        preset: str = call.data["preset"]
        for coord in _resolve_target_coordinators(hass, call):
            await coord.async_set_dual_color(preset)

    async def _handle_set_preset_scene(call: ServiceCall) -> None:
        scene = call.data.get("scene")
        category = call.data.get("category")
        index = call.data.get("index")
        for coord in _resolve_target_coordinators(hass, call):
            await coord.async_set_preset_scene(
                scene, category=category, index=index
            )

    async def _handle_set_custom_scene(call: ServiceCall) -> None:
        raw_colors: list[Any] = call.data["colors"]
        rgb_stops: list[tuple[int, int, int]] = []
        for item in raw_colors:
            if isinstance(item, str):
                rgb_stops.append(_parse_hex_color(item))
            elif isinstance(item, (list, tuple)) and len(item) == 3:
                rgb_stops.append((int(item[0]), int(item[1]), int(item[2])))
        kwargs = {
            k: call.data[k]
            for k in (
                "color_brightness",
                "color_action",
                "change_rate",
                "wave_speed",
                "laser_enabled",
                "laser_brightness",
                "laser_breathe",
                "white_enabled",
                "white_brightness",
            )
            if k in call.data
        }
        for coord in _resolve_target_coordinators(hass, call):
            await coord.async_set_custom_scene(rgb_stops, **kwargs)

    async def _handle_send_raw_command(call: ServiceCall) -> None:
        raw_hex: str = call.data["hex_payload"]
        cleaned = (
            raw_hex.replace(" ", "")
            .replace(":", "")
            .replace("-", "")
            .replace("0x", "")
        )
        try:
            payload = bytes.fromhex(cleaned)
        except ValueError as err:
            raise HomeAssistantError(f"Invalid hex payload: {raw_hex}") from err
        for coord in _resolve_target_coordinators(hass, call):
            await coord.async_send(payload)

    hass.services.async_register(
        DOMAIN,
        SERVICE_SET_DUAL_COLOR,
        _handle_set_dual_color,
        schema=vol.Schema(
            {
                vol.Optional("device_id"): cv.string,
                vol.Required("preset"): cv.string,
            }
        ),
    )
    hass.services.async_register(
        DOMAIN,
        SERVICE_SET_PRESET_SCENE,
        _handle_set_preset_scene,
        schema=vol.Schema(
            {
                vol.Optional("device_id"): cv.string,
                vol.Optional("scene"): cv.string,
                vol.Optional("category"): vol.All(
                    vol.Coerce(int), vol.Range(min=0, max=4)
                ),
                vol.Optional("index"): vol.All(
                    vol.Coerce(int), vol.Range(min=0, max=21)
                ),
            }
        ),
    )
    hass.services.async_register(
        DOMAIN,
        SERVICE_SET_CUSTOM_SCENE,
        _handle_set_custom_scene,
        schema=vol.Schema(
            {
                vol.Optional("device_id"): cv.string,
                vol.Required("colors"): vol.All(cv.ensure_list, [vol.Any(str, list)]),
                vol.Optional("color_brightness", default=100): vol.All(
                    vol.Coerce(int), vol.Range(min=1, max=100)
                ),
                vol.Optional("color_action", default=2): vol.All(
                    vol.Coerce(int), vol.Range(min=0, max=2)
                ),
                vol.Optional("change_rate", default=70): vol.All(
                    vol.Coerce(int), vol.Range(min=1, max=100)
                ),
                vol.Optional("wave_speed", default=2): vol.All(
                    vol.Coerce(int), vol.Range(min=0, max=3)
                ),
                vol.Optional("laser_enabled", default=True): cv.boolean,
                vol.Optional("laser_brightness", default=80): vol.All(
                    vol.Coerce(int), vol.Range(min=1, max=100)
                ),
                vol.Optional("laser_breathe", default=False): cv.boolean,
                vol.Optional("white_enabled", default=False): cv.boolean,
                vol.Optional("white_brightness", default=80): vol.All(
                    vol.Coerce(int), vol.Range(min=1, max=100)
                ),
            }
        ),
    )
    hass.services.async_register(
        DOMAIN,
        SERVICE_SEND_RAW_COMMAND,
        _handle_send_raw_command,
        schema=vol.Schema(
            {
                vol.Optional("device_id"): cv.string,
                vol.Required("hex_payload"): cv.string,
            }
        ),
    )


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up RS-KLD10 Star Projector from a config entry."""
    await _async_register_frontend_card(hass)

    address: str = entry.data[CONF_ADDRESS].upper()
    coordinator = RSKLD10Coordinator(hass, address, entry.title)

    domain_data = hass.data.setdefault(DOMAIN, {})
    coordinators: dict[str, RSKLD10Coordinator] = domain_data.setdefault(
        DATA_COORDINATORS, {}
    )
    coordinators[entry.entry_id] = coordinator

    @callback
    def _async_on_ble_adv(
        _service_info: bluetooth.BluetoothServiceInfoBleak,
        _change: bluetooth.BluetoothChange,
    ) -> None:
        coordinator.async_handle_advertisement()

    entry.async_on_unload(
        bluetooth.async_register_callback(
            hass,
            _async_on_ble_adv,
            BluetoothCallbackMatcher({ADDRESS: address}),
            bluetooth.BluetoothScanningMode.ACTIVE,
        )
    )

    _async_register_services(hass)
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    await coordinator.async_start()
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        coordinators: dict[str, RSKLD10Coordinator] = hass.data.get(
            DOMAIN, {}
        ).get(DATA_COORDINATORS, {})
        coordinator = coordinators.pop(entry.entry_id, None)
        if coordinator:
            await coordinator.async_stop()
        if not coordinators:
            for srv in (
                SERVICE_SET_DUAL_COLOR,
                SERVICE_SET_PRESET_SCENE,
                SERVICE_SET_CUSTOM_SCENE,
                SERVICE_SEND_RAW_COMMAND,
            ):
                hass.services.async_remove(DOMAIN, srv)
    return unload_ok
