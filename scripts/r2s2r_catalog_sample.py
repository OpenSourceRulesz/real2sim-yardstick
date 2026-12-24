"""Part B: R2S2R catalog provenance sample (50 objects) + catalog-wide stats.

Reads the already-downloaded catalog parquet (1,218 rows) and the two
already-downloaded object packages. No download, no credentials, no
upstream modification. MJCF field survival for the 2 downloaded objects
is verified in their model.xml; for the other 48 it is determined by
the exporter code path (deterministic, labelled `by_code_path`), because
their packages are not local and downloading them was out of scope.

Run with the R2S2R repo venv (has pyarrow + pxr):
  ~/workspace/r2s2r-test/repo/.venv/bin/python scripts/r2s2r_catalog_sample.py
Outputs: results/r2s2r_catalog_sample/{sample.csv,sample.json,summary.json,
exporter_repro.json}, reports/R2S2R_CATALOG_SAMPLE.md
"""
import collections, csv, hashlib, json, pathlib, random, re, statistics
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = pathlib.Path.home() / "workspace/r2s2r-test/data"
REPO = pathlib.Path.home() / "workspace/r2s2r-test/repo"
MJCF_DIR = pathlib.Path.home() / "workspace/r2s2r-test/mujoco-objects"
SEED, N = 20261222, 50
FORCED = ["obj_000010", "obj_000022"]  # Stage 3 pilot objects, packages local

# Field survival into MJCF, from exporter code path
# src/r2s2r/real2sim/assembly/mujoco_object.py::export_object
SURVIVAL = {
    "dimensions": "yes_mesh_bounds_only (no explicit dims in MJCF)",
    "mass_kg": "yes (inertial mass, from USD MassAPI, checked vs catalog)",
    "center_of_mass": "yes (inertial pos, from USD; not in catalog)",
    "inertia": "yes (diaginertia+quat, from USD; not in catalog)",
    "dynamic_friction": "yes_as_sliding (geom friction[0])",
    "static_friction": "NO_lost_in_export",
    "restitution": "NO_lost_in_export (fixed solref=.0045 1 instead)",
    "contact_source": "NO_not_in_package",
    "mass_source": "NO_not_in_package",
    "torsional_rolling_friction": "defaulted_fixed (.00010/.00025, all objects)",
    "floor_gravity_timestep": "NO_absent (floorless, no <option>)",
}

def mass_source(row):
    if row["paper_role"] == "train_id":
        return "documented_measured (docs: paper product base mass is " \
               "the measured mass of the complete item)"
    return "unknown_unstated (no provenance in catalog or docs checked)"

def flags(row):
    f = []
    if not row["mass_kg"] or row["mass_kg"] <= 0: f.append("invalid_mass")
    if any(row[k] <= 0 for k in ("size_x_mm", "size_y_mm", "size_z_mm")):
        f.append("invalid_dimensions")
    if not (0 <= row["restitution"] <= 1): f.append("invalid_restitution")
    if row["static_friction"] < 0 or row["dynamic_friction"] < 0:
        f.append("invalid_friction")
    if row["static_friction"] < row["dynamic_friction"]:
        f.append("static_lt_dynamic")
    if row["colliders"] < 1: f.append("no_colliders")
    vol = (row["size_x_mm"]/1000)*(row["size_y_mm"]/1000)*(row["size_z_mm"]/1000)
    dens = row["mass_kg"]/vol if vol else None
    if dens and dens > 2000: f.append(f"suspect_bbox_density_{dens:.0f}kg_m3")
    if dens and dens < 20: f.append(f"suspect_bbox_density_{dens:.0f}kg_m3")
    if row["static_friction"] >= 1.0: f.append("friction_at_1.0_suspect_default")
    if row["colliders"] > 500: f.append(f"colliders_{row['colliders']}_suspect")
    return f, dens

def local_package_facts(oid):
    """CoM/inertia/MJCF friction for downloaded objects, else None."""
    xml = MJCF_DIR / oid / "model.xml"
    if not xml.exists():
        return None
    text = xml.read_text()
    root = ET.fromstring(text)
    inertial = root.find(".//inertial")
    frictions = sorted({g.get("friction") for g in root.iter("geom")
                        if g.get("friction")})
    return {
        "mjcf_mass_kg": float(inertial.get("mass")),
        "mjcf_com_m": [float(x) for x in inertial.get("pos").split()],
        "mjcf_diaginertia_kg_m2": [float(x) for x in
                                   inertial.get("diaginertia").split()],
        "mjcf_geom_friction_attrs": frictions,
        "mjcf_mentions_restitution": "restitution" in text.lower(),
        "mjcf_has_floor_or_option": bool(root.find(".//option") is not None),
        "model_xml_sha256": hashlib.sha256(xml.read_bytes()).hexdigest(),
    }

def usd_contact(oid):
    usd = DATA / f"assets/objects/products/{oid}/model.usdc"
    if not usd.exists():
        return None
    from pxr import Usd, UsdPhysics
    stage = Usd.Stage.Open(str(usd))
    for prim in stage.Traverse():
        if prim.HasAPI(UsdPhysics.MaterialAPI):
            api = UsdPhysics.MaterialAPI(prim)
            return {"prim": str(prim.GetPath()),
                    "static_friction": api.GetStaticFrictionAttr().Get(),
                    "dynamic_friction": api.GetDynamicFrictionAttr().Get(),
                    "restitution": api.GetRestitutionAttr().Get()}
    return None

def exporter_code_path():
    src = REPO / "src/r2s2r/real2sim/assembly/mujoco_object.py"
    lines = src.read_text().splitlines()
    hits = {}
    for pat in [r'friction = row\["dynamic_friction"\]',
                r'friction=f"\{friction', r'solref=',
                r'"dynamic_friction": friction', r'static_friction',
                r'restitution']:
        hits[pat] = [f"{i+1}: {l.strip()}" for i, l in enumerate(lines)
                     if re.search(pat, l)]
    return {"file": "src/r2s2r/real2sim/assembly/mujoco_object.py",
            "function": "export_object (and _collision for geom attrs)",
            "repo_head": "4a076bbc238db27791240d719d78ae33aec5048a",
            "grep_hits": hits}

def main():
    import pyarrow.parquet as pq
    rows = pq.read_table(DATA / "metadata/objects.parquet").to_pylist()
    by_id = {r["object_id"]: r for r in rows}
    rng = random.Random(SEED)
    pool = [r["object_id"] for r in rows if r["object_id"] not in FORCED]
    sample_ids = FORCED + sorted(rng.sample(pool, N - len(FORCED)))
    sample = []
    for oid in sample_ids:
        r = by_id[oid]
        fl, dens = flags(r)
        local = local_package_facts(oid)
        sample.append({
            "object_id": oid, "paper_role": r["paper_role"] or "(none)",
            "dimensions_mm": [r["size_x_mm"], r["size_y_mm"], r["size_z_mm"]],
            "mass_kg": r["mass_kg"], "mass_source": mass_source(r),
            "static_friction": r["static_friction"],
            "dynamic_friction": r["dynamic_friction"],
            "restitution": r["restitution"],
            "contact_source": r["contact_source"],
            "center_of_mass_m": (local or {}).get("mjcf_com_m",
                                                 "unknown_not_in_catalog"),
            "inertia_kg_m2": (local or {}).get("mjcf_diaginertia_kg_m2",
                                               "unknown_not_in_catalog"),
            "colliders": r["colliders"],
            "bbox_density_kg_m3": round(dens, 1) if dens else None,
            "flags": fl,
            "mjcf_survival_basis": "verified_in_local_mjcf" if local
                                   else "by_exporter_code_path",
            "mjcf_static_friction_survives": False,
            "mjcf_restitution_survives": False,
            "mjcf_dynamic_friction_survives_as_sliding": True,
            "local_package": local,
        })

    def dist(key, data=rows):
        c = collections.Counter(r[key] for r in data)
        return {"unique": len(c),
                "top": [{"value": v, "count": n,
                         "share": round(n/len(data), 4)}
                        for v, n in c.most_common(8)]}
    all_flags = collections.Counter()
    for r in rows:
        for f in flags(r)[0]:
            all_flags[re.sub(r"_\d+.*$", "", f)] += 1
    summary = {
        "catalog_rows": len(rows), "release": rows[0]["release"],
        "license": rows[0]["license"], "sample_n": len(sample),
        "sample_seed": SEED, "sample_forced": FORCED,
        "catalog_sha256": hashlib.sha256(
            (DATA / "metadata/objects.parquet").read_bytes()).hexdigest(),
        "paper_role_counts": dict(collections.Counter(
            r["paper_role"] or "(none)" for r in rows)),
        "contact_source_counts": dict(collections.Counter(
            r["contact_source"] for r in rows)),
        "mass_source_counts": {
            "documented_measured_paper_train_id":
                sum(r["paper_role"] == "train_id" for r in rows),
            "unknown_unstated":
                sum(r["paper_role"] != "train_id" for r in rows)},
        "static_friction_catalog": dist("static_friction"),
        "dynamic_friction_catalog": dist("dynamic_friction"),
        "restitution_catalog": dist("restitution"),
        "contact_triple_unique": len({(r["static_friction"],
            r["dynamic_friction"], r["restitution"]) for r in rows}),
        "contact_triple_top": [
            {"triple": list(k), "count": n} for k, n in
            collections.Counter((r["static_friction"], r["dynamic_friction"],
                                 r["restitution"]) for r in rows).most_common(5)],
        "sample_contact_source": dict(collections.Counter(
            s["contact_source"] for s in sample)),
        "sample_mass_source": {
            "documented_measured": sum("documented" in s["mass_source"]
                                       for s in sample),
            "unknown_unstated": sum("unknown" in s["mass_source"]
                                    for s in sample)},
        "catalog_flag_counts": dict(all_flags),
        "sample_flagged_objects": [s["object_id"] for s in sample if s["flags"]],
        "mass_kg_range": [min(r["mass_kg"] for r in rows),
                          max(r["mass_kg"] for r in rows)],
        "colliders_range": [min(r["colliders"] for r in rows),
                            max(r["colliders"] for r in rows)],
        "null_fields_catalog": {c: sum(r[c] is None for r in rows)
                                for c in rows[0]},
        "mjcf_field_survival": SURVIVAL,
        "com_inertia_in_catalog": False,
    }
    repro = {"before_source": {}, "after_mjcf": {},
             "exporter": exporter_code_path()}
    for oid in FORCED:
        r = by_id[oid]
        repro["before_source"][oid] = {
            "catalog": {k: r[k] for k in ("static_friction",
                        "dynamic_friction", "restitution", "contact_source")},
            "usd_material_api": usd_contact(oid)}
        repro["after_mjcf"][oid] = local_package_facts(oid)

    out = ROOT / "results/r2s2r_catalog_sample"
    out.mkdir(parents=True, exist_ok=True)
    (out / "sample.json").write_text(json.dumps(sample, indent=2) + "\n")
    (out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    (out / "exporter_repro.json").write_text(json.dumps(repro, indent=2) + "\n")
    with open(out / "sample.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["object_id", "paper_role", "size_x_mm", "size_y_mm",
                    "size_z_mm", "mass_kg", "mass_source", "static_friction",
                    "dynamic_friction", "restitution", "contact_source",
                    "center_of_mass_m", "inertia_kg_m2", "colliders",
                    "bbox_density_kg_m3", "flags", "mjcf_survival_basis",
                    "mjcf_static_survives", "mjcf_restitution_survives",
                    "mjcf_dynamic_survives_as_sliding"])
        for s in sample:
            w.writerow([s["object_id"], s["paper_role"], *s["dimensions_mm"],
                        s["mass_kg"], s["mass_source"], s["static_friction"],
                        s["dynamic_friction"], s["restitution"],
                        s["contact_source"], s["center_of_mass_m"],
                        s["inertia_kg_m2"], s["colliders"],
                        s["bbox_density_kg_m3"], ";".join(s["flags"]),
                        s["mjcf_survival_basis"], False, False, True])
    write_report(summary, repro, sample)
    print(json.dumps({k: summary[k] for k in
          ("catalog_rows", "sample_n", "contact_source_counts",
           "mass_source_counts", "contact_triple_unique",
           "catalog_flag_counts")}, indent=2))

# Verification addendum (2026-12-23): appended verbatim so a rerun
# does not wipe it. See report for provenance.
ADDENDUM = '\n## Verification addendum (2026-12-23)\nIndependent re-derivation from the local catalog parquet, the 2 local\nUSD packages, their MJCF, and the exporter source (upstream HEAD\n4a076bb, working tree clean, unmodified). All headline numbers above\nreproduced exactly; gaps found were clarifications, fixed here.\n\n- Sample: 50/50 unique ids; seed 20261222 + forced pair reproduces the\n  exact id list; `sample.csv` and `sample.json` agree row-for-row and\n  every sampled mass/dimension/friction/restitution/contact_source\n  matches the catalog (0 mismatches). Sample-level repetition:\n  static 8 unique (0.4×24), dynamic 9 unique (0.34×29),\n  restitution 6 unique (0.04×29).\n- Catalog fields (28): object_id, family_id, paper_role,\n  paper_train_6, mass_kg, size_x/y/z_mm, colliders, texture_count,\n  engine_modules, uses_omniglass, optical_review_required,\n  needs_contact_priors, contact_binding_conflict, asset_path, entry,\n  preview_path, package_bytes/sha256, entry_sha256, preview_sha256,\n  release, license, static_friction, dynamic_friction, restitution,\n  contact_source. No CoM, inertia, mass_source, or friction-source\n  column exists — CoM/inertia missing from the catalog is confirmed by\n  schema, not just nulls. No None values; empty strings:\n  paper_role ×1186 (the "(none)" above), engine_modules ×590.\n- Mass provenance caveat: the 10 `simulation_ood` objects are also a\n  paper split (`manifests/README.md`: train 22 + ood 10), while the\n  measured-mass doc speaks of "27 products" — neither 22 nor 32. So\n  documented-measured mass is 22 confirmed by role, possibly 32;\n  unresolved from docs checked. The 22/1218 figure is a floor.\n- Friction provenance, stronger than stated above:\n  `docs/collect/randomization.md:74` says "the asset friction values\n  are estimates without supporting measurements" (paper-product\n  context). `contact_source` itself is not defined anywhere in the\n  repo docs/code searched; `asset` corresponds to values authored in\n  the USD MaterialAPI (importer `object_asset.py`), while `estimated`\n  (272) and `binding_repaired` (1, obj_000225) have no definition\n  found. No catalog contact value is documented as measured.\n- USD fields (2 local packages): `/Product` RigidBodyAPI+MassAPI\n  (mass, centerOfMass, diagonalInertia, principalAxes, density=0.0);\n  `/Product/Materials/Contact` MaterialAPI (static/dynamic friction,\n  restitution). USD mass = catalog mass = MJCF inertial mass exactly\n  for both; USD CoM/diagonal inertia match MJCF inertial pos/\n  diaginertia. The other 48 remain `unknown_not_in_catalog` for\n  CoM/inertia — present in their USD packages presumably, not local.\n- MJCF fields: compiler/asset/worldbody only; inertial\n  mass/pos/diaginertia/quat; collision geoms (15/15 and 20/20) carry\n  friction="<dynamic> .00010 .00025", solref=".0045 1", condim="6",\n  margin=".0003"; visual geoms carry none. No <option>, gravity,\n  "static", or "restitution" anywhere in either model.xml.\n  verify.json bounds size_mm matches catalog dimensions for both.\n- Export loss confirmed before/after for both objects, and the\n  "every object" claim holds for this release: the exporter guards\n  (optical_review_required / needs_contact_priors /\n  contact_binding_conflict) reject 0/1218 catalog rows, so no object\n  is refused instead of exported. Exact path:\n  `_mass_properties` (mujoco_object.py:48-54) reads USD MassAPI and\n  checks mass vs catalog (<1e-7); `export_object:300` reads only\n  `row["dynamic_friction"]`; `_collision:234-237` writes the fixed\n  friction/solref/condim/margin; result dict (:385) records only\n  dynamic_friction. `static_friction` and `restitution` do not appear\n  in the exporter file at all.\n'

def write_report(s, repro, sample):
    top = lambda d: ", ".join(f"{t['value']}×{t['count']}" for t in d["top"][:4])
    lines = f"""# R2S2R Catalog Provenance Sample — Part B
2026-12-22. Catalog release {s['release']}, {s['license']},
{s['catalog_rows']} rows (parquet sha256 `{s['catalog_sha256'][:16]}…`).
Sample: {s['sample_n']} objects (seed {s['sample_seed']}, forced Stage 3
pair {', '.join(s['sample_forced'])} + seeded random draw). No download,
no credentials, upstream repo unmodified (HEAD 4a076bb). Machine-readable:
`results/r2s2r_catalog_sample/{{sample.csv,sample.json,summary.json,exporter_repro.json}}`.
Reproduce: `~/workspace/r2s2r-test/repo/.venv/bin/python scripts/r2s2r_catalog_sample.py`

## Headline
Provenance is thin and contact values are templated at catalog scale;
the MJCF exporter then drops static friction and restitution for
**every** object. Mass is documented-measured for only
{s['mass_source_counts']['documented_measured_paper_train_id']}/{s['catalog_rows']}
objects; the rest is unstated. CoM/inertia are not in the catalog at all.

## Quantified (catalog-wide, n={s['catalog_rows']})
- paper_role: {s['paper_role_counts']}
- contact_source: {s['contact_source_counts']} (estimated share
  {s['contact_source_counts'].get('estimated',0)/s['catalog_rows']:.1%})
- mass source: documented measured (paper train_id) =
  {s['mass_source_counts']['documented_measured_paper_train_id']};
  unknown/unstated = {s['mass_source_counts']['unknown_unstated']}.
  No mass_source field exists in the catalog; classification is from
  docs (`docs/collect/randomization.md`: "Each product's base mass is
  the measured mass of the complete item", in paper-product context).
- static friction: {s['static_friction_catalog']['unique']} unique values;
  most frequent {top(s['static_friction_catalog'])}
- dynamic friction: {s['dynamic_friction_catalog']['unique']} unique;
  most frequent {top(s['dynamic_friction_catalog'])}
- restitution: {s['restitution_catalog']['unique']} unique;
  most frequent {top(s['restitution_catalog'])}
- (static, dynamic, restitution) triples: {s['contact_triple_unique']}
  unique for {s['catalog_rows']} objects; top triple
  {s['contact_triple_top'][0]['triple']} × {s['contact_triple_top'][0]['count']}.
  Consistent with material-class priors, not per-object measurement
  (suspected templating; `contact_source=asset` does not document a
  measurement method).
- mass range {s['mass_kg_range'][0]:.4f}–{s['mass_kg_range'][1]:.2f} kg;
  colliders {s['colliders_range'][0]}–{s['colliders_range'][1]}.
- null fields in catalog: { {k: v for k, v in s['null_fields_catalog'].items() if v} or 'none' }
- validity flags (catalog-wide): {s['catalog_flag_counts'] or 'none'}.
  Density/collider/friction=1.0 flags are *suspect*, not proof of error
  (bbox density overestimates for hollow/irregular shapes).

## Sample (n={s['sample_n']})
- contact_source in sample: {s['sample_contact_source']}
- mass source in sample: {s['sample_mass_source']}
- flagged sample objects: {s['sample_flagged_objects'] or 'none'}
- Per-object dimensions/mass/friction/restitution/CoM/inertia/sources/
  survival: `sample.csv` / `sample.json`. CoM/inertia are
  `unknown_not_in_catalog` except the 2 local packages, where they are
  read from MJCF inertial (origin: source USD MassAPI).

## MJCF field survival (all objects, exporter code path)
| field | survives into MJCF? |
|---|---|
"""
    for k, v in s["mjcf_field_survival"].items():
        lines += f"| {k} | {v} |\n"
    lines += f"""
Basis: verified in local `model.xml` for {', '.join(s['sample_forced'])};
for the other {s['sample_n']-2} sample objects the packages are not local
(downloading out of scope) and survival is determined by the exporter
code path, which is unconditional — labelled `by_exporter_code_path`
per row. It is not a claim that those exports were executed.

## Exporter defect — minimal before/after reproduction
Before (source catalog + USD `/Product/Materials/Contact` MaterialAPI):
"""
    for oid, b in repro["before_source"].items():
        a = repro["after_mjcf"][oid]
        lines += (f"- {oid}: catalog static={b['catalog']['static_friction']} "
                  f"dynamic={b['catalog']['dynamic_friction']} "
                  f"restitution={b['catalog']['restitution']} "
                  f"(contact_source={b['catalog']['contact_source']}); "
                  f"USD {b['usd_material_api']}\n"
                  f"  After MJCF: geom friction attrs {a['mjcf_geom_friction_attrs']} "
                  f"(sliding=dynamic value, torsional/rolling fixed defaults), "
                  f"restitution mentioned: {a['mjcf_mentions_restitution']}, "
                  f"floor/option present: {a['mjcf_has_floor_or_option']}.\n")
    lines += """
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
"""
    lines += ADDENDUM
    (ROOT / "reports/R2S2R_CATALOG_SAMPLE.md").write_text(lines)

if __name__ == "__main__":
    main()
