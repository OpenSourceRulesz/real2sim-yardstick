# Final Report — Real2Sim Physics Yardstick, Stages 0–8
2026-12-22. No publish/push/spend/credentials used at any stage.
No novelty claims. No combined score, no leaderboard.

## 1. Tested systems
- **Evaluator itself** (Stage 1+2): synthetic GT scene 79 pass/0 fail;
  all 15 injected defects detected in intended checks (exact matrix:
  reports/DETECTION_TABLE.md). 25/25 tests pass.
- **R2S2R** (Stage 3, open, runnable locally): 2 object packages,
  byte-identical reproducibility 24/24 files, quickstart eval 2/2.
  Per object: 6 pass / 9 unknown / 1 warn / 0 fail.
- **HiFiScenes scene_132** (Stage 6, released asset only): 446 part
  records + 19 rigid groups hash-frozen (636 files), evaluator run,
  nothing repaired.
- **Same-engine controls** (Stage 5): chair 6-cell matrix, bag
  same-geometry rigid vs deformable, Genesis vs SuperDex.
- **Tasks/policy** (Stage 7): analytic drop/push/stack/articulated
  n=240/cell with CIs; place matrix; small CEM release controller
  (not RL/VLA/sim2real) objectives mean/worst/CVaR80/gate on
  measured-drift surrogate, held-out stiffness/offsets, noise, 3D gate.

## 2. Systems not tested
Proxima-1 (account/card trial/terms), Vega (inaccessible, GA Jan 2027),
Martel (no API), Atlas (credentials, not used), Lyte product (sample
only), RISC-3D/SimNet++/others (release unverified), cross-system
same-capture comparison, real-robot validation, HiFi typicality
(1 of 179 scenes, smallest/atypical). See FEASIBILITY.md, LICENSE_AUDIT.md.

## 3. Confirmed findings
- HiFi: 0/19 rigid bodies enabled, 0 joints, CoM −inf / zero inertia /
  zero density 19/19, triangle-mesh collision 606/607, mass clamps
  11/19 (8×0.6 kg, 3×48 kg incl. chair), has_rigid_body 141/446 vs
  19 actual groups, material bound to only 292/446 records,
  floor discrepancy 44.4 mm (datum-vs-modal-resting-plane; exact
  planes/frames/calculation in STAGE6 addendum — not measured penetration).
- R2S2R: floorless/option-less MJCF (free-falls alone), static
  friction + restitution present in source catalog/USD but lost in
  MJCF export (exporter reads only dynamic friction; STAGE3 addendum),
  appearance → base colour.
- Genesis convex hull float +9.52 mm persists under matched controls;
  SuperDex tri-mesh +0.36 mm. Collider artifact, not softness.
- Hybrid settle = frame/contact (+0.70 mm every E; rigid-cushion
  control +0.71); softness is load-only (16.5/7.6/4.2% vs 3.4% floor).
- Policy (simulator optimization, measured-drift surrogate; rates are
  dimensionless XY≤10 success proportions, higher better): mean-reward
  CEM replicates DR failure (surrogate held-out 0.46); worst-case/CVaR80
  learn compromise bias (surrogate held-out 0.62). **Engine confirmation
  reversed this headline** (336 SuperDex episodes, verified vs raw):
  worst-case held-out 12/36 = 0.33 vs mean 19/36 = 0.53, measured worlds
  0.48 vs 0.67, gate held-out 0.44 — surrogate log-linear drift
  interpolation was wrong (real drift not log-linear in stiffness).
  Worst-case still helps soft E=5e3 world only. See
  ~/workspace/proactivity/engine-confirmation-20261222/REPORT.md and
  STAGE7_TASKS.md correction. 3D success sink-bound ≈0.33 all policies
  (surrogate).

## 4. Suspected findings (labelled, not proof)
- HiFi mass ≈42 kg/m³×bbox-volume formula (5 uncapped groups
  42.13–42.61); friction templating; physics authored, never simulated.
- R2S2R friction templating (24 unique static values/1,218, 272
  estimated); mass provenance gap beyond 22 paper products.

## 5. Unavailable ground truth
No measured reference for HiFi room, R2S2R products, chair, or bag.
YCB reference set (Stage 4) covers 5 standard objects' mass/dims;
friction/restitution/CoM/inertia unknown for all five. Accuracy
claims vs reality are therefore not made anywhere in this project.
Deformable sweeps are sensitivity, not validation.

## 6. Simulator / evaluator artifacts
- Convex-hull leg-gap float (Genesis); open-shell SDF expels bag
  contents in rigid form; solver non-convergence warnings in soft runs.
- Evaluator mistakes caught and corrected: engine confound (hybrid
  settle claim), invalid strict gate, mean-reward randomization,
  missing-support/floor-definition fails in Stage 6 checks 11/12,
  CoM/inertia crash on unknown GT (fixed Stage 4).

## 7. Unsupported claims (explicitly not made)
Novelty; mass/friction/deformable accuracy; sim-to-real transfer;
typicality across HiFi scenes or R2S2R catalog; commercial-system
performance; policy results as RL/VLA evidence. Prior art is
partially occupied — see PRIOR_ART.md (13 systems, search-scope
wording only). Several prior-art/license items flagged unverified
in-file (Real2Sim-bench, TwinScaler, SimFoundry provenance, ToS clauses).

## 8. Recommended next experiments
1. ~~Engine confirmation of Stage 7 objectives~~ DONE 2026-12-22 —
   reversed surrogate headline (above). Next: measure real cushion E /
   parameter likelihood before choosing a randomization objective;
   CVaR80 engine run optional (theta ≈ worst_case).
2. Ground-truth corner: Dallas optional tape/scale/incline protocol
   (GROUND_TRUTH.md) or YCB objects + capture, enabling first
   accuracy (not just validity) scoring.
3. Second HiFi scene (Dallas go + disk plan) for typicality.
4. R2S2R catalog sample beyond 2 doc examples for provenance rates.
5. Commercial converter only after ToS benchmarking clauses read +
   Dallas per-system approval + ground truth ready (trial clock).
6. Defect-report drafts (yardstick/package/) — posting is Dallas's
   per-item go, nothing sent.

## Reproduce
```
cd ~/workspace/real2sim-yardstick
python3 scripts/evaluate.py --synthetic
python3 scripts/run_stage3_r2s2r.py
python3 scripts/make_ground_truth.py
~/workspace/venvs/hifiscenes/bin/python scripts/run_stage6_hifi.py --force
python3 scripts/stage7_tasks.py
python3 -m unittest discover -s tests -v   # 25 tests
```
Stage 5 scripts: scripts/stage5_prep.py, stage5_superdex.py,
stage5_genesis.py (venv requirements in reports/STAGE5_CONTROLS.md).
