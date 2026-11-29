# Single3030 ISO tensile redesign

## Authorised direction

The user replaces the Ender-3 conversion with a new one-profile tensile tester: one owned3030 extrusion700mm, optional owned2020x200 preferably unused, CAS SBA force sensor selected with at least30% rated-capacity headroom, a short new linear guide chosen by the designer, purchased motor/screw, and SKR Mini E3 plus Raspberry Pi/Klipper with an ESP option when required. QIDI Q2 rail reuse was withdrawn by the user. CNC parts are self-machined and excluded from purchase totals; printed parts/costs are also excluded. Record stock materials and fabrication separately, not as purchased items at fictional quotes. Preserve all prior CAD and branches.

Latest scope is ISO international-standard tensile testing. Previous custom reduced coupons do not satisfy this goal. Investigate ISO527-1:2019,527-2:2025 and527-4:2023 as applicable, with current normative geometry/metrology/conditioning and AM reporting. Do not equate a CAD check with compliant testing or accredited calibration. Previously investigated representative40mm2 engineering coupons require up to6.72kN; choose a bounded10kN working design envelope pending exact material/coupon selection. Physical capacity, calibration, force/elongation accuracy and as-built material properties remain unverified.

## Selected construction

Horizontal single3030 base with one self-machined vertical steel reaction spine above it. The steel plate is the primary force path; the unknown manufacturer's3030 is a mounting/base member and receives no certified load credit. This keeps one extrusion without pretending the extrusion alone carries10kN. Current geometry uses650x100x20mm steel, two machined end adapters, coaxial sensor/specimen/screw drive and a220mm short rail with two MGN12H blocks. Grips and supplier interfaces remain screening geometry until released dimensions and capacity checks exist. No unknown Q2 interface is copied.

Coordinates: millimetres; X along the700mm base, positive from fixed sensor to motor; Y across the base; Z upward; base section centred on Y=Z=0; force axis parallel to X. These are designer-selected coordinates. Grip/screw force-axis coincidence, tool access and two-block rail travel must be explicit computational constraints. Supplier dimensions require provenance; unidentified envelopes are flagged and cannot be manufacturing masters.

New motor/drive must meet10kN running torque at1–50mm/min with actual reduction efficiency/torque-curve limits. A3Nm holding specification is insufficient evidence. Shaft axial load must bypass the motor through a selected rated support. CAS rating>=13000N means1t(~9807N) is insufficient;2t(~19613N) is a candidate. Rail length is based on carriage footprint, verified specimen extension and end clearance, not specimen overall length.200mm is a starting candidate, not a standard-mandated length.

## Verification and manufacturing

Use strict TDD for physics, guard-state behaviour and model invariants: fail for missing behaviour, then implement. Run full applicable suite. Separate software simulation, kinematics, linear-elastic FEA with convergence/equilibrium/hand checks, supplier-rating checks and physical tests. Include baseline3030 failure/uncertainty rather than deleting adverse results. Do not model unknown extrusion as solid30x30 for approval.

3-axis CNC adapters: accessible through holes,1–2 setups where feasible, standard drills, adequate internal radii/edge breaks, realistic tolerances; fit-sensitive bores separately identified. Print only nonprimary-load parts. Apply agentscad-fdm-dfam to each final printed part: parse STEP, grounded orientation candidates, modifications when required, kernel/overhang verification and independent visual review. Each bill of material row identifies owned/purchased/self-machined/printed/calibration-required status. An unquoted mandatory item prevents a firm all-in budget claim.

Main motion control remains Pi+SKR/Klipper. Klipper probing-only force limits must not be reused as a universal10kN stop. Design independent all-mode force/stale-data/heartbeat/limit/estop supervision, optionally ESP standalone; no printer configuration or motion is authorised. GPIO assignments remain provisional until the SKR revision is confirmed. Normative editions, licensed-table gaps, calibration and as-built commissioning are release gates.
