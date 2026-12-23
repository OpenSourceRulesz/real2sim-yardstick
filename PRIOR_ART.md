# Prior art — Real2Sim physics yardstick (Stage 8)

**Date:** 2026-12-22. **Status:** internal research note. Nothing published.
**Sources for this revision:** `~/workspace/yardstick/PRIOR_ART.md` and
`~/workspace/yardstick/CHATGPT_HANDOFF_PROMPT.md` (prior verified data,
~80 queries across three lanes on 2026-12-22), extended and re-checked
2026-12-22 against primary arXiv abstract pages / project pages for every
system in the table below.

**Wording rule for this document:** no novelty claims. Statements of the
form "not found" below describe the scope of the searches recorded here;
they are not claims that a thing has never been done. Non-English venues,
workshops, paywalled work, and unpublished internal evaluations of closed
systems are outside the searched scope.

## The question this yardstick asks

Same real scene/objects, run through multiple real-to-sim systems, scored
against independently measured ground truth: absolute scale/placement/settle
error (mm), mass error (kg / %), friction error, and planner/policy outcome
analysed against those parameter errors.

## Summary of what the cited sources establish

Each component of that question is precedented in at least one source
below:

- Same scenes through multiple systems, geometry/settle scored:
  RoboSimReady, RISC-3D, SimNet++, Real2Sim-bench.
- Mass error against published/measured object mass: RoboSimReady (YCB
  track), ProjectSim (YCB, 60 objects), Scalable Real2Sim (torque-based
  identification).
- Measured friction/restitution/stiffness as benchmark inputs, engines
  scored against mocap: GAUGE.
- Physics fitted from measured interaction, held-out motion error in mm:
  PokeBot, PhysTwin, TwinScaler (identification from demonstrations).
- Sim-vs-real policy-score correlation: PolaRiS (r ≈ 0.90), SimFoundry
  (r = 0.911), Real2Sim-Eval (soft-body, r ≈ 0.90–0.94 per task as
  reported in secondary summary — see flag), ProjectSim (r = 0.90
  authored vs 0.51 default reconstruction).
- Part-level physics typing (rigid/rod/shell/volume in one object):
  USDCraft v2.

In the searches recorded here, the full conjunction — same measured room,
multiple current converters including closed commercial ones, absolute
mm/kg/friction errors against independent measurements, settle
displacement, and planner/policy outcome analysed against those errors —
was not found as a single published study. That is a statement about this
search, and the individual pieces above must be cited and differentiated
from in any write-up.

## Table per source

| System | Title | Date | Primary URL | Input | Output | Physical properties: measured / inferred | Evaluation metrics | Real-robot validation? | What it does not test (per sources checked) |
|---|---|---|---|---|---|---|---|---|---|
| RoboSimReady | RoboSimReady: Can Coding Agents Construct Simulation from Real Observation for Robot Interaction? | 2026-12-01 (arXiv v1) | https://arxiv.org/abs/2612.00957v1 | Real observations: 100 rooms, 105 objects, 120 robot episodes (three tracks) | Sims built by six coding agents in MuJoCo + Isaac Sim | Mass scored against published YCB masses (30 objects); other physics agent-assigned. No measured friction ground truth | Readiness gates (load, 3 s at-rest ≤5 mm penetration, 5 cm drop-stable, plausible mass), geometry Chamfer / F@5 mm, relative mass error, rest drift (mm), grasp/articulation/replay tests; best composite 43/100 | Robot interaction tests are in-simulation against recorded episodes; no new real-robot trials reported in sources checked | Unit of comparison is coding agents, not converters; private-object mass has no ground truth; friction not scored; planner success not regressed on mm/kg errors |
| SimNet++ | SimNet++: From Real Captures to Physically Interactive Worlds | 2026-12-08 | https://arxiv.org/abs/2612.13621 | All 1,006 ScanNet++ scenes (calibrated multi-view captures) | Editable part-based scene programs / interactive twins; 189k instances, 277k parts, 224,147 movable joints (as reported) | Instance/part/articulation/material annotations; density/mass/friction inferred, not measured | Same 9 validation scenes vs other methods: object Chamfer 2.03 cm vs 2.88–18.58 cm, penetration 0.62%; stability cohorts vs ProcTHOR/SAGE/SceneSmith | Policy check in simulation (MolmoBot mobile picking, ~180 episodes / 35 scenes, secondary summary); no paired real-robot validation in sources checked | Mass/friction accuracy vs measurement; commercial converters; planner outcome tied to parameter errors |
| GAUGE | GAUGE: A Measurement-Grounded Benchmark for Physical Fidelity in Simulation Engines and Video World Models | 2026-08-06 | https://arxiv.org/abs/2608.05948 | 22 controlled task families, ~1,560 mocap trials (rigid, cable, textile, volumetric deformable) | Benchmark scores for Isaac Sim, Genesis, Newton (14 families) and 6 image-to-video models (5 rigid tasks) | **Measured independently and fed in:** friction/restitution (inclined-plane/collision tests), textile tensile/shear/bending stiffness, Young's modulus / Poisson ratio | Generalized trajectory errors vs mocap; physical-law consistency and parameter stability for video models; no engine uniformly faithful; largest discrepancies in impulsive contact, rapid textile motion, volumetric deformation | No robot; physical experiments with mocap ground truth | Converters estimating parameters — parameters are given, engines are measured; scene reconstruction; policy outcomes |
| RISC-3D | RISC-3D: Reconstructing Interactive 3D Scenes from Real-World Captures | 2026-12-11 (AAAI 2027, per arXiv comments) | https://arxiv.org/abs/2612.18343 | Metric-scale multi-room 3DGS captures; 7 self-captured multi-room scenes | Interactive simulation scenes (MJCF/USD claimed) with rigid/articulated/background roles | Mass/friction are VLM priors, never scored against measurement | Vs Code-as-Room, SceneGen, HoloScene, SimRecon on same scenes: 83% objects matched, mean translation error 5.29 cm, dimension error 12.8% (baselines 16–75% match, 132–279 cm); penetration 2.2 mm; 98.1% stable vs 21.7–61.9% | π0.5 fine-tuned in-scene: 60% real success reported, explicitly non-comparative | Mass/friction error; pose ground truth is manual annotation, not tape/laser; planner-vs-error analysis |
| SimFoundry | SimFoundry: Modular and Automated Scene Generation for Policy Learning and Evaluation | 2026-06-26 (v1; v4 2026-08-05) | https://arxiv.org/abs/2606.28276 | Single real-world video | Sim-ready digital twin plus object/scene/task "digital cousins" (affordance-preserving variants); rigid + articulated objects, physics annotations | Physics annotations generated by pipeline; parameter provenance (measured vs default vs inferred per property) **not verified in this pass** | 12 reconstruction scenes: zero-shot F1 0.81–0.92, 0.93–0.99 with ~3 min/object tuning; 7 tasks × 5 policy architectures: mean Pearson r = 0.911 sim-vs-real, mean max ranking violation 0.018 | Yes — paired real-world policy performance is the correlation target | Absolute mm/kg/friction parameter error vs measurement; multiple converters on one measured room; error-to-outcome attribution |
| ProjectSim (Kaedim) | Measuring Asset and Scene Reconstruction Effects in Real-to-Sim Robot Evaluation | Oct 2026 (arXiv:2610.00731; exact v1 submission date not re-verified in this pass; captures 2026-08-31, harness commit 2026-10-02) | https://arxiv.org/html/2610.00731v2 | Photos/video of one bimanual (I2RT YAM) cell; separately 60 YCB objects, 6 NeRF2Physics surfaces | Two reconstructions of the same cell: authored physics vs engine-default; per-object mass/friction estimates in the object study | Authored vs default physics (cell); mass/friction estimated and scored vs scale/catalog ground truth (object study) | Cell: sim-vs-real score correlation r = 0.90 vs 0.51, mean score error 6.97 vs 17.54 points. Objects: mass MnRE 0.761 (best baseline 0.654, density×volume 0.528); friction MnRE 0.833 on 6 surfaces | Yes — 200 real trials graded by Robocurve (third party, paid by Kaedim; disclosed in paper), 400 simulated | Per-axis attribution (geometry+physics+scene bundled in cell comparison); scene-converter comparison; friction beyond n = 6 surfaces |
| PolaRiS | PolaRiS: Scalable Real-to-Sim Evaluations for Generalist Robot Policies | 2025-12-18 (v1; v2 2025-12-30) | https://arxiv.org/abs/2512.16881 | Short (2–5 min) video scans of real scenes | Interactive Isaac Sim environments: 2D Gaussian-splat rendering + extracted collision mesh; sim co-training recipe | Object physics reported as Isaac Sim defaults in prior check (not re-verified line-by-line in this pass); no measured mass/friction | Paired sim/real evaluations (DROID Franka, 6 paired environments in secondary summary): average Pearson r = 0.90; r = 0.98 vs RoboArena scores | Yes — real DROID evaluations are the correlation target; note policies are lightly sim-co-finetuned before evaluation | Parameter accuracy (mm/kg/friction); converter-vs-converter comparison; rigid tabletop scope only |
| PhysTwin | PhysTwin: Physics-Informed Reconstruction and Simulation of Deformable Objects from Videos | 2025-03-23 (ICCV 2025) | https://arxiv.org/abs/2503.17973v1 | Sparse RGB-D videos of human interaction with deformable objects (3 RealSense-D455; 22 scenarios) | Spring-mass digital twin + Gaussian-splat appearance; real-time interactive simulation | Per-spring stiffness and spring threshold **fitted** to tracked interaction video; not independently measured material constants | Reconstruction / future-prediction / generalization vs baselines (GS-Dynamics, Spring-Gaus): Chamfer distance, tracking error, PSNR/SSIM/LPIPS (e.g. CD 0.013 vs 0.029, IoU 72.18% vs 63.4% on generalization, secondary summary) | No robot in PhysTwin itself; human-interaction videos | Absolute mass/friction/stiffness error vs instruments; room/scene conversion; policy outcomes |
| Real2Sim-Eval | Real-to-Sim Robot Policy Evaluation with Gaussian Splatting Simulation of Soft-Body Interactions | 2025-11-06 (v1; v2 2025-11-10; ICRA 2026 per secondary summary) | https://arxiv.org/html/2511.04665 | Real-world videos of soft-body tasks (plush packing, rope routing, T-block pushing) | PhysTwin-based soft-body twins in a Gaussian-splatting simulator, Gym-style interface | Spring-mass parameters fitted from interaction video (via PhysTwin); appearance and dynamics both reconstructed | Sim-vs-real success correlation across ACT / Diffusion Policy / SmolVLA / π0; per-task r = 0.944 / 0.901 / 0.915 in a secondary summary — **flagged: not re-verified against the paper's tables in this pass** | Yes — matched initial states in sim and on the real robot | Converter comparison; measured parameter error; rigid room scenes; training-data value (evaluation only) |
| USDCraft v2 | USDCraft v2: Self-Improving Physics-Typed Programmatic Modeling of Everyday Objects for Simulation | 2026-12-02 | https://arxiv.org/abs/2612.03411v1 | Photographs / prompts for everyday objects (DailyAct: 60 objects) | OpenUSD assets for Isaac Sim; executable part programs, each part typed rigid / rod / shell / volume (+ fluid claimed in table), joined by couplings | Solver/material parameters authored by coding agent + stability rules from material/geometry; not measured from the physical objects | DailyAct stability and action success: deformable action success 90.0% vs 50.1% prior, stability 98.1% (prior-recorded; abstract confirms direction, exact table values not re-verified in this pass); self-improvement 64.4→76.4% unseen (prior-recorded) | Policies trained in sim on generated objects transferred to a real robot (abstract); 65–85% towel/rope/USB success prior-recorded, **flagged unverified in this pass** | Measured-room conversion; mass/friction/stiffness error vs the photographed objects; gripper-geometry sensitivity (authors' stated limitation) |
| PokeBot | PokeBot: Physics-Ready Digital Twins from a Phone and a Poke | 2026-12-15 | https://arxiv.org/abs/2612.25144 | Human pokes with a US$20 single-axis force probe + phone/tablet RGB + LiDAR | Simulator assets/scenes with fitted mass distribution, friction maps, joint damping | **Fitted from measured force + tracked motion** (system identification); no independent scale/tribometer ground truth for the fitted parameters | 404 held-out pokes, 35 objects/parts (21 in 3 scanned scenes): median motion-prediction error 20.4 mm vs 51.9–61.6 mm VLM guesses, 63.0 mm asset library; 129 robot rollouts | Yes — robot rollouts reported (incl. force-planned push/lift demos) | Absolute kg mass / μ friction error; deformables; converter-vs-converter (single system vs guess baselines); tracking accuracy vs independent ground truth |
| TwinScaler | TwinScaler: Scaling Up Real-world Robot Demonstrations via Automated Digital Twin Reconstruction, Identification, and Simulation | 2026-11-30 | https://arxiv.org/abs/2611.41005 (URL as cited in secondary sources; abstract verified via Microsoft Research listing) | Real robot demonstrations (multi-view), no additional scans; 10 demos/task scaled to 300 synthetic trajectories/task | Calibrated digital twins + synthetic training trajectories | Physical parameter **identification** from demonstrations (abstract-level); which parameters, and identification error vs measurement, **not verified in this pass** | Absolute success-rate gains +35.39% sim / +39.06% real (in- + out-of-distribution) from scaled synthetic data; sim/real policy-performance correlation claimed in abstract | Yes — real-world task evaluation of policies trained with scaled data | Parameter error in mm/kg/μ vs instruments (as far as abstract shows); converter comparison; whole-room scenes |
| Scalable Real2Sim | Scalable Real2Sim: Physics-Aware Asset Generation Via Robotic Pick-and-Place Setups | 2025-03-01 (v1; v2 2025-04-01; IROS 2025) | https://arxiv.org/abs/2503.00370v1 | Robot pick-and-place: joint torque sensors + external RGB-D camera; objects in bins | Simulation-ready object assets: visual mesh, convex collision geometry, inertial parameters | **Identified from torque sensing:** mass, centre of mass, rotational inertia. No friction identification | Geometry Chamfer 0.80–5.58 mm on selected YCB objects; inertial ID over 8 configurations × 3 trials: mass error 1.34 ± 0.21%, CoM 2.15 ± 1.20%, inertia tensor 42.35 ± 15.64% | Yes — the pipeline itself is a real robot; assets validated in simulation pushing tasks | Friction; scene/room conversion; appearance-only estimation (requires robot handling + torque sensing); deformables |
| Real2Sim-bench | "Real2Sim benchmark" (Momentum Research Labs) — **no arXiv paper located in this search; title/author list unverified** | First reported 2026-11-05/06 (secondary); constructions 2026-11-09→12 for one cohort, scored through 2026-11-13 (site) | https://www.real2sim.bot/index.html | Recorded DROID episodes: 10 episodes, same Franka Panda + camera rig; 3 timestamped videos, stereo calibration, joint/gripper commands, task instruction | Frozen simulations built by coding agents (raw vs RoboSimStudio harness); 140 task/model/harness combinations listed on site | Physics whatever the agent authors; no measured mass/friction ground truth in the published methodology | Four equally weighted metrics: visual fidelity (1 − mean LPIPS), semantic fidelity (DINOv2 cosine), open-loop replay outcome (reviewed, 0/1), closed-loop π0.5-DROID success (0/1). Secondary summary: replay succeeded 32/60, closed-loop 0 in first cohort | No — replay and policy rollouts are in simulation against recordings | Parameter error (mm/kg/μ); measured ground truth; converters (agents are the unit); single-reviewer replay scoring, reviewer knew model/harness (site's own disclosure); peer review status unknown |

## Additional precedents carried from the prior check (not re-verified in this pass)

From `~/workspace/yardstick/PRIOR_ART.md` (2026-12-22, three-lane search).
Treat numbers as prior-recorded until re-checked against primaries:

- **SceneRig** (arXiv:2610.28585, Oct 2026): same workspace, SceneRig vs
  SimFoundry — placement OSPA@5 2.4 cm, stability 100% vs 98.8%, policy
  outcome agreement with real 69% vs 54%, replay 80% vs 36%. Shared
  physics settings in both arms, so it isolates reconstruction, not
  converter-assigned mass/friction.
- **SIMPLER** (2024–): sim/real policy ranking r = 0.924 reported.
- **Object-level measured physics:** YCB (2015; measured mass/dimensions,
  no friction); NeRF2Physics (CVPR 2024; mass APE 1.061 / MnRE 0.552 on
  ABO-500 catalog metadata, friction APE 0.360 on n = 6 fabric-pad
  surfaces); PhysGS (arXiv:2511.18570; mass APE 0.819, friction APE 0.365,
  same n = 6); UniPhys-Bench (arXiv:2607.13586; friction MAE 0.062, mass
  MnRE 0.663 vs human-verified annotation); SnapPhysics (Sep 2026;
  scene-level per-object mass vs ground truth, friction output unscored);
  IPE/IPE-Real (arXiv:2612.06280; instrument-measured
  density/friction/stiffness); METRIC-GS (arXiv:2611.06020; image-only
  scene scale error 16.6% mean vs laser ground truth).
- **Named Dec-2026 systems with no measured-error publication found in
  that search:** Proxima-1, HiFiScenes, R2S2R, Atlas/Martel, Lyte,
  SpatialVerse, Narcissus, RobotArena∞, RoboUniverse-10K, SceneAgent.
  Real2SimLab (arXiv:2611.34849, Nov 2026) connects 47 agents + 5 methods
  to 6 benchmarks and explicitly leaves systematic comparison to future
  work.
- **Older partial patterns (2020–2025):** Kadian/Habitat sim2real
  predictivity, RoboTHOR, ARKitScenes (laser geometry ground truth, no
  physics), ReplicaCAD/BEHAVIOR (authored physics), Ditto, RoboGen,
  RialTo, SplatSim, RoboTwin.

## Unverified / flagged items in this revision

1. **Real2Sim-bench** — primary source is a project website, not a paper
   found in this search. Authors, venue, and peer-review status
   unverified. Cohort numbers (32/60 replay, 0 closed-loop) are from a
   secondary summary; the site's methodology section was checked.
2. **TwinScaler** — verified at abstract level only. Identification
   method, parameters identified, and any parameter-error reporting are
   unverified.
3. **SimFoundry** — physics-annotation provenance per property
   unverified; F1 and correlation numbers are from the abstract.
4. **ProjectSim** — exact arXiv v1 submission date not re-verified;
   mass/friction MnRE values are prior-recorded (cell r values were
   corroborated by an independent recomputation from released per-trial
   data).
5. **USDCraft v2** — DailyAct table values and real-robot percentages
   prior-recorded; abstract confirms the claims' direction only.
6. **Real2Sim-Eval** — per-task correlation values from a secondary
   summary, not the paper's tables.
7. **PolaRiS** — "Isaac Sim default physics" is prior-recorded, not
   re-verified line-by-line.
8. **PhysTwin** — metric examples from a secondary summary.

## What this means for the yardstick (differentiation, stated precisely)

- RoboSimReady and Real2Sim-bench already benchmark **coding agents**
  building sims from observations, with readiness/geometry/mass gates
  (RoboSimReady) and visual/semantic/replay/policy scores
  (Real2Sim-bench). A yardstick whose unit is agents would overlap both.
- RISC-3D and SimNet++ already compare **reconstruction methods** on
  shared scenes for geometry/penetration/stability, with mass/friction
  inferred and unscored.
- GAUGE already measures **engines** given measured parameters.
- PokeBot, PhysTwin, TwinScaler, Scalable Real2Sim already **fit/identify**
  physics from measured interaction, scored on motion or policy outcome,
  not on absolute parameter error against instruments (Scalable Real2Sim
  excepted for mass/CoM/inertia).
- PolaRiS, SimFoundry, Real2Sim-Eval, ProjectSim already establish
  **sim-vs-real policy correlation** for their own pipelines.

The yardstick's remaining differentiation, as scoped in this project, is
the combination: converters (including closed commercial ones, if terms
permit — see `LICENSE_AUDIT.md`) as the unit of comparison, absolute
parameter errors against independent measurements (with measured friction
the thinnest slice in the sources above: n = 6 surfaces in the
NeRF2Physics-lineage work, unscored elsewhere), and planner/policy
outcome analysed against those errors. Whether that combination is
sufficient differentiation is a judgement call, not a novelty claim.
