#!/bin/bash
# Stage14 OG scene placement — headless workaround (labelled interventions):
# - Reuses stage13fix volume patches: kit excluded RTX extensions
#   [omni.hydra.rtx, omni.rtx.settings.core, omni.rtx.window.settings],
#   OmniGibson simulator disable_viewport_updates=True, OMNIGIBSON_HEADLESS=1.
# - apt GL/X libs + Xvfb :99 (container disk may be wiped on pod stop).
# - s14_og.capture_image=false (renderer disabled headless; no preview PNG).
# - Attempt2: s14_og.robot_config.obs_modalities=[proprio] — attempt1 crashed
#   env.reset->robot vision sensor replicator annotator None overscan TypeError
#   then shutdown SIGSEGV 139 (renderer disabled). Proprio keeps robot placed.
# - Attempt3: external_sensors_cfg=none_headless (empty list yaml written by
#   this script) — attempt2 same crash via external VisionSensors in get_obs.
# - Modified Gemini config labelled (vlm/detection gemini-3.5-flash +
#   whitelist patch); shipped image model gemini-3-pro-image (not used s14).
# Original frozen bundle/score untouched; s14 writes only s14_og/.
set -u
export HOME=/workspace/home
mkdir -p "$HOME" /workspace/logs
LOG=/workspace/logs/stage14_$(date -u +%Y%m%dT%H%M%SZ).log
echo "$LOG" > /workspace/logs/stage14_log_path.txt
exec >>"$LOG" 2>&1
echo "$(date -u +%FT%TZ) STAGE14_START log=$LOG pod=ti2fycmv4v7axj scene=desk_yardstick_retry capture_image=false headless_rtx_excluded"
export PATH=/workspace/miniforge3/bin:$PATH
export MAMBA_ROOT_PREFIX=/workspace/miniforge3
export HF_HOME=/workspace/hf_cache
export OMNI_KIT_ACCEPT_EULA=YES
export OMNIGIBSON_HEADLESS=1
apt-get update -qq && apt-get install -y -qq libegl1 libgl1 libglib2.0-0 libsm6 libxext6 libxrender1 libxt6 libglu1-mesa libx11-6 libxi6 libxrandr2 libxcursor1 libxinerama1 xvfb xauth
echo "apt_rc=$?"
cd /workspace/SimFoundry
echo "head=$(git rev-parse HEAD)"
git status --porcelain
git diff > /workspace/logs/stage14_git_diff.patch || true
grep -n excluded deps/BEHAVIOR-1K/OmniGibson/omnigibson/omnigibson_5_1_0.kit
grep -n disable_viewport_updates deps/BEHAVIOR-1K/OmniGibson/omnigibson/simulator.py | head -3
if ! pgrep -f "Xvfb :99" >/dev/null; then
  Xvfb :99 -screen 0 1280x720x24 > /workspace/logs/xvfb_stage14.log 2>&1 &
  sleep 2
fi
export DISPLAY=:99
echo "DISPLAY=$DISPLAY"
printf 'external_sensors: []\n' > scripts/cfg/external_sensors/none_headless.yaml
cat scripts/cfg/external_sensors/none_headless.yaml
echo "$(date -u +%FT%TZ) STAGE14_PIPELINE_START"
timeout 3600 bash scripts/pipeline/A_reconstruction/run.sh --include 14 --skip-successful \
  --scene-name desk_yardstick_retry \
  --video-fpath /workspace/input/desk_yardstick_retry.mp4 -- \
  s3_ground.detection_model=gemini-3.5-flash s3_ground.frame_selection.vlm_model=gemini-3.5-flash \
  s5_scene.detection_model=gemini-3.5-flash s8_pose.front_pick_model=gemini-3.5-flash \
  s11_sim.vlm_model=gemini-3.5-flash s7_mesh.low_vram=false \
  s5_scene.removal_model=gemini-3-pro-image s6_upsample.model=gemini-3-pro-image \
  s14_og.capture_image=false 's14_og.robot_config.obs_modalities=[proprio]' \
  s14_og.external_sensors_cfg=none_headless
rc=$?
echo "$(date -u +%FT%TZ) STAGE14_EXIT=$rc"
find /workspace/SimFoundry/Data/desk_yardstick_retry/s14_og -type f 2>/dev/null | head -100
cat /workspace/SimFoundry/Data/desk_yardstick_retry/s14_og/settled_poses.json 2>/dev/null
df -h /workspace | tail -1
echo "$(date -u +%FT%TZ) STAGE14_DONE rc=$rc"
exit $rc
