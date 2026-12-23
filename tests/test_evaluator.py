import copy, pathlib, sys, unittest
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from yardstick_eval import evaluate, good_scene, broken_variants, EXPECTED, validate_scene
from yardstick_eval.schema import pv

class TestEvaluator(unittest.TestCase):
    def test_good_scene_schema_valid_and_no_failures(self):
        scene = good_scene()
        self.assertEqual(validate_scene(scene), [])
        res = evaluate(scene)
        fails = [r for r in res["results"] if r["status"] == "fail"]
        self.assertEqual(fails, [], fails)

    def test_each_broken_variant_detected(self):
        for name, scene in broken_variants().items():
            with self.subTest(variant=name):
                failed = {r["check"] for r in evaluate(scene)["results"]
                          if r["status"] == "fail"}
                for check in EXPECTED[name]:
                    self.assertIn(check, failed)

    def test_no_combined_score(self):
        res = evaluate(good_scene())
        self.assertNotIn("score", res)
        self.assertTrue(all("score" not in r for r in res["results"]))

    def test_unknown_friction_not_inferred(self):
        scene = good_scene()
        for o in scene["objects"]:
            o["friction_dynamic"] = pv(None, "unknown")
        push = [r for r in evaluate(scene)["results"] if r["check"] == "14_push"]
        self.assertTrue(push and all(r["status"] == "unknown" for r in push))

    def test_templated_friction_warns(self):
        res = evaluate(broken_variants()["templated_friction"])
        warns = [r for r in res["results"]
                 if r["check"] == "09_friction_restitution_provenance"
                 and r["status"] == "warn"]
        self.assertTrue(warns)

    def test_malformed_asset_does_not_crash(self):
        scene = good_scene()
        scene["objects"][0]["dimensions_m"] = "banana"
        res = evaluate(scene)  # must return, with failures recorded
        self.assertGreater(res["status_counts"].get("fail", 0), 0)

    def test_failure_causes_classified(self):
        for scene in broken_variants().values():
            for r in evaluate(scene)["results"]:
                if r["status"] == "fail":
                    self.assertNotEqual(r["cause"], "none", r)

    def test_all_17_checks_present(self):
        checks = {r["check"][:2] for r in evaluate(good_scene())["results"]}
        self.assertEqual(checks, {f"{i:02d}" for i in range(1, 18)})

if __name__ == "__main__":
    unittest.main()

class TestMJCFAdapter(unittest.TestCase):
    def test_floorless_object_package(self):
        import tempfile, pathlib
        from adapters import MJCFAdapter
        xml = ('<mujoco model="widget"><compiler angle="radian" '
               'inertiafromgeom="false"/><asset>'
               '<mesh name="V0" vertex="-0.05 -0.05 0 0.05 -0.05 0 '
               '0.05 0.05 0 -0.05 0.05 0.1"/></asset><worldbody>'
               '<body name="Product" pos="0 0 0.001"><freejoint/>'
               '<inertial mass="0.5" pos="0 0 0.05" '
               'diaginertia="0.001 0.001 0.001"/>'
               '<geom name="V0" type="mesh" mesh="V0" contype="0" '
               'conaffinity="0" group="1"/>'
               '<geom name="Hull0" type="mesh" mesh="V0" group="3" '
               'friction="0.4 0.0001 0.00025" margin="0.0003"/>'
               '</body></worldbody></mujoco>')
        with tempfile.TemporaryDirectory() as d:
            p = pathlib.Path(d) / "model.xml"; p.write_text(xml)
            scene = MJCFAdapter().load(p)
        o = scene["objects"][0]
        self.assertEqual(o["object_id"], "widget")
        self.assertAlmostEqual(o["dimensions_m"][2], 0.1)
        self.assertEqual(o["friction_dynamic"]["value"], 0.4)
        self.assertIsNone(o["friction_static"]["value"])
        self.assertIsNone(o["restitution"]["value"])
        self.assertEqual(scene["raw_observations"]["floor_geoms_in_worldbody"], [])
        self.assertFalse(scene["raw_observations"]["option_element_present"])
