"""Shared ground-truth manifest construction (Part A, 2026-12-22).

Five exactly-identifiable YCB objects pinned to Calli et al. IEEE RAM
2015 Table 1 (see GROUND_TRUTH.md). Published mass/dimensions are
`measured` (by the source; instrument/uncertainty unstated there, so
recorded uncertainty is rounding only). Friction, restitution, CoM and
inertia are NOT published and stay `unknown` -- never invented.
A physical copy that is not exactly this product must be given a new
object_id; reference values must never be carried over to a lookalike.
"""
import csv, io, json, math, pathlib

SRC = ("Calli et al. 2015, 'Benchmarking in Manipulation Research: Using "
       "the Yale-CMU-Berkeley Object and Model Set', IEEE RAM, Table 1. "
       "https://www.eng.yale.edu/grablab/pubs/Calli_RAM2015.pdf")
# object_id, name, ycb_id, mass_kg, canonical dims_m [x=width,y=depth,z=height],
# published dims mm as printed, shape, identity check
OBJECTS = [
    ("ycb_003_cracker_box", "Cracker box", 3, 0.411, [0.158, 0.060, 0.210],
     [60, 158, 210], "box"),
    ("ycb_004_sugar_box", "Sugar box", 4, 0.514, [0.089, 0.038, 0.175],
     [38, 89, 175], "box"),
    ("ycb_005_tomato_soup_can", "Tomato soup can", 5, 0.349,
     [0.066, 0.066, 0.101], [66, 101], "cylinder"),
    ("ycb_006_mustard_bottle", "Mustard bottle", 6, 0.603,
     [0.095, 0.058, 0.190], [58, 95, 190], "box"),
    ("ycb_008_pudding_box", "Pudding box", 8, 0.187, [0.110, 0.035, 0.089],
     [35, 110, 89], "box"),
]
FIELDS = [  # (field, unit, kind) kind: scalar|vector3 component handled in sheet
    ("dimension_x_m", "m"), ("dimension_y_m", "m"), ("dimension_z_m", "m"),
    ("mass_kg", "kg"),
    ("center_of_mass_x_m", "m"), ("center_of_mass_y_m", "m"),
    ("center_of_mass_z_m", "m"),
    ("friction_static", "1"), ("friction_dynamic", "1"),
    ("restitution", "1"),
]

def _pv(value, provenance, uncertainty=None, source=None, method=None):
    return {"value": value, "provenance": provenance,
            "uncertainty": uncertainty, "source": source, "method": method}

def build_manifest():
    objs = []
    for oid, name, yid, mass, dims, pub, shape in OBJECTS:
        objs.append({
            "object_id": oid,
            "identity": {
                "name": name, "ycb_id_ram2015": yid, "shape": shape,
                "reference_asset": "YCB object set, RAM 2015 Table 1 entry "
                                   f"{yid} ({name})",
                "identity_rule": "Physical copy must be exactly this YCB "
                    "product (same product, unopened/full state as "
                    "referenced). A visually similar object is a NEW "
                    "object: assign a new object_id and measure it; do "
                    "not retain these reference values.",
                "identity_verified_by_dallas": None,
            },
            "dimensions_m": _pv(
                dims, "measured", uncertainty=[0.0005] * 3, source=SRC,
                method="published major dimensions; axis mapping "
                       "x=width,y=depth,z=height is authored, published "
                       f"order preserved: {pub} mm as printed. "
                       "Uncertainty is rounding only; instrument and "
                       "instance spread not stated in source."),
            "mass_kg": _pv(
                mass, "measured", uncertainty=0.0005, source=SRC,
                method="published mass; uncertainty is rounding only; "
                       "instrument and instance spread not stated."),
            "center_of_mass_m": _pv(None, "unknown",
                source="not published in source table; not computed "
                       "(hollow/filled package, uniform-density would "
                       "be a modelling assumption, not ground truth)"),
            "inertia_kg_m2": _pv(None, "unknown",
                source="not published; not computed (see CoM note)"),
            "friction_static": _pv(None, "unknown",
                source="YCB publishes no friction; surface-pair specific; "
                       "never inferred from video"),
            "friction_dynamic": _pv(None, "unknown",
                source="YCB publishes no friction; surface-pair specific; "
                       "never inferred from video"),
            "restitution": _pv(None, "unknown",
                source="not published; surface-pair/impact specific"),
            "material": _pv(None, "unknown", source="not in source table"),
        })
    return {
        "manifest_id": "ground_truth_corner_v1",
        "created": "2026-12-22",
        "source": SRC,
        "axis_convention": "x=width, y=depth, z=height (authored mapping; "
                           "published order preserved per object)",
        "provenance_labels": ["measured", "computed", "estimated",
                              "templated", "authored", "unknown"],
        "objects": objs,
        "fields_requiring_dallas_physical_measurement": [
            "identity verification of each physical copy (exact YCB "
            "product or new object_id)",
            "dimensions x/y/z of his copies (tape/caliper, mm)",
            "mass of his copies (kitchen scale, g, x3 repeats)",
            "center of mass per axis (balance-edge, optional but "
            "required before any CoM accuracy claim)",
            "static friction on the named desk surface (incline slip "
            "angle, x5) -- only if a friction claim is wanted",
            "dynamic friction (known-force push / drag with force "
            "gauge) -- a push video without known force does not "
            "measure it; otherwise stays unknown",
            "restitution (controlled drop, bounce height ratio) -- "
            "only if wanted; otherwise stays unknown",
            "inertia: not directly measurable with household tools; "
            "stays unknown unless computed from measured CoM/geometry "
            "with the assumption labelled `computed`",
        ],
    }

def measurement_sheet_csv():
    """Empty sheet for Dallas: one row per object per field."""
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["object_id", "field", "unit", "published_reference_value",
                "measured_value", "uncertainty_plus_minus", "method",
                "repeats", "surface_or_setup", "date", "notes"])
    man = build_manifest()
    for o in man["objects"]:
        ref = {
            "dimension_x_m": o["dimensions_m"]["value"][0],
            "dimension_y_m": o["dimensions_m"]["value"][1],
            "dimension_z_m": o["dimensions_m"]["value"][2],
            "mass_kg": o["mass_kg"]["value"],
        }
        hints = {
            "dimension_x_m": "tape/caliper", "dimension_y_m": "tape/caliper",
            "dimension_z_m": "tape/caliper", "mass_kg": "kitchen scale x3",
            "center_of_mass_x_m": "balance-edge", "center_of_mass_y_m":
            "balance-edge", "center_of_mass_z_m": "balance-edge",
            "friction_static": "incline slip angle: mu_s=tan(theta), x5",
            "friction_dynamic": "known-force drag only; else leave blank",
            "restitution": "controlled drop: e=sqrt(h_bounce/h_drop)",
        }
        for field, unit in FIELDS:
            w.writerow([o["object_id"], field, unit,
                        ref.get(field, ""), "", "", hints[field],
                        "", "", "", ""])
    return buf.getvalue()

def interval(value, uncertainty):
    """(low, high) or None if value/uncertainty unavailable."""
    if value is None or uncertainty is None:
        return None
    return [value - uncertainty, value + uncertainty]

if __name__ == "__main__":
    root = pathlib.Path(__file__).resolve().parent.parent
    gt = root / "ground_truth"
    gt.mkdir(exist_ok=True)
    (gt / "object_manifest.json").write_text(
        json.dumps(build_manifest(), indent=2) + "\n")
    (gt / "measurement_sheet.csv").write_text(measurement_sheet_csv())
    print(f"wrote {gt}/object_manifest.json + measurement_sheet.csv "
          f"({len(OBJECTS)} objects, {len(OBJECTS)*len(FIELDS)} sheet rows)")
