"""Switch platform for RS-KLD10 Star Projector."""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from typing import Any

from homeassistant.components.switch import SwitchEntity, SwitchEntityDescription
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .client import RSKLD10Coordinator
from .const import DOMAIN
from .entity import RSKLD10Entity
from .protocol import RSKLD10State


@dataclass(frozen=True, kw_only=True)
class RSKLD10SwitchDescription(SwitchEntityDescription):
    """Describe an RS-KLD10 switch entity."""

    value_fn: Callable[[RSKLD10State], bool]
    set_fn: Callable[[RSKLD10Coordinator, bool], Awaitable[None]]


SWITCH_DESCRIPTIONS: tuple[RSKLD10SwitchDescription, ...] = (
    RSKLD10SwitchDescription(
        key="master_power",
        name="Master Power",
        icon="mdi:power",
        value_fn=lambda st: st.master_power,
        set_fn=lambda c, on: c.async_set_master_power(on),
    ),
    RSKLD10SwitchDescription(
        key="ocean_power",
        name="Ocean Wave Power",
        icon="mdi:waves",
        value_fn=lambda st: st.master_power and st.ocean_power,
        set_fn=lambda c, on: c.async_set_ocean_power(on),
    ),
    RSKLD10SwitchDescription(
        key="white_channel",
        name="White Channel",
        icon="mdi:lightbulb-outline",
        value_fn=lambda st: st.master_power and st.ocean_power and st.white_switch,
        set_fn=lambda c, on: c.async_set_channels(white=on),
    ),
    RSKLD10SwitchDescription(
        key="colour_channel",
        name="Colour Channel",
        icon="mdi:palette",
        value_fn=lambda st: st.master_power and st.ocean_power and st.rgb_switch,
        set_fn=lambda c, on: c.async_set_channels(rgb=on),
    ),
    RSKLD10SwitchDescription(
        key="ocean_breathe",
        name="Ocean Wave Breathe",
        icon="mdi:sine-wave",
        value_fn=lambda st: st.ocean_breathe,
        set_fn=lambda c, on: c.async_set_ocean_breathe(on),
    ),
    RSKLD10SwitchDescription(
        key="star_breathe",
        name="Star Breathe",
        icon="mdi:shimmer",
        value_fn=lambda st: st.star_breathe,
        set_fn=lambda c, on: c.async_set_star_breathe(on),
    ),
    RSKLD10SwitchDescription(
        key="sound_reactive",
        name="Sound Reactive Mic",
        icon="mdi:microphone",
        value_fn=lambda st: st.sound_reactive,
        set_fn=lambda c, on: c.async_set_sound_reactive(on),
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up RS-KLD10 switches."""
    coordinator: RSKLD10Coordinator = hass.data[DOMAIN]["coordinators"][
        entry.entry_id
    ]
    async_add_entities(
        RSKLD10Switch(coordinator, desc) for desc in SWITCH_DESCRIPTIONS
    )


class RSKLD10Switch(RSKLD10Entity, SwitchEntity):
    """Representation of an RS-KLD10 toggle switch."""

    entity_description: RSKLD10SwitchDescription

    def __init__(
        self,
        coordinator: RSKLD10Coordinator,
        description: RSKLD10SwitchDescription,
    ) -> None:
        """Initialize the switch."""
        super().__init__(coordinator, description.key)
        self.entity_description = description

    @property
    def is_on(self) -> bool:
        """Return True if switch is active."""
        return self.entity_description.value_fn(self.coordinator.state)

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Turn switch on."""
        await self.entity_description.set_fn(self.coordinator, True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Turn switch off."""
        await self.entity_description.set_fn(self.coordinator, False)
