"""Number platform for RS-KLD10 Star Projector."""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from dataclasses import dataclass

from homeassistant.components.number import (
    NumberEntity,
    NumberEntityDescription,
    NumberMode,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import PERCENTAGE, UnitOfTime
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .client import RSKLD10Coordinator
from .const import DOMAIN
from .entity import RSKLD10Entity
from .protocol import RSKLD10State


@dataclass(frozen=True, kw_only=True)
class RSKLD10NumberDescription(NumberEntityDescription):
    """Describe an RS-KLD10 slider/number entity."""

    value_fn: Callable[[RSKLD10State], float]
    set_fn: Callable[[RSKLD10Coordinator, int], Awaitable[None]]


NUMBER_DESCRIPTIONS: tuple[RSKLD10NumberDescription, ...] = (
    RSKLD10NumberDescription(
        key="white_brightness",
        name="White Brightness",
        icon="mdi:brightness-5",
        native_min_value=1,
        native_max_value=100,
        native_step=1,
        native_unit_of_measurement=PERCENTAGE,
        mode=NumberMode.SLIDER,
        value_fn=lambda st: float(st.white_brightness),
        set_fn=lambda c, val: c.async_set_white_brightness(val),
    ),
    RSKLD10NumberDescription(
        key="colour_brightness",
        name="Colour Brightness",
        icon="mdi:brightness-6",
        native_min_value=1,
        native_max_value=100,
        native_step=1,
        native_unit_of_measurement=PERCENTAGE,
        mode=NumberMode.SLIDER,
        value_fn=lambda st: float(st.rgb_brightness),
        set_fn=lambda c, val: c.async_set_rgb_brightness(val),
    ),
    RSKLD10NumberDescription(
        key="colour_saturation",
        name="Colour Saturation",
        icon="mdi:contrast-circle",
        native_min_value=1,
        native_max_value=100,
        native_step=1,
        native_unit_of_measurement=PERCENTAGE,
        mode=NumberMode.SLIDER,
        value_fn=lambda st: float(st.rgb_saturation),
        set_fn=lambda c, val: c.async_set_rgb_saturation(val),
    ),
    RSKLD10NumberDescription(
        key="star_brightness",
        name="Star Brightness",
        icon="mdi:star-four-points",
        native_min_value=1,
        native_max_value=100,
        native_step=1,
        native_unit_of_measurement=PERCENTAGE,
        mode=NumberMode.SLIDER,
        value_fn=lambda st: float(st.star_brightness),
        set_fn=lambda c, val: c.async_set_star_brightness(val),
    ),
    RSKLD10NumberDescription(
        key="volume",
        name="Speaker Volume",
        icon="mdi:volume-high",
        native_min_value=0,
        native_max_value=30,
        native_step=1,
        mode=NumberMode.SLIDER,
        value_fn=lambda st: float(st.volume),
        set_fn=lambda c, val: c.async_set_volume(val),
    ),
    RSKLD10NumberDescription(
        key="mic_sensitivity",
        name="Mic Sensitivity",
        icon="mdi:microphone-settings",
        native_min_value=0,
        native_max_value=100,
        native_step=1,
        native_unit_of_measurement=PERCENTAGE,
        mode=NumberMode.SLIDER,
        value_fn=lambda st: float(st.mic_sensitivity),
        set_fn=lambda c, val: c.async_set_mic_sensitivity(val),
    ),
    RSKLD10NumberDescription(
        key="sleep_timer",
        name="Sleep Timer",
        icon="mdi:timer-outline",
        native_min_value=0,
        native_max_value=240,
        native_step=5,
        native_unit_of_measurement=UnitOfTime.MINUTES,
        mode=NumberMode.SLIDER,
        value_fn=lambda st: float(st.sleep_timer_remaining_minutes),
        set_fn=lambda c, val: c.async_set_sleep_timer(val),
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up RS-KLD10 number entities."""
    coordinator: RSKLD10Coordinator = hass.data[DOMAIN]["coordinators"][
        entry.entry_id
    ]
    async_add_entities(
        RSKLD10Number(coordinator, desc) for desc in NUMBER_DESCRIPTIONS
    )


class RSKLD10Number(RSKLD10Entity, NumberEntity):
    """Representation of an RS-KLD10 numeric slider."""

    entity_description: RSKLD10NumberDescription

    def __init__(
        self,
        coordinator: RSKLD10Coordinator,
        description: RSKLD10NumberDescription,
    ) -> None:
        """Initialize the number entity."""
        super().__init__(coordinator, description.key)
        self.entity_description = description

    @property
    def native_value(self) -> float:
        """Return current numeric value."""
        return self.entity_description.value_fn(self.coordinator.state)

    async def async_set_native_value(self, value: float) -> None:
        """Update numeric value on device."""
        await self.entity_description.set_fn(
            self.coordinator, int(round(value))
        )
