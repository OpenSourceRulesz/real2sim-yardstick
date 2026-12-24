# Local grasp placement test — 2026-12-24 (sim-only)

Question: does the measured reconstruction error change a fixed robot task
outcome in simulation? No real-robot claim. This is an **open-loop
coordinate grasp** — grasp coordinates from the measured box centre,
no perception, no feedback — so the failure wording is: a fixed
coordinate plan fails in a world that differs from its planning world.

## Setup (evaluation setup, not frozen converter output)
- MuJoCo 4.1.0 CPU local, no pod. Same Cartesian gantry gripper, same
  open-loop controller, same physics (friction 0.8 desk/objects, 1.2 fingers),
  same documented desk surface (top z=0) added to both scenes.
- Objects as primitive boxes/cylinder from dims+mass: GT world from measured
  manifest; reconstructed world from frozen Stage 14 settled poses (bottle
  anchored to GT bottle, scene-y mirrored to desk frame), mesh-bound dims,
  Stage 11 masses. Sideways GT positions provisional (photo estimate).
- Task: plan grasp at GT box centre (854,160 mm), place at (180,400 mm).
  Identical plan executed in both worlds. 8 trials/world, varied gantry
  starting poses. Success = final box centre within 25 mm of target, on desk.

## Results
| world | success | placement err | final box centre mm | gripper contacts |
|---|---|---|---|---|
| ground truth | 8/8 | 0.0 mm | (180,400,41) | fingers–box only |
| reconstructed | 0/8 | 843.5 mm (box never moved) | (980,131,42) | fingers + palm on cap |

- Planned grasp point is 129 mm from reconstructed box centre (126 mm
  long-axis stretch + 29 mm sideways), beyond finger opening: grasp misses.
- Gripper instead descends onto the reconstructed cap (172 mm rigid height
  vs 57 mm measured): palm/finger collision with cap in every trial.
- Trials deterministic: starting pose did not change outcome in either world
  (open-loop gantry converges to same plan). 8/8 vs 0/8 is one plan, not a
  success-rate estimate.

## Interpretation
**8/8 versus 0/8 in this deterministic, simulation-only setup** — eight
starting poses of one fixed plan, not a general success-rate estimate.
The full reconstructed scene caused this fixed plan to fail; do not
attribute the failure to layout stretch alone: the 129 mm grasp offset
includes a 29 mm sideways error against a provisional reference, and
the gripper collides with the oversized cap. Cause isolation
(`GRASP_ABLATION_20261224.md`, geometry × pose crossed, cap-removed
diagnostic) separates layout from contact: failure follows
reconstructed placement, reconstructed geometry at measured poses
succeeds, and removing the cap still fails. This does not establish
real-robot behaviour, other controllers (closed-loop/visual servoing
could recover), or general converter reliability. One capture, one
task, primitive geometry.

Files: scripts/grasp_test.py, results/grasp_test/results.json,
grasp_ground_truth.mp4/.gif, grasp_reconstructed.mp4/.gif, *_mid/final.png
(mp4 gitignored, local; gif/png pushed).
