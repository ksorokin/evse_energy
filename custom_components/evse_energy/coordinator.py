"""DataUpdateCoordinator for the EVSE Energy integration."""

from __future__ import annotations

from datetime import timedelta
import logging
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import EvseEnergyApiClient, EvseEnergyError
from .const import (
    DEFAULT_MAX_CURRENT,
    DEFAULT_MIN_CURRENT,
    DEFAULT_SCAN_INTERVAL,
    DOMAIN,
    LIMIT_EVSE_ENABLED,
)

_LOGGER = logging.getLogger(__name__)

type EvseConfigEntry = ConfigEntry["EvseEnergyCoordinator"]


class EvseEnergyCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Coordinate polling of a single charger and cache its static config."""

    config_entry: EvseConfigEntry

    def __init__(
        self,
        hass: HomeAssistant,
        config_entry: EvseConfigEntry,
        api: EvseEnergyApiClient,
        scan_interval: int,
    ) -> None:
        """Initialize the coordinator."""
        super().__init__(
            hass,
            _LOGGER,
            config_entry=config_entry,
            name=DOMAIN,
            update_interval=timedelta(seconds=scan_interval or DEFAULT_SCAN_INTERVAL),
        )
        self.api = api
        # Populated once from /init on first refresh.
        self.esp_mac: str | None = None
        self.min_current: int = DEFAULT_MIN_CURRENT
        self.max_current: int = DEFAULT_MAX_CURRENT

    @property
    def host(self) -> str:
        """Return the device host/IP."""
        return self.api.host

    @property
    def device_id(self) -> str:
        """Return the stable identifier for the device."""
        return self.esp_mac or self.host

    async def _async_setup(self) -> None:
        """Fetch static config once before the first data refresh."""
        try:
            init = await self.api.async_get_init()
        except EvseEnergyError as err:
            # /init is best-effort; fall back to /main values later.
            _LOGGER.debug("Could not read /init from %s: %s", self.host, err)
            return

        if mac := init.get("ESP_MAC"):
            self.esp_mac = str(mac)
        if (min_cur := init.get("minCurrent")) is not None:
            self.min_current = int(min_cur)
        if (max_cur := init.get("curDesign")) is not None:
            self.max_current = int(max_cur)

    async def _async_update_data(self) -> dict[str, Any]:
        """Fetch the latest state from the charger."""
        try:
            data = await self.api.async_get_main()
        except EvseEnergyError as err:
            raise UpdateFailed(str(err)) from err

        # curDesign is also present in /main; keep the max-current bound fresh.
        if (max_cur := data.get("curDesign")) is not None:
            self.max_current = int(max_cur)
        return data

    # ----- command helpers -------------------------------------------------

    async def async_send(self, name: str, value: Any | None = None) -> None:
        """Send a parameter/command and refresh (device lags ~1-2 poll cycles)."""
        await self.api.async_page_event(name, value)
        await self.async_request_refresh()

    async def async_set_limit_bit(self, bit: int, enabled: bool) -> None:
        """Set or clear a bit in ``limitsStatus`` and push the new value."""
        current = int(self.data.get("limitsStatus", 0)) if self.data else 0
        if enabled:
            new_value = current | (1 << bit)
        else:
            new_value = current & ~(1 << bit)
        await self.async_send("limitsStatus", new_value)

    def limit_bit(self, bit: int) -> bool:
        """Return whether ``bit`` is set in the current ``limitsStatus``."""
        if not self.data:
            return False
        return bool(int(self.data.get("limitsStatus", 0)) & (1 << bit))

    @property
    def charging_enabled(self) -> bool:
        """Return whether charging is enabled.

        Bit 9 is a "stop charging" flag, so it is inverted: SET means charging
        is stopped/disabled.
        """
        return not self.limit_bit(LIMIT_EVSE_ENABLED)

    async def async_set_charging(self, enabled: bool) -> None:
        """Enable or disable charging (inverts the underlying stop-bit)."""
        await self.async_set_limit_bit(LIMIT_EVSE_ENABLED, not enabled)
