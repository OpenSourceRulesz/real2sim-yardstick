# Stage 0 Feasibility Audit — Real2Sim Physics Yardstick
Date: 2026-12-22. Scope: audit only. No benchmark built, nothing published/pushed, no spend, no credentials used.

## Environment
- Sandbox VM: 4 CPU cores, 7.8 GB RAM, no GPU, disk 150 GB (66 used / 85 free), Python 3.12.3, git 2.43.0. /tmp 512 MB tmpfs (TMPDIR must be under ~/workspace for large installs). EGL libs may vanish on VM restart; debs in ~/workspace/tmp/debs/.
- Dallas hardware (not in sandbox): RTX 5060 Ti 16 GB desktop (not always accessible), managed Windows laptop no GPU, two LeRobot-class arms, iPhone. GPU/real-robot work requires Dallas or explicit RunPod authorization (none given for this project).

## Existing work inventory (do not overwrite)
- `~/workspace/yardstick/` (14 MB, not a git repo): REPORT.md (HiFi gates), PRIOR_ART.md, DEFORMABLE_AB.md, HYBRID_CHAIR.md, FOLLOWUP.md, CANVAS_BAG.md, PLANNER_AB.md, POLICY_AB.md, CHATGPT_HANDOFF_PROMPT.md; scripts gates_metadata.py, gates_settle.py, deformable_ab.py, hybrid_chair.py, followup.py, canvas_bag.py, planner_ab.py, policy_ab.py + render scripts; raw JSON/NPZ results; objects/ extracted HiFi OBJs; tets/; images/ incl. canvas_bag_vs_rigid.mp4, policy_ab_hybrid_world.mp4; package/ DEFECT_HIFI.md, DEFECT_R2S2R.md, GATES_PLAN.md (drafts, DO-NOT-POST).
- `~/workspace/r2s2r-test/` (883 MB): REPORT.md; repo/ clone; mujoco-objects/ converted obj_000010, obj_000022 + conversion.json; data/ assets+metadata.
- `~/workspace/superdex-test/` (185 MB): REPORT.md, deformable_test.py, results.json, repo/ clone, venv/.
- HiFi first-look: `~/workspace/goals/world-model-contribution/hidden_files/hifiscenes-first-look/` REPORT.md, drop_test.py, scene_132.zip (127 MB, sha256 91c7dddfb2e968bf383d80b86c38b468c56b4e9a4d263a0abc23523a6d060210), extracted scene_132/; files/hifiscenes-first-look/inspect_scene.py.
- Captures: `~/workspace/inspatio-atlas/` office video/frames/stills Nov 2026, living-room/forest test images, Atlas outputs in out/ (RGB/depth/confidence), desk-world-prototype/ (Genesis desk benchmark), worldfm_milestone1/. Not a git repo.
- Kitchen benchmark `~/workspace/ikea-benchmark-world/` (Genesis scene/dataset/planner; not a converter).
- Private GitHub repos exist (investigations, mechanistic-neural-engineering) — pushes only at Dallas's per-item go.

## Repositories / versions (git status checked 2026-12-22)
| Repo | Path | HEAD | Branch/status | License |
|---|---|---|---|---|
| InSpatio-R2S2R | r2s2r-test/repo | 4a076bbc238db27791240d719d78ae33aec5048a (2026-12-15) | main...origin/main, clean | Apache-2.0; assets CC BY 4.0 |
| Project SuperDex | superdex-test/repo | 6ea0823f577a6e1186b16a82a4846f4b346bd6a3 (2026-12-18) | stable...origin/stable, clean | Apache-2.0 first-party; some 3rd-party non-commercial/academic; optional mesh CLI GPLv3 |
| WorldFM | worldfm | d51ada211079d185285076b56fb803069a571838 | main...upstream/main, clean | Apache-2.0 |
| HiFiScenes dataset | scene_132 local | dataset sha not pinned locally (repo still moving Dec 20; pin before citing) | n/a | Apache-2.0 plain |
yardstick/, r2s2r-test/, superdex-test/, inspatio-atlas/, ikea-benchmark-world/ are not git repos.

## Package versions (verified by pip list)
- SuperDex venv: superdex-physics 1.2.0, superdex-robotics 1.2.0, numpy 2.5.5, h5py 3.16.0, PyYAML 6.0.5. (Full superdex pulls torch+CUDA ~2.5 GB; physics+robotics wheels only used.)
- Genesis venv (venvs/ikea): genesis-world 1.5.0, torch 2.15.0+cpu, mujoco 4.1.0 (+core/studio/wasm), numpy 2.5.5.
- HiFi venv (venvs/hifiscenes): usd-core 26.11 only (numpy via PYTHONPATH trick documented in yardstick REPORT).
- R2S2R: uv-managed venv in repo/.venv; report records mujoco 4.1.0, 16 desktop packages, converter extras pyarrow/trimesh/usd-core/huggingface_hub. Exact full freeze not captured — capture `uv pip freeze` in Stage 3 pilot before citing.

## Datasets / captures / exports available locally
- HiFiScenes scene_132 only (smallest real scene, atypical): USD scene, objects.json 446 part records/19 rigid groups, GS splats. Other 178 real scenes not downloaded; full set ~88.5 GB, one-at-a-time mandatory. Access granted to Dallas; further downloads need his go per scene plan.
- R2S2R: 2 converted objects (MJCF model.xml + conversion.json); catalog metadata for 1,218 objects; default 32 paper objects ~225 MiB, full catalog ~7.2 GB not fetched.
- Dallas captures: office/living-room photos+video Nov 2026; no measured ground-truth set yet (tape/scale/push not recorded; YCB standard-object plan proposed, not executed).
- Authored composites: canvas bag, hybrid chair/bench meshes+NPZ in yardstick/.
- No Proxima/Vega/Atlas/Martel exports locally. Atlas API client exists (custom-connectors/custom.worldlabs-atlas) but use requires Dallas credential approval — not used in Stage 0.

## System classification
| System | Class | Export formats | Notes |
|---|---|---|---|
| R2S2R (InSpatio) | runnable locally (proven: quickstart eval 2/2 CPU) | MJCF, USD/Isaac (GPU roles), LeRobot data | Workcell, not whole-room converter; object packages |
| HiFiScenes | released assets locally (1 scene); more via granted access | USD + GS + JSON | Dataset, not pipeline; physics disabled/templated |
| SuperDex | runnable locally (proven headless) | own formats; mesh import | Engine, not converter; deformable reference |
| Genesis / MuJoCo | runnable locally | MJCF/XML import | Engines for gates |
| WorldFM/InSpatio open models | unclear locally (GPU likely; not run in sandbox) | mesh/splat (per docs) | Needs GPU check/Dallas desktop or RunPod go |
| Proxima-1 (SpAItial) | requires account; trial needs card/renewal = paid-access risk | MJCF, Isaac USD, URDF, segmented GLB (claimed) | Stop: Dallas decision + ground truth first; benchmark-terms check required |
| Atlas / Martel (World Labs) | credentials (Atlas key exists via secure slot; Martel no API announced) | splat/mesh | No credential use without explicit approval |
| Vega (Niantic) | inaccessible (GA Jan 2027, waitlist/custom) | unknown | Cannot test |
| Lyte | sample dataset public (license check needed); product closed | Isaac scene (claimed) | Sample inspectable only |
| RISC-3D / SimNet++ / others | unclear (paper; code/release unverified) | MJCF/USD claimed | Verify release before planning |
| Allen ProcTHOR/Holodeck | runnable locally in principle (open) | AI2-THOR/Unity | Generated rooms, not converter; low priority |

## What CAN be tested now (no spend/credentials)
1. Evaluator validation on synthetic/broken assets (Stage 1) — fully local.
2. R2S2R pilot: raw outputs, provenance, gates (Stage 3) — proven runnable.
3. HiFi scene_132 released-asset evaluation; more scenes only with Dallas go + disk plan.
4. Same-engine chair/bag control matrix in SuperDex/Genesis/MuJoCo (Stage 5).
5. Prior-art maintenance (Stage 8) — PRIOR_ART.md exists, needs TwinScaler/Scalable Real2Sim/Real2Sim-bench/SimFoundry/PolaRiS additions.
6. Policy/planner sim-only A/B with proper objectives/seeds (Stage 7) — CPU-feasible at tiny scale.

## What CANNOT be tested now
- Proxima/Vega/Martel/Atlas conversion of Dallas's room (account/card/credentials/availability + terms).
- Cross-system same-capture comparison including commercial systems.
- Mass/friction/deformable accuracy vs reality — no ground-truth reference set exists yet.
- Real-robot validation (Dallas hardware, his go, safety plan).
- GPU-scale training/conversion in sandbox (no GPU).
- HiFi typicality across scenes from scene_132 alone.
- Any claim a system was evaluated if only docs/demo were read.

## Risks / blockers
- Prior art partially occupied (RoboSimReady, PokeBot, RISC-3D, GAUGE, USDCraft v2, Alloy): differentiation = commercial converters + measured friction + planner-vs-error; no novelty claims.
- Evaluator mistakes already observed (engine confound, invalid strict gate, mean-reward randomization) — Stage 1 evaluator validation is mandatory before comparisons.
- Licenses: SuperDex 3rd-party components, Lyte sample, Proxima benchmark terms — audit before use/publication.
- Disk: 85 GB free; HiFi full set and R2S2R full catalog do not fit together with current workspace.
- Friction/material parameters: unknown unless measured; sweeps are sensitivity, not validation.

## Recommended Stage 1 entry
Build evaluator + synthetic/broken-asset tests + canonical schema in ~/workspace/real2sim-yardstick/ (new; existing yardstick/ untouched), then R2S2R pilot. Dallas decisions needed: ground-truth approach (standard-object corner vs measured corner vs defer), Proxima trial timing/terms, any posting/publishing go (separate, per item).
