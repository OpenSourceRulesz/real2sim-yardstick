# Stage 7 — Task analysis + small CEM release-controller objectives

> **SIMULATOR OPTIMIZATION RESULT — measured-drift surrogate.** The policy-objective numbers in this report come from optimizing a small CEM release controller on a surrogate built from measured SuperDex drift/sink. They are not real-world performance, not RL, not a VLA, and not sim-to-real evidence. Engine confirmation in SuperDex (336 episodes, ~/workspace/proactivity/engine-confirmation-20261222/REPORT.md) REVERSED the surrogate headline -- see correction at end of this report -- and is still simulator-only.
2026-12-22. Script `scripts/stage7_tasks.py` (stdlib only, fixed seeds, paired initial conditions). Raw: `results/stage7_tasks/*.json`. No publish/push/spend/credentials.

**Honest scope.** Drop/push/stack/articulated are analytic reference models: a controller plans with a model parameter and is executed in a reference world with seeded process noise. They measure task consequence of metadata error under stated assumptions — not accuracy vs a real object, not engine contact. Place and the policy study reuse measured SuperDex drift/sink from prior episodes. The policy rerun is a **small CEM release controller on a measured-drift surrogate — not RL, not a VLA, not sim2real, and not an engine rerun** (engine episodes ~12 s each make 4 objectives × 8 seeds × CEM an hours-long run; that engine confirmation (now run, correction at end) was the stated gap). No ground truth for chair/bag; friction/restitution/E remain assumed or templated, never inferred.

## Analytic tasks (n=240 paired trials per cell)

### drop — success: |bounce-target|<=10mm
Reference: e=0.40 nominal, per-trial e~N(0.40,0.02) clipped. ICs: target bounce U[10,50]mm, paired across models.

| model | success (Wilson 95%) | mean error (bootstrap 95%) | extra |
|---|---|---|---|
| exact_e0.40 | 238/240 (0.99, 95% CI 0.97–1.00) | 2.53 mm (boot 95% CI 2.27–2.83, max 13.82) | signed mean +0.08 mm |
| low_e0.30 | 25/240 (0.10, 95% CI 0.07–0.15) | 23.22 mm (boot 95% CI 21.82–24.69, max 56.39) | signed mean +23.22 mm |
| high_e0.50 | 115/240 (0.48, 95% CI 0.42–0.54) | 10.63 mm (boot 95% CI 10.04–11.24, max 22.80) | signed mean -10.63 mm |

### push — success: |slide-target|<=25mm
Reference: mu=0.50 nominal, per-trial mu~N(0.50,0.03) clipped (assumed, sensitivity only). ICs: target slide U[150,500]mm, paired across models.

| model | success (Wilson 95%) | mean error (bootstrap 95%) | extra |
|---|---|---|---|
| exact_mu0.50 | 184/240 (0.77, 95% CI 0.71–0.82) | 16.67 mm (boot 95% CI 15.08–18.35, max 78.95) | signed mean +1.43 mm |
| low_mu0.35 | 0/240 (0.00, 95% CI 0.00–0.02) | 99.15 mm (boot 95% CI 95.10–103.47, max 181.89) | signed mean -99.15 mm |
| high_mu0.65 | 0/240 (0.00, 95% CI 0.00–0.02) | 102.01 mm (boot 95% CI 96.55–107.47, max 243.94) | signed mean +102.01 mm |

### stack — success: stable and |CoM projection|<=25mm
Reference: CoM offset (+30,-10)mm, support half-width 60mm. ICs: placement noise N(0,12mm)/axis, paired.

| model | success (Wilson 95%) | mean error (bootstrap 95%) | extra |
|---|---|---|---|
| exact_com | 211/240 (0.88, 95% CI 0.83–0.91) | 16.04 mm (boot 95% CI 15.01–17.07, max 46.16) | stable 1.00, margin mean 45.6 mm |
| zero_com_assumed | 63/240 (0.26, 95% CI 0.21–0.32) | 33.72 mm (boot 95% CI 32.19–35.28, max 66.46) | stable 1.00, margin mean 29.3 mm |
| double_com_assumed | 49/240 (0.20, 95% CI 0.16–0.26) | 34.78 mm (boot 95% CI 33.19–36.30, max 67.86) | stable 0.99, margin mean 28.3 mm |

### articulated — success: |final-target|<=5deg and no hard-stop hit
Reference: hinge limit 100deg, stiction N(0,2deg). ICs: target U[20,130]deg, initial U[0,20]deg, paired.

| model | success (Wilson 95%) | mean error (bootstrap 95%) | extra |
|---|---|---|---|
| exact_limit100 | 172/240 (0.72, 95% CI 0.66–0.77) | 6.44 deg (boot 95% CI 5.31–7.64, max 33.30) | hard-stop 0.00; feasible-only 164/164 (1.00, 95% CI 0.98–1.00) |
| under_limit80 | 122/240 (0.51, 95% CI 0.45–0.57) | 14.75 deg (boot 95% CI 12.64–17.03, max 53.30) | hard-stop 0.00; feasible-only 122/164 (0.74, 95% CI 0.67–0.80) |
| over_limit130 | 164/240 (0.68, 95% CI 0.62–0.74) | 6.44 deg (boot 95% CI 5.31–7.64, max 33.30) | hard-stop 0.32; feasible-only 164/164 (1.00, 95% CI 0.98–1.00) |

### place (cushion, measured drift/sink) — success: XY<=10mm (3D raw/calibrated <=25mm also reported)
Reference: drift/sink measured from scripted SuperDex episodes per world; noise N(0,3mm)/axis assumed. ICs: release offset U[-60,60]mm/axis, fully corrected (k=1), paired.

| assumed drift | executed world | XY success | mean XY err | 3D raw ≤25 | 3D calibrated ≤25 | sink mm |
|---|---|---|---|---|---|---|
| rigid | rigid | 240/240 (1.00, 95% CI 0.98–1.00) | 3.84 mm (boot 95% CI 3.60–4.08, max 9.60) | 1.00 | 1.00 | -15.4 |
| rigid | hybrid_E5e3 | 46/240 (0.19, 95% CI 0.15–0.25) | 12.81 mm (boot 95% CI 12.42–13.19, max 20.86) | 0.00 | 0.00 | -63.8 |
| rigid | hybrid_E5e4 | 240/240 (1.00, 95% CI 0.98–1.00) | 3.83 mm (boot 95% CI 3.59–4.08, max 9.86) | 0.47 | 1.00 | -24.7 |
| rigid | hybrid_E5e5 | 240/240 (1.00, 95% CI 0.98–1.00) | 3.89 mm (boot 95% CI 3.65–4.14, max 9.71) | 1.00 | 1.00 | -17.7 |
| hybrid_E5e3 | rigid | 31/240 (0.13, 95% CI 0.09–0.18) | 13.42 mm (boot 95% CI 13.06–13.81, max 21.31) | 0.98 | 1.00 | -15.4 |
| hybrid_E5e3 | hybrid_E5e3 | 240/240 (1.00, 95% CI 0.98–1.00) | 3.84 mm (boot 95% CI 3.60–4.08, max 9.60) | 0.00 | 0.00 | -63.8 |
| hybrid_E5e3 | hybrid_E5e4 | 39/240 (0.16, 95% CI 0.12–0.21) | 13.05 mm (boot 95% CI 12.68–13.43, max 20.98) | 0.00 | 1.00 | -24.7 |
| hybrid_E5e3 | hybrid_E5e5 | 24/240 (0.10, 95% CI 0.07–0.14) | 13.84 mm (boot 95% CI 13.47–14.22, max 21.75) | 0.89 | 1.00 | -17.7 |
| hybrid_E5e4 | rigid | 240/240 (1.00, 95% CI 0.98–1.00) | 3.88 mm (boot 95% CI 3.64–4.13, max 9.36) | 1.00 | 1.00 | -15.4 |
| hybrid_E5e4 | hybrid_E5e3 | 60/240 (0.25, 95% CI 0.20–0.31) | 12.44 mm (boot 95% CI 12.04–12.81, max 20.54) | 0.00 | 0.00 | -63.8 |
| hybrid_E5e4 | hybrid_E5e4 | 240/240 (1.00, 95% CI 0.98–1.00) | 3.84 mm (boot 95% CI 3.60–4.08, max 9.60) | 0.47 | 1.00 | -24.7 |
| hybrid_E5e4 | hybrid_E5e5 | 240/240 (1.00, 95% CI 0.98–1.00) | 3.96 mm (boot 95% CI 3.71–4.21, max 9.76) | 1.00 | 1.00 | -17.7 |
| hybrid_E5e5 | rigid | 240/240 (1.00, 95% CI 0.98–1.00) | 3.83 mm (boot 95% CI 3.58–4.07, max 9.51) | 1.00 | 1.00 | -15.4 |
| hybrid_E5e5 | hybrid_E5e3 | 33/240 (0.14, 95% CI 0.10–0.19) | 13.23 mm (boot 95% CI 12.83–13.60, max 21.30) | 0.00 | 0.00 | -63.8 |
| hybrid_E5e5 | hybrid_E5e4 | 240/240 (1.00, 95% CI 0.98–1.00) | 3.85 mm (boot 95% CI 3.60–4.09, max 9.78) | 0.47 | 1.00 | -24.7 |
| hybrid_E5e5 | hybrid_E5e5 | 240/240 (1.00, 95% CI 0.98–1.00) | 3.84 mm (boot 95% CI 3.60–4.08, max 9.60) | 1.00 | 1.00 | -17.7 |

Raw 3D success is dominated by sink vs the undeformed target (baseline defect from PLANNER_AB: even the rigid world rests ≈15 mm low); calibrated 3D removes that resting offset and is the comparable criterion. A release-XY policy cannot fix sink.

## Existing planner episodes re-analysed (SuperDex, open loop)
Planner `xy_error_mm` is vs target and includes the deliberate release offset; drift-from-release is the execution error. n=12/world pooled over masses (n=4 per mass in JSON) — intervals are correspondingly wide.

| world | loose success | strict k | drift-from-release mean (boot CI) | z mean mm | 3D mean mm |
|---|---|---|---|---|---|
| hybrid_E5e3 | 9/12 (0.75, 95% CI 0.47–0.91) | 0/12 | 8.35 mm (boot 95% CI 4.34–13.04, max 26.35) | -43.5 | 61.2 |
| hybrid_E5e4 | 9/12 (0.75, 95% CI 0.47–0.91) | 0/12 | 0.61 mm (boot 95% CI 0.48–0.74, max 0.87) | -20.4 | 43.5 |
| hybrid_E5e5 | 9/12 (0.75, 95% CI 0.47–0.91) | 0/12 | 0.69 mm (boot 95% CI 0.58–0.80, max 0.96) | -16.1 | 41.1 |
| rigid | 10/12 (0.83, 95% CI 0.55–0.95) | 0/12 | 0.41 mm (boot 95% CI 0.35–0.46, max 0.55) | -14.8 | 40.5 |

## Existing policy episodes re-analysed (n=6 offsets/cell)
Wilson intervals at n=6 are wide by construction: 6/6 is 0.61–1.00 and 0/6 is 0.00–0.39; prior 0/6-vs-6/6 claims should be read with that uncertainty. Scripted/diag rows are deterministic across offsets, so their bootstrap CIs are degenerate point intervals, not certainty.

| policy | world | XY≤10 & tilt≤10 | mean XY err | z mean | 3D raw ≤25 k/6 | 3D cal ≤25 k/6 |
|---|---|---|---|---|---|---|
| diag_quarter_bias | hybrid_E5e3 | 6/6 (1.00, 95% CI 0.61–1.00) | 9.21 mm (boot 95% CI 9.21–9.21, max 9.21) [degenerate: all errors identical] | -63.8 | 0 | 0 |
| diag_quarter_bias | hybrid_E5e4 | 6/6 (1.00, 95% CI 0.61–1.00) | 3.90 mm (boot 95% CI 3.90–3.90, max 3.90) [degenerate: all errors identical] | -24.8 | 0 | 6 |
| diag_quarter_bias | hybrid_E5e5 | 6/6 (1.00, 95% CI 0.61–1.00) | 4.64 mm (boot 95% CI 4.64–4.64, max 4.64) [degenerate: all errors identical] | -17.8 | 6 | 6 |
| diag_quarter_bias | rigid | 6/6 (1.00, 95% CI 0.61–1.00) | 4.15 mm (boot 95% CI 4.15–4.15, max 4.15) [degenerate: all errors identical] | -15.5 | 6 | 6 |
| identity | hybrid_E5e3 | 0/6 (0.00, 95% CI 0.00–0.39) | 45.85 mm (boot 95% CI 30.80–60.70, max 70.03) | -63.3 | 0 | 0 |
| identity | hybrid_E5e4 | 1/6 (0.17, 95% CI 0.03–0.56) | 45.31 mm (boot 95% CI 26.42–57.09, max 64.11) | -25.0 | 1 | 1 |
| identity | hybrid_E5e5 | 1/6 (0.17, 95% CI 0.03–0.56) | 45.69 mm (boot 95% CI 26.82–57.20, max 63.93) | -18.0 | 1 | 1 |
| identity | rigid | 1/6 (0.17, 95% CI 0.03–0.56) | 45.52 mm (boot 95% CI 26.56–57.20, max 64.00) | -15.6 | 1 | 1 |
| randomized_elite_mean | hybrid_E5e3 | 0/6 (0.00, 95% CI 0.00–0.39) | 13.71 mm (boot 95% CI 13.20–14.18, max 14.51) | -63.6 | 0 | 0 |
| randomized_elite_mean | hybrid_E5e4 | 6/6 (1.00, 95% CI 0.61–1.00) | 2.14 mm (boot 95% CI 1.51–2.64, max 3.00) | -24.6 | 6 | 6 |
| randomized_elite_mean | hybrid_E5e5 | 6/6 (1.00, 95% CI 0.61–1.00) | 2.05 mm (boot 95% CI 1.42–2.61, max 2.90) | -17.6 | 6 | 6 |
| randomized_elite_mean | rigid | 6/6 (1.00, 95% CI 0.61–1.00) | 2.16 mm (boot 95% CI 1.54–2.72, max 3.02) | -15.4 | 6 | 6 |
| scripted | hybrid_E5e3 | 0/6 (0.00, 95% CI 0.00–0.39) | 12.30 mm (boot 95% CI 12.30–12.30, max 12.30) [degenerate: all errors identical] | -63.8 | 0 | 0 |
| scripted | hybrid_E5e4 | 6/6 (1.00, 95% CI 0.61–1.00) | 0.37 mm (boot 95% CI 0.37–0.37, max 0.37) [degenerate: all errors identical] | -24.7 | 6 | 6 |
| scripted | hybrid_E5e5 | 6/6 (1.00, 95% CI 0.61–1.00) | 0.93 mm (boot 95% CI 0.93–0.93, max 0.93) [degenerate: all errors identical] | -17.7 | 6 | 6 |
| scripted | rigid | 6/6 (1.00, 95% CI 0.61–1.00) | 0.48 mm (boot 95% CI 0.48–0.48, max 0.48) [degenerate: all errors identical] | -15.4 | 6 | 6 |
| trained_hybrid_E5e3 | hybrid_E5e3 | 6/6 (1.00, 95% CI 0.61–1.00) | 3.63 mm (boot 95% CI 2.87–4.42, max 5.16) | -62.8 | 0 | 0 |
| trained_hybrid_E5e3 | hybrid_E5e4 | 0/6 (0.00, 95% CI 0.00–0.39) | 14.74 mm (boot 95% CI 13.89–15.67, max 16.53) | -25.1 | 0 | 6 |
| trained_hybrid_E5e3 | hybrid_E5e5 | 0/6 (0.00, 95% CI 0.00–0.39) | 15.49 mm (boot 95% CI 14.69–16.37, max 17.16) | -18.1 | 6 | 6 |
| trained_hybrid_E5e3 | rigid | 0/6 (0.00, 95% CI 0.00–0.39) | 15.02 mm (boot 95% CI 14.18–15.93, max 16.73) | -15.7 | 6 | 6 |
| trained_rigid | hybrid_E5e3 | 0/6 (0.00, 95% CI 0.00–0.39) | 14.00 mm (boot 95% CI 13.71–14.31, max 14.54) | -63.8 | 0 | 0 |
| trained_rigid | hybrid_E5e4 | 6/6 (1.00, 95% CI 0.61–1.00) | 1.21 mm (boot 95% CI 0.89–1.52, max 1.77) | -24.8 | 6 | 6 |
| trained_rigid | hybrid_E5e5 | 6/6 (1.00, 95% CI 0.61–1.00) | 0.87 mm (boot 95% CI 0.60–1.13, max 1.37) | -17.7 | 6 | 6 |
| trained_rigid | rigid | 6/6 (1.00, 95% CI 0.61–1.00) | 0.94 mm (boot 95% CI 0.64–1.21, max 1.47) | -15.4 | 6 | 6 |

## Surrogate CEM objective comparison (the rerun)
Surrogate: final_xy = (1-k)*offset - k*sensor_noise + bias + drift_world + action_noise; sink/tilt per world; h fixed 20mm (release-height effect unidentified in source data). Train worlds ['rigid', 'hybrid_E5e3', 'hybrid_E5e4', 'hybrid_E5e5'] × 8 fixed offsets, CEM pop 32 × 15 gens, 8 seeds/objective, scripted theta injected at gen 0, **best-so-far candidate retained** as the final policy (elite-mean only as diagnostic). Held-out: interpolated E=1.5e4/1.5e5 and extrapolated E=2e3 (lower trust) stiffness, 40 new offsets U[−70,70] mm, sensor noise N(0,5 mm) + action noise N(0,3 mm) unless stated. Pooled Wilson over 8 seeds × 120 episodes is descriptive — seeds share ICs, so per-seed rate range is given.

Measured world parameters extracted from scripted episodes:

| world | drift mm (x,z) | sink mm | tilt deg | n |
|---|---|---|---|---|
| rigid | (+0.24, +0.42) | -15.42 | 1.23 | 6 |
| hybrid_E5e3 | (-2.72, -12.00) | -63.76 | 3.64 | 6 |
| hybrid_E5e4 | (+0.37, -0.01) | -24.74 | 1.57 | 6 |
| hybrid_E5e5 | (+0.46, +0.81) | -17.71 | 1.27 | 6 |

### Policy metric definitions and units (read before the numbers)

| Metric | Definition | Units | Better | Interval |
|---|---|---|---|---|
| XY≤10 success rate (e.g. held-out 0.46, CVaR80 0.62) | fraction of episodes with final XY error ≤10 mm and tilt ≤10 deg | dimensionless proportion in [0,1] (not mm, not %) | higher | Wilson 95% on pooled k/n; pooled seeds share ICs so descriptive, per-seed range also given |
| mean XY err | mean final horizontal distance from target centre | mm | lower | bootstrap 95% CI for the mean |
| worst-world mean XY | largest per-world mean XY error among held-out worlds | mm | lower | point value (per-world means in JSON) |
| 3D raw ≤25 rate | fraction with sqrt(XY^2+sink^2) ≤25 mm vs undeformed target | dimensionless proportion | higher | Wilson 95% in JSON |
| 3D cal ≤25 rate | as raw, sink measured relative to rigid resting baseline (-15.42 mm) | dimensionless proportion | higher | Wilson 95% in JSON |
| theta [k,bx,bz] | release controller gain k (dimensionless), bias bx/bz | k dimensionless; bx,bz in mm | n/a | mean over 8 CEM seeds |
| sink | final centre height minus undeformed-target centre height | mm (negative = below target) | closer to 0 | measured per world |

### Held-out stiffness, sensor+action noise (headline condition)

| objective | theta mean [k,bx,bz] | XY≤10 success pooled | per-seed rate range | mean XY err | worst-world mean XY | 3D raw ≤25 | 3D cal ≤25 |
|---|---|---|---|---|---|---|---|
| mean | [1.000, -0.31, -0.22] | 443/960 (0.46, 95% CI 0.43–0.49) | 0.46–0.47 | 11.33 mm (boot 95% CI 10.90–11.79, max 33.05) | 17.84 mm | 0.27 | 0.33 |
| worst_case | [1.000, +1.17, +5.58] | 595/960 (0.62, 95% CI 0.59–0.65) | 0.59–0.63 | 9.89 mm (boot 95% CI 9.52–10.26, max 27.77) | 12.45 mm | 0.25 | 0.33 |
| cvar80 | [1.000, +1.04, +5.62] | 594/960 (0.62, 95% CI 0.59–0.65) | 0.61–0.62 | 9.90 mm (boot 95% CI 9.54–10.27, max 27.76) | 12.46 mm | 0.25 | 0.33 |
| gate | [1.001, +0.33, +2.36] | 563/960 (0.59, 95% CI 0.56–0.62) | 0.58–0.59 | 10.41 mm (boot 95% CI 10.00–10.81, max 30.78) | 15.38 mm | 0.27 | 0.33 |

Reference policies on identical held-out episodes (single theta, n=120):

| policy | XY≤10 success | mean XY err | worst-world mean XY | 3D raw ≤25 | 3D cal ≤25 |
|---|---|---|---|---|---|
| scripted | 56/120 (0.47, 95% CI 0.38–0.56) | 11.19 mm (boot 95% CI 10.02–12.42, max 32.60) | 17.55 mm | 0.27 | 0.33 |
| diag_quarter_bias | 72/120 (0.60, 95% CI 0.51–0.68) | 10.08 mm (boot 95% CI 9.04–11.19, max 28.97) | 14.29 mm | 0.26 | 0.33 |
| randomized_elite_mean_prior | 52/120 (0.43, 95% CI 0.35–0.52) | 12.49 mm (boot 95% CI 11.22–13.84, max 35.54) | 19.63 mm | 0.28 | 0.33 |
| trained_hybrid_E5e3_prior | 48/120 (0.40, 95% CI 0.32–0.49) | 12.48 mm (boot 95% CI 11.38–13.62, max 30.20) | 17.11 mm | 0.08 | 0.28 |
| trained_rigid_prior | 55/120 (0.46, 95% CI 0.37–0.55) | 11.59 mm (boot 95% CI 10.40–12.84, max 33.38) | 18.37 mm | 0.29 | 0.33 |

### Noise ablation (held-out stiffness, pooled XY≤10 rate / mean XY mm)

| objective | clean | sensor only | action only | both | elite-mean diagnostic (both) |
|---|---|---|---|---|---|
| mean | 0.67 / 8.14 | 0.55 / 10.85 | 0.64 / 9.46 | 0.46 / 11.33 | 0.46 / 11.32 |
| worst_case | 0.67 / 6.17 | 0.59 / 9.31 | 0.68 / 7.48 | 0.62 / 9.89 | 0.61 / 9.90 |
| cvar80 | 0.67 / 6.15 | 0.59 / 9.32 | 0.67 / 7.47 | 0.62 / 9.90 | 0.61 / 9.89 |
| gate | 0.67 / 7.25 | 0.57 / 9.84 | 0.67 / 8.15 | 0.59 / 10.41 | 0.59 / 10.33 |

### Measured worlds, new offsets, sensor+action noise

| objective | XY≤10 success pooled | mean XY err | worst-world mean XY |
|---|---|---|---|
| mean | 887/1280 (0.69, 95% CI 0.67–0.72) | 8.66 mm (boot 95% CI 8.38–8.96, max 26.63) | 13.62 mm |
| worst_case | 777/1280 (0.61, 95% CI 0.58–0.63) | 8.99 mm (boot 95% CI 8.73–9.25, max 21.62) | 9.61 mm |
| cvar80 | 774/1280 (0.60, 95% CI 0.58–0.63) | 9.00 mm (boot 95% CI 8.73–9.26, max 21.33) | 9.60 mm |
| gate | 870/1280 (0.68, 95% CI 0.65–0.70) | 8.39 mm (boot 95% CI 8.13–8.66, max 24.05) | 11.61 mm |

## Verdict / gaps
- Analytic tasks: exact-model control succeeds at the noise-limited rate
  (drop 0.99, push 0.77, stack 0.88, articulated feasible-only 1.00);
  biased restitution/friction/CoM/joint-limit models degrade success in the
  direction and rough magnitude the closed-form error predicts (e.g. ±30%
  friction error: push 0.77 → 0.00; ignoring CoM offset: stack 0.88 → 0.26,
  while stability itself stays ≈1.00 — the failure is centring, not tipping;
  over-estimated joint limit has identical angle error to exact and is caught
  only by the hard-stop criterion). That validates task sensitivity to
  metadata error, nothing about any real converter.
- Place/policy: XY precision is drift-compensation; sink is not fixable by a
  release-XY controller, so 3D gates mostly re-measure sink: calibrated-3D
  success on held-out stiffness is ≈0.33 for every objective and reference
  policy because interpolated/extrapolated sink alone exceeds the 25 mm gate
  in 2 of 3 held-out worlds. Report XY, raw 3D, and calibrated 3D separately
  — never a combined score.
- Objectives (simulator optimization on measured-drift surrogate): mean reward replicates the prior engine DR failure
  — it learns ≈no bias and held-out XY≤10 success rate (dimensionless proportion, higher is better) is
  0.46, no better than scripted.
  Worst-case and CVaR80 learn the compromise bias (bz≈+5.6 mm) and raise
  held-out success to 0.62 /
  0.62 with lower mean XY error,
  but cost measured-world success
  (0.69 mean-objective vs
  0.61 worst-case).
  The gate objective is the middle path: held-out
  0.59, measured-world
  0.68, lowest measured-world
  mean XY error. Sensor noise (5 mm) hurts more than action noise (3 mm) in
  every objective. Best-so-far retention removes the prior elite-mean defect
  (best candidate ever seen was the injected scripted theta, then discarded);
  here elite-mean diagnostic ≈ best-so-far, because CEM on the deterministic
  surrogate converges tightly — the retention rule matters when it doesn't.
- Gaps: no engine rerun of the new objectives (cost), no release-height
  effect (unidentified in source data), extrapolated E=2e3 world is
  log-linear extrapolation, drift assumed offset-independent (supported by
  deterministic scripted rows, not proven for all offsets), one chair/scene,
  authored masses, assumed friction/E, no ground truth, no real robot.
  This is a small CEM release controller study — not RL/VLA/sim2real.
- **ENGINE CONFIRMATION CORRECTION (2026-12-22, supersedes surrogate
  headline above):** 336 SuperDex episodes (scripted/mean/worst_case/gate
  theta_mean policies, 7 worlds incl. held-out E=1.5e4/1.5e5 and
  extrapolated E=2e3, 12 paired draws/world, same noise) reversed the
  surrogate ranking: held-out XY<=10 success rate (dimensionless
  proportion, higher better) worst_case 12/36 = 0.33 vs mean 19/36 = 0.53
  (surrogate claimed 0.62 vs 0.46); measured worlds worst_case 23/48 =
  0.48 vs mean 32/48 = 0.67; gate held-out 16/36 = 0.44. Mechanism:
  surrogate interpolated drift log-linearly in stiffness; real drift is
  not log-linear (E=1.5e4 engine drift z -3.4 mm vs surrogate -6.3 mm;
  E=2e3 -28.7 vs -16.8 mm), so the compromise bias was calibrated for a
  held-out world that does not exist. Worst-case still helps the soft
  E=5e3 world (8/12, 7.2 mm vs mean 6/12, 11.3 mm). CVaR80 not rerun
  (theta within 0.15 mm of worst_case). Corrected claim: objective
  choice is not settled; whether the soft-world trade is worth it
  depends on the real parameter value -- a measurement question.
  Full report/raw: ~/workspace/proactivity/engine-confirmation-20261222/
  (REPORT.md, summary.json, results_<policy>.json). Numbers verified
  against raw episode JSONs 2026-12-22.

## Reproduce
```
cd ~/workspace/real2sim-yardstick
python3 scripts/stage7_tasks.py
python3 -m unittest discover -s tests -v
```

