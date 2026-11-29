"""Offline force-guard execution model, not Klipper/ESP firmware or hardware safety.

The caller supplies monotonic milliseconds and must evaluate every raw sample and
before motion admission. No actuator, queue, GPIO, or independent hardware cutout
is driven by this module.
"""
from dataclasses import dataclass
import math


def _finite_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


@dataclass(frozen=True)
class GuardInputs:
    force_N: float | None
    sample_time_ms: float | None
    heartbeat_time_ms: float | None
    calibrated: bool
    adc_connected: bool
    estop: bool = False
    limit_low: bool = False
    limit_high: bool = False


@dataclass(frozen=True)
class GuardDecision:
    state: str
    motion_permit: bool
    faults: frozenset[str]


class ForceGuard:
    def __init__(self, *, force_limit_N=10000, sample_timeout_ms=50,
                 heartbeat_timeout_ms=250):
        for value in (force_limit_N, sample_timeout_ms, heartbeat_timeout_ms):
            if not _finite_number(value) or value <= 0:
                raise ValueError("Finite positive guard limit/deadlines required")
        self._force_limit_N = force_limit_N
        self._sample_timeout_ms = sample_timeout_ms
        self._heartbeat_timeout_ms = heartbeat_timeout_ms
        self._state = "DISARMED"
        self._faults = set()
        self._last_now_ms = None

    def step(self, now_ms, inputs, *, command=None):
        """Evaluate one snapshot; fault checks always precede command handling.

        Defaults (10 kN, 50 ms ADC age, 250 ms heartbeat age) are design choices,
        not validated hardware reaction times. Deadlines expire inclusively;
        a latched fault clears only with healthy inputs and abs(force)<10%.
        RESET always leaves motion inhibited; ARM must be a subsequent call.
        Stop inputs must explicitly be False (confirmed released).
        """
        live_faults = set()
        clock_valid = (_finite_number(now_ms) and now_ms >= 0 and
                       (self._last_now_ms is None or now_ms >= self._last_now_ms))
        if not clock_valid:
            live_faults.add("CLOCK_INVALID")
        else:
            self._last_now_ms = now_ms
        if not _finite_number(inputs.force_N):
            live_faults.add("ADC_INVALID")
        elif abs(inputs.force_N) >= self._force_limit_N:
            live_faults.add("OVERFORCE")
        if not inputs.adc_connected:
            live_faults.add("ADC_DISCONNECTED")
        if not inputs.calibrated:
            live_faults.add("UNCALIBRATED")
        for stamp, timeout, prefix in (
            (inputs.sample_time_ms, self._sample_timeout_ms, "ADC"),
            (inputs.heartbeat_time_ms, self._heartbeat_timeout_ms, "HEARTBEAT"),
        ):
            if stamp is None:
                live_faults.add(prefix + "_STALE")
            elif not _finite_number(stamp) or (clock_valid and stamp > now_ms):
                live_faults.add(prefix + "_TIME_INVALID")
            elif clock_valid and now_ms - stamp >= timeout:
                live_faults.add(prefix + "_STALE")
        for active, fault in ((inputs.estop, "ESTOP"),
                              (inputs.limit_low, "LIMIT_LOW"),
                              (inputs.limit_high, "LIMIT_HIGH")):
            if active is not False:
                live_faults.add(fault)
        if command not in (None, "ARM", "RESET", "DISARM", "HOME", "JOG", "RETURN", "TEST"):
            live_faults.add("INVALID_COMMAND")
        self._faults.update(live_faults)
        if self._faults:
            self._state = "FAULT_LATCHED"
        if self._state == "FAULT_LATCHED":
            if (command == "RESET" and not live_faults and
                    abs(inputs.force_N) < 0.1 * self._force_limit_N):
                self._faults.clear()
                self._state = "DISARMED"
            return GuardDecision(self._state, False, frozenset(self._faults))
        if command == "ARM":
            self._state = "ARMED"
        elif command in ("DISARM", "RESET"):
            self._state = "DISARMED"
        return GuardDecision(self._state, self._state == "ARMED", frozenset(self._faults))
