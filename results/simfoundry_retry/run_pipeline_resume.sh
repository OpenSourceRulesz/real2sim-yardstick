#!/bin/bash
set -u
export HOME=/workspace/home
mkdir -p $HOME /workspace/logs
LOG=/workspace/logs/pipeline_$(date -u +%Y%m%dT%H%M%SZ).log
echo "$LOG" > /workspace/logs/pipeline_log_path.txt
exec >>$LOG 2>&1
echo "$(date -u +%FT%TZ) PIPELINE_START log=$LOG scene=desk_yardstick_retry modified_gemini_config=vlm_detection_gemini-3.5-flash s7_mesh.low_vram=false s5_scene.removal_model=gemini-2.5-flash-image s6_upsample.model=gemini-2.5-flash-image image_models_unchanged=gemini-3-pro-image"
while IFS= read -r -d '' kv; do case "$kv" in HF_TOKEN=*|GEMINI_API_KEY=*) export "$kv";; esac; done </proc/1/environ
echo "env_present HF_TOKEN=$([ -n "${HF_TOKEN:-}" ] && echo yes || echo no) GEMINI_API_KEY=$([ -n "${GEMINI_API_KEY:-}" ] && echo yes || echo no)"
export PATH=/workspace/miniforge3/bin:$PATH
export MAMBA_ROOT_PREFIX=/workspace/miniforge3
export HF_HOME=/workspace/hf_cache
export OMNI_KIT_ACCEPT_EULA=YES
cd /workspace/SimFoundry
echo "head=$(git rev-parse HEAD)"
bash scripts/pipeline/A_reconstruction/run.sh --skip-successful --scene-name desk_yardstick_retry --video-fpath /workspace/input/desk_yardstick_retry.mp4 -- -- s3_ground.detection_model=gemini-3.5-flash s3_ground.frame_selection.vlm_model=gemini-3.5-flash s5_scene.detection_model=gemini-3.5-flash s8_pose.front_pick_model=gemini-3.5-flash s11_sim.vlm_model=gemini-3.5-flash s7_mesh.low_vram=false s5_scene.removal_model=gemini-2.5-flash-image s6_upsample.model=gemini-2.5-flash-image
rc=$?
echo "$(date -u +%FT%TZ) PIPELINE_EXIT=$rc"
ls -R /workspace/SimFoundry/Data/desk_yardstick_retry 2>/dev/null | head -n 200
df -h /workspace | tail -1
echo "$(date -u +%FT%TZ) PIPELINE_DONE rc=$rc"
