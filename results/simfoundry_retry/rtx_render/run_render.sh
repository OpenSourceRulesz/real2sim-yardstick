#!/bin/bash
set -u
export HOME=/workspace/home; mkdir -p "$HOME" /workspace/logs /workspace/rtx_render_frames
LOG=/workspace/logs/rtx_render_$(date -u +%Y%m%dT%H%M%SZ).log; echo "$LOG" > /workspace/logs/rtx_render_log_path.txt
exec >>"$LOG" 2>&1
echo "$(date -u +%FT%TZ) RTX_RENDER_START pod=z1l86g0kqxo89w H100"
nvidia-smi -L; df -h /workspace | tail -1
apt-get update -qq && apt-get install -y -qq libegl1 libgl1 libglib2.0-0 libsm6 libxext6 libxrender1 libxt6 libglu1-mesa libx11-6 libxi6 libxrandr2 libxcursor1 libxinerama1 xvfb xauth ffmpeg
echo "apt_rc=$?"
Xvfb :99 -screen 0 1280x720x24 > /workspace/logs/xvfb_rtx.log 2>&1 & sleep 2; export DISPLAY=:99
export PATH=/workspace/miniforge3/bin:$PATH MAMBA_ROOT_PREFIX=/workspace/miniforge3 HF_HOME=/workspace/hf_cache OMNI_KIT_ACCEPT_EULA=YES
cd /workspace/SimFoundry
mamba run -n simfoundry python /workspace/rtx_render/assemble_scene.py; echo "assemble_rc=$?"
ls -lh /workspace/SimFoundry/Data/desk_yardstick_retry/rtx_render_scene.usda
timeout 900 mamba run -n simfoundry python /workspace/rtx_render/render_orbit.py; echo "render_rc=$?"
ls -lh /workspace/rtx_render_frames/ | head -60
echo "$(date -u +%FT%TZ) RTX_RENDER_DONE"
