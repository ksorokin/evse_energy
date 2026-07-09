"""Low-level HTTP client for an EVSE Energy charger.

The device exposes a tiny HTTP API on port 80 (see ``docs/API.md``):

* ``POST /main``      -> JSON blob with all live telemetry + settings
* ``POST /init``      -> JSON blob with static config (ESP_MAC, current limits)
* ``POST /pageEvent`` -> set a single parameter (header ``pageEvent: <name>``,
  body ``<name>=<value>``)

All requests are POST, even the read-only ones. Responses to ``/pageEvent`` are
empty with status 200.
"""

from __future__ import annotations

import asyncio
import logging
from typing import Any

import aiohttp
from yarl import URL

from .const import DEFAULT_TIMEOUT

_LOGGER = logging.getLogger(__name__)


class EvseEnergyError(Exception):
    """Base error for the EVSE Energy API."""


class EvseEnergyConnectionError(EvseEnergyError):
    """Raised when the device cannot be reached or times out."""


class EvseEnergyApiClient:
    """Async client for a single EVSE Energy charger."""

    def __init__(
        self,
        host: str,
        session: aiohttp.ClientSession,
        *,
        timeout: int = DEFAULT_TIMEOUT,
    ) -> None:
        """Initialize the client for ``host`` using a shared aiohttp session."""
        self._host = host
        self._session = session
        self._timeout = aiohttp.ClientTimeout(total=timeout)
        self._base = URL(f"http://{host}")

    @property
    def host(self) -> str:
        """Return the device host/IP."""
        return self._host

    async def async_get_main(self) -> dict[str, Any]:
        """Fetch the live state object from ``/main``."""
        return await self._post_json("/main")

    async def async_get_init(self) -> dict[str, Any]:
        """Fetch the static config object from ``/init``."""
        return await self._post_json("/init")

    async def async_page_event(self, name: str, value: Any | None = None) -> None:
        """Send a single parameter/command to ``/pageEvent``.

        ``value`` is omitted for value-less commands such as ``rstEM1``.
        """
        body = name if value is None else f"{name}={value}"
        headers = {
            "Content-Type": "application/x-www-form-urlencoded",
            "pageEvent": name,
        }
        try:
            async with self._session.post(
                self._base / "pageEvent",
                data=body,
                headers=headers,
                timeout=self._timeout,
            ) as resp:
                resp.raise_for_status()
        except (aiohttp.ClientError, asyncio.TimeoutError) as err:
            raise EvseEnergyConnectionError(
                f"Error sending '{name}' to {self._host}: {err}"
            ) from err

    async def _post_json(self, path: str) -> dict[str, Any]:
        """POST ``path`` with an empty body and parse the JSON response."""
        try:
            async with self._session.post(
                self._base / path.lstrip("/"),
                timeout=self._timeout,
            ) as resp:
                resp.raise_for_status()
                # The device advertises application/json but be lenient.
                data = await resp.json(content_type=None)
        except (aiohttp.ClientError, asyncio.TimeoutError) as err:
            raise EvseEnergyConnectionError(
                f"Error connecting to {self._host}: {err}"
            ) from err
        except ValueError as err:
            raise EvseEnergyError(
                f"Invalid JSON from {self._host}{path}: {err}"
            ) from err

        if not isinstance(data, dict):
            raise EvseEnergyError(
                f"Unexpected response from {self._host}{path}: {data!r}"
            )
        return data
