"""SI/mm screening equations; no physical rating or ISO certification."""
import math

def motor_torque_Nm(force_N,lead_mm,efficiency,*,reduction=1,transmission_efficiency=1):
    if force_N<0 or lead_mm<=0 or not 0<efficiency<=1 or reduction<=0 or not 0<transmission_efficiency<=1:
        raise ValueError('Nonphysical force, lead, efficiency or ratio')
    return force_N*lead_mm/1000/(2*math.pi*efficiency*reduction*transmission_efficiency)

def select_cell_kgf(working_N,headroom,capacities_kgf):
    if working_N<=0 or headroom<1:raise ValueError('Positive load and headroom>=1 required')
    candidates=sorted(c for c in capacities_kgf if c*9.80665>=working_N*headroom)
    if not candidates:raise ValueError('No rated capacity meets headroom')
    return candidates[0]

def rail_travel_mm(length,block_length,block_centre_spacing,end_margin):
    if min(length,block_length,block_centre_spacing)<=0 or end_margin<0:
        raise ValueError('Nonphysical rail geometry')
    if block_centre_spacing<block_length:raise ValueError('Blocks overlap')
    travel=length-block_length-block_centre_spacing-2*end_margin
    if travel<=0:raise ValueError('No positive rail travel')
    return travel

def spine_screen(force_N,span_mm,eccentricity_mm,E_MPa,area_mm2,I_mm4,extreme_fibre_mm):
    if min(force_N,span_mm,E_MPa,area_mm2,I_mm4,extreme_fibre_mm)<=0:
        raise ValueError('Positive physical inputs required')
    F=force_N;L=span_mm;e=eccentricity_mm;EI=E_MPa*I_mm4
    axial=F*L/(E_MPa*area_mm2)
    bending=F*e*e*L/EI
    stress=abs(F*e)*extreme_fibre_mm/I_mm4
    return dict(axial_gap_mm=axial,bending_gap_mm=bending,gap_change_mm=axial+bending,
        bending_stress_MPa=stress,max_normal_stress_MPa=F/area_mm2+stress,
        chord_bow_mm=abs(F*e)*L*L/(8*EI),relative_end_rotation_rad=abs(F*e)*L/EI,
        interpretation='constant eccentric axial reaction pair; excludes end joints, local bearing and slip')
