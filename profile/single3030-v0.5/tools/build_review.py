"""Derive the bundled engineering review mesh from actual OCCT tessellations."""
from pathlib import Path
import hashlib,json,sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from source.model import build_components,load_parameters
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
c=build_components(load_parameters(ROOT/'parameters.yaml'))
vertices=[];faces=[];parts=[];registry=[]
for name,s in c.items():
    vs,ts=s.tessellate(.5,.2);offset=len(vertices)
    vertices.extend([[round(float(v.X),5),round(float(v.Y),5),round(float(v.Z),5)] for v in vs])
    colour='#f1d766' if 'REFERENCE' in name else '#3c89b8' if name.startswith(('foot','limit','electronics')) else '#d69b39' if name in ('load_cell','ballscrew_nut') else '#8894a0'
    for i,t in enumerate(ts):
        ids=[offset+j for j in t];a,b,d=[vertices[j] for j in ids]
        u=[b[k]-a[k] for k in range(3)];v=[d[k]-a[k] for k in range(3)]
        n=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]]
        l=sum(q*q for q in n)**.5
        faces.append({'id':f'{name}:tri{i}','indices':ids,'part_id':name,'color':colour,
            'world_point':[round((a[k]+b[k]+d[k])/3,5) for k in range(3)],'normal':[round(q/l,6) for q in n] if l else [0,0,1]})
    parts.append({'id':name,'label':name,'visible':True,'role':'reference' if 'REFERENCE' in name else 'assembly_component'})
    b=s.bounding_box();registry.append({'id':name,'valid':bool(s.is_valid),'solids':len(s.solids()),
        'volume_mm3':s.volume,'bbox_min_mm':list(b.min),'bbox_max_mm':list(b.max)})
prov={'source_path':'source/model.py','source_sha256':sha(ROOT/'source/model.py'),
      'source_hash':sha(ROOT/'source/model.py'),'parameters_hash':sha(ROOT/'parameters.yaml'),'spec_hash':sha(ROOT/'spec/current.yaml'),
      'generated_by':'tools/build_review.py','method':'OCCT tessellate of actual assembly components'}
mesh={'vertices':vertices,'faces':faces,'provenance':prov,'source':'source/model.py','parameters':load_parameters(ROOT/'parameters.yaml')}
(ROOT/'review/cache').mkdir(exist_ok=True)
(ROOT/'review/cache/assembly.json').write_text(json.dumps(mesh,separators=(',',':')),encoding='utf-8')
m=json.loads((ROOT/'review/manifest.json').read_text(encoding='utf-8'))
m['preview']={'mesh_json':'cache/assembly.json','mesh_closed':True};m['parts']=parts
(ROOT/'review/manifest.json').write_text(json.dumps(m,indent=2)+'\n',encoding='utf-8')
prov['manifest_hash']=sha(ROOT/'review/manifest.json')
(ROOT/'review/cache/assembly.json').write_text(json.dumps(mesh,separators=(',',':')),encoding='utf-8')
(ROOT/'validation/feature_registry.json').write_text(json.dumps({'parts':registry,'provenance':prov},indent=2),encoding='utf-8')
print(json.dumps({'parts':len(parts),'vertices':len(vertices),'triangles':len(faces),'invalid':[r['id'] for r in registry if not r['valid']]}))
