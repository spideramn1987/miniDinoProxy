"""Pure-Python BLE GATT packet encoder and decoder for RS-KLD10 (device_0_2)."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Any

from .const import (
    CH_LASER,
    CH_RGB,
    CH_WHITE,
    COLOR_MODE_WHEEL,
    DUAL_COLOR_PRESETS,
    DUAL_COLOR_SHORT_MAP,
    LOOP_MODE_OPTIONS,
    OP_AUDIO_SOURCE,
    OP_AUDIO_TRANSPORT,
    OP_BREATHE,
    OP_CHANNELS,
    OP_CUSTOM_SCENE,
    OP_LOOP_MODE,
    OP_MASTER_POWER,
    OP_MIC_SENSITIVITY,
    OP_OCEAN_POWER,
    OP_QUERY_STATUS,
    OP_RGB_BRIGHTNESS,
    OP_RGB_COLOR,
    OP_RHYTHM_SCENE,
    OP_SATURATION_OR_STAR,
    OP_SCENE_PRESET,
    OP_SLEEP_TIMER_CANCEL,
    OP_SLEEP_TIMER_SET,
    OP_SOUND_REACTIVE,
    OP_TIME_SYNC,
    OP_TIMER_FIRED,
    OP_VOLUME,
    OP_WAVE_SPEED,
    OP_WHITE_BRIGHTNESS,
    OP_WHITE_NOISE_TRACK,
    PRESET_SCENES,
    PROTO_HEADER,
    RHYTHM_SCENE_OPTIONS,
    TARGET_OCEAN_RGB,
    TARGET_STAR_LASER,
    WAVE_SPEED_OPTIONS,
    WHITE_NOISE_TRACK_OPTIONS,
)


def _clamp(val: int, low: int, high: int) -> int:
    return max(low, min(high, int(val)))


@dataclass
class RSKLD10State:
    """In-memory representation of the RS-KLD10 projector state."""

    connected: bool = False
    reply_status: int = 0
    sleep_timer_hours: int = 0
    sleep_timer_minutes: int = 0
    master_power: bool = True
    ocean_power: bool = True
    white_switch: bool = True
    rgb_switch: bool = True
    laser_switch: bool = True
    white_brightness: int = 100
    rgb_brightness: int = 100
    star_brightness: int = 100
    rgb_color: tuple[int, int, int] = (0, 0, 255)
    rgb_saturation: int = 100
    ocean_breathe: bool = False
    star_breathe: bool = False
    wave_speed: int = 2
    sound_reactive: bool = False
    audio_playing: bool = False
    mic_sensitivity: int = 50
    rhythm_scene: int = 0
    volume: int = 16
    white_noise_mode: bool = False
    white_noise_track: int = 0
    all_loop: bool = True
    active_effect: str | None = None
    active_saved_preset: str | None = None
    last_custom_scene: dict[str, Any] | None = None
    last_timer_triggered: int | None = None

    @property
    def channel_mask(self) -> int:
        """Return the 3-bit channel bitmask for opcode 0x01."""
        mask = 0
        if self.white_switch:
            mask |= CH_WHITE
        if self.rgb_switch:
            mask |= CH_RGB
        if self.laser_switch:
            mask |= CH_LASER
        return mask

    @property
    def sleep_timer_remaining_minutes(self) -> int:
        """Return remaining sleep timer duration in total minutes."""
        return self.sleep_timer_hours * 60 + self.sleep_timer_minutes

    @property
    def wave_speed_name(self) -> str:
        """Return human-readable wave speed option."""
        idx = _clamp(self.wave_speed, 0, len(WAVE_SPEED_OPTIONS) - 1)
        return WAVE_SPEED_OPTIONS[idx]

    @property
    def audio_source_name(self) -> str:
        """Return human-readable audio source option."""
        return "White Noise" if self.white_noise_mode else "Bluetooth"

    @property
    def loop_mode_name(self) -> str:
        """Return human-readable loop mode option."""
        return LOOP_MODE_OPTIONS[1 if self.all_loop else 0]

    @property
    def rhythm_scene_name(self) -> str:
        """Return human-readable music rhythm scene option."""
        idx = _clamp(self.rhythm_scene, 0, len(RHYTHM_SCENE_OPTIONS) - 1)
        return RHYTHM_SCENE_OPTIONS[idx]

    @property
    def white_noise_track_name(self) -> str:
        """Return human-readable white noise track option."""
        idx = _clamp(self.white_noise_track, 0, len(WHITE_NOISE_TRACK_OPTIONS) - 1)
        return WHITE_NOISE_TRACK_OPTIONS[idx]

    def as_attributes(self) -> dict[str, Any]:
        """Serialize full device state for Home Assistant extra_state_attributes & custom card."""
        return {
            "connected": self.connected,
            "master_power": self.master_power,
            "ocean_power": self.ocean_power,
            "white_switch": self.white_switch,
            "rgb_switch": self.rgb_switch,
            "laser_switch": self.laser_switch,
            "channel_mask": self.channel_mask,
            "white_brightness": self.white_brightness,
            "rgb_brightness": self.rgb_brightness,
            "star_brightness": self.star_brightness,
            "rgb_color": list(self.rgb_color),
            "rgb_saturation": self.rgb_saturation,
            "ocean_breathe": self.ocean_breathe,
            "star_breathe": self.star_breathe,
            "wave_speed": self.wave_speed,
            "wave_speed_name": self.wave_speed_name,
            "sound_reactive": self.sound_reactive,
            "audio_playing": self.audio_playing,
            "mic_sensitivity": self.mic_sensitivity,
            "rhythm_scene": self.rhythm_scene,
            "rhythm_scene_name": self.rhythm_scene_name,
            "volume": self.volume,
            "white_noise_mode": self.white_noise_mode,
            "audio_source": self.audio_source_name,
            "white_noise_track": self.white_noise_track,
            "white_noise_track_name": self.white_noise_track_name,
            "all_loop": self.all_loop,
            "loop_mode": self.loop_mode_name,
            "sleep_timer_hours": self.sleep_timer_hours,
            "sleep_timer_minutes": self.sleep_timer_minutes,
            "sleep_timer_remaining_minutes": self.sleep_timer_remaining_minutes,
            "active_effect": self.active_effect,
            "active_saved_preset": self.active_saved_preset,
            "last_timer_triggered": self.last_timer_triggered,
        }


# ---------------------------------------------------------------------------
# Packet Encoders (TX -> 0xFFE1)
# ---------------------------------------------------------------------------


def encode_time_sync(now: datetime | None = None) -> bytes:
    """Encode 9-byte wall-clock time sync packet (0x02)."""
    dt = now or datetime.now()
    year_hi = (dt.year >> 8) & 0xFF
    year_lo = dt.year & 0xFF
    return bytes(
        [
            PROTO_HEADER,
            OP_TIME_SYNC,
            year_hi,
            year_lo,
            dt.month & 0xFF,
            dt.day & 0xFF,
            dt.hour & 0xFF,
            dt.minute & 0xFF,
            dt.second & 0xFF,
        ]
    )


def encode_query_status() -> bytes:
    """Encode 2-byte status request packet (5A 22)."""
    return bytes([PROTO_HEADER, OP_QUERY_STATUS])


def encode_master_power(on: bool) -> bytes:
    """Encode master power packet (5A 23 00|01)."""
    return bytes([PROTO_HEADER, OP_MASTER_POWER, 0x01 if on else 0x00])


def encode_ocean_power(on: bool) -> bytes:
    """Encode Ocean Wave sub-power packet (5A 24 00|01)."""
    return bytes([PROTO_HEADER, OP_OCEAN_POWER, 0x01 if on else 0x00])


def encode_channels(white: bool, rgb: bool, laser: bool) -> bytes:
    """Encode 3-bit light channel bitmask packet (5A 01 <mask>)."""
    mask = (
        (CH_WHITE if white else 0)
        | (CH_RGB if rgb else 0)
        | (CH_LASER if laser else 0)
    )
    return bytes([PROTO_HEADER, OP_CHANNELS, mask])


def encode_white_brightness(percent: int) -> bytes:
    """Encode white LED brightness 1-100% (5A 03 <01..64>)."""
    return bytes([PROTO_HEADER, OP_WHITE_BRIGHTNESS, _clamp(percent, 1, 100)])


def encode_rgb_color(
    r: int, g: int, b: int, mode: int = COLOR_MODE_WHEEL
) -> bytes:
    """Encode RGB color & white-inclusion mode (5A 04 <R> <G> <B> <mode>)."""
    return bytes(
        [
            PROTO_HEADER,
            OP_RGB_COLOR,
            _clamp(r, 0, 255),
            _clamp(g, 0, 255),
            _clamp(b, 0, 255),
            _clamp(mode, 0, 2),
        ]
    )


def encode_dual_color(preset: str) -> bytes:
    """Encode one of the 6 dual-color preset chips (RB, RG, RW, BG, BW, GW)."""
    canonical = DUAL_COLOR_SHORT_MAP.get(preset.strip().upper(), preset.strip())
    if canonical not in DUAL_COLOR_PRESETS:
        raise ValueError(f"Unknown dual-color preset: {preset}")
    r, g, b, mode = DUAL_COLOR_PRESETS[canonical]
    return encode_rgb_color(r, g, b, mode)


def encode_rgb_brightness(percent: int) -> bytes:
    """Encode RGB colour brightness 1-100% (5A 05 <01..64>)."""
    return bytes([PROTO_HEADER, OP_RGB_BRIGHTNESS, _clamp(percent, 1, 100)])


def encode_rgb_saturation(percent: int) -> bytes:
    """Encode Ocean Wave RGB saturation 1-100% (5A 06 00 <01..64>)."""
    return bytes(
        [
            PROTO_HEADER,
            OP_SATURATION_OR_STAR,
            TARGET_OCEAN_RGB,
            _clamp(percent, 1, 100),
        ]
    )


def encode_star_brightness(percent: int) -> bytes:
    """Encode green Star Laser brightness 1-100% (5A 06 01 <01..64>)."""
    return bytes(
        [
            PROTO_HEADER,
            OP_SATURATION_OR_STAR,
            TARGET_STAR_LASER,
            _clamp(percent, 1, 100),
        ]
    )


def encode_wave_speed(speed: int) -> bytes:
    """Encode Ocean Wave motor speed 0-3 (5A 07 <00..03>)."""
    return bytes([PROTO_HEADER, OP_WAVE_SPEED, _clamp(speed, 0, 3)])


def encode_ocean_breathe(on: bool) -> bytes:
    """Encode Ocean Wave breathe toggle (5A 08 00 <00|01>)."""
    return bytes(
        [PROTO_HEADER, OP_BREATHE, TARGET_OCEAN_RGB, 0x01 if on else 0x00]
    )


def encode_star_breathe(on: bool) -> bytes:
    """Encode Star Laser breathe toggle (5A 08 01 <00|01>)."""
    return bytes(
        [PROTO_HEADER, OP_BREATHE, TARGET_STAR_LASER, 0x01 if on else 0x00]
    )


def encode_audio_transport(command: int) -> bytes:
    """Encode audio transport command (5A 0A <00=play/pause, 01=prev, 02=next>)."""
    return bytes([PROTO_HEADER, OP_AUDIO_TRANSPORT, _clamp(command, 0, 2)])


def encode_mic_sensitivity(percent: int) -> bytes:
    """Encode sound-reactive mic sensitivity 0-100% (5A 0B <00..64>)."""
    return bytes([PROTO_HEADER, OP_MIC_SENSITIVITY, _clamp(percent, 0, 100)])


def encode_sound_reactive(on: bool) -> bytes:
    """Encode sound-reactive microphone rhythm toggle (5A 0C <00|01>)."""
    return bytes([PROTO_HEADER, OP_SOUND_REACTIVE, 0x01 if on else 0x00])


def encode_rhythm_scene(scene_idx: int) -> bytes:
    """Encode music rhythm scene 0-4 (5A 0D <00..04>)."""
    return bytes([PROTO_HEADER, OP_RHYTHM_SCENE, _clamp(scene_idx, 0, 4)])


def encode_volume(volume: int) -> bytes:
    """Encode speaker volume 0-30 (5A 0E <00..1E>)."""
    return bytes([PROTO_HEADER, OP_VOLUME, _clamp(volume, 0, 30)])


def encode_sleep_timer_set(
    total_minutes: int, device_currently_on: bool = True
) -> bytes:
    """Encode countdown sleep timer 1-240 min (5A 10 <mode> <HH> <MM>)."""
    mins = _clamp(total_minutes, 1, 240)
    hours = mins // 60
    rem_mins = mins % 60
    mode = 0x01 if device_currently_on else 0x00
    return bytes([PROTO_HEADER, OP_SLEEP_TIMER_SET, mode, hours, rem_mins])


def encode_sleep_timer_cancel() -> bytes:
    """Encode cancel countdown sleep timer (5A 11)."""
    return bytes([PROTO_HEADER, OP_SLEEP_TIMER_CANCEL])


def encode_preset_scene(category: int, index: int) -> bytes:
    """Encode built-in preset scene activation (5A 17 <cat> <idx>)."""
    return bytes(
        [
            PROTO_HEADER,
            OP_SCENE_PRESET,
            _clamp(category, 0, 4),
            _clamp(index, 0, 21),
        ]
    )


def encode_preset_scene_by_name(scene_name: str) -> bytes:
    """Encode one of the 48 built-in scenes by its 'Category: Name' key."""
    if scene_name not in PRESET_SCENES:
        raise ValueError(f"Unknown preset scene: {scene_name}")
    cat, idx = PRESET_SCENES[scene_name]
    return encode_preset_scene(cat, idx)


def encode_custom_scene(
    colors: list[tuple[int, int, int]],
    *,
    color_brightness: int = 100,
    color_action: int = 2,
    change_rate: int = 70,
    wave_speed: int = 2,
    laser_enabled: bool = True,
    laser_brightness: int = 80,
    laser_breathe: bool = False,
    white_enabled: bool = False,
    white_brightness: int = 80,
    white_action: int = 0,
    white_rate: int = 70,
) -> bytes:
    """Encode custom multi-color scene packet (opcode 0x18)."""
    rgb_stops = list(colors)[:8] or [(0, 128, 255)]
    mask = (
        (CH_WHITE if white_enabled else 0)
        | (CH_RGB if rgb_stops else 0)
        | (CH_LASER if laser_enabled else 0)
    )
    payload = bytearray(
        [
            PROTO_HEADER,
            OP_CUSTOM_SCENE,
            mask,
            _clamp(laser_brightness, 1, 100),
            0x01 if laser_breathe else 0x00,
            _clamp(wave_speed, 0, 3),
            _clamp(white_action, 0, 2),
            1,
            _clamp(white_brightness, 1, 100),
            _clamp(white_rate, 1, 100),
            _clamp(color_action, 0, 2),
            len(rgb_stops),
        ]
    )
    bri = _clamp(color_brightness, 1, 100)
    for r, g, b in rgb_stops:
        payload.extend(
            [_clamp(r, 0, 255), _clamp(g, 0, 255), _clamp(b, 0, 255), bri]
        )
    payload.append(_clamp(change_rate, 1, 100))
    return bytes(payload)


def encode_audio_source(white_noise: bool) -> bytes:
    """Encode audio source mode (5A 26 <00=Bluetooth, 01=White Noise>)."""
    return bytes([PROTO_HEADER, OP_AUDIO_SOURCE, 0x01 if white_noise else 0x00])


def encode_white_noise_track(track_idx: int) -> bytes:
    """Encode built-in white noise track 0-7 (5A 27 <00..07>)."""
    return bytes(
        [PROTO_HEADER, OP_WHITE_NOISE_TRACK, _clamp(track_idx, 0, 7)]
    )


def encode_loop_mode(all_loop: bool) -> bytes:
    """Encode white noise loop mode (5A 28 <00=Single Repeat, 01=All Loop>)."""
    return bytes([PROTO_HEADER, OP_LOOP_MODE, 0x01 if all_loop else 0x00])


# ---------------------------------------------------------------------------
# Notification Decoder (RX <- 0xFFE2)
# ---------------------------------------------------------------------------


def apply_notification(state: RSKLD10State, data: bytes | bytearray) -> bool:
    """Decode an incoming 0xFFE2 notification and mutate `state` in place.

    Returns True if `data` was a recognized RS-KLD10 frame.
    """
    if len(data) < 3 or data[0] != PROTO_HEADER:
        return False

    opcode = data[1]

    if opcode == OP_QUERY_STATUS and len(data) >= 26:
        state.reply_status = data[2]
        state.sleep_timer_hours = _clamp(data[3], 0, 4)
        state.sleep_timer_minutes = _clamp(data[4], 0, 59)
        state.master_power = data[5] == 0x01
        state.ocean_power = data[6] == 0x01
        mask = data[7]
        state.white_switch = bool(mask & CH_WHITE)
        state.rgb_switch = bool(mask & CH_RGB)
        state.laser_switch = bool(mask & CH_LASER)
        state.white_brightness = _clamp(data[8], 1, 100)
        state.rgb_brightness = _clamp(data[9], 1, 100)
        state.star_brightness = _clamp(data[10], 1, 100)
        state.rgb_color = (data[11], data[12], data[13])
        state.rgb_saturation = _clamp(data[14], 1, 100)
        state.ocean_breathe = data[15] == 0x01
        state.star_breathe = data[16] == 0x01
        state.wave_speed = _clamp(data[17], 0, 3)
        state.sound_reactive = data[18] == 0x01
        state.audio_playing = data[19] == 0x01
        state.mic_sensitivity = _clamp(data[20], 0, 100)
        state.rhythm_scene = _clamp(data[21], 0, 4)
        state.volume = _clamp(data[22], 0, 30)
        state.white_noise_mode = data[23] == 0x01
        state.white_noise_track = _clamp(data[24], 0, 7)
        state.all_loop = data[25] == 0x01
        return True

    if opcode == OP_AUDIO_TRANSPORT:
        state.audio_playing = data[2] == 0x01
        return True

    if opcode == OP_TIMER_FIRED:
        state.last_timer_triggered = data[2]
        return True

    return False
