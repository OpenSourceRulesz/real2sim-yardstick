"""Import Dallas's completed measurement_sheet.csv into a manifest copy.

Blank measured_value rows are skipped (field stays as-is, usually
`unknown`). Filled rows become provenance=`measured` with the stated
uncertainty/method/surface/date. Nothing is inferred: a friction row
must contain mu itself (protocol: mu_s = tan(slip angle)); this script
does not derive friction from video or trajectory data.

Usage:
  python3 scripts/ground_truth_import.py \
      [--sheet ground_truth/measurement_sheet.csv] \
      [--manifest ground_truth/object_manifest.json] \
      [--out ground_truth/object_manifest_measured.json]
"""
import argparse, csv, json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from scripts.ground_truth_common import interval  # noqa: E402

VECTOR = {"dimension": ("dimensions_m", 0), "center_of_mass": ("center_of_mass_m", 0)}
AXES = {"x": 0, "y": 1, "z": 2}

def apply_sheet(manifest, rows):
    """Return (new_manifest, applied_count). Pure; input not mutated."""
    man = json.loads(json.dumps(manifest))
    by_id = {o["object_id"]: o for o in man["objects"]}
    applied = 0
    for r in rows:
        raw = (r.get("measured_value") or "").strip()
        if not raw:
            continue
        oid, field = r["object_id"].strip(), r["field"].strip()
        if oid not in by_id:
            raise ValueError(
                f"unknown object_id {oid!r}: a non-matching physical "
                "object needs a new manifest entry, not reference values")
        value = float(raw)
        unc_raw = (r.get("uncertainty_plus_minus") or "").strip()
        unc = float(unc_raw) if unc_raw else None
        if unc is not None and unc < 0:
            raise ValueError(f"{oid}/{field}: negative uncertainty")
        src = "; ".join(x for x in [
            f"method={r.get('method','').strip()}",
            f"repeats={r.get('repeats','').strip()}",
            f"surface/setup={r.get('surface_or_setup','').strip()}",
            f"date={r.get('date','').strip()}",
            (r.get("notes") or "").strip()] if x.split("=", 1)[-1])
        obj = by_id[oid]
        # vector component fields: dimension_x_m / center_of_mass_z_m ...
        matched = False
        for prefix, (key, _) in VECTOR.items():
            if field.startswith(prefix + "_"):
                axis = AXES[field[len(prefix) + 1]]
                cur = obj[key]
                vals = list(cur["value"]) if cur["value"] else [None] * 3
                uncs = (list(cur["uncertainty"])
                        if isinstance(cur["uncertainty"], list)
                        else [cur["uncertainty"]] * 3)
                vals[axis], uncs[axis] = value, unc
                obj[key] = {"value": vals, "provenance": "measured",
                            "uncertainty": uncs,
                            "source": "Dallas physical measurement",
                            "method": src,
                            "interval": [interval(v, u)
                                         for v, u in zip(vals, uncs)]}
                matched = True
        if not matched:
            if field not in obj:
                raise ValueError(f"{oid}: unknown field {field!r}")
            obj[field] = {"value": value, "provenance": "measured",
                          "uncertainty": unc,
                          "source": "Dallas physical measurement",
                          "method": src, "interval": interval(value, unc)}
        applied += 1
    return man, applied

def main():
    root = pathlib.Path(__file__).resolve().parent.parent
    ap = argparse.ArgumentParser()
    ap.add_argument("--sheet", default=str(root / "ground_truth/measurement_sheet.csv"))
    ap.add_argument("--manifest", default=str(root / "ground_truth/object_manifest.json"))
    ap.add_argument("--out", default=str(root / "ground_truth/object_manifest_measured.json"))
    a = ap.parse_args()
    manifest = json.loads(pathlib.Path(a.manifest).read_text())
    with open(a.sheet, newline="") as f:
        rows = list(csv.DictReader(f))
    man, applied = apply_sheet(manifest, rows)
    pathlib.Path(a.out).write_text(json.dumps(man, indent=2) + "\n")
    print(f"applied {applied} measured rows -> {a.out} "
          f"({len(rows)-applied} blank rows left unknown/as-is)")

if __name__ == "__main__":
    main()
