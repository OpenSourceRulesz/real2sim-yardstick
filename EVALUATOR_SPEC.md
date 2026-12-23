# Evaluator Spec — Stage 1+2 (2026-12-22)

Independent evaluation harness for reconstructed simulation worlds.
Not a converter. No novelty claim. No combined score, by design:
each check is reported separately so a precise number is never
mistaken for a correct one.

## Canonical schema (`yardstick_eval/schema.py`)
Scene: `scene_id, source_system, system_version, input_hash, output_hash,
units, gravity_m_s2, floor_z_m, objects[], expected_object_ids, ground_truth`.
Object: `object_id, part_ids, shape, dimensions_m, pose{position_m,
quaternion_wxyz}, scale, mass_kg, center_of_mass_m, inertia_kg_m2,
friction_static, friction_dynamic, restitution, material, collision{type,
dimensions_m}, articulation{type, axis, limits, initial}, support_id`.

Every physical value is provenance-labelled:
`{"value", "provenance", "uncertainty", "source"}` with provenance in
`measured | computed (from measured data) | estimated | templated |
authored | unknown`.
**Friction is never inferred from ordinary video.** Without a valid
force/push measurement it is `unknown`, and dependent checks report
`unknown` rather than guessing. A parameter sweep is a sensitivity
experiment, not validation.

## Checks (`yardstick_eval/checks.py`) — all independent
01 schema validity · 02 metric scale · 03 object/part separation
(missing=merged, extra=split, IoU>0.5 duplicate) · 04 dimensions/pose
vs ground truth · 05 initial penetration · 06 mass validity ·
07 centre-of-mass validity · 08 inertia validity (positive, triangle
inequalities, vs ground truth) · 09 friction/restitution provenance
(templated/estimated = warn, unknown = unknown, out-of-range = fail) ·
10 collision representation (collider dims vs visual dims) ·
11 gravity settling (analytic gap to support) · 12 contact/support ·
13 articulation (unit axis, ordered limits, initial in range) ·
14 push (analytic slide v²/2μg vs reference) · 15 drop (bounce e²h) ·
16 stacking (CoM projection in support footprint) · 17 placement
(3D pose error vs target).

Statuses: `pass | fail | warn | unknown | not_applicable`.
`unknown` means ground truth/provenance is unavailable — it is not a
pass and not a failure. Without ground truth, accuracy is never claimed;
only validity/plausibility is reported.

Failure cause classification on every non-pass:
`missing_data | reconstruction_error | invalid_physics_metadata |
collision_contact_artifact | solver_numerical | simulator_config |
evaluator_issue | unknown`. This separates converter errors from
missing data, contact artifacts, solver issues, and evaluator mistakes.

## Analytic vs engine checks — honest boundary
Stage 1+2 dynamics (settle/push/drop/stack/placement) are analytic
reference formulas, deterministic and engine-free. They validate the
evaluator and asset metadata; they do **not** measure Genesis/MuJoCo/
SuperDex contact behaviour. Engine runs (Stage 3/5) must control
simulator, timestep, solver, margin, friction, mass, CoM, inertia,
collider, resolution, initial pose/penetration, duration — the
same-engine lesson from the hybrid-chair correction.

## Validation (`yardstick_eval/synthetic.py`)
Good scene: box, stacked box, sphere, cylinder, hinge door — exact
dimensions/mass/CoM/inertia by solid-body formula. 15 broken variants,
one injected defect each (wrong scale/mass, missing/zero inertia,
invalid CoM, floor penetration, floating, bad joint, wrong/missing
collision, merged object, templated friction, invalid restitution,
bad schema, unstable stack). Evaluator must detect each in its
intended check; good scene must have zero failures.

## Reproduce
```
cd ~/workspace/real2sim-yardstick
python3 scripts/evaluate.py --synthetic     # writes results/ + reports/DETECTION_TABLE.md
python3 -m unittest discover -s tests -v    # 8 tests
python3 scripts/evaluate.py --scene scene.json --out results/out.json
```
Stdlib only, Python 3.12. No spend, credentials, publish, or push.

## Adapters (`adapters/`)
Contract: raw system output → canonical dict, **without repairing it**;
unstated values become `unknown`, never defaults. Implemented:
canonical JSON. Planned, not claimed: MJCF (R2S2R pilot, Stage 3),
USD+objects.json (HiFi), URDF/GLB (Proxima — requires Dallas go).
