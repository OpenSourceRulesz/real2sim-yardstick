# Real2Sim Physics Yardstick

Independent evaluation harness: how accurately do Real2Sim systems
reconstruct geometry and physics, and which errors affect robot behaviour?
Not another converter. No novelty claims.

## Headline result — one measured desk, one capture (2026-12-24)

We measured a real desk setup by hand (tape dimensions, scale masses,
long-axis positions), captured one orbit video, ran the open SimFoundry
converter on it (modified Gemini configuration, labelled in the audit),
froze the output, and scored it against the measurements.

- **Separation:** all 4 scored items found (keyboard, cap, box, bottle),
  no merges or splits. The desk itself was not an object.
- **Dimensions:** every sorted bounding-box dimension overestimated.
  Worst case: a deformable cap reconstructed as a rigid solid,
  172 mm tall vs 57 mm measured — a labelled hard case, not evidence
  about deformable objects generally.
- **Mass:** keyboard −15%, cap +76%, box +32%, bottle −4% vs measured.
- **Layout:** object order correct, but long-axis spacings stretched —
  bottle-to-box span 754 vs 629 mm, about 20% too large, beyond the
  tape uncertainties. Cause undetermined.
- **Robot task (sim-only):** the identical open-loop grasp plan succeeds
  8/8 on the measured layout and fails 0/8 on the reconstructed layout —
  the grasp point lands 129 mm from the reconstructed box centre and the
  gripper collides with the oversized cap. One plan, primitive geometry,
  no real-robot claim; closed-loop control could recover.

Full audit: [`reports/ONE_CAPTURE_AUDIT_20261224.md`](reports/ONE_CAPTURE_AUDIT_20261224.md)
Grasp test: [`reports/GRASP_TEST_20261224.md`](reports/GRASP_TEST_20261224.md)

| Measured layout — grasp succeeds | Reconstructed layout — grasp misses, hits cap |
|---|---|
| ![Ground-truth grasp](results/grasp_test/grasp_ground_truth_mid.png) | ![Reconstructed grasp miss](results/grasp_test/grasp_reconstructed_mid.png) |

Scope, exactly: one desk, one capture, one run. This is not a
converter-accuracy finding and not evidence of general reliability.
Friction, centre of mass, inertia, restitution, and material had no
ground truth and were not scored. Sideways positions are provisional
(photo estimate) and not scored.

## What else is here

- `FEASIBILITY.md` — Stage 0 audit: what can/cannot be tested.
- `EVALUATOR_SPEC.md` — schema, provenance, 17 independent checks.
- `yardstick_eval/` — schema, checks, synthetic ground truth + broken assets.
- `adapters/` — raw-output → canonical adapters (JSON + MJCF; USD checked
  in Stage 13, see `reports/STAGE13_USD_ADDENDUM.md`).
- `scripts/evaluate.py` — reproducible CLI.
- `reports/FINAL_REPORT.md` — Stages 0–8 synthesis (R2S2R pilot, HiFi
  pilot, same-engine controls, task/policy analysis, prior art, licenses).
- `reports/STAGE14_OG_ADDENDUM.md` — scene assembly check.
- `ground_truth/` — measured desk manifest and measurement sheets.

Run: `python3 scripts/evaluate.py --synthetic && python3 -m unittest discover -s tests -v`
(32/32 tests pass.)
