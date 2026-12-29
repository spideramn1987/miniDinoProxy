"""Base entity class for RS-KLD10 Star Projector entities."""

from __future__ import annotations

from homeassistant.helpers.device_registry import CONNECTION_BLUETOOTH, DeviceInfo
from homeassistant.helpers.entity import Entity

from .client import RSKLD10Coordinator
from .const import CARD_VERSION, DOMAIN


class RSKLD10Entity(Entity):
    """Base class for all RS-KLD10 entities."""

    _attr_has_entity_name = True
    _attr_should_poll = False

    def __init__(self, coordinator: RSKLD10Coordinator, key: str) -> None:
        """Initialize base entity."""
        self.coordinator = coordinator
        self._entity_key = key
        self._attr_unique_id = f"{coordinator.address}_{key}"
        self._attr_device_info = DeviceInfo(
            connections={(CONNECTION_BLUETOOTH, coordinator.address)},
            identifiers={(DOMAIN, coordinator.address)},
            manufacturer="Zoqin / Bolang",
            model="RS-KLD10 (Mini Dinosaur Egg)",
            name=coordinator.name,
            sw_version=CARD_VERSION,
        )

    @property
    def extra_state_attributes(self) -> dict[str, object]:
        """Expose device address and entity key for automatic dashboard card binding."""
        return {
            "rs_kld10_address": self.coordinator.address,
            "rs_kld10_key": self._entity_key,
        }

    @property
    def available(self) -> bool:
        """Return entity availability."""
        return self.coordinator.available

    async def async_added_to_hass(self) -> None:
        """Subscribe to push updates from the BLE coordinator."""
        self.async_on_remove(
            self.coordinator.async_add_listener(self.async_write_ha_state)
        )
