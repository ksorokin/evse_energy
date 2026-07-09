"""Switch platform for EVSE Energy."""

from __future__ import annotations

from collections.abc import Callable, Coroutine
from dataclasses import dataclass
from typing import Any

from homeassistant.components.switch import (
    SwitchDeviceClass,
    SwitchEntity,
    SwitchEntityDescription,
)
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import GROUND_CTRL_OFF, GROUND_CTRL_ON
from .coordinator import EvseConfigEntry, EvseEnergyCoordinator
from .entity import EvseEnergyEntity


@dataclass(frozen=True, kw_only=True)
class EvseSwitchDescription(SwitchEntityDescription):
    """Describes an EVSE Energy switch."""

    is_on_fn: Callable[[EvseEnergyCoordinator], bool]
    set_fn: Callable[[EvseEnergyCoordinator, bool], Coroutine[Any, Any, None]]


def _plain_toggle(param: str) -> Callable[
    [EvseEnergyCoordinator, bool], Coroutine[Any, Any, None]
]:
    """Build a setter that sends ``param`` as 0/1."""

    async def _set(coordinator: EvseEnergyCoordinator, enabled: bool) -> None:
        await coordinator.async_send(param, 1 if enabled else 0)

    return _set


async def _set_ground_ctrl(coordinator: EvseEnergyCoordinator, enabled: bool) -> None:
    await coordinator.async_send(
        "groundCtrl", GROUND_CTRL_ON if enabled else GROUND_CTRL_OFF
    )


SWITCHES: tuple[EvseSwitchDescription, ...] = (
    EvseSwitchDescription(
        key="charging_enabled",
        translation_key="charging_enabled",
        device_class=SwitchDeviceClass.SWITCH,
        # Bit 9 is a "stop charging" flag; coordinator handles the inversion.
        is_on_fn=lambda c: c.charging_enabled,
        set_fn=lambda c, on: c.async_set_charging(on),
    ),
    EvseSwitchDescription(
        key="restricted_mode",
        translation_key="restricted_mode",
        entity_category=EntityCategory.CONFIG,
        is_on_fn=lambda c: bool(int((c.data or {}).get("restricted_mode", 0))),
        set_fn=_plain_toggle("restricted_mode"),
    ),
    EvseSwitchDescription(
        key="ground_check",
        translation_key="ground_check",
        entity_category=EntityCategory.CONFIG,
        is_on_fn=lambda c: int((c.data or {}).get("groundCtrl", GROUND_CTRL_OFF))
        == GROUND_CTRL_ON,
        set_fn=_set_ground_ctrl,
    ),
    EvseSwitchDescription(
        key="one_charge",
        translation_key="one_charge",
        entity_category=EntityCategory.CONFIG,
        is_on_fn=lambda c: bool(int((c.data or {}).get("one_charge", 0))),
        set_fn=_plain_toggle("one_charge"),
    ),
    EvseSwitchDescription(
        key="led_control",
        translation_key="led_control",
        entity_category=EntityCategory.CONFIG,
        is_on_fn=lambda c: bool(int((c.data or {}).get("led_ctrl", 0))),
        set_fn=_plain_toggle("led_ctrl"),
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: EvseConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up EVSE Energy switches."""
    coordinator = entry.runtime_data
    async_add_entities(EvseEnergySwitch(coordinator, desc) for desc in SWITCHES)


class EvseEnergySwitch(EvseEnergyEntity, SwitchEntity):
    """A single EVSE Energy switch."""

    entity_description: EvseSwitchDescription

    @property
    def is_on(self) -> bool:
        """Return whether the switch is on."""
        return self.entity_description.is_on_fn(self.coordinator)

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Turn the switch on."""
        await self.entity_description.set_fn(self.coordinator, True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Turn the switch off."""
        await self.entity_description.set_fn(self.coordinator, False)
