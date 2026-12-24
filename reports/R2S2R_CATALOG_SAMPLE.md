# R2S2R Catalog Provenance Sample — Part B
2026-12-22. Catalog release 2026.12.14.1-rc5, CC-BY-4.0,
1218 rows (parquet sha256 `a6886c521593644a…`).
Sample: 50 objects (seed 20261222, forced Stage 3
pair obj_000010, obj_000022 + seeded random draw). No download,
no credentials, upstream repo unmodified (HEAD 4a076bb). Machine-readable:
`results/r2s2r_catalog_sample/{sample.csv,sample.json,summary.json,exporter_repro.json}`.
Reproduce: `~/workspace/r2s2r-test/repo/.venv/bin/python scripts/r2s2r_catalog_sample.py`

## Headline
Provenance is thin and contact values are templated at catalog scale;
the MJCF exporter then drops static friction and restitution for
**every** object. Mass is documented-measured for only
22/1218
objects; the rest is unstated. CoM/inertia are not in the catalog at all.

## Quantified (catalog-wide, n=1218)
- paper_role: {'train_id': 22, 'simulation_ood': 10, '(none)': 1186}
- contact_source: {'asset': 945, 'estimated': 272, 'binding_repaired': 1} (estimated share
  22.3%)
- mass source: documented measured (paper train_id) =
  22;
  unknown/unstated = 1196.
  No mass_source field exists in the catalog; classification is from
  docs (`docs/collect/randomization.md`: "Each product's base mass is
  the measured mass of the complete item", in paper-product context).
- static friction: 24 unique values;
  most frequent 0.4×456, 0.46×325, 0.48×143, 0.5×129
- dynamic friction: 25 unique;
  most frequent 0.34×547, 0.33×331, 0.36×118, 0.37×111
- restitution: 12 unique;
  most frequent 0.04×687, 0.035×404, 0.05×63, 0.0×20
- (static, dynamic, restitution) triples: 87
  unique for 1218 objects; top triple
  [0.4, 0.34, 0.04] × 442.
  Consistent with material-class priors, not per-object measurement
  (suspected templating; `contact_source=asset` does not document a
  measurement method).
- mass range 0.0018–20.68 kg;
  colliders 1–3737.
- null fields in catalog: none
- validity flags (catalog-wide): {'suspect_bbox_density': 12, 'colliders': 8, 'friction_at': 8}.
  Density/collider/friction=1.0 flags are *suspect*, not proof of error
  (bbox density overestimates for hollow/irregular shapes).

## Sample (n=50)
- contact_source in sample: {'asset': 37, 'estimated': 13}
- mass source in sample: {'documented_measured': 3, 'unknown_unstated': 47}
- flagged sample objects: ['obj_000167']
- Per-object dimensions/mass/friction/restitution/CoM/inertia/sources/
  survival: `sample.csv` / `sample.json`. CoM/inertia are
  `unknown_not_in_catalog` except the 2 local packages, where they are
  read from MJCF inertial (origin: source USD MassAPI).

## MJCF field survival (all objects, exporter code path)
| field | survives into MJCF? |
|---|---|
| dimensions | yes_mesh_bounds_only (no explicit dims in MJCF) |
| mass_kg | yes (inertial mass, from USD MassAPI, checked vs catalog) |
| center_of_mass | yes (inertial pos, from USD; not in catalog) |
| inertia | yes (diaginertia+quat, from USD; not in catalog) |
| dynamic_friction | yes_as_sliding (geom friction[0]) |
| static_friction | NO_lost_in_export |
| restitution | NO_lost_in_export (fixed solref=.0045 1 instead) |
| contact_source | NO_not_in_package |
| mass_source | NO_not_in_package |
| torsional_rolling_friction | defaulted_fixed (.00010/.00025, all objects) |
| floor_gravity_timestep | NO_absent (floorless, no <option>) |

Basis: verified in local `model.xml` for obj_000010, obj_000022;
for the other 48 sample objects the packages are not local
(downloading out of scope) and survival is determined by the exporter
code path, which is unconditional — labelled `by_exporter_code_path`
per row. It is not a claim that those exports were executed.

## Exporter defect — minimal before/after reproduction
Before (source catalog + USD `/Product/Materials/Contact` MaterialAPI):
- obj_000010: catalog static=0.5 dynamic=0.42 restitution=0.035 (contact_source=asset); USD {'prim': '/Product/Materials/Contact', 'static_friction': 0.5, 'dynamic_friction': 0.41999998688697815, 'restitution': 0.03500000014901161}
  After MJCF: geom friction attrs ['0.42 .00010 .00025'] (sliding=dynamic value, torsional/rolling fixed defaults), restitution mentioned: False, floor/option present: False.
- obj_000022: catalog static=0.46 dynamic=0.33 restitution=0.035 (contact_source=asset); USD {'prim': '/Product/Materials/Contact', 'static_friction': 0.46000000834465027, 'dynamic_friction': 0.33000001311302185, 'restitution': 0.03500000014901161}
  After MJCF: geom friction attrs ['0.33 .00010 .00025'] (sliding=dynamic value, torsional/rolling fixed defaults), restitution mentioned: False, floor/option present: False.

Exact code path: `src/r2s2r/real2sim/assembly/mujoco_object.py`,
`export_object` reads only `friction = row["dynamic_friction"]`
(line 300 at HEAD 4a076bb) and `_collision` writes
`friction="<dynamic> .00010 .00025"`, `solref=".0045 1"`,
`condim="6"`, `margin=".0003"` for every collider. `static_friction`
and `restitution` never appear in the exporter file (grep hits in
`exporter_repro.json`); `verify.json`/`conversion.json` record only
`dynamic_friction`. Consequence: breakaway behaviour in MuJoCo uses the
dynamic coefficient, and bounce is fixed solref regardless of source
restitution. This is export metadata loss, not never-authored data
(confirms STAGE3 addendum, now catalog-wide by code path).

## What this does not establish
Accuracy of any catalog value vs the real products (no ground truth);
that `asset` contact values were measured; typicality of the 2 local
packages' CoM/inertia derivation; behaviour of unexecuted exports
beyond the unconditional code path.

## Verification addendum (2026-12-23)
Independent re-derivation from the local catalog parquet, the 2 local
USD packages, their MJCF, and the exporter source (upstream HEAD
4a076bb, working tree clean, unmodified). All headline numbers above
reproduced exactly; gaps found were clarifications, fixed here.

- Sample: 50/50 unique ids; seed 20261222 + forced pair reproduces the
  exact id list; `sample.csv` and `sample.json` agree row-for-row and
  every sampled mass/dimension/friction/restitution/contact_source
  matches the catalog (0 mismatches). Sample-level repetition:
  static 8 unique (0.4×24), dynamic 9 unique (0.34×29),
  restitution 6 unique (0.04×29).
- Catalog fields (28): object_id, family_id, paper_role,
  paper_train_6, mass_kg, size_x/y/z_mm, colliders, texture_count,
  engine_modules, uses_omniglass, optical_review_required,
  needs_contact_priors, contact_binding_conflict, asset_path, entry,
  preview_path, package_bytes/sha256, entry_sha256, preview_sha256,
  release, license, static_friction, dynamic_friction, restitution,
  contact_source. No CoM, inertia, mass_source, or friction-source
  column exists — CoM/inertia missing from the catalog is confirmed by
  schema, not just nulls. No None values; empty strings:
  paper_role ×1186 (the "(none)" above), engine_modules ×590.
- Mass provenance caveat: the 10 `simulation_ood` objects are also a
  paper split (`manifests/README.md`: train 22 + ood 10), while the
  measured-mass doc speaks of "27 products" — neither 22 nor 32. So
  documented-measured mass is 22 confirmed by role, possibly 32;
  unresolved from docs checked. The 22/1218 figure is a floor.
- Friction provenance, stronger than stated above:
  `docs/collect/randomization.md:74` says "the asset friction values
  are estimates without supporting measurements" (paper-product
  context). `contact_source` itself is not defined anywhere in the
  repo docs/code searched; `asset` corresponds to values authored in
  the USD MaterialAPI (importer `object_asset.py`), while `estimated`
  (272) and `binding_repaired` (1, obj_000225) have no definition
  found. No catalog contact value is documented as measured.
- USD fields (2 local packages): `/Product` RigidBodyAPI+MassAPI
  (mass, centerOfMass, diagonalInertia, principalAxes, density=0.0);
  `/Product/Materials/Contact` MaterialAPI (static/dynamic friction,
  restitution). USD mass = catalog mass = MJCF inertial mass exactly
  for both; USD CoM/diagonal inertia match MJCF inertial pos/
  diaginertia. The other 48 remain `unknown_not_in_catalog` for
  CoM/inertia — present in their USD packages presumably, not local.
- MJCF fields: compiler/asset/worldbody only; inertial
  mass/pos/diaginertia/quat; collision geoms (15/15 and 20/20) carry
  friction="<dynamic> .00010 .00025", solref=".0045 1", condim="6",
  margin=".0003"; visual geoms carry none. No <option>, gravity,
  "static", or "restitution" anywhere in either model.xml.
  verify.json bounds size_mm matches catalog dimensions for both.
- Export loss confirmed before/after for both objects, and the
  "every object" claim holds for this release: the exporter guards
  (optical_review_required / needs_contact_priors /
  contact_binding_conflict) reject 0/1218 catalog rows, so no object
  is refused instead of exported. Exact path:
  `_mass_properties` (mujoco_object.py:48-54) reads USD MassAPI and
  checks mass vs catalog (<1e-7); `export_object:300` reads only
  `row["dynamic_friction"]`; `_collision:234-237` writes the fixed
  friction/solref/condim/margin; result dict (:385) records only
  dynamic_friction. `static_friction` and `restitution` do not appear
  in the exporter file at all.
