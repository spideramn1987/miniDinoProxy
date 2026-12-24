"""Button platform for RS-KLD10 Star Projector."""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from dataclasses import dataclass

from homeassistant.components.button import ButtonEntity, ButtonEntityDescription
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .client import RSKLD10Coordinator
from .const import DOMAIN
from .entity import RSKLD10Entity


@dataclass(frozen=True, kw_only=True)
class RSKLD10ButtonDescription(ButtonEntityDescription):
    """Describe an RS-KLD10 button entity."""

    press_fn: Callable[[RSKLD10Coordinator], Awaitable[None]]


BUTTON_DESCRIPTIONS: tuple[RSKLD10ButtonDescription, ...] = (
    RSKLD10ButtonDescription(
        key="play_pause",
        name="Play / Pause",
        icon="mdi:play-pause",
        press_fn=lambda c: c.async_audio_play_pause(),
    ),
    RSKLD10ButtonDescription(
        key="previous_track",
        name="Previous Track",
        icon="mdi:skip-previous",
        press_fn=lambda c: c.async_audio_previous(),
    ),
    RSKLD10ButtonDescription(
        key="next_track",
        name="Next Track",
        icon="mdi:skip-next",
        press_fn=lambda c: c.async_audio_next(),
    ),
    RSKLD10ButtonDescription(
        key="cancel_sleep_timer",
        name="Cancel Sleep Timer",
        icon="mdi:timer-off-outline",
        press_fn=lambda c: c.async_cancel_sleep_timer(),
    ),
    RSKLD10ButtonDescription(
        key="refresh_status",
        name="Refresh Status",
        icon="mdi:refresh",
        entity_category=EntityCategory.DIAGNOSTIC,
        press_fn=lambda c: c.async_refresh_status(),
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up RS-KLD10 button entities."""
    coordinator: RSKLD10Coordinator = hass.data[DOMAIN]["coordinators"][
        entry.entry_id
    ]
    async_add_entities(
        RSKLD10Button(coordinator, desc) for desc in BUTTON_DESCRIPTIONS
    )


class RSKLD10Button(RSKLD10Entity, ButtonEntity):
    """Representation of an RS-KLD10 action button."""

    entity_description: RSKLD10ButtonDescription

    def __init__(
        self,
        coordinator: RSKLD10Coordinator,
        description: RSKLD10ButtonDescription,
    ) -> None:
        """Initialize the button entity."""
        super().__init__(coordinator, description.key)
        self.entity_description = description

    async def async_press(self) -> None:
        """Execute button command."""
        await self.entity_description.press_fn(self.coordinator)
