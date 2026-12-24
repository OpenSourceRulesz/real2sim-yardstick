#!/bin/bash
# SimFoundry desk yardstick resume — MODIFIED CONFIGURATION (labelled):
#   modified_gemini_config: vlm/detection = gemini-3.5-flash (+ whitelist patch on volume)
#   modified_image_model:   s5 removal + s6 upsample = local FLUX.1-Kontext-dev
#                           (black-forest-labs/FLUX.1-Kontext-dev, FLUX.1 [dev]
#                            Non-Commercial License; Dallas approved local FLUX
#                            2026-12-23; Gemini image models quota 0 on free key)
#   s5 prompt order [outline,bbox] per upstream cfg note (mask not stable for FLUX)
# Not as-shipped SimFoundry. Video-only; manifest withheld until raw output frozen.
set -u
export HOME=/workspace/home
mkdir -p "$HOME" /workspace/logs
LOG=/workspace/logs/pipeline_flux_$(date -u +%Y%m%dT%H%M%SZ).log
echo "$LOG" > /workspace/logs/pipeline_log_path.txt
exec >>"$LOG" 2>&1
echo "$(date -u +%FT%TZ) PIPELINE_START log=$LOG scene=desk_yardstick_retry modified_gemini_config=vlm_detection_gemini-3.5-flash modified_image_model=flux_local_FLUX.1-Kontext-dev s5_scene.removal_model=flux s6_upsample.model=flux s5_scene.obj_removal_prompt_order=[outline,bbox] s7_mesh.low_vram=false"
while IFS= read -r -d '' kv; do
  case "$kv" in
    HF_TOKEN=*|GEMINI_API_KEY=*) export "$kv" ;;
  esac
done </proc/1/environ
echo "env_present HF_TOKEN=$([ -n "${HF_TOKEN:-}" ] && echo yes || echo NO) GEMINI_API_KEY=$([ -n "${GEMINI_API_KEY:-}" ] && echo yes || echo NO)"
export PATH=/workspace/miniforge3/bin:$PATH
export MAMBA_ROOT_PREFIX=/workspace/miniforge3
export HF_HOME=/workspace/hf_cache
export OMNI_KIT_ACCEPT_EULA=YES
# Preflight: FLUX gated access must already be granted to the HF account.
# This script does NOT accept licence terms; if this fails, Dallas must
# agree at https://huggingface.co/black-forest-labs/FLUX.1-Kontext-dev
python3 - <<'PY'
import os, sys, urllib.request
tok = os.environ.get("HF_TOKEN", "")
req = urllib.request.Request(
    "https://huggingface.co/black-forest-labs/FLUX.1-Kontext-dev/resolve/main/model_index.json",
    method="HEAD", headers={"Authorization": f"Bearer {tok}"})
try:
    with urllib.request.urlopen(req, timeout=30) as r:
        print(f"flux_access_preflight HEAD model_index.json {r.status}")
except Exception as e:
    print(f"flux_access_preflight FAILED {getattr(e, 'code', type(e).__name__)} — licence acceptance needed by Dallas, not done by script")
    sys.exit(2)
PY
rc=$?
if [ $rc -ne 0 ]; then echo "$(date -u +%FT%TZ) PIPELINE_ABORT flux_preflight_rc=$rc"; exit $rc; fi
# Pod stop wipes container disk: reinstall stage-2 EGL libs (attempt1 fix).
apt-get update -qq && apt-get install -y -qq libegl1 libgl1 libglib2.0-0 libsm6 libxext6 libxrender1
cd /workspace/SimFoundry
echo "head=$(git rev-parse HEAD)"
# Remove partial stage-5 output from quota-blocked Gemini attempts only.
rm -rf /workspace/SimFoundry/Data/desk_yardstick_retry/s5_scene
bash scripts/pipeline/A_reconstruction/run.sh --skip-successful --scene-name desk_yardstick_retry --video-fpath /workspace/input/desk_yardstick_retry.mp4 -- -- s3_ground.detection_model=gemini-3.5-flash s3_ground.frame_selection.vlm_model=gemini-3.5-flash s5_scene.detection_model=gemini-3.5-flash s8_pose.front_pick_model=gemini-3.5-flash s11_sim.vlm_model=gemini-3.5-flash s7_mesh.low_vram=false s5_scene.removal_model=flux s6_upsample.model=flux 's5_scene.obj_removal_prompt_order=[outline,bbox]'
rc=$?
echo "$(date -u +%FT%TZ) PIPELINE_EXIT=$rc"
ls -R /workspace/SimFoundry/Data/desk_yardstick_retry 2>/dev/null | head -n 200
df -h /workspace | tail -1
echo "$(date -u +%FT%TZ) PIPELINE_DONE rc=$rc"
exit $rc
