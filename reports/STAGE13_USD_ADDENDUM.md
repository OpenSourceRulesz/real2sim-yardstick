# Stage 13 USD addendum — 2026-12-24 (alternate-format inspection, frozen scene only)

Original bundle/score untouched: raw tgz sha256
`c75b0a1c57f1ed158c03061759ebf8b466ad53480a035e66c8132d0f849d9d55`,
score in `SIMFOUNDRY_DESK_SCORE.md` unchanged. This addendum is a
headless-workaround format inspection of the same frozen desk scene,
one capture only. No silent repair, no score replacement.

## What fixed stage 13 (exact config, labelled interventions)
Pod: old exited pod `q7gg62uvglkmb5` host had no free GPUs (400), so new
A40 pod `ti2fycmv4v7axj` (CA-MTL-1, $0.59/h) on preserved volume
`83dob8euon` mounted `/workspace`. No HF/Gemini keys needed (local import).
Crash was `librtx.scenedb.plugin.so carbOnPluginStartup` SIGSEGV in
`_wait_for_viewport` during SimulationApp init, headless.

Interventions (diffs in `results/simfoundry_retry/logs/stage13fix_*_patch.diff`,
run script `results/simfoundry_retry/stage13fix_run.sh` sha256
`30d1812a9e223c1aec4d308e3fa87c92b605f31077e7a4556eae2e9e005b3da6`):
1. apt: libegl1 libgl1 libglib2.0-0 libsm6 libxext6 libxrender1 libxt6
   libglu1-mesa libx11-6 libxi6 libxrandr2 libxcursor1 libxinerama1 xvfb xauth;
   Xvfb :99 1280x720, DISPLAY=:99.
2. `simfoundry/utils/og_asset_import.py`: force `OMNIGIBSON_HEADLESS=1`,
   append Kit args before importing omnigibson:
   `--/app/extensions/excluded=["omni.hydra.rtx","omni.rtx.settings.core","omni.rtx.window.settings"]`,
   `--/app/window/hideUi=true`, `--/renderer/enabled=false`.
3. OmniGibson kit file `omnigibson_5_1_0.kit` `[settings.app.extensions]`:
   `excluded = ["omni.hydra.rtx", "omni.rtx.settings.core", "omni.rtx.window.settings"]`
   (excluding `omni.kit.viewport.window`/`isaacsim.sensors.rtx` broke
   vision_sensor/sensor imports — kept those).
4. OmniGibson `simulator.py` `_launch_app` config_kwargs +=
   `"disable_viewport_updates": True` (headless already true).

Attempts: (1) excluded-args only + Xvfb → SIGSEGV rc139 (args alone did not
exclude); (2) kit excluded incl. viewport.window → exit 1
`lazy_omni.kit.viewport has no attribute window`; (3) trimmed excluded list
above → bottle test exit 0, full stage 13 exit 0, all 5 objects
14:17–14:25Z. Logs: `results/simfoundry_retry/logs/stage13fix_20261224T14*.log`.

## Frozen USD output
`results/simfoundry_retry/stage13_usd/desk_s13_usd.tgz` (44 MB) sha256
`7a4861ddf255d506d2032dfe28daf3b0d985ae02d20ac49dde0c4a9f04592708`,
copied local and hash-verified. Per-object USDs under
`s13_usd/objects/<category>/<model>/usd/<model>.usd` (5/5).

## USD vs URDF comparison (inspection only)
Machine-readable: `results/simfoundry_retry/stage13_usd/usd_vs_urdf.json`
(pxr Usd.Stage.Open, no app launch).

| object/model | URDF mass kg | USD mass kg | USD bbox mm (x/y/z) | sorted |
|---|---|---|---|---|
| black_midi_keyboard/gzczwj | 0.75 | 0.75 | 363.4/192.9/72.9 | 72.9/192.9/363.4 |
| beige_baseball_cap/ajejns | 0.10 | 0.10 | 201.6/325.1/171.9 | 171.9/201.6/325.1 |
| clear_plastic_box/kjusrl | 0.22 | 0.22 | 201.6/132.4/84.9 | 84.9/132.4/201.6 |
| white_robotic_arm/glhrek | 1.86 | 1.86 | 118.0/289.8/141.9 | 118.0/141.9/289.8 |
| clear_water_bottle/sfveqb | 0.54 | 0.54 | 75.7/76.3/221.6 | 75.7/76.3/221.6 |

- Identities preserved 5/5 (category/model, single `link_textured_mesh`).
- Mass + diagonal inertia preserved exactly URDF→USD (float32 rounding);
  rigid-body API present; density 0.0 (mass authored directly).
- Units/frame: metersPerUnit=1.0, upAxis=Z all 5. Object-local frames,
  root/link translates 0 — scene placement is NOT in these per-object USDs
  (stage 14 OG scene assembly not run); do not read positions from USD.
- Sorted USD bbox dims match the URDF-based score dims (same overestimates);
  USD conversion neither fixes nor worsens geometry. Score stands as-is.

## ~13 mm identification
No ~13 mm dimension error exists in the frozen score (errors: keyboard
+45.9/+18.3/+24.6, cap +71.1/+23.8/+114.7, box +30.1/+30.8/+2.3, bottle
+18.4/+6.4/+5.8 mm). ~13 mm is a ground-truth uncertainty: ±12.7 mm on
bottle height (error +5.8 mm, inside uncertainty), hat footprint x/y
(errors far beyond it), and keyboard long-axis centre position.
One capture only; no general claim.

## Cost / volume recommendation
Est. cumulative RunPod ≈ $6.40 ($6.15 prior + ~0.4 h new pod at $0.59/h +
volume ~$1.31/day), under $8.50 cap flag; ~$2.10 headroom ≈ 3.5 h pod time.
Pod `ti2fycmv4v7axj` left running per instruction (billing $0.59/h);
volume `83dob8euon` NOT terminated. Recommendation: stop pod when Dallas
says go; keep volume 2–3 days only if stage 14 OG scene assembly is wanted
($1.31/day vs multi-hour reinstall), otherwise delete volume + exited pods —
USD bundle and logs are already frozen local.
