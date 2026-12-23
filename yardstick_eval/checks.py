"""Stage 2 independent checks. Each check reports separately; there is
deliberately NO combined score. Analytic reference dynamics only
(settle/push/drop/stack/placement) — engine runs belong to later stages
and must not be conflated with these checks.
"""
from __future__ import annotations
import math
from .schema import validate_scene, is_pv

TOL = {"dim_m": 0.005, "pose_m": 0.01, "mass_rel": 0.05, "com_m": 0.01,
       "inertia_rel": 0.10, "gap_m": 0.002, "collision_rel": 0.05,
       "push_rel": 0.20, "placement_m": 0.01}

def _r(check, oid, status, measured=None, expected=None, tol=None,
       cause="none", detail=""):
    return {"check": check, "object_id": oid, "status": status,
            "measured": measured, "expected": expected, "tolerance": tol,
            "cause": cause if status in ("fail", "warn", "unknown") else "none",
            "detail": detail}

def _aabb(o):
    p, d = o["pose"]["position_m"], o["dimensions_m"]
    return ([p[i]-d[i]/2 for i in range(3)], [p[i]+d[i]/2 for i in range(3)])

def _iou(a, b):
    lo = [max(a[0][i], b[0][i]) for i in range(3)]
    hi = [min(a[1][i], b[1][i]) for i in range(3)]
    inter = math.prod(max(0.0, hi[i]-lo[i]) for i in range(3))
    va = math.prod(a[1][i]-a[0][i] for i in range(3))
    vb = math.prod(b[1][i]-b[0][i] for i in range(3))
    return inter/(va+vb-inter) if va+vb-inter > 0 else 0.0

def _gt(scene, oid):
    return (scene.get("ground_truth") or {}).get(oid)

def check_schema(scene):
    errs = validate_scene(scene)
    return [_r("01_schema", None, "pass" if not errs else "fail",
               measured=errs or "valid", cause="invalid_physics_metadata",
               detail="; ".join(errs))]

def check_scale(scene):
    out = []
    if scene.get("units") != "m":
        out.append(_r("02_metric_scale", None, "fail", scene.get("units"), "m",
                      cause="reconstruction_error", detail="scene units not metres"))
    for o in scene["objects"]:
        gt, s = _gt(scene, o["object_id"]), (o.get("scale") or {}).get("value")
        if s is None or s <= 0:
            out.append(_r("02_metric_scale", o["object_id"], "fail", s, ">0",
                          cause="invalid_physics_metadata"))
        elif gt and abs(s-gt.get("scale", 1.0)) > 0.01:
            out.append(_r("02_metric_scale", o["object_id"], "fail", s, gt.get("scale", 1.0),
                          0.01, "reconstruction_error", "scale vs ground truth"))
        elif gt:
            ratios = [o["dimensions_m"][i]/gt["dimensions_m"][i] for i in range(3)]
            med = sorted(ratios)[1]
            out.append(_r("02_metric_scale", o["object_id"],
                          "pass" if abs(med-1) <= 0.02 else "fail",
                          round(med, 4), 1.0, 0.02, "reconstruction_error",
                          "median dimension ratio vs ground truth"))
        else:
            out.append(_r("02_metric_scale", o["object_id"], "unknown", s, None,
                          cause="missing_data", detail="no ground-truth scale"))
    return out

def check_separation(scene):
    out, ids = [], [o["object_id"] for o in scene["objects"]]
    exp = scene.get("expected_object_ids")
    if exp:
        missing, extra = sorted(set(exp)-set(ids)), sorted(set(ids)-set(exp))
        out.append(_r("03_separation", None,
                      "pass" if not missing and not extra else "fail",
                      {"missing": missing, "extra": extra}, exp,
                      cause="reconstruction_error",
                      detail="missing=merged/undetected, extra=split/spurious"))
    else:
        out.append(_r("03_separation", None, "unknown", ids, None,
                      cause="missing_data", detail="no expected object list"))
    for i, a in enumerate(scene["objects"]):
        for b in scene["objects"][i+1:]:
            v = _iou(_aabb(a), _aabb(b))
            if v > 0.5:
                out.append(_r("03_separation", a["object_id"], "fail", round(v, 3),
                              "<=0.5 IoU", 0.5, "reconstruction_error",
                              f"AABB IoU with {b['object_id']} suggests merged/duplicate"))
    return out

def check_dimensions_pose(scene):
    out = []
    for o in scene["objects"]:
        gt = _gt(scene, o["object_id"])
        if not gt:
            out.append(_r("04_dimensions_pose", o["object_id"], "unknown",
                          o["dimensions_m"], None, cause="missing_data"))
            continue
        derr = max(abs(o["dimensions_m"][i]-gt["dimensions_m"][i]) for i in range(3))
        perr = math.dist(o["pose"]["position_m"], gt["position_m"])
        ok = derr <= TOL["dim_m"] and perr <= TOL["pose_m"]
        out.append(_r("04_dimensions_pose", o["object_id"], "pass" if ok else "fail",
                      {"dim_err_m": round(derr, 5), "pose_err_m": round(perr, 5)},
                      {"dim_m": TOL["dim_m"], "pose_m": TOL["pose_m"]},
                      cause="reconstruction_error"))
    return out

def check_penetration(scene):
    out, floor = [], scene.get("floor_z_m", 0.0)
    for o in scene["objects"]:
        lo, _ = _aabb(o)
        pen = floor - lo[2]
        out.append(_r("05_initial_penetration", o["object_id"],
                      "fail" if pen > TOL["gap_m"] else "pass",
                      round(pen, 5), "<=0.002 m below floor", TOL["gap_m"],
                      "collision_contact_artifact"))
    for i, a in enumerate(scene["objects"]):
        for b in scene["objects"][i+1:]:
            if a.get("support_id") == b["object_id"] or b.get("support_id") == a["object_id"]:
                continue
            v = _iou(_aabb(a), _aabb(b))
            if v > 0.05:
                out.append(_r("05_initial_penetration", a["object_id"], "fail",
                              round(v, 3), "<=0.05 IoU", 0.05,
                              "collision_contact_artifact", f"overlaps {b['object_id']}"))
    return out

def check_mass(scene):
    out = []
    for o in scene["objects"]:
        m, gt = (o.get("mass_kg") or {}).get("value"), _gt(scene, o["object_id"])
        if m is None:
            out.append(_r("06_mass", o["object_id"], "unknown", None, None,
                          cause="missing_data")); continue
        if m <= 0 or not math.isfinite(m):
            out.append(_r("06_mass", o["object_id"], "fail", m, ">0",
                          cause="invalid_physics_metadata")); continue
        if gt:
            rel = abs(m-gt["mass_kg"])/gt["mass_kg"]
            out.append(_r("06_mass", o["object_id"],
                          "pass" if rel <= TOL["mass_rel"] else "fail",
                          m, gt["mass_kg"], TOL["mass_rel"], "reconstruction_error",
                          f"rel err {rel:.3f}, provenance {(o.get('mass_kg') or {}).get('provenance')}"))
        else:
            vol = math.prod(o["dimensions_m"]); dens = m/vol if vol else 0
            out.append(_r("06_mass", o["object_id"],
                          "warn" if not (1 <= dens <= 20000) else "unknown",
                          {"mass_kg": m, "bbox_density": round(dens, 1)}, None,
                          cause="missing_data",
                          detail="no ground truth; plausibility only, not accuracy"))
    return out

def check_com(scene):
    out = []
    for o in scene["objects"]:
        com, gt = o.get("center_of_mass_m"), _gt(scene, o["object_id"])
        if not is_pv(com) or com["value"] is None:
            out.append(_r("07_center_of_mass", o["object_id"], "fail", None,
                          "finite CoM", cause="missing_data")); continue
        lo, hi = _aabb(o)
        inside = all(lo[i]-1e-9 <= com["value"][i] <= hi[i]+1e-9 for i in range(3))
        if not inside:
            out.append(_r("07_center_of_mass", o["object_id"], "fail", com["value"],
                          {"aabb_lo": lo, "aabb_hi": hi}, cause="invalid_physics_metadata",
                          detail="CoM outside bounding box")); continue
        if gt and gt.get("center_of_mass_m"):
            err = math.dist(com["value"], gt["center_of_mass_m"])
            out.append(_r("07_center_of_mass", o["object_id"],
                          "pass" if err <= TOL["com_m"] else "fail",
                          round(err, 5), TOL["com_m"], TOL["com_m"],
                          "reconstruction_error"))
        else:
            out.append(_r("07_center_of_mass", o["object_id"], "unknown",
                          com["value"], None, cause="missing_data",
                          detail="inside bbox; accuracy unknown without ground truth"))
    return out

def check_inertia(scene):
    out = []
    for o in scene["objects"]:
        iner, gt = o.get("inertia_kg_m2"), _gt(scene, o["object_id"])
        if not is_pv(iner) or iner["value"] is None or any(v <= 0 for v in iner["value"]):
            out.append(_r("08_inertia", o["object_id"], "fail",
                          None if not is_pv(iner) else iner["value"],
                          "3 positive principal moments", cause="missing_data",
                          detail="missing/zero inertia")); continue
        a, b, c = iner["value"]
        if a+b < c or a+c < b or b+c < a:
            out.append(_r("08_inertia", o["object_id"], "fail", iner["value"],
                          "triangle inequalities", cause="invalid_physics_metadata")); continue
        if gt and gt.get("inertia_kg_m2"):
            rel = max(abs(iner["value"][i]-gt["inertia_kg_m2"][i])/gt["inertia_kg_m2"][i]
                      for i in range(3))
            out.append(_r("08_inertia", o["object_id"],
                          "pass" if rel <= TOL["inertia_rel"] else "fail",
                          round(rel, 4), TOL["inertia_rel"], TOL["inertia_rel"],
                          "reconstruction_error", "max rel err vs ground truth"))
        else:
            out.append(_r("08_inertia", o["object_id"], "unknown", iner["value"],
                          None, cause="missing_data"))
    return out

def check_friction_provenance(scene):
    out = []
    for o in scene["objects"]:
        for k in ("friction_static", "friction_dynamic", "restitution"):
            rec = o.get(k) or {}; v, prov = rec.get("value"), rec.get("provenance", "unknown")
            if v is None or prov == "unknown":
                out.append(_r("09_friction_restitution_provenance", o["object_id"],
                              "unknown", None, None, cause="missing_data",
                              detail=f"{k} unknown — not inferred")); continue
            bad = (v < 0) or (k == "restitution" and v > 1) or (k != "restitution" and v > 3)
            if bad:
                out.append(_r("09_friction_restitution_provenance", o["object_id"],
                              "fail", v, "physical range", cause="invalid_physics_metadata",
                              detail=k)); continue
            status = "pass" if prov in ("measured", "computed") else "warn"
            out.append(_r("09_friction_restitution_provenance", o["object_id"], status,
                          v, prov, cause="missing_data" if status == "warn" else "none",
                          detail=f"{k} provenance={prov}" +
                                 ("" if status == "pass" else " (not measured)")))
    return out

def check_collision(scene):
    out = []
    for o in scene["objects"]:
        col = o["collision"]
        if col["type"] in ("none", "unknown"):
            out.append(_r("10_collision_representation", o["object_id"], "fail",
                          col["type"], "usable collider", cause="missing_data")); continue
        cd = col.get("dimensions_m")
        if cd:
            rel = max(abs(cd[i]-o["dimensions_m"][i])/o["dimensions_m"][i] for i in range(3))
            out.append(_r("10_collision_representation", o["object_id"],
                          "pass" if rel <= TOL["collision_rel"] else "fail",
                          {"type": col["type"], "max_rel_dim_err": round(rel, 4)},
                          TOL["collision_rel"], TOL["collision_rel"],
                          "collision_contact_artifact",
                          "collider dims vs visual dims"))
        else:
            out.append(_r("10_collision_representation", o["object_id"], "warn",
                          col["type"], "collider dimensions", cause="missing_data"))
    return out

def _support_top(scene, o):
    sid = o.get("support_id")
    if sid:
        for s in scene["objects"]:
            if s["object_id"] == sid:
                return _aabb(s)[1][2], s
    return scene.get("floor_z_m", 0.0), None

def check_settling(scene):
    out = []
    for o in scene["objects"]:
        lo, _ = _aabb(o); top, sup = _support_top(scene, o)
        gap = lo[2]-top
        if gap < -TOL["gap_m"]:
            st, cause = "fail", "collision_contact_artifact"
        elif gap > 0.02:
            st, cause = "fail", "reconstruction_error"  # floating; would fall
        else:
            st, cause = "pass", "none"
        out.append(_r("11_gravity_settling", o["object_id"], st, round(gap, 5),
                      "gap in [-0.002, 0.02] m", TOL["gap_m"], cause,
                      f"analytic settle onto {sup['object_id'] if sup else 'floor'}; "
                      "final gap 0 after drop" if st == "pass" else
                      "floating/penetrating at rest"))
    return out

def check_support(scene):
    out, by_id = [], {o["object_id"]: o for o in scene["objects"]}
    for o in scene["objects"]:
        sid = o.get("support_id")
        if sid is None:
            lo, _ = _aabb(o); gap = lo[2]-scene.get("floor_z_m", 0.0)
            out.append(_r("12_contact_support", o["object_id"],
                          "pass" if abs(gap) <= 0.02 else "fail", round(gap, 5),
                          "resting on floor", 0.02, "reconstruction_error")); continue
        if sid not in by_id:
            out.append(_r("12_contact_support", o["object_id"], "fail", sid,
                          "existing support", cause="missing_data")); continue
        lo, hi = _aabb(o); slo, shi = _aabb(by_id[sid])
        gap = lo[2]-shi[2]
        overlap = all(min(hi[i], shi[i]) > max(lo[i], slo[i]) for i in (0, 1))
        out.append(_r("12_contact_support", o["object_id"],
                      "pass" if abs(gap) <= 0.02 and overlap else "fail",
                      {"gap_m": round(gap, 5), "xy_overlap": overlap},
                      "contact with support footprint", 0.02,
                      "collision_contact_artifact"))
    return out

def check_articulation(scene):
    out = []
    for o in scene["objects"]:
        art = o["articulation"]
        if art["type"] in ("rigid", "fixed"):
            out.append(_r("13_articulation", o["object_id"], "not_applicable",
                          art["type"], None)); continue
        axis, lim, init = art.get("axis"), art.get("limits"), art.get("initial")
        problems = []
        if not (isinstance(axis, list) and len(axis) == 3 and
                abs(math.sqrt(sum(v*v for v in axis))-1) <= 1e-3):
            problems.append("axis not unit vector")
        if not (isinstance(lim, list) and len(lim) == 2 and lim[0] < lim[1]):
            problems.append("limits inverted/missing")
        elif init is None or not (lim[0] <= init <= lim[1]):
            problems.append("initial outside limits")
        if art["type"] == "hinge" and isinstance(lim, list) and lim[1]-lim[0] > 2*math.pi+1e-9:
            problems.append("hinge range > 2pi")
        out.append(_r("13_articulation", o["object_id"],
                      "fail" if problems else "pass", art, "valid joint",
                      cause="invalid_physics_metadata", detail="; ".join(problems)))
    return out

def check_push(scene, v0=1.0):
    out, g = [], scene["gravity_m_s2"]
    for o in scene["objects"]:
        mu, gt = (o.get("friction_dynamic") or {}).get("value"), _gt(scene, o["object_id"])
        if mu is None or (o.get("friction_dynamic") or {}).get("provenance") == "unknown":
            out.append(_r("14_push", o["object_id"], "unknown", None, None,
                          cause="missing_data",
                          detail="friction unknown; slide distance not predicted")); continue
        if mu <= 0:
            out.append(_r("14_push", o["object_id"], "fail", mu, ">0",
                          cause="invalid_physics_metadata")); continue
        slide = v0*v0/(2*mu*g)
        if gt and "push_slide_m" in gt:
            rel = abs(slide-gt["push_slide_m"])/gt["push_slide_m"]
            out.append(_r("14_push", o["object_id"],
                          "pass" if rel <= TOL["push_rel"] else "fail",
                          round(slide, 4), round(gt["push_slide_m"], 4),
                          TOL["push_rel"], "reconstruction_error",
                          f"analytic slide at v0={v0} m/s, rel err {rel:.3f}"))
        else:
            out.append(_r("14_push", o["object_id"], "unknown", round(slide, 4),
                          None, cause="missing_data",
                          detail="predicted slide; no reference trajectory"))
    return out

def check_drop(scene, drop_h=0.30):
    out = []
    for o in scene["objects"]:
        e, gt = (o.get("restitution") or {}).get("value"), _gt(scene, o["object_id"])
        if e is None or (o.get("restitution") or {}).get("provenance") == "unknown":
            out.append(_r("15_drop", o["object_id"], "unknown", None, None,
                          cause="missing_data")); continue
        bounce = e*e*drop_h
        if gt and "drop_bounce_m" in gt:
            err = abs(bounce-gt["drop_bounce_m"])
            out.append(_r("15_drop", o["object_id"],
                          "pass" if err <= 0.01 else "fail", round(bounce, 4),
                          round(gt["drop_bounce_m"], 4), 0.01,
                          "reconstruction_error", f"bounce from {drop_h} m drop"))
        else:
            out.append(_r("15_drop", o["object_id"], "unknown", round(bounce, 4),
                          None, cause="missing_data"))
    return out

def check_stacking(scene):
    out, by_id = [], {o["object_id"]: o for o in scene["objects"]}
    for o in scene["objects"]:
        sid = o.get("support_id")
        if not sid or sid not in by_id:
            out.append(_r("16_stacking", o["object_id"], "not_applicable",
                          sid, None)); continue
        com = (o["center_of_mass_m"] or {}).get("value") if is_pv(o.get("center_of_mass_m")) else None
        slo, shi = _aabb(by_id[sid])
        if com is None:
            out.append(_r("16_stacking", o["object_id"], "unknown", None, None,
                          cause="missing_data")); continue
        inside = slo[0] <= com[0] <= shi[0] and slo[1] <= com[1] <= shi[1]
        out.append(_r("16_stacking", o["object_id"], "pass" if inside else "fail",
                      com[:2], {"support_xy_lo": slo[:2], "support_xy_hi": shi[:2]},
                      cause="collision_contact_artifact",
                      detail="CoM projection inside support footprint"))
    return out

def check_placement(scene):
    out = []
    for o in scene["objects"]:
        gt = _gt(scene, o["object_id"])
        if not gt or "target_position_m" not in gt:
            out.append(_r("17_placement", o["object_id"], "not_applicable",
                          None, None)); continue
        err = math.dist(o["pose"]["position_m"], gt["target_position_m"])
        out.append(_r("17_placement", o["object_id"],
                      "pass" if err <= TOL["placement_m"] else "fail",
                      round(err, 5), TOL["placement_m"], TOL["placement_m"],
                      "reconstruction_error", "placement pose error (3D)"))
    return out

ALL_CHECKS = [check_schema, check_scale, check_separation, check_dimensions_pose,
              check_penetration, check_mass, check_com, check_inertia,
              check_friction_provenance, check_collision, check_settling,
              check_support, check_articulation, check_push, check_drop,
              check_stacking, check_placement]

def evaluate(scene):
    """Run all checks. Returns per-check results; no combined score."""
    results = []
    for fn in ALL_CHECKS:
        try:
            results.extend(fn(scene))
        except Exception as exc:  # evaluator must not crash on broken assets
            results.append(_r(fn.__name__, None, "fail", repr(exc), None,
                              cause="evaluator_issue",
                              detail="check raised; asset may be malformed"))
    counts = {}
    for r in results:
        counts[r["status"]] = counts.get(r["status"], 0) + 1
    return {"scene_id": scene.get("scene_id"), "source_system": scene.get("source_system"),
            "status_counts": counts, "results": results}
