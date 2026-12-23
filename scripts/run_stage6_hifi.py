#!/usr/bin/env python3
"""Stage 6 HiFiScenes scene_132 pilot runner.

Hash-freezes the released scene_132 asset in place (manifest only;
the ~149 MB of raw files are neither copied nor modified), adapts
objects.json (+ USD physics metadata when pxr is importable) to the
canonical schema at two explicitly separate levels -- 446 part
records and 19 USD rigid-body groups -- and runs the independent
evaluator on each. No combined score, no leaderboard, nothing
repaired: unstated supports/expected lists/ground truth stay absent.

  python3 scripts/run_stage6_hifi.py [--raw-dir PATH] [--force]

For the USD-enriched run use an interpreter with usd-core, e.g.
  ~/workspace/venvs/hifiscenes/bin/python scripts/run_stage6_hifi.py
Without pxr the objects scene still runs (USD fields unknown) and
the rigid-group scene is skipped and recorded as skipped.
Refuses to overwrite existing Stage 6 outputs unless --force.
"""
import argparse
import collections
import hashlib
import json
import math
import pathlib
import platform
import statistics
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from yardstick_eval import evaluate
from adapters.hifi_objects import HiFiObjectsAdapter

ROOT = pathlib.Path(__file__).resolve().parent.parent
DEFAULT_RAW = (pathlib.Path.home() / "workspace/goals"
               / "world-model-contribution/hidden_files"
               / "hifiscenes-first-look/scene_132")
# Scene-specific provenance classification, from the prior exact-gate
# analysis in ~/workspace/yardstick/REPORT.md (mass ~42 kg/m3 x bbox
# volume with 0.6/48 kg clamps; one physics material definition).
# The asset itself states no provenance; these labels are ours.
PROVENANCE = {
    "mass_kg": ("templated",
                "Stage 6 classification: authored masses follow "
                "~42 kg/m3 x bbox volume with 0.6 kg floor / 48 kg "
                "cap (11/19 groups clamped); no measurement stated "
                "in the asset"),
    "friction": ("templated",
                 "single USD physics material definition for the "
                 "whole scene; no per-object measurement stated"),
}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _stats(values):
    values = sorted(values)
    return {"n": len(values), "min": values[0],
            "median": statistics.median(values), "max": values[-1]}


def _iou(a, b):
    lo = [max(a["bbox_min"][i], b["bbox_min"][i]) for i in range(3)]
    hi = [min(a["bbox_max"][i], b["bbox_max"][i]) for i in range(3)]
    inter = math.prod(max(0.0, hi[i] - lo[i]) for i in range(3))
    va, vb = math.prod(a["bbox_size"]), math.prod(b["bbox_size"])
    return inter / (va + vb - inter) if va + vb - inter > 0 else 0.0


def per_check_counts(evaluation):
    out = {}
    for r in evaluation["results"]:
        out.setdefault(r["check"], collections.Counter())[r["status"]] += 1
    return {k: dict(sorted(v.items())) for k, v in sorted(out.items())}


def summarise(raw_dir, data, objects_scene, objects_eval,
              groups_scene, groups_eval):
    objs = data["objects"]
    structs = data["structures"]
    floor = data["levels"][0]["floor_elevation_m"]
    gaps = [o["bbox_min"][2] - floor for o in objs]
    pairs = [(_iou(a, b), a["id"], b["id"])
             for i, a in enumerate(objs) for b in objs[i + 1:]]
    summary = {
        "scene_id": data["scene_id"],
        "object_records": len(objs),
        "structure_records": len(structs),
        "categories": dict(collections.Counter(
            o["category"] for o in objs).most_common()),
        "structure_categories": dict(collections.Counter(
            o["category"] for o in structs).most_common()),
        "motion_types": dict(collections.Counter(
            o["motion_type"] for o in objs)),
        "has_collision_true": sum(bool(o["has_collision"]) for o in objs),
        "has_rigid_body_flag_true": sum(
            bool(o["has_rigid_body"]) for o in objs),
        "bbox_max_dim_m": _stats([max(o["bbox_size"]) for o in objs]),
        "bbox_volume_m3": _stats([math.prod(o["bbox_size"]) for o in objs]),
        "records_max_dim_lt_0p02m": sum(
            max(o["bbox_size"]) < 0.02 for o in objs),
        "floor_elevation_m_stated": floor,
        "bbox_bottom_gap_to_stated_floor_m": _stats(gaps),
        "records_bottom_within_0p02m_of_stated_floor": sum(
            abs(g) <= 0.02 for g in gaps),
        "records_bottom_below_stated_floor_by_gt_0p002m": sum(
            g < -0.002 for g in gaps),
        "records_bottom_above_stated_floor_by_gt_0p02m": sum(
            g > 0.02 for g in gaps),
        "modal_bbox_bottom_z_m": collections.Counter(
            round(o["bbox_min"][2], 4) for o in objs).most_common(1)[0],
        "aabb_iou_pairs": {
            f"gt_{t}": {
                "unordered_pairs": sum(v > t for v, _, _ in pairs),
                "records_involved": len(
                    {x for v, a, b in pairs if v > t for x in (a, b)}),
            } for t in (0.05, 0.5)
        },
        "top_aabb_iou_pairs": [
            {"iou": round(v, 4), "a": a, "b": b}
            for v, a, b in sorted(pairs, reverse=True)[:5]],
        "evaluator_objects_scene": {
            "status_counts": objects_eval["status_counts"],
            "per_check": per_check_counts(objects_eval),
        },
        "usd_status": objects_scene["raw_observations"]["usd_status"],
    }
    usd = objects_scene["raw_observations"].get("usd")
    if usd:
        materials = usd["physics_materials"]
        summary["usd"] = {
            "meters_per_unit": usd["meters_per_unit"],
            "up_axis": usd["up_axis"],
            "physics_scene": usd["physics_scene"],
            "prim_type_counts": usd["prim_type_counts"],
            "joint_prim_count": usd["joint_prim_count"],
            "collision": usd["collision"],
            "physics_material_count": len(materials),
            "physics_materials": [
                {k: m[k] for k in ("prim_path", "static_friction",
                                   "dynamic_friction", "restitution",
                                   "density")}
                | {"bound_prim_count": len(m["bound_prim_paths"])}
                for m in materials],
            "rigid_group_count": len(usd["rigid_groups"]),
            "rigid_body_enabled_true": sum(
                g["rigid_body_enabled"] for g in usd["rigid_groups"]),
            "rigid_group_child_prims": sum(
                len(g["child_prim_paths"]) for g in usd["rigid_groups"]),
        }
        bound = {p for m in materials for p in m["bound_prim_paths"]}
        summary["usd"]["object_records_physics_material_bound"] = sum(
            o["prim_path"] in bound for o in objs)
        summary["usd"]["structure_records_physics_material_bound"] = sum(
            o["prim_path"] in bound for o in structs)
    if groups_scene is not None:
        groups = groups_scene["objects"]
        masses = [g["mass_kg"]["value"] for g in groups]
        densities = [g["raw"]["bbox_density_kg_m3"] for g in groups]
        uncapped = [g for g in groups
                    if 0.6001 < g["mass_kg"]["value"] < 47.999]
        summary["rigid_groups"] = {
            "count": len(groups),
            "child_records_total": sum(len(g["part_ids"]) for g in groups),
            "enabled_true": sum(
                g["raw"]["rigid_body_enabled"] for g in groups),
            "mass_kg": _stats(masses),
            "mass_at_0p6kg_floor": sum(abs(m - 0.6) < 1e-4 for m in masses),
            "mass_at_48kg_cap": sum(m == 48.0 for m in masses),
            "bbox_density_kg_m3": _stats(densities),
            "uncapped_groups": len(uncapped),
            "uncapped_bbox_densities_kg_m3": sorted(
                round(g["raw"]["bbox_density_kg_m3"], 2) for g in uncapped),
            "groups": [{
                "object_id": g["object_id"],
                "categories": g["raw"]["category_counts"],
                "child_records": len(g["part_ids"]),
                "mass_kg": g["mass_kg"]["value"],
                "dimensions_m": [round(d, 4) for d in g["dimensions_m"]],
                "bbox_density_kg_m3": round(
                    g["raw"]["bbox_density_kg_m3"], 2),
                "bbox_bottom_z_m": round(g["raw"]["bbox_min_m"][2], 4),
                "rigid_body_enabled": g["raw"]["rigid_body_enabled"],
            } for g in sorted(groups, key=lambda g: -g["mass_kg"]["value"])],
        }
        summary["evaluator_rigid_groups_scene"] = {
            "status_counts": groups_eval["status_counts"],
            "per_check": per_check_counts(groups_eval),
        }
    return summary


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw-dir", default=str(DEFAULT_RAW))
    ap.add_argument("--force", action="store_true",
                    help="overwrite existing Stage 6 outputs")
    a = ap.parse_args()
    raw = pathlib.Path(a.raw_dir)
    out = ROOT / "results/stage6_hifi"
    outputs = ["raw_manifest.json", "canonical_objects.json",
               "evaluation_objects.json", "canonical_rigid_groups.json",
               "evaluation_rigid_groups.json", "summary.json",
               "run_log.json"]
    existing = [n for n in outputs if (out / n).exists()]
    if existing and not a.force:
        print(f"refusing to overwrite existing {existing} in {out}; "
              "pass --force to regenerate", file=sys.stderr)
        return 2
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()

    # 1. Hash-freeze raw input in place (manifest only, no copy).
    files = []
    for p in sorted(raw.rglob("*")):
        if p.is_file():
            files.append({"path": str(p.relative_to(raw)),
                          "bytes": p.stat().st_size,
                          "sha256": sha256(p)})
    archive = raw.parent / (raw.name + ".zip")
    manifest = {
        "raw_dir": str(raw),
        "frozen_unix": time.time(),
        "note": "hash manifest only; raw files neither copied nor "
                "modified",
        "file_count": len(files),
        "total_bytes": sum(f["bytes"] for f in files),
        "files": files,
        "source_archive": (
            {"path": str(archive), "bytes": archive.stat().st_size,
             "sha256": sha256(archive)} if archive.is_file() else None),
    }
    (out / "raw_manifest.json").write_text(json.dumps(manifest, indent=2))
    print(f"froze {len(files)} files, {manifest['total_bytes']} bytes")

    # 2. Adapt + evaluate, part-record level then rigid-group level.
    data = json.loads((raw / "objects.json").read_text())
    adapter = HiFiObjectsAdapter()
    common = dict(provenance=PROVENANCE,
                  source_system="HiFiScenes scene_132 (released asset)",
                  system_version="objects.json schema 1.0; dataset "
                                 "version not pinned locally")
    objects_scene = adapter.load(raw, **common)
    (out / "canonical_objects.json").write_text(
        json.dumps(objects_scene, indent=2))
    objects_eval = evaluate(objects_scene)
    (out / "evaluation_objects.json").write_text(
        json.dumps(objects_eval, indent=2))
    print("objects scene", len(objects_scene["objects"]),
          objects_eval["status_counts"])

    groups_scene = groups_eval = None
    groups_skipped = None
    try:
        groups_scene = adapter.load_rigid_groups(raw, **common)
    except ValueError as exc:
        groups_skipped = str(exc)
        print("rigid-group scene skipped:", groups_skipped)
    if groups_scene is not None:
        (out / "canonical_rigid_groups.json").write_text(
            json.dumps(groups_scene, indent=2))
        groups_eval = evaluate(groups_scene)
        (out / "evaluation_rigid_groups.json").write_text(
            json.dumps(groups_eval, indent=2))
        print("rigid-groups scene", len(groups_scene["objects"]),
              groups_eval["status_counts"])

    summary = summarise(raw, data, objects_scene, objects_eval,
                        groups_scene, groups_eval)
    (out / "summary.json").write_text(json.dumps(summary, indent=2))

    run_log = {
        "command": "python3 scripts/run_stage6_hifi.py",
        "raw_dir": str(raw),
        "runtime_s": round(time.time() - t0, 3),
        "python": sys.version,
        "platform": platform.platform(),
        "usd_status": objects_scene["raw_observations"]["usd_status"],
        "rigid_group_scene_skipped": groups_skipped,
        "status_counts": {
            "objects": objects_eval["status_counts"],
            "rigid_groups": (groups_eval["status_counts"]
                             if groups_eval else None),
        },
        "note": "released-asset evaluation only; no converter was run, "
                "no ground truth exists for this borrowed room, no "
                "combined score",
    }
    (out / "run_log.json").write_text(json.dumps(run_log, indent=2))
    print("wrote", out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
