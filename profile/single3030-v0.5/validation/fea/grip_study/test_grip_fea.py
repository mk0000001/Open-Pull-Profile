"""Independent force, beam and convergence oracles for the actual study solver."""
import importlib
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))


class StudyContractTests(unittest.TestCase):
    def api(self):
        try:
            return importlib.import_module("grip_fea")
        except ModuleNotFoundError as exc:
            if exc.name == "grip_fea":
                self.fail("Actual grip study solver is not implemented")
            raise

    def test_nominal_jaw_anchor_uses_half_patch_force_and_eccentricity(self):
        # Omitting contact eccentricity would miss the nominal bending stress.
        h = self.api().hand_anchor(10000)
        self.assertEqual(h["section_force_N"], 5000)
        self.assertEqual(h["section_moment_Nmm"], 45000)
        self.assertEqual(h["A_mm2"], 1440)
        self.assertEqual(h["I_mm4"], 38880)
        self.assertAlmostEqual(h["sigma_mean_MPa"], 3.4722222222, places=8)
        self.assertAlmostEqual(h["sigma_top_MPa"], 13.8888888889, places=8)
        self.assertAlmostEqual(h["isolated_jaw_mean_u_mm"], 0.00199074074074, places=12)

    def test_equilibrium_reports_unbalanced_force_and_moment(self):
        # A reaction norm alone would hide a wrong-sign reaction or missing moment.
        r = self.api().equilibrium_metrics([10000, 0, 0], [-9990, 0, 0],
                                           [0, 1700000, 0], [0, -1683000, 0])
        self.assertAlmostEqual(r["force_error_pct"], 0.1, places=10)
        self.assertAlmostEqual(r["moment_error_pct"], 1.0, places=10)

    def test_convergence_uses_both_displacement_and_p99_criteria(self):
        # A small stress change must not hide a 10% displacement change.
        good = self.api().convergence({"max_disp_mm": 1.01, "p99_vm_MPa": 103},
                                     {"max_disp_mm": 1.0, "p99_vm_MPa": 100})
        self.assertTrue(good["meets_quick_fea_thresholds"])
        bad = self.api().convergence({"max_disp_mm": 1.10, "p99_vm_MPa": 103},
                                    {"max_disp_mm": 1.0, "p99_vm_MPa": 100})
        self.assertFalse(bad["meets_quick_fea_thresholds"])

    def test_actual_quadratic_solve_balances_load_and_cut_section(self):
        # Actual assembled reactions and section stress recovery must balance
        # independent physical loads, not a fabricated result dictionary.
        api = self.api()
        if not hasattr(api, "run_case"):
            self.fail("Actual quadratic-tetra elasticity solve is not implemented")
        result = api.run_case(HERE.parent / "inputs" / "fixed_grip_lower.step",
                              8.0, HERE / "coarse_8mm")
        self.assertEqual(result["mesh"]["element"], "P2 tetrahedral displacement")
        self.assertAlmostEqual(result["static"]["applied_force_N"][0], 10000, delta=1)
        self.assertAlmostEqual(result["static"]["reaction_force_N"][0], -10000, delta=100)
        self.assertLess(result["static"]["force_error_pct"], 1.0)
        self.assertLess(result["static"]["moment_error_pct"], 1.0)
        self.assertAlmostEqual(result["section"]["force_N"], 5000, delta=750)
        self.assertAlmostEqual(result["section"]["moment_Nmm"], 45000, delta=6750)
        self.assertGreater(result["static"]["max_disp_mm"], 0)
        self.assertTrue((HERE / "coarse_8mm" / "contours.png").is_file())


if __name__ == "__main__":
    unittest.main()
