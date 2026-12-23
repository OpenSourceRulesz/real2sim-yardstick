# Stage 6 HiFiScenes Pilot — released asset evaluated, nothing repaired
2026-12-22. System: HiFiScenes real `scene_132` (smallest real scene,
Apache-2.0), already on disk from the earlier granted-access download.
No publish/push/spend/credentials, no new downloads, no converter run:
this is a released-asset evaluation, not a reconstruction of a known
capture. No combined score and no leaderboard, by design.

Reproduce:
```
cd ~/workspace/real2sim-yardstick
~/workspace/venvs/hifiscenes/bin/python scripts/run_stage6_hifi.py
python3 -m unittest discover -s tests -v   # 25 tests pass at run time
```
The runner refuses to overwrite existing Stage 6 outputs (`--force`
regenerates). Runtime ~5.6 s including hashing (`run_log.json`).
The hifiscenes venv supplies usd-core 26.11 (`pxr`); the adapter itself
is stdlib-only and degrades honestly without it (USD fields `unknown`,
rigid-group scene skipped and recorded). Adapter:
`adapters/hifi_objects.py`; tests: `tests/test_hifi_adapter.py` (3).

Two canonical views, kept separate because they answer different
questions: **(A) 446 part records** from `objects.json`, and
**(B) 19 USD rigid-body groups** (union AABB of child records, USD
mass verbatim). Group mass is never allocated to parts, supports and
expected-object lists are never inferred, and the stated floor
elevation is never adjusted to resting bboxes.

## Headline
Geometry separates at part level and scale is internally plausible;
physics authoring is disabled, placeholder, or templated. 446 records
resolve to 19 rigid groups, **0/19 enabled, 0 joints**, CoM/inertia
are placeholders on all 19, masses sit on 0.6/48 kg clamps for 11/19
groups, and one physics material definition is bound to only
292/446 object records. Accuracy against the real room is
undetermined: there is no ground truth for this borrowed scene.

## Raw observations
Raw dir `~/workspace/goals/world-model-contribution/hidden_files/`
`hifiscenes-first-look/scene_132/`, hash-frozen in place in
`results/stage6_hifi/raw_manifest.json` (manifest only, ~149 MB not
copied): **636 files, 156,271,006 bytes**. Key hashes:
`objects.json` (745,079 B) `6b4c1d97…ee31`;
`scene.usdc` (17,982,943 B) `3f58e57c…8edb`;
`gs/gaussian.usdz` (72,385,026 B) `9af5f42f…9e`;
633 textures make up the rest. Source archive `scene_132.zip`
(132,880,422 B) sha256 `91c7dddf…0210`, matching the Stage 0 audit.

`objects.json` schema 1.0, `real_scene_132`, Z-up,
`meters_per_unit` 1.0, pose convention `4x4_row_major_local_to_world`,
1 level (floor −1.2144 m, ceiling 1.7756 m, footprint
17.10 × 9.28 m). Every record carries id/category/name/prim_path/
motion_type/has_collision/has_rigid_body/pose/translation/quat/scale/
bbox — and **no mass, CoM, inertia, friction, restitution, material,
support, or articulation limits**.

USD (`scene.usdc`, parsed via pxr): 2,432 prims (Mesh 616, Material
613, Shader 1,080, Xform 52, Camera 10, lights 14, PhysicsScene 1),
meters_per_unit 1.0, Z-up, gravity (0,0,−1) × 9.81 m/s².
Physics APIs: Collision 615 (all enabled), MeshCollision 607,
RigidBody 19, Mass 19, Material 1. Joint prims: 0.

## Exact measurements
### Separation and scale (view A, 446 records + 163 structures)
- Categories: interior_object 117, shelf 67, bed 32, stand 28,
  chair 27, counter 26, light_fixture 25, rack 25, cabinet 22,
  table 17, sink 15, sofa 12, bench 9, car 6, television 4,
  curtain/kettle/lamp 3, signboard/trash_can 2, display_screen 1.
  Structures: door 88, wall 21, window 18, baseboard 13, ceiling 10,
  room_structure 8, floor 5. All 609 records `non_articulated`.
- Record max-dimension median 0.2049 m, max 2.9044 m; **67 records
  < 2 cm** max-dimension. Bbox volume median 5.41e-4 m³.
- `has_collision` true 446/446; `has_rigid_body` true **141/446** —
  these are child meshes of the 19 USD rigid groups (144 child prims
  incl. 3 structure records), so the flag overstates dynamic objects
  7.4×.
- AABB IoU: **28 unordered pairs > 0.5** (40 records involved; top
  counter/sink 0.975, television/display_screen 0.878) and 176 pairs
  > 0.05 (176 records). Nested part AABBs are expected inside one
  furniture item, so this is a granularity/double-collision
  indicator, not proof of duplicate segmentation.
- Floor: stated floor elevation −1.2144 m, but the modal bbox bottom
  is **−1.2588 m** (45 records; 13/19 rigid groups), 44.4 mm below
  the stated floor. 65 records sit > 2 mm below the stated floor,
  35 within ±2 cm of it, 361 above it by > 2 cm (supported parts,
  fixtures — support is not stated in the source).

### Rigid groups and mass (view B, 19 groups, 144 child records)
- **0/19 `rigidBodyEnabled`**; density 0.0, centerOfMass
  (−inf,−inf,−inf), diagonalInertia (0,0,0) and zero principal-axes
  quaternion on **19/19** — verbatim in the canonical scene, so the
  evaluator fails CoM/inertia rather than the adapter inventing them.
- Mass min/median/max 0.6 / 1.874 / 48.0 kg. **8 groups exactly on
  the 0.6 kg floor, 3 exactly on the 48.0 kg cap (11/19 clamped).**
  Bbox density spans **7.14–1,762.6 kg/m³** (beds 7.14/10.48;
  floored small interior objects 73–1,762.6). The 8 uncapped groups'
  bbox densities are 38.21, 42.13, 42.14, 42.35, 42.61, 42.61,
  66.12, 76.37 kg/m³ — five cluster at ≈42.1–42.6 across chair/
  bench/table/interior categories. Examples: bed 2.107×2.448×0.888 m
  at 48.0 kg; chair 0.978×0.984×1.105 m at 48.0 kg; kettle
  0.174×0.151×0.221 m at 0.6 kg. Full table in `summary.json`.
- Collision: mesh approximation `none` (triangle mesh) on **606/607**
  MeshCollision prims, 1 `convexHull` (not an object/structure
  record). At record level 438/446 objects are `none` and **8 stand
  records have no MeshCollisionAPI at all** despite
  `has_collision=true` (CollisionAPI is present and enabled).
  Collider dimensions are not stated separately, so check 10 warns
  rather than passing on tautological bbox dims.
- Physics material: exactly **1 definition** (static friction 0.65,
  dynamic 0.5, restitution 0.08, density 0.0), bound via
  `material:binding:physics` to 438 prims — **292/446 object records
  and 141/163 structure records**. The other 154 object records have
  no stated friction/restitution. One rigid group (table,
  node_000477) is only partially bound (12/15 children), so its
  group friction stays `unknown`. This corrects the earlier
  "one global material for every surface" shorthand
  (`~/workspace/yardstick/REPORT.md`): one definition, partial binding.

### Evaluator results (analytic checks; no combined score)
View A (446 records): pass 437, warn 1,314, fail 2,006,
unknown 2,693, not_applicable 1,338.
View B (19 groups): pass 7, warn 73, fail 92, unknown 99,
not_applicable 57. Per-check detail in `summary.json` /
`evaluation_*.json`. The informative rows:
- 01 schema: pass both views. 02 scale, 04 dimensions/pose,
  06 mass, 14 push, 15 drop: **unknown everywhere** (no ground
  truth; check 06's broad density plausibility band does not flag
  the mass formula — the summary analysis above does).
- 03 separation: unknown (no expected list) + 28 IoU>0.5 fails in
  view A; unknown only in view B.
- 07 CoM / 08 inertia: fail 446/446 (absent per record) and 19/19
  (placeholder values). Missing-data class, not measured error.
- 09 friction provenance: view A warn 876 (=292 bound × 3 fields,
  templated) / unknown 462 (=154 unbound × 3); view B warn 54 /
  unknown 3 (partially bound table group).
- 10 collision: view A warn 438 / fail 8 (no MeshCollisionAPI);
  view B warn 19.
- 05 penetration: view A fail 241 (65 below stated floor + 176 AABB
  overlap pairs); view B fail 16 (13 groups 44.4 mm below stated
  floor + 3 overlap pairs).
- 11 settling / 12 support: view A fail 426/411, view B fail 19/19.
  **Read with the applicability caveat:** these analytic checks assume
  every object rests on the stated floor because `support_id` is not
  stated in the source and was not inferred. Elevated parts/groups
  (kettle bottom −0.444 m, etc.) fail by construction; that measures
  missing support metadata and the floor-elevation discrepancy, not
  that the scene would fall apart. The prior engine gate
  (`~/workspace/yardstick/REPORT.md`, not re-run in Stage 6) settled
  6/7 extracted groups in Genesis with z error −0.13…+11.86 mm under
  our convexification/friction/plane — geometry settle-clean,
  hull-vs-authored-pose offset the measurable defect. Analytic and
  engine results must not be conflated (EVALUATOR_SPEC).
- 13 articulation, 16 stacking, 17 placement: not_applicable
  everywhere (rigid/non-articulated, no supports/targets stated).

## Unavailable ground truth
No tape/scale/push reference exists for this borrowed room, and the
capture that produced it is not available locally. Dimension, pose,
scale, mass, CoM, inertia, friction and restitution **accuracy** are
all undetermined; only internal validity/plausibility and authoring
patterns are measured above. The Stage 4 YCB reference set does not
apply (different objects, no shared capture). Separation correctness
(missed/merged objects vs reality) likewise has no reference list.

## Confirmed defects (observed in the raw asset)
1. **Dynamics switched off**: 19/19 rigid bodies disabled, 0 joints,
   609/609 records non-articulated (incl. 88 door structures).
   Cause: missing_data / simulator_config.
2. **CoM/inertia/density placeholders** on 19/19 groups (−inf CoM,
   zero inertia, zero density): any simulator must invent them.
   Cause: invalid_physics_metadata.
3. **Triangle-mesh collision** on 606/607 mesh-collision prims
   (static-only in PhysX-class engines); dynamic use requires
   consumer-side convexification. 8 records lack MeshCollisionAPI
   despite `has_collision=true`. Cause: collision_contact_artifact /
   missing_data.
4. **Dynamics overstated by the JSON flag**: `has_rigid_body`
   141/446 counts child meshes; actual rigid groups 19.
5. **Mass clamps**: 11/19 groups exactly on 0.6/48.0 kg bounds;
   bbox density 7.14–1,762.6 kg/m³. Cause: invalid_physics_metadata
   (as measurement).
6. **Single physics material, partially bound**: 1 definition
   (0.65/0.5/0.08), bound to 292/446 object records; 154 records
   state no friction/restitution at all.
7. **Floor-elevation discrepancy**: stated −1.2144 m vs modal
   resting bottom −1.2588 m (44.4 mm); 13/19 groups bottom exactly
   at −1.2588 m. Which surface each number denotes is not stated.
8. **Part-level granularity**: 446 records, median max-dim 0.205 m,
   67 records < 2 cm, 28 AABB-IoU>0.5 pairs — "separated objects"
   overstates sim-ready objects by an order of magnitude.

## Suspected defects (evidence, not proof)
1. **Mass formula**: uncapped groups cluster at ≈42 kg/m³ × bbox
   volume across categories, with 0.6/48 kg clamps — consistent with
   a volume formula, not per-object measurement or material density.
   Labelled `templated` in the canonical scenes on that basis; the
   asset states no provenance. (Stand 76.37, trash can 66.12 and
   room_structure 38.21 kg/m³ sit off the cluster; the exact
   generating rule is not recovered.)
2. **Friction templating**: one material definition for wood/metal/
   fabric alike is a scene-level prior, not measured friction.
   Labelled `templated`.
3. **Authored physics never simulated as shipped**: disabled bodies
   plus placeholder CoM/inertia suggest export-time authoring rather
   than simulation-validated values. Enabling dynamics is on the
   consumer, with invented CoM/inertia.
4. **Nested/duplicate segmentation** behind some IoU>0.5 pairs
   (counter/sink 0.975): could equally be legitimate part nesting;
   would double-collide if promoted to dynamic as-is.

## Claims that cannot be determined
- Accuracy of scale/dimensions/pose/mass/friction vs the real room.
- Separation correctness (missed/merged/spurious vs reality).
- Typicality across HiFiScenes' other real scenes from scene_132
  (smallest, atypical) alone — including whether joints or enabled
  rigid bodies exist elsewhere. More scenes need Dallas's go and a
  disk plan (one-at-a-time; full set ~88.5 GB per Stage 0).
- Downstream planner/robot-task effect of any defect above.
- Gaussian-splat alignment with the USD frame (GS not evaluated in
  Stage 6; prior first-look noted Y-up GS vs Z-up scene).
- Deformable behaviour: no deformable reference or parameters here.

## Systems context (separate classes; no leaderboard)
Status as recorded in `FEASIBILITY.md` (Stage 0, 2026-12-22), not
re-verified in Stage 6. Classes are not ranked against each other:
a released asset, a runnable open converter, and a commercial
service are different kinds of evidence, and only same-capture,
same-ground-truth runs would support comparison.

### Released assets (inspectable output, no pipeline run)
| System | Evidence available | Limits |
|---|---|---|
| HiFiScenes | scene_132 USD+GS+JSON locally (this pilot); more scenes via granted access | dataset, not pipeline; physics disabled/templated; no GT |
| Lyte sample | public sample dataset (license check needed) | sample only; product closed |

### Open / runnable locally
| System | Evidence available | Limits |
|---|---|---|
| InSpatio-R2S2R | Stage 3 pilot: 2 object packages, byte-identical re-run | workcell/object packages, not whole-room; no GT yet |
| SuperDex / Genesis / MuJoCo | Stage 5 same-engine controls | engines, not converters |
| WorldFM / InSpatio open models | docs only locally | GPU likely; not run in sandbox |
| Allen ProcTHOR/Holodeck | open in principle | generated rooms, not converter |

### Commercial / credential / inaccessible — requirements reported, not used
| System | Requirement (per Stage 0) | Stage 6 use |
|---|---|---|
| Proxima-1 (SpAItial) | account; trial needs card/renewal; benchmark-terms check | **not used** — Dallas decision + ground truth first |
| Atlas / Martel (World Labs) | credentials (Atlas key via secure slot; Martel no API announced) | **not used** — no credential use without explicit approval |
| Vega (Niantic) | waitlist/custom, GA Jan 2027 | **not used** — inaccessible |
| Lyte product | closed product | **not used** — sample asset only, license unchecked |

No commercial system was accessed, no account/card/credential was
used, and nothing above is a measured result for those systems.

## Next
Blockers are unchanged: a ground-truth reference (Stage 4 set exists
for object packages; a same-capture scene reference does not) and
Dallas decisions on (a) more HiFi scenes vs typicality, (b) any
commercial-system trial and its terms. Optional local follow-ups:
support-surface inference as an explicitly-labelled evaluator
experiment (not an adapter repair), and a second released scene's
`objects.json`-only pass if Dallas approves the download.

## Addendum 2026-12-22 (tightening item 2) — the 44.4 mm floor discrepancy, exactly
Reference planes, frames, and calculation, so this is not misread as
measured penetration into a known floor.

**Coordinate frame.** All values are world-frame Z coordinates in metres:
`objects.json` declares `up_axis: Z`, `meters_per_unit: 1.0`, pose
convention `4x4_row_major_local_to_world`; USD stage is likewise Z-up,
meters_per_unit 1.0. `bbox_min[2]` is the bottom of each record's
world-axis-aligned bounding box (AABB) — not a contact point, and for
part records not necessarily a resting surface.

**The two planes.**
1. *Stated floor plane:* `levels[0].floor_elevation_m = -1.2144 m`
   (level bbox z range [-1.3988, 1.7756]; ceiling_elevation_m = 1.7756 m
   equals the level bbox top). What physical surface this datum denotes
   (finished floor, subfloor, capture datum) is not stated in the asset.
2. *Modal resting-bottom plane:* the most common AABB bottom among the
   446 object records is `bbox_min[2] = -1.2588 m` (45 records, rounded
   to 0.1 mm; categories chair 12, bench 6, stand 6, bed 5, sofa 5,
   table 4, interior_object 3, cabinet 2, trash_can 1, counter 1), and
   13/19 rigid groups bottom exactly there. No record bottoms below
   -1.2588 m (it is also the minimum).

**Calculation.** Per record, gap = `bbox_min[2] - floor_elevation_m`
(`scripts/run_stage6_hifi.py`). Modal gap = -1.2588 - (-1.2144) =
**-0.0444 m = 44.4 mm below the stated floor plane**. Distribution:
65 records >2 mm below the stated plane, 35 within ±20 mm, 361 above it
by >20 mm (supported parts/fixtures; support is not stated).

**Cross-check against floor geometry.** The 5 floor structure records'
AABB tops (`bbox_min[2] + bbox_size[2]`) are -1.2688, -1.2588, -1.2220,
-1.2588, and ≈-1.2219 m — i.e. there are multiple floor surfaces at
different heights, two of them topping out exactly at the modal resting
plane -1.2588 m, and the highest ≈7.5 mm below the stated plane
-1.2144 m. This is consistent with the stated elevation being a level
datum above the actual resting surfaces (or a different room's floor),
not with objects penetrating a floor at -1.2144 m.

**How the evaluator used it, and the caveat.** The adapter sets
`floor_z_m = -1.2144` (stated, never adjusted), so checks 05/11/12 report
the 44.4 mm offset as penetration/settling/support failures. Those fails
measure *datum-vs-geometry inconsistency plus missing support metadata*,
not physical interpenetration: against the modal plane -1.2588 m the
same records rest exactly on the floor. Any consumer must decide which
plane is the support surface; the asset does not say. Classification:
missing_data / floor-definition ambiguity, confirmed as an internal
inconsistency, not confirmed as reconstruction error vs the real room.
