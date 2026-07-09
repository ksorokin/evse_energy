"""Diagnostics support for EVSE Energy."""

from __future__ import annotations

from typing import Any

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.core import HomeAssistant

from .coordinator import EvseConfigEntry

TO_REDACT = {"STA_IP_Addres", "ESP_MAC", "STA_MAC"}


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: EvseConfigEntry
) -> dict[str, Any]:
    """Return diagnostics for a config entry."""
    coordinator = entry.runtime_data
    return {
        "entry": {
            "title": entry.title,
            "options": dict(entry.options),
        },
        "device": {
            "min_current": coordinator.min_current,
            "max_current": coordinator.max_current,
            "esp_mac": "**REDACTED**" if coordinator.esp_mac else None,
        },
        "data": async_redact_data(coordinator.data or {}, TO_REDACT),
    }
