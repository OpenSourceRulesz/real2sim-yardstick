"""Synthetic ground-truth scene + deliberately broken variants.

Good scene: box, sphere, cylinder resting on floor, box stacked on box,
articulated hinge door. Exact dimensions/mass/CoM/inertia by formula;
friction/restitution labelled measured (synthetic reference values).
Each broken variant injects exactly one known defect; EXPECTED maps
variant -> check name(s) that must report fail.
"""
from __future__ import annotations
import copy, math
from .schema import pv, canonical_hash

G = 9.81

def _inertia(shape, m, d):
    if shape == "box":
        x, y, z = d
        return [m/12*(y*y+z*z), m/12*(x*x+z*z), m/12*(x*x+y*y)]
    if shape == "sphere":
        r = d[0]/2; return [0.4*m*r*r]*3
    if shape == "cylinder":  # axis z
        r, h = d[0]/2, d[2]
        return [m*(3*r*r+h*h)/12, m*(3*r*r+h*h)/12, 0.5*m*r*r]
    raise ValueError(shape)

def _obj(oid, shape, dims, pos, mass, support_id=None, articulation=None):
    return {
        "object_id": oid, "part_ids": [oid+"_part0"], "shape": shape,
        "dimensions_m": dims,
        "pose": {"position_m": pos, "quaternion_wxyz": [1, 0, 0, 0]},
        "scale": pv(1.0, "measured"),
        "mass_kg": pv(mass, "measured", uncertainty=0.001, source="synthetic reference"),
        "center_of_mass_m": pv(list(pos), "computed", source="uniform density formula"),
        "inertia_kg_m2": pv(_inertia(shape, mass, dims), "computed",
                            source="solid-body formula"),
        "friction_static": pv(0.6, "measured", source="synthetic reference"),
        "friction_dynamic": pv(0.5, "measured", source="synthetic reference"),
        "restitution": pv(0.2, "measured", source="synthetic reference"),
        "material": pv("synthetic", "authored"),
        "collision": {"type": shape, "dimensions_m": list(dims)},
        "articulation": articulation or {"type": "rigid"},
        "support_id": support_id,
    }

def good_scene():
    objs = [
        _obj("box_a", "box", [0.40, 0.30, 0.20], [0.0, 0.0, 0.10], 2.0),
        _obj("box_b", "box", [0.20, 0.20, 0.10], [0.0, 0.0, 0.25], 0.5,
             support_id="box_a"),
        _obj("sphere_a", "sphere", [0.20, 0.20, 0.20], [0.8, 0.0, 0.10], 1.0),
        _obj("cylinder_a", "cylinder", [0.15, 0.15, 0.30], [1.4, 0.0, 0.15], 1.5),
        _obj("door_a", "box", [0.05, 0.80, 1.20], [2.2, 0.0, 0.60], 8.0,
             articulation={"type": "hinge", "axis": [0, 0, 1],
                           "limits": [0.0, 1.9], "initial": 0.0}),
    ]
    gt = {}
    for o in objs:
        gt[o["object_id"]] = {
            "dimensions_m": o["dimensions_m"], "position_m": o["pose"]["position_m"],
            "target_position_m": o["pose"]["position_m"], "scale": 1.0,
            "mass_kg": o["mass_kg"]["value"],
            "center_of_mass_m": o["center_of_mass_m"]["value"],
            "inertia_kg_m2": o["inertia_kg_m2"]["value"],
            "push_slide_m": 1.0/(2*0.5*G), "drop_bounce_m": 0.04*0.30,
        }
    scene = {"scene_id": "synthetic_good", "source_system": "synthetic",
             "system_version": "stage1", "input_hash": "synthetic",
             "output_hash": "", "units": "m", "gravity_m_s2": G,
             "floor_z_m": 0.0, "objects": objs,
             "expected_object_ids": [o["object_id"] for o in objs],
             "ground_truth": gt}
    scene["output_hash"] = canonical_hash(objs)
    return scene

def _mut(scene, oid, fn):
    s = copy.deepcopy(scene); s["scene_id"] += "_broken"
    for o in s["objects"]:
        if o["object_id"] == oid:
            fn(o)
    s["output_hash"] = canonical_hash(s["objects"])
    return s

def broken_variants():
    base = good_scene()
    v = {}
    v["wrong_scale"] = _mut(base, "box_a", lambda o: (
        o.update(dimensions_m=[d*10 for d in o["dimensions_m"]]),
        o["scale"].update(value=10.0)))
    v["wrong_mass"] = _mut(base, "box_a", lambda o: o["mass_kg"].update(value=20.0))
    v["missing_inertia"] = _mut(base, "sphere_a",
        lambda o: o.update(inertia_kg_m2=pv(None, "unknown")))
    v["zero_inertia"] = _mut(base, "sphere_a",
        lambda o: o.update(inertia_kg_m2=pv([0, 0, 0], "templated")))
    v["invalid_com"] = _mut(base, "cylinder_a",
        lambda o: o["center_of_mass_m"].update(value=[1.4, 0.0, 5.0]))
    v["penetration_floor"] = _mut(base, "sphere_a",
        lambda o: o["pose"].update(position_m=[0.8, 0.0, 0.02]))
    v["floating"] = _mut(base, "cylinder_a",
        lambda o: o["pose"].update(position_m=[1.4, 0.0, 0.65]))
    v["bad_joint"] = _mut(base, "door_a", lambda o: o.update(articulation={
        "type": "hinge", "axis": [0, 0, 0], "limits": [1.9, 0.0], "initial": 3.0}))
    v["wrong_collision"] = _mut(base, "box_a", lambda o: o.update(collision={
        "type": "box", "dimensions_m": [d/2 for d in o["dimensions_m"]]}))
    v["missing_collision"] = _mut(base, "box_b",
        lambda o: o.update(collision={"type": "none"}))
    v["merged_object"] = copy.deepcopy(base)
    v["merged_object"]["objects"] = [o for o in base["objects"]
                                     if o["object_id"] != "sphere_a"]
    v["merged_object"]["scene_id"] += "_broken"
    v["templated_friction"] = _mut(base, "box_a", lambda o: (
        o["friction_static"].update(provenance="templated"),
        o["friction_dynamic"].update(value=0.05, provenance="templated")))
    v["invalid_restitution"] = _mut(base, "sphere_a",
        lambda o: o["restitution"].update(value=1.5))
    v["bad_schema"] = _mut(base, "box_a", lambda o: o.pop("mass_kg"))
    v["unstable_stack"] = _mut(base, "box_b", lambda o: (
        o["pose"].update(position_m=[0.35, 0.0, 0.25]),
        o["center_of_mass_m"].update(value=[0.35, 0.0, 0.25])))
    return v

# variant -> checks that MUST fail (templated_friction: warn + push fail)
EXPECTED = {
    "wrong_scale": ["02_metric_scale", "04_dimensions_pose"],
    "wrong_mass": ["06_mass"],
    "missing_inertia": ["08_inertia"],
    "zero_inertia": ["08_inertia"],
    "invalid_com": ["07_center_of_mass"],
    "penetration_floor": ["05_initial_penetration"],
    "floating": ["11_gravity_settling", "12_contact_support"],
    "bad_joint": ["13_articulation"],
    "wrong_collision": ["10_collision_representation"],
    "missing_collision": ["10_collision_representation"],
    "merged_object": ["03_separation"],
    "templated_friction": ["14_push"],
    "invalid_restitution": ["09_friction_restitution_provenance"],
    "bad_schema": ["01_schema"],
    "unstable_stack": ["16_stacking"],
}
