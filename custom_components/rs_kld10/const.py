"""Constants for the RS-KLD10 (Mini Dinosaur Egg) BLE integration."""

from __future__ import annotations

DOMAIN = "rs_kld10"

CONF_ADDRESS = "address"
CONF_AUTO_REGISTER_CARD = "auto_register_card"

FRONTEND_URL_PATH = "/rs_kld10/rs-kld10-card.js"
CARD_VERSION = "1.1.8"

# Input & Storage Safety Bounds
MAX_PRESET_NAME_LEN = 64
MAX_SAVED_PRESETS = 50
MIN_RAW_COMMAND_BYTES = 2
MAX_RAW_COMMAND_BYTES = 64
MAX_CUSTOM_SCENE_STOPS = 8

# BLE GATT UUIDs
SERVICE_UUID = "0000ffe0-0000-1000-8000-00805f9b34fb"
WRITE_CHAR_UUID = "0000ffe1-0000-1000-8000-00805f9b34fb"
NOTIFY_CHAR_UUID = "0000ffe2-0000-1000-8000-00805f9b34fb"

KNOWN_LOCAL_NAMES = ("RS-KLD10-APP", "RS-KLD10", "BL-APP")

# Protocol Header & Opcodes (com.zoqin.bolang / device_0_2)
PROTO_HEADER = 0x5A

OP_CHANNELS = 0x01
OP_TIME_SYNC = 0x02
OP_WHITE_BRIGHTNESS = 0x03
OP_RGB_COLOR = 0x04
OP_RGB_BRIGHTNESS = 0x05
OP_SATURATION_OR_STAR = 0x06
OP_WAVE_SPEED = 0x07
OP_BREATHE = 0x08
OP_AUDIO_TRANSPORT = 0x0A
OP_MIC_SENSITIVITY = 0x0B
OP_SOUND_REACTIVE = 0x0C
OP_RHYTHM_SCENE = 0x0D
OP_VOLUME = 0x0E
OP_SLEEP_TIMER_SET = 0x10
OP_SLEEP_TIMER_CANCEL = 0x11
OP_SCENE_PRESET = 0x17
OP_CUSTOM_SCENE = 0x18
OP_RESTORE_NON_SCENE = 0x21
OP_QUERY_STATUS = 0x22
OP_MASTER_POWER = 0x23
OP_OCEAN_POWER = 0x24
OP_TIMER_FIRED = 0x25
OP_AUDIO_SOURCE = 0x26
OP_WHITE_NOISE_TRACK = 0x27
OP_LOOP_MODE = 0x28

# Channel Bitmask (0x01)
CH_WHITE = 0x01
CH_RGB = 0x02
CH_LASER = 0x04

# Color Modes (0x04)
COLOR_MODE_WHEEL = 0x00
COLOR_MODE_WITH_WHITE = 0x01
COLOR_MODE_WITHOUT_WHITE = 0x02

# Sub-targets for 0x06 and 0x08
TARGET_OCEAN_RGB = 0x00
TARGET_STAR_LASER = 0x01

# Transport Commands (0x0A)
TRANSPORT_PLAY_PAUSE = 0x00
TRANSPORT_PREVIOUS = 0x01
TRANSPORT_NEXT = 0x02

# Dual-Color Presets: name -> (R, G, B, mode)
DUAL_COLOR_PRESETS: dict[str, tuple[int, int, int, int]] = {
    "Dual: RB": (255, 0, 255, COLOR_MODE_WITHOUT_WHITE),
    "Dual: RG": (255, 255, 0, COLOR_MODE_WITHOUT_WHITE),
    "Dual: RW": (255, 0, 0, COLOR_MODE_WITH_WHITE),
    "Dual: BG": (0, 255, 255, COLOR_MODE_WITHOUT_WHITE),
    "Dual: BW": (0, 0, 255, COLOR_MODE_WITH_WHITE),
    "Dual: GW": (0, 255, 0, COLOR_MODE_WITH_WHITE),
}

# Short aliases accepted by rs_kld10.set_dual_color service
DUAL_COLOR_SHORT_MAP: dict[str, str] = {
    "RB": "Dual: RB",
    "RG": "Dual: RG",
    "RW": "Dual: RW",
    "BG": "Dual: BG",
    "BW": "Dual: BW",
    "GW": "Dual: GW",
}

# All 48 Built-in Preset Scenes across 5 categories (0x17 <cat> <idx>)
SCENE_CATEGORIES: tuple[str, ...] = (
    "Passion",
    "Nature",
    "Medley",
    "Festival",
    "Theme",
)

PRESET_SCENES: dict[str, tuple[int, int]] = {
    # Category 0: Passion (3)
    "Passion: Single colors": (0, 0x00),
    "Passion: Mixed colors": (0, 0x01),
    "Passion: Multi-colors": (0, 0x02),
    # Category 1: Nature (11)
    "Nature: Spring": (1, 0x00),
    "Nature: Summer": (1, 0x01),
    "Nature: Autumn": (1, 0x02),
    "Nature: Winter": (1, 0x03),
    "Nature: Coral red": (1, 0x04),
    "Nature: Tangerine": (1, 0x05),
    "Nature: Light yellow": (1, 0x06),
    "Nature: Emerald": (1, 0x07),
    "Nature: Aquamarine": (1, 0x08),
    "Nature: Dodger blue": (1, 0x09),
    "Nature: Violet": (1, 0x0A),
    # Category 2: Medley (22)
    "Medley: Dynamic": (2, 0x00),
    "Medley: Prairie": (2, 0x01),
    "Medley: Multi-colors": (2, 0x02),
    "Medley: Splendid": (2, 0x03),
    "Medley: Gorgeous": (2, 0x04),
    "Medley: Blue Sky": (2, 0x05),
    "Medley: Sunrise": (2, 0x06),
    "Medley: Sunset": (2, 0x07),
    "Medley: Ocean": (2, 0x08),
    "Medley: Forest": (2, 0x09),
    "Medley: Campfire": (2, 0x0A),
    "Medley: Strobe": (2, 0x0B),
    "Medley: Flash": (2, 0x0C),
    "Medley: Breathe": (2, 0x0D),
    "Medley: Dreamlike": (2, 0x0E),
    "Medley: Mediterranean": (2, 0x0F),
    "Medley: Flashing": (2, 0x10),
    "Medley: Romance": (2, 0x11),
    "Medley: Passion": (2, 0x12),
    "Medley: Soft": (2, 0x13),
    "Medley: Peace": (2, 0x14),
    "Medley: Leisure": (2, 0x15),
    # Category 3: Festival (9)
    "Festival: Birthday": (3, 0x00),
    "Festival: Anniversary": (3, 0x01),
    "Festival: Independent": (3, 0x02),
    "Festival: Victory": (3, 0x03),
    "Festival: Easter": (3, 0x04),
    "Festival: Halloween": (3, 0x05),
    "Festival: Christmas": (3, 0x06),
    "Festival: Valentine": (3, 0x07),
    "Festival: Thanksgiving": (3, 0x08),
    # Category 4: Theme (3)
    "Theme: Romance": (4, 0x00),
    "Theme: Gallop": (4, 0x01),
    "Theme: Motivated": (4, 0x02),
}

PRESET_SCENE_BY_CODE: dict[tuple[int, int], str] = {
    code: name for name, code in PRESET_SCENES.items()
}

ALL_LIGHT_EFFECTS: list[str] = [
    *DUAL_COLOR_PRESETS.keys(),
    *PRESET_SCENES.keys(),
]

WAVE_SPEED_OPTIONS: list[str] = ["Stop", "Slow", "Medium", "Fast"]
AUDIO_SOURCE_OPTIONS: list[str] = ["Bluetooth", "White Noise"]
LOOP_MODE_OPTIONS: list[str] = ["Single Repeat", "All Loop"]
RHYTHM_SCENE_OPTIONS: list[str] = [
    "Rock",
    "Jazz",
    "Classical",
    "Ball Game",
    "Game",
]
WHITE_NOISE_TRACK_OPTIONS: list[str] = [
    "Ocean Waves",
    "White Noise",
    "Summer Night",
    "Thunderstorm",
    "Mountain Stream",
    "Rain",
    "Train",
    "Dinosaur Roar",
]

# Custom Services
SERVICE_SET_DUAL_COLOR = "set_dual_color"
SERVICE_SET_PRESET_SCENE = "set_preset_scene"
SERVICE_SET_CUSTOM_SCENE = "set_custom_scene"
SERVICE_SEND_RAW_COMMAND = "send_raw_command"
SERVICE_SAVE_PRESET = "save_preset"
SERVICE_ACTIVATE_PRESET = "activate_preset"
SERVICE_DELETE_PRESET = "delete_preset"
