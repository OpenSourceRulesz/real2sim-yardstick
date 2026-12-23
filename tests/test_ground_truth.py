import copy, json, pathlib, sys, unittest
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from yardstick_eval import evaluate, validate_scene
from scripts.make_ground_truth import build

class TestGroundTruth(unittest.TestCase):
    def setUp(self):
        self.scene, self.records = build()

    def test_schema_valid_five_objects(self):
        self.assertEqual(validate_scene(self.scene), [])
        self.assertEqual(len(self.scene["objects"]), 5)

    def test_friction_restitution_com_inertia_unknown(self):
        for o in self.scene["objects"]:
            for k in ("friction_static", "friction_dynamic", "restitution",
                      "center_of_mass_m", "inertia_kg_m2"):
                self.assertIsNone(o[k]["value"], (o["object_id"], k))
                self.assertEqual(o[k]["provenance"], "unknown")

    def test_reference_scores_against_itself_no_crash(self):
        # CoM/inertia checks fail/unknown honestly (missing data), never crash
        res = evaluate(self.scene)
        checks = {r["check"][:2] for r in res["results"]}
        self.assertEqual(checks, {f"{i:02d}" for i in range(1, 18)})
        for r in res["results"]:
            if r["check"].startswith(("02", "04", "06")):
                self.assertEqual(r["status"], "pass", r)

    def test_wrong_mass_and_dims_detected_vs_reference(self):
        s = copy.deepcopy(self.scene)
        s["objects"][0]["mass_kg"]["value"] *= 2
        s["objects"][1]["dimensions_m"] = [d * 1.5 for d in s["objects"][1]["dimensions_m"]]
        fails = {(r["check"], r["object_id"]) for r in evaluate(s)["results"]
                 if r["status"] == "fail"}
        self.assertIn(("06_mass", "ycb_003_cracker_box"), fails)
        self.assertIn(("04_dimensions_pose", "ycb_004_sugar_box"), fails)

    def test_saved_json_matches_build(self):
        p = (pathlib.Path(__file__).resolve().parent.parent /
             "results/ground_truth/ycb_reference_scene.json")
        if p.exists():
            saved = json.loads(p.read_text())
            self.assertEqual(saved["output_hash"], self.scene["output_hash"])

if __name__ == "__main__":
    unittest.main()
