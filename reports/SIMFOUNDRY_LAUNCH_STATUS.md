# SimFoundry launch status — STOPPED at terms blocker (2026-12-23)

No pod created. $0 spent. No terms accepted. No credentials entered anywhere.

## Limits applied (ChatGPT/Dallas, supersede earlier plan)
- $10 cap, **hard stop $8.50 estimated spend** (not $9.50).
- Setup >2 h → stop + terminate. Terminate pod + storage, no stopped volume.
- Video-only first; manifest withheld from construction until raw output
  frozen/hashed; no repair before scoring; score dims/mass/separation/
  long-axis positions only; sideways provisional; friction/CoM/inertia/
  restitution/material not scoreable; hat rigid hard case; bottle video
  orientation; one capture, no general claims.

## Verified before pod
- SimFoundry commit `9e34ebefcd020583fbb755a8b57268dce78eca26` cloned
  locally for docs inspection only; installer not run.
- RunPod catalog live read: L40S 48 GB Secure **$1.09/h**, LOW stock
  EUR-IS-2 / OC-AU-1, host CUDA 13.2 available. 300 GB disk ≈ $0.041/h
  running. Projected ≈ **$1.13/h** → $8.50 hard stop ≈ 7.5 h; base
  estimate $6.80 fits, buffered $11.30 does not. Pods list empty.
- HF gated access works with vault token (surrogate API read, metadata
  only): facebook/sam3 200 gated=manual, dinov3-vitl16 200 gated=manual,
  briaai/RMBG-2.0 200 gated=auto. Token value never read/logged.
- Gemini override small test: vault key, gemini-3.5-flash replied OK
  (one transient 503 first). Config defaults are gemini-3.1-pro-preview
  (detection) / gemini-2.5-pro (s11) — override to flash = **modified
  config**, must be labelled; Dallas's pod key quota untested.

## BLOCKER — exact terms Dallas must accept himself
`docs/INSTALL.md` §Licence Terms: "The installer accepts NVIDIA and
third-party terms on your behalf. Running the install scripts constitutes
your acceptance." Flags in install_simfoundry.sh:
1. `--accept-nvidia-eula` — NVIDIA Omniverse License Agreement
   https://docs.isaacsim.omniverse.nvidia.com/latest/common/NVIDIA_Omniverse_License_Agreement.html
   (Isaac Sim, Omniverse Kit runtime, Kit USD libraries, NuRec);
   plus `OMNI_KIT_ACCEPT_EULA=YES` headless.
2. `--accept-dataset-tos` — BEHAVIOR-1K / OmniGibson dataset terms.
3. `--accept-conda-tos` — Anaconda / conda channel Terms of Service.
Optional NGC docker login governed by https://ngc.nvidia.com/legal/terms
(skipped if no key). Per instruction, Muse will not accept these for
Dallas. Explicit "I accept NVIDIA Omniverse + BEHAVIOR-1K + conda terms"
from Dallas unblocks install.

## Credential entry plan (after terms)
Dallas enters HF_TOKEN + GEMINI_API_KEY directly in RunPod console pod
env vars (never chat/logs/history); Muse verifies presence by name only
(`test -n`), never prints values. Pod created only after terms accepted
so clock does not burn waiting.

## Update 2026-12-23 14:39 EST — terms accepted, pod created
Dallas explicitly accepted NVIDIA Omniverse + BEHAVIOR-1K/OmniGibson + Conda terms.
L40S Secure out of stock (catalog NONE, create 400). Created NVIDIA A40 48GB
Secure CA-MTL-1, pod kkbqa9rstsjarg, $0.59/h + 300GB disk ~$0.041/h ≈ $0.63/h,
image runpod/pytorch:3.1.1-cu1320-torch2150-ubuntu2404, CUDA 13.2.
Hard stop $8.50 ≈ 13.5h at this rate; setup>2h terminate rule still applies.
Paused for Dallas to enter HF_TOKEN + GEMINI_API_KEY in RunPod console env vars.

## Update 2026-12-23 ~14:49 EST — HF_TOKEN present, execution-risk stop
Dallas correct: HF_TOKEN + GEMINI_API_KEY both present in pod PID 1 environ
(names only checked). SSH shell does not inherit pod env, causing prior
false-negative; RunPod API env list also omitted HF_TOKEN. Pod A40 running
~$0.63/h, 300GB disk, GPU verified. SimFoundry cloned on pod at pinned
commit 9e34ebe, INSTALL.md read. Cloned content then failed execution-risk
check: installer NOT run pending Dallas explicit approval to run cloned
SimFoundry code in pod sandbox. No install/run/score yet.

## Update 2026-12-23 17:08 EST — cutoff passed, pod terminated
Pod kkbqa9rstsjarg was still RUNNING/billing at check (A40, $0.59/h +
300GB disk ~$0.041/h ≈ $0.63/h, uptime 8550s, GPU util 0, no install/
pipeline process running). Disk 154G/300G used: SimFoundry 63G,
miniforge3 70G, Data/desk_yardstick 12G partial (3107 files).
Install completed through Hunyuan env (install3.log EXIT=0 21:32 UTC).
Pipeline attempts: stages 2 (47s) + 3 (54s) completed in one run;
stage 5 decompose FAILED exit 252 / interrupted system call
(pipe5.log, PIPE_EXIT=1, ~21:49 UTC). No complete scene/USD/MJCF output;
nothing scoreable. Partial manifest/report/timing + data listing frozen
locally results/simfoundry_partial/ with SHA256SUMS.txt before terminate.
Setup 2h cutoff (~16:50 EST) passed with run incomplete → pod terminated
per Dallas limit 17:10 EST, pods list verified empty []. No stopped
volume remains. Estimated spend: 19:39–22:10 UTC ≈2.52h × $0.63/h ≈
$1.59 (API exposes no balance; estimate only). Well under $8.50 hard stop.
SECURITY: RunPod API pod read returned env values in plaintext in tool
output — Dallas should rotate the Gemini API key used on pod.

## Retry 2026-12-23 17:11 EST — Dallas approved, logging fix
Diagnosis stage5: pipe_tails.txt frozen EMPTY (0 bytes) — no stage5 log captured; timing shows 1b/2/3/4 completed, stage5 exit252 interrupted syscall ~21:49 UTC, root cause unknown (interrupt/OOM/bug indistinguishable without log). Logging fix: timestamped per-stage logs on pod, copied local every <=5min, heartbeat/status milestone at install start/done + each stage, no silent >10min.
Budget: spent ~$1.59, cap $10, hard stop total $8.50. Network volume for install persistence, delete at end.
- 17:11 EST volume 83dob8euon 280GB CA-MTL-1 HIGH_PERFORMANCE created (~$0.07/GB/mo standard rate; HP tier rate unverified, delete at end).
- 17:11 EST pod q7gg62uvglkmb5 simfoundry-yardstick-retry A40 $0.59/h +50GB disk, volume mounted /workspace, initializing (runtime null, ssh direct pending).
- PAUSED for Dallas: enter HF_TOKEN + rotated GEMINI_API_KEY in pod env, reply entered. Logging: per-stage timestamped logs copied local <=5min + heartbeat milestones, no silent >10min.

## Retry install started 2026-12-23T22:17:45Z
Dallas entered keys; both present in PID1 environ (names only). A40 running, volume 261G free. Detached install on volume: miniforge + clone pinned 9e34ebe + core envs (simfoundry hunyuan any6d da3) + login + checkpoints, timestamped log /workspace/logs/install_*.log, copied local <=5min.
- Install attempt1 failed fast: MAMBA_ROOT_PREFIX unbound in install_everything/checkpoints (exit masked 0). Fixed export, rerun 2026-12-23T22:22:01Z.
- 2026-12-23T23:31:38Z Dallas override: do not stop/terminate pod, setup cutoff overridden, keep heartbeat, flag before $8.50 total.
- 2026-12-23T23:31Z Dallas override: do NOT stop/terminate pod, setup cutoff overridden, preserve install/volume on failure pending Dallas decision; flag before $8.50 total. Install still simfoundry env (pytorch3d wheel build), volume 40G/261G, polls <=5min continuing. Est cumulative ~$2.43 ($1.59 prior + ~1.33h retry x $0.63/h).
- 2026-12-23T23:44Z INSTALL_DONE but masked failure: install_simfoundry exit1 at OmniGibson robot assets (pyarrow requires NumPy>=2, env 1.26.4); INSTALL_ENVS_EXIT printed 0 (date substitution masked $?), hunyuan/any6d/da3 never installed, only simfoundry env. Login ok, checkpoints 9/9 downloaded. Volume 77-87G.
- 2026-12-23T23:48Z manual intervention (recorded): fix_install.sh pins pyarrow==17.0.0, reruns robot-assets/franka/yam/faiss tail, then install_everything --only "hunyuan any6d da3", unmasked rc. Est cumulative ~$2.60.
- 2026-12-24T02:08Z fix install: pyarrow/robot/faiss exit0, hunyuan+any6d done, da3 in progress (gsplat build), all 4 envs present, volume 128G/261G. Est cumulative ~$4.08, cap flag $8.50 not approached.
- 2026-12-24T02:50Z fix install DONE rc=0, all 4 envs, volume 131G. Video uploaded sha256 2bd97eea...def3f verified on pod (proxy sendall bug fixed locally for scp). Pipeline A_reconstruction desk_yardstick_retry started ~02:55Z, modified config: s3/s5 detection + s3 frame vlm + s8 front_pick + s11 vlm = gemini-3.5-flash, s7_mesh.low_vram=false, image models unchanged gemini-3-pro-image. Est cumulative ~$4.55.
- 2026-12-24T02:57Z pipeline attempt1 rc=1: stage1b completed 221.8s, stage2 da3 ImportError libEGL.so.1 (open3d). Intervention: apt-get install libegl1 libgl1 libglib2.0-0 libsm6 libxext6 libxrender1 on pod container; open3d imports OK all 4 envs. Full rerun attempt2 (same modified config).
- 2026-12-24T03:08Z pipeline attempt2 rc=1: stages 1b/2/3/4 completed, stage5 AssertionError gemini-3.5-flash not in DETECTION_MODELS whitelist; stage3 VLM also whitelist-failed, heuristic frame fallback (selected_idx 7). Intervention (modified code, labelled): add gemini-3.5-flash to simfoundry/models/vlm.py VERSIONS + 5_decompose_scene.py DETECTION_MODELS on pod, diff saved logs/gemini35_whitelist_patch.diff. Full rerun attempt3. Est cumulative ~$4.74.
- 2026-12-24T03:19Z pipeline attempt3 rc=1: 1b-4 completed (VLM frame0 vs attempt2 heuristic frame7), stage5 refused stale s5_scene decomposition frame7. Intervention: delete stale s5_scene (no s6+ existed), resume --skip-successful attempt4 same modified config+patch.
- 2026-12-24T03:30Z pipeline attempt4 rc=1: stage5 gemini-3-pro-image 429 RESOURCE_EXHAUSTED free-tier quota limit 0 (retry 4h30m, limit 0 = not transient). Intervention (modified config expanded, labelled): s5_scene.removal_model + s6_upsample.model = gemini-2.5-flash-image (code-supported option), delete partial s5, resume --skip-successful attempt5. Est cumulative ~$4.85.
- 2026-12-24T03:43Z pipeline attempt5 rc=1: gemini-2.5-flash-image also 429 free-tier quota limit 0. BLOCKER: both Gemini image models (3-pro-image, 2.5-flash-image) quota 0 on Dallas key; stage5 removal + stage6 upsample cannot run. Options needing Dallas decision: (a) enable Gemini billing/paid key for image models, (b) approve local FLUX.1-Kontext-dev removal/upsample (gated HF + licence check, large download), (c) other image API key. Pod/volume PRESERVED per override, not terminated. Partial outputs copied local results/simfoundry_retry/partial_outputs/desk_partial.tgz sha256 8ea957eb26e02cfe45aceb2752873d4441f5e19059fcd0a31fd8839e2fb78fcf (excl frames_all). Stages 1b-4 complete, stage5 blocked at source upsample call. Est cumulative ~$5.10; $8.50 cap reached ~09:10Z at $0.63/h if pod idles — flag before then.
- 2026-12-24T03:49Z Dallas approved local FLUX, then SWITCHED to paid Gemini instead. Pod q7gg62uvglkmb5 STOPPED (not terminated) 03:49Z, status EXITED, runtime null, actions start/terminate; GPU/compute billing stopped. Network volume 83dob8euon 280GB HIGH_PERFORMANCE CA-MTL-1 preserved with install (154G/261G used, stages1b-4 complete); volume storage still bills (~$0.14/GB/mo HP tier = ~$39/mo pro-rata ~$1.31/day, rate unverified in API). Container disk wiped on stop — resume script reinstalls libEGL apt libs. Est cumulative ~$5.10-5.15, cap flag $8.50 total.
- FLUX check (superseded, no licence accepted by Muse): black-forest-labs/FLUX.1-Kontext-dev gated=auto, FLUX.1 [dev] Non-Commercial License; xxdallasxxxx token whoami 200, model file HEADs 200 (access already granted). Flux resume script prepared results/simfoundry_retry/run_pipeline_resume_flux.sh sha256 3dd65006... (volume copy d67a5bc5... pre-apt-fix, stale).
- Paid-Gemini resume prepared: results/simfoundry_retry/run_pipeline_resume_gemini_paid.sh sha256 19644917..., shipped image model gemini-3-pro-image (s5+s6), modified VLM gemini-3.5-flash labelled, deletes partial s5_scene, --skip-successful. Upload to /workspace on pod restart before running (pod stopped, cannot upload now).
- Dallas steps: enable billing/add money on Google project owning GEMINI_API_KEY (free-tier image quota limit 0); if new key issued, update GEMINI_API_KEY env in RunPod pod simfoundry-yardstick-retry; do NOT start pod himself unless told — Muse starts, uploads script, resumes. Gemini API charges are separate from RunPod $8.50 cap.
- 2026-12-24T04:05:17Z Dallas added $10 Gemini billing Tier1 same project/key. Old pod q7gg62uvglkmb5 start failed repeatedly 400 host no free GPUs. Created new A40 pod o98guzs40mce98 simfoundry-yardstick-resume CA-MTL-1 same volume 83dob8euon mounted /workspace, resume script uploaded. PAUSED: Dallas enter HF_TOKEN + GEMINI_API_KEY env in NEW pod (secrets not transferred), save/restart, reply entered. Old pod stopped preserved. Est cumulative ~$5.10 + new pod $0.59/h, cap flag $8.50.
- 2026-12-24T04:41Z Dallas keys entered new pod o98guzs40mce98 (names only verified). Resume paid Gemini: stage5 4m57s, stage6/7/8 all 5 objects, stage11 URDF + stage12 physics completed. Stage13 USD import SIGSEGV in og_asset_import (clear_water_bottle) twice, persists after libXt/libGLU apt fix. Raw output frozen local results/simfoundry_retry/raw_output/desk_simfoundry_raw.tgz sha256 c75b0a1c57f1ed158c03061759ebf8b466ad53480a035e66c8132d0f849d9d55 (170MB, excl s1_video). Score: reports/SIMFOUNDRY_DESK_SCORE.md. Est cumulative RunPod ~$6.15, cap $8.50 not imminent. Pod/volume NOT terminated per Dallas instruction; pod still billing $0.59/h + volume — Dallas decision to stop.

## Stage13 fix attempt 2026-12-24T14:04:18Z — BLOCKED Runpod balance
Dallas: keep running for stage13 fix. Resume pod o98guzs40mce98 gone; old exited pod q7gg62uvglkmb5 still has volume 83dob8euon mounted /workspace + SSH env keys, GEMINI_API_KEY env present (name only), HF_TOKEN absent in env list. Start old pod -> HTTP 402 "account balance too low to rent a pod". No pod running, volume NOT terminated, storage ~$1.31/day. Est cumulative ~$6.15, cap flag $8.50.
Diagnosis from frozen logs: 1st stage13 crash libGLU.so.1 missing (rtx.neuraylib/MDL load fail); after apt libglu1-mesa etc, 2nd crash SIGSEGV in librtx.scenedb.plugin.so carbOnPluginStartup / carb.scenerenderer-rtx shutdown during og_asset_import clear_water_bottle — Isaac RTX renderer plugin headless crash, not asset-specific evidence. Fix plan on funded pod: start old pod (no Dallas keys needed for local stage13; HF/Gemini not used by og_asset_import), apt EGL/GL libs, retry stage13 with RTX/rendering disabled (headless/no-viewport Kit args or disable omni.hydra.rtx/rtx.scenedb extensions), heartbeat polls, freeze USD output hash. If new pod instead: Dallas re-enters HF_TOKEN+GEMINI_API_KEY env.
Blocker: Dallas add Runpod funds (balance too low despite est spend $6.15 < $8.50 cap; volume billing continues).

## Stage13 fix DONE 2026-12-24T14:25Z — USD complete, alternate-format inspection
Dallas added $10 RunPod. Old pod q7gg62uvglkmb5 start 400 host no free GPUs;
new A40 pod ti2fycmv4v7axj CA-MTL-1 $0.59/h on volume 83dob8euon /workspace.
Fix (labelled): apt GL/X libs + Xvfb :99; og_asset_import forces
OMNIGIBSON_HEADLESS=1 + Kit excluded omni.hydra.rtx/omni.rtx.settings.core/
omni.rtx.window.settings + hideUi + renderer disabled; kit file
settings.app.extensions excluded same list; simulator disable_viewport_updates.
Attempts: args-only SIGSEGV rc139; +viewport.window excluded exit1; trimmed
list bottle exit0, full stage13 exit0 14:17-14:25Z all 5 USDs.
Frozen local results/simfoundry_retry/stage13_usd/desk_s13_usd.tgz sha256
7a4861ddf255d506d2032dfe28daf3b0d985ae02d20ac49dde0c4a9f04592708 (44MB).
USD vs URDF: identities/mass/inertia preserved, mpu=1.0 upAxis=Z, object-local
frames (no scene placement), sorted bbox = scored dims. Original bundle/score
untouched. Addendum reports/STAGE13_USD_ADDENDUM.md. Est cumulative ~$6.40,
cap flag $8.50, pod left running per instruction, volume NOT terminated.
Recommendation: stop pod on Dallas go; keep volume 2-3d only for stage14,
else delete volume+exited pods (USD/logs frozen local).

## RTX render attempt 2026-12-24T15:49-16:01Z — RTX crashed, textured fallback done
Dallas approved restart pod for Isaac RTX render. A40 pods ti2/q7 start 400 host
no free GPUs x5 retries; A40 create CA-MTL-1 unavailable. Only CA-MTL-1 GPU in
catalog: H100 80GB secure $4.39/h LOW. Created pod z1l86g0kqxo89w on volume
83dob8euon, strict budget (cap headroom ~$1.95).
Assembled render-only USD referencing frozen s13 USDs at frozen s14 settled
poses (Franka robot0 excluded, s14 default add; floor/light added for render).
Isaac Sim 5.1 SimulationApp headless RTX: attempt1 RaytracedLighting and
attempt2 minimal config both GPU crash VkResult ERROR_DEVICE_LOST during
startup (before scene open), rc139, 0 frames. Driver 595.112.07 H100.
Exact blocker: Isaac RTX/Vulkan renderer crashes in this env/host; same class
as stage13 RTX plugin crash on A40.
Fallback on same pod (labelled, NOT RTX): pyrender EGL textured s13 visual
meshes at frozen s14 settled poses, 48 orbit + 4 stills 1280x720 + mp4.
Output tgz sha256 7a1f6bbeafa23f2ae832d6a5c5c421e65d7cd459f740f814c6d875b3ce04fd0a
verified local. Selected PNGs results/simfoundry_retry/visual_record/textured/;
mp4 there locally, gitignored (*.mp4) excluded from push.
Pod stopped EXITED 16:00Z, volume preserved. H100 ~7.5min ~$0.55; est
cumulative ~$7.10 under $8.50 cap. No move/repair/rescore; original frozen
bundle/score untouched.

## RTX driver check 2026-12-24T16:09-16:12Z — BLOCKED host driver 595
ChatGPT lead: Isaac Sim 5.1 validated driver 580.65.06; R590/595 crashes RTX
renderer startup; A40 (RTX-capable) preferred over H100 (compute).
Catalog live: NVIDIA A40 CA-MTL-1 (volume datacenter) LOW, secure $0.59/h,
cudaVersions only 13.2 available — no 580/CUDA<13.2 host selectable there.
Existing A40 pod ti2fycmv4v7axj start 400 (host GPU gone). Created A40 pod
2nlzilb78juo38 on volume 83dob8euon solely to check host driver:
nvidia-smi = NVIDIA A40, driver 595.112.13, CUDA 13.2. No Xid lines returned
(container dmesg may be restricted). Per instruction, NO RTX render attempted
on incompatible driver. Pod stopped EXITED, runtime null, volume preserved.
Cost ~3min A40 ~$0.03; est cumulative ~$7.13 under $8.50 cap.
Exact blocker: volume pinned to CA-MTL-1 where A40 hosts run driver 595;
Isaac 5.1 RTX needs 580-class host. Options: wait/retry for 580 host in
CA-MTL-1 (catalog CUDA<13.2), copy scene assets to another datacenter with
580 A40/RTX host (new volume/upload, cost), or accept pyrender textured
fallback already pushed (da18332). No new visuals this check.

## Update 2026-12-24 — Isaac RTX render via Isaac Sim 6.2 (580-host pivot)
No RunPod RTX host with CUDA<13.2/driver580 was actually in stock: catalog showed
RTX 5080 (CUDA 13.0) and RTX 4000 Ada (CUDA 12.8) LOW with no datacenters, all
create attempts 400 no instances. Pivot (Dallas approved extra cost, allow-all):
Isaac Sim 6.2.0 is tested on Linux driver 595.58, so rendered on A40 driver
595.112.13 (pod 1yaljknn627rnw, CA-MTL-1, $0.59/h, no volume) with minimal
pip install isaacsim[all,extscache]==6.2.0.0 in Python 3.12 venv, frozen
stage13 USDs + stage14 settled poses copied in (sha-verified bundle).
Assemble fixes: ClearXformOpOrder + quatd orient precision. OmniGibson MDL
module missing in Isaac 6.2 -> objects rendered white; render-only per-object
diffuse color override applied (keyboard black, cap beige, box blue, bottle
cyan, arm white), floor/light render-only, Franka excluded, no move/repair/
rescore. Result: 48 orbit frames + 4 stills RTX rendered, orbit mp4 made.
still_front camera framing misses objects; orbit frames show all 5 objects.
Frames bundle on pod sha256 56633297... (9.4MB, not pulled; subset local).
Pod stopped EXITED. Est. this pod ~0.42h x $0.59 ~ $0.25; cumulative ~$7.39.
Visuals: results/simfoundry_retry/visual_record/rtx62/

## Cleanup 2026-12-24 — audit written, volume + exited pods deleted
One-capture audit reports/ONE_CAPTURE_AUDIT_20261224.md. Local hashes verified (raw c75b0a1c, s13 7a4861dd, s14 fa6b639f), logs/visuals intact, tests 32/32. Deleted 5 exited pods + volume 83dob8euon; API verify 0 pods / 0 volumes, billing stopped. Est cumulative ~$7.39.
