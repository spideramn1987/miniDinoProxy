"""Async BLE GATT client for the RS-KLD10 Star Projector via Home Assistant Bluetooth / BLE Proxy."""

from __future__ import annotations

import asyncio
from collections.abc import Callable
from datetime import datetime, timezone
import logging
import time
from typing import Any

from bleak import BleakClient
from bleak.backends.characteristic import BleakGATTCharacteristic
from bleak.backends.device import BLEDevice
from bleak.exc import BleakError
from bleak_retry_connector import establish_connection

from homeassistant.components import bluetooth
from homeassistant.core import HomeAssistant, callback

from .const import (
    COLOR_MODE_WHEEL,
    COLOR_MODE_WITH_WHITE,
    DUAL_COLOR_PRESETS,
    DUAL_COLOR_SHORT_MAP,
    NOTIFY_CHAR_UUID,
    PRESET_SCENES,
    TRANSPORT_NEXT,
    TRANSPORT_PLAY_PAUSE,
    TRANSPORT_PREVIOUS,
    WRITE_CHAR_UUID,
)
from .protocol import (
    RSKLD10State,
    apply_notification,
    encode_audio_source,
    encode_audio_transport,
    encode_channels,
    encode_custom_scene,
    encode_dual_color,
    encode_loop_mode,
    encode_master_power,
    encode_mic_sensitivity,
    encode_ocean_breathe,
    encode_ocean_power,
    encode_preset_scene,
    encode_query_status,
    encode_rgb_brightness,
    encode_rgb_color,
    encode_rgb_saturation,
    encode_rhythm_scene,
    encode_sleep_timer_cancel,
    encode_sleep_timer_set,
    encode_sound_reactive,
    encode_star_breathe,
    encode_star_brightness,
    encode_time_sync,
    encode_volume,
    encode_wave_speed,
    encode_white_brightness,
    encode_white_noise_track,
)

_LOGGER = logging.getLogger(__name__)

# Minimum spacing between GATT Write Without Response frames so ESPHome BLE proxies
# and the projector's JieLi BLE+Audio SoC ring buffer never overflow on bursts.
MIN_WRITE_INTERVAL_SEC = 0.09
POWER_ON_SETTLE_SEC = 0.45
AUDIO_MODE_SETTLE_SEC = 0.45

# GATT connection handshake & on-demand idle auto-disconnect timings.
# IMPORTANT:
# 1. Always connect with standard BleakClient(use_services_cache=False) so ESPHome BLE
#    proxies run esp_ble_gattc_search_service + MTU exchange (248 bytes) on the ESP32.
#    Skipping ESP32 GATT discovery via BleakClientWithServiceCache leaves Bluedroid's
#    per-connection service cache empty, causing handle=69 error=31 on CCCD and silently
#    dropping Write Without Response frames on 0xFFE1.
# 2. Never hold a 24/7 idle GATT connection or run background reconnect loops: close the
#    GATT link cleanly after IDLE_DISCONNECT_TIMEOUT_SEC of inactivity so the projector's
#    JieLi BLE+Audio MCU is never reset by background proxy reconnect storms.
POST_CONNECT_SETTLE_SEC = 0.05
POST_NOTIFY_SETTLE_SEC = 0.10
NOTIFY_RETRY_DELAY_SEC = 0.25
HANDSHAKE_WAIT_TIMEOUT_SEC = 0.35
SEND_RETRY_ATTEMPTS = 3
SEND_RETRY_DELAY_SEC = 0.45
IDLE_DISCONNECT_TIMEOUT_SEC = 30.0
UNEXPECTED_DISCONNECT_COOLDOWN_SEC = 1.2
INITIAL_SYNC_DELAY_SEC = 3.0
STATUS_WAIT_TIMEOUT_SEC = 0.45


class RSKLD10Coordinator:
    """Manage on-demand BLE connection, notifications, presets, and command serialization for an RS-KLD10."""

    def __init__(self, hass: HomeAssistant, address: str, name: str) -> None:
        """Initialize the RS-KLD10 BLE coordinator."""
        self.hass = hass
        self.address = address.upper()
        self.name = name
        self.state = RSKLD10State()
        self._client: BleakClient | None = None
        self._connect_lock = asyncio.Lock()
        self._write_lock = asyncio.Lock()
        self._last_write_ts: float = 0.0
        self._last_activity_ts: float = 0.0
        self._last_unexpected_disconnect_ts: float = 0.0
        self._expected_disconnect = False
        self._notify_enabled = False
        self._last_known_available: bool | None = None
        self._status_event = asyncio.Event()
        self._listeners: set[Callable[[], None]] = set()
        self._idle_timer_handle: asyncio.TimerHandle | None = None
        self._idle_disconnect_task: asyncio.Task[None] | None = None
        self._startup_task: asyncio.Task[None] | None = None
        self._stopping = False

    @property
    def available(self) -> bool:
        """Return True if connected or currently visible to any HA Bluetooth adapter/proxy."""
        if self.state.connected:
            return True
        return (
            bluetooth.async_ble_device_from_address(
                self.hass, self.address, connectable=True
            )
            is not None
        )

    @callback
    def async_add_listener(
        self, update_callback: Callable[[], None]
    ) -> Callable[[], None]:
        """Subscribe to state updates."""
        self._listeners.add(update_callback)

        @callback
        def _remove() -> None:
            self._listeners.discard(update_callback)

        return _remove

    @callback
    def _async_notify_listeners(self) -> None:
        """Notify all registered entity listeners."""
        for listener in list(self._listeners):
            try:
                listener()
            except Exception:  # noqa: BLE001
                _LOGGER.exception("Error notifying RS-KLD10 listener")

    def _resolve_ble_device(self) -> BLEDevice | None:
        """Fetch latest connectable BLEDevice from HA Bluetooth manager (local or ESPHome proxy)."""
        return bluetooth.async_ble_device_from_address(
            self.hass, self.address, connectable=True
        )

    def _call_on_loop(self, fn: Callable[[], None]) -> None:
        """Schedule a callback safely on the Home Assistant event loop."""
        loop = getattr(self.hass, "loop", None)
        if loop is not None:
            loop.call_soon_threadsafe(fn)
        else:
            fn()

    def _create_task(self, coro: Any, name: str) -> asyncio.Task[None]:
        """Create a background task via Home Assistant or the active asyncio loop."""
        if hasattr(self.hass, "async_create_background_task"):
            return self.hass.async_create_background_task(coro, name)
        return asyncio.create_task(coro, name=name)

    @callback
    def _cancel_idle_timer(self) -> None:
        """Cancel any pending idle auto-disconnect timer."""
        if self._idle_timer_handle is not None:
            self._idle_timer_handle.cancel()
            self._idle_timer_handle = None

    @callback
    def _reset_idle_timer(self) -> None:
        """Reset the idle auto-disconnect timer after GATT activity."""
        self._last_activity_ts = time.monotonic()
        self._cancel_idle_timer()
        if self._stopping or IDLE_DISCONNECT_TIMEOUT_SEC <= 0:
            return
        loop = getattr(self.hass, "loop", None)
        if loop is None:
            try:
                loop = asyncio.get_running_loop()
            except RuntimeError:
                return
        self._idle_timer_handle = loop.call_later(
            IDLE_DISCONNECT_TIMEOUT_SEC, self._schedule_idle_disconnect
        )

    @callback
    def _schedule_idle_disconnect(self) -> None:
        """Launch async idle GATT disconnect when the inactivity window expires."""
        self._idle_timer_handle = None
        if self._stopping or self._client is None:
            return
        if self._idle_disconnect_task and not self._idle_disconnect_task.done():
            return
        self._idle_disconnect_task = self._create_task(
            self._async_idle_disconnect(),
            f"rs_kld10_idle_disconnect_{self.address}",
        )

    async def _async_idle_disconnect(self) -> None:
        """Close the BLE GATT session cleanly after inactivity to free the BLE proxy and prevent MCU resets."""
        if self._stopping:
            return
        if (
            self._write_lock.locked()
            or (time.monotonic() - self._last_activity_ts)
            < IDLE_DISCONNECT_TIMEOUT_SEC
        ):
            self._reset_idle_timer()
            return

        async with self._connect_lock:
            if (
                self._stopping
                or self._write_lock.locked()
                or (time.monotonic() - self._last_activity_ts)
                < IDLE_DISCONNECT_TIMEOUT_SEC
            ):
                if not self._stopping and self._client is not None:
                    self._reset_idle_timer()
                return

            client = self._client
            if client is None:
                return
            _LOGGER.debug(
                "Closing idle BLE session to RS-KLD10 (%s) after %.0fs of inactivity",
                self.address,
                IDLE_DISCONNECT_TIMEOUT_SEC,
            )
            self._expected_disconnect = True
            self._client = None
            self._notify_enabled = False
            self.state.connected = False
            if client.is_connected:
                try:
                    await client.disconnect()
                except BleakError:
                    pass

        self._async_notify_listeners()

    async def async_start(self) -> None:
        """Perform a single gentle initial status sync on setup, then disconnect when idle."""
        self._stopping = False
        self._last_known_available = self.available
        self._startup_task = self._create_task(
            self._async_initial_status_sync(),
            f"rs_kld10_init_sync_{self.address}",
        )

    async def _async_initial_status_sync(self) -> None:
        """Read initial 5A 22 hardware status once if visible; never loop in the background."""
        if INITIAL_SYNC_DELAY_SEC > 0:
            await asyncio.sleep(INITIAL_SYNC_DELAY_SEC)
        if self._stopping or self._resolve_ble_device() is None:
            return
        try:
            await self.async_ensure_connected()
            if not self._status_event.is_set():
                await self.async_refresh_status()
                if self._notify_enabled and STATUS_WAIT_TIMEOUT_SEC > 0:
                    await asyncio.wait_for(
                        self._status_event.wait(),
                        timeout=STATUS_WAIT_TIMEOUT_SEC,
                    )
        except (BleakError, TimeoutError) as err:
            _LOGGER.debug(
                "Initial RS-KLD10 (%s) status poll skipped until first command: %s",
                self.address,
                err,
            )

    async def async_stop(self) -> None:
        """Disconnect cleanly on config entry unload."""
        self._stopping = True
        self._cancel_idle_timer()
        for task in (self._startup_task, self._idle_disconnect_task):
            if task and not task.done():
                task.cancel()
        async with self._connect_lock:
            client = self._client
            self._expected_disconnect = True
            self._client = None
            self._notify_enabled = False
            self.state.connected = False
            if client and client.is_connected:
                try:
                    await client.disconnect()
                except BleakError:
                    pass
        self._async_notify_listeners()

    def _on_disconnected(self, _client: BleakClient) -> None:
        """Handle expected idle disconnect or unexpected link drop without background reconnect storms."""
        was_expected = self._expected_disconnect
        self._expected_disconnect = False
        self._client = None
        self._notify_enabled = False
        self.state.connected = False
        if not was_expected and not self._stopping:
            self._last_unexpected_disconnect_ts = time.monotonic()
            _LOGGER.debug(
                "RS-KLD10 (%s) BLE link closed unexpectedly; remaining idle until next command",
                self.address,
            )
        self._call_on_loop(self._on_disconnected_loop)

    @callback
    def _on_disconnected_loop(self) -> None:
        """Cancel idle timer and refresh listeners on the Home Assistant event loop."""
        self._cancel_idle_timer()
        self._async_notify_listeners()

    def _on_notification(
        self, _characteristic: BleakGATTCharacteristic, data: bytearray
    ) -> None:
        """Handle incoming 0xFFE2 GATT notifications from the projector."""
        _LOGGER.debug("RS-KLD10 (%s) RX: %s", self.address, data.hex(" "))
        if apply_notification(self.state, data):
            self._call_on_loop(self._status_event.set)
            self._call_on_loop(self._async_notify_listeners)

    async def _async_clear_and_disconnect(
        self, client: BleakClient | None
    ) -> None:
        """Purge any stale backend GATT service cache and close a failed BleakClient cleanly."""
        if client is None:
            return
        clear_cache = getattr(client, "clear_cache", None)
        if callable(clear_cache):
            try:
                res = clear_cache()
                if asyncio.iscoroutine(res):
                    await res
            except Exception:  # noqa: BLE001
                pass
        if getattr(client, "is_connected", False):
            self._expected_disconnect = True
            try:
                await client.disconnect()
            except BleakError:
                pass

    async def _async_subscribe_notifications(self, client: BleakClient) -> None:
        """Enable 0xFFE2 CCCD (handle 69), retrying once on transient GATT error."""
        for notify_attempt in range(2):
            try:
                await client.start_notify(
                    NOTIFY_CHAR_UUID, self._on_notification
                )
                self._notify_enabled = True
                if POST_NOTIFY_SETTLE_SEC > 0:
                    await asyncio.sleep(POST_NOTIFY_SETTLE_SEC)
                return
            except (BleakError, TimeoutError) as err:
                if (
                    notify_attempt == 0
                    and getattr(client, "is_connected", False)
                    and NOTIFY_RETRY_DELAY_SEC > 0
                ):
                    _LOGGER.debug(
                        "RS-KLD10 (%s) CCCD notify setup (handle 69) transient error (%s); retrying",
                        self.address,
                        err,
                    )
                    await asyncio.sleep(NOTIFY_RETRY_DELAY_SEC)
                    continue
                raise

    async def async_ensure_connected(self) -> BleakClient:
        """Establish a fresh GATT-discovered BLE connection on demand, subscribe to 0xFFE2, and run 5A 02 handshake."""
        if self._client and self._client.is_connected:
            self._reset_idle_timer()
            return self._client

        async with self._connect_lock:
            if self._client and self._client.is_connected:
                self._reset_idle_timer()
                return self._client

            if self._last_unexpected_disconnect_ts > 0:
                since_drop = (
                    time.monotonic() - self._last_unexpected_disconnect_ts
                )
                if since_drop < UNEXPECTED_DISCONNECT_COOLDOWN_SEC:
                    await asyncio.sleep(
                        UNEXPECTED_DISCONNECT_COOLDOWN_SEC - since_drop
                    )

            ble_device = self._resolve_ble_device()
            if ble_device is None:
                raise BleakError(
                    f"RS-KLD10 ({self.address}) is not currently visible to any Home Assistant Bluetooth adapter or BLE Proxy"
                )

            _LOGGER.debug(
                "Connecting on demand to RS-KLD10 (%s) via %s",
                self.address,
                ble_device.name or self.name,
            )
            self._expected_disconnect = False
            client = await establish_connection(
                BleakClient,
                ble_device,
                self.name,
                disconnected_callback=self._on_disconnected,
                ble_device_callback=self._resolve_ble_device,
                use_services_cache=False,
                max_attempts=3,
            )
            try:
                if POST_CONNECT_SETTLE_SEC > 0:
                    await asyncio.sleep(POST_CONNECT_SETTLE_SEC)
                await self._async_subscribe_notifications(client)
                self._status_event.clear()
                handshake = encode_time_sync()
                _LOGGER.debug(
                    "RS-KLD10 (%s) TX handshake: %s",
                    self.address,
                    handshake.hex(" "),
                )
                await client.write_gatt_char(
                    WRITE_CHAR_UUID, handshake, response=False
                )
                self._last_write_ts = time.monotonic()
                if HANDSHAKE_WAIT_TIMEOUT_SEC > 0:
                    try:
                        await asyncio.wait_for(
                            self._status_event.wait(),
                            timeout=HANDSHAKE_WAIT_TIMEOUT_SEC,
                        )
                    except TimeoutError:
                        _LOGGER.debug(
                            "RS-KLD10 (%s) initial 5A 22 status reply did not arrive within %.2fs; continuing",
                            self.address,
                            HANDSHAKE_WAIT_TIMEOUT_SEC,
                        )
            except Exception:
                self._notify_enabled = False
                await self._async_clear_and_disconnect(client)
                raise

            self._client = client
            self.state.connected = True
            self._reset_idle_timer()
            self._async_notify_listeners()
            return client

    async def async_send(self, payload: bytes) -> None:
        """Write a raw command frame to 0xFFE1 on demand with rate limiting, full connect/write retry, and idle auto-disconnect."""
        self._last_activity_ts = time.monotonic()
        async with self._write_lock:
            for attempt in range(SEND_RETRY_ATTEMPTS):
                client: BleakClient | None = None
                try:
                    client = await self.async_ensure_connected()
                    elapsed = time.monotonic() - self._last_write_ts
                    if elapsed < MIN_WRITE_INTERVAL_SEC:
                        await asyncio.sleep(MIN_WRITE_INTERVAL_SEC - elapsed)
                    _LOGGER.debug(
                        "RS-KLD10 (%s) TX: %s", self.address, payload.hex(" ")
                    )
                    await client.write_gatt_char(
                        WRITE_CHAR_UUID, payload, response=False
                    )
                    self._last_write_ts = time.monotonic()
                    self._reset_idle_timer()
                    break
                except (BleakError, TimeoutError) as err:
                    stale_client = client or self._client
                    self._client = None
                    self._notify_enabled = False
                    self.state.connected = False
                    await self._async_clear_and_disconnect(stale_client)
                    if attempt == SEND_RETRY_ATTEMPTS - 1:
                        _LOGGER.warning(
                            "RS-KLD10 (%s) BLE command failed after %d attempts: %s",
                            self.address,
                            SEND_RETRY_ATTEMPTS,
                            err,
                        )
                        raise
                    _LOGGER.debug(
                        "RS-KLD10 (%s) BLE command attempt %d/%d failed (%s); retrying",
                        self.address,
                        attempt + 1,
                        SEND_RETRY_ATTEMPTS,
                        err,
                    )
                    if SEND_RETRY_DELAY_SEC > 0:
                        await asyncio.sleep(SEND_RETRY_DELAY_SEC)

        self._async_notify_listeners()

    @callback
    def async_handle_advertisement(self) -> None:
        """Update passive BLE availability without initiating background GATT connections."""
        if self._stopping:
            return
        now_avail = self.available
        if now_avail != self._last_known_available:
            self._last_known_available = now_avail
            self._async_notify_listeners()

    # -----------------------------------------------------------------------
    # High-level Device Control Methods
    # -----------------------------------------------------------------------

    async def async_refresh_status(self) -> None:
        """Poll 26-byte status packet (5A 22)."""
        self._status_event.clear()
        await self.async_send(encode_query_status())

    async def async_set_master_power(self, on: bool) -> None:
        """Turn entire projector on or off (5A 23)."""
        await self.async_send(encode_master_power(on))
        self.state.master_power = on
        self.state.active_saved_preset = None
        self._async_notify_listeners()

    async def async_set_ocean_power(self, on: bool) -> None:
        """Turn Ocean Wave LEDs on or off as a group without affecting Star Laser (5A 24)."""
        if on and not self.state.master_power:
            await self.async_set_master_power(True)
        await self.async_send(encode_ocean_power(on))
        self.state.ocean_power = on
        self.state.active_saved_preset = None
        self._async_notify_listeners()

    async def async_set_channels(
        self,
        *,
        white: bool | None = None,
        rgb: bool | None = None,
        laser: bool | None = None,
    ) -> None:
        """Update individual White / RGB / Star Laser channel switches (5A 01)."""
        new_w = self.state.white_switch if white is None else white
        new_rgb = self.state.rgb_switch if rgb is None else rgb
        new_laser = self.state.laser_switch if laser is None else laser
        if (new_w or new_rgb or new_laser) and not self.state.master_power:
            await self.async_set_master_power(True)
        if (new_w or new_rgb) and not self.state.ocean_power:
            await self.async_send(encode_ocean_power(True))
            self.state.ocean_power = True
        await self.async_send(encode_channels(new_w, new_rgb, new_laser))
        self.state.white_switch = new_w
        self.state.rgb_switch = new_rgb
        self.state.laser_switch = new_laser
        self.state.active_saved_preset = None
        self._async_notify_listeners()

    async def async_set_white_brightness(self, percent: int) -> None:
        """Set White LED brightness 1-100% (5A 03)."""
        bri = max(1, min(100, percent))
        await self.async_send(encode_white_brightness(bri))
        self.state.white_brightness = bri
        self.state.active_saved_preset = None
        self._async_notify_listeners()

    async def async_set_rgb_color(
        self, r: int, g: int, b: int, mode: int = COLOR_MODE_WHEEL
    ) -> None:
        """Set Ocean Wave RGB color (5A 04)."""
        if not self.state.master_power:
            await self.async_set_master_power(True)
        if not self.state.ocean_power:
            await self.async_set_ocean_power(True)
        if not self.state.rgb_switch:
            await self.async_set_channels(rgb=True)
        await self.async_send(encode_rgb_color(r, g, b, mode))
        self.state.rgb_color = (r, g, b)
        self.state.active_saved_preset = None
        if mode == COLOR_MODE_WHEEL:
            self.state.active_effect = None
        elif mode == COLOR_MODE_WITH_WHITE:
            self.state.white_switch = True
        else:
            self.state.white_switch = False
        self._async_notify_listeners()

    async def async_set_dual_color(self, preset: str) -> None:
        """Activate one of the 6 dual-color chips (RB, RG, RW, BG, BW, GW)."""
        canonical = DUAL_COLOR_SHORT_MAP.get(
            preset.strip().upper(), preset.strip()
        )
        if canonical not in DUAL_COLOR_PRESETS:
            raise ValueError(f"Unsupported dual-color preset: {preset}")
        if not self.state.master_power:
            await self.async_set_master_power(True)
        if not self.state.ocean_power:
            await self.async_set_ocean_power(True)
        r, g, b, mode = DUAL_COLOR_PRESETS[canonical]
        await self.async_send(encode_dual_color(canonical))
        self.state.rgb_color = (r, g, b)
        self.state.rgb_switch = True
        self.state.white_switch = mode == COLOR_MODE_WITH_WHITE
        self.state.active_effect = canonical
        self.state.active_saved_preset = None
        self._async_notify_listeners()

    async def async_set_rgb_brightness(self, percent: int) -> None:
        """Set Ocean Wave RGB brightness 1-100% (5A 05)."""
        bri = max(1, min(100, percent))
        await self.async_send(encode_rgb_brightness(bri))
        self.state.rgb_brightness = bri
        self.state.active_saved_preset = None
        self._async_notify_listeners()

    async def async_set_rgb_saturation(self, percent: int) -> None:
        """Set Ocean Wave RGB saturation 1-100% (5A 06 00)."""
        sat = max(1, min(100, percent))
        await self.async_send(encode_rgb_saturation(sat))
        self.state.rgb_saturation = sat
        self.state.active_saved_preset = None
        self._async_notify_listeners()

    async def async_set_star_brightness(self, percent: int) -> None:
        """Set green Star Laser brightness 1-100% (5A 06 01)."""
        bri = max(1, min(100, percent))
        await self.async_send(encode_star_brightness(bri))
        self.state.star_brightness = bri
        self.state.active_saved_preset = None
        self._async_notify_listeners()

    async def async_set_wave_speed(self, speed: int) -> None:
        """Set Ocean Wave motor speed 0-3 (5A 07)."""
        spd = max(0, min(3, speed))
        await self.async_send(encode_wave_speed(spd))
        self.state.wave_speed = spd
        self.state.active_saved_preset = None
        self._async_notify_listeners()

    async def async_set_ocean_breathe(self, on: bool) -> None:
        """Toggle Ocean Wave breathing mode (5A 08 00)."""
        await self.async_send(encode_ocean_breathe(on))
        self.state.ocean_breathe = on
        self.state.active_saved_preset = None
        self._async_notify_listeners()

    async def async_set_star_breathe(self, on: bool) -> None:
        """Toggle Star Laser breathing mode (5A 08 01)."""
        await self.async_send(encode_star_breathe(on))
        self.state.star_breathe = on
        self.state.active_saved_preset = None
        self._async_notify_listeners()

    async def async_set_preset_scene(
        self,
        scene_name: str | None = None,
        *,
        category: int | None = None,
        index: int | None = None,
    ) -> None:
        """Activate one of the 48 built-in preset scenes (5A 17 <cat> <idx>)."""
        if not self.state.master_power:
            await self.async_set_master_power(True)

        resolved_name: str | None = None
        if scene_name is not None:
            if scene_name not in PRESET_SCENES:
                raise ValueError(f"Unknown preset scene: {scene_name}")
            cat, idx = PRESET_SCENES[scene_name]
            resolved_name = scene_name
        elif category is not None and index is not None:
            cat, idx = category, index
            for k, v in PRESET_SCENES.items():
                if v == (cat, idx):
                    resolved_name = k
                    break
        else:
            raise ValueError(
                "Provide either scene_name or both category and index"
            )

        await self.async_send(encode_preset_scene(cat, idx))
        if resolved_name is not None:
            self.state.active_effect = resolved_name
        self.state.active_saved_preset = None
        self._async_notify_listeners()

    async def async_set_custom_scene(
        self, colors: list[tuple[int, int, int]], **kwargs: int | bool
    ) -> None:
        """Upload and activate a custom multi-step scene (5A 18 ...)."""
        if not self.state.master_power:
            await self.async_set_master_power(True)
        payload = encode_custom_scene(colors, **kwargs)  # type: ignore[arg-type]
        await self.async_send(payload)
        self.state.active_effect = "Custom Scene"
        self.state.active_saved_preset = None
        self.state.last_custom_scene = {
            "colors": [list(c) for c in colors],
            **kwargs,
        }
        self._async_notify_listeners()

    async def async_set_audio_source(self, white_noise: bool) -> None:
        """Switch between Bluetooth speaker (False) and Built-in White Noise (True) (5A 26)."""
        await self.async_send(encode_audio_source(white_noise))
        self.state.white_noise_mode = white_noise
        self.state.active_saved_preset = None
        self._async_notify_listeners()

    async def async_set_white_noise_track(self, track_idx: int) -> None:
        """Select built-in white noise track 0-7 (5A 27) and ensure White Noise mode (5A 26 01) is active."""
        target_track = max(0, min(7, track_idx))
        if not self.state.white_noise_mode:
            await self.async_send(encode_audio_source(True))
            self.state.white_noise_mode = True
            if AUDIO_MODE_SETTLE_SEC > 0:
                await asyncio.sleep(AUDIO_MODE_SETTLE_SEC)
        await self.async_send(encode_white_noise_track(target_track))
        self.state.white_noise_mode = True
        self.state.white_noise_track = target_track
        self.state.audio_playing = True
        self.state.active_saved_preset = None
        self._async_notify_listeners()

    async def async_set_loop_mode(self, all_loop: bool) -> None:
        """Set white noise loop mode: False = Single Repeat, True = All Loop (5A 28)."""
        await self.async_send(encode_loop_mode(all_loop))
        self.state.all_loop = all_loop
        self.state.active_saved_preset = None
        self._async_notify_listeners()

    async def async_audio_play_pause(self) -> None:
        """Toggle audio playback (5A 0A 00)."""
        target_playing = not self.state.audio_playing
        await self.async_send(encode_audio_transport(TRANSPORT_PLAY_PAUSE))
        self.state.audio_playing = target_playing
        self.state.active_saved_preset = None
        self._async_notify_listeners()

    async def async_audio_previous(self) -> None:
        """Skip to previous track (5A 0A 01)."""
        await self.async_send(encode_audio_transport(TRANSPORT_PREVIOUS))
        self.state.audio_playing = True
        self.state.active_saved_preset = None
        self._async_notify_listeners()

    async def async_audio_next(self) -> None:
        """Skip to next track (5A 0A 02)."""
        await self.async_send(encode_audio_transport(TRANSPORT_NEXT))
        self.state.audio_playing = True
        self.state.active_saved_preset = None
        self._async_notify_listeners()

    async def async_set_volume(self, volume: int) -> None:
        """Set speaker volume 0-30 (5A 0E)."""
        vol = max(0, min(30, volume))
        await self.async_send(encode_volume(vol))
        self.state.volume = vol
        self.state.active_saved_preset = None
        self._async_notify_listeners()

    async def async_set_sound_reactive(self, on: bool) -> None:
        """Toggle sound-reactive microphone rhythm mode (5A 0C)."""
        await self.async_send(encode_sound_reactive(on))
        self.state.sound_reactive = on
        self.state.active_saved_preset = None
        self._async_notify_listeners()

    async def async_set_mic_sensitivity(self, percent: int) -> None:
        """Set microphone sensitivity 0-100% (5A 0B)."""
        sens = max(0, min(100, percent))
        await self.async_send(encode_mic_sensitivity(sens))
        self.state.mic_sensitivity = sens
        self.state.active_saved_preset = None
        self._async_notify_listeners()

    async def async_set_rhythm_scene(self, scene_idx: int) -> None:
        """Set sound-reactive music rhythm scene 0-4 (5A 0D)."""
        idx = max(0, min(4, scene_idx))
        await self.async_send(encode_rhythm_scene(idx))
        self.state.rhythm_scene = idx
        self.state.active_saved_preset = None
        self._async_notify_listeners()

    async def async_set_sleep_timer(self, minutes: int) -> None:
        """Set countdown sleep timer (1-240 min -> 5A 10, 0 -> cancel 5A 11)."""
        if minutes <= 0:
            await self.async_cancel_sleep_timer()
            return
        mins = max(1, min(240, minutes))
        await self.async_send(
            encode_sleep_timer_set(mins, self.state.master_power)
        )
        self.state.sleep_timer_hours = mins // 60
        self.state.sleep_timer_minutes = mins % 60
        self.state.active_saved_preset = None
        self._async_notify_listeners()

    async def async_cancel_sleep_timer(self) -> None:
        """Cancel countdown sleep timer (5A 11)."""
        await self.async_send(encode_sleep_timer_cancel())
        self.state.sleep_timer_hours = 0
        self.state.sleep_timer_minutes = 0
        self.state.active_saved_preset = None
        self._async_notify_listeners()

    # -----------------------------------------------------------------------
    # Snapshot Capture & Stored Preset Recall (for Automations & UI)
    # -----------------------------------------------------------------------

    async def async_capture_preset(
        self,
        *,
        include_audio: bool = True,
        include_sleep_timer: bool = True,
    ) -> dict[str, Any]:
        """Poll fresh hardware state (if reachable) and return a serializable preset snapshot."""
        if self.available:
            try:
                await self.async_refresh_status()
                if self._notify_enabled and STATUS_WAIT_TIMEOUT_SEC > 0:
                    await asyncio.wait_for(
                        self._status_event.wait(),
                        timeout=STATUS_WAIT_TIMEOUT_SEC,
                    )
            except (BleakError, TimeoutError):
                _LOGGER.debug(
                    "Using cached state for RS-KLD10 (%s) preset capture",
                    self.address,
                )

        st = self.state
        return {
            "saved_at": datetime.now(timezone.utc).isoformat(),
            "master_power": st.master_power,
            "ocean_power": st.ocean_power,
            "white_switch": st.white_switch,
            "rgb_switch": st.rgb_switch,
            "laser_switch": st.laser_switch,
            "white_brightness": st.white_brightness,
            "rgb_brightness": st.rgb_brightness,
            "star_brightness": st.star_brightness,
            "rgb_color": list(st.rgb_color),
            "rgb_saturation": st.rgb_saturation,
            "ocean_breathe": st.ocean_breathe,
            "star_breathe": st.star_breathe,
            "wave_speed": st.wave_speed,
            "active_effect": st.active_effect,
            "custom_scene": (
                st.last_custom_scene
                if st.active_effect == "Custom Scene"
                else None
            ),
            "sound_reactive": st.sound_reactive,
            "mic_sensitivity": st.mic_sensitivity,
            "rhythm_scene": st.rhythm_scene,
            "include_audio": include_audio,
            "white_noise_mode": st.white_noise_mode,
            "white_noise_track": st.white_noise_track,
            "all_loop": st.all_loop,
            "audio_playing": st.audio_playing,
            "volume": st.volume,
            "include_sleep_timer": include_sleep_timer,
            "sleep_timer_minutes": st.sleep_timer_remaining_minutes,
        }

    async def async_apply_preset(
        self, preset_name: str, data: dict[str, Any]
    ) -> None:
        """Apply a stored preset snapshot cleanly with rate-limited BLE commands."""
        _LOGGER.info(
            "Applying RS-KLD10 preset '%s' to %s", preset_name, self.address
        )
        # Refresh live hardware state first (~80ms) if reachable so self.state.master_power
        # and self.state.white_noise_mode reflect physical button/remote changes too.
        if self.available:
            try:
                await self.async_refresh_status()
                if self._notify_enabled and STATUS_WAIT_TIMEOUT_SEC > 0:
                    await asyncio.wait_for(
                        self._status_event.wait(),
                        timeout=STATUS_WAIT_TIMEOUT_SEC,
                    )
            except (BleakError, TimeoutError):
                pass

        master_on = bool(data.get("master_power", True))
        if not master_on:
            self.state.master_power = False
            await self.async_send(encode_master_power(False))
            if data.get("include_sleep_timer", True):
                mins = int(data.get("sleep_timer_minutes", 0))
                if mins > 0:
                    await self.async_send(encode_sleep_timer_set(mins, False))
                else:
                    await self.async_send(encode_sleep_timer_cancel())
            self.state.active_saved_preset = preset_name
            self._async_notify_listeners()
            return

        # 1. Ensure Master Power is ON.
        # Only send 5A 23 01 when currently in standby so an already-on projector does not
        # reset its JieLi audio DSP back to Bluetooth mode. When waking from standby, allow
        # the audio DSP to finish booting (which defaults to Bluetooth mode) before switching.
        if not self.state.master_power:
            self.state.master_power = True
            self.state.white_noise_mode = False
            await self.async_send(encode_master_power(True))
            if POWER_ON_SETTLE_SEC > 0:
                await asyncio.sleep(POWER_ON_SETTLE_SEC)

        effect: str | None = data.get("active_effect")
        ocean_on = bool(data.get("ocean_power", True))
        white_on = bool(data.get("white_switch", True))
        rgb_on = bool(data.get("rgb_switch", True))
        laser_on = bool(data.get("laser_switch", True))
        w_bri = int(data.get("white_brightness", 100))
        c_bri = int(data.get("rgb_brightness", 100))
        s_bri = int(data.get("star_brightness", 100))
        c_sat = int(data.get("rgb_saturation", 100))
        raw_rgb = data.get("rgb_color")
        if isinstance(raw_rgb, (list, tuple)) and len(raw_rgb) >= 3:
            try:
                r = max(0, min(255, int(raw_rgb[0])))
                g = max(0, min(255, int(raw_rgb[1])))
                b = max(0, min(255, int(raw_rgb[2])))
            except (TypeError, ValueError):
                r, g, b = 0, 0, 255
        else:
            r, g, b = 0, 0, 255
        o_breathe = bool(data.get("ocean_breathe", False))
        s_breathe = bool(data.get("star_breathe", False))
        speed = max(0, min(3, int(data.get("wave_speed", 2))))

        # 2. Restore Lighting / Scene Mode
        if effect and effect in PRESET_SCENES:
            cat, idx = PRESET_SCENES[effect]
            self.state.active_effect = effect
            await self.async_send(encode_preset_scene(cat, idx))
        elif effect == "Custom Scene" and isinstance(
            data.get("custom_scene"), dict
        ):
            cs = dict(data["custom_scene"])
            raw_stops = cs.pop("colors", [[0, 128, 255]])
            stops: list[tuple[int, int, int]] = []
            if isinstance(raw_stops, list):
                for c in raw_stops[:8]:
                    if isinstance(c, (list, tuple)) and len(c) >= 3:
                        try:
                            stops.append(
                                (
                                    max(0, min(255, int(c[0]))),
                                    max(0, min(255, int(c[1]))),
                                    max(0, min(255, int(c[2]))),
                                )
                            )
                        except (TypeError, ValueError):
                            continue
            if not stops:
                stops = [(0, 128, 255)]
            self.state.active_effect = "Custom Scene"
            self.state.last_custom_scene = {
                "colors": [list(c) for c in stops],
                **cs,
            }
            await self.async_send(encode_custom_scene(stops, **cs))
        elif effect and effect in DUAL_COLOR_PRESETS:
            self.state.ocean_power = ocean_on
            await self.async_send(encode_ocean_power(ocean_on))
            if ocean_on:
                await self.async_send(encode_dual_color(effect))
                dr_r, dr_g, dr_b, dr_mode = DUAL_COLOR_PRESETS[effect]
                white_on = dr_mode == COLOR_MODE_WITH_WHITE
                rgb_on = True
                self.state.rgb_color = (dr_r, dr_g, dr_b)
                await self.async_send(encode_rgb_brightness(c_bri))
                if white_on:
                    await self.async_send(encode_white_brightness(w_bri))
                await self.async_send(encode_ocean_breathe(o_breathe))
                await self.async_send(encode_wave_speed(speed))
            await self.async_send(encode_channels(white_on, rgb_on, laser_on))
            if laser_on:
                await self.async_send(encode_star_brightness(s_bri))
                await self.async_send(encode_star_breathe(s_breathe))
            self.state.active_effect = effect
        else:
            # Manual Ocean Wave + Star Laser state
            self.state.active_effect = None
            self.state.ocean_power = ocean_on
            await self.async_send(encode_ocean_power(ocean_on))
            await self.async_send(encode_channels(white_on, rgb_on, laser_on))
            if ocean_on:
                if rgb_on:
                    self.state.rgb_color = (r, g, b)
                    await self.async_send(
                        encode_rgb_color(r, g, b, COLOR_MODE_WHEEL)
                    )
                    await self.async_send(encode_rgb_brightness(c_bri))
                    await self.async_send(encode_rgb_saturation(c_sat))
                if white_on:
                    await self.async_send(encode_white_brightness(w_bri))
                await self.async_send(encode_ocean_breathe(o_breathe))
                await self.async_send(encode_wave_speed(speed))
            if laser_on:
                await self.async_send(encode_star_brightness(s_bri))
                await self.async_send(encode_star_breathe(s_breathe))

        self.state.white_switch = white_on
        self.state.rgb_switch = rgb_on
        self.state.laser_switch = laser_on
        self.state.white_brightness = w_bri
        self.state.rgb_brightness = c_bri
        self.state.star_brightness = s_bri
        self.state.rgb_saturation = c_sat
        self.state.ocean_breathe = o_breathe
        self.state.star_breathe = s_breathe
        self.state.wave_speed = speed

        # 3. Restore Audio / Built-in White Noise State (if included)
        # NOTE:
        # - Always transmit 5A 26 01 (encode_audio_source(True)) and wait AUDIO_MODE_SETTLE_SEC
        #   before 5A 27 <track> when restoring White Noise; 5A 27 alone will NOT exit Bluetooth
        #   mode after power-on!
        # - Do NOT send opcode 0x28 (encode_loop_mode / tbPulse) when sound_reactive is False —
        #   firmware opcode 0x28 forces B[18] (sound-reactive mic mode) ON in hardware.
        mic_on = bool(data.get("sound_reactive", False))
        if data.get("include_audio", True):
            vol = int(data.get("volume", self.state.volume))
            wn_mode = bool(data.get("white_noise_mode", False))
            wn_track = int(data.get("white_noise_track", 0))
            want_play = bool(data.get("audio_playing", False))

            if wn_mode:
                self.state.white_noise_mode = True
                self.state.white_noise_track = wn_track
                await self.async_send(encode_audio_source(True))
                if AUDIO_MODE_SETTLE_SEC > 0:
                    await asyncio.sleep(AUDIO_MODE_SETTLE_SEC)
                if want_play:
                    self.state.audio_playing = True
                    await self.async_send(encode_white_noise_track(wn_track))
                elif self.state.audio_playing:
                    self.state.audio_playing = False
                    await self.async_send(
                        encode_audio_transport(TRANSPORT_PLAY_PAUSE)
                    )
                self.state.volume = vol
                await self.async_send(encode_volume(vol))
            else:
                self.state.volume = vol
                await self.async_send(encode_volume(vol))
                if self.state.white_noise_mode:
                    self.state.white_noise_mode = False
                    await self.async_send(encode_audio_source(False))
                if want_play and not self.state.audio_playing:
                    self.state.audio_playing = True
                    await self.async_send(
                        encode_audio_transport(TRANSPORT_PLAY_PAUSE)
                    )

        # 4. Restore Sound-Reactive Microphone State AFTER audio commands
        # Always transmit 5A 0C 00 explicitly when mic_on is False so mic mode
        # is guaranteed off even if it was active before recalling the preset.
        if mic_on:
            all_loop = bool(data.get("all_loop", self.state.all_loop))
            sens = int(data.get("mic_sensitivity", 50))
            rhythm = int(data.get("rhythm_scene", 0))
            self.state.all_loop = all_loop
            self.state.mic_sensitivity = sens
            self.state.rhythm_scene = rhythm
            self.state.sound_reactive = True
            await self.async_send(encode_loop_mode(all_loop))
            await self.async_send(encode_mic_sensitivity(sens))
            await self.async_send(encode_rhythm_scene(rhythm))
            await self.async_send(encode_sound_reactive(True))
        else:
            self.state.sound_reactive = False
            await self.async_send(encode_sound_reactive(False))

        # 5. Restore Countdown Sleep Timer (if included)
        if data.get("include_sleep_timer", True):
            mins = int(data.get("sleep_timer_minutes", 0))
            if mins > 0:
                self.state.sleep_timer_hours = mins // 60
                self.state.sleep_timer_minutes = mins % 60
                await self.async_send(encode_sleep_timer_set(mins, True))
            else:
                self.state.sleep_timer_hours = 0
                self.state.sleep_timer_minutes = 0
                await self.async_send(encode_sleep_timer_cancel())

        # 6. Mark active preset & query authoritative 26-byte status
        self.state.active_saved_preset = preset_name
        self._status_event.clear()
        await self.async_send(encode_query_status())
        if self._notify_enabled and STATUS_WAIT_TIMEOUT_SEC > 0:
            try:
                await asyncio.wait_for(
                    self._status_event.wait(), timeout=STATUS_WAIT_TIMEOUT_SEC
                )
            except TimeoutError:
                pass
        self._async_notify_listeners()
