"""The RS-KLD10 ('Mini Dinosaur Egg') Star Projector BLE integration."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

import voluptuous as vol

from homeassistant.components import bluetooth
from homeassistant.components.bluetooth.match import ADDRESS, BluetoothCallbackMatcher
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_ADDRESS, EVENT_HOMEASSISTANT_STARTED, Platform
from homeassistant.core import HomeAssistant, ServiceCall, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import config_validation as cv, device_registry as dr

from .client import RSKLD10Coordinator
from .const import (
    CARD_VERSION,
    DOMAIN,
    FRONTEND_URL_PATH,
    MAX_CUSTOM_SCENE_STOPS,
    MAX_PRESET_NAME_LEN,
    MAX_RAW_COMMAND_BYTES,
    MIN_RAW_COMMAND_BYTES,
    PROTO_HEADER,
    SERVICE_ACTIVATE_PRESET,
    SERVICE_DELETE_PRESET,
    SERVICE_SAVE_PRESET,
    SERVICE_SEND_RAW_COMMAND,
    SERVICE_SET_CUSTOM_SCENE,
    SERVICE_SET_DUAL_COLOR,
    SERVICE_SET_PRESET_SCENE,
)
from .preset_store import RSKLD10PresetStore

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
DATA_PRESET_STORE = "preset_store"
DATA_FRONTEND_LOADED = "frontend_loaded"

ALL_SERVICES = (
    SERVICE_SET_DUAL_COLOR,
    SERVICE_SET_PRESET_SCENE,
    SERVICE_SET_CUSTOM_SCENE,
    SERVICE_SEND_RAW_COMMAND,
    SERVICE_SAVE_PRESET,
    SERVICE_ACTIVATE_PRESET,
    SERVICE_DELETE_PRESET,
)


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


def _parse_color_stop(item: Any) -> tuple[int, int, int]:
    """Validate and parse a '#RRGGBB' hex string or [R, G, B] list/tuple into clamped 0-255 ints."""
    try:
        if isinstance(item, str):
            return _parse_hex_color(item)
        if isinstance(item, (list, tuple)) and len(item) == 3:
            return (
                max(0, min(255, int(item[0]))),
                max(0, min(255, int(item[1]))),
                max(0, min(255, int(item[2]))),
            )
    except (TypeError, ValueError) as err:
        raise HomeAssistantError(f"Invalid RGB color stop {item!r}") from err
    raise HomeAssistantError(
        f"Invalid RGB color stop {item!r}; expected '#RRGGBB' or [R, G, B]"
    )


async def _async_sync_lovelace_resource_url(
    hass: HomeAssistant, versioned_url: str
) -> None:
    """Update any manual /rs_kld10/rs-kld10-card* Lovelace resource to the new versioned URL."""
    try:
        lovelace_data = hass.data.get("lovelace")
        if lovelace_data is None:
            return
        resources = (
            lovelace_data.get("resources")
            if isinstance(lovelace_data, dict)
            else getattr(lovelace_data, "resources", None)
        )
        if resources is None or not hasattr(resources, "async_items"):
            return
        if hasattr(resources, "loaded") and not resources.loaded:
            await resources.async_load()
        for item in list(resources.async_items()):
            url = str(item.get("url", ""))
            if url.startswith("/rs_kld10/rs-kld10-card") and url != versioned_url:
                await resources.async_update_item(item["id"], {"url": versioned_url})
                _LOGGER.info(
                    "Updated Lovelace resource %s -> %s", url, versioned_url
                )
    except Exception as err:  # noqa: BLE001
        _LOGGER.debug("Skipping Lovelace resource URL migration: %s", err)


async def _async_register_frontend_card(hass: HomeAssistant) -> None:
    """Serve and auto-register the bundled custom:rs-kld10-card Lovelace module."""
    domain_data = hass.data.setdefault(DOMAIN, {})
    if domain_data.get(DATA_FRONTEND_LOADED):
        return

    card_path = Path(__file__).parent / "frontend" / "rs-kld10-card.js"
    if not card_path.is_file():
        return

    versioned_url = f"/rs_kld10/rs-kld10-card-{CARD_VERSION}.js"

    try:
        if hasattr(hass, "http") and hass.http is not None:
            try:
                from homeassistant.components.http import StaticPathConfig

                await hass.http.async_register_static_paths(
                    [
                        StaticPathConfig(versioned_url, str(card_path), False),
                        StaticPathConfig(FRONTEND_URL_PATH, str(card_path), False),
                    ]
                )
            except ImportError:
                hass.http.register_static_path(
                    versioned_url, str(card_path), cache_headers=False
                )
                hass.http.register_static_path(
                    FRONTEND_URL_PATH, str(card_path), cache_headers=False
                )

            from homeassistant.components.frontend import add_extra_js_url

            add_extra_js_url(hass, versioned_url)
            await _async_sync_lovelace_resource_url(hass, versioned_url)

            async def _on_ha_started(_event: Any) -> None:
                await _async_sync_lovelace_resource_url(hass, versioned_url)

            hass.bus.async_listen_once(EVENT_HOMEASSISTANT_STARTED, _on_ha_started)
            domain_data[DATA_FRONTEND_LOADED] = True
            _LOGGER.info(
                "Registered RS-KLD10 Lovelace card at %s", versioned_url
            )
    except Exception as err:  # noqa: BLE001
        _LOGGER.debug(
            "Skipping automatic frontend card registration (load manually if desired): %s",
            err,
        )


def _resolve_target_coordinators(
    hass: HomeAssistant, call: ServiceCall
) -> list[RSKLD10Coordinator]:
    """Resolve target RSKLD10Coordinator(s) from optional address/device_id or return all."""
    coordinators: dict[str, RSKLD10Coordinator] = hass.data.get(DOMAIN, {}).get(
        DATA_COORDINATORS, {}
    )
    if not coordinators:
        raise HomeAssistantError("No RS-KLD10 devices are configured")

    target_addr: str | None = call.data.get("address")
    if target_addr:
        norm_addr = target_addr.strip().upper()
        matched = [c for c in coordinators.values() if c.address == norm_addr]
        if matched:
            return matched
        raise HomeAssistantError(f"RS-KLD10 device with address {norm_addr} not found")

    raw_device_id = call.data.get("device_id")
    if not raw_device_id:
        return list(coordinators.values())

    device_ids = (
        [raw_device_id] if isinstance(raw_device_id, str) else list(raw_device_id)
    )
    dev_reg = dr.async_get(hass)
    resolved: list[RSKLD10Coordinator] = []
    for dev_id in device_ids:
        device = dev_reg.async_get(dev_id)
        if device:
            for entry_id in device.config_entries:
                if entry_id in coordinators and coordinators[entry_id] not in resolved:
                    resolved.append(coordinators[entry_id])
    if resolved:
        return resolved

    raise HomeAssistantError(f"RS-KLD10 device {raw_device_id} not found")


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
        if not raw_colors or len(raw_colors) > MAX_CUSTOM_SCENE_STOPS:
            raise HomeAssistantError(
                f"Custom scene requires 1 to {MAX_CUSTOM_SCENE_STOPS} color stops"
            )
        rgb_stops: list[tuple[int, int, int]] = [
            _parse_color_stop(item) for item in raw_colors
        ]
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
            .replace("0X", "")
        )
        try:
            payload = bytes.fromhex(cleaned)
        except ValueError as err:
            raise HomeAssistantError(f"Invalid hex payload: {raw_hex}") from err
        if not (MIN_RAW_COMMAND_BYTES <= len(payload) <= MAX_RAW_COMMAND_BYTES):
            raise HomeAssistantError(
                f"Raw command must be {MIN_RAW_COMMAND_BYTES} to {MAX_RAW_COMMAND_BYTES} bytes (got {len(payload)})"
            )
        if payload[0] != PROTO_HEADER:
            raise HomeAssistantError(
                f"RS-KLD10 commands must start with protocol header 0x{PROTO_HEADER:02X}"
            )
        for coord in _resolve_target_coordinators(hass, call):
            await coord.async_send(payload)

    async def _handle_save_preset(call: ServiceCall) -> None:
        preset_store: RSKLD10PresetStore = hass.data[DOMAIN][DATA_PRESET_STORE]
        name: str = call.data["name"].strip()
        if not name or len(name) > MAX_PRESET_NAME_LEN:
            raise HomeAssistantError(
                f"Preset name must be 1 to {MAX_PRESET_NAME_LEN} characters"
            )
        include_audio: bool = call.data.get("include_audio", True)
        include_timer: bool = call.data.get("include_sleep_timer", True)
        coord = _resolve_target_coordinators(hass, call)[0]
        snapshot = await coord.async_capture_preset(
            include_audio=include_audio,
            include_sleep_timer=include_timer,
        )
        try:
            canonical = await preset_store.async_save_preset(name, snapshot)
        except ValueError as err:
            raise HomeAssistantError(str(err)) from err
        coord.state.active_saved_preset = canonical
        coord._async_notify_listeners()

    async def _handle_activate_preset(call: ServiceCall) -> None:
        preset_store: RSKLD10PresetStore = hass.data[DOMAIN][DATA_PRESET_STORE]
        name: str = call.data["name"].strip()
        found = preset_store.get(name)
        if found is None:
            available = ", ".join(preset_store.list_names()) or "none saved yet"
            raise HomeAssistantError(
                f"Saved preset '{name}' not found (available presets: {available})"
            )
        canonical, snapshot = found
        for coord in _resolve_target_coordinators(hass, call):
            await coord.async_apply_preset(canonical, snapshot)

    async def _handle_delete_preset(call: ServiceCall) -> None:
        preset_store: RSKLD10PresetStore = hass.data[DOMAIN][DATA_PRESET_STORE]
        name: str = call.data["name"].strip()
        canonical = preset_store.resolve_name(name)
        deleted = await preset_store.async_delete_preset(name)
        if not deleted:
            raise HomeAssistantError(f"Saved preset '{name}' not found")
        coordinators: dict[str, RSKLD10Coordinator] = hass.data.get(
            DOMAIN, {}
        ).get(DATA_COORDINATORS, {})
        for coord in coordinators.values():
            if coord.state.active_saved_preset == canonical:
                coord.state.active_saved_preset = None
            coord._async_notify_listeners()

    _device_selector_fields = {
        vol.Optional("device_id"): vol.Any(cv.string, [cv.string]),
        vol.Optional("address"): cv.string,
    }

    hass.services.async_register(
        DOMAIN,
        SERVICE_SET_DUAL_COLOR,
        _handle_set_dual_color,
        schema=vol.Schema(
            {
                **_device_selector_fields,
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
                **_device_selector_fields,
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
                **_device_selector_fields,
                vol.Required("colors"): vol.All(
                    cv.ensure_list, [vol.Any(str, list)]
                ),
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
                **_device_selector_fields,
                vol.Required("hex_payload"): cv.string,
            }
        ),
    )
    hass.services.async_register(
        DOMAIN,
        SERVICE_SAVE_PRESET,
        _handle_save_preset,
        schema=vol.Schema(
            {
                **_device_selector_fields,
                vol.Required("name"): vol.All(
                    cv.string, vol.Length(min=1, max=MAX_PRESET_NAME_LEN)
                ),
                vol.Optional("include_audio", default=True): cv.boolean,
                vol.Optional("include_sleep_timer", default=True): cv.boolean,
            }
        ),
    )
    hass.services.async_register(
        DOMAIN,
        SERVICE_ACTIVATE_PRESET,
        _handle_activate_preset,
        schema=vol.Schema(
            {
                **_device_selector_fields,
                vol.Required("name"): vol.All(
                    cv.string, vol.Length(min=1, max=MAX_PRESET_NAME_LEN)
                ),
            }
        ),
    )
    hass.services.async_register(
        DOMAIN,
        SERVICE_DELETE_PRESET,
        _handle_delete_preset,
        schema=vol.Schema(
            {
                vol.Required("name"): vol.All(
                    cv.string, vol.Length(min=1, max=MAX_PRESET_NAME_LEN)
                ),
            }
        ),
    )


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up RS-KLD10 Star Projector from a config entry."""
    await _async_register_frontend_card(hass)

    domain_data = hass.data.setdefault(DOMAIN, {})
    preset_store: RSKLD10PresetStore | None = domain_data.get(DATA_PRESET_STORE)
    if preset_store is None:
        preset_store = RSKLD10PresetStore(hass)
        await preset_store.async_load()
        domain_data[DATA_PRESET_STORE] = preset_store

    address: str = entry.data[CONF_ADDRESS].upper()
    coordinator = RSKLD10Coordinator(hass, address, entry.title)

    coordinators: dict[str, RSKLD10Coordinator] = domain_data.setdefault(
        DATA_COORDINATORS, {}
    )
    coordinators[entry.entry_id] = coordinator

    # Re-render coordinator entities (e.g. Ocean Wave attributes) whenever presets change
    entry.async_on_unload(
        preset_store.async_add_listener(coordinator._async_notify_listeners)
    )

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
            bluetooth.BluetoothScanningMode.PASSIVE,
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
            for srv in ALL_SERVICES:
                hass.services.async_remove(DOMAIN, srv)
    return unload_ok
