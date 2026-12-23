"""Canonical schema for Real2Sim yardstick scenes.

A scene is a plain JSON-compatible dict. Every physical value is a
provenance-labelled record: {"value": ..., "provenance": <label>,
"uncertainty": ..., "source": ...}. Friction is never inferred from
ordinary video: without a valid force/push measurement it is "unknown".
"""
from __future__ import annotations
import hashlib, json, math

PROVENANCE = {"measured", "computed", "estimated", "templated", "authored", "unknown"}
# "computed" = computed from measured data (brief wording); kept short for JSON.
STATUSES = {"pass", "fail", "warn", "unknown", "not_applicable"}
CAUSES = {"missing_data", "reconstruction_error", "invalid_physics_metadata",
          "collision_contact_artifact", "solver_numerical", "simulator_config",
          "evaluator_issue", "unknown", "none"}

def pv(value, provenance="unknown", uncertainty=None, source=None):
    if provenance not in PROVENANCE:
        raise ValueError(f"bad provenance {provenance!r}")
    return {"value": value, "provenance": provenance,
            "uncertainty": uncertainty, "source": source}

def is_pv(x):
    return isinstance(x, dict) and "value" in x and x.get("provenance") in PROVENANCE

def canonical_hash(obj) -> str:
    return hashlib.sha256(json.dumps(obj, sort_keys=True, default=str).encode()).hexdigest()

def _finite(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)

def validate_scene(scene):
    """Return list of schema error strings (empty = valid)."""
    errs = []
    if not isinstance(scene, dict):
        return ["scene is not an object"]
    for k in ("scene_id", "source_system", "system_version", "input_hash",
              "output_hash", "units", "gravity_m_s2", "objects"):
        if k not in scene:
            errs.append(f"missing scene field {k}")
    if scene.get("units") not in ("m", "cm", "mm", "unknown"):
        errs.append(f"invalid units {scene.get('units')!r}")
    if not _finite(scene.get("gravity_m_s2")) or scene.get("gravity_m_s2", 0) <= 0:
        errs.append("gravity_m_s2 must be positive finite")
    objs = scene.get("objects")
    if not isinstance(objs, list) or not objs:
        errs.append("objects must be a non-empty list")
        return errs
    seen = set()
    for o in objs:
        oid = o.get("object_id", "<missing>")
        if oid in seen:
            errs.append(f"duplicate object_id {oid}")
        seen.add(oid)
        for k in ("object_id", "part_ids", "shape", "dimensions_m", "pose",
                  "scale", "mass_kg", "center_of_mass_m", "inertia_kg_m2",
                  "friction_static", "friction_dynamic", "restitution",
                  "material", "collision", "articulation", "support_id"):
            if k not in o:
                errs.append(f"{oid}: missing field {k}")
        dims = o.get("dimensions_m")
        if not (isinstance(dims, list) and len(dims) == 3 and all(_finite(d) and d > 0 for d in dims)):
            errs.append(f"{oid}: dimensions_m must be 3 positive finite numbers")
        pose = o.get("pose") or {}
        pos, quat = pose.get("position_m"), pose.get("quaternion_wxyz")
        if not (isinstance(pos, list) and len(pos) == 3 and all(_finite(v) for v in pos)):
            errs.append(f"{oid}: pose.position_m invalid")
        if not (isinstance(quat, list) and len(quat) == 4 and all(_finite(v) for v in quat)):
            errs.append(f"{oid}: pose.quaternion_wxyz invalid")
        elif abs(math.sqrt(sum(v*v for v in quat)) - 1.0) > 1e-3:
            errs.append(f"{oid}: quaternion not unit norm")
        for k in ("scale", "mass_kg", "friction_static", "friction_dynamic", "restitution"):
            if k in o and not is_pv(o[k]):
                errs.append(f"{oid}: {k} must be provenance-labelled value")
        for k in ("center_of_mass_m", "inertia_kg_m2"):
            v = o.get(k)
            if v is not None and not is_pv(v):
                errs.append(f"{oid}: {k} must be provenance-labelled or null")
            elif is_pv(v) and v["value"] is not None:
                val = v["value"]
                if not (isinstance(val, list) and len(val) == 3 and all(_finite(x) for x in val)):
                    errs.append(f"{oid}: {k}.value must be 3 finite numbers or null")
        col = o.get("collision") or {}
        if col.get("type") not in ("box", "sphere", "cylinder", "convex_hull",
                                   "triangle_mesh", "compound", "none", "unknown"):
            errs.append(f"{oid}: collision.type invalid {col.get('type')!r}")
        art = o.get("articulation") or {}
        if art.get("type") not in ("rigid", "hinge", "prismatic", "fixed", "unknown"):
            errs.append(f"{oid}: articulation.type invalid")
    return errs
