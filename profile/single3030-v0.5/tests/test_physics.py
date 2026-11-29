"""Independent fixtures catch unit, sharing, selection and stroke errors."""
import importlib
import math
import sys
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))

class PhysicsTests(unittest.TestCase):
    def api(self):
        try:return importlib.import_module('source.physics')
        except ModuleNotFoundError:self.fail('Required physics behaviours have not been implemented')

    def test_torque_converts_mm_to_m(self):
        self.assertAlmostEqual(self.api().motor_torque_Nm(10000,5,.9),8.8419412829,places=8)

    def test_reduction_accounts_for_efficiency(self):
        self.assertAlmostEqual(self.api().motor_torque_Nm(10000,5,.9,reduction=5,transmission_efficiency=.9),1.9648758406,places=8)

    def test_cell_headroom_rejects_one_tonne(self):
        p=self.api()
        self.assertEqual(p.select_cell_kgf(10000,1.3,[200,500,1000,2000,3000]),2000)
        with self.assertRaises(ValueError):p.select_cell_kgf(10000,1.3,[200,500,1000])

    def test_short_rail_travel_counts_whole_carriage(self):
        p=self.api()
        self.assertAlmostEqual(p.rail_travel_mm(200,45.4,70,10),64.6,places=8)
        with self.assertRaises(ValueError):p.rail_travel_mm(100,45.4,70,10)

    def test_axial_only_spine_does_not_invent_bending(self):
        r=self.api().spine_screen(10000,300,0,200000,1400,571666.6666667,35)
        self.assertAlmostEqual(r['gap_change_mm'],.0107142857143,places=10)
        self.assertEqual(r['bending_stress_MPa'],0)

    def test_eccentric_spine_compliance_is_included(self):
        r=self.api().spine_screen(10000,300,70,200000,1400,571666.6666667,35)
        self.assertAlmostEqual(r['gap_change_mm'],.139285714286,places=8)
        self.assertAlmostEqual(r['max_normal_stress_MPa'],50,places=7)

    def test_nonphysical_efficiency_is_rejected(self):
        for lead,eta in [(0,.9),(5,0),(5,1.1)]:
            with self.assertRaises(ValueError):self.api().motor_torque_Nm(10000,lead,eta)

if __name__=='__main__':unittest.main()
