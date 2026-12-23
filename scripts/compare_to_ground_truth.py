"""Score a converter's canonical scene against the ground-truth manifest.

Per object, per field: absolute error, relative error, reference
uncertainty interval, and whether the converter value lies inside it.
Fields whose reference is `unknown` report status `unknown` -- no
accuracy claim. NO combined score is produced, by design.

Input scene: canonical JSON (see EVALUATOR_SPEC.md) or a bare
{"objects": [...]}. Object fields may be plain numbers or
provenance-labelled {"value": ...} records. Axis convention must match
the manifest (x=width,y=depth,z=height) or per-axis errors are
meaningless; sorted-dimension error is also reported and labelled.

Usage:
  python3 scripts/compare_to_ground_truth.py --scene scene.json \
      [--manifest ground_truth/object_manifest.json] [--out results/compare.json]
"""
import argparse, json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from scripts.ground_truth_common import interval  # noqa: E402

SCALARS = ["mass_kg", "friction_static", "friction_dynamic", "restitution"]

def _val(x):
    return x.get("value") if isinstance(x, dict) else x

def _compare_scalar(ref, got):
    if ref["value"] is None or ref["provenance"] == "unknown":
        return {"status": "unknown",
                "reason": "reference unknown; accuracy undeterminable",
                "converter_value": got}
    if got is None:
        return {"status": "missing", "reference_value": ref["value"],
                "reference_interval": interval(ref["value"], ref["uncertainty"]),
                "converter_value": None}
    iv = interval(ref["value"], ref["uncertainty"])
    return {"status": "scored", "reference_value": ref["value"],
            "reference_uncertainty": ref["uncertainty"],
            "reference_interval": iv, "converter_value": got,
            "absolute_error": abs(got - ref["value"]),
            "relative_error": (abs(got - ref["value"]) / abs(ref["value"])
                               if ref["value"] else None),
            "within_reference_interval": (iv[0] <= got <= iv[1]) if iv else None}

def compare(manifest, scene):
    ref_by_id = {o["object_id"]: o for o in manifest["objects"]}
    out = {"manifest_id": manifest.get("manifest_id"),
           "combined_score": None,
           "note": "per-field only; no combined score by design",
           "objects": {}}
    for obj in scene.get("objects", []):
        oid = obj.get("object_id")
        if oid not in ref_by_id:
            out["objects"][oid] = {"status": "no_reference",
                "reason": "object_id not in manifest; identity must be "
                          "verified exactly or treated as a new object"}
            continue
        ref, entry = ref_by_id[oid], {}
        dims_got = obj.get("dimensions_m")
        dims_ref = ref["dimensions_m"]
        if dims_ref["value"] is None:
            entry["dimensions_m"] = {"status": "unknown"}
        elif not dims_got:
            entry["dimensions_m"] = {"status": "missing"}
        else:
            unc = dims_ref["uncertainty"]
            uncs = unc if isinstance(unc, list) else [unc] * 3
            entry["dimensions_m"] = {
                "status": "scored",
                "per_axis": [_compare_scalar(
                    {"value": v, "provenance": dims_ref["provenance"],
                     "uncertainty": u}, g)
                    for v, u, g in zip(dims_ref["value"], uncs, dims_got)],
                "sorted_dimension_absolute_error_m": [
                    abs(g - v) for g, v in zip(sorted(dims_got),
                                               sorted(dims_ref["value"]))],
                "axis_note": "per_axis valid only if converter axes match "
                             "manifest x=width,y=depth,z=height; sorted "
                             "error is axis-free but loses orientation",
            }
        for f in SCALARS:
            entry[f] = _compare_scalar(ref[f], _val(obj.get(f)))
        com_ref, com_got = ref["center_of_mass_m"], _val(obj.get("center_of_mass_m"))
        if com_ref["value"] is None or com_ref["provenance"] == "unknown":
            entry["center_of_mass_m"] = {"status": "unknown",
                "reason": "reference unknown", "converter_value": com_got}
        elif not com_got:
            entry["center_of_mass_m"] = {"status": "missing"}
        else:
            entry["center_of_mass_m"] = {"status": "scored",
                "per_axis_absolute_error_m": [abs(g - v) for g, v in
                                              zip(com_got, com_ref["value"])]}
        out["objects"][oid] = entry
    out["reference_objects_not_in_scene"] = sorted(
        set(ref_by_id) - set(out["objects"]))
    return out

def main():
    root = pathlib.Path(__file__).resolve().parent.parent
    ap = argparse.ArgumentParser()
    ap.add_argument("--scene", required=True)
    ap.add_argument("--manifest",
                    default=str(root / "ground_truth/object_manifest.json"))
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    result = compare(json.loads(pathlib.Path(a.manifest).read_text()),
                     json.loads(pathlib.Path(a.scene).read_text()))
    text = json.dumps(result, indent=2)
    if a.out:
        pathlib.Path(a.out).write_text(text + "\n")
        print(f"wrote {a.out}")
    print(text)

if __name__ == "__main__":
    main()
