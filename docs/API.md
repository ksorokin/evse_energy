# EVSE Energy (Energy Star) — HTTP API

Reverse-engineered from the device web UI (`scriptRU.js`) and a captured HAR
(`192.168.50.73.har`). The charger is an ESP32-based EVSE that serves a
single-page web UI and a tiny HTTP API on port 80.

- **Base URL:** `http://<device-ip>/` (plain HTTP, port 80)
- **Auth:** Optional HTTP Basic auth. Credentials are configured on the device
  via `/configHttp` (`httpUsername` / `httpPassword`). If unset, the API is open
  on the LAN. The capture contained no `Authorization` header.
- **Content type for writes:** `application/x-www-form-urlencoded`
- **All calls use `POST`** (even the read-only ones).

The device is designed to be **polled**: the UI POSTs to `/main` roughly once
per second and re-renders from the returned JSON. There is no push/websocket.

> ⚠️ After sending any command the UI ignores the next 2 poll cycles
> (`ignoreCount = 2`) because the device state lags the command by ~1–2 seconds.
> An integration should optimistically reflect the change and re-poll shortly
> after.

---

## Endpoints

| Method | Path             | Body                                   | Returns            | Purpose |
|--------|------------------|----------------------------------------|--------------------|---------|
| POST   | `/main`          | *(empty)*                              | JSON state object  | Live telemetry + settings (poll this) |
| POST   | `/init`          | *(empty)*                              | JSON config object | Static/config data read once on page load |
| POST   | `/pageEvent`     | `<name>=<value>` + header `pageEvent:<name>` | *(empty)*    | Set a single parameter / issue a command |
| POST   | `/config`        | `ssidName=…&ssidPassword=…&WifiMode=…&mac_bind=…&STA_MAC=…` | *(empty)* | Save station Wi-Fi settings (reboots device) |
| POST   | `/configAP`      | `ssidNameAP=…&ssidPasswordAP=…`        | *(empty)*          | Save access-point settings (reboots device) |
| POST   | `/configHttp`    | `httpUsername=…&httpPassword=…`        | *(empty)*          | Save HTTP Basic credentials (reboots device) |
| POST   | `/scan`          | *(empty)*                              | *(empty)*          | Start a Wi-Fi scan |
| POST   | `/scanResult`    | *(empty)*                              | HTML list / `Scanning...` | Poll for Wi-Fi scan results |
| POST   | `/get_log`       | *(empty)*                              | *(empty)*          | Start reading the device log |
| POST   | `/get_logResult` | *(empty)*                              | text / `Reading log...` | Poll for log contents |

### `/pageEvent` request shape

```
POST /pageEvent HTTP/1.1
Content-type: application/x-www-form-urlencoded
pageEvent: currentSet

currentSet=16
```

The custom `pageEvent` header carries the parameter name and the body repeats it
as `name=value`. Response body is empty (status 200).

---

## `/main` response (live state)

Example captured payload:

```json
{
  "evseEnabled": 1, "state": 20, "pilot": 4, "currentSet": 7,
  "curDesign": 16, "typeEvse": 1, "typeRelay": 4,
  "aiModecurrent": 15, "aiStatus": 0, "aiVoltage": 200, "aiPatameter": 200,
  "restricted_mode": 0, "ground": 1, "groundCtrl": 1,
  "timerType": 2, "limitsStatus": 512,
  "timeLimit": 0, "energyLimit": 0, "moneyLimit": 0,
  "tarif": 100, "tarif_2": 200, "tarif_3": 300,
  "tarif_2_start": 1380, "tarif_2_stop": 420, "tarif_3_start": 0, "tarif_3_stop": 0,
  "tarif_2_status": 0, "tarif_3_status": 0, "current_tarif": 0,
  "tmp_ctrl_val": 0, "add_curr": 0, "led_ctrl": 0, "one_charge": 0, "tmp_ctrl": 0,
  "startSchedule1": 162, "stopSchedule1": 412, "currentSchedule1": 16, "energySchedule1": 100,
  "startSchedule2": 1380, "stopSchedule2": 419, "currentSchedule2": 10, "energySchedule2": 15,
  "totalEnergy": 15121.21094, "sessionStart": 0, "sessionTime": 3978,
  "sessionEnergy": 3.570665598, "sessionMoney": 3.570665598,
  "IEM1": 2644.476563, "IEM2": 2644.476563, "IEM1_money": 2644.476563, "IEM2_money": 2644.476563,
  "systemTime": 1783595728, "timeZone": 2,
  "curMeas1": 0, "curMeas2": 0, "curMeas3": 0,
  "voltMeas1": 227.9271851, "voltMeas2": 0, "voltMeas3": 0,
  "temperature2": 26, "temperature1": 36,
  "leakValue": 0, "vBat": 0.739599586, "powerMeas": 0,
  "adapter": 255, "STA_IP_Addres": "192.168.50.73"
}
```

### Field reference

| Field | Type | Unit | Meaning |
|-------|------|------|---------|
| `evseEnabled` | int | 0/1 | Charging output enabled (mirror of `limitsStatus` bit 9) |
| `state` | int | enum | Charger state machine — see **State enum** |
| `pilot` | int | enum | Control-Pilot / car connection — see **Pilot enum** |
| `currentSet` | int | A | Charging current set-point (writable) |
| `curDesign` | int | A | Hardware max design current (e.g. 16, 32, 80) |
| `typeEvse` | int | enum | EVSE type: 1 = single-phase, 2 = three-phase |
| `typeRelay` | int | — | Relay type/config code |
| `aiStatus` / `aiModecurrent` | int | enum / A | Adaptive ("AI") mode status and its computed current |
| `aiVoltage` | int | V | Adaptive-mode voltage threshold (writable, `aiVoltage`) |
| `aiPatameter` | int | — | Adaptive-mode power parameter (writable, `aiPatameter`) *(sic: device spelling)* |
| `restricted_mode` | int | 0/1 | Restricted mode caps current at 16 A (writable) |
| `ground` | int | 0/1 | Ground (PE) presence detected |
| `groundCtrl` | int | 1/2 | Ground-check control: 1 = off, 2 = on (writable) |
| `timerType` | int | enum | Active timer/limit mode |
| `limitsStatus` | int | bitfield | Limits + enable flags — see **limitsStatus bits** |
| `timeLimit` | int | min | Time limit (writable) |
| `energyLimit` | int | Wh/kWh | Energy limit (writable) |
| `moneyLimit` | int | — | Money limit (writable) |
| `tarif`, `tarif_2`, `tarif_3` | int | price×100 | Tariff rates (writable) |
| `tarif_2_start/stop`, `tarif_3_start/stop` | int | minutes-of-day | Tariff windows (writable) |
| `tarif_2_status`, `tarif_3_status` | int | 0/1 | Tariff enabled (writable) |
| `current_tarif` | int | enum | Currently active tariff |
| `tmp_ctrl` / `tmp_ctrl_val` | int | 0/1 / °C | Temperature-throttle control + active throttle value |
| `add_curr` | int | 0/1 | "Add current" option (writable) |
| `led_ctrl` | int | 0/1 | LED indication control (writable) |
| `one_charge` | int | 0/1 | Single-charge (disable after one session) (writable) |
| `startSchedule1/2`, `stopSchedule1/2` | int | minutes-of-day | Schedule windows (writable) |
| `currentSchedule1/2` | int | A | Schedule charging current (writable) |
| `energySchedule1/2` | int | kWh | Schedule energy target (writable) |
| `totalEnergy` | float | kWh | Lifetime energy (monotonic) |
| `sessionStart` | int | epoch | Session start time |
| `sessionTime` | int | s | Current session duration |
| `sessionEnergy` | float | kWh | Current session energy |
| `sessionMoney` | float | — | Current session cost |
| `IEM1`, `IEM2` | float | kWh | Independent energy meters 1 & 2 (resettable) |
| `IEM1_money`, `IEM2_money` | float | — | Energy-meter cost totals |
| `systemTime` | int | epoch | Device clock (writable, `systemTime`) |
| `timeZone` | int | h | UTC offset (writable, `timeZone`) |
| `curMeas1/2/3` | float | A | Measured current per phase |
| `voltMeas1/2/3` | float | V | Measured voltage per phase |
| `powerMeas` | float | W | Measured power |
| `temperature1` | int | °C | Temperature sensor 1 (relay/board) |
| `temperature2` | int | °C | Temperature sensor 2 (plug) |
| `leakValue` | float | mA | Residual leakage current |
| `vBat` | float | V | Internal backup-battery voltage |
| `adapter` | int | code | Plug adapter code; ≤ 16 forces 16 A cap; 255 = none |
| `STA_IP_Addres` | str | — | Device LAN IP *(sic: device spelling)* |

#### State enum (`state`)

| Val | Meaning (IEC 61851 analogue) |
|-----|------------------------------|
| 0 | Unknown / no data |
| 1 | Ready (State A — no vehicle) |
| 2 | Waiting (State B — vehicle connected) |
| 3 | Charging (State C) |
| 4 | State D |
| 5 | State E |
| 6 | State F |
| 7 | Leakage (high) |
| 8 | No ground |
| 10 | Plug over-temperature |
| 11 | Relay over-temperature |
| 12 | Over-current |
| 13 | Over-voltage |
| 14 | Under-voltage |
| 15 | Limited by time |
| 16 | Limited by energy |
| 17 | Limited by money |
| 18 | Limited by schedule 1 |
| 19 | Limited by schedule 2 |
| 20 | Disabled by user |
| 21 | Relay stuck error |
| 22 | Limited by adaptive mode |
| 23 | Diode error |
| 24 | Leakage (low) |

#### Pilot enum (`pilot`) — car connection

| Val | Connected? |
|-----|-----------|
| 0 | N/A |
| 2 | Yes (State B) |
| 3 | Yes (State C) |
| 4 | N/A (State F) |
| 5 | Yes (State E) |
| 6 | N/A |
| other | No |

#### `limitsStatus` bitfield

Bit index → flag (set with `postPageEvent("limitsStatus", newValue)` after
flipping the bit):

| Bit | Value | Flag |
|-----|-------|------|
| 0 | 1 | `ENERGY_LIMITED` |
| 1 | 2 | `TIME_LIMITED` |
| 2 | 4 | `MONEY_LIMITED` |
| 3 | 8 | `SCHEDULE_1_ENABLED` |
| 4 | 16 | `SCHEDULE_2_ENABLED` |
| 5 | 32 | `SCHEDULE_1_ENERGY` |
| 6 | 64 | `SCHEDULE_1_CURRENT` |
| 7 | 128 | `SCHEDULE_2_ENERGY` |
| 8 | 256 | `SCHEDULE_2_CURRENT` |
| 9 | 512 | `EVSE_ENABLED` ← **"stop charging" flag** (see note) |
| 10 | 1024 | `LIMITS_SUSPENDED` |
| 11 | 2048 | `DELAYED_LIMIT` |
| 12 | 4096 | `ERRORS_SUSPENDED` |
| 13 | 8192 | `SCHEDS_SUSPENDED` |

> ⚠️ **Bit 9 is inverted** relative to its name. The UI control that flips it is
> labelled *"Остановить процесс заряда"* ("Stop the charging process"): when the
> toggle is ON, the bit is **set** and charging **stops**. So **set = charging
> disabled**, **clear = charging enabled**. This matches the sample payload,
> where `limitsStatus:512` (bit 9 set) accompanies `state:20` ("disabled by
> user").

**To start charging:** `limitsStatus &= ~512` then POST it (clear the bit).
**To stop charging:** `limitsStatus |= 512` then POST it (set the bit).

---

## `/init` response (config, read once)

Superset of Wi-Fi/admin fields not all present in `/main`. Observed keys:

`minVoltage`, `minCurrent`, `curDesign`, `pageType` (0=Normal, 1=Pro),
`lang` (0=UA, 1=EN, 2=RU), `WifiMode` (2=AP, 3=AP+STA), `mac_bind`,
`STA_MAC`, `ESP_MAC`, `httpUsername`, `httpPassword`,
`ssidNameAP`, `ssidPasswordAP`, `ssidName`, `ssidPassword`.

`ESP_MAC` is the natural stable unique-id for the device.

---

## Writable parameters via `/pageEvent`

All are `postPageEvent("<name>", <value>)`:

| Name | Values | Effect |
|------|--------|--------|
| `limitsStatus` | int bitfield | Enable/disable charging (bit 9, inverted) + all limit toggles (see bits) |
| `currentSet` | A (min…curDesign, ≤16 if restricted) | Charging current |
| `restricted_mode` | 0/1 | Cap current at 16 A |
| `aiMode` | 0/1/2/3 | Adaptive mode: 0=off, 1=Voltage, 2=Auto, 3=Power |
| `aiVoltage` | V | Adaptive voltage threshold |
| `aiPatameter` | int | Adaptive power parameter |
| `groundCtrl` | 1/2 | Ground check off/on |
| `add_curr` | 0/1 | Add-current option |
| `led_ctrl` | 0/1 | LED indication |
| `one_charge` | 0/1 | Stop after one session |
| `tmp_ctrl` | 0/1 | Temperature throttle |
| `security_ctrl` | 0/1 | Security/lock control |
| `timeLimit` | min | Time limit value |
| `energyLimit` | Wh | Energy limit value |
| `moneyLimit` | int | Money limit value |
| `timerType` | enum | Timer mode |
| `timeZone` | h | UTC offset |
| `systemTime` | epoch | Set device clock |
| `tarif`,`tarif_2`,`tarif_3` | price×100 | Tariffs |
| `tarif_2_start/stop`,`tarif_3_start/stop` | min-of-day | Tariff windows |
| `tarif_2_status`,`tarif_3_status` | 0/1 | Tariff enable |
| `startSchedule1/2`,`stopSchedule1/2` | min-of-day | Schedule windows |
| `currentSchedule1/2` | A | Schedule current |
| `energySchedule1/2` | kWh | Schedule energy |
| `minVoltage` | V | Minimum voltage cutoff |
| `rstEM1`, `rstEM2` | *(no value)* | Reset independent energy meter 1 / 2 |
| `pageType` | 0/1 | UI mode Normal/Pro |
| `lang` | 0/1/2 | UI language |
