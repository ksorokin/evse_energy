"""Constants for the EVSE Energy integration."""

from __future__ import annotations

from typing import Final

DOMAIN: Final = "evse_energy"

MANUFACTURER: Final = "EVSE Energy"
MODEL: Final = "Energy Star"

# Config / options entry keys
CONF_HOST: Final = "host"
CONF_SCAN_INTERVAL: Final = "scan_interval"

DEFAULT_SCAN_INTERVAL: Final = 10  # seconds
MIN_SCAN_INTERVAL: Final = 2
DEFAULT_TIMEOUT: Final = 10  # seconds

# --- Charging current bounds (fallbacks; real values come from /init) ---
DEFAULT_MIN_CURRENT: Final = 6
RESTRICTED_MAX_CURRENT: Final = 16
DEFAULT_MAX_CURRENT: Final = 32

# --- limitsStatus bitfield (bit indices) ---
LIMIT_ENERGY_LIMITED: Final = 0
LIMIT_TIME_LIMITED: Final = 1
LIMIT_MONEY_LIMITED: Final = 2
LIMIT_SCHEDULE_1_ENABLED: Final = 3
LIMIT_SCHEDULE_2_ENABLED: Final = 4
LIMIT_SCHEDULE_1_ENERGY: Final = 5
LIMIT_SCHEDULE_1_CURRENT: Final = 6
LIMIT_SCHEDULE_2_ENERGY: Final = 7
LIMIT_SCHEDULE_2_CURRENT: Final = 8
# NOTE: bit 9 is a "stop charging" flag (UI label: "Остановить процесс заряда").
# SET  => charging stopped/disabled; CLEAR => charging enabled. Semantics are
# therefore inverted relative to the constant name.
LIMIT_EVSE_ENABLED: Final = 9
LIMIT_LIMITS_SUSPENDED: Final = 10
LIMIT_DELAYED_LIMIT: Final = 11
LIMIT_ERRORS_SUSPENDED: Final = 12
LIMIT_SCHEDS_SUSPENDED: Final = 13

# --- Charger state enum (`state` field) ---
STATE_MAP: Final[dict[int, str]] = {
    0: "unknown",
    1: "ready",
    2: "waiting",
    3: "charging",
    4: "state_d",
    5: "state_e",
    6: "state_f",
    7: "leakage_high",
    8: "no_ground",
    10: "overtemp_plug",
    11: "overtemp_relay",
    12: "overcurrent",
    13: "overvoltage",
    14: "undervoltage",
    15: "limited_by_time",
    16: "limited_by_energy",
    17: "limited_by_money",
    18: "limited_by_schedule_1",
    19: "limited_by_schedule_2",
    20: "disabled_by_user",
    21: "relay_stuck",
    22: "limited_by_adaptive",
    23: "diode_error",
    24: "leakage_low",
}

# The full set of enum options exposed to HA (for translation + device_class enum)
STATE_OPTIONS: Final = sorted(set(STATE_MAP.values()))

# State that means the vehicle is actively drawing charge
STATE_CHARGING: Final = 3

# `pilot` values that mean a car is connected
PILOT_CONNECTED_VALUES: Final = {2, 3, 5}

# --- Adaptive ("AI") mode ---
AI_MODE_OFF: Final = 0
AI_MODE_MAP: Final[dict[int, str]] = {
    0: "off",
    1: "voltage",
    2: "auto",
    3: "power",
}
AI_MODE_OPTIONS: Final = [AI_MODE_MAP[k] for k in sorted(AI_MODE_MAP)]
AI_MODE_TO_VALUE: Final = {v: k for k, v in AI_MODE_MAP.items()}

# --- Ground check control (`groundCtrl`) ---
GROUND_CTRL_OFF: Final = 1
GROUND_CTRL_ON: Final = 2

# --- EVSE type (`typeEvse`) ---
EVSE_TYPE_MAP: Final[dict[int, str]] = {
    1: "single_phase",
    2: "three_phase",
}
