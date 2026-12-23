# Stage 1+2 Report — Evaluator built and validated (2026-12-22)

## Tested
Canonical schema with provenance labels; 17 independent checks, no
combined score; synthetic ground truth (box/stacked box/sphere/cylinder/
hinge door); 15 deliberately broken variants; canonical-JSON adapter.
Stdlib-only Python, reproducible:
`python3 scripts/evaluate.py --synthetic` and
`python3 -m unittest discover -s tests -v` (8 tests, all pass).

## Confirmed findings
- Good scene: 79 pass, 8 not_applicable, **0 fail**.
- All 15 injected defects detected in their intended check(s)
  (see DETECTION_TABLE.md): wrong scale/mass, missing/zero inertia,
  invalid CoM, penetration, floating, bad joint, wrong/missing
  collision, merged object, templated friction (warn + push fail),
  invalid restitution, bad schema, unstable stack.
- Unknown friction propagates as `unknown` push result — never inferred.
- Malformed assets fail checks instead of crashing the evaluator;
  every failure carries a cause classification.

## Not tested / unavailable ground truth
- No converter evaluated yet (Stage 3 R2S2R pilot next, Dallas go).
- Analytic settle/push/drop/stack/placement only — engine contact
  behaviour (Genesis/MuJoCo/SuperDex) not measured here.
- Mass/friction/deformable accuracy vs reality: no reference set yet.
- MJCF/USD/URDF/GLB adapters planned, not implemented or claimed.

## Simulator artifacts / unsupported claims
None produced; no accuracy, novelty, or sim-to-real claim is made.

## Recommended next
Stage 3 R2S2R pilot (freeze raw output, MJCF adapter, evaluator run,
confirmed vs suspected defects), then Stage 4 ground-truth decision.
