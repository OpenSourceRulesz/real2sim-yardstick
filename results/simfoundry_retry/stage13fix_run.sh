#!/bin/bash
# Stage13 fix: headless, RTX/rendering disabled. Labelled interventions:
# 1) apt GL/X libs + xvfb (container disk wiped on pod stop)
# 2) patch simfoundry/utils/og_asset_import.py: force OMNIGIBSON_HEADLESS=1 and
#    append Kit --/app/extensions/excluded for RTX hydra extensions before
#    importing omnigibson (crash was librtx.scenedb carbOnPluginStartup SIGSEGV)
set -u
export HOME=/workspace/home
mkdir -p "$HOME" /workspace/logs
LOG=/workspace/logs/stage13fix_$(date -u +%Y%m%dT%H%M%SZ).log
echo "$LOG" > /workspace/logs/stage13fix_log_path.txt
exec >>"$LOG" 2>&1
echo "$(date -u +%FT%TZ) STAGE13FIX_START log=$LOG"
export PATH=/workspace/miniforge3/bin:$PATH
export MAMBA_ROOT_PREFIX=/workspace/miniforge3
export HF_HOME=/workspace/hf_cache
export OMNI_KIT_ACCEPT_EULA=YES
export OMNIGIBSON_HEADLESS=1
apt-get update -qq && apt-get install -y -qq libegl1 libgl1 libglib2.0-0 libsm6 libxext6 libxrender1 libxt6 libglu1-mesa libx11-6 libxi6 libxrandr2 libxcursor1 libxinerama1 xvfb xauth
echo "apt_rc=$?"
cd /workspace/SimFoundry
echo "head=$(git rev-parse HEAD)"
# Patch og_asset_import (idempotent)
python3 - <<'PY'
import pathlib
p = pathlib.Path("simfoundry/utils/og_asset_import.py")
s = p.read_text()
marker = "STAGE13FIX_RTX_EXCLUDED"
if marker not in s:
    old = "    import omnigibson as og\n    from omnigibson.utils.asset_conversion_utils import import_og_asset_from_urdf"
    new = """    # STAGE13FIX_RTX_EXCLUDED (2026-12-24, labelled intervention):
    # librtx.scenedb carbOnPluginStartup SIGSEGV headless; disable RTX rendering.
    import os as _os
    _os.environ["OMNIGIBSON_HEADLESS"] = "1"
    for _ext in ("omni.hydra.rtx", "isaacsim.sensors.rtx", "omni.rtx.settings.core", "omni.rtx.window.settings"):
        sys.argv.append(f"--/app/extensions/excluded={_ext}")
    sys.argv.append("--/app/window/hideUi=true")
    sys.argv.append("--/renderer/enabled=false")
    import omnigibson as og
    from omnigibson.utils.asset_conversion_utils import import_og_asset_from_urdf"""
    assert old in s, "patch anchor not found"
    p.write_text(s.replace(old, new))
    print("patched og_asset_import")
else:
    print("already patched")
PY
git diff -- simfoundry/utils/og_asset_import.py > /workspace/logs/stage13fix_patch.diff || true
cat /workspace/logs/stage13fix_patch.diff
# Xvfb virtual display so GLFW/windowing plugins do not fail
Xvfb :99 -screen 0 1280x720x24 > /workspace/logs/xvfb.log 2>&1 &
XVFB_PID=$!
sleep 2
export DISPLAY=:99
echo "DISPLAY=$DISPLAY xvfb_pid=$XVFB_PID"
# Single-object test first: bottle (the crashing object)
echo "$(date -u +%FT%TZ) TEST_BOTTLE_START"
timeout 900 mamba run -n simfoundry python -m simfoundry.utils.og_asset_import \
  --dataset-name real2sim-assets \
  --asset-path /workspace/SimFoundry/Data/desk_yardstick_retry/s11_sim/objects/clear_water_bottle/sfveqb/urdf/sfveqb.urdf \
  --category clear_water_bottle --model sfveqb \
  --collision-method none --overwrite --asset-pipeline-materials
rc=$?
echo "$(date -u +%FT%TZ) TEST_BOTTLE_EXIT=$rc"
ls -R /workspace/SimFoundry/deps/BEHAVIOR-1K/datasets/real2sim-assets/objects/clear_water_bottle 2>/dev/null | head -40
if [ $rc -ne 0 ]; then
  echo "STAGE13FIX_TEST_FAILED rc=$rc"
  exit $rc
fi
# Full stage 13 only
echo "$(date -u +%FT%TZ) STAGE13_FULL_START"
timeout 3600 bash scripts/pipeline/A_reconstruction/run.sh --include 13 --skip-successful \
  --scene-name desk_yardstick_retry \
  --video-fpath /workspace/input/desk_yardstick_retry.mp4 -- \
  s3_ground.detection_model=gemini-3.5-flash s3_ground.frame_selection.vlm_model=gemini-3.5-flash \
  s5_scene.detection_model=gemini-3.5-flash s8_pose.front_pick_model=gemini-3.5-flash \
  s11_sim.vlm_model=gemini-3.5-flash s7_mesh.low_vram=false \
  s5_scene.removal_model=gemini-3-pro-image s6_upsample.model=gemini-3-pro-image
rc=$?
echo "$(date -u +%FT%TZ) STAGE13_FULL_EXIT=$rc"
find /workspace/SimFoundry/Data/desk_yardstick_retry/s13_usd -type f | head -100
df -h /workspace | tail -1
echo "$(date -u +%FT%TZ) STAGE13FIX_DONE rc=$rc"
exit $rc
