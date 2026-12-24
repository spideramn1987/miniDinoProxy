"""Select platform for RS-KLD10 Star Projector."""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from dataclasses import dataclass

from homeassistant.components.select import SelectEntity, SelectEntityDescription
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .client import RSKLD10Coordinator
from .const import (
    ALL_LIGHT_EFFECTS,
    AUDIO_SOURCE_OPTIONS,
    DOMAIN,
    DUAL_COLOR_PRESETS,
    LOOP_MODE_OPTIONS,
    PRESET_SCENES,
    RHYTHM_SCENE_OPTIONS,
    WAVE_SPEED_OPTIONS,
    WHITE_NOISE_TRACK_OPTIONS,
)
from .entity import RSKLD10Entity
from .protocol import RSKLD10State


@dataclass(frozen=True, kw_only=True)
class RSKLD10SelectDescription(SelectEntityDescription):
    """Describe an RS-KLD10 select entity."""

    current_fn: Callable[[RSKLD10State], str | None]
    select_fn: Callable[[RSKLD10Coordinator, str], Awaitable[None]]


async def _select_effect(coord: RSKLD10Coordinator, option: str) -> None:
    if option in DUAL_COLOR_PRESETS:
        await coord.async_set_dual_color(option)
    elif option in PRESET_SCENES:
        await coord.async_set_preset_scene(option)


SELECT_DESCRIPTIONS: tuple[RSKLD10SelectDescription, ...] = (
    RSKLD10SelectDescription(
        key="wave_speed",
        name="Wave Speed",
        icon="mdi:speedometer",
        options=WAVE_SPEED_OPTIONS,
        current_fn=lambda st: st.wave_speed_name,
        select_fn=lambda c, opt: c.async_set_wave_speed(
            WAVE_SPEED_OPTIONS.index(opt)
        ),
    ),
    RSKLD10SelectDescription(
        key="audio_source",
        name="Audio Source",
        icon="mdi:bluetooth-audio",
        options=AUDIO_SOURCE_OPTIONS,
        current_fn=lambda st: st.audio_source_name,
        select_fn=lambda c, opt: c.async_set_audio_source(
            opt == "White Noise"
        ),
    ),
    RSKLD10SelectDescription(
        key="white_noise_track",
        name="White Noise Track",
        icon="mdi:music-box-multiple",
        options=WHITE_NOISE_TRACK_OPTIONS,
        current_fn=lambda st: st.white_noise_track_name,
        select_fn=lambda c, opt: c.async_set_white_noise_track(
            WHITE_NOISE_TRACK_OPTIONS.index(opt)
        ),
    ),
    RSKLD10SelectDescription(
        key="loop_mode",
        name="Loop Mode",
        icon="mdi:repeat",
        options=LOOP_MODE_OPTIONS,
        current_fn=lambda st: st.loop_mode_name,
        select_fn=lambda c, opt: c.async_set_loop_mode(opt == "All Loop"),
    ),
    RSKLD10SelectDescription(
        key="rhythm_scene",
        name="Music Rhythm Scene",
        icon="mdi:equalizer",
        options=RHYTHM_SCENE_OPTIONS,
        current_fn=lambda st: st.rhythm_scene_name,
        select_fn=lambda c, opt: c.async_set_rhythm_scene(
            RHYTHM_SCENE_OPTIONS.index(opt)
        ),
    ),
    RSKLD10SelectDescription(
        key="scene_preset",
        name="Scene Preset",
        icon="mdi:palette-swatch",
        options=ALL_LIGHT_EFFECTS,
        current_fn=lambda st: (
            st.active_effect if st.active_effect in ALL_LIGHT_EFFECTS else None
        ),
        select_fn=_select_effect,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up RS-KLD10 select entities."""
    coordinator: RSKLD10Coordinator = hass.data[DOMAIN]["coordinators"][
        entry.entry_id
    ]
    async_add_entities(
        RSKLD10Select(coordinator, desc) for desc in SELECT_DESCRIPTIONS
    )


class RSKLD10Select(RSKLD10Entity, SelectEntity):
    """Representation of an RS-KLD10 option selector."""

    entity_description: RSKLD10SelectDescription

    def __init__(
        self,
        coordinator: RSKLD10Coordinator,
        description: RSKLD10SelectDescription,
    ) -> None:
        """Initialize the select entity."""
        super().__init__(coordinator, description.key)
        self.entity_description = description
        if description.key == "scene_preset":
            self._attr_icon = "mdi:palette-swatch"

    @property
    def current_option(self) -> str | None:
        """Return currently selected option."""
        return self.entity_description.current_fn(self.coordinator.state)

    async def async_select_option(self, option: str) -> None:
        """Select a new option."""
        await self.entity_description.select_fn(self.coordinator, option)
