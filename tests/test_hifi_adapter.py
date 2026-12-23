import json
import pathlib
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from adapters.hifi_objects import HiFiObjectsAdapter
from yardstick_eval import evaluate, validate_scene

FIXTURE = {
    "schema_version": "1.0",
    "scene_id": "real_scene_999",
    "up_axis": "Z",
    "meters_per_unit": 1.0,
    "pose_convention": "4x4_row_major_local_to_world",
    "levels": [{"id": "level_0", "floor_elevation_m": -1.0,
                "ceiling_elevation_m": 2.0, "object_count": 2,
                "structure_count": 1}],
    "objects": [
        {"id": "obj_1", "level_id": "level_0", "category": "kettle",
         "name": "kettle 1", "prim_path": "/a/mesh_1",
         "motion_type": "non_articulated", "has_collision": True,
         "has_rigid_body": True,
         "pose": [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]],
         "translation": [9.0, 9.0, 9.0],
         "rotation_quat_wxyz": [1.0, 0.0, 0.0, 0.0],
         "scale": [1.0, 1.0, 1.0],
         "bbox_min": [-0.1, -0.1, -1.0], "bbox_max": [0.1, 0.1, -0.8],
         "bbox_center": [0.0, 0.0, -0.9], "bbox_size": [0.2, 0.2, 0.2]},
        {"id": "obj_2", "level_id": "level_0", "category": "shelf",
         "name": "shelf 1", "prim_path": "/a/mesh_2",
         "motion_type": "non_articulated", "has_collision": True,
         "has_rigid_body": False,
         "pose": [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]],
         "translation": [0.0, 0.0, 0.0],
         "rotation_quat_wxyz": [1.0, 0.0, 0.0, 0.0],
         "scale": [0.999999, 0.999999, 1.0],
         "bbox_min": [0.5, -0.1, 0.0], "bbox_max": [0.7, 0.1, 0.02],
         "bbox_center": [0.6, 0.0, 0.01], "bbox_size": [0.2, 0.2, 0.02]},
    ],
    "structures": [
        {"id": "struct_1", "level_id": "level_0", "category": "wall",
         "name": "wall 1", "prim_path": "/a/mesh_3",
         "motion_type": "non_articulated", "has_collision": True,
         "has_rigid_body": False,
         "pose": [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]],
         "translation": [0.0, 0.0, 0.0],
         "rotation_quat_wxyz": [1.0, 0.0, 0.0, 0.0],
         "scale": [1.0, 1.0, 1.0],
         "bbox_min": [-1.0, -1.0, -1.0], "bbox_max": [1.0, -0.9, 2.0],
         "bbox_center": [0.0, -0.95, 0.5], "bbox_size": [2.0, 0.1, 3.0]},
    ],
}


def write_fixture(directory):
    p = pathlib.Path(directory) / "objects.json"
    p.write_text(json.dumps(FIXTURE))
    return p


class TestHiFiObjectsAdapter(unittest.TestCase):
    def test_objects_json_only_no_usd_no_repair(self):
        with tempfile.TemporaryDirectory() as d:
            scene = HiFiObjectsAdapter().load(write_fixture(d))
        self.assertEqual(validate_scene(scene), [])
        self.assertEqual(len(scene["objects"]), 2)  # structures excluded
        self.assertEqual(scene["raw_observations"]["structure_record_count"], 1)
        self.assertEqual(scene["floor_z_m"], -1.0)  # stated, not adjusted
        self.assertIsNone(scene["expected_object_ids"])
        self.assertIsNone(scene["ground_truth"])
        self.assertIn("missing_file", scene["raw_observations"]["usd_status"])
        kettle = scene["objects"][0]
        # Pose is bbox centre, not the prim translation [9, 9, 9].
        self.assertEqual(kettle["pose"]["position_m"], [0.0, 0.0, -0.9])
        self.assertEqual(kettle["raw"]["translation_m"], [9.0, 9.0, 9.0])
        # Nothing unstated is invented.
        for field in ("mass_kg", "friction_static", "friction_dynamic",
                      "restitution"):
            self.assertIsNone(kettle[field]["value"], field)
            self.assertEqual(kettle[field]["provenance"], "unknown", field)
        self.assertIsNone(kettle["support_id"])
        self.assertEqual(kettle["collision"]["type"], "unknown")

    def test_evaluator_runs_and_separation_is_unknown_not_manufactured(self):
        with tempfile.TemporaryDirectory() as d:
            scene = HiFiObjectsAdapter().load(write_fixture(d))
        res = evaluate(scene)
        separation = [r for r in res["results"]
                      if r["check"] == "03_separation"]
        self.assertTrue(separation)
        self.assertTrue(all(r["status"] == "unknown" for r in separation))
        self.assertNotIn("score", res)

    def test_rigid_groups_require_usd_metadata(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError):
                HiFiObjectsAdapter().load_rigid_groups(write_fixture(d))


if __name__ == "__main__":
    unittest.main()
