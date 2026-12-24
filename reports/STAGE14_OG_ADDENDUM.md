# Stage 14 OG scene addendum — 2026-12-24

Original frozen bundle/score untouched. One capture. Stage 14 assembled the
frozen s13 USD objects into an OmniGibson scene at s12 poses, settled 100
steps, saved `reconstructed_og_scene.json` + `settled_poses.json`.
Output is OG scene JSON referencing dataset USDs (scale 1,1,1), not a
standalone scene USD. Frozen: `results/simfoundry_retry/stage14_og/desk_s14_og.tgz`
sha256 `fa6b639f87390bebf0dfd69fb88388b69b3073682d5ea167d9e5a71a336b2627`.
Comparison: `results/simfoundry_retry/stage14_og/stage14_comparison.json`.
Run script `results/simfoundry_retry/stage14_run.sh` sha256
`d1a5a59d91f50d736cd9f06688d3a46f9c9b066bb6c6f8a5d5efad7e2fbdbbfc`;
logs `results/simfoundry_retry/logs/stage14_20261224T1*.log`.

## Attempts / exact headless config (labelled interventions)
Pod `ti2fycmv4v7axj` A40 $0.59/h, volume `83dob8euon`. Reused stage13fix:
RTX extensions excluded in kit file, `disable_viewport_updates=True`,
`OMNIGIBSON_HEADLESS=1`, apt GL/X libs, Xvfb :99.
1. `capture_image=false` only → fail exit 139: `env.reset` robot
   vision-sensor replicator annotator None-overscan TypeError, shutdown SIGSEGV.
2. + robot `obs_modalities=[proprio]` → fail exit 139, same via external
   VisionSensors `get_obs`.
3. + `external_sensors_cfg=none_headless` (empty list yaml written by run
   script) → **success rc0** 15:07:31Z, pipeline wall ~2m35s.
Modified Gemini config labelled as before (not used by s14). Franka robot0
included per s14 default, placed (-1,0,0); no table, no GS background.

## Comparison vs frozen URDF/metadata + GT
- Identities/count: **match** 5/5 DatasetObjects (keyboard gzczwj, cap
  ajejns, box kjusrl, arm glhrek, bottle sfveqb) + added Franka.
- Settled transforms vs s12 poses (mm): keyboard (0,0,-1.0), box
  (0,0,-1.0), bottle (-1.4,+3.9,-1.6), cap (+0.6,-15.2,-18.2),
  arm clutter (+3.0,-14.7,-6.7). Cap/arm moved most in settle; all asleep.
- Long-axis (scene x) spacing vs GT tape centres: bottle→keyboard
  273.1 vs 231.8 mm (+41.3, GT pair unc RSS 15.0); keyboard→cap 208.5 vs
  152.4 (+56.1, unc 22.9); cap→box 272.5 vs 244.5 (+28.0, unc 23.8);
  span 754.2 vs 628.7 (+125.5, +20%). Same scale stretch as frozen score;
  s14 neither fixes nor materially worsens it. Sideways provisional, unscored.
- Units/up-axis: not explicit in scene JSON; OG metres/Z-up by construction;
  referenced USDs metersPerUnit=1.0, upAxis=Z (s13 check). **Match by reference.**
- Mass/inertia: absent from scene JSON; **match by reference** to s13 USDs
  (exact vs URDF), not independently re-measured in s14.
- Collision/physics: rigid DatasetObjects settled 100 steps, friction set
  from s11 metadata (values not logged); collision geometry **not
  independently checked** in s14.
- Not checked: preview image (capture off), vision sensors (disabled),
  standalone USD export.

## Cost / volume
Runtime stage14 attempts 14:54–15:08Z (~0.23 h pod ≈ $0.14). Est. cumulative
RunPod ≈ $6.55, under $8.50 cap flag. Pod stopped after completion (see
heartbeat); volume retained only pending Dallas decision — no approved next
step needs it now that s14 output/logs are frozen local. Recommendation:
delete volume + exited pods unless a further OG/teleop step is approved
($1.31/day vs multi-hour reinstall).
