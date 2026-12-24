"""Sensor platform for RS-KLD10 Star Projector."""

from __future__ import annotations

from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import UnitOfTime
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .client import RSKLD10Coordinator
from .const import DOMAIN
from .entity import RSKLD10Entity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up RS-KLD10 sensors."""
    coordinator: RSKLD10Coordinator = hass.data[DOMAIN]["coordinators"][
        entry.entry_id
    ]
    async_add_entities([RSKLD10SleepTimerSensor(coordinator)])


class RSKLD10SleepTimerSensor(RSKLD10Entity, SensorEntity):
    """Remaining sleep timer countdown in minutes with full state attributes."""

    _attr_name = "Sleep Timer Remaining"
    _attr_icon = "mdi:timer-sand"
    _attr_device_class = SensorDeviceClass.DURATION
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = UnitOfTime.MINUTES

    def __init__(self, coordinator: RSKLD10Coordinator) -> None:
        """Initialize the sleep timer sensor."""
        super().__init__(coordinator, "sleep_timer_remaining")

    @property
    def native_value(self) -> int:
        """Return remaining minutes on the projector's sleep timer."""
        return self.coordinator.state.sleep_timer_remaining_minutes

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Expose full synchronized state attributes."""
        return {
            **super().extra_state_attributes,
            **self.coordinator.state.as_attributes(),
        }
