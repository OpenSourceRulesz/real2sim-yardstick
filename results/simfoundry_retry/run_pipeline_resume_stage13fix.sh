#!/bin/bash
# SimFoundry desk yardstick resume — PAID GEMINI image models (Dallas switch
# 2026-12-23, supersedes local FLUX plan).
#   image models: SHIPPED defaults s5_scene.removal_model=gemini-3-pro-image
#                 s6_upsample.model=gemini-3-pro-image (explicit, = cfg default)
#   modified_gemini_config (labelled): vlm/detection = gemini-3.5-flash
#                 (+ whitelist patch already on volume)
# Requires GEMINI_API_KEY from a BILLING-ENABLED Google project: free-tier
# image quota is limit 0 (429 on gemini-3-pro-image + gemini-2.5-flash-image).
# Video-only; manifest withheld until raw output frozen/hashed.
set -u
export HOME=/workspace/home
mkdir -p "$HOME" /workspace/logs
LOG=/workspace/logs/pipeline_gemini_paid_$(date -u +%Y%m%dT%H%M%SZ).log
echo "$LOG" > /workspace/logs/pipeline_log_path.txt
exec >>"$LOG" 2>&1
echo "$(date -u +%FT%TZ) PIPELINE_START log=$LOG scene=desk_yardstick_retry modified_gemini_config=vlm_detection_gemini-3.5-flash shipped_image_model=gemini-3-pro-image s5_scene.removal_model=gemini-3-pro-image s6_upsample.model=gemini-3-pro-image s7_mesh.low_vram=false"
while IFS= read -r -d '' kv; do
  case "$kv" in
    HF_TOKEN=*|GEMINI_API_KEY=*) export "$kv" ;;
  esac
done </proc/1/environ
echo "env_present HF_TOKEN=$([ -n "${HF_TOKEN:-}" ] && echo yes || echo NO) GEMINI_API_KEY=$([ -n "${GEMINI_API_KEY:-}" ] && echo yes || echo NO)"
if [ -z "${GEMINI_API_KEY:-}" ]; then echo "PIPELINE_ABORT no GEMINI_API_KEY in pod env"; exit 2; fi
export PATH=/workspace/miniforge3/bin:$PATH
export MAMBA_ROOT_PREFIX=/workspace/miniforge3
export HF_HOME=/workspace/hf_cache
export OMNI_KIT_ACCEPT_EULA=YES
# Pod stop wipes container disk: reinstall stage-2 EGL libs (attempt1 fix).
apt-get update -qq && apt-get install -y -qq libegl1 libgl1 libglib2.0-0 libsm6 libxext6 libxrender1 libxt6 libglu1-mesa libx11-6 libxi6 libxrandr2 libxcursor1 libxinerama1
cd /workspace/SimFoundry
echo "head=$(git rev-parse HEAD)"
# Remove partial stage-5 output from quota-blocked free-tier attempts only.
echo keeping_s5_resume_stage13fix
bash scripts/pipeline/A_reconstruction/run.sh --skip-successful --scene-name desk_yardstick_retry --video-fpath /workspace/input/desk_yardstick_retry.mp4 -- -- s3_ground.detection_model=gemini-3.5-flash s3_ground.frame_selection.vlm_model=gemini-3.5-flash s5_scene.detection_model=gemini-3.5-flash s8_pose.front_pick_model=gemini-3.5-flash s11_sim.vlm_model=gemini-3.5-flash s7_mesh.low_vram=false s5_scene.removal_model=gemini-3-pro-image s6_upsample.model=gemini-3-pro-image
rc=$?
echo "$(date -u +%FT%TZ) PIPELINE_EXIT=$rc"
ls -R /workspace/SimFoundry/Data/desk_yardstick_retry 2>/dev/null | head -n 200
df -h /workspace | tail -1
echo "$(date -u +%FT%TZ) PIPELINE_DONE rc=$rc"
exit $rc
