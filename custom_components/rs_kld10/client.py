"""Async BLE GATT client for the RS-KLD10 Star Projector via Home Assistant Bluetooth / BLE Proxy."""

from __future__ import annotations

import asyncio
from collections.abc import Callable
import logging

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


class RSKLD10Coordinator:
    """Manage BLE connection, notifications, and command serialization for an RS-KLD10."""

    def __init__(self, hass: HomeAssistant, address: str, name: str) -> None:
        """Initialize the RS-KLD10 BLE coordinator."""
        self.hass = hass
        self.address = address.upper()
        self.name = name
        self.state = RSKLD10State()
        self._client: BleakClient | None = None
        self._connect_lock = asyncio.Lock()
        self._write_lock = asyncio.Lock()
        self._listeners: set[Callable[[], None]] = set()
        self._reconnect_task: asyncio.Task[None] | None = None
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

    async def async_start(self) -> None:
        """Perform initial non-blocking connection attempt on entry setup."""
        self._stopping = False
        self.hass.async_create_background_task(
            self._async_connect_with_retry(),
            f"rs_kld10_connect_{self.address}",
        )

    async def async_stop(self) -> None:
        """Disconnect cleanly on config entry unload."""
        self._stopping = True
        if self._reconnect_task and not self._reconnect_task.done():
            self._reconnect_task.cancel()
        async with self._connect_lock:
            client = self._client
            self._client = None
            self.state.connected = False
            if client and client.is_connected:
                try:
                    await client.stop_notify(NOTIFY_CHAR_UUID)
                except BleakError:
                    pass
                try:
                    await client.disconnect()
                except BleakError:
                    pass
        self._async_notify_listeners()

    def _on_disconnected(self, _client: BleakClient) -> None:
        """Handle unexpected BLE disconnect and schedule background reconnect."""
        _LOGGER.debug("RS-KLD10 (%s) disconnected", self.address)
        self._client = None
        self.state.connected = False
        self.hass.loop.call_soon_threadsafe(self._async_notify_listeners)
        if not self._stopping:
            self.hass.loop.call_soon_threadsafe(self._schedule_reconnect)

    @callback
    def _schedule_reconnect(self) -> None:
        if self._stopping:
            return
        if self._reconnect_task and not self._reconnect_task.done():
            return
        self._reconnect_task = self.hass.async_create_background_task(
            self._async_reconnect_loop(),
            f"rs_kld10_reconnect_{self.address}",
        )

    async def _async_reconnect_loop(self) -> None:
        """Retry connecting cleanly when device returns to BLE proxy range."""
        backoff = 5
        while not self._stopping and not self.state.connected:
            await asyncio.sleep(backoff)
            if self._stopping:
                return
            if self._resolve_ble_device() is not None:
                try:
                    await self.async_ensure_connected()
                    return
                except BleakError as err:
                    _LOGGER.debug(
                        "RS-KLD10 (%s) reconnect attempt failed: %s",
                        self.address,
                        err,
                    )
            backoff = min(backoff * 2, 60)

    async def _async_connect_with_retry(self) -> None:
        try:
            await self.async_ensure_connected()
        except BleakError as err:
            _LOGGER.warning(
                "Initial BLE connection to RS-KLD10 (%s) deferred: %s",
                self.address,
                err,
            )
            self._schedule_reconnect()

    def _on_notification(
        self, _characteristic: BleakGATTCharacteristic, data: bytearray
    ) -> None:
        """Handle incoming 0xFFE2 GATT notifications from the projector."""
        _LOGGER.debug("RS-KLD10 (%s) RX: %s", self.address, data.hex(" "))
        if apply_notification(self.state, data):
            self.hass.loop.call_soon_threadsafe(self._async_notify_listeners)

    async def async_ensure_connected(self) -> BleakClient:
        """Establish a GATT connection and subscribe to 0xFFE2 notifications."""
        if self._client and self._client.is_connected:
            return self._client

        async with self._connect_lock:
            if self._client and self._client.is_connected:
                return self._client

            ble_device = self._resolve_ble_device()
            if ble_device is None:
                raise BleakError(
                    f"RS-KLD10 ({self.address}) is not currently visible to any Home Assistant Bluetooth adapter or BLE Proxy"
                )

            _LOGGER.debug(
                "Connecting to RS-KLD10 (%s) via %s",
                self.address,
                ble_device.name or self.name,
            )
            client = await establish_connection(
                BleakClient,
                ble_device,
                self.name,
                disconnected_callback=self._on_disconnected,
                ble_device_callback=self._resolve_ble_device,
                max_attempts=3,
            )
            await client.start_notify(NOTIFY_CHAR_UUID, self._on_notification)
            self._client = client
            self.state.connected = True

            # Sync wall clock (0x02) and request full 26-byte status snapshot (0x22)
            await client.write_gatt_char(
                WRITE_CHAR_UUID, encode_time_sync(), response=False
            )
            await asyncio.sleep(0.08)
            await client.write_gatt_char(
                WRITE_CHAR_UUID, encode_query_status(), response=False
            )
            self._async_notify_listeners()
            return client

    async def async_send(self, payload: bytes) -> None:
        """Write a raw command frame to 0xFFE1 (Write Without Response)."""
        async with self._write_lock:
            client = await self.async_ensure_connected()
            _LOGGER.debug(
                "RS-KLD10 (%s) TX: %s", self.address, payload.hex(" ")
            )
            await client.write_gatt_char(
                WRITE_CHAR_UUID, payload, response=False
            )
        self._async_notify_listeners()

    @callback
    def async_handle_advertisement(self) -> None:
        """Trigger background connect as soon as a BLE proxy sees the device advertise."""
        if not self.state.connected and not self._stopping:
            self._schedule_reconnect()

    # -----------------------------------------------------------------------
    # High-level Device Control Methods
    # -----------------------------------------------------------------------

    async def async_refresh_status(self) -> None:
        """Poll 26-byte status packet (5A 22)."""
        await self.async_send(encode_query_status())

    async def async_set_master_power(self, on: bool) -> None:
        """Turn entire projector on or off (5A 23)."""
        self.state.master_power = on
        await self.async_send(encode_master_power(on))

    async def async_set_ocean_power(self, on: bool) -> None:
        """Turn Ocean Wave LEDs on or off as a group without affecting Star Laser (5A 24)."""
        if on and not self.state.master_power:
            await self.async_set_master_power(True)
            await asyncio.sleep(0.05)
        self.state.ocean_power = on
        await self.async_send(encode_ocean_power(on))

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
            await asyncio.sleep(0.05)
        if (new_w or new_rgb) and not self.state.ocean_power:
            self.state.ocean_power = True
            await self.async_send(encode_ocean_power(True))
            await asyncio.sleep(0.05)
        self.state.white_switch = new_w
        self.state.rgb_switch = new_rgb
        self.state.laser_switch = new_laser
        await self.async_send(encode_channels(new_w, new_rgb, new_laser))

    async def async_set_white_brightness(self, percent: int) -> None:
        """Set White LED brightness 1-100% (5A 03)."""
        self.state.white_brightness = max(1, min(100, percent))
        await self.async_send(encode_white_brightness(self.state.white_brightness))

    async def async_set_rgb_color(
        self, r: int, g: int, b: int, mode: int = COLOR_MODE_WHEEL
    ) -> None:
        """Set Ocean Wave RGB color (5A 04)."""
        if not self.state.master_power:
            await self.async_set_master_power(True)
            await asyncio.sleep(0.05)
        if not self.state.ocean_power:
            await self.async_set_ocean_power(True)
            await asyncio.sleep(0.05)
        if not self.state.rgb_switch:
            await self.async_set_channels(rgb=True)
            await asyncio.sleep(0.05)
        self.state.rgb_color = (r, g, b)
        if mode == COLOR_MODE_WHEEL:
            self.state.active_effect = None
        elif mode == COLOR_MODE_WITH_WHITE:
            self.state.white_switch = True
        else:
            self.state.white_switch = False
        await self.async_send(encode_rgb_color(r, g, b, mode))

    async def async_set_dual_color(self, preset: str) -> None:
        """Activate one of the 6 dual-color chips (RB, RG, RW, BG, BW, GW)."""
        canonical = DUAL_COLOR_SHORT_MAP.get(
            preset.strip().upper(), preset.strip()
        )
        if canonical not in DUAL_COLOR_PRESETS:
            raise ValueError(f"Unsupported dual-color preset: {preset}")
        if not self.state.master_power:
            await self.async_set_master_power(True)
            await asyncio.sleep(0.05)
        if not self.state.ocean_power:
            await self.async_set_ocean_power(True)
            await asyncio.sleep(0.05)
        r, g, b, mode = DUAL_COLOR_PRESETS[canonical]
        self.state.rgb_color = (r, g, b)
        self.state.rgb_switch = True
        self.state.white_switch = mode == COLOR_MODE_WITH_WHITE
        self.state.active_effect = canonical
        await self.async_send(encode_dual_color(canonical))

    async def async_set_rgb_brightness(self, percent: int) -> None:
        """Set Ocean Wave RGB brightness 1-100% (5A 05)."""
        self.state.rgb_brightness = max(1, min(100, percent))
        await self.async_send(encode_rgb_brightness(self.state.rgb_brightness))

    async def async_set_rgb_saturation(self, percent: int) -> None:
        """Set Ocean Wave RGB saturation 1-100% (5A 06 00)."""
        self.state.rgb_saturation = max(1, min(100, percent))
        await self.async_send(encode_rgb_saturation(self.state.rgb_saturation))

    async def async_set_star_brightness(self, percent: int) -> None:
        """Set green Star Laser brightness 1-100% (5A 06 01)."""
        self.state.star_brightness = max(1, min(100, percent))
        await self.async_send(encode_star_brightness(self.state.star_brightness))

    async def async_set_wave_speed(self, speed: int) -> None:
        """Set Ocean Wave motor speed 0-3 (5A 07)."""
        self.state.wave_speed = max(0, min(3, speed))
        await self.async_send(encode_wave_speed(self.state.wave_speed))

    async def async_set_ocean_breathe(self, on: bool) -> None:
        """Toggle Ocean Wave breathing mode (5A 08 00)."""
        self.state.ocean_breathe = on
        await self.async_send(encode_ocean_breathe(on))

    async def async_set_star_breathe(self, on: bool) -> None:
        """Toggle Star Laser breathing mode (5A 08 01)."""
        self.state.star_breathe = on
        await self.async_send(encode_star_breathe(on))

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
            await asyncio.sleep(0.05)

        if scene_name is not None:
            if scene_name not in PRESET_SCENES:
                raise ValueError(f"Unknown preset scene: {scene_name}")
            cat, idx = PRESET_SCENES[scene_name]
            self.state.active_effect = scene_name
        elif category is not None and index is not None:
            cat, idx = category, index
            for k, v in PRESET_SCENES.items():
                if v == (cat, idx):
                    self.state.active_effect = k
                    break
        else:
            raise ValueError("Provide either scene_name or both category and index")

        await self.async_send(encode_preset_scene(cat, idx))

    async def async_set_custom_scene(
        self, colors: list[tuple[int, int, int]], **kwargs: int | bool
    ) -> None:
        """Upload and activate a custom multi-step scene (5A 18 ...)."""
        if not self.state.master_power:
            await self.async_set_master_power(True)
            await asyncio.sleep(0.05)
        self.state.active_effect = "Custom Scene"
        payload = encode_custom_scene(colors, **kwargs)  # type: ignore[arg-type]
        await self.async_send(payload)

    async def async_set_audio_source(self, white_noise: bool) -> None:
        """Switch between Bluetooth speaker (False) and Built-in White Noise (True) (5A 26)."""
        self.state.white_noise_mode = white_noise
        await self.async_send(encode_audio_source(white_noise))

    async def async_set_white_noise_track(self, track_idx: int) -> None:
        """Select built-in white noise track 0-7 (5A 27) and mark White Noise mode active."""
        self.state.white_noise_mode = True
        self.state.white_noise_track = max(0, min(7, track_idx))
        self.state.audio_playing = True
        await self.async_send(encode_white_noise_track(self.state.white_noise_track))

    async def async_set_loop_mode(self, all_loop: bool) -> None:
        """Set white noise loop mode: False = Single Repeat, True = All Loop (5A 28)."""
        self.state.all_loop = all_loop
        await self.async_send(encode_loop_mode(all_loop))

    async def async_audio_play_pause(self) -> None:
        """Toggle audio playback (5A 0A 00)."""
        self.state.audio_playing = not self.state.audio_playing
        await self.async_send(encode_audio_transport(TRANSPORT_PLAY_PAUSE))

    async def async_audio_previous(self) -> None:
        """Skip to previous track (5A 0A 01)."""
        self.state.audio_playing = True
        await self.async_send(encode_audio_transport(TRANSPORT_PREVIOUS))

    async def async_audio_next(self) -> None:
        """Skip to next track (5A 0A 02)."""
        self.state.audio_playing = True
        await self.async_send(encode_audio_transport(TRANSPORT_NEXT))

    async def async_set_volume(self, volume: int) -> None:
        """Set speaker volume 0-30 (5A 0E)."""
        self.state.volume = max(0, min(30, volume))
        await self.async_send(encode_volume(self.state.volume))

    async def async_set_sound_reactive(self, on: bool) -> None:
        """Toggle sound-reactive microphone rhythm mode (5A 0C)."""
        self.state.sound_reactive = on
        await self.async_send(encode_sound_reactive(on))

    async def async_set_mic_sensitivity(self, percent: int) -> None:
        """Set microphone sensitivity 0-100% (5A 0B)."""
        self.state.mic_sensitivity = max(0, min(100, percent))
        await self.async_send(encode_mic_sensitivity(self.state.mic_sensitivity))

    async def async_set_rhythm_scene(self, scene_idx: int) -> None:
        """Set sound-reactive music rhythm scene 0-4 (5A 0D)."""
        self.state.rhythm_scene = max(0, min(4, scene_idx))
        await self.async_send(encode_rhythm_scene(self.state.rhythm_scene))

    async def async_set_sleep_timer(self, minutes: int) -> None:
        """Set countdown sleep timer (1-240 min -> 5A 10, 0 -> cancel 5A 11)."""
        if minutes <= 0:
            await self.async_cancel_sleep_timer()
            return
        mins = max(1, min(240, minutes))
        self.state.sleep_timer_hours = mins // 60
        self.state.sleep_timer_minutes = mins % 60
        await self.async_send(
            encode_sleep_timer_set(mins, self.state.master_power)
        )

    async def async_cancel_sleep_timer(self) -> None:
        """Cancel countdown sleep timer (5A 11)."""
        self.state.sleep_timer_hours = 0
        self.state.sleep_timer_minutes = 0
        await self.async_send(encode_sleep_timer_cancel())
