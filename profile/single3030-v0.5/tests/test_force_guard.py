"""Executable guard contracts with injected time; no hardware or mocks."""
import importlib
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


class ForceGuardTests(unittest.TestCase):
    def api(self):
        try:
            return importlib.import_module("source.force_guard")
        except ModuleNotFoundError as exc:
            if exc.name == "source.force_guard":
                self.fail("Required real force guard has not been implemented")
            raise

    def inputs(self, now_ms=100, **changes):
        values = dict(force_N=0.0, sample_time_ms=now_ms,
                      heartbeat_time_ms=now_ms, calibrated=True,
                      adc_connected=True, estop=False,
                      limit_low=False, limit_high=False)
        values.update(changes)
        return self.api().GuardInputs(**values)

    def test_boot_inhibits_every_movement_mode(self):
        # Removing the initial disarmed state would admit a boot-time move.
        for mode in ("HOME", "JOG", "RETURN", "TEST"):
            with self.subTest(mode=mode):
                result = self.api().ForceGuard().step(100, self.inputs(), command=mode)
                self.assertEqual(result.state, "DISARMED")
                self.assertFalse(result.motion_permit)
                self.assertEqual(result.faults, frozenset())

    def test_manual_arm_admits_healthy_movements_and_disarm_removes_permit(self):
        # Missing explicit ARM must never become an automatic start.
        guard = self.api().ForceGuard()
        self.assertFalse(guard.step(100, self.inputs()).motion_permit)
        armed = guard.step(101, self.inputs(101), command="ARM")
        self.assertEqual(armed.state, "ARMED")
        self.assertTrue(armed.motion_permit)
        for time_ms, mode in ((102, "HOME"), (103, "JOG"),
                              (104, "RETURN"), (105, "TEST")):
            result = guard.step(time_ms, self.inputs(time_ms), command=mode)
            self.assertTrue(result.motion_permit)
            self.assertEqual(result.state, "ARMED")
        stopped = guard.step(106, self.inputs(106), command="DISARM")
        self.assertEqual(stopped.state, "DISARMED")
        self.assertFalse(stopped.motion_permit)

    def test_signed_force_at_or_beyond_limit_latches_until_manual_reset(self):
        # A one-sided or strict-greater comparison misses these trip boundaries.
        for force in (10000, -10000, 10001, -10001):
            with self.subTest(force_N=force):
                guard = self.api().ForceGuard()
                guard.step(100, self.inputs(), command="ARM")
                tripped = guard.step(101, self.inputs(101, force_N=force), command="TEST")
                self.assertEqual(tripped.state, "FAULT_LATCHED")
                self.assertFalse(tripped.motion_permit)
                self.assertEqual(tripped.faults, frozenset({"OVERFORCE"}))
                for time_ms, command in ((102, None), (103, "ARM"), (104, "DISARM")):
                    recovered = guard.step(time_ms, self.inputs(time_ms), command=command)
                    self.assertEqual(recovered.state, "FAULT_LATCHED")
                    self.assertFalse(recovered.motion_permit)
                    self.assertEqual(recovered.faults, frozenset({"OVERFORCE"}))

    def test_force_just_inside_both_boundaries_remains_armed(self):
        # Overly broad comparisons would reject these valid signed loads.
        guard = self.api().ForceGuard()
        guard.step(100, self.inputs(), command="ARM")
        self.assertTrue(guard.step(101, self.inputs(101, force_N=9999)).motion_permit)
        self.assertTrue(guard.step(102, self.inputs(102, force_N=-9999)).motion_permit)

    def test_nan_and_infinite_adc_force_deny_arm_and_latch(self):
        # IEEE NaN bypasses ordinary greater-than comparisons without a finite check.
        for force in (float("nan"), float("inf"), float("-inf")):
            with self.subTest(force_N=force):
                result = self.api().ForceGuard().step(
                    100, self.inputs(force_N=force), command="ARM")
                self.assertEqual(result.state, "FAULT_LATCHED")
                self.assertFalse(result.motion_permit)
                self.assertEqual(result.faults, frozenset({"ADC_INVALID"}))

    def test_missing_adc_force_fails_closed_without_throwing(self):
        # None is the uncalibrated/missing-force boundary, not a usable zero.
        try:
            result = self.api().ForceGuard().step(
                100, self.inputs(force_N=None), command="ARM")
        except TypeError:
            self.fail("Missing ADC force must return inhibit, not throw")
        self.assertEqual(result.state, "FAULT_LATCHED")
        self.assertFalse(result.motion_permit)
        self.assertEqual(result.faults, frozenset({"ADC_INVALID"}))

    def test_invalid_or_reversed_caller_clock_latches(self):
        # A NaN or reversed clock must not keep a lease alive indefinitely.
        for now_ms in (99, -1, float("nan"), float("inf")):
            with self.subTest(now_ms=now_ms):
                guard = self.api().ForceGuard()
                guard.step(100, self.inputs(), command="ARM")
                result = guard.step(now_ms, self.inputs(), command="TEST")
                self.assertEqual(result.state, "FAULT_LATCHED")
                self.assertFalse(result.motion_permit)
                self.assertIn("CLOCK_INVALID", result.faults)

    def test_unconfirmed_stop_inputs_are_not_treated_as_released(self):
        # None/0 are not confirmed released Boolean input readings.
        for field, fault in (("estop", "ESTOP"), ("limit_low", "LIMIT_LOW"),
                             ("limit_high", "LIMIT_HIGH")):
            for value in (None, 0):
                with self.subTest(input=field, value=value):
                    result = self.api().ForceGuard().step(
                        100, self.inputs(**{field: value}), command="ARM")
                    self.assertFalse(result.motion_permit)
                    self.assertEqual(result.faults, frozenset({fault}))

    def test_disconnect_and_uncalibrated_data_deny_arm(self):
        # Connection and calibration cannot be inferred from a plausible force.
        for changes, fault in (({"adc_connected": False}, "ADC_DISCONNECTED"),
                               ({"calibrated": False}, "UNCALIBRATED")):
            with self.subTest(fault=fault):
                result = self.api().ForceGuard().step(
                    100, self.inputs(**changes), command="ARM")
                self.assertEqual(result.state, "FAULT_LATCHED")
                self.assertFalse(result.motion_permit)
                self.assertEqual(result.faults, frozenset({fault}))

    def test_estop_and_each_limit_deny_arm_from_boot(self):
        # A mode-only limit check would incorrectly permit ARM here.
        for field, fault in (("estop", "ESTOP"), ("limit_low", "LIMIT_LOW"),
                             ("limit_high", "LIMIT_HIGH")):
            with self.subTest(input=field):
                result = self.api().ForceGuard().step(
                    100, self.inputs(**{field: True}), command="ARM")
                self.assertEqual(result.state, "FAULT_LATCHED")
                self.assertFalse(result.motion_permit)
                self.assertEqual(result.faults, frozenset({fault}))

    def test_stop_inputs_and_force_fault_inhibit_every_movement_mode(self):
        # HOME/RETURN must not bypass the same gate used by TEST/JOG.
        cases = (({"estop": True}, "ESTOP"),
                 ({"limit_low": True}, "LIMIT_LOW"),
                 ({"limit_high": True}, "LIMIT_HIGH"),
                 ({"force_N": -10001}, "OVERFORCE"))
        for changes, fault in cases:
            for mode in ("HOME", "JOG", "RETURN", "TEST"):
                with self.subTest(fault=fault, mode=mode):
                    guard = self.api().ForceGuard()
                    guard.step(100, self.inputs(), command="ARM")
                    result = guard.step(101, self.inputs(101, **changes), command=mode)
                    self.assertEqual(result.state, "FAULT_LATCHED")
                    self.assertFalse(result.motion_permit)
                    self.assertEqual(result.faults, frozenset({fault}))

    def test_simultaneous_faults_are_preserved_before_arm_is_processed(self):
        # An elif/early return would discard faults or allow an enable glitch.
        inputs = self.inputs(1000, force_N=10001, sample_time_ms=900,
                             heartbeat_time_ms=700, calibrated=False,
                             adc_connected=False, estop=True,
                             limit_low=True, limit_high=True)
        result = self.api().ForceGuard().step(1000, inputs, command="ARM")
        self.assertFalse(result.motion_permit)
        self.assertEqual(result.state, "FAULT_LATCHED")
        self.assertEqual(result.faults, frozenset({"OVERFORCE", "ADC_STALE",
                         "HEARTBEAT_STALE", "UNCALIBRATED", "ADC_DISCONNECTED",
                         "ESTOP", "LIMIT_LOW", "LIMIT_HIGH"}))

    def test_reset_below_ten_percent_clears_latch_but_never_arms(self):
        # Reset must not double as ARM, even after every fault disappears.
        for reset_force in (999, -999):
            with self.subTest(reset_force_N=reset_force):
                guard = self.api().ForceGuard()
                guard.step(100, self.inputs(force_N=10000))
                reset = guard.step(101, self.inputs(101, force_N=reset_force), command="RESET")
                self.assertEqual(reset.state, "DISARMED")
                self.assertFalse(reset.motion_permit)
                self.assertEqual(reset.faults, frozenset())
                move = guard.step(102, self.inputs(102), command="TEST")
                self.assertEqual(move.state, "DISARMED")
                self.assertFalse(move.motion_permit)
                armed = guard.step(103, self.inputs(103), command="ARM")
                self.assertEqual(armed.state, "ARMED")
                self.assertTrue(armed.motion_permit)

    def test_reset_at_or_above_ten_percent_retains_fault(self):
        # Using <= would accept the exact 10% residual-load boundary.
        for reset_force in (1000, -1000, 1001, -1001):
            with self.subTest(reset_force_N=reset_force):
                guard = self.api().ForceGuard()
                guard.step(100, self.inputs(force_N=10000))
                reset = guard.step(101, self.inputs(101, force_N=reset_force), command="RESET")
                self.assertEqual(reset.state, "FAULT_LATCHED")
                self.assertFalse(reset.motion_permit)
                self.assertEqual(reset.faults, frozenset({"OVERFORCE"}))

    def test_reset_requires_every_live_fault_clear(self):
        # Low force alone cannot authorize recovery with a broken interlock.
        cases = (({"estop": True}, "ESTOP"),
                 ({"limit_low": True}, "LIMIT_LOW"),
                 ({"limit_high": True}, "LIMIT_HIGH"),
                 ({"calibrated": False}, "UNCALIBRATED"),
                 ({"adc_connected": False}, "ADC_DISCONNECTED"),
                 ({"sample_time_ms": 51}, "ADC_STALE"),
                 ({"heartbeat_time_ms": None}, "HEARTBEAT_STALE"),
                 ({"force_N": float("nan")}, "ADC_INVALID"))
        for changes, fault in cases:
            with self.subTest(fault=fault):
                guard = self.api().ForceGuard()
                guard.step(100, self.inputs(force_N=-10000))
                reset = guard.step(101, self.inputs(101, **changes), command="RESET")
                self.assertEqual(reset.state, "FAULT_LATCHED")
                self.assertFalse(reset.motion_permit)
                self.assertEqual(reset.faults, frozenset({"OVERFORCE", fault}))

    def test_reset_while_armed_disarms(self):
        # Treating RESET as an unknown no-op would leave a live motor permit.
        guard = self.api().ForceGuard()
        guard.step(100, self.inputs(), command="ARM")
        result = guard.step(101, self.inputs(101), command="RESET")
        self.assertEqual(result.state, "DISARMED")
        self.assertFalse(result.motion_permit)

    def test_configured_force_limit_also_scales_reset_threshold(self):
        # A hardcoded 10 kN trip or 1 kN reset ignores the selected machine limit.
        try:
            guard = self.api().ForceGuard(force_limit_N=2000)
        except TypeError:
            self.fail("Guard force-limit configuration has not been implemented")
        self.assertTrue(guard.step(100, self.inputs(force_N=1999), command="ARM").motion_permit)
        tripped = guard.step(101, self.inputs(101, force_N=-2000))
        self.assertEqual(tripped.faults, frozenset({"OVERFORCE"}))
        self.assertFalse(guard.step(102, self.inputs(102, force_N=200), command="RESET").motion_permit)
        self.assertEqual(guard.step(103, self.inputs(103, force_N=199), command="RESET").state,
                         "DISARMED")

    def test_configured_deadlines_control_actual_expiration(self):
        # Merely storing configurable numbers must not leave default deadlines active.
        try:
            guard = self.api().ForceGuard(sample_timeout_ms=20, heartbeat_timeout_ms=100)
        except TypeError:
            self.fail("Guard freshness configuration has not been implemented")
        guard.step(100, self.inputs(), command="ARM")
        self.assertTrue(guard.step(119, self.inputs(119, sample_time_ms=100)).motion_permit)
        self.assertEqual(guard.step(120, self.inputs(120, sample_time_ms=100)).faults,
                         frozenset({"ADC_STALE"}))
        guard.step(121, self.inputs(121), command="RESET")
        guard.step(122, self.inputs(122), command="ARM")
        self.assertEqual(guard.step(222, self.inputs(222, heartbeat_time_ms=122)).faults,
                         frozenset({"HEARTBEAT_STALE"}))

    def test_invalid_configuration_is_rejected(self):
        # Nonpositive/NaN deadlines and limits could disable the supervision gate.
        for field in ("force_limit_N", "sample_timeout_ms", "heartbeat_timeout_ms"):
            for value in (0, -1, float("nan"), float("inf")):
                with self.subTest(field=field, value=value):
                    try:
                        with self.assertRaises(ValueError):
                            self.api().ForceGuard(**{field: value})
                    except TypeError:
                        self.fail("Guard configuration validation has not been implemented")

    def test_malformed_numeric_inputs_fail_closed_without_exceptions(self):
        # Untyped ADC/transport input must not escape through TypeError or bool-as-1.
        cases = (({"force_N": "bad"}, "ADC_INVALID"),
                 ({"force_N": True}, "ADC_INVALID"),
                 ({"sample_time_ms": "bad"}, "ADC_TIME_INVALID"),
                 ({"heartbeat_time_ms": True}, "HEARTBEAT_TIME_INVALID"))
        for changes, fault in cases:
            with self.subTest(fault=fault, changes=changes):
                try:
                    result = self.api().ForceGuard().step(
                        100, self.inputs(**changes), command="ARM")
                except (TypeError, ValueError):
                    self.fail("Malformed numeric input must return a latched inhibit")
                self.assertFalse(result.motion_permit)
                self.assertEqual(result.faults, frozenset({fault}))

    def test_missing_caller_clock_fails_closed_without_exception(self):
        try:
            result = self.api().ForceGuard().step(None, self.inputs(), command="ARM")
        except (TypeError, ValueError):
            self.fail("Missing caller clock must return a latched inhibit")
        self.assertFalse(result.motion_permit)
        self.assertIn("CLOCK_INVALID", result.faults)

    def test_unknown_command_cannot_keep_an_armed_permit(self):
        # A misspelled/raw command must not inherit an existing permit.
        guard = self.api().ForceGuard()
        guard.step(100, self.inputs(), command="ARM")
        result = guard.step(101, self.inputs(101), command="RAW_MOVE")
        self.assertEqual(result.state, "FAULT_LATCHED")
        self.assertFalse(result.motion_permit)
        self.assertEqual(result.faults, frozenset({"INVALID_COMMAND"}))

    def test_expired_sample_denies_arm_at_fifty_ms_deadline(self):
        # Changing >= to > would admit a sample at its expiration instant.
        for stamp in (950, 949, None):
            with self.subTest(sample_time_ms=stamp):
                result = self.api().ForceGuard().step(
                    1000, self.inputs(1000, sample_time_ms=stamp), command="ARM")
                self.assertFalse(result.motion_permit)
                self.assertEqual(result.faults, frozenset({"ADC_STALE"}))

    def test_heartbeat_loss_latches_at_two_hundred_fifty_ms_deadline(self):
        # A fresh ADC cannot renew an expired host lease.
        for stamp in (750, 749, None):
            with self.subTest(heartbeat_time_ms=stamp):
                guard = self.api().ForceGuard()
                guard.step(700, self.inputs(700), command="ARM")
                result = guard.step(1000, self.inputs(1000, heartbeat_time_ms=stamp))
                self.assertEqual(result.state, "FAULT_LATCHED")
                self.assertFalse(result.motion_permit)
                self.assertEqual(result.faults, frozenset({"HEARTBEAT_STALE"}))

    def test_freshness_just_inside_deadlines_allows_manual_arm(self):
        # A zero-age-only implementation would reject valid leased data.
        result = self.api().ForceGuard().step(
            1000, self.inputs(1000, sample_time_ms=951,
                              heartbeat_time_ms=751), command="ARM")
        self.assertEqual(result.state, "ARMED")
        self.assertTrue(result.motion_permit)

    def test_future_or_nonfinite_data_timestamps_fail_closed(self):
        # Future timestamps must not produce a negative age and renew a lease.
        cases = (({"sample_time_ms": 1001}, "ADC_TIME_INVALID"),
                 ({"sample_time_ms": float("nan")}, "ADC_TIME_INVALID"),
                 ({"heartbeat_time_ms": 1001}, "HEARTBEAT_TIME_INVALID"),
                 ({"heartbeat_time_ms": float("inf")}, "HEARTBEAT_TIME_INVALID"))
        for changes, fault in cases:
            with self.subTest(fault=fault, changes=changes):
                result = self.api().ForceGuard().step(
                    1000, self.inputs(1000, **changes), command="ARM")
                self.assertFalse(result.motion_permit)
                self.assertEqual(result.faults, frozenset({fault}))


if __name__ == "__main__":
    unittest.main()
