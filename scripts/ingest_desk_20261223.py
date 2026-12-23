"""Ingest Dallas's 2026-12-23 notebook measurements into desk ground truth.

Raw transcription (inches / lb / oz as written):
  Desk     39.5 x 19.5 x 29.5 in            (no mass)
  Keyboard  6 7/8 x 12.5 x 1.9 in, 1.95 lb  (Akai MPK mini)
  Bottle    8 in tall, 2.75 in diameter, 1.24 lb
  Box       6.75 x 4 x 3.25 in, 5.9 oz      (contents inside, per photo)
  Hat      10 x 7 x 2.25 in, 2.0 oz         (deformable, as-sits)

Notebook order is L x W x H. Manifest axis convention is
x=width, y=depth, z=height as the item sits on the desk, so x takes
the dimension across the desk's short axis and y the one along its
long axis (from the top-down photo); original L x W x H is kept in
each row's notes. Bottle diameter fills both x and y (round).

Uncertainty = half the smallest reported increment (fraction
resolution), converted with the value. This is reporting-resolution
uncertainty only; tape/scale instrument error was not recorded.
CoM/inertia/friction/restitution/material stay unknown.

Usage: python3 scripts/ingest_desk_20261223.py
Writes ground_truth/desk_20261223_measurement_sheet.csv (filled) and
ground_truth/desk_20261223_manifest.json (measured values applied).
"""
import csv, json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from scripts.ground_truth_import import apply_sheet  # noqa: E402

IN_M = 0.0254
LB_KG = 0.45359237
OZ_KG = 0.028349523125

# (object_id, [(axis, inches, reported_increment_in)], (mass, unit, increment) | None, note)
RAW = [
    ("desk_001",
     [("x", 19.5, 0.5), ("y", 39.5, 0.5), ("z", 29.5, 0.5)], None,
     "notebook LxWxH 39.5x19.5x29.5 in; x=width across desk, y=length along desk; no mass by design"),
    ("desk_002_akai_mpk_mini",
     [("x", 6.875, 0.125), ("y", 12.5, 0.5), ("z", 1.9, 0.1)],
     (1.95, "lb", 0.01),
     "notebook LxWxH 6 7/8x12.5x1.9 in (L along desk=y); height presumably incl. knobs, unverified"),
    ("desk_003_water_bottle",
     [("x", 2.75, 0.25), ("y", 2.75, 0.25), ("z", 8.0, 1.0)],
     (1.24, "lb", 0.01),
     "notebook: 8 in tall, 2.75 in diameter (x=y=diameter, round); fullness and cap state not recorded - mass is as-weighed"),
    ("desk_004_hat",
     [("x", 7.0, 1.0), ("y", 10.0, 1.0), ("z", 2.25, 0.25)],
     (2.0, "oz", 0.1),
     "notebook LxWxH 10x7x2.25 in (L along desk=y); deformable, dims as-sits"),
    ("desk_005_translucent_box",
     [("x", 4.0, 0.25), ("y", 6.75, 0.25), ("z", 3.25, 0.25)],
     (5.9, "oz", 0.1),
     "notebook LxWxH 6.75x4x3.25 in (L along desk=y); contents inside visible in top-down photo, mass/dims as-is with contents; lid state not recorded"),
]

PHOTOS = {
    "top_down_still_with_tape":
        "workspace/user/files/EB293B59-BBD8-44F4-9863-1B9C2964E5E1-photo-7531CBCF-EEA5-4233-840C-10EC70241CC5.jpg",
    "notebook_measurements":
        "workspace/user/files/B2B2F784-CBFC-43B9-8600-84261F9B34F1-photo-A2BBD5F4-C2D3-4BEF-BBCA-ED2046418ECA.jpg",
    "setup_photo_earlier":
        "workspace/user/files/E2FBB42D-6F59-424C-B5A7-4DE5EDC38B52-photo-2B763AC9-29EF-425F-9ED1-85017B589E5E.jpg",
}


def build_rows():
    rows = []
    for oid, dims, mass, note in RAW:
        for axis, inches, inc in dims:
            rows.append({
                "object_id": oid, "field": f"dimension_{axis}_m", "unit": "m",
                "published_reference_value": "",
                "measured_value": f"{inches * IN_M:.6f}",
                "uncertainty_plus_minus": f"{inc / 2 * IN_M:.6f}",
                "method": "tape (inches, converted x0.0254)",
                "repeats": "", "surface_or_setup": "as sits on desk",
                "date": "2026-12-23", "notes": note,
            })
        if mass is None:
            rows.append({
                "object_id": oid, "field": "mass_kg", "unit": "kg",
                "published_reference_value": "", "measured_value": "",
                "uncertainty_plus_minus": "", "method": "kitchen scale",
                "repeats": "", "surface_or_setup": "", "date": "2026-12-23",
                "notes": "desk mass not measured by design; stays unknown",
            })
        else:
            value, unit, inc = mass
            conv = LB_KG if unit == "lb" else OZ_KG
            rows.append({
                "object_id": oid, "field": "mass_kg", "unit": "kg",
                "published_reference_value": "",
                "measured_value": f"{value * conv:.6f}",
                "uncertainty_plus_minus": f"{inc / 2 * conv:.6f}",
                "method": f"scale ({unit}, converted)",
                "repeats": "", "surface_or_setup": "as-is",
                "date": "2026-12-23", "notes": note,
            })
    return rows


def main():
    root = pathlib.Path(__file__).resolve().parent.parent
    gt = root / "ground_truth"
    rows = build_rows()
    sheet = gt / "desk_20261223_measurement_sheet.csv"
    with open(sheet, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    manifest = json.loads((gt / "desk_20261223_manifest.json").read_text())
    manifest, applied = apply_sheet(manifest, rows)
    manifest["source"] = (
        "Dallas's own desk items; dims/mass measured by Dallas 2026-12-23, "
        "transcribed from notebook photo; no published reference values used")
    manifest["scene"]["photo_references"] = PHOTOS
    manifest["scene"]["measurement_notes"] = [
        "uncertainty = half smallest reported increment (fraction resolution) only; instrument error not recorded",
        "notebook LxWxH mapped to manifest x=width,y=depth,z=height using top-down photo orientation; original order in sheet notes",
        "bottle fullness/cap state not recorded; mass as-weighed",
        "box contents inside visible in top-down photo; mass/dims as-is with contents, lid state not recorded",
        "hat deformable: dims as-sits, mass is the firm number",
        "desk mass not measured by design",
        "positions_on_desk_m still unknown: not yet read from top-down photo",
        "orbit video pending at ingest time",
    ]
    for obj in manifest["objects"]:
        obj["identity"]["identity_verified_by_dallas"] = True
    out = gt / "desk_20261223_manifest.json"
    out.write_text(json.dumps(manifest, indent=2) + "\n")
    print(f"applied {applied} measured rows; sheet={sheet} manifest={out}")


if __name__ == "__main__":
    main()
