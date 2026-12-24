# Grasp cause-isolation ablation — 2026-12-24 (sim-only)

Question: in the local grasp test (`GRASP_TEST_20261224.md`), does the
fixed plan's failure follow reconstructed **placement** (poses),
reconstructed **geometry** (dims/mass), or their combination — and is
the cap collision a cause or an accompaniment?

This is an **open-loop coordinate grasp**: the plan's grasp coordinates
come from the measured (ground-truth) box centre, executed with no
perception and no feedback. Failure wording must stay that narrow: a
fixed coordinate plan fails when the world it runs in differs from the
world it was planned in. It says nothing about closed-loop, visual
servoing, or real-robot behaviour.

## Setup (evaluation setup, not frozen converter output)

Identical to `scripts/grasp_test.py` except the world construction:
MuJoCo 4.1.0 CPU local, same Cartesian gantry gripper, same open-loop
controller/phases, same physics (friction 0.8 desk/objects, 1.2
fingers), same documented desk surface (top z=0) added to every
condition, same plan (grasp at measured box centre 854,160 mm, place
at 180,400 mm), same 8 gantry starting poses per condition.

Crossed factors:
- **Geometry** = primitive dims + mass. GT: measured manifest.
  Reconstructed: mesh-bound dims + Stage 11 masses.
- **Poses** = object centres. GT: measured long-axis centres (sideways
  provisional, photo estimate). Reconstructed: frozen Stage 14 settled
  poses (bottle anchored to GT bottle, scene-y mirrored to desk frame).

**Exact success rule:** final box centre within 25 mm (XY) of the
place target (180, 400 mm) **and** final box centre height z > 20 mm.
8 trials per condition are 8 starting poses of one deterministic plan,
not a population success-rate estimate.

## Results — every trial

Outcome was identical across all 8 starting poses within each
condition (deterministic open-loop gantry converges to the same plan),
so each row lists trials 0–7 explicitly:

| condition | trials 0–7 | placement err (all trials) | final box centre mm | gripper contacts |
|---|---|---|---|---|
| 1. GT geometry + GT poses | S S S S S S S S (8/8) | 0.0 mm | (180, 400, 41) | fingers–box |
| 2. Reconstructed geometry + reconstructed poses | F F F F F F F F (0/8) | 843.5 mm (box never moved) | (980, 131, 42) | palm + fingers–**cap** |
| 3. GT geometry + reconstructed poses | F F F F F F F F (0/8) | 845.8 mm | (983, 136, 41) | fingers–**cap**, one finger–box graze |
| 4. Reconstructed geometry + GT poses | S S S S S S S S (8/8) | 4.0 mm | (184, 400, 42) | palm + fingers–box |
| Diagnostic (not part of the 2×2): reconstructed geometry + poses, **cap removed** | F F F F F F F F (0/8) | 854.9 mm | (1006, 180, 42) | fingers–box (push, no lift) |

Trial-level records: `results/grasp_ablation/results.json`.
Visuals: `results/grasp_ablation/ablation_contact_sheet_mid.png`,
per-condition `ablation_*_mid/final.png` and `ablation_*.gif`.

![Ablation contact sheet](../results/grasp_ablation/ablation_contact_sheet_mid.png)

## Interpretation — layout vs contact, separated

- **Failure follows placement, not geometry, in this setup.**
  Condition 3 (measured geometry at reconstructed poses) fails the
  same way as the full reconstructed scene; condition 4
  (reconstructed geometry at measured poses) succeeds, with placement
  error degrading only 0.0 → 4.0 mm. Oversized geometry/mass alone
  did not flip this plan.
- **Cap collision accompanies the failure; it is not necessary for
  it.** Removing the cap entirely (diagnostic) still fails 0/8 — the
  fingers graze and push the box to (1006, 180) instead of lifting
  it. In condition 3 the measured-height cap at its reconstructed
  pose still draws finger contact, so contact is a placement
  consequence here, not only a cap-height consequence. The palm
  collision in condition 2 does need the reconstructed cap height
  (172 mm rigid vs 57 mm measured).
- **Do not attribute the failure to long-axis stretch alone.** The
  pose factor bundles all objects' reconstructed centres; the box
  grasp point is 129 mm from the reconstructed box centre = 126 mm
  long-axis offset + 29 mm sideways offset, and the sideways
  reference is provisional (photo estimate, unscored). What is
  established: the full reconstructed placement set makes this fixed
  open-loop coordinate plan fail in this simulator, and reconstructed
  geometry at measured placement does not.
- Sorted bounding-box dimension errors are magnitudes under sorted
  axis matching; they do not identify which physical axis or feature
  is wrong, and this ablation's geometry factor inherits that limit
  (primitive dims from mesh bounds).

## Limits

One capture, one task, one deterministic open-loop plan, primitive
geometry, provisional sideways reference, friction authored (0.8/1.2)
not measured. No real-robot claim, no closed-loop recovery claim, no
general converter-reliability claim. Staged outputs and renders
demonstrate assembly/visualization of frozen geometry and poses; they
do not validate collision geometry, friction, or physical accuracy —
this ablation's contacts are MuJoCo primitive contacts in an
evaluation setup, not validation of the converter's collision meshes.

Files: `scripts/grasp_ablation.py`, `results/grasp_ablation/`
(results.json, contact sheet, per-condition png/gif).
