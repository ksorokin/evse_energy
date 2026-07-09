"""Binary sensor platform for EVSE Energy."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
    BinarySensorEntityDescription,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import LIMIT_EVSE_ENABLED, PILOT_CONNECTED_VALUES, STATE_CHARGING
from .coordinator import EvseConfigEntry, EvseEnergyCoordinator
from .entity import EvseEnergyEntity


@dataclass(frozen=True, kw_only=True)
class EvseBinarySensorDescription(BinarySensorEntityDescription):
    """Describes an EVSE Energy binary sensor."""

    is_on_fn: Callable[[EvseEnergyCoordinator], bool]


BINARY_SENSORS: tuple[EvseBinarySensorDescription, ...] = (
    EvseBinarySensorDescription(
        key="car_connected",
        translation_key="car_connected",
        device_class=BinarySensorDeviceClass.PLUG,
        is_on_fn=lambda c: int((c.data or {}).get("pilot", -1))
        in PILOT_CONNECTED_VALUES,
    ),
    EvseBinarySensorDescription(
        key="charging",
        translation_key="charging",
        device_class=BinarySensorDeviceClass.BATTERY_CHARGING,
        is_on_fn=lambda c: int((c.data or {}).get("state", -1)) == STATE_CHARGING,
    ),
    EvseBinarySensorDescription(
        key="enabled",
        translation_key="enabled",
        is_on_fn=lambda c: c.limit_bit(LIMIT_EVSE_ENABLED),
    ),
    EvseBinarySensorDescription(
        key="ground_fault",
        translation_key="ground_fault",
        device_class=BinarySensorDeviceClass.PROBLEM,
        # `ground` == 1 means ground is present/OK -> no problem.
        is_on_fn=lambda c: int((c.data or {}).get("ground", 1)) == 0,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: EvseConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up EVSE Energy binary sensors."""
    coordinator = entry.runtime_data
    async_add_entities(
        EvseEnergyBinarySensor(coordinator, desc) for desc in BINARY_SENSORS
    )


class EvseEnergyBinarySensor(EvseEnergyEntity, BinarySensorEntity):
    """A single EVSE Energy binary sensor."""

    entity_description: EvseBinarySensorDescription

    @property
    def is_on(self) -> bool:
        """Return the binary state."""
        return self.entity_description.is_on_fn(self.coordinator)
