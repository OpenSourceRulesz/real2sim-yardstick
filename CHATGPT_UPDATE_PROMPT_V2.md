# ChatGPT update prompt v2 — Real2Sim yardstick (2026-12-23, afternoon)

Copy everything inside the block below and paste it to ChatGPT. All notes are inside the prompt. Supersedes CHATGPT_UPDATE_PROMPT.md (morning version): RoboSimStudio A/B now run and scored, SimFoundry assessed, HF gated access granted, $10 RunPod cap approved. Nothing launched/spent yet.

```text
You are checking the work of another AI (Muse) on Dallas Sellers' Real2Sim
physics-yardstick project. Be critical: find errors, overclaims, missing
prior art, and weak methodology. Do not be polite about mistakes. Dallas is
a student; explain high level first, then detail. This is update v2; it
contains everything needed, including a summary of the earlier stages.

PROJECT IN ONE PARAGRAPH
Independent evaluator for reconstructed simulation worlds (Real2Sim
converters): how accurately do systems reconstruct geometry/physics, and
which errors affect simulated robot behavior? Not another converter. No
novelty claims. Contribution framing: evaluator + error-to-task analysis,
with HiFiScenes, R2S2R, chair, bag, policy, and now a measured desk as
case studies. Private repo: github.com/OpenSourceRulesz/real2sim-yardstick
(you cannot access it; all needed facts are in this prompt). Standing
rules: no publish/push/issues/spend/paid APIs/credentials without Dallas's
explicit per-item go; projects are $0 unless he sets a cap.

EARLIER WORK (Stages 0-8, Dec 22) — SUMMARY
- Evaluator built first: canonical schema, provenance labels
  (measured/computed/estimated/templated/authored/unknown), 17 independent
  checks, no combined score, failure-cause classification. Detected all 15
  deliberately injected defects. Good synthetic scene 79 pass / 0 fail.
  Tests now 32/32.
- R2S2R pilot: quickstart eval 2/2 CPU, byte-identical rerun 24/24 files.
  Confirmed defect: static friction + restitution present in source
  catalog/USD but lost in MJCF export for every object (exporter reads
  only dynamic friction, writes fixed torsional/rolling + solref).
- R2S2R catalog sample (n=50 seeded + catalog-wide n=1,218, release
  2026.12.14.1-rc5, CC-BY-4.0, rerun byte-identical): mass
  documented-measured only 22/1,218 (paper train set; possibly 32, a
  27-products doc is unresolved, so 22 is a floor), 1,196 unstated, no
  mass_source field. Contact source asset 945 / estimated 272 (22.3%) /
  binding_repaired 1; asset friction docs say estimates without
  measurements. 24 unique static friction values, 25 dynamic, 12
  restitution (0.04 x687), only 87 unique contact triples for 1,218
  objects (top triple x442) — suspected material-class templating.
  CoM/inertia absent from catalog entirely. Suspect flags: bbox-density
  12, colliders>500 8, friction=1.0 8 (suspect, not proof).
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
  it: worst-case held-out 12/36=0.33 vs mean 19/36=0.53. Surrogate drift
  interpolation was the defect. Do not optimize policy objectives before
  a defensible stiffness range exists.
- Prior art checked (RoboSimReady, SimNet++, GAUGE, RISC-3D, SimFoundry,
  ProjectSim, PolaRiS, PhysTwin, USDCraft v2, PokeBot, TwinScaler,
  Scalable Real2Sim, Real2Sim-bench): lane partially occupied; conjunction
  (same measured room x current converters incl. closed x mm/kg/friction
  errors x settle x planner-vs-error) not found in searched sources.
  No novelty claim made. RoboSimReady closest: 100 rooms, six coding
  agents, best 43/100, mm geometry + YCB mass + settle, but agents not
  converters, no measured friction, planner not tied to errors.

DESK GROUND TRUTH (Dec 23, done and capture-passed)
Dallas measured his own desk items (tape + scale, notebook photo) and
filmed a slow orbit video. Capture PASS: 101.9 s, 1280x720, 30 fps HEVC,
full walk-around both long sides/ends, high/low angles, bottle upright +
full + cap on, tape removed for video, top-down still with tape first.
Robot arms + tape declared excluded clutter before capture. Desk against
wall (no true 360), bottle/box translucent (labelled hard cases), hat
deformable. Desk setup still intact / not moved, in case a Proxima
rescan is needed. Raw video/photos not in repo (hash + path only).

Measured values (manifest axes x=width across desk, y=along desk,
z=height; uncertainty = half smallest reported increment, reporting
resolution only, no repeats/instrument specs):
- Desk: 495.3 x 1003.3 x 749.3 mm (39.5 x 19.5 x 29.5 in), mass unknown by design
- Akai MPK mini keyboard: 174.6 x 317.5 x 48.3 mm, 0.8845 kg (1.95 lb)
- Water bottle, full, cap on: 69.9 mm diameter x 203.2 mm tall, 0.5625 kg (1.24 lb)
- Hat (deformable, as-sits): 177.8 x 254.0 x 57.2 mm, 0.0567 kg (2.0 oz)
- Translucent box, contents inside stay put: 101.6 x 171.5 x 82.6 mm, 0.1673 kg (5.9 oz)
CoM, inertia, static/dynamic friction, restitution, material: UNKNOWN
for all five (skipped v1, never invented). Ambiguities recorded: keyboard
L/W labels mapped geometrically from photo; hat orientation approximate;
bottle height integer 8 in (+-12.7 mm, coarsest); box lid state not
recorded; keyboard height presumably includes knobs, unverified.

Positions, corrected wording (per your earlier advice):
"Dimensions and masses are measured. Long-axis positions are measured
with uncertainty. Sideways positions and some object poses remain
provisional."
- Long-axis (y) centres from Dallas tape nearest-edge gaps (nothing
  moved; distance = desk edge to item side closest to that edge;
  left = tape-zero/robot/bottle end y=0, right = box end):
  keyboard 457.2 mm +-12.7 (left-derived centre 17.75 in, right-derived
  18.25 in, averaged 18.0 in; 11.5+12.5+15=39.0 vs desk 39.5 in, 0.5 in
  discrepancy retained, not hidden), bottle 225.4 mm +-7.9,
  hat 609.6 mm +-19, box 854.1 mm +-14.3.
- Tape is primary; photo estimates are QC only, NOT averaged in, and
  photo/tape discrepancies (~35-46 mm for bottle/box) do not widen tape
  uncertainties.
- Bottle lying in top-down still vs upright in video = state mismatch,
  not measurement noise. Scoring uses the video pose.
- Sideways (x) centres photo-estimated/provisional only: keyboard 0.41,
  bottle 0.11, hat 0.11, box 0.16 m. Labelled unavailable for 3D
  pose-accuracy scoring unless explicitly called provisional. Dallas has
  not yet measured x from front/back edges.
Ground truth pushed to private repo (commit 7ffd932); later position
corrections, catalog addendum, RoboSimStudio and SimFoundry reports are
local/unpushed pending his go.

CONVERTER SEARCH + COLMAP (Dec 23)
No open automatic video->sim converter runs CPU/no-credentials in the
sandbox: R2S2R phone pipeline manual+calibration+URDF+Isaac, product
route circular (dimensions as input); RISC-3D code still unreleased
("will be released", checked again Dec 23); RoboSimReady is an agent
benchmark; Real2Sim-Anything/Real2Worlds2Real GPU+Isaac+weights;
SceneAgent hosted commercial. COLMAP geometry-only pilot ran:
pycolmap 4.2.1, 51 frames, 36/51 registered, 1,880 sparse points,
~1.5 min CPU. Scale-free, no objects/physics; scoring via GT-position
carving would be circular, so no accuracy claim.

ROBOSIMSTUDIO A/B — RUN AND SCORED (Dec 23, your recommended order)
Official repo robosimstudio/robosimstudio @ c418751, Apache-2.0. It is
NOT an automatic converter: toolkit for rebuilding tasks by hand or
coding agent authoring scene.py. Dallas explicitly approved running the
cloned code in sandbox after an execution-risk check initially blocked
it. CPU extra installed in isolated venv (no RTX group), both scenes
built CPU, 150 steps, all items settled on desk slab <2 mm drift.
Geometry = agent-authored primitives both conditions; hat authored as
rigid box (not cloth); friction 0.5 agent-supplied both, recorded not
measured. Label: agent-assisted scene authoring, not automatic conversion.
- Condition A video-only: fresh agent, only video + contact sheet +
  category names; estimates frozen (sha256 45cdf4ab...efd9) before
  manifest opened for scoring. Keyboard product prior used as scale
  reference, stated in estimates. Errors vs ground truth:
  desk dims 24.7/16.7/9.3 mm (W/L/H); keyboard dims 6.4/0.5/4.3 mm,
  mass -0.135 kg (-15%); bottle diameter -3.9 mm, height -0.2 mm, mass
  -0.112 kg (-20%, agent assumed 80-90% full, actually full); hat dims
  +22/+26/+33 mm, mass +41%; box dims +38/+29/+2.5 mm, mass +8%.
  Long-axis centre errors: keyboard -17, bottle -5, hat -10, box +26 mm.
  Sideways vs provisional photo x: -20/+10/+20/-40 mm (provisional ref).
- Condition B GT-assisted: errors 0 by construction; value is
  compilation check only (exact values build/settle stably CPU). Not
  reconstruction evidence.
- Evaluator on bare canonical scenes: 25 fail / 25 unknown / 10 n/a both
  conditions — our adapter emits only dims/mass, missing
  schema/provenance/pose/collision fields. Recorded as our
  adapter-completeness defect; compare_to_ground_truth is the scored
  comparison. No repair before scoring. Tests 32/32.
Claim made to Dallas: first scored accuracy numbers against his measured
desk, for agent authoring not a converter; blind authoring geometry
within ~25 mm, positions within ~26 mm, masses 8-41% off.

SIMFOUNDRY / RUNPOD ASSESSMENT (Dec 23, no launch yet)
NVlabs/SimFoundry @ 9e34ebe, Apache-2.0 own code. Current docs:
16 GiB minimum standard pipeline (stage 5 ~14 GiB), 24 GiB supported
low-VRAM profile (s7_mesh.low_vram=true; stage 7 default ~29 GiB,
low-VRAM ~6 GiB CPU offload), articulation stage >=18 GiB. Dallas's
RTX 5060 Ti 16 GB meets stated minimum on paper, zero headroom.
~250 GB disk full install; plan 300 GB volume. Installer accepts NVIDIA
Omniverse EULA, BEHAVIOR-1K/OmniGibson ToS, conda ToS on user's behalf
(Dallas still to explicitly accept). Claim: video->physics scene "under
an hour", ~5 min/object; install time not included.
RunPod Secure pricing checked Dec 23: RTX 4090 24 GB $0.89/h, L40S 48 GB
$1.09/h (recommended: clears 29 GiB default, no offload), A100 $2.09/h;
300 GB disk ~$0.041/h running; terminate-don't-stop (stopped volume
bills ~$60/month). Estimate L40S ~$6.80 base (6 h incl. 2-4 h install/
downloads) to ~$11.30 buffered (10 h), excluding Gemini/Vertex API
charges (unknown, per-scene VLM call count undocumented).
Dallas: RunPod balance $10.56 (his report; API exposes no balance field),
approved cap $10 for this project (prior $6-8 caps on other projects do
not transfer). Fit plan: L40S hard timebox 8 h (~$9.04), terminate at
$9.50/8 h whichever first; or 4090 low_vram 10 h ~$9.30. Buffered
estimate exceeds cap — failure/retry may not fit.
Credentials status Dec 23 afternoon:
- HF gated access ALL GRANTED: facebook/sam3 granted, facebook/
  dinov3-vitl16-pretrain-lvd1689m granted, briaai/RMBG-2.0 granted
  immediately (non-commercial CC BY-NC 4.0). Forms submitted by Muse in
  browser with Dallas's explicit authorization and his supplied fields;
  affiliation University of Colorado Boulder per his standing preference
  (not Duke).
- HF Read token created (simfoundry-yardstick), Dallas copied it himself,
  entered via secure vault flow; Muse never saw/stored the value in chat.
  Caveat: vault credential reaches API calls via surrogate exchange; it
  cannot simply be extracted into a RunPod pod env var — pod injection
  method still to solve (Dallas entering it into pod env himself is the
  fallback).
- Gemini: connected vault key works (flash call OK) but SimFoundry
  example config gemini-2.5-pro returns NOT_FOUND "no longer available
  to new users" on that key; model override to flash/latest required,
  untested in-pipeline. Vault key cannot be extracted to pod either.
  Dallas now holds his own Gemini API key (created Dec 23) for pod use;
  not pasted in chat. Free-tier VLM quota/rate limits unknown; billing
  exposure undecided.
No pod created, no spend yet.

ALTERNATIVES WHILE WAITING (researched Dec 23, none run)
1. DIY MapAnything-Apache + SAM 2.1 on Dallas's 5060 Ti: both ungated
   Apache-2.0. MapAnything metric geometry (measured ~3.4-10.4 GiB on
   exactly a 5060 Ti 16 GB), SAM2 segments (prompt-based, not
   text-concept). First non-circular metric-scale geometry score vs
   manifest possible. Semi-automatic (agent prompts/fits boxes), no
   native physics, mass/friction still priors. Needs desktop session +
   cloned-code approval per repo. Scores a DIY stack, not a named converter.
2. RoboSimReady protocol + agent CPU MuJoCo: runnable today, but another
   agent-authoring datapoint like RoboSimStudio A; value is external
   comparability (best agent 43/100).
3. SceneAgent hosted MCP: automatic USD/MJCF claimed, vendor upload +
   OAuth account; needs Dallas explicit approval, terms/pricing unverified.
4. Real2Sim-Anything: demos CPU no key; own footage needs vision API +
   calibration/dimensions input (circular), robot-episode oriented.
5. COLMAP+SAM2 CPU: scale-free, superseded.
Not runnable: RISC-3D code unreleased; PhysGaussian GPU whole-scene MPM
no separated objects/mass; VGGT/DUSt3R geometry-only, NC licenses.
SAM 2.1 + DINOv2 are ungated Apache substitutes, but patching them into
SimFoundry = different system, must label as such.

PROXIMA (last, per your order; terms checked Dec 23, no signup)
Orbit video probably not valid Proxima input as-is; fair run likely
requires rescanning desk in SpAItial Capture app while measured setup
remains intact (desk not moved yet for this reason). One run bills
5,000-credit/$50 minimum even for short scan; Standard $49.99/mo 7,500
credits covers it; eligible new plans 30-day free trial with card,
auto-renew risk, eligibility unverified (Dallas demoed it Dec 22).
Terms 6.3 allow non-commercial research on Standard per terms check.
Physics values estimated from appearance (demo desk showed 55 kg);
no published measured-error numbers found. Dallas has NOT approved
trial/signup/rescan.

RISKS / OPEN HOLES WE KNOW ABOUT
- One desk, one capture, four items: typicality unknown; translucent/
  deformable hard cases may dominate errors and not generalize.
- No friction/CoM/inertia/restitution ground truth: those fields can only
  be provenance-scored, never accuracy-scored, in v1.
- Sideways x provisional; 3D pose accuracy claim unavailable without
  front/back edge measurements.
- SimFoundry: $10 cap vs $11.30 buffered estimate; install 2-4 h is a
  guess; gemini-2.5-pro override untested; free-tier quota unknown;
  HF/Gemini token injection into pod unsolved without Dallas manual entry;
  installer terms acceptance pending; output format/evaluator adapter
  completeness (RoboSimStudio adapter defect shows our export is thin).
- DIY MapAnything+SAM2: desktop availability, agent-prompt bias in
  segmentation/box fitting, no physics output, "DIY stack" framing risk.
- Proxima: trial clock/card/auto-renew, rescan burden, closed system
  reproducibility, terms for publishing defect findings.
- Evaluator mistakes have happened before (surrogate reversal, adapter
  defect, hull-float misattribution initially); assume more exist.

QUESTIONS FOR YOU
1. Next step rank: launch SimFoundry on RunPod now that HF access is
   granted (under $10 cap, 8 h timebox), DIY MapAnything+SAM2 on desktop
   first, or Proxima trial/rescan? Give order, reasoning, and what each
   result would actually prove. What would make you change the order?
2. Is the $10 cap / 8 h L40S timebox sane given install uncertainty, or
   is 4090 low_vram 10 h the better fit? At what spend/time checkpoint
   should Muse abort and report rather than burn the cap?
3. Gemini model override (flash instead of gemini-2.5-pro): does that
   invalidate "SimFoundry as shipped" scoring, and how should it be
   labelled? Same question for any token-injection workaround.
4. Check RoboSimStudio A/B handling: blindness, frozen estimates,
   keyboard-prior scale reference, error reporting, adapter defect.
   Any overclaim in "first scored accuracy numbers" framing?
5. What accuracy claim becomes defensible after ONE SimFoundry run
   against this manifest, and what stays unsupported (friction, CoM,
   deformable hat, typicality, superiority, sim-to-real)?
6. Anything above that sounds overclaimed, missing prior art, or a
   methodology hole Muse is not seeing? Defect list before sales pitch.
Answer high level first, then specifics. Flag anything you cannot verify.
```
