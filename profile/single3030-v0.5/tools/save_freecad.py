"""Run with FreeCAD Python; save named native parts plus their provenance."""
import FreeCAD as App,Part,json,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
doc=App.newDocument('Single3030_v05_ISO_Review')
cfg=doc.addObject('Spreadsheet::Sheet','DesignParameters');cfg.Label='설계 치수 및 검증 상태'
for row,(a,b) in enumerate([('Item','Value'),('Base profile mm','700'),('New rail mm','220'),('Working travel mm','80'),
('Force axis Z mm','172'),('Design target N','10000'),('Cell candidate','CAS SBA 2t'),('Capacity established','FALSE'),
('ISO conformance established','FALSE'),('Manufacturing release','HOLD - see RELEASE_GATES.md')],1):
    cfg.set(f'A{row}',a);cfg.set(f'B{row}',b)
cfg.setColumnWidth('A',230);cfg.setColumnWidth('B',330)
registry=json.loads((ROOT/'validation/feature_registry.json').read_text(encoding='utf-8'))
for r in registry['parts']:
    name=r['id'];obj=doc.addObject('PartDesign::Feature',name);obj.Label=name
    obj.Shape=Part.read(str(ROOT/'outputs/step/parts'/f'{name}.step'))
    obj.addProperty('App::PropertyString','DesignStatus','Provenance');obj.DesignStatus='LAYOUT / SCREENING - manufacturing release HOLD'
    obj.addProperty('App::PropertyString','AuthoringSource','Provenance');obj.AuthoringSource='source/model.py and parameters.yaml'
    obj.addProperty('App::PropertyString','SourceSHA256','Provenance');obj.SourceSHA256=registry['provenance']['source_sha256']
    if App.GuiUp:
        obj.ViewObject.ShapeColor=(.24,.54,.72) if name.startswith(('foot','limit','electronics')) else (.84,.61,.22) if name=='load_cell' else (.70,.74,.79)
        if 'REFERENCE' in name:obj.ViewObject.ShapeColor=(.95,.84,.34)
doc.recompute();target=ROOT/'outputs/Single3030_v0.5.0_ISO_review.FCStd';doc.saveAs(str(target))
assert all(o.Shape.isValid() for o in doc.Objects if hasattr(o,'Shape'))
print(json.dumps({'saved':str(target),'parts':len(registry['parts']),'valid':True,'fully_parametric_native_feature_history':False}),flush=True)
if App.GuiUp:
    import FreeCADGui as Gui
    Gui.activeDocument().activeView().viewAxonometric();Gui.updateGui()
    Gui.activeDocument().activeView().fitAll();Gui.updateGui()
    Gui.activeDocument().activeView().saveImage(str(ROOT/'review/isometric.png'),1600,1000,'White')
    doc.save()
