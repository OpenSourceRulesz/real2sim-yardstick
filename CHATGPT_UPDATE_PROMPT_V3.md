# ChatGPT update prompt v3 — Real2Sim yardstick (2026-12-24)

Copy everything inside the block below and paste it to ChatGPT. All notes are inside the prompt. Supersedes v2: SimFoundry ran and scored, stage 13 USD segfault fix in progress, Junhan Sun INTACT-Zero demo verified.

```text
You are checking the work of another AI (Muse) on Dallas Sellers' Real2Sim
physics-yardstick project. Be critical: find errors, overclaims, missing
prior art, and weak methodology. Do not be polite about mistakes. Dallas is
a student; explain high level first, then detail. This is update v3; it
contains everything needed, including summaries of earlier stages.

PROJECT IN ONE PARAGRAPH
Independent evaluator for reconstructed simulation worlds (Real2Sim
converters): how accurately do systems reconstruct geometry/physics, and
which errors affect simulated robot behavior? Not another converter. No
novelty claims. Contribution framing: evaluator + error-to-task analysis,
with HiFiScenes, R2S2R, chair, bag, policy, a measured desk,
RoboSimStudio agent authoring, and now SimFoundry automatic conversion as
case studies. Private repo: github.com/OpenSourceRulesz/real2sim-yardstick
(you cannot access it; all needed facts are in this prompt). Standing
rules: no publish/push/issues/spend/paid APIs/credentials without Dallas's
explicit per-item go; projects are $0 unless he sets a cap.

EARLIER WORK (Stages 0-8, Dec 22) — SUMMARY
- Evaluator built first: canonical schema, provenance labels
  (measured/computed/estimated/templated/authored/unknown), 17 independent
  checks, no combined score, failure-cause classification. Detected all 15
  deliberately injected defects. Good synthetic scene 79 pass / 0 fail.
  Tests 32/32.
- R2S2R pilot: quickstart eval 2/2 CPU, byte-identical rerun 24/24 files.
  Confirmed defect: static friction + restitution present in source
  catalog/USD but lost in MJCF export for every object (exporter reads
  only dynamic friction, writes fixed torsional/rolling + solref).
- R2S2R catalog sample (n=50 seeded + catalog-wide n=1,218): mass
  documented-measured only 22/1,218 (possibly 32, unresolved doc, 22 is
  floor), no mass_source field. Contact source asset 945 / estimated 272
  / binding_repaired 1. Only 87 unique contact triples for 1,218 objects
  (top x442) — suspected material-class templating. CoM/inertia absent
  from catalog entirely.
- HiFiScenes scene_132 pilot: 446 part records, 19 rigid groups, 0/19
  bodies enabled, 0 joints, CoM -inf / zero inertia 19/19, mass clamps
  11/19 (formula ~42 kg/m3 x bbox volume, 0.6 kg floor, 48 kg cap),
  one global friction material bound to only 292/446 records, floor
  datum discrepancy 44.4 mm (inconsistency, not measured penetration),
  hull float +9.52 mm Genesis vs +0.36 mm same-object tri-mesh SuperDex
  (collider artifact, not softness).
- Chair/bag controls: hybrid rigid-frame+soft-cushion settle +0.70 mm at
  every stiffness; rigid-cushion control +0.71 mm proves settle is
  frame/contact. Softness shows under load: cushion compression
  16.5/7.6/4.2% across E=5e3/5e4/5e5 vs rigid 3.4% penetration floor.
  Bag same-geometry rigid vs deformable: rigid open shell expels contents
  (collision artifact), deformable contains at every E.
- Policy: tiny CEM release controller (not RL/VLA/sim2real). Surrogate
  claimed worst-case reward fixes domain-randomization failure (held-out
  0.62 vs mean 0.46); engine confirmation (336 SuperDex episodes) REVERSED
  it: worst-case held-out 12/36=0.33 vs mean 19/36=0.53. Do not optimize
  policy objectives before a defensible stiffness range exists.
- Prior art checked (RoboSimReady, SimNet++, GAUGE, RISC-3D, SimFoundry,
  ProjectSim, PolaRiS, PhysTwin, USDCraft v2, PokeBot, TwinScaler,
  Scalable Real2Sim, Real2Sim-bench): lane partially occupied; conjunction
  (same measured room x current converters incl. closed x mm/kg/friction
  errors x settle x planner-vs-error) not found in searched sources.
  No novelty claim made. RoboSimReady closest: 100 rooms, six coding
  agents, best 43/100, mm geometry + YCB mass + settle, but agents not
  converters, no measured friction, planner not tied to errors.

DESK GROUND TRUTH (Dec 23, done and capture-passed)
Dallas measured his own desk items (tape + scale) and filmed a slow orbit
video. Capture PASS: 101.9 s, 1280x720, 30 fps HEVC, full walk-around,
bottle upright + full + cap on, tape removed for video, top-down still
with tape first. Robot arms + tape declared excluded clutter before
capture. Desk against wall (no true 360), bottle/box translucent
(labelled hard cases), hat deformable. Desk setup still intact / not
moved, in case a Proxima rescan is needed. Raw video/photos not in repo
(hash + path only). Ground truth pushed private (commit 7ffd932); later
reports local/unpushed pending Dallas go.

Measured values (uncertainty = half smallest reported increment,
reporting resolution only, no repeats/instrument specs):
- Desk: 495.3 x 1003.3 x 749.3 mm, mass unknown by design
- Akai MPK mini keyboard: 174.6 x 317.5 x 48.3 mm, 0.8845 kg
- Water bottle, full, cap on: 69.9 mm diameter x 203.2 mm tall, 0.5625 kg
- Hat (deformable, as-sits): 177.8 x 254.0 x 57.2 mm, 0.0567 kg
- Translucent box, contents inside stay put: 101.6 x 171.5 x 82.6 mm, 0.1673 kg
CoM, inertia, static/dynamic friction, restitution, material: UNKNOWN
for all five (skipped v1, never invented).
Positions, corrected wording: "Dimensions and masses are measured.
Long-axis positions are measured with uncertainty. Sideways positions and
some object poses remain provisional."
- Long-axis centres from tape nearest-edge gaps: keyboard 457.2 mm
  +-12.7 (left-derived 17.75 in, right-derived 18.25 in, averaged;
  0.5 in desk-length discrepancy retained), bottle 225.4 +-7.9,
  hat 609.6 +-19, box 854.1 +-14.3 mm.
- Tape primary; photo estimates QC only, not averaged in. Bottle lying
  in still vs upright in video = state mismatch; scoring uses video pose.
- Sideways x photo-estimated/provisional only; 3D pose-accuracy claim
  unavailable without front/back edge measurements.

ROBOSIMSTUDIO A/B — RUN AND SCORED (Dec 23)
Not an automatic converter: coding-agent scene authoring, geometry =
agent-authored primitives, hat rigid box, friction 0.5 agent-supplied.
Condition A video-only, estimates frozen before manifest opened, keyboard
product prior used as scale reference (disclosed). Errors: desk dims
24.7/16.7/9.3 mm; keyboard dims 6.4/0.5/4.3 mm, mass -15%; bottle
diameter -3.9, height -0.2 mm, mass -20% (assumed 80-90% full, actually
full); hat dims +22/+26/+33 mm, mass +41%; box dims +38/+29/+2.5 mm,
mass +8%. Long-axis centre errors keyboard -17, bottle -5, hat -10,
box +26 mm. Condition B GT-assisted errors 0 by construction, compilation
check only. Evaluator adapter defect recorded (bare scenes 25 fail /
25 unknown / 10 n/a; adapter emits only dims/mass). Label: agent-assisted
authoring, not automatic conversion.

SIMFOUNDRY SAGA (Dec 23-24) — COSTS, BLOCKERS, LOGGING, VOLUME, GEMINI
NVlabs/SimFoundry commit 9e34ebe. Dallas accepted NVIDIA Omniverse +
BEHAVIOR-1K/OmniGibson + Conda terms himself, approved cloned-code run in
pod sandbox, HF gated access granted (SAM3, DINOv3, RMBG-2.0). Limits:
$10 RunPod cap, $8.50 hard-stop flag, setup >2h terminate (later
overridden by Dallas: do not stop/terminate), video-only first, manifest
withheld until raw frozen/hashed, no repair before scoring, score
dims/mass/separation/long-axis positions only, one capture, no general
claims. Dallas entered HF_TOKEN + GEMINI_API_KEY directly in pod env;
values never in chat/logs by Muse (one security flag below).

Run 1 (Dec 23 afternoon): L40S out of stock, A40 48GB Secure CA-MTL-1
~$0.63/h incl 300GB disk. Install completed, stages 2+3 done, stage 5
decompose failed exit 252 interrupted system call. No scene, nothing
scoreable. Setup 2h cutoff passed, pod terminated, verified empty,
spend est $1.59. FAILURES OF OURS: stage-5 log captured EMPTY (0 bytes),
root cause unknown (interrupt/OOM/bug indistinguishable), updates to
Dallas too thin/silent long commands, and terminating destroyed the
~2.5h install (no preserved volume). Security flag: RunPod API pod read
returned env values in plaintext in tool output; Dallas advised rotate
Gemini key.
Retry (Dec 23 evening, Dallas approved): 280GB network volume created so
install survives pod stop/terminate (volume ~$1.31/day, still billing
until deleted). Logging fix: timestamped per-stage logs copied local
<=5 min, heartbeat file + status milestone each stage, no silent >10 min.
Install hit masked failures (MAMBA_ROOT_PREFIX unbound; pyarrow/NumPy
conflict, hunyuan/any6d/da3 envs missing while exit printed 0); manual
fix_install recorded (pyarrow pin etc). All 4 envs eventually installed,
checkpoints 9/9, volume ~131-154GB used.
Pipeline attempts: (1) stage2 libEGL missing, apt fix; (2) stage5
whitelist rejected gemini-3.5-flash, patched VLM VERSIONS +
DETECTION_MODELS (modified code, diff saved, labelled); (3) stale s5
frame conflict, deleted partial s5, resume --skip-successful; (4) stage5
gemini-3-pro-image 429 free-tier quota limit 0; (5) gemini-2.5-flash-image
also quota 0. BLOCKER: Gemini image models have zero free-tier quota.
Dallas first approved local FLUX.1-Kontext-dev, then switched to paid
Gemini: added $10, billing Tier 1 same project/key. Pod stopped (not
terminated), volume preserved. Old pod host then had no free GPUs; new
A40 pod on same volume, Dallas re-entered keys (secrets do not transfer
between pods). Resume Dec 24 ~04:41Z: stage5 4m57s paid image worked,
stages 6/7/8 all 5 objects, stage11 URDF + stage12 physics complete.
Modified config labelled throughout: VLM/detection gemini-3.5-flash +
whitelist patch; shipped image model gemini-3-pro-image on paid Tier-1.
Est cumulative RunPod ~$6.15 + Gemini paid image calls from Dallas $10.
Dallas added another $10 RunPod Dec 24 morning for stage13 fix (below).

SIMFOUNDRY SCORE (first automatic-converter score vs measured desk)
Raw frozen before scoring: desk_simfoundry_raw.tgz sha256 c75b0a1c...d9d55,
170MB stages 3-12 excl video frames.
Separation: all 4 scored items found (keyboard, cap, box, bottle) +
white robotic arm (excluded clutter, correctly separated). Desk not an
object. No merges/splits.
Dimensions (sorted bbox errors, all overestimated) and mass:
- keyboard: +45.9/+18.3/+24.6 mm; mass 0.75 vs 0.8845 kg (-15.2%)
- cap/hat rigid: +71.1/+23.8/+114.7 mm, height 172 vs 57 mm as-sits;
  mass 0.10 vs 0.0567 kg (+76.4%)
- clear box: +30.1/+30.8/+2.3 mm; mass 0.22 vs 0.1673 kg (+31.5%)
- bottle: +18.4/+6.4/+5.8 mm; mass 0.54 vs 0.5625 kg (-4.0%)
Positions: long-axis order correct bottle->keyboard->cap->box; spacings
overestimated bottle->keyboard 272 vs 232, keyboard->cap 208 vs 152,
cap->box 273 vs 245 mm; bottle->box span 753 vs 629 mm (+20% scale
stretch). Sideways provisional, not scored. Friction 0.4-0.5 authored,
CoM/inertia/restitution not scoreable (no GT).
Muse hypothesis (unproven): scale stretch + bbox padding + rigid hat +
translucent edges explain all-overestimated pattern.
Comparison note: RoboSimStudio agent authoring got smaller dim errors
but used keyboard product prior as scale anchor; SimFoundry automatic
with modified Gemini config. Not a superiority claim either way.

STAGE 13 USD SEGFAULT — FIX IN PROGRESS NOW (Dec 24)
Stage13 og_asset_import SIGSEGV on clear_water_bottle, twice, no USD
scene; URDF/metadata scoreable above. Diagnosis from frozen logs: first
crash libGLU.so.1 missing (RTX neuray/MDL load fail); after apt GL libs,
second crash SIGSEGV in librtx.scenedb.plugin.so carbOnPluginStartup /
carb.scenerenderer-rtx shutdown during import — Isaac RTX renderer
plugin headless crash, no evidence asset-specific. Fix plan now running:
start pod on preserved volume (Dallas added $10 RunPod after balance-too-
low 402), apt EGL/GL libs, retry stage13 with RTX/rendering disabled
(headless/no-viewport Kit args or disable omni.hydra.rtx / rtx.scenedb
extensions), heartbeat logging, freeze/hash USD output. Stage13 is local
USD import, needs no HF/Gemini keys. Volume still preserved/billing
~$1.31/day; delete-vs-keep decision pending after fix.

JUNHAN SUN / INTACT-ZERO (verified Dec 24, watch removed)
Demo dropped Dec 23: RoboParty Lab project page roboparty.github.io/
INTACT-Zero, uncut 1x real-robot videos >1h total: JEPA letter blocks
19:37, bimanual Rubik's Cube 20:11, marker insertion 11:50 (Dual-Arm
Piper), AirPods case 03:37 (Luna V3), one ~18M co-trained 3-task policy
06:42 take, plus re-grasp/error-correction/perturbation clips. Claims:
~18M params, sim-only 500-1000 trajectories/task, zero real data/
fine-tuning, zero-shot sim-to-real, ~5ms RTX 5060. NOT released: paper,
training code, weights, success rates/trial counts; repo Apache-2.0
covers site/videos only. Gates: latent state decode unproven, action-
conditioning control not checkable, planning evidence none (direct
policy), multimodal/hierarchical nothing substantiated, code/weights not
open yet. "Solved JEPA" claim stays unproven. Daily watch cron removed;
optional narrower code/weights/paper watch not set.

PROXIMA (pending, last)
Orbit video probably not valid input as-is; fair run likely rescan in
SpAItial Capture app while desk setup intact (not moved). One run
5,000-credit/$50 minimum; Standard $49.99/mo covers; possible 30-day
trial, eligibility unverified, auto-renew risk. Terms allow
non-commercial research on Standard per check. No published measured-
error numbers found. Dallas has NOT approved trial/signup/rescan.
Alternatives researched, none run: DIY MapAnything-Apache+SAM2.1 on
5060 Ti, RoboSimReady protocol, SceneAgent hosted, Real2Sim-Anything.

RISKS / OPEN HOLES
- One desk/capture/four items; typicality unknown; hard cases may dominate.
- No friction/CoM/inertia/restitution GT; provenance only, never accuracy.
- Sideways x provisional; no 3D pose claim.
- SimFoundry modified config (flash VLM + whitelist patch + paid image):
  how far from "as shipped" scoring?
- Evaluator/adapter defects and logging failures have happened; assume more.
- Volume billing ~$1.31/day until deleted; RunPod/Gemini spend tracking
  is estimated (API no balance field).

QUESTIONS FOR YOU
1. What next, ranked: finish stage13 USD fix, Proxima trial/rescan, DIY
   MapAnything+SAM2, second capture/scene, friction/CoM measurements,
   write-up/packaging, or stop? What does each prove, what would change order?
2. Stage13 fix validity: is disabling RTX/rendering a legitimate headless
   import fix or does it change the artifact being scored? What must be
   recorded/labelled, and what checks prove USD output equals URDF/metadata
   already scored (no silent repair/re-scoring)?
3. Claims audit: exactly what is defensible from SimFoundry score above?
   Check all-overestimated dims, +20% span, mass errors, separation,
   modified-config labelling, comparison vs RoboSimStudio agent authoring.
   Any overclaim in "first automatic-converter score" framing?
4. Methodology holes: frozen raw, manifest withheld, sorted-bbox dims,
   position spacing method, uncertainty handling, one-capture limits.
   What analysis should be added before any write-up (settle/drop in
   MuJoCo/Genesis from URDF, planner task, error-to-task)?
5. Cost/process: was retry worth it vs DIY/Proxima? Volume keep/delete,
   spend caps going forward, logging/update standard for long runs?
6. INTACT-Zero: does it change yardstick direction (sim-trained policy
   needs accurate sim worlds?) or is it a separate thread? Any claim
   Muse is under/over-weighting?
7. Anything overclaimed, missing prior art, or hole Muse is not seeing?
   Defect list before sales pitch.
Answer high level first, then specifics. Flag anything you cannot verify.
```
