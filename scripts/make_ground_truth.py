"""Stage 4: build YCB online ground-truth reference set.

Values pinned to Calli et al., IEEE RAM 2015, Table 1 (published major
dimensions + mass). Friction/restitution/CoM/inertia are NOT published
there and stay unknown -- never inferred. Layout poses are authored
reference-scene poses, not measurements.
Run: python3 scripts/make_ground_truth.py
"""
import hashlib, json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from yardstick_eval.schema import pv, canonical_hash, validate_scene

SRC = ("Calli et al. 2015, 'Benchmarking in Manipulation Research: Using "
       "the Yale-CMU-Berkeley Object and Model Set', IEEE RAM, Table 1. "
       "https://www.eng.yale.edu/grablab/pubs/Calli_RAM2015.pdf")
# object_id, name, ycb_id_ram2015, mass_g, published_dims_mm (as printed),
# canonical dims_m [x=width, y=depth, z=height] (authored axis convention),
# shape, layout x_m
OBJECTS = [
    ("ycb_003_cracker_box", "Cracker box", 3, 411, [60, 158, 210],
     [0.158, 0.060, 0.210], "box", -0.45),
    ("ycb_004_sugar_box", "Sugar box", 4, 514, [38, 89, 175],
     [0.089, 0.038, 0.175], "box", -0.22),
    ("ycb_005_tomato_soup_can", "Tomato soup can", 5, 349, [66, 101],
     [0.066, 0.066, 0.101], "cylinder", 0.0),
    ("ycb_006_mustard_bottle", "Mustard bottle", 6, 603, [58, 95, 190],
     [0.095, 0.058, 0.190], "box", 0.22),
    ("ycb_008_pudding_box", "Pudding box", 8, 187, [35, 110, 89],
     [0.110, 0.035, 0.089], "box", 0.45),
]

def build():
    objs, gt, records = [], {}, []
    for oid, name, yid, mass_g, pub_mm, dims, shape, x in OBJECTS:
        pos = [x, 0.0, dims[2] / 2]  # resting on floor z=0, authored layout
        objs.append({
            "object_id": oid, "part_ids": [oid + "_body"], "shape": shape,
            "dimensions_m": dims,
            "pose": {"position_m": pos, "quaternion_wxyz": [1, 0, 0, 0]},
            "scale": pv(1.0, "measured", source="reference definition (metres)"),
            "mass_kg": pv(mass_g / 1000, "measured", uncertainty=0.0005,
                          source=SRC + " Rounding-only uncertainty; "
                          "instance spread and instrument not stated."),
            "center_of_mass_m": pv(None, "unknown",
                                   source="not published in source table"),
            "inertia_kg_m2": pv(None, "unknown",
                                source="not published in source table"),
            "friction_static": pv(None, "unknown",
                                  source="YCB publishes no friction; not inferred"),
            "friction_dynamic": pv(None, "unknown",
                                   source="YCB publishes no friction; not inferred"),
            "restitution": pv(None, "unknown", source="not published"),
            "material": pv(None, "unknown", source="not in source table"),
            "collision": {"type": shape, "dimensions_m": list(dims)},
            "articulation": {"type": "rigid"}, "support_id": None,
            "reference": {"name": name, "ycb_id_ram2015": yid,
                          "published_dims_mm_as_printed": pub_mm,
                          "axis_convention": "x=width,y=depth,z=height (authored mapping; published order preserved above)",
                          "dims_uncertainty_m": 0.0005,
                          "pose_provenance": "authored layout, not measured"},
        })
        # evaluator ground_truth: only fields with a real reference.
        # CoM/inertia omitted -> checks report unknown (patched Stage 4).
        gt[oid] = {"dimensions_m": dims, "position_m": pos,
                   "target_position_m": pos, "scale": 1.0,
                   "mass_kg": mass_g / 1000}
        records.append({"object_id": oid, "name": name, "mass_kg": mass_g / 1000,
                        "dimensions_m": dims, "published_dims_mm": pub_mm})
    scene = {"scene_id": "ycb_reference_v1", "source_system": "ground_truth_reference",
             "system_version": "stage4-2026-12-22", "input_hash": "ycb-ram2015-table1",
             "output_hash": "", "units": "m", "gravity_m_s2": 9.81,
             "floor_z_m": 0.0, "objects": objs,
             "expected_object_ids": [o["object_id"] for o in objs],
             "ground_truth": gt}
    scene["output_hash"] = canonical_hash(objs)
    errs = validate_scene(scene)
    assert not errs, errs
    return scene, records

if __name__ == "__main__":
    scene, records = build()
    out = pathlib.Path(__file__).resolve().parent.parent / "results" / "ground_truth"
    out.mkdir(parents=True, exist_ok=True)
    (out / "ycb_reference_scene.json").write_text(json.dumps(scene, indent=2))
    (out / "reference_set.json").write_text(json.dumps(
        {"source": SRC, "objects": records,
         "friction": "unknown for all (not published, not inferred)",
         "scene_hash": scene["output_hash"]}, indent=2))
    print(f"wrote {out}/ycb_reference_scene.json + reference_set.json "
          f"({len(records)} objects, hash {scene['output_hash'][:12]})")
