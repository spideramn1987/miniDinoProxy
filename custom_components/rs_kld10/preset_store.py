"""Persistent storage for user-saved RS-KLD10 device presets."""

from __future__ import annotations

from collections.abc import Callable
import logging
from typing import Any

from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.storage import Store

from .const import DOMAIN, MAX_PRESET_NAME_LEN, MAX_SAVED_PRESETS

_LOGGER = logging.getLogger(__name__)

STORAGE_VERSION = 1
STORAGE_KEY = f"{DOMAIN}_presets"


class RSKLD10PresetStore:
    """Manage persistent named RS-KLD10 configuration presets in Home Assistant .storage."""

    def __init__(self, hass: HomeAssistant) -> None:
        """Initialize the preset store."""
        self.hass = hass
        self._store: Store[dict[str, Any]] = Store(
            hass, STORAGE_VERSION, STORAGE_KEY
        )
        self._presets: dict[str, dict[str, Any]] = {}
        self._loaded = False
        self._listeners: set[Callable[[], None]] = set()

    async def async_load(self) -> None:
        """Load saved presets from disk once."""
        if self._loaded:
            return
        data = await self._store.async_load()
        if isinstance(data, dict) and isinstance(data.get("presets"), dict):
            self._presets = dict(data["presets"])
        self._loaded = True

    def list_names(self) -> list[str]:
        """Return sorted/ordered list of saved preset names."""
        return list(self._presets.keys())

    def get_all(self) -> dict[str, dict[str, Any]]:
        """Return shallow copy of all saved presets."""
        return dict(self._presets)

    def resolve_name(self, name: str) -> str | None:
        """Resolve exact or case-insensitive preset name."""
        cleaned = name.strip()
        if cleaned in self._presets:
            return cleaned
        lowered = cleaned.lower()
        for key in self._presets:
            if key.lower() == lowered:
                return key
        return None

    def get(self, name: str) -> tuple[str, dict[str, Any]] | None:
        """Return (canonical_name, preset_dict) or None."""
        canonical = self.resolve_name(name)
        if canonical is None:
            return None
        return canonical, self._presets[canonical]

    async def async_save_preset(
        self, name: str, snapshot: dict[str, Any]
    ) -> str:
        """Save or overwrite a named preset and persist to .storage."""
        cleaned = name.strip()
        if not cleaned:
            raise ValueError("Preset name cannot be empty")
        if len(cleaned) > MAX_PRESET_NAME_LEN:
            raise ValueError(
                f"Preset name cannot exceed {MAX_PRESET_NAME_LEN} characters"
            )
        existing = self.resolve_name(cleaned)
        if existing is None and len(self._presets) >= MAX_SAVED_PRESETS:
            raise ValueError(
                f"Maximum of {MAX_SAVED_PRESETS} saved presets reached; delete or overwrite an existing preset"
            )
        canonical = existing or cleaned
        # Replace in-place or append while preserving user casing if updated
        if existing and existing != cleaned:
            updated: dict[str, dict[str, Any]] = {}
            for k, v in self._presets.items():
                updated[cleaned if k == existing else k] = (
                    snapshot if k == existing else v
                )
            self._presets = updated
            canonical = cleaned
        else:
            self._presets[canonical] = snapshot

        await self._store.async_save({"presets": self._presets})
        _LOGGER.info("Saved RS-KLD10 preset '%s'", canonical)
        self._async_notify_listeners()
        return canonical

    async def async_delete_preset(self, name: str) -> bool:
        """Delete a named preset from storage."""
        canonical = self.resolve_name(name)
        if canonical is None:
            return False
        self._presets.pop(canonical, None)
        await self._store.async_save({"presets": self._presets})
        _LOGGER.info("Deleted RS-KLD10 preset '%s'", canonical)
        self._async_notify_listeners()
        return True

    @callback
    def async_add_listener(
        self, update_callback: Callable[[], None]
    ) -> Callable[[], None]:
        """Subscribe to preset list changes."""
        self._listeners.add(update_callback)

        @callback
        def _remove() -> None:
            self._listeners.discard(update_callback)

        return _remove

    @callback
    def _async_notify_listeners(self) -> None:
        for listener in list(self._listeners):
            try:
                listener()
            except Exception:  # noqa: BLE001
                _LOGGER.exception("Error notifying RS-KLD10 preset listener")
