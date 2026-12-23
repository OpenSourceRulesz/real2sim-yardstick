# Stage 3 R2S2R Pilot — raw output evaluated, nothing repaired
2026-12-22. System: InSpatio-R2S2R, repo HEAD
`4a076bbc238db27791240d719d78ae33aec5048a` (2026-12-15), Apache-2.0
code / CC BY 4.0 assets. No publish/push/spend/credentials. No value
below is called inaccurate without an independent reference; there is
none yet (Stage 4 ground truth does not exist).

## Provenance of this pilot (read first)
The raw MuJoCo object packages were produced earlier today in the
Dallas-approved run recorded in `~/workspace/r2s2r-test/REPORT.md`:
desktop quickstart validate OK, eval stage1 2/2 PASS (seeds 101/102,
wall 5.2 s, gate 5/5), fetch of 2 doc-example objects (7.9 MB,
anonymous HF), convert `--target mujoco` with warnings `{}`.
Stage 3 did **not** re-execute R2S2R code: an execution-risk check
flagged the cloned repo in this session, so the converter was not
re-run pending Dallas's explicit confirmation. Instead Stage 3
hash-froze the existing raw outputs (manifest only — files neither
copied nor modified), built the MJCF adapter, and ran the Stage 1+2
independent evaluator. Re-running the converter to confirm
byte-identical output is an open item, not a claimed result.

Reproduce Stage 3: `python3 scripts/run_stage3_r2s2r.py`
(stdlib only, Python 3.12.3, runtime 0.12 s; `results/stage3_r2s2r/run_log.json`).
Tests: `python3 -m unittest discover -s tests -v` → 9/9 pass.

## Raw observations
Raw dir `~/workspace/r2s2r-test/mujoco-objects/`, 25 files frozen in
`results/stage3_r2s2r/raw_manifest.json` (path, bytes, sha256).
Key hashes: conversion.json `d9e44751…aab81`;
obj_000010/model.xml `d3da858e…e4f940`;
obj_000022/model.xml `da86a2e0…cab12a50` (both match the xml_sha256
recorded inside conversion.json — raw output unmodified since conversion).
Catalog sha256 `a6886c52…6d6` per conversion.json.

Each package is one body (`Product`, pos `0 0 0.001`, freejoint),
visual mesh geoms (contype/conaffinity 0, group 1) plus compound
convex-hull colliders (group 3, priority 1, condim 6,
solref `.0045 1`, margin `.0003`, friction `<mu> .00010 .00025`).
Compiler: `angle=radian inertiafromgeom=false`.
**No floor geom in worldbody, no `<option>` element** (no gravity,
timestep, or solver settings stated) in either file.
Appearance per conversion.json: "Base colour and constant opacity only".

## Exact measurements (adapter-extracted, canonical scenes in results/)
| | obj_000010 | obj_000022 |
|---|---|---|
| visual dims (mm) | 53.416 × 53.416 × 82.000 | 65.523 × 65.523 × 121.000 |
| collider dims (mm) | 53.416 × 53.416 × 82.000 | 65.523 × 65.523 × 121.000 |
| visuals / colliders | 6 / 15 | 8 / 20 |
| mass (kg) | 0.06820 | 0.36850 |
| CoM z (m, world) | 0.042379 | 0.055416 |
| diaginertia (kg·m²) | 2.328e-5, 4.887e-5, 4.888e-5 | 1.942e-4, 4.299e-4, 4.299e-4 |
| sliding friction (geom) | 0.42 | 0.33 |
| bbox density (kg/m³) | 291.5 | 709.3 |
| bottom gap above z=0 | 1.0 mm | 1.0 mm |
| predicted analytic slide @1 m/s | 0.121 m | 0.154 m |

Conversion self-checks (their numbers, vs source USD, not reality):
com_error 4.8e-14 / 1.2e-14 m, inertia_error 4.2e-17 / 3.5e-16 kg·m²,
max bound delta ≤1.8e-9 m. Internal consistency only.

## Evaluator result (per object, no combined score)
Both objects identical profile: **6 pass, 9 unknown, 1 warn,
3 not_applicable, 0 fail** (`evaluation_obj_*.json`).
Pass: 01 schema, 03 separation (expected list), 05 penetration
(−1 mm), 10 collision (collider/visual dims rel err 0.0),
11 settling + 12 support (analytic, 1 mm gap onto assumed floor).
Warn: 09 friction_dynamic provenance=templated.
Unknown: 02 scale, 04 dimensions/pose, 06 mass, 07 CoM, 08 inertia
(all: no ground truth — plausibility only), 09 friction_static +
restitution (absent from MJCF), 14 push (predicted slide, no
reference), 15 drop (no restitution/reference).
Not applicable: 13 articulation (rigid), 16 stacking, 17 placement.
Each package evaluated as its own scene; both sit at the origin, so
a combined scene would manufacture overlap failures (evaluator-use
error, avoided).

Prior engine observation (earlier run, not re-run in Stage 3):
with a plane floor added by our harness, 0.30 m drop / 5 s in
MuJoCo settled both objects at z error −0.700 mm, xy drift ≈0,
no tip. The identical −0.70 mm indicates contact margin/solref
settling (simulator/contact artifact), not measured accuracy.

## Unavailable ground truth
No tape/scale/push reference exists for these objects. Dimension,
mass, CoM, inertia, friction and restitution accuracy are all
undetermined. Catalog values from the prior run (static friction
0.50/0.46, restitution 0.035 both, contact_source=asset) are
system-supplied metadata, not independent references.

## Confirmed defects (observed in raw output)
1. **Floorless, option-less MJCF**: no floor geom, no gravity/
   timestep/solver option. Loaded alone the object free-falls;
   every consumer must silently supply scene physics. Cause:
   missing_data / simulator_config. The evaluator's floor_z=0 and
   g=9.81 are our assumptions, recorded in `raw_observations` —
   checks 11/12 pass against an assumed floor, not a stated one.
2. **Static friction and restitution lost in MJCF export**: catalog
   carries both; model.xml carries only sliding friction. Cause:
   missing_data (export metadata loss).
3. **Appearance reduced** to base colour/constant opacity in the
   MuJoCo conversion (stated by conversion.json itself).
4. **Friction provenance not stated in the package**: values must be
   labelled from outside knowledge; nothing in model.xml or
   conversion.json says measured/estimated/templated.

## Suspected defects (evidence, not proof)
1. **Friction templating**: prior catalog analysis — 24 unique
   static values across 1,218 objects, 272/1,218
   `contact_source=estimated`. Consistent with material-class
   priors; per-object measurement not documented. Labelled
   `templated` in canonical scenes on that basis.
2. **Mass provenance gap beyond paper products**: docs state base
   mass is measured for the 22 paper products (both pilot objects
   are paper train_id, labelled `measured` with that caveat);
   provenance for the other ~1,196 catalog objects is unstated.
3. **CoM/inertia derivation unstated**: values are finite, positive,
   triangle-valid and CoM-inside-bbox, but whether they come from
   measured mass distribution or uniform-density geometry is not
   documented in the package. Labelled `computed`.

## Claims that cannot be determined
- Accuracy of dimensions/mass/CoM/inertia/friction/restitution vs
  the real products (no reference).
- Whether converter output is reproducible byte-for-byte (not re-run).
- Typicality across the 1,218-object catalog from 2 doc examples.
- Downstream robot-task effect of any defect above (Stage 7).
- Whole-room/workcell reconstruction quality: this pilot covers
  object packages only, not scene capture/conversion.

## Next
Stage 4 ground-truth reference set (Dallas decision: standard-object
corner vs measured corner vs defer) is the blocker for every
`unknown` above. Optional: Dallas-confirmed converter re-run for
reproducibility; catalog-wide provenance statistics as a separate
metadata audit (not accuracy).

## Addendum 2026-12-22 — converter re-run: byte-identical (supersedes open item above)
Dallas explicitly confirmed re-running the cloned code in the sandbox.
Runner: `python3 scripts/run_stage3_r2s2r_rerun.py` (refuses to
overwrite; inputs = already-downloaded objects in
`~/workspace/r2s2r-test/data`, `HF_HUB_OFFLINE=1`, no fetch/credentials/
spend). Repo HEAD `4a076bbc238db27791240d719d78ae33aec5048a`;
Python 3.12.3, mujoco 4.1.0, trimesh 5.2.6, usd-core 26.11,
pyarrow 27.0.0, huggingface-hub 2.8.0, numpy 2.4.6.
Full commands/stdout/stderr/runtimes: `results/stage3_r2s2r_rerun/run_log.json`.

- Convert: `r2s2r assets convert --target mujoco --root ~/workspace/r2s2r-test/data --ids obj_000022 obj_000010 --out results/stage3_r2s2r_rerun/raw`
  → exit 0, 5.64 s, converted_objects=2, warnings `{}`,
  catalog_sha256 `a6886c52…bfe5d6` (same as original).
- **Hash comparison: 24/24 files byte-identical** (same relative paths,
  byte counts, sha256) vs the Stage 3 frozen manifest, including
  `conversion.json` (`d9e44751…aab81`), both `model.xml`, meshes,
  textures, `product.zip`, `verify.json`.
  Detail: `results/stage3_r2s2r_rerun/comparison.json`;
  new raw frozen separately in `results/stage3_r2s2r_rerun/raw/` +
  `raw_manifest.json`. (Stage 3 manifest contains 24 files.)
- Quickstart validate on a fresh copy of the bundled example task:
  `[VALIDATE OK]`, exit 0, 0.56 s.
- Quickstart eval stage1 first failed in this session: EGL library
  missing after VM restart (same failure as the original run's first
  attempt); osmesa also unavailable. Fixed without system install by
  extracting `~/workspace/tmp/debs/libegl*.deb` to /tmp and setting
  `LD_LIBRARY_PATH` + `__EGL_VENDOR_LIBRARY_FILENAMES`. Re-run:
  **2/2 PASS, seeds 101/102, steps 835/798, subgoals 4/4, safety 2/2,
  wall 3.9 s, `[GATE PASSED]` 5/5** — identical episode/step counts to
  the original run. Scorecard in
  `results/stage3_r2s2r_rerun/quickstart_task/runs/scorecards/`.
  All attempts recorded in `run_log.json` (`eval_retry_attempts`).
- Yardstick tests after re-run: 9/9 pass.

Verdict: converter output is reproducible byte-for-byte in this
environment for these two objects, and the desktop quickstart result
reproduces exactly. This closes the reproducibility open item; it says
nothing about accuracy vs the real products (still no ground truth).

## Addendum 2026-12-22 (tightening item 1) — friction/restitution: present in source, lost in MJCF export
This clarifies defect 2 above. Static friction and restitution were **not**
absent from the source package; they exist in two source locations and are
dropped by the MuJoCo exporter. That is an export/metadata-loss defect, not
a never-authored defect.

Source values (verified by reading the catalog parquet and the source USD
`/Product/Materials/Contact` UsdPhysics MaterialAPI in each
`data/assets/objects/products/<id>/model.usdc`):

| object | catalog static | catalog dynamic | catalog restitution | USD static | USD dynamic | USD restitution | contact_source |
|---|---|---|---|---|---|---|---|
| obj_000010 | 0.50 | 0.42 | 0.035 | 0.50 | 0.420 | 0.035 | asset |
| obj_000022 | 0.46 | 0.33 | 0.035 | 0.46 | 0.330 | 0.035 | asset |

What the exporter does (`src/r2s2r/real2sim/assembly/mujoco_object.py`,
repo HEAD `4a076bbc…`): `export_object` reads only
`friction = row["dynamic_friction"]` from the catalog row and writes each
collider geom as `friction="<dynamic> .00010 .00025"` (MuJoCo sliding /
torsional / rolling coefficients) with fixed `solref=".0045 1"`. It never
reads `static_friction` or `restitution` from the row or the USD material.
`conversion.json` and each `verify.json` likewise record only
`dynamic_friction`. The word "restitution" does not appear in either
`model.xml`.

Consequences, precisely:
- **Static friction is unrecoverable from the MJCF package.** MuJoCo uses a
  single sliding coefficient; the exporter fills it with the *dynamic*
  value (0.42 / 0.33), so breakaway behaviour in MuJoCo uses dynamic
  friction where the source distinguished static 0.50 / 0.46.
- **Restitution is unrecoverable from the MJCF package.** MuJoCo has no
  direct restitution attribute (bounce is normally encoded via solref
  damping); the exporter writes a fixed `solref=".0045 1"` for every
  collider regardless of the source restitution 0.035, so no trace of the
  source value survives.
- A consumer with only the MJCF output cannot distinguish "source had no
  static friction/restitution" from "exporter dropped them" — hence the
  evaluator correctly labels both `unknown` from the package alone, while
  this addendum establishes from the source that they were present.
