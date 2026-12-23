# Ground Truth — Stage 4 (2026-12-22, online-first)

Reference set built from published measurements only. No purchase, no
credentials, nothing published/pushed. A value with no published
measurement is `unknown` — never inferred, never templated.

## Rigid reference objects (5)

Source for every mass/dimension below: Calli et al. 2015,
*Benchmarking in Manipulation Research: Using the Yale-CMU-Berkeley
Object and Model Set*, IEEE Robotics & Automation Magazine, Table 1.
Primary PDF: https://www.eng.yale.edu/grablab/pubs/Calli_RAM2015.pdf
(Cross-checked against the ICAR 2015 version,
http://www.cs.berkeley.edu/~pabbeel/papers/2015-ICAR-YCB-object-set.pdf —
same values for these five objects.)

| object_id | YCB ID (RAM 2015) | Mass | Published dims (mm, as printed) | Canonical dims x×y×z (m) |
|---|---|---|---|---|
| ycb_003_cracker_box | 3 | 0.411 kg | 60 × 158 × 210 | 0.158 × 0.060 × 0.210 |
| ycb_004_sugar_box | 4 | 0.514 kg | 38 × 89 × 175 | 0.089 × 0.038 × 0.175 |
| ycb_005_tomato_soup_can | 5 | 0.349 kg | 66 × 101 (Ø × height) | 0.066 × 0.066 × 0.101 |
| ycb_006_mustard_bottle | 6 | 0.603 kg | 58 × 95 × 190 | 0.095 × 0.058 × 0.190 |
| ycb_008_pudding_box | 8 | 0.187 kg | 35 × 110 × 89 | 0.110 × 0.035 × 0.089 |

- **Method/uncertainty, honestly:** the table publishes "major
  dimensions and mass"; the sources checked do not state instrument or
  measurement uncertainty. Recorded uncertainty is rounding only
  (±0.5 g, ±0.5 mm). Instance-to-instance spread (a different physical
  cracker box) is unknown and likely larger. Do not quote these as
  ±0.5 mm-accurate for any specific physical copy.
- **Axis convention is authored:** canonical x=width, y=depth,
  z=height. The published order is preserved per object in the JSON
  (`reference.published_dims_mm_as_printed`). A converter output must
  be axis-aligned to the same convention before per-axis dimension
  comparison means anything; otherwise compare sorted dimensions and
  say so. Axis mismatch is an evaluator/alignment issue, not a
  converter defect.
- **Version pin matters:** the early arXiv version (1502.03143) lists
  different values for some objects (e.g. cracker box 453 g,
  60×160×230; mustard 431 g, 50×85×175) and different IDs. Later
  datasets (DexYCB etc.) renumber again. This set pins RAM 2015 IDs
  and values; do not mix tables.
- **Unknown for all five:** friction (static/dynamic), restitution,
  centre of mass, inertia, material. YCB publishes no friction.
  NeRF2Physics friction (n=6 fabric-pad surfaces) is a different
  surface pair and does not transfer to these objects on Dallas's
  desk; it is not used here. Uniform-density CoM/inertia could be
  *computed* from dims+mass, but these are hollow/filled packages —
  that would be a modelling assumption labelled `computed`, not
  ground truth, so it is deliberately omitted. Evaluator checks
  07/08/09/14/15 therefore report fail/unknown (missing data) on the
  reference itself; that is correct behaviour, not a defect.

## Reference scene (authored layout, measured objects)

`results/ground_truth/ycb_reference_scene.json` — five objects resting
on floor z=0 in a row (x = −0.45…+0.45 m), identity orientation.
Poses are an authored layout for scoring separation/dimensions/mass/
settle; they are **not** a measured capture. `ground_truth` block
contains only fields with a real reference (dimensions, mass, scale,
layout pose). Scene plan for a future same-capture comparison: print/
place these five object classes (or Dallas's equivalents) on one desk
corner, capture once, run every accessible converter on the identical
capture, score raw outputs against this set with the axis convention
above. Until that capture exists, this set scores *object packages*
(e.g. a converter's exported cracker box), not scene reconstruction.

## Deformable reference requirements

No deformable ground truth is claimed. Before any deformable accuracy
statement, a reference needs at least one of: (a) calibrated
load–deflection measurement (known mass, measured compression, stated
uncertainty), (b) reference trajectory from motion capture / tracked
markers under a known interaction, or (c) instrument-measured material
parameters (density, Young's modulus, damping) for the specific
object. A stiffness sweep is a sensitivity experiment, not validation
(Stage 1+2 spec). Foam brick / sponge / bag stay out of the rigid set
for exactly this reason.

## Optional Dallas measurement protocol (later, only if he chooses)

Not required for Stage 4; online set above stands alone. If Dallas
ever wants desk-specific truth (~15 min, his objects, no purchase
assumed): tape/caliper each object's 3 dims (mm, photo with ruler),
kitchen-scale mass (g, tare, repeat ×3), balance-edge CoM estimate
per axis (mark, measure, ±mm), and friction only via a valid test —
incline plane angle at slip (μs = tan θ, repeat ×5, same surface) or
push with known force; a push video without known force gives
trajectory, not μ. Record surface, temperature-irrelevant, instrument,
repeats, spread. Anything not measured stays `unknown`.

## Files / reproduce

- `scripts/make_ground_truth.py` — generator (values + sources inline)
- `results/ground_truth/ycb_reference_scene.json` — canonical scene
  the evaluator scores against (hash in `reference_set.json`)
- `results/ground_truth/reference_set.json` — compact object table
- `tests/test_ground_truth.py` — 5 tests: schema, unknowns stay
  unknown, reference self-score (02/04/06 pass, no crash on missing
  CoM/inertia), wrong mass/dims detected vs reference, saved JSON
  matches generator
- Stage 4 evaluator fix: checks 07/08 now report `unknown` instead of
  crashing when ground truth lacks CoM/inertia (evaluator-issue class).

```
cd ~/workspace/real2sim-yardstick
python3 scripts/make_ground_truth.py
python3 -m unittest discover -s tests -v   # 14 tests
```
