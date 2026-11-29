"""Artifact pairing and honest unknown costs; stdlib-only CI contract."""
import hashlib,json,unittest,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];P=ROOT/'profile/single3030-v0.5'
class ReviewContract(unittest.TestCase):
    def test_version_and_evidence_are_paired_without_capacity_claim(self):
        d=json.loads((P/'validation/VALIDATION.json').read_text(encoding='utf-8'))
        self.assertEqual((ROOT/'VERSION').read_text().strip(),d['version'])
        self.assertEqual(d['version'],'0.5.0-single3030-iso-review')
        for k in ('assembly_ready','load_rating_validated','ISO_conformance_established','physical_test_performed'):
            self.assertIs(d[k],False,k)
    def test_saved_native_and_exchange_pair_with_hashed_evidence(self):
        d=json.loads((P/'validation/VALIDATION.json').read_text(encoding='utf-8'))
        for a in d['artifacts']:
            p=P/a['path'];self.assertTrue(p.is_file())
            self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(),a['sha256'],a['path'])
        with zipfile.ZipFile(P/'outputs/Single3030_v0.5.0_ISO_review.FCStd') as z:
            self.assertIsNone(z.testzip());self.assertIn('Document.xml',z.namelist())
        self.assertTrue((P/'outputs/step/single3030-iso-tensile-tester.step').read_bytes().startswith(b'ISO-10303-21;'))
    def test_unknown_mandatory_costs_cannot_support_closed_total(self):
        d=json.loads((P/'BOM_PURCHASE.json').read_text(encoding='utf-8'))
        rows=d['items'];self.assertEqual(len(rows),len({r['id'] for r in rows}))
        self.assertTrue(any(r['mandatory'] and r['unit_price'] is None for r in rows))
        # Required unknowns remain explicit in the machine-readable purchase file.
        self.assertIn('UNKNOWN',json.dumps(d))
if __name__=='__main__':unittest.main()
