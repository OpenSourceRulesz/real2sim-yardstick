# ChatGPT update prompt — Real2Sim yardstick (2026-12-23)

Copy everything inside the block below and paste it to ChatGPT. All notes are inside the prompt.

```text
You are checking the work of another AI (Muse) on Dallas Sellers' Real2Sim
physics-yardstick project. Be critical: find errors, overclaims, missing
prior art, and weak methodology. Do not be polite about mistakes. Dallas is
a student; explain high level first, then detail.

PROJECT IN ONE PARAGRAPH
Independent evaluator for reconstructed simulation worlds (Real2Sim
converters): how accurately do systems reconstruct geometry/physics, and
which errors affect simulated robot behavior? Not another converter. No
novelty claims. Contribution framing: evaluator + error-to-task analysis,
with HiFiScenes, R2S2R, chair, bag, policy as case studies. Private repo:
github.com/OpenSourceRulesz/real2sim-yardstick (you cannot access it; all
needed facts are in this prompt).

WHAT WAS DONE BEFORE TODAY (Stages 0-8, Dec 22)
- Evaluator built first: canonical schema, provenance labels
  (measured/computed/estimated/templated/authored/unknown), 17 independent
  checks, no combined score, failure-cause classification. Detected all 15
  deliberately injected defects (wrong scale/mass, missing/zero inertia,
  invalid CoM, penetration, floating, bad joint, wrong/missing collision,
  merged object, templated friction, invalid restitution, bad schema,
  unstable stack). Good synthetic scene 79 pass / 0 fail.
- R2S2R pilot: quickstart eval 2/2 CPU, byte-identical rerun 24/24 files.
  Confirmed defect: static friction + restitution present in source
  catalog/USD but lost in MJCF export (exporter reads only dynamic
  friction). Catalog-wide: mass documented-measured only 22/1,218, contact
  estimated 272/1,218, 24 unique static friction values, 87 unique contact
  triples, CoM/inertia absent from catalog.
- HiFiScenes scene_132 pilot: 446 part records, 19 rigid groups, 0/19
  bodies enabled, 0 joints, CoM -inf / zero inertia 19/19, mass clamps
  11/19 (formula ~42 kg/m3 x bbox volume, 0.6 kg floor, 48 kg cap),
  one global friction, hull float +9.52 mm in Genesis vs +0.36 mm
  same-object tri-mesh in SuperDex (collider artifact, not softness).
- Chair/bag controls: hybrid rigid-frame+soft-cushion settle +0.70 mm at
  every stiffness; rigid-cushion control +0.71 mm proves settle is
  frame/contact. Softness shows under load: cushion compression
  16.5/7.6/4.2% across E=5e3/5e4/5e5 vs rigid 3.4% penetration floor.
  Bag same-geometry rigid vs deformable: rigid open shell expels contents
  (collision artifact), deformable contains at every E.
- Policy: tiny CEM release controller (not RL/VLA/sim2real). Surrogate
  claimed worst-case reward fixes domain-randomization failure (held-out
  0.62 vs mean 0.46); engine confirmation (336 SuperDex episodes) REVERSED
  it: worst-case held-out 12/36=0.33 vs mean 19/36=0.53. Surrogate drift
  interpolation was the defect.
- Prior art checked (RoboSimReady, SimNet++, GAUGE, RISC-3D, SimFoundry,
  ProjectSim, PolaRiS, PhysTwin, USDCraft v2, PokeBot, TwinScaler,
  Scalable Real2Sim, Real2Sim-bench): lane partially occupied; conjunction
  (same measured room x current converters incl. closed x mm/kg/friction
  errors x settle x planner-vs-error) not found in searched sources.
  No novelty claim made.

TODAY (Dec 23): GROUND-TRUTH CORNER DONE
Dallas measured his own desk items (tape + scale, notebook photo) and filmed
a slow orbit video. Capture verdict PASS: 101.9 s, 1280x720, 30 fps, full
walk-around both sides/ends, high/low angles, bottle upright+full, tape
removed for video, top-down still with tape taken first. Robot arms + tape
declared excluded clutter before capture. Desk against wall (no true 360),
bottle/box translucent (labelled hard cases), hat deformable.

Measured values (manifest axes x=width across desk, y=along desk, z=height;
uncertainty = half smallest reported increment, reporting resolution only):
- Desk: 495.3 x 1003.3 x 749.3 mm (39.5 x 19.5 x 29.5 in), mass unknown by design
- Akai MPK mini keyboard: 174.6 x 317.5 x 48.3 mm, 0.8845 kg (1.95 lb)
- Water bottle, full, cap on: 69.9 mm diameter x 203.2 mm tall, 0.5625 kg (1.24 lb)
- Hat (deformable, as-sits): 177.8 x 254.0 x 57.2 mm, 0.0567 kg (2.0 oz)
- Translucent box, contents inside stay: 101.6 x 171.5 x 82.6 mm, 0.1673 kg (5.9 oz)
CoM, inertia, static/dynamic friction, restitution, material: UNKNOWN for
all (skipped v1, never invented).

Positions along desk length, measured by Dallas today (inches):
- Keyboard: 15 in from right end, 11.5 in from left end.
  Check: 11.5 + 12.5 (keyboard extent) + 15 = 39.0 vs desk 39.5 in:
  0.5 in discrepancy (rounding). Centre from left 17.75 in, from right
  18.25 in, averaged 18.0 in = 0.4572 m, uncertainty +-0.5 in.
- Box: 2.5 in from right end
- Hat: 10.5 in from right end
- Bottle: 7.5 in from left end
Convention RESOLVED by Dallas: nothing moved after capture; each distance
is from the desk edge to the item side closest to that edge. Frame:
left=tape-zero/robot/bottle end (y=0), right=box end (y=39.5 in),
verified against top-down photo tape. Computed centres along desk (y):
keyboard 18.0 in = 457.2 mm, bottle 7.5+2.75/2 = 8.875 in = 225.4 mm,
hat 39.5-10.5-10/2 = 24.0 in = 609.6 mm, box 39.5-2.5-6.75/2 =
33.625 in = 854.1 mm. Photo cross-check: keyboard/hat match photo
estimates; box computed 0.854 m vs photo 0.90 m (~46 mm) and bottle
0.225 m vs photo 0.19 m (~35 mm, lying in still vs upright in video),
so y uncertainties widened (box +-50 mm, bottle +-40 mm, hat +-25 mm,
keyboard +-12.7 mm) instead of claiming tape precision.
Centres (x photo-estimated, y computed, metres): keyboard
[0.41, 0.4572], bottle [0.11, 0.2254], hat [0.11, 0.6096], box
[0.16, 0.8541].

CONVERTER BLOCKER (today)
No open automatic video->sim-scene converter runs on the sandbox
(CPU, no GPU, no credentials, no spend):
- R2S2R phone pipeline: manual annotation + calibration + URDF + Isaac;
  product route needs image model/Blender/human review with dimensions as
  input (circular for accuracy scoring).
- SimFoundry: GPU >=24 GiB VRAM, ~250 GB disk, gated HF models, Gemini key.
  Dallas's RTX 5060 Ti is 16 GB, below floor.
- RISC-3D code unreleased; RoboSimReady is agent benchmark, not converter.
- COLMAP geometry-only pilot ran: 51 frames, 36/51 registered, 1,880
  sparse points, ~1.5 min CPU. Scale-free, no objects/physics; scoring it
  against ground truth would be circular, so no accuracy claim.
Dallas has a RunPod account and has authorized small GPU spends before
with caps/reserve; exact current balance/cap for this project not set.
Unlock paths, all needing Dallas's explicit go: (1) Proxima commercial
trial (terms/card/credits check first; ground truth now ready so trial
clock would not be wasted), (2) RunPod GPU + gated access + Gemini key,
(3) second HiFi scene for typicality, (4) manual R2S2R product
reconstruction (tests authoring, not reconstruction).

QUESTIONS FOR YOU
1. Check the transcription/conversions and position arithmetic. Any errors?
2. Edge-vs-centre was resolved (nearest-edge gaps, nothing moved) but
   box/bottle computed centres disagree with photo estimates by
   ~46/35 mm and uncertainties were widened to cover it. Is that honest
   handling, or should position scoring use photo centres instead?
3. Is "ground truth ready, converter blocked" the right framing, or is
   there an open converter path Muse missed that runs CPU/no-credentials?
4. Proxima trial vs RunPod/SimFoundry vs second HiFi scene: rank for a
   one-person student project, with risks (terms, cost, credit clock,
   reproducibility, publishability of defect findings).
5. What accuracy claim becomes defensible after ONE converter run against
   this manifest, and what would still be unsupported?
6. Anything in Stages 0-8 summary above that sounds overclaimed?
Answer high level first, then specifics. Flag anything you cannot verify.
```
