# Ground-Truth Corner — Execution Package (Part A, 2026-12-22)

Preparation only: no physical measurement has been taken yet, and no
accuracy claim is made. This package makes Dallas's ~15-minute
measurement session directly ingestible and scorable. Companion:
`GROUND_TRUTH.md` (Stage 4 source/uncertainty discussion),
`reports/FINAL_REPORT.md` §5/§8 (why this is the critical next step).

## Objects (identity must be exact)
Five YCB products pinned to Calli et al., IEEE RAM 2015, Table 1 —
the same panel as Stage 4, chosen because identity is verifiable
exactly (named product + YCB ID), not by visual similarity:

| object_id | product | mass (published) | dims x×y×z (m, canonical) |
|---|---|---|---|
| ycb_003_cracker_box | Cracker box (YCB 3) | 0.411 kg | 0.158×0.060×0.210 |
| ycb_004_sugar_box | Sugar box (YCB 4) | 0.514 kg | 0.089×0.038×0.175 |
| ycb_005_tomato_soup_can | Tomato soup can (YCB 5) | 0.349 kg | 0.066×0.066×0.101 |
| ycb_006_mustard_bottle | Mustard bottle (YCB 6) | 0.603 kg | 0.095×0.058×0.190 |
| ycb_008_pudding_box | Pudding box (YCB 8) | 0.187 kg | 0.110×0.035×0.089 |

**No-substitution rule:** if Dallas's physical copy is not exactly
this product (different product, opened/partially consumed where the
reference implies complete item), it is a **new object**: new
`object_id`, measured from scratch, reference values not retained.
`ground_truth/object_manifest.json` carries this rule per object plus
an `identity_verified_by_dallas` field (currently null).

## Field provenance (per object, in manifest)
- dimensions, mass: `measured` (published; uncertainty ±0.5 mm /
  ±0.5 g is **rounding only** — instrument and instance-to-instance
  spread are not stated in the source, so these intervals must not be
  quoted as accuracy for a specific physical copy).
- center of mass, inertia: `unknown` (not published; deliberately not
  computed from uniform density — hollow/filled packages).
- static/dynamic friction, restitution, material: `unknown`
  (not published; surface-pair specific; never inferred from video).

## Files
- `ground_truth/object_manifest.json` — reference manifest, every
  field `{value, provenance, uncertainty, source, method}`.
- `ground_truth/measurement_sheet.csv` — **empty sheet for Dallas**,
  50 rows (5 objects × 10 fields), published reference shown where it
  exists, `measured_value` blank everywhere.
- `scripts/ground_truth_common.py` — regenerates manifest + sheet.
- `scripts/ground_truth_import.py` — imports a completed sheet into
  `object_manifest_measured.json`; blank rows stay unknown/as-is;
  unknown object_id is rejected (no-substitution enforcement).
- `scripts/compare_to_ground_truth.py` — scores a canonical converter
  scene vs manifest: per-object/per-field absolute + relative error,
  reference uncertainty interval, within-interval flag; `unknown`
  reference ⇒ status `unknown`, no accuracy claim. **No combined
  score** (`combined_score: null` in output, by design).

## Protocol (Dallas, optional, ~15 min for dims+mass)
1. **Identity:** confirm each copy is the exact YCB product; photo
   with ruler in frame. If not exact, stop for that object — new
   object_id, no reference values.
2. **Tape/caliper:** 3 dimensions per object in mm (x=width,
   y=depth, z=height as oriented in manifest), repeat ×2, record
   spread as uncertainty. Convert to m in the sheet.
3. **Weighing:** kitchen scale, tare, ×3 repeats, record mean (kg)
   and half-spread as uncertainty.
4. **CoM (optional):** balance-edge per axis — balance object on a
   straight edge, mark balance line, measure offset from geometric
   centre; ±mm uncertainty. Required before any CoM accuracy claim.
5. **Static friction (only if a friction claim is wanted):** incline
   the named desk surface (or a board of the same surface) slowly
   until slip; μs = tan(θ_slip); ×5 repeats; record surface, mean,
   spread. Enter μs itself in the sheet.
6. **Dynamic friction:** only via known-force drag (force gauge /
   hanging known mass over pulley): μd = F/(m·g) at steady slide.
   A push video without known force gives trajectory, **not** μ —
   leave blank (unknown) rather than estimating.
7. **Restitution (optional):** controlled drop from known height onto
   the named surface, e = √(h_bounce/h_drop), ×5; record surface.
8. **Inertia:** not household-measurable; stays `unknown` unless
   later computed from measured geometry/CoM with the assumption
   labelled `computed`.

## Fields still requiring Dallas's physical measurements
Identity verification of each copy; dimensions x/y/z of his copies;
mass of his copies; CoM per axis (if CoM claims wanted); static
friction on the named surface (if friction claims wanted); dynamic
friction via known-force test or it stays unknown; restitution via
drop test or it stays unknown. Inertia stays unknown (see above).
Until then the project measures validity/provenance, not accuracy —
exactly the FINAL_REPORT boundary.

## Reproduce
```
cd ~/workspace/real2sim-yardstick
python3 scripts/ground_truth_common.py        # manifest + empty sheet
python3 scripts/ground_truth_import.py        # after Dallas fills sheet
python3 scripts/compare_to_ground_truth.py \
    --scene results/ground_truth/ycb_reference_scene.json
python3 -m unittest discover -s tests -v
```
