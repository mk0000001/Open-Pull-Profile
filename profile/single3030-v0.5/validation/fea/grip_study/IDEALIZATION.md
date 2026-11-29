# Lower fixed-grip body: idealization fixed before solving

Date: 2026-11-29. Scope: imported `../inputs/fixed_grip_lower.step` only. No CAD-source edits. This is an actual three-dimensional small-strain elastic solve of the first sharp-corner geometry, not a complete friction-clamp or threaded-joint validation.

## Geometry and axes

CadQuery inspection: one valid solid; volume 119599.6614 mm³; bounding box X131..195, Y-40..40, Z152..192 mm. The long rear block occupies approximately X131..151 and Z152..192; the projecting lower jaw occupies X151..195 and Z152..170. The specimen contact face is horizontal at Z170. Four Ø6.6 clamp-bolt holes are vertical at X164/182, Y±26. The Ø18.2 smooth clearance bore is along X at Y0/Z172 and extends approximately X131..152. The machine load axis specified by the parent is X at Y0/Z172. The lower-jaw contact face is 2 mm below that axis.

## Material hypothesis, not a certificate

Homogeneous isotropic steel: E=200000 N/mm², nu=0.3. Assumed screening yield=345 MPa. The actual stock grade, heat treatment, yield and traceable material certificate are unverified. No plasticity, fatigue or certified safety factor is inferred.

## Applied load

Base case: +10000 N along X, uniformly distributed as tangential traction on the existing top-face patch Z170, X151..195, Y-5..5 mm. The 10 mm patch width is an explicit assumed specimen contact width pending confirmation. The bore exit removes approximately the first 1 mm of this central patch, so its expected actual area is approximately 430 mm², not 440 mm². Geometry partitioning will align mesh faces with patch limits and a nominal jaw section at X173.5. The applied resultant is normalized to the actual finite-element face area and is checked after assembly.

The complete specimen traction is assigned to the lower half as an upper allocation of its possible axial load share; the upper jaw is not present. This does not make the complete model conservative: omitted clamp preload can add stress, and the equivalent attachment can add artificial stiffness. No clamp-normal pressure or friction coefficient is invented. The force does not arise from modeled contact/friction, so the solution cannot prove the specimen is held. At any coefficient mu, one loaded friction face alone would require normal force at least 10000/mu N, before slip margin; the actual preload and its distribution are unknown. A 13 kN sensitivity may be obtained by multiplying all stresses/displacements/reactions by 1.3 only if the underlying linear solve is valid. It is not an additional independent solve or proof test.

## Reaction idealization

Restrained region: lower half of the M18 smooth cylindrical surface, Z<172, approximately X131..151/152; all three translations are set to zero there. The entire bore is NOT clamped. The half-surface is chosen to localize the attachment idealization and leave the opposing half free.

**This constraint is an equivalent engaged attachment, not frictionless cylindrical bearing.** A smooth cylindrical bore parallel to X cannot react X force through frictionless radial bearing alone. Axial reaction in the real grip requires identified thread flanks, a nut/washer/shoulder, or another attachment. Those components, thread compliance and engagement are absent from this STEP. Restraining uX here substitutes an unverified axial attachment. Restraining transverse translations also gives that half-surface artificial rotational restraint. Peaks there are boundary-condition artifacts. The solve screens the body conditional on that attachment and cannot validate the actual M18 load introduction.

The four clamp-bolt holes remain traction-free because clamping them to ground would invent an external reaction path through the absent upper jaw. Bolt preload/contact, washer contact, separation, slip, clearances and thread roots are not modeled.

## Hand calculation before FE execution

In the projecting jaw, a section X173.5 lies halfway along the existing central load patch X152..195. The ideal patch is symmetric about X173.5, so the force to its right is 5000 N. This section is between the X164/182 bolt-hole columns and is a full 80 mm wide by 18 mm deep rectangle.

Area A=80*18=1440 mm²; centroid Z161; I_y=80*18³/12=38880 mm⁴; contact eccentricity relative to this section e=9 mm. Expected section resultants are N=5000 N and M_y=45000 Nmm in magnitude. Nominal sigma_xx averaged over the section is 5000/1440=3.472222 MPa. The nominal linear beam stress at Z170 is 13.888889 MPa and at Z152 is -6.944444 MPa. These are nominal far-field beam estimates, not local stresses near the attachment/step/holes.

An isolated 43 mm jaw rooted rigidly at X152 with distributed tangential force at e9 has force-weighted mean contact X displacement approximately F*L/(3E)*(1/A+e²/I)=0.00199074 mm. Including 1 mm of full-force jaw between X151..152 gives about 0.00212963 mm. The projected-jaw tip X-displacement estimate is about 0.003125 mm; the corresponding transverse tip estimate including that 1 mm is about 0.007637 mm. These component labels clarify the hand calculation and do not change the idealized load or constraints. The FE solution also includes deformation of the rear block and attachment region, so total displacement can be larger. Integrated FE resultants across the internal X173.5 section will provide the primary hand-calculation comparison, rather than comparing a singular peak to nominal beam stress.

## Mesh, checks and interpretation planned before execution

- Actual vector elasticity with P2 quadratic tetrahedral displacement interpolation, gmsh tetra mesh and scikit-fem; nominal mesh sizes 8 and 4 mm. Geometry boundary is faceted unless a curved isoparametric geometry is explicitly implemented; disclose this distinction.
- Check assembled applied force, full constrained-DOF reaction residual K*u-f, force equilibrium (<1%) and moment equilibrium.
- Extract nominal section force/moment at X173.5 and compare against 5000 N/45000 Nmm, allowing explanation for coarse interpolation/section recovery.
- Compare maximum displacement (<2%) and p99 von Mises (<5%) between meshes per quick-fea criteria. Report both peak and p99. Sharp step and fixed/free-boundary peaks can be singular and must not be hidden or called converged from a single mesh.
- Produce stress/displacement PNGs and retain mesh/result files. Contour legends state units and conditional boundary conditions.
- If convergence or load-path validation fails, classify the relevant result INCONCLUSIVE. Even a converged body solution does not validate friction holding, clamp force, M18 thread/washer attachment or full grip capacity.

## Explicit omissions

Unknown clamp preload and friction; upper jaw and bolts; actual M18 axial attachment and thread roots; contact pressure and separation; hole clearances and bolt bending; specimen plasticity/damage; material anisotropy; preload-induced stress; large deformation; actual machine/rail compliance; temperature effects; transient fracture energy and physical test/certification. No hardware is controlled.
