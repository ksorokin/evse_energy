"""Base entity for the EVSE Energy integration."""

from __future__ import annotations

from homeassistant.helpers.device_registry import CONNECTION_NETWORK_MAC, DeviceInfo
from homeassistant.helpers.entity import EntityDescription
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, MANUFACTURER, MODEL
from .coordinator import EvseEnergyCoordinator


class EvseEnergyEntity(CoordinatorEntity[EvseEnergyCoordinator]):
    """Common base wiring device info + unique id for all platforms."""

    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: EvseEnergyCoordinator,
        description: EntityDescription,
    ) -> None:
        """Initialize the entity from an entity description."""
        super().__init__(coordinator)
        self.entity_description = description
        self._attr_unique_id = f"{coordinator.device_id}_{description.key}"

        device_id = coordinator.device_id
        device_info = DeviceInfo(
            identifiers={(DOMAIN, device_id)},
            manufacturer=MANUFACTURER,
            model=MODEL,
            name=MANUFACTURER,
            configuration_url=f"http://{coordinator.host}",
        )
        if coordinator.esp_mac:
            device_info["connections"] = {
                (CONNECTION_NETWORK_MAC, coordinator.esp_mac)
            }
        self._attr_device_info = device_info

    @property
    def _data(self) -> dict:
        """Return the latest state object (never ``None`` after first refresh)."""
        return self.coordinator.data or {}
