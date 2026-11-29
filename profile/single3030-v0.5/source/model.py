"""Single-base tensile CAD. Supplier shapes are drawing-derived envelopes.

Steel spine and machined end adapters carry test force. The unknown owned3030
gets no structural credit. Internal supplier geometry and unresolved interfaces
are not manufacturing masters; see inputs/components-dimensions.json.
"""
from pathlib import Path
import math
import json
import yaml
from build123d import Align,Axis,Box,Cylinder,Compound,Face,Part,Color,Polygon,extrude,import_brep,export_step

ROOT=Path(__file__).resolve().parents[1]
ANGLES=(45,90,135,225,270,315)

def load_parameters(path):
    d=yaml.safe_load(Path(path).read_text(encoding='utf-8'))
    return {k:v['value'] for k,v in d['parameters'].items()}

def box(l,w,h,x,y,z):
    return Box(l,w,h,align=(Align.MIN,Align.MIN,Align.MIN)).translate((x,y,z))

def cylinder(r,length,x,y,z,axis='x'):
    s=Cylinder(r,length,align=(Align.CENTER,Align.CENTER,Align.MIN))
    if axis=='x':s=s.rotate(Axis.Y,90)
    elif axis=='y':s=s.rotate(Axis.X,-90)
    return s.translate((x,y,z))

def cross_holes(shape,xs,zs):
    for x in xs:
        for z in zs:shape=shape-cylinder(5.5,120,x,-60,z,'y')
    return shape

def flange_holes(shape,radius,hole_r,x,length,z):
    for a in ANGLES:
        shape=shape-cylinder(hole_r,length,x,radius*math.cos(math.radians(a)),z+radius*math.sin(math.radians(a)))
    return shape

def build_components(params,travel_mm=0):
    if not 0<=travel_mm<=params['travel_mm']:raise ValueError('Travel outside evaluated envelope')
    t=travel_mm;z=params['force_axis_z_mm'];c={}
    face=import_brep(str(ROOT/'inputs/catalog_3030_face_reference_ONLY.brep'))
    if not isinstance(face,Face):face=face.faces()[0]
    base=extrude(face.rotate(Axis.Y,90),amount=params['base_length_mm'],dir=(1,0,0))
    b=base.bounding_box();c['base3030']=base.translate((-b.min.X,-(b.min.Y+b.max.Y)/2,-(b.min.Z+b.max.Z)/2))
    spine=cross_holes(box(params['spine_length_mm'],20,100,20,-10,15),[50,110,590,650],[35,95])
    for x in range(390,600,25):spine=spine-cylinder(1.25,8,x,0,107,'z')
    c['reaction_spine']=spine
    # One-piece U saddles: side holes, axial holes, open bottom machining.
    left=box(140,32,122,0,-47,15)+box(140,32,122,0,15,15)+box(20,120,80,0,-60,117)
    c['left_reaction_adapter']=cross_holes(left,[50,110],[35,95])-cylinder(9.1,22,-1,0,z)
    right=box(148,32,95,550,-47,15)+box(148,32,95,550,15,15)+box(40,120,125,658,-60,110)
    right=cross_holes(right,[590,650],[35,95])-cylinder(35.01,42,657,0,z)
    right=right-box(42,20.3,5.3,657,-10.15,109.9)
    for y in (-10.15,10.15):right=right-cylinder(3.2,42,657,y,115.15)
    c['right_reaction_adapter']=flange_holes(right,44,4.5,657,42,z)
    for side,y in [('L',-15),('R',10)]:
        for i,(x,zz) in enumerate((x,zz) for x in [50,110,590,650] for zz in [35,95]):
            c[f'clamp_spacer_{side}{i}']=cylinder(11,5,x,y,zz,'y')-cylinder(5.5,5,x,y,zz,'y')
    # CAS2t exterior only.18mm proposed stud engagement is NOT OEM-confirmed.
    cell=box(108,77,25.4,20,-38.5,z-12.7)+box(48,77,33,50,-38.5,z-16.5)
    for x in (19,108):cell=cell-cylinder(8.5,21,x,0,z)
    c['load_cell']=cell;c['cell_anchor_stud']=cylinder(9,48,-10,0,z)
    c['cell_grip_stud']=cylinder(9,40,110,0,z)
    rail=box(params['rail_length_mm'],12,8,380,-6,115)
    for x in range(390,600,25):
        rail=rail-cylinder(1.75,9,x,0,114.5,'z')-cylinder(3,4.5,x,0,118.5,'z')
    c['rail']=rail
    for i,x in enumerate((413+t,483+t),1):
        block=box(45.4,27,10,x-22.7,-13.5,118)-box(45.6,12.2,5.1,x-22.8,-6.1,117.9)
        for dx in (-10,10):
            for y in (-10,10):block=block-cylinder(1.25,3.6,x+dx,y,124.5,'z')
        c[f'block{i}']=block
    deck=box(135,80,8,385+t,-40,128)
    for x in (403+t,423+t,473+t,493+t):
        for y in (-10,10):deck=deck-cylinder(1.7,9,x,y,127.5,'z')
    c['carriage_deck']=deck
    for i,x in enumerate((400+t,450+t),1):c[f'sleeve_pedestal{i}']=box(20,44,16,x,-22,136)
    # Closed front remains left of free screw tip throughout80mm pull.
    sleeve=box(106,56,40,374+t,-28,z-20)-box(99,28,28,382+t,-14,z-14)
    for x in (395+t,425+t,455+t):
        for y in (-21,21):sleeve=sleeve-cylinder(2.2,42,x,y,z-21,'z')
    c['pull_sleeve_lower']=sleeve&box(108,58,20,373+t,-29,z-20)
    c['pull_sleeve_upper']=sleeve&box(108,58,20,373+t,-29,z)
    adapter=box(12,74,72,480+t,-37,z-36)-cylinder(14,14,479+t,0,z)
    c['sleeve_nut_adapter']=flange_holes(adapter,25.5,3.3,479+t,14,z)
    nf=cylinder(31,10,492+t,0,z)&box(12,48,64,491+t,-24,z-32)
    nut=nf+cylinder(20,41,502+t,0,z)-cylinder(12.7,53,491+t,0,z)
    c['ballscrew_nut']=flange_holes(nut,25.5,3.3,491+t,12,z)
    c['lead_screw']=cylinder(12.5,153,477,0,z)+cylinder(8.5,81,630,0,z)+cylinder(7.5,20,711,0,z)
    # SYK front at630,rear at690; local flange32..47 maps to643..658.
    bearing=cylinder(35,32,658,0,z)+cylinder(36,13,630,0,z)
    bearing=bearing+(cylinder(53,15,643,0,z)&box(17,80,108,642,-40,z-54))
    bearing=flange_holes(bearing-cylinder(8.6,62,629,0,z),44,4.5,642,17,z)
    c['fixed_bearing_WBK17DF']=flange_holes(bearing,44,7,643,8.5,z)
    c['shaft_locknut']=cylinder(18,18,692,0,z)-cylinder(8.2,20,691,0,z)
    # Coupler insertion,pilots and gearbox mounting holes require exact OEM data.
    c['coupler_envelope']=cylinder(20,66,711,0,z)-cylinder(7.6,68,710,0,z)
    c['gear_output_shaft']=cylinder(7,34,751,0,z)
    c['gearbox_envelope']=box(55.5,57,57,785,-28.5,z-28.5)
    c['motor_gear_adapter_blank']=box(9,70,70,840.5,-35,z-35)-cylinder(19.1,11,839.5,0,z)
    c['motor_envelope']=box(113,57.3,57.3,849.5,-28.65,z-28.65)
    c['motor_encoder_envelope']=box(23,57.3,57.3,962.5,-28.65,z-28.65)
    c['motor_bed_blank']=box(302,100,12,698,-50,z-47)
    for tag,x,back in [('fixed',151,131),('moving',310+t,354+t)]:
        lower=box(44,80,18,x,-40,z-20)+box(20,80,40,back,-40,z-20)
        lower=lower-cylinder(9.1,22,back-1,0,z)
        upper=box(44,80,18,x,-40,z+2)
        for xx in (x+13,x+31):
            for y in (-26,26):
                lower=lower-cylinder(3.3,20,xx,y,z-21,'z')
                upper=upper-cylinder(3.3,20,xx,y,z+1,'z')
        c[f'{tag}_grip_lower']=lower;c[f'{tag}_grip_upper']=upper
    if t==0:
        # Layout reference only: shoulder radii/tolerances are NOT a current ISO master.
        pts=[(167.5,-10),(187.5,-10),(212.5,-5),(292.5,-5),(317.5,-10),(337.5,-10),
             (337.5,10),(317.5,10),(292.5,5),(212.5,5),(187.5,10),(167.5,10)]
        c['specimen_layout_REFERENCE']=extrude(Polygon(*pts,align=None),amount=4).translate((0,0,z-2))
        for tag,x in [('left',215),('right',290)]:
            c[f'gauge75_{tag}_REFERENCE']=box(.15,10,.05,x-.075,-5,z+2)
    # Printed components: gravity support/cover only,no primary test force.
    for name,x in [('foot1',50),('foot2',570)]:
        foot=box(60,160,12,x,-80,-27)
        for y in (-23.3,15.3):foot=foot+box(60,8,30,x,y,-15)
        for y in (-55,55):foot=foot-cylinder(2.75,14,x+30,y,-28,'z')
        c[name]=foot
    for name,x in [('limit1',375),('limit2',602)]:
        y=20 if name=='limit1' else 60
        c[name]=box(25,20,6,x,y,105)+box(4,20,25,x,y,111)
    case=box(160,110,50,100,80,-15)-box(155.2,105.2,49,102.4,82.4,-12.6)
    c['electronics_case']=case-box(25,6,25,165,78,10)
    c['electronics_lid']=box(160,110,3,100,80,35)
    for name,s in c.items():
        s.label=name;s.color=Color('#d69b39' if name in ('load_cell','ballscrew_nut') else '#8894a0')
        if name.startswith(('foot','limit','electronics')):s.color=Color('#3c89b8')
        if 'REFERENCE' in name:s.color=Color('#f1d766')
    return c

def build_model(params):
    return Compound(children=list(build_components(params).values()),label='Single3030_ISO_design_candidate')

def write_step(model,path):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True);export_step(model,str(path))
    parts=path.parent/'parts';parts.mkdir(exist_ok=True)
    for child in model.children:
        # XDE needs a detached root for a per-part export; a parented child is not one.
        detached=Part(child.wrapped,label=child.label);detached.color=child.color
        export_step(detached,str(parts/(child.label+'.step')))

if __name__=='__main__':
    c=build_components(load_parameters(ROOT/'parameters.yaml'))
    print(json.dumps({'parts':len(c),'invalid':[n for n,s in c.items() if not s.is_valid],
        'physical_rating_established':False,'ISO_conformance_established':False}))
