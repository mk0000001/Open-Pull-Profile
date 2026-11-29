"""Offscreen view derived from the actual BRep tessellation, not invented geometry."""
from pathlib import Path
import json,numpy as np,pyvista as pv
r=Path(__file__).resolve().parents[1];m=json.loads((r/'review/cache/assembly.json').read_text(encoding='utf-8'))
points=np.asarray(m['vertices']);groups={}
for f in m['faces']:groups.setdefault(f['part_id'],[]).append(f)
p=pv.Plotter(off_screen=True,window_size=(1600,1000));p.set_background('white')
for part,fs in groups.items():
    cells=np.asarray([[3,*f['indices']] for f in fs]).ravel();poly=pv.PolyData(points,cells)
    p.add_mesh(poly,color=fs[0]['color'],show_edges=False,smooth_shading=False)
p.camera_position='iso';p.camera.up=(0,0,1);p.reset_camera();p.camera.zoom(1.15)
p.add_axes();p.add_text('Single3030 v0.5 | ISO design review | manufacturing HOLD',font_size=12,color='#222222')
p.screenshot(str(r/'review/assembly-review.png'));p.close()
print('Saved actual-geometry assembly-review.png')
