"""Conditional lower-grip body screen; see IDEALIZATION.md before using results."""
import json
from pathlib import Path
import numpy as np


def hand_anchor(force_N):
    A, I, e, E, L = 1440.0, 38880.0, 9.0, 200000.0, 43.0
    N, M = force_N / 2, force_N / 2 * e
    return dict(section_force_N=N, section_moment_Nmm=M, A_mm2=A, I_mm4=I,
                sigma_mean_MPa=N/A, sigma_top_MPa=N/A+M*9/I,
                sigma_bottom_MPa=N/A-M*9/I,
                isolated_jaw_mean_u_mm=force_N*L/(3*E)*(1/A+e*e/I))


def equilibrium_metrics(force, reaction, moment, reaction_moment):
    force, reaction, moment, reaction_moment = map(np.asarray,
                                                  (force, reaction, moment, reaction_moment))
    return dict(force_error_pct=float(100*np.linalg.norm(force+reaction)/np.linalg.norm(force)),
                moment_error_pct=float(100*np.linalg.norm(moment+reaction_moment)/np.linalg.norm(moment)))


def convergence(coarse, fine):
    du = 100*abs(coarse["max_disp_mm"]-fine["max_disp_mm"])/fine["max_disp_mm"]
    ds = 100*abs(coarse["p99_vm_MPa"]-fine["p99_vm_MPa"])/fine["p99_vm_MPa"]
    return dict(displacement_change_pct=du, p99_vm_change_pct=ds,
                meets_quick_fea_thresholds=bool(du < 2 and ds < 5))


def _mesh(step, size, out):
    import gmsh
    gmsh.initialize()
    try:
        gmsh.option.setNumber("General.Terminal", 0)
        gmsh.model.occ.importShapes(str(step))
        volumes = gmsh.model.occ.getEntities(3)
        patch = gmsh.model.occ.addRectangle(151, -5, 170, 44, 10)
        half = gmsh.model.occ.addRectangle(130, -41, 172, 24, 82)
        pts = [gmsh.model.occ.addPoint(173.5, y, z) for y, z in
               ((-41, 151), (41, 151), (41, 193), (-41, 193))]
        lines = [gmsh.model.occ.addLine(pts[i], pts[(i+1) % 4]) for i in range(4)]
        cut = gmsh.model.occ.addPlaneSurface([gmsh.model.occ.addCurveLoop(lines)])
        gmsh.model.occ.fragment(volumes, [(2, patch), (2, half), (2, cut)])
        gmsh.model.occ.synchronize()
        volume = sum(gmsh.model.occ.getMass(3, v) for _, v in gmsh.model.getEntities(3))
        bore = []
        for _, tag in gmsh.model.getEntities(2):
            bb = gmsh.model.getBoundingBox(2, tag)
            if (gmsh.model.getType(2, tag) == "Cylinder" and
                    bb[0] > 130.99 and bb[3] < 152.01 and
                    bb[1] > -9.11 and bb[4] < 9.11 and
                    bb[2] > 162.89 and bb[5] < 181.11):
                bore.append(tag)
        if not bore:
            raise RuntimeError("No M18 cylindrical surface identified")
        gmsh.option.setNumber("Mesh.MeshSizeMax", size)
        gmsh.option.setNumber("Mesh.MeshSizeMin", size / 3)
        gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 12)
        gmsh.option.setNumber("Mesh.MeshSizeFromPoints", 0)
        gmsh.model.mesh.generate(3)
        gmsh.write(str(out / "mesh.msh"))
        tags, coords, _ = gmsh.model.mesh.getNodes()
        p = coords.reshape(-1, 3).T
        lookup = {int(tag): i for i, tag in enumerate(tags)}
        tet = []
        for kind, _, nodes in zip(*gmsh.model.mesh.getElements(3)):
            if kind == 4:
                tet.append(np.array([lookup[int(n)] for n in nodes]).reshape(-1, 4).T)
        t = np.hstack(tet)
        bore_tri = []
        for tag in bore:
            for kind, _, nodes in zip(*gmsh.model.mesh.getElements(2, tag)):
                if kind == 2:
                    bore_tri.append(np.array([lookup[int(n)] for n in nodes]).reshape(-1, 3))
        used = np.unique(t)
        remap = np.full(p.shape[1], -1, dtype=int)
        remap[used] = np.arange(used.size)
        return p[:, used], remap[t], remap[np.vstack(bore_tri)], volume
    finally:
        gmsh.finalize()


def _stress(gradient, lam, mu):
    strain = .5 * (gradient + gradient.transpose(1, 0, 2, 3))
    stress = 2 * mu * strain
    trace = strain[0, 0] + strain[1, 1] + strain[2, 2]
    for i in range(3):
        stress[i, i] += lam * trace
    return stress


def _resultant(vector, basis, components):
    forces = np.zeros((3, components[0].size))
    for i, indices in enumerate(components):
        forces[i] = vector[indices]
    xyz = basis.doflocs[:, components[0]]
    return forces.sum(axis=1), np.cross(xyz.T, forces.T).sum(axis=0)


def _plot(p, t, displacement, vm, out, p99):
    import pyvista as pv
    grid = pv.UnstructuredGrid(np.column_stack((np.full(t.shape[1], 4), t.T)).ravel(),
                              np.full(t.shape[1], pv.CellType.TETRA), p.T)
    grid.cell_data["von Mises MPa"] = vm
    grid.point_data["displacement mm"] = np.linalg.norm(displacement, axis=0)
    plot = pv.Plotter(shape=(1, 2), off_screen=True, window_size=(1600, 760))
    for panel, field, preference in ((0, "von Mises MPa", "cell"),
                                     (1, "displacement mm", "point")):
        plot.subplot(0, panel)
        plot.add_mesh(grid.extract_surface(), scalars=field, preference=preference,
                      cmap="turbo", show_edges=True, edge_color="#555555",
                      scalar_bar_args={"title": field})
        plot.add_text("10 kN +X | half-bore equivalent attachment\nUndeformed geometry; contact/preload NOT solved",
                      font_size=10)
        plot.camera_position = [(285, -170, 290), (162, 0, 169), (0, 0, 1)]
        plot.show_axes()
    plot.screenshot(str(out / "contours.png"))
    plot.close()
    grid.save(str(out / "fields.vtu"))


def run_case(step, size, out):
    from skfem import (Basis, ElementTetP2, ElementVector, FacetBasis, Functional,
                      InteriorFacetBasis, LinearForm, MeshTet, asm, condense, solve)
    from skfem.models.elasticity import lame_parameters, linear_elasticity
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    print(f"Meshing {size:g} mm", flush=True)
    p, t, bore_tri, cad_volume = _mesh(step, size, out)
    mesh = MeshTet(p, t)
    element = ElementVector(ElementTetP2())
    basis = Basis(mesh, element, intorder=4)
    facet_lookup = {tuple(sorted(mesh.facets[:, i])): i for i in range(mesh.facets.shape[1])}
    bore_facets = np.array([facet_lookup[tuple(sorted(tri))] for tri in bore_tri
                            if tuple(sorted(tri)) in facet_lookup], dtype=int)
    centers = mesh.p[:, mesh.facets[:, bore_facets]].mean(axis=1)
    fixed_facets = bore_facets[centers[2] < 172 - 1e-7]
    fixed = basis.get_dofs(facets=fixed_facets).all()
    load_facets = mesh.facets_satisfying(
        lambda x: (np.abs(x[2]-170) < 1e-6) & (x[0] > 151-1e-6) &
                  (x[0] < 195+1e-6) & (np.abs(x[1]) < 5+1e-6), boundaries_only=True)
    fb = FacetBasis(mesh, element, facets=load_facets, intorder=4)
    load_area = float(asm(Functional(lambda w: 1+0*w.x[0]), fb))
    fixed_area = float(asm(Functional(lambda w: 1+0*w.x[0]),
                           FacetBasis(mesh, element, facets=fixed_facets)))
    if not fixed.size or not load_facets.size or not 420 < load_area < 440:
        raise RuntimeError(f"Invalid BC selection: fixed={fixed.size}, load area={load_area}")
    lam, mu = lame_parameters(200000, .3)
    print(f"Assembling P2 elasticity: {t.shape[1]} tetrahedra, {basis.N} dofs", flush=True)
    stiffness = asm(linear_elasticity(lam, mu), basis)

    @LinearForm
    def traction(v, w):
        return (10000/load_area)*v[0]

    force = asm(traction, fb)
    print("Solving sparse system", flush=True)
    displacement = solve(*condense(stiffness, force, D=fixed))
    residual = stiffness @ displacement - force
    reaction = np.zeros_like(residual)
    reaction[fixed] = residual[fixed]
    components = [np.concatenate((basis.nodal_dofs[i], basis.edge_dofs[i])) for i in range(3)]
    applied_force, applied_moment = _resultant(force, basis, components)
    reaction_force, reaction_moment = _resultant(reaction, basis, components)
    eq = equilibrium_metrics(applied_force, reaction_force, applied_moment, reaction_moment)
    all_u = np.vstack([displacement[indices] for indices in components])
    umag = np.linalg.norm(all_u, axis=0)
    stress = _stress(basis.interpolate(displacement).grad, lam, mu)
    vm = np.sqrt(.5*((stress[0, 0]-stress[1, 1])**2 +
                     (stress[1, 1]-stress[2, 2])**2 +
                     (stress[2, 2]-stress[0, 0])**2) +
                 3*(stress[0, 1]**2+stress[1, 2]**2+stress[0, 2]**2))
    vm_el = vm.max(axis=1)
    cut_facets = mesh.facets_satisfying(lambda x: np.abs(x[0]-173.5) < 1e-6,
                                       boundaries_only=False)
    cut_facets = cut_facets[mesh.f2t[1, cut_facets] >= 0]
    cut_basis = InteriorFacetBasis(mesh, element, facets=cut_facets, intorder=4, side=0)
    cut_stress = _stress(cut_basis.interpolate(displacement).grad, lam, mu)
    cut_z = np.asarray(cut_basis.global_coordinates())[2]
    section_force = float(np.sum(cut_stress[0, 0]*cut_basis.dx))
    section_moment = float(np.sum(cut_stress[0, 0]*(cut_z-161)*cut_basis.dx))
    anchor = hand_anchor(10000)
    result = dict(
        interpretation="CONDITIONAL BODY SCREEN; actual clamp and axial M18 attachment INCONCLUSIVE",
        mesh=dict(element="P2 tetrahedral displacement", geometry="faceted P1 tetra geometry",
                  size_mm=size, vertices=p.shape[1], elements=t.shape[1], dofs=basis.N,
                  cad_volume_mm3=cad_volume, fe_volume_mm3=float(basis.dx.sum())),
        bc=dict(fixed_facets=fixed_facets.size, fixed_dofs=fixed.size,
                fixed_half_bore_area_mm2=fixed_area, load_facets=load_facets.size,
                load_area_mm2=load_area, actual_thread_or_contact_solved=False),
        static=dict(applied_force_N=applied_force.tolist(), reaction_force_N=reaction_force.tolist(),
                    applied_moment_Nmm=applied_moment.tolist(), reaction_moment_Nmm=reaction_moment.tolist(),
                    **eq, max_disp_mm=float(umag.max()),
                    max_disp_location_mm=basis.doflocs[:, components[0][int(umag.argmax())]].tolist(),
                    force_weighted_contact_ux_mm=float(force @ displacement / 10000),
                    max_vm_MPa=float(vm_el.max()), p99_vm_MPa=float(np.percentile(vm_el, 99)),
                    peak_vm_element_centroid_mm=p[:, t[:, int(vm_el.argmax())]].mean(axis=1).tolist(),
                    free_residual_norm_N=float(np.linalg.norm(residual[np.setdiff1d(np.arange(basis.N), fixed)]))),
        section=dict(x_mm=173.5, area_mm2=float(cut_basis.dx.sum()), force_N=section_force,
                     moment_Nmm=section_moment,
                     force_error_pct=100*abs(section_force-5000)/5000,
                     moment_error_pct=100*abs(section_moment-45000)/45000),
        hand_anchor=anchor,
        sensitivity_13kN="Multiply valid linear displacement/stress/reaction results by 1.3; no separate contact solve",
        material=dict(E_MPa=200000, nu=.3, screening_yield_MPa_unverified=345),
    )
    _plot(p, t, displacement[basis.nodal_dofs], vm_el, out, result["static"]["p99_vm_MPa"])
    np.savez_compressed(out/"fields.npz", p=p, t=t, displacement=displacement,
                        dof_locations=basis.doflocs, vertex_displacement=displacement[basis.nodal_dofs],
                        vm_element_max=vm_el, applied=force, reaction=reaction)
    (out/"result.json").write_text(json.dumps(result, indent=2, default=lambda x: int(x)), encoding="utf-8")
    print(json.dumps(result, indent=2, default=lambda x: int(x)), flush=True)
    return result


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--size", type=float, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--step", type=Path, default=Path(__file__).resolve().parent.parent/
                        "inputs"/"fixed_grip_lower.step")
    args = parser.parse_args()
    run_case(args.step, args.size, args.out)
