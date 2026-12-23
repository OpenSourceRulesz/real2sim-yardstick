import copy, csv, io, json, pathlib, sys, unittest
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from scripts.ground_truth_common import build_manifest, measurement_sheet_csv
from scripts.ground_truth_import import apply_sheet
from scripts.compare_to_ground_truth import compare

ROOT = pathlib.Path(__file__).resolve().parent.parent

class TestGroundTruthExecution(unittest.TestCase):
    def test_manifest_unknowns_stay_unknown(self):
        man = build_manifest()
        self.assertEqual(len(man["objects"]), 5)
        for o in man["objects"]:
            for k in ("center_of_mass_m", "inertia_kg_m2", "friction_static",
                      "friction_dynamic", "restitution"):
                self.assertIsNone(o[k]["value"], (o["object_id"], k))
                self.assertEqual(o[k]["provenance"], "unknown")
            self.assertEqual(o["mass_kg"]["provenance"], "measured")

    def test_sheet_empty_and_complete(self):
        rows = list(csv.DictReader(io.StringIO(measurement_sheet_csv())))
        self.assertEqual(len(rows), 50)
        self.assertTrue(all(not r["measured_value"] for r in rows))

    def test_saved_files_match_generator(self):
        saved = json.loads((ROOT / "ground_truth/object_manifest.json").read_text())
        self.assertEqual(saved, build_manifest())
        self.assertEqual((ROOT / "ground_truth/measurement_sheet.csv").read_text(),
                         measurement_sheet_csv())

    def test_import_blank_is_noop_and_filled_applies(self):
        man = build_manifest()
        rows = list(csv.DictReader(io.StringIO(measurement_sheet_csv())))
        out, n = apply_sheet(man, rows)
        self.assertEqual(n, 0)
        rows[3]["measured_value"] = "0.420"          # cracker mass
        rows[3]["uncertainty_plus_minus"] = "0.002"
        rows[7]["measured_value"] = "0.45"           # cracker mu_s
        rows[7]["uncertainty_plus_minus"] = "0.03"
        out, n = apply_sheet(man, rows)
        self.assertEqual(n, 2)
        o = out["objects"][0]
        self.assertEqual(o["mass_kg"]["value"], 0.420)
        self.assertEqual(o["mass_kg"]["interval"], [0.418, 0.422])
        self.assertEqual(o["friction_static"]["provenance"], "measured")
        self.assertIsNone(man["objects"][0]["friction_static"]["value"])

    def test_import_rejects_substituted_object(self):
        rows = [{"object_id": "some_other_box", "field": "mass_kg",
                 "measured_value": "0.4", "uncertainty_plus_minus": "",
                 "method": "", "repeats": "", "surface_or_setup": "",
                 "date": "", "notes": ""}]
        with self.assertRaises(ValueError):
            apply_sheet(build_manifest(), rows)

    def test_compare_errors_intervals_no_combined_score(self):
        man = build_manifest()
        scene = {"objects": [{
            "object_id": "ycb_003_cracker_box",
            "dimensions_m": [0.160, 0.060, 0.210],
            "mass_kg": {"value": 0.500, "provenance": "estimated"},
            "friction_static": {"value": 0.9, "provenance": "estimated"},
            "center_of_mass_m": {"value": [0, 0, 0.1],
                                 "provenance": "computed"}}]}
        res = compare(man, scene)
        self.assertIsNone(res["combined_score"])
        e = res["objects"]["ycb_003_cracker_box"]
        self.assertAlmostEqual(e["mass_kg"]["absolute_error"], 0.089)
        self.assertFalse(e["mass_kg"]["within_reference_interval"])
        self.assertAlmostEqual(
            e["dimensions_m"]["per_axis"][0]["absolute_error"], 0.002)
        # unknown reference -> unknown, never scored
        self.assertEqual(e["friction_static"]["status"], "unknown")
        self.assertEqual(e["center_of_mass_m"]["status"], "unknown")
        self.assertEqual(len(res["reference_objects_not_in_scene"]), 4)

class TestCatalogSampleResults(unittest.TestCase):
    def test_sample_artifacts(self):
        d = ROOT / "results/r2s2r_catalog_sample"
        if not (d / "summary.json").exists():
            self.skipTest("catalog sample not generated")
        s = json.loads((d / "summary.json").read_text())
        sample = json.loads((d / "sample.json").read_text())
        self.assertEqual(s["catalog_rows"], 1218)
        self.assertEqual(len(sample), 50)
        self.assertTrue(all(not x["mjcf_static_friction_survives"]
                            and not x["mjcf_restitution_survives"]
                            for x in sample))
        repro = json.loads((d / "exporter_repro.json").read_text())
        for oid in ("obj_000010", "obj_000022"):
            self.assertFalse(
                repro["after_mjcf"][oid]["mjcf_mentions_restitution"])
            self.assertIsNotNone(
                repro["before_source"][oid]["usd_material_api"]
                ["static_friction"])

if __name__ == "__main__":
    unittest.main()
