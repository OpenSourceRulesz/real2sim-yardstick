# Real2Sim Physics Yardstick

Independent evaluation harness: how accurately do Real2Sim systems
reconstruct geometry and physics, and which errors affect robot behaviour?
Not another converter. No novelty claims. Nothing published/pushed
without Dallas's per-item go.

- `FEASIBILITY.md` — Stage 0 audit: what can/cannot be tested.
- `EVALUATOR_SPEC.md` — Stage 1+2 schema, provenance, 17 independent checks.
- `yardstick_eval/` — schema, checks, synthetic ground truth + broken assets.
- `adapters/` — raw-output → canonical adapters (JSON + MJCF done; USD planned).
- `scripts/evaluate.py` — reproducible CLI.
- `tests/` — evaluator validation tests.
- `results/`, `reports/` — generated outputs (`DETECTION_TABLE.md`).

Run: `python3 scripts/evaluate.py --synthetic && python3 -m unittest discover -s tests -v`

Stage 3 R2S2R pilot done: `reports/STAGE3_R2S2R_PILOT.md`,
`results/stage3_r2s2r/` (hash manifest, canonical scenes, evaluations).
Reproduce: `python3 scripts/run_stage3_r2s2r.py`.
Stage 4 ground truth done (online YCB first): `GROUND_TRUTH.md`,
`results/ground_truth/`. Stage 5 same-engine control matrix done:
`reports/STAGE5_CONTROLS.md`, `results/stage5_controls/`,
scripts `stage5_prep.py` / `stage5_superdex.py` / `stage5_genesis.py`.
Stage 6 HiFi released-asset pilot done: `reports/STAGE6_HIFI_PILOT.md`,
`results/stage6_hifi/`, `adapters/hifi_objects.py`.
Stage 7 task/policy analysis done: `reports/STAGE7_TASKS.md`,
`results/stage7_tasks/`, `scripts/stage7_tasks.py`.
Stage 8 prior art + licenses done: `PRIOR_ART.md`, `LICENSE_AUDIT.md`.
Final synthesis: `reports/FINAL_REPORT.md` (tested/not tested,
confirmed/suspected, unavailable GT, artifacts, unsupported, next).
25/25 tests pass: `python3 -m unittest discover -s tests -v`.
Ground-truth corner execution package: `GROUND_TRUTH_EXECUTION.md`,
`ground_truth/` (manifest + empty measurement sheet for Dallas),
scripts `ground_truth_common.py` / `ground_truth_import.py` /
`compare_to_ground_truth.py` (per-field error + intervals, no combined
score). R2S2R catalog provenance sample (50 objects, catalog-wide
stats): `reports/R2S2R_CATALOG_SAMPLE.md`,
`results/r2s2r_catalog_sample/`, reproduce with repo venv:
`~/workspace/r2s2r-test/repo/.venv/bin/python scripts/r2s2r_catalog_sample.py`.
32/32 tests pass.
