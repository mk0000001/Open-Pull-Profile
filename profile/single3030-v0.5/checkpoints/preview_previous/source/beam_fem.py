"""Independent assembled axial + Euler--Bernoulli beam finite elements.

All inputs use N, mm and MPa (= N/mm**2); rotations use radians. The two-node
element has DOFs (u1, w1, theta1, u2, w2, theta2). Axial displacement is linear
and transverse displacement uses cubic Hermite interpolation. Element matrices
are assembled into a global matrix, prescribed DOFs are removed, and the free
linear system is solved with numpy.linalg.solve. No result from source.physics
or a closed-form beam solution is used by this solver.

Example::

    from source.beam_fem import solve_eccentric_cantilever
    result = solve_eccentric_cantilever(
        10000, 540, 107, 200000, 2000, 1666666.6666666667,
        n_elements=16, extreme_fibre_mm=50)
    opening_mm = result["force_point_axial_opening_mm"]

The left (u,w,theta) DOFs are fixed; the right axial force is F and the
right nodal moment is F*e. This represents the relative response of a straight,
prismatic load path between reaction sections, with rigid-body motion removed.
It does not establish the stiffness of physical clamps or a foundation.
Positive theta follows positive dw/dx. The scalar eccentricity is defined by
the work-conjugate moment M=F*e, so force-point opening is u(L)+e*theta(L).

This is a small-displacement, linear elastic design screen. Shear deformation,
torsion, local holes, joints, fasteners, contacts, slip, plasticity and dynamics
are outside this model. Neither a physical load test nor ISO compliance is
established. No density or modal model is supplied.
"""

import math
from numbers import Integral

import numpy as np


def _finite(name, value, *, positive=False, nonnegative=False):
    """Normalize a scalar and reject nonphysical inputs before assembly."""
    try:
        value = float(value)
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError(f"{name} must be a finite scalar") from exc
    if not math.isfinite(value):
        raise ValueError(f"{name} must be finite")
    if positive and value <= 0:
        raise ValueError(f"{name} must be positive")
    if nonnegative and value < 0:
        raise ValueError(f"{name} must be nonnegative")
    return value


def _element_stiffness(E, area, inertia, length):
    matrix = np.zeros((6, 6), dtype=float)
    axial = E * area / length * np.array([[1., -1.], [-1., 1.]])
    matrix[np.ix_([0, 3], [0, 3])] = axial
    bending = E * inertia / length**3 * np.array([
        [12., 6 * length, -12., 6 * length],
        [6 * length, 4 * length**2, -6 * length, 2 * length**2],
        [-12., -6 * length, 12., -6 * length],
        [6 * length, 2 * length**2, -6 * length, 4 * length**2],
    ])
    matrix[np.ix_([1, 2, 4, 5], [1, 2, 4, 5])] = bending
    return matrix


def _hermite_coefficients(element_displacement, length):
    """Return coefficients of w(xi) for normalized local coordinate xi."""
    _, w1, theta1, _, w2, theta2 = element_displacement
    return np.array([
        w1,
        length * theta1,
        -3 * w1 - 2 * length * theta1 + 3 * w2 - length * theta2,
        2 * w1 + length * theta1 - 2 * w2 + length * theta2,
    ])


def solve_eccentric_cantilever(force_N, length_mm, eccentricity_mm, E_MPa,
                              area_mm2, I_mm4, *, n_elements=16,
                              extreme_fibre_mm=None):
    """Assemble and solve a uniform axial/bending beam with eccentric end load.

    ``n_elements`` is a positive integer. E, area, inertia and length must be
    positive finite scalars; F and e may be zero or negative. A nonnegative
    ``extreme_fibre_mm`` enables recovered extreme-fibre normal stresses.

    The returned dictionary contains JSON-compatible matrices/vectors, element
    recovered forces, support reactions, equilibrium residuals and scalar
    response measures. ``chord_bow_mm`` is the maximum absolute difference
    between the Hermite deflection and the line through both deformed ends;
    extrema within each element are included. ``end_transverse_deflection_mm``
    is measured in the fixed left-section frame and is a different quantity.
    Stress extrema, when requested, are elastic N/A +/- M*c/I values recovered
    from element displacements; they do not include local stress concentration.
    """
    force = _finite("force_N", force_N)
    length = _finite("length_mm", length_mm, positive=True)
    eccentricity = _finite("eccentricity_mm", eccentricity_mm)
    elastic_modulus = _finite("E_MPa", E_MPa, positive=True)
    area = _finite("area_mm2", area_mm2, positive=True)
    inertia = _finite("I_mm4", I_mm4, positive=True)
    if isinstance(n_elements, bool) or not isinstance(n_elements, Integral) or n_elements <= 0:
        raise ValueError("n_elements must be a positive integer")
    count = int(n_elements)
    fibre = (None if extreme_fibre_mm is None else
             _finite("extreme_fibre_mm", extreme_fibre_mm, nonnegative=True))

    positions = np.linspace(0., length, count + 1)
    dof_count = 3 * (count + 1)
    stiffness = np.zeros((dof_count, dof_count), dtype=float)
    element_matrices = []
    for index in range(count):
        element_length = positions[index + 1] - positions[index]
        element = _element_stiffness(elastic_modulus, area, inertia, element_length)
        indices = np.arange(3 * index, 3 * index + 6)
        stiffness[np.ix_(indices, indices)] += element
        element_matrices.append(element)

    applied = np.zeros(dof_count, dtype=float)
    applied[-3] = force
    applied[-1] = force * eccentricity
    displacement = np.zeros(dof_count, dtype=float)
    free = np.arange(3, dof_count)
    displacement[free] = np.linalg.solve(stiffness[np.ix_(free, free)], applied[free])
    residual = stiffness @ displacement - applied

    chord_start = displacement[1]
    chord_rise = displacement[-2] - chord_start
    bow = 0.
    signed_bow = 0.
    bow_at = 0.
    recovered = []
    stress_candidates = []
    for index, element_matrix in enumerate(element_matrices):
        element_length = positions[index + 1] - positions[index]
        element_displacement = displacement[3 * index:3 * index + 6]
        coefficients = _hermite_coefficients(element_displacement, element_length)
        chord_coefficients = coefficients.copy()
        chord_coefficients[0] -= chord_start + positions[index] / length * chord_rise
        chord_coefficients[1] -= element_length / length * chord_rise
        candidates = [0., 1.]
        derivative_roots = np.roots([3 * chord_coefficients[3],
                                    2 * chord_coefficients[2], chord_coefficients[1]])
        candidates.extend(float(root.real) for root in derivative_roots
                          if abs(root.imag) < 1e-12 and 0. < root.real < 1.)
        for local_position in candidates:
            difference = float(np.polynomial.polynomial.polyval(local_position,
                                                                 chord_coefficients))
            if abs(difference) > bow:
                bow = abs(difference)
                signed_bow = difference
                bow_at = float(positions[index] + element_length * local_position)

        axial_force = elastic_modulus * area * (element_displacement[3]
                                                - element_displacement[0]) / element_length
        moments = [elastic_modulus * inertia * (2 * coefficients[2] + 6 * coefficients[3] * xi)
                   / element_length**2 for xi in (0., 1.)]
        if fibre is not None:
            for moment in moments:
                stress_candidates.extend([axial_force / area + moment * fibre / inertia,
                                          axial_force / area - moment * fibre / inertia])
        recovered.append({
            "element": index,
            "x_start_mm": float(positions[index]),
            "x_end_mm": float(positions[index + 1]),
            "axial_force_N": float(axial_force),
            "moment_start_N_mm": float(moments[0]),
            "moment_end_N_mm": float(moments[1]),
            "nodal_internal_force_vector": (element_matrix @ element_displacement).tolist(),
        })

    axial_extension = float(displacement[-3] - displacement[0])
    end_rotation = float(displacement[-1] - displacement[2])
    bending_opening = eccentricity * end_rotation
    net_forces = applied + residual
    return {
        "method": "assembled two-node axial bar and cubic Hermite Euler-Bernoulli beam",
        "units": {"force": "N", "length": "mm", "stress": "MPa", "rotation": "rad"},
        "element_count": count,
        "dof_count": dof_count,
        "dof_order_per_node": ["u", "w", "theta"],
        "fixed_dofs": [0, 1, 2],
        "node_positions_mm": positions.tolist(),
        "global_stiffness_matrix": stiffness.tolist(),
        "displacement_vector": displacement.tolist(),
        "external_load_vector": applied.tolist(),
        "reaction_vector": residual.tolist(),
        "support_reactions": {"axial_N": float(residual[0]),
                              "transverse_N": float(residual[1]),
                              "moment_N_mm": float(residual[2])},
        "max_free_dof_residual": float(np.max(np.abs(residual[free]))),
        "axial_force_balance_N": float(np.sum(net_forces[0::3])),
        "transverse_force_balance_N": float(np.sum(net_forces[1::3])),
        "moment_balance_N_mm": float(np.sum(net_forces[2::3])
                                     + positions @ net_forces[1::3]),
        "axial_extension_mm": axial_extension,
        "end_rotation_rad": end_rotation,
        "bending_force_point_opening_mm": bending_opening,
        "force_point_axial_opening_mm": axial_extension + bending_opening,
        "end_transverse_deflection_mm": float(displacement[-2] - displacement[1]),
        "chord_bow_mm": bow,
        "signed_chord_bow_mm": signed_bow,
        "chord_bow_at_mm": bow_at,
        "max_normal_stress_MPa": float(max(stress_candidates)) if stress_candidates else None,
        "min_normal_stress_MPa": float(min(stress_candidates)) if stress_candidates else None,
        "strain_energy_N_mm": float(0.5 * displacement @ stiffness @ displacement),
        "elements": recovered,
    }
