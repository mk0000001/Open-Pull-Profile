"""Record fresh software results and saved artifact pairing without a physical claim."""
from pathlib import Path
import datetime,hashlib,json,subprocess,sys
ROOT=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
run=subprocess.run([sys.executable,'-m','unittest','discover','-s','tests'],cwd=ROOT,text=True,capture_output=True)
print(run.stdout+run.stderr,flush=True)
if run.returncode:raise SystemExit(run.returncode)
registry=json.loads((ROOT/'validation/feature_registry.json').read_text(encoding='utf-8'))
roundtrip=json.loads((ROOT/'validation/ROUNDTRIP.json').read_text(encoding='utf-8'))
native=ROOT/'outputs/Single3030_v0.5.0_ISO_review.FCStd'
assert sha(native)==roundtrip['native_sha256'],'Reopen current native before recording validation'
assert not roundtrip['invalid'] and roundtrip['parts']==len(registry['parts'])==56
assert roundtrip['relative_volume_difference']<1e-8
dfam=[]
for name in ['foot1','foot2','limit1','limit2','electronics_case','electronics_lid']:
    path=ROOT/f'validation/dfam/{name}.json';d=json.loads(path.read_text(encoding='utf-8'))
    assert d['summary']['actionable']==0
    dfam.append({'part':name,'actionable':0,'evidence':path.relative_to(ROOT).as_posix(),
                 'modifier_executed':False,'reason':'Zero actionable overhangs; stop per requested skill'})
artifacts=[ROOT/'source/model.py',ROOT/'parameters.yaml',ROOT/'spec/current.yaml',native,
    ROOT/'outputs/step/single3030-iso-tensile-tester.step',ROOT/'review/assembly-review.png',
    ROOT/'validation/BEAM_FEM.json',ROOT/'validation/fea/grip_study/SUMMARY.json']
doc={'version':'0.5.0-single3030-iso-review','recorded_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'status':'LAYOUT_AND_NUMERICAL_REVIEW_MANUFACTURING_HOLD','assembly_ready':False,
    'load_rating_validated':False,'ISO_conformance_established':False,'physical_test_performed':False,
    'test_run':{'command':'python -m unittest discover -s tests','exit_code':run.returncode,'output':run.stdout+run.stderr},
    'parts':len(registry['parts']),'invalid_shapes':[r['id'] for r in registry['parts'] if not r['valid']],
    'travel_positions_mm':[0,20,40,60,80],'dfam':dfam,
    'beam_FE_scope':'Ideal prismatic reaction spine; no joint compliance or hole effects',
    'grip_3d_FE_status':'INCONCLUSIVE: 8-to-4mm convergence criteria not met; attachment and preload assumptions unresolved',
    'strict_skill_audit_status':'FAIL: parameter-name heuristic misclassifies reaction_spine mesh face count4328 as spine length650; see CONSISTENCY_NOTE.md',
    'artifacts':[{'path':p.relative_to(ROOT).as_posix(),'sha256':sha(p),'bytes':p.stat().st_size} for p in artifacts]}
(ROOT/'validation/VALIDATION.json').write_text(json.dumps(doc,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
print(json.dumps({'recorded':'validation/VALIDATION.json','parts':56,'test_exit':run.returncode,'assembly_ready':False}))
