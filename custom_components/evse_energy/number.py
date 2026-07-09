"""Number platform for EVSE Energy."""

from __future__ import annotations

from typing import Any

from homeassistant.components.number import (
    NumberDeviceClass,
    NumberEntity,
    NumberEntityDescription,
    NumberMode,
)
from homeassistant.const import EntityCategory, UnitOfElectricCurrent, UnitOfElectricPotential
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import RESTRICTED_MAX_CURRENT
from .coordinator import EvseConfigEntry, EvseEnergyCoordinator
from .entity import EvseEnergyEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: EvseConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up EVSE Energy numbers."""
    coordinator = entry.runtime_data
    async_add_entities(
        [
            EvseChargingCurrentNumber(coordinator),
            EvseAdaptiveVoltageNumber(coordinator),
        ]
    )


class EvseChargingCurrentNumber(EvseEnergyEntity, NumberEntity):
    """Charging current set-point (amps)."""

    _attr_translation_key = "charging_current"
    _attr_device_class = NumberDeviceClass.CURRENT
    _attr_native_unit_of_measurement = UnitOfElectricCurrent.AMPERE
    _attr_native_step = 1
    _attr_mode = NumberMode.SLIDER

    def __init__(self, coordinator: EvseEnergyCoordinator) -> None:
        """Initialize the charging-current number."""
        super().__init__(
            coordinator,
            NumberEntityDescription(key="charging_current"),
        )

    @property
    def native_min_value(self) -> float:
        """Return the minimum settable current."""
        return float(self.coordinator.min_current)

    @property
    def native_max_value(self) -> float:
        """Return the maximum settable current (16 A when restricted)."""
        if int(self._data.get("restricted_mode", 0)):
            return float(RESTRICTED_MAX_CURRENT)
        return float(self.coordinator.max_current)

    @property
    def native_value(self) -> float | None:
        """Return the current set-point."""
        value = self._data.get("currentSet")
        return None if value is None else float(value)

    async def async_set_native_value(self, value: float) -> None:
        """Set a new charging current."""
        await self.coordinator.async_send("currentSet", int(value))


class EvseAdaptiveVoltageNumber(EvseEnergyEntity, NumberEntity):
    """Adaptive-mode voltage threshold."""

    _attr_translation_key = "adaptive_voltage"
    _attr_device_class = NumberDeviceClass.VOLTAGE
    _attr_native_unit_of_measurement = UnitOfElectricPotential.VOLT
    _attr_native_min_value = 100
    _attr_native_max_value = 260
    _attr_native_step = 1
    _attr_entity_category = EntityCategory.CONFIG
    _attr_entity_registry_enabled_default = False

    def __init__(self, coordinator: EvseEnergyCoordinator) -> None:
        """Initialize the adaptive-voltage number."""
        super().__init__(
            coordinator,
            NumberEntityDescription(key="adaptive_voltage"),
        )

    @property
    def native_value(self) -> float | None:
        """Return the adaptive voltage threshold."""
        value = self._data.get("aiVoltage")
        return None if value is None else float(value)

    async def async_set_native_value(self, value: float) -> None:
        """Set a new adaptive voltage threshold."""
        await self.coordinator.async_send("aiVoltage", int(value))
