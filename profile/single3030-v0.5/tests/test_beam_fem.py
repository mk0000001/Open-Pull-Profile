"""Independent literal fixtures for the axial + Euler--Bernoulli FE solver.

Wrong N/mm units, eccentric-moment signs, missing axial compliance, nodal-only
bow sampling, unbalanced reactions and invalid physical inputs must fail here.
No expectation is obtained from source.physics or the FE implementation.
"""
import importlib
import sys
from pathlib import Path
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


class BeamFemTests(unittest.TestCase):
    def api(self):
        try:
            return importlib.import_module("source.beam_fem").solve_eccentric_cantilever
        except ModuleNotFoundError:
            self.fail("Required assembled axial/bending FE solver is not implemented")

    def solve_spine(self, force=10000, eccentricity=107, n_elements=16):
        return self.api()(force, 540, eccentricity, 200000, 2000,
                          1666666.6666666667, n_elements=n_elements,
                          extreme_fibre_mm=50)

    def test_axial_force_has_axial_compliance_without_bending(self):
        # 10000*540/(200000*2000) = .0135 mm, axial stress = 5 MPa.
        result = self.solve_spine(eccentricity=0)
        self.assertAlmostEqual(result["axial_extension_mm"], 0.0135, places=10)
        self.assertAlmostEqual(result["force_point_axial_opening_mm"], 0.0135, places=10)
        self.assertAlmostEqual(result["end_transverse_deflection_mm"], 0, places=10)
        self.assertAlmostEqual(result["end_rotation_rad"], 0, places=10)
        self.assertAlmostEqual(result["chord_bow_mm"], 0, places=10)
        self.assertAlmostEqual(result["max_normal_stress_MPa"], 5, places=7)

    def test_10kn_eccentric_loading_matches_independent_literal_fixture(self):
        # M=1070000 Nmm, EI=333333333333.3333 Nmm2.
        # u=.0135, theta=.0017334, e*theta=.1854738, opening=.1989738.
        result = self.solve_spine()
        self.assertAlmostEqual(result["axial_extension_mm"], 0.0135, places=9)
        self.assertAlmostEqual(result["end_rotation_rad"], 0.0017334, places=10)
        self.assertAlmostEqual(result["bending_force_point_opening_mm"], 0.1854738, places=8)
        self.assertAlmostEqual(result["force_point_axial_opening_mm"], 0.1989738, places=8)
        self.assertAlmostEqual(result["end_transverse_deflection_mm"], 0.468018, places=8)
        self.assertAlmostEqual(result["chord_bow_mm"], 0.1170045, places=8)
        self.assertAlmostEqual(result["max_normal_stress_MPa"], 37.1, places=5)
        self.assertAlmostEqual(result["min_normal_stress_MPa"], -27.1, places=5)
        self.assertAlmostEqual(result["strain_energy_N_mm"], 994.869, places=5)

    def test_13kn_design_screen_matches_its_own_literal_fixture(self):
        result = self.solve_spine(force=13000)
        self.assertAlmostEqual(result["force_point_axial_opening_mm"], 0.25866594, places=8)
        self.assertAlmostEqual(result["end_transverse_deflection_mm"], 0.6084234, places=8)
        self.assertAlmostEqual(result["chord_bow_mm"], 0.15210585, places=8)
        self.assertAlmostEqual(result["end_rotation_rad"], 0.00225342, places=10)
        self.assertAlmostEqual(result["max_normal_stress_MPa"], 48.23, places=5)

    def test_assembled_matrix_and_reactions_satisfy_equilibrium(self):
        result = self.solve_spine(n_elements=8)
        stiffness = np.asarray(result["global_stiffness_matrix"])
        displacement = np.asarray(result["displacement_vector"])
        loads = np.asarray(result["external_load_vector"])
        reactions = np.asarray(result["reaction_vector"])
        self.assertEqual(stiffness.shape, (27, 27))
        np.testing.assert_allclose(stiffness, stiffness.T, rtol=0, atol=1e-8)
        np.testing.assert_allclose(stiffness @ displacement - loads,
                                   reactions, rtol=0, atol=1e-5)
        np.testing.assert_allclose(displacement[:3], [0, 0, 0], rtol=0, atol=0)
        np.testing.assert_allclose(reactions[:3], [-10000, 0, -1070000],
                                   rtol=0, atol=1e-5)
        np.testing.assert_allclose(reactions[3:], 0, rtol=0, atol=1e-5)
        self.assertAlmostEqual(sum(loads[0::3]) + sum(reactions[0::3]), 0, places=5)
        self.assertAlmostEqual(sum(loads[1::3]) + sum(reactions[1::3]), 0, places=5)
        positions = np.asarray(result["node_positions_mm"])
        moment_balance = (sum(loads[2::3]) + sum(reactions[2::3])
                          + sum(positions * (loads[1::3] + reactions[1::3])))
        self.assertAlmostEqual(moment_balance, 0, places=4)

    def test_negative_eccentricity_reverses_bending_but_not_opening(self):
        result = self.solve_spine(eccentricity=-107)
        self.assertAlmostEqual(result["end_rotation_rad"], -0.0017334, places=10)
        self.assertAlmostEqual(result["end_transverse_deflection_mm"], -0.468018, places=8)
        self.assertAlmostEqual(result["force_point_axial_opening_mm"], 0.1989738, places=8)
        self.assertAlmostEqual(result["chord_bow_mm"], 0.1170045, places=8)

    def test_single_element_bow_is_found_inside_element(self):
        # F2,L12,e3,E100,A4,I18: u=.06, theta=.04, w_end=.24.
        # Quadratic deflection minus end chord has |bow|=.06 at x=6.
        result = self.api()(2, 12, 3, 100, 4, 18, n_elements=1)
        self.assertAlmostEqual(result["force_point_axial_opening_mm"], 0.18, places=12)
        self.assertAlmostEqual(result["chord_bow_mm"], 0.06, places=12)
        self.assertAlmostEqual(result["chord_bow_at_mm"], 6, places=10)

    def test_meshes_8_16_32_reproduce_polynomial_patch_solution(self):
        self.api()  # A missing solver must stop this test before subtest collection.
        openings = []
        bows = []
        for count in (8, 16, 32):
            with self.subTest(elements=count):
                result = self.solve_spine(n_elements=count)
                openings.append(result["force_point_axial_opening_mm"])
                bows.append(result["chord_bow_mm"])
                self.assertAlmostEqual(openings[-1], 0.1989738, places=7)
                self.assertAlmostEqual(bows[-1], 0.1170045, places=7)
                self.assertEqual(result["element_count"], count)
                self.assertEqual(result["dof_count"], 3 * (count + 1))
        self.assertLess(max(openings) - min(openings), 1e-7)
        self.assertLess(max(bows) - min(bows), 1e-7)

    def test_zero_load_produces_zero_displacement_and_energy(self):
        result = self.solve_spine(force=0)
        np.testing.assert_array_equal(result["displacement_vector"], 0)
        self.assertEqual(result["force_point_axial_opening_mm"], 0)
        self.assertEqual(result["strain_energy_N_mm"], 0)
        self.assertEqual(result["chord_bow_mm"], 0)

    def test_nonphysical_or_nonfinite_inputs_are_rejected(self):
        valid = dict(force_N=10000, length_mm=540, eccentricity_mm=107,
                     E_MPa=200000, area_mm2=2000, I_mm4=1666666.6666666667,
                     n_elements=8)
        invalid = [dict(E_MPa=0), dict(E_MPa=-1), dict(length_mm=0),
                   dict(length_mm=-1), dict(area_mm2=0), dict(I_mm4=0),
                   dict(force_N=float("nan")), dict(eccentricity_mm=float("inf")),
                   dict(area_mm2=float("inf")), dict(n_elements=0),
                   dict(n_elements=2.5), dict(n_elements=True),
                   dict(extreme_fibre_mm=-1)]
        solver = self.api()
        for changed in invalid:
            with self.subTest(changed=changed), self.assertRaises(ValueError):
                solver(**(valid | changed))


if __name__ == "__main__":
    unittest.main()
