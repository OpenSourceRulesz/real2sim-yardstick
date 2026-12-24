# Real2Sim Yardstick — full repo analysis (2026-12-24)

Public repo: https://github.com/OpenSourceRulesz/real2sim-yardstick
Head commit analysed: `6be9210` (claims tightened and grasp ablation
added 2026-12-24 after external ChatGPT/Gemini review). 32/32 tests.

## High level first

**What this is:** an independent evaluator ("yardstick") for
Real2Sim systems — software that turns photos/video of a real room
into a simulator scene with objects and physics. Instead of building
another converter, the project asks: how wrong are the geometry and
physics, which fields are measured vs guessed vs missing, and do the
errors change what a robot does? No single score, no leaderboard, no
novelty claims.

**Headline result:** on one hand-measured desk, the open SimFoundry
converter — **modified/patched configuration** (VLM overridden to
gemini-3.5-flash + whitelist patch, shipped image model on paid
billing) — found all 4 items, but all sorted bounding-box dimensions
were too large for these four items, the bottle-to-box span was
about 20% longer in this capture (cause unknown, not yet evidence of
a general scale error), and the full reconstructed scene flipped a
fixed open-loop coordinate grasp plan from 8/8 to 0/8 in this
deterministic, simulation-only setup (eight starting poses, not a
success-rate estimate; ablation below isolates placement as the
factor that carries the failure). One desk, one capture, one run —
a bounded audit, not a general converter-accuracy finding.

**Final thought up front:** the strongest asset is not any single
number; it is the chain — measured ground truth → frozen converter
output → exact errors → task consequence — with every weak link
labelled. The weakest point is breadth: one capture, one converter
run, no friction/CoM ground truth, no real robot. It is a credible
small contribution and a reusable protocol, not yet a benchmark.

## What was done, in order

### 1. Evaluator first (Stages 0–2, 2026-12-22)
- Feasibility audit, canonical schema with provenance labels
  (measured / computed / estimated / templated / authored / unknown),
  17 independent checks, no combined score.
- Synthetic ground-truth scene: 79 pass / 0 fail. All **15/15
  injected defects detected** in their intended checks (wrong scale,
  wrong mass, missing/zero inertia, penetration, floating, merged
  object, templated friction, unstable stack, …). That describes the
  evaluator's synthetic checks; it does not establish that the checks
  catch every important defect in real converter outputs.
- Honest boundary recorded: settle/push/drop/stack checks are
  analytic reference checks, not engine contact measurements.

### 2. Released-asset pilots — validity, not accuracy (Stages 3, 6)
No ground truth exists for other people's rooms, so these score
structure/provenance, never accuracy.
- **R2S2R** (InSpatio, open): 2 object packages, per object
  6 pass / 9 unknown / 1 warn / 0 fail; re-run **byte-identical
  24/24 files**, quickstart eval 2/2. Confirmed defects: floorless
  MJCF (free-falls alone); static friction + restitution present in
  catalog/USD but **lost in MJCF export** for every object;
  appearance reduced to base colour.
- **R2S2R catalog sample** (n=1,218): mass documented-measured for
  only **22/1,218**; 1,196 unstated, no mass_source field; CoM/inertia
  absent from catalog; only 87 unique (static, dynamic, restitution)
  triples, top triple ×442 — consistent with material-class
  templating (suspected, labelled as such).
- **HiFiScenes scene_132** (smallest/atypical of 179): 446 part
  records, 19 rigid groups, **0/19 bodies enabled, 0 joints, CoM
  −inf / zero inertia 19/19**, mass clamps 11/19 (8×0.6 kg floor,
  3×48 kg cap incl. a 48 kg chair), material bound to only 292/446
  records, `has_rigid_body` 141/446 vs 19 real groups, 44.4 mm
  floor-datum discrepancy (not measured penetration). Suspected:
  mass ≈42 kg/m³ × bounding-box volume.

### 3. Same-engine controls — catching our own errors (Stage 5, 7)
- Chair settle: Genesis convex hull floats **+9.52 mm**; SuperDex
  tri-mesh +0.36 mm. The earlier "hybrid soft cushion settles
  better" claim was **wrong** — same-engine rigid control settles
  +0.36 mm, hybrid +0.70 mm at every stiffness. Gain was contact
  representation, not softness. Softness matters under load:
  cushion compression 16.5/7.6/4.2% across stiffness vs 3.4%
  rigid penetration floor. Whole-object deformable swings
  −87.3/−21.6/+29.2 mm — guess-dominated.
- Canvas bag: deformable contains contents; rigid same-geometry
  expels them (46.8–247.5 mm shifts) — a collision/SDF artifact of
  the open shell, not stiffness evidence. Earlier brick comparison
  conflated geometry + softness; corrected.
- Policy objectives: surrogate said worst-case/CVaR80 held-out
  0.62 vs mean-reward 0.46; **engine confirmation reversed it**
  (336 episodes: worst-case 12/36 = 0.33 vs mean 19/36 = 0.53).
  Surrogate interpolated drift log-linearly; real drift does not.
  Recorded as a correction, not buried.

### 4. Ground truth — the measured desk (2026-12-23)
Dallas measured desk + keyboard, full bottle, hat, box with contents
(tape dims, scale masses, long-axis positions with uncertainty;
sideways positions photo-estimated/provisional, never scored;
friction/CoM/inertia/restitution unknown). One 101.9 s orbit video,
capture passed, no reshoot. YCB 5-object published reference also
built (mass/dims only; friction unknown for all five).

### 5. Converter attempts on the desk video
- **COLMAP** (CPU): 36/51 frames registered, 1,880 sparse points,
  scale-free, no objects/physics. No accuracy score claimed —
  scoring via ground-truth positions would be circular.
- **RoboSimStudio**: agent-assisted authoring, **not** automatic
  conversion. Blind condition A (video only, keyboard product prior
  disclosed): desk dims within 24.7/16.7/9.3 mm, keyboard/bottle
  geometry within ~6 mm, masses −20% to +41%, long-axis centres
  within 26 mm, hat/box worst. Condition B (ground truth supplied)
  errors 0 by construction — compilation check only.
- **SimFoundry** (automatic converter, RunPod): first pod failed
  stage 5 with empty log (~$1.59, cause unknown); retry on preserved
  volume hit free-tier Gemini image quota limit 0; Dallas added $10
  paid Gemini billing; resume completed stages 5–12. Modified Gemini
  configuration labelled everywhere (VLM overridden to
  gemini-3.5-flash + whitelist patch; shipped image model).
  Raw output frozen/hashed before scoring; ground truth never given
  to construction.

### 6. SimFoundry score — exact results (one capture)
- **Separation:** 4/4 scored items found, robot arm separated as
  excluded clutter, desk not an object, no merges/splits.
- **Dimensions** (all sorted bounding-box dimensions too large for
  these four items; sorted error magnitudes, axis assignment not
  established):
  keyboard +45.9/+18.3/+24.6 mm; cap +71.1/+23.8/+114.7 mm
  (rigid cap 172 mm tall vs 57 mm measured — labelled deformable
  hard case); box +30.1/+30.8/+2.3 mm; bottle +18.4/+6.4/+5.8 mm.
  Sorted comparison shows size mismatch, not which axis/feature.
- **Mass:** keyboard 0.75 vs 0.8845 kg (−15%), cap 0.10 vs
  0.0567 kg (+76%), box 0.22 vs 0.1673 kg (+32%), bottle 0.54 vs
  0.5625 kg (−4%).
- **Layout:** order correct (bottle → keyboard → cap → box);
  spacings stretched +41/+56/+28 mm; **about 20% longer
  bottle-to-box span in this capture** (754 vs 629 mm), beyond tape
  reporting-resolution uncertainties (15–24 mm RSS; those are lower
  bounds on true uncertainty — repeats/instrument accuracy not
  measured). Not yet evidence of a general scale error. Cause
  undetermined — scale/detection-box/bbox-padding
  are hypotheses. Sideways provisional/unscored. No ~13 mm error
  exists; ±12.7 mm is ground-truth uncertainty (keyboard centre,
  bottle height; hat uncertainties separate: footprint ±12.7 mm,
  height ±3.2 mm, centre ±19 mm).
- **Stage 13 USD:** segfaulted headless (Isaac RTX plugin on driver
  595); completed under labelled modified headless config. USD =
  URDF exactly (identities 5/5, mass/inertia preserved, metres/Z-up,
  same overestimates). Format consistency only.
- **Stage 14 assembly:** settled 100 steps, vision disabled, Franka
  added by assembly, desk surface absent — not a ready manipulation
  environment. Same +20% span; cap/arm shifted ~15–18 mm settling.
  Collision geometry and friction not independently validated.
- **Render:** Isaac Sim 5.1 RTX crashed (driver 595 vs validated
  580); Isaac Sim 6.2 rendered frozen geometry/poses with
  render-only colours. Visualization only, not physics validation.
- **Cost/cleanup:** ~$7.39 RunPod (under $8.50 cap) + Gemini calls
  from $10 credit. Outputs hash-verified locally, then all pods +
  280 GB volume deleted; billing verified stopped (0 pods/volumes).
  Raw bundles/videos gitignored, local only.

### 7. Grasp test — error-to-task (2026-12-24, sim-only)
Same MuJoCo gantry/controller/physics/desk surface added to both
worlds; identical fixed **open-loop coordinate plan** (grasp
coordinates from measured box centre, no perception/feedback; place
at target), 8 starting poses each. **8/8 versus 0/8 in this
deterministic, simulation-only setup** — eight tested starting
poses, not a general success-rate estimate:
- Measured layout: **8/8**, placement error 0.0 mm.
- Reconstructed layout: **0/8** — the full reconstructed scene
  caused this fixed plan to fail. Grasp point 129 mm from actual box
  centre (126 mm long-axis + 29 mm sideways, sideways reference
  provisional), gripper descends onto oversized rigid cap,
  palm/finger collision every trial, box never moves. Do not
  attribute the failure to layout stretch alone.
- **Cause-isolation ablation** (`GRASP_ABLATION_20261224.md`,
  geometry × pose crossed, same robot/controller/physics/desk/
  starting poses, exact success rule + trial-level outcomes):
  GT geometry + reconstructed poses **0/8**; reconstructed geometry
  + GT poses **8/8** (placement error 4.0 mm); reconstructed scene
  with cap removed still **0/8**. Failure follows placement in this
  setup; cap collision accompanies, not causes, the miss; oversized
  geometry alone did not flip this plan. Layout and contact are now
  separated, within this one deterministic setup.
Primitive geometry. Closed-loop/visual servoing could recover.
No real-robot claim. Staged outputs and the render demonstrate
assembly/visualization of frozen geometry and poses; they do not
validate collision geometry, friction, or physical accuracy.

### 8. Prior art / licences
13 systems tabled (RoboSimReady, RISC-3D, ProjectSim, PokeBot,
SimNet++, GAUGE, PhysTwin, …). Verdict: **partially occupied**.
Scope: the sources actually checked in that sweep (~80 queries,
three lanes) — not exhaustive; non-English, workshop, or internal
evaluations could exist. Pieces exist; among sources checked, no
single work combines same
measured room × multiple current converters incl. closed commercial
× absolute mm/kg/friction errors × settle displacement × planner
outcome analysed against those errors. Search-scope wording only —
not a novelty claim. Commercial systems (Proxima, Vega, Martel,
Atlas) not tested; Proxima last, not approved.

## Final thoughts — pros / cons / limits

**Pros**
- End-to-end chain nobody can hand-wave: measured desk → frozen
  output → exact mm/kg errors → task outcome flip, all public.
- Self-correction is in the record (hybrid settle, policy reversal,
  bag control) — controls reversed our own headlines twice. That is
  the credibility asset.
- Provenance discipline: measured/estimated/templated/unknown never
  blurred; friction never inferred from video; no combined score.
- Lightweight evaluator, modest spend: ~$7.39 cloud + $10 API
  credit, evaluator stdlib-only, 32/32 tests, hashes on frozen
  artifacts. Not "cheap and reproducible" without qualification:
  the full SimFoundry run used cloud compute, paid model calls, and
  a modified/patched configuration, and the raw frozen bundles are
  **not in the public git repo** (gitignored, local only) — results
  and evaluator checks are reproducible only to the extent the
  needed inputs/outputs are available; the repo alone cannot rerun
  the converter or re-derive the score from raw output.
- Defensible claims are tight and citable: separation clean, all
  sorted bbox dimensions too large for these four items, about 20%
  longer bottle-to-box span in this capture, fixed open-loop
  coordinate plan flips 8/8 → 0/8 in this deterministic sim setup
  with placement isolated as the carrying factor.

**Cons / limits**
- Breadth: one desk, one capture, one converter run, modified
  config. Nothing generalises yet; typicality unknown.
- Physics half unscored: friction/CoM/inertia/restitution/material
  have no ground truth anywhere in the repo.
- Grasp test is primitive + open-loop + deterministic; 8/8 vs 0/8
  is one plan's fate, not a rate. Sideways reference provisional.
- Cause of the 20% stretch undetermined; sorted-bbox errors hide
  which axis/feature failed.
- No second converter on the same capture (Proxima pending), no
  second scene, no real robot, no closed-loop recovery test.
- Raw bundles/videos not in git (size/privacy), so full reproduction
  needs local artifacts; repo alone reproduces evaluator + reports.

**What would strengthen it most — ranking disputed, both views
recorded:** ChatGPT ranked (1) grasp cause-isolation ablation
before a second capture (now done: placement carries the failure),
then (2) a second capture chosen to test the suspected stretch;
Gemini ranked a second capture ahead of the ablation. That ordering
conflict is unresolved by argument; with the ablation done, the
targeted second capture is the next candidate under either ranking.
A second converter on the same capture (Proxima) answers a different
question — whether another system makes different errors on this one
scene. Then: friction/CoM ground truth on the same items
(incline/balance tests) to score the physics half; closed-loop grasp
variant to bound recovery. Until then: solid bounded audit +
reusable protocol, honestly labelled.

---

## Paste this to ChatGPT

Here's our public repo, check it out:
https://github.com/OpenSourceRulesz/real2sim-yardstick

High level: we built an independent Real2Sim evaluator (not another
converter), measured a real desk by hand (tape dims, scale masses,
long-axis positions; sideways provisional, friction/CoM unknown),
ran the open SimFoundry converter on one orbit video (modified
Gemini config, labelled), froze/hashed the output before scoring.

Results: separation 4/4, no merges/splits; all sorted bbox
dimensions too large for these four items (keyboard +46/+18/+25 mm, rigid cap
+71/+24/+115 mm vs 57 mm measured height, box +30/+31/+2 mm,
bottle +18/+6/+6 mm); mass −15%/+76%/+32%/−4%; layout order
correct but about 20% longer bottle-to-box span in this capture
(754 vs 629 mm, cause undetermined, not yet general scale evidence). Stage 13 USD = URDF exactly under labelled headless
config; Stage 14 assembly settled, same span, desk surface absent,
Franka added by assembly. Isaac 6.2 RTX render = visualization of
frozen geometry/poses only. Local MuJoCo grasp test, identical
open-loop plan both worlds: measured layout 8/8, reconstructed
0/8 in this deterministic sim-only setup (grasp point 129 mm off
incl. 29 mm sideways vs provisional reference, collides with
oversized cap), primitive geometry. Ablation: GT geometry +
reconstructed poses 0/8, reconstructed geometry + GT poses 8/8,
cap removed still 0/8 — failure follows placement, cap collision
accompanies not causes.

Also in repo: evaluator with 15/15 injected defects detected in
synthetic checks (not proof it catches every real-output defect),
R2S2R pilot (byte-identical rerun; static friction/restitution lost
in MJCF export; catalog mass documented-measured 22/1,218),
HiFiScenes pilot (0/19 bodies enabled, zero inertia 19/19),
same-engine controls that reversed two of our own headlines,
RoboSimStudio agent-authoring A/B, prior-art table (partially
occupied, no novelty claim). Spend ~$7.39 RunPod + Gemini credit;
pods/volume deleted, billing stopped.

What do you think? Audit our claims: anything too strong, any
methodology hole, what is the single most valuable next experiment
(second capture, Proxima same-capture, friction/CoM ground truth,
or closed-loop grasp), and is this contribution-shaped for a
one-person team or are we fooling ourselves?
