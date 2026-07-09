# EVSE Energy — Home Assistant integration

[![hacs_badge](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://github.com/hacs/integration)

A local-polling [Home Assistant](https://www.home-assistant.io/) integration for
**EVSE Energy "Energy Star"** EV chargers. These ESP32-based chargers serve a
small HTTP API on the local network — this integration talks to it directly, no
cloud or account required.

The full reverse-engineered device API is documented in [`docs/API.md`](docs/API.md).

## Features

Everything is local (`local_polling`). One device is created per charger.

### Sensors
- **Status** (enum: ready / waiting / charging / limited / faults …)
- Power, Voltage L1–L3, Current L1–L3
- Temperature (relay) and Temperature (plug)
- Total energy, Session energy, Session time, Session cost
- Independent meter 1 & 2 energy
- Diagnostics: adaptive current/mode, EVSE type, leakage current, backup-battery voltage

*(L2/L3 and diagnostic sensors are disabled by default — enable them per entity.)*

### Binary sensors
- Vehicle connected · Charging · Output enabled · Ground fault

### Controls
- **Charging** switch (start/stop the output)
- **Charging current** number (amps; respects the device's min/max and the 16 A restricted cap)
- **Restricted mode**, **Ground check**, **Single charge**, **LED indication** switches
- **Adaptive mode** select (off / mode 1 / 2 / 3) + adaptive voltage threshold number
- **Reset meter 1 / 2** buttons

## Installation (HACS)

1. In HACS → **Integrations** → ⋮ → **Custom repositories**.
2. Add this repository's URL, category **Integration**.
3. Install **EVSE Energy**, then restart Home Assistant.

<details>
<summary>Manual installation</summary>

Copy `custom_components/evse_energy` into your Home Assistant
`config/custom_components/` directory and restart.
</details>

## Configuration

1. **Settings → Devices & Services → Add Integration → EVSE Energy**.
2. Enter the charger's **IP address** (e.g. `192.168.1.50`) and submit.

That's the only required field. The device is identified by its ESP MAC, so its
IP can change without duplicating the device.

### Options
- **Polling interval** (default 10 s, minimum 2 s) — change via the integration's
  **Configure** button.

## Notes & limitations

- After a command the device lags ~1–2 seconds; the integration re-polls
  automatically so state catches up on the next cycle.
- This first release covers core monitoring + control. Schedules, tariffs,
  time/energy/money limits, clock/timezone, and Wi-Fi configuration are
  documented in [`docs/API.md`](docs/API.md) and can be added incrementally.
- Entity icons ship in [`custom_components/evse_energy/icons.json`](custom_components/evse_energy/icons.json)
  and show up immediately — no external repo needed.

## Integration/device icon

The green plug icon **only appears in the Home Assistant UI after it is added to
the central [`home-assistant/brands`](https://github.com/home-assistant/brands)
repository** — Home Assistant does **not** load a brand icon from a custom
integration's own folder. This is a one-time PR, unrelated to installing the
integration (which works fine without it).

Ready-to-submit PNGs are pre-generated in [`brands/`](brands/) (source:
[`assets/icon.svg`](assets/icon.svg)). To submit:

1. Fork `home-assistant/brands`.
2. Create `custom_integrations/evse_energy/` and copy in:
   - `icon.png` (256×256) and `icon@2x.png` (512×512)
   - `logo.png` and `logo@2x.png` (optional; may equal the icons)
3. Open a PR. Once merged, HACS and the HA integrations/devices pages show the
   icon automatically by the `evse_energy` domain.

Prefer the charger's own favicon instead? Grab it on your LAN:
`curl http://<charger-ip>/favicon.ico -o brands/icon.png`, then resize to
256×256 / 512×512.

## Disclaimer

Not affiliated with the charger manufacturer. Reverse-engineered from the device
web UI and a network capture. Use at your own risk — controlling an EV charger
affects real hardware.
