"""Light platform for RS-KLD10 Star Projector (Ocean Wave RGBW + Effects & Star Laser)."""

from __future__ import annotations

import math
from typing import Any

from homeassistant.components.light import (
    ATTR_BRIGHTNESS,
    ATTR_EFFECT,
    ATTR_RGB_COLOR,
    ATTR_RGBW_COLOR,
    ColorMode,
    LightEntity,
    LightEntityFeature,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .client import RSKLD10Coordinator
from .const import (
    ALL_LIGHT_EFFECTS,
    COLOR_MODE_WHEEL,
    DOMAIN,
    DUAL_COLOR_PRESETS,
    PRESET_SCENES,
)
from .entity import RSKLD10Entity


def _pct_to_ha(pct: int) -> int:
    """Map 1-100% hardware scale to Home Assistant 1-255 brightness."""
    return max(1, min(255, round(pct * 255 / 100)))


def _ha_to_pct(bri: int) -> int:
    """Map Home Assistant 1-255 brightness to 1-100% hardware scale."""
    return max(1, min(100, math.ceil(bri * 100 / 255)))


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up RS-KLD10 light entities."""
    coordinator: RSKLD10Coordinator = hass.data[DOMAIN]["coordinators"][
        entry.entry_id
    ]
    async_add_entities(
        [
            RSKLD10OceanWaveLight(coordinator),
            RSKLD10StarLaserLight(coordinator),
        ]
    )


class RSKLD10OceanWaveLight(RSKLD10Entity, LightEntity):
    """Ocean Wave nebula RGBW light with all 48 built-in scenes & 6 dual-color chips."""

    _attr_name = "Ocean Wave"
    _attr_icon = "mdi:waves"
    _attr_supported_color_modes = {ColorMode.RGBW}
    _attr_color_mode = ColorMode.RGBW
    _attr_supported_features = LightEntityFeature.EFFECT
    _attr_effect_list = ALL_LIGHT_EFFECTS

    def __init__(self, coordinator: RSKLD10Coordinator) -> None:
        """Initialize Ocean Wave light."""
        super().__init__(coordinator, "ocean_wave")

    @property
    def is_on(self) -> bool:
        """Return True if master power, Ocean Wave sub-power, and at least one LED channel are on."""
        st = self.coordinator.state
        return (
            st.master_power
            and st.ocean_power
            and (st.rgb_switch or st.white_switch)
        )

    @property
    def brightness(self) -> int:
        """Return current Ocean Wave brightness (0-255)."""
        st = self.coordinator.state
        if st.rgb_switch:
            return _pct_to_ha(st.rgb_brightness)
        return _pct_to_ha(st.white_brightness)

    @property
    def rgbw_color(self) -> tuple[int, int, int, int]:
        """Return (R, G, B, W) color tuple."""
        st = self.coordinator.state
        r, g, b = st.rgb_color if st.rgb_switch else (0, 0, 0)
        w = _pct_to_ha(st.white_brightness) if st.white_switch else 0
        return (r, g, b, w)

    @property
    def effect(self) -> str | None:
        """Return active preset scene or dual-color effect."""
        return self.coordinator.state.active_effect

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Expose full synchronized projector state and saved preset names for custom:rs-kld10-card."""
        preset_store = self.hass.data.get(DOMAIN, {}).get("preset_store")
        saved_names = preset_store.list_names() if preset_store else []
        return {
            **super().extra_state_attributes,
            **self.coordinator.state.as_attributes(),
            "saved_presets": saved_names,
        }

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Turn on Ocean Wave LEDs with optional color, white channel, brightness, or scene."""
        if ATTR_EFFECT in kwargs:
            effect: str = kwargs[ATTR_EFFECT]
            if effect in DUAL_COLOR_PRESETS:
                await self.coordinator.async_set_dual_color(effect)
            elif effect in PRESET_SCENES:
                await self.coordinator.async_set_preset_scene(effect)
            if ATTR_BRIGHTNESS in kwargs:
                await self.coordinator.async_set_rgb_brightness(
                    _ha_to_pct(kwargs[ATTR_BRIGHTNESS])
                )
            return

        if not self.is_on:
            await self.coordinator.async_set_ocean_power(True)
            if not (
                self.coordinator.state.rgb_switch
                or self.coordinator.state.white_switch
            ):
                await self.coordinator.async_set_channels(rgb=True)

        if ATTR_RGBW_COLOR in kwargs:
            r, g, b, w = kwargs[ATTR_RGBW_COLOR]
            want_white = w > 0
            want_rgb = (r, g, b) != (0, 0, 0) or not want_white
            await self.coordinator.async_set_channels(
                white=want_white, rgb=want_rgb
            )
            if want_rgb:
                await self.coordinator.async_set_rgb_color(
                    r, g, b, COLOR_MODE_WHEEL
                )
            if want_white:
                await self.coordinator.async_set_white_brightness(
                    _ha_to_pct(w)
                )
        elif ATTR_RGB_COLOR in kwargs:
            r, g, b = kwargs[ATTR_RGB_COLOR]
            await self.coordinator.async_set_rgb_color(
                r, g, b, COLOR_MODE_WHEEL
            )

        if ATTR_BRIGHTNESS in kwargs:
            pct = _ha_to_pct(kwargs[ATTR_BRIGHTNESS])
            if self.coordinator.state.rgb_switch:
                await self.coordinator.async_set_rgb_brightness(pct)
            if (
                self.coordinator.state.white_switch
                and ATTR_RGBW_COLOR not in kwargs
            ):
                await self.coordinator.async_set_white_brightness(pct)

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Turn off Ocean Wave sub-power (leaves Star Laser running if active)."""
        await self.coordinator.async_set_ocean_power(False)


class RSKLD10StarLaserLight(RSKLD10Entity, LightEntity):
    """Green Star Laser projector channel with independent brightness."""

    _attr_name = "Star Laser"
    _attr_icon = "mdi:creation"
    _attr_supported_color_modes = {ColorMode.BRIGHTNESS}
    _attr_color_mode = ColorMode.BRIGHTNESS

    def __init__(self, coordinator: RSKLD10Coordinator) -> None:
        """Initialize Star Laser light."""
        super().__init__(coordinator, "star_laser")

    @property
    def is_on(self) -> bool:
        """Return True if master power and Star Laser bit are enabled."""
        st = self.coordinator.state
        return st.master_power and st.laser_switch

    @property
    def brightness(self) -> int:
        """Return current Star Laser brightness (0-255)."""
        return _pct_to_ha(self.coordinator.state.star_brightness)

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Turn on Star Laser and optionally update brightness."""
        if not self.is_on:
            await self.coordinator.async_set_channels(laser=True)
        if ATTR_BRIGHTNESS in kwargs:
            await self.coordinator.async_set_star_brightness(
                _ha_to_pct(kwargs[ATTR_BRIGHTNESS])
            )

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Turn off Star Laser bit."""
        await self.coordinator.async_set_channels(laser=False)
