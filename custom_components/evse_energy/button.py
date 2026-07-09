"""Button platform for EVSE Energy."""

from __future__ import annotations

from dataclasses import dataclass

from homeassistant.components.button import ButtonEntity, ButtonEntityDescription
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .coordinator import EvseConfigEntry, EvseEnergyCoordinator
from .entity import EvseEnergyEntity


@dataclass(frozen=True, kw_only=True)
class EvseButtonDescription(ButtonEntityDescription):
    """Describes an EVSE Energy button."""

    command: str


BUTTONS: tuple[EvseButtonDescription, ...] = (
    EvseButtonDescription(
        key="reset_meter_1",
        translation_key="reset_meter_1",
        entity_category=EntityCategory.CONFIG,
        command="rstEM1",
    ),
    EvseButtonDescription(
        key="reset_meter_2",
        translation_key="reset_meter_2",
        entity_category=EntityCategory.CONFIG,
        command="rstEM2",
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: EvseConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up EVSE Energy buttons."""
    coordinator = entry.runtime_data
    async_add_entities(EvseEnergyButton(coordinator, desc) for desc in BUTTONS)


class EvseEnergyButton(EvseEnergyEntity, ButtonEntity):
    """A single EVSE Energy command button."""

    entity_description: EvseButtonDescription

    async def async_press(self) -> None:
        """Send the command to the device."""
        await self.coordinator.async_send(self.entity_description.command)
