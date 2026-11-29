"""Actual swept-position BRep intersection audit; no automatic acceptance of clashes."""
from pathlib import Path
import hashlib,json,sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from source.model import build_components,load_parameters
params=load_parameters(ROOT/'parameters.yaml');records=[]
for travel in (0,20,40,60,80):
    c=build_components(params,travel);items=list(c.items());clashes=[]
    for i,(na,a) in enumerate(items):
        ba=a.bounding_box()
        for nb,b in items[i+1:]:
            bb=b.bounding_box()
            if any(min(tuple(ba.max)[k],tuple(bb.max)[k])-max(tuple(ba.min)[k],tuple(bb.min)[k])<1e-5 for k in range(3)):continue
            common=a&b;volume=common.volume if common else 0
            if volume>1e-3:clashes.append({'parts':[na,nb],'intersection_mm3':volume})
    records.append({'travel_mm':travel,'parts':len(c),'intersections':clashes})
    print(json.dumps({'travel_mm':travel,'intersections':len(clashes)}),flush=True)
report={'method':'exact BRep boolean intersections at discrete positions; not a continuous collision proof',
        'source_sha256':hashlib.sha256((ROOT/'source/model.py').read_bytes()).hexdigest(),
        'positions':records,'assembly_ready':False}
(ROOT/'validation/INTERSECTIONS.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
