"""Select platform for EVSE Energy."""

from __future__ import annotations

from homeassistant.components.select import SelectEntity, SelectEntityDescription
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import AI_MODE_MAP, AI_MODE_OPTIONS, AI_MODE_TO_VALUE
from .coordinator import EvseConfigEntry, EvseEnergyCoordinator
from .entity import EvseEnergyEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: EvseConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up EVSE Energy selects."""
    coordinator = entry.runtime_data
    async_add_entities([EvseAdaptiveModeSelect(coordinator)])


class EvseAdaptiveModeSelect(EvseEnergyEntity, SelectEntity):
    """Adaptive ("AI") mode selector."""

    _attr_options = AI_MODE_OPTIONS
    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, coordinator: EvseEnergyCoordinator) -> None:
        """Initialize the adaptive-mode select."""
        super().__init__(
            coordinator,
            SelectEntityDescription(
                key="adaptive_mode", translation_key="adaptive_mode"
            ),
        )

    @property
    def current_option(self) -> str | None:
        """Return the currently selected adaptive mode."""
        raw = self._data.get("aiStatus")
        if raw is None:
            return None
        return AI_MODE_MAP.get(int(raw))

    async def async_select_option(self, option: str) -> None:
        """Change the adaptive mode."""
        value = AI_MODE_TO_VALUE[option]
        await self.coordinator.async_send("aiMode", value)
