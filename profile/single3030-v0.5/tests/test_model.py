"""Geometry tests catch missing holes, second profiles and screw intrusion."""
import importlib
import sys
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))

class ModelTests(unittest.TestCase):
    def api(self):
        try:m=importlib.import_module('source.model')
        except ImportError:self.fail('CAD source is not implemented')
        self.assertTrue(callable(getattr(m,'build_components',None)),'Required assembly behaviour is missing')
        return m

    def components(self,travel=0):
        m=self.api();p=m.load_parameters(ROOT/'parameters.yaml');return m.build_components(p,travel_mm=travel)

    def test_one_base_profile_and_independent_reaction_spine(self):
        c=self.components();self.assertIn('base3030',c);self.assertNotIn('base2020',c)
        b=c['base3030'].bounding_box().size;s=c['reaction_spine'].bounding_box().size
        # OCCT bbox carries ~1e-7mm modelling tolerance; check to0.00001mm.
        self.assertAlmostEqual(b.X,700,delta=1e-5);self.assertAlmostEqual(s.X,650,delta=1e-5)
        self.assertAlmostEqual(s.Y,20,delta=1e-5);self.assertAlmostEqual(s.Z,100,delta=1e-5)

    def test_primary_spine_has_real_transverse_bolt_holes(self):
        s=self.components()['reaction_spine']
        self.assertFalse(s.is_inside((50,0,35)))
        self.assertFalse(s.is_inside((110,0,95)))
        self.assertTrue(s.is_inside((80,0,65)))

    def test_sensor_and_screw_axes_coincide(self):
        c=self.components()
        for name in ['load_cell','lead_screw','moving_grip_lower']:
            b=c[name].bounding_box()
            self.assertAlmostEqual((b.min.Y+b.max.Y)/2,0,places=6)
        for name in ['load_cell','lead_screw']:
            b=c[name].bounding_box();self.assertAlmostEqual((b.min.Z+b.max.Z)/2,172,places=6)

    def test_moving_parts_clear_screw_at_both_ends(self):
        for travel in (0,80):
            c=self.components(travel)
            for name in ['pull_sleeve_lower','pull_sleeve_upper','moving_grip_lower','moving_grip_upper']:
                common=c[name]&c['lead_screw']
                self.assertLess(common.volume if common else 0,1e-5,(travel,name))

    def test_carriage_stays_on_selected_short_rail(self):
        for t in (0,80):
            c=self.components(t);rail=c['rail'].bounding_box()
            for n in ['block1','block2']:
                b=c[n].bounding_box()
                self.assertGreaterEqual(b.min.X,rail.min.X+9.9)
                self.assertLessEqual(b.max.X,rail.max.X-9.9)

    def test_full_size_specimen_layout_reference_is_not_a_reduced_coupon(self):
        c=self.components();self.assertIn('specimen_layout_REFERENCE',c)
        s=c['specimen_layout_REFERENCE'];b=s.bounding_box()
        self.assertAlmostEqual(b.size.X,170,delta=1e-5)
        self.assertAlmostEqual(b.size.Y,20,delta=1e-5)
        self.assertAlmostEqual(b.size.Z,4,delta=1e-5)
        self.assertTrue(s.is_inside((252.5,4.9,172)))
        self.assertFalse(s.is_inside((252.5,5.1,172)))
        # 75mm nominal gauge marks and 80mm parallel region are layout aids.
        self.assertIn('gauge75_left_REFERENCE',c);self.assertIn('gauge75_right_REFERENCE',c)

    def test_known_generated_parts_do_not_occupy_same_material(self):
        for t in (0,80):
            c=self.components(t)
            for a,b in [('right_reaction_adapter','motor_bed_blank'),('right_reaction_adapter','limit2'),
                        ('carriage_deck','sleeve_nut_adapter')]:
                v=c[a]&c[b];self.assertLess(v.volume if v else 0,1e-4,(t,a,b))

    def test_screw_front_clearance_meets_fifteen_mm_target(self):
        c=self.components(80)
        # Front inside wall is at382+travel; evaluated free screw end must clear it.
        self.assertGreaterEqual(c['lead_screw'].bounding_box().min.X-(382+80),15-1e-5)

if __name__=='__main__':unittest.main()
