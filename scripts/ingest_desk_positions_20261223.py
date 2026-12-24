#!/usr/bin/env python3
"""Ingest Dallas's 2026-12-23 along-desk position measurements.

Raw (Dallas, chat 2026-12-23):
  keyboard 15 in from right end, 11.5 in from left end
  box      2.5 in from right end
  hat      10.5 in from right end
  bottle   7.5 in from left end

Clarification (Dallas, later 2026-12-23): nothing moved after the
orbit-video capture; each distance is from the desk edge (left or
right) to the item side closest to that edge. Frame verified against
top-down photo: left = tape-zero/robot/bottle end (manifest y=0),
right = box end (y=39.5 in).

Centres along desk (y, from left):
  keyboard: left-gap-derived 11.5 + 12.5/2 = 17.75 in;
            right-gap-derived centre expressed from the left
            39.5 - 15 - 12.5/2 = 18.25 in (NOT a distance from the
            right end); averaged centre 18.0 in, uncertainty +-0.5 in
            (edge sum 11.5+12.5+15=39.0 vs desk length 39.5 in).
  box:      39.5 - 2.5 - 6.75/2 = 33.625 in
  hat:      39.5 - 10.5 - 10/2  = 24.0 in
  bottle:   7.5 + 2.75/2        = 8.875 in

Pose-uncertainty summary (ChatGPT review correction, 2026-12-23):
"Dimensions and masses are measured. Long-axis positions are
measured with uncertainty. Sideways positions and some object poses
remain provisional."

Tape is primary; the top-down photo is QC only. Photo estimates are
never averaged into tape centres and photo/tape discrepancies do not
widen tape uncertainties. Photo QC: keyboard/hat tape centres match
photo estimates; box tape centre 0.854 m vs photo 0.90 m (~46 mm)
is a photo-estimate discrepancy, tape stands. Bottle tape centre
0.225 m vs photo 0.19 m (~35 mm) is a STATE MISMATCH, not
measurement noise: the bottle lies on its side in the top-down
still and stands upright and full in the orbit video. Converter
scoring uses the video pose (upright, full); the lying-still pose
must not be scored against a video-fed converter, and the tape
uncertainty is not widened to cover the still.

Sideways (x) positions are provisional estimates from the photo:
unavailable for 3D pose-accuracy scoring unless a score report
explicitly labels them provisional.

y uncertainties are tape-only, worst-case linear sums of reporting
rounding (half the smallest reported increment): gap +-0.25 in
(reported to 0.5 in), desk length +-0.25 in for right-gap-derived
centres, plus half the along-desk extent uncertainty. Keyboard
uses +-0.5 in, covering the 17.75/18.25 in two-ended spread.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "ground_truth" / "desk_20261223_manifest.json"
IN = 0.0254
DESK_LEN_IN = 39.5

POSE_UNCERTAINTY_SUMMARY = (
    "Dimensions and masses are measured. Long-axis positions are "
    "measured with uncertainty. Sideways positions and some object "
    "poses remain provisional."
)
X_STATUS = (
    "provisional (estimated-from-photo); unavailable for 3D "
    "pose-accuracy scoring unless explicitly labelled provisional"
)
BOTTLE_POSE_FOR_SCORING = (
    "video pose: upright and full, cap on (orbit video). The bottle "
    "lies on its side in the top-down still: that is a state "
    "mismatch between still and video, not measurement noise. "
    "Converter scoring uses the video pose; do not score a "
    "video-fed converter against the lying-still pose and do not "
    "widen the tape uncertainty to cover the still."
)
TAPE_PRIMARY = (
    "tape primary, photo QC only: photo estimates are not averaged "
    "into tape centres and photo/tape discrepancies do not widen "
    "tape uncertainties"
)

RAW = {
    "desk_002_akai_mpk_mini": {"from_right_end_in": 15.0, "from_left_end_in": 11.5, "along_desk_extent_in": 12.5},
    "desk_005_translucent_box": {"from_right_end_in": 2.5, "along_desk_extent_in": 6.75},
    "desk_004_hat": {"from_right_end_in": 10.5, "along_desk_extent_in": 10.0},
    "desk_003_water_bottle": {"from_left_end_in": 7.5, "along_desk_extent_in": 2.75},
}

# Along-desk extent reporting increments (in), from notebook dims.
EXTENT_INCREMENT_IN = {
    "desk_002_akai_mpk_mini": 0.5,
    "desk_005_translucent_box": 0.25,
    "desk_004_hat": 1.0,
    "desk_003_water_bottle": 0.25,
}
GAP_UNCERTAINTY_IN = 0.25        # gaps reported to nearest 0.5 in
DESK_LEN_UNCERTAINTY_IN = 0.25   # 39.5 in reported to nearest 0.5 in
KEYBOARD_Y_UNCERTAINTY_IN = 0.5  # covers 17.75 vs 18.25 in spread


def y_uncertainty_in(oid, item):
    """Tape-only centre uncertainty (in); photo plays no part."""
    if oid == "desk_002_akai_mpk_mini":
        return KEYBOARD_Y_UNCERTAINTY_IN
    u = GAP_UNCERTAINTY_IN + EXTENT_INCREMENT_IN[oid] / 4
    if "from_left_end_in" not in item:  # right-gap-derived uses desk length
        u += DESK_LEN_UNCERTAINTY_IN
    return u


def centre_y_in(item):
    ext = item["along_desk_extent_in"]
    if "from_left_end_in" in item and "from_right_end_in" in item:
        from_left_gap = item["from_left_end_in"] + ext / 2
        from_right_gap = DESK_LEN_IN - item["from_right_end_in"] - ext / 2
        return (from_left_gap + from_right_gap) / 2
    if "from_left_end_in" in item:
        return item["from_left_end_in"] + ext / 2
    return DESK_LEN_IN - item["from_right_end_in"] - ext / 2


def main():
    m = json.loads(MANIFEST.read_text())
    scene = m["scene"]

    kb = RAW["desk_002_akai_mpk_mini"]
    total = kb["from_left_end_in"] + kb["along_desk_extent_in"] + kb["from_right_end_in"]
    kb_from_left_gap = kb["from_left_end_in"] + kb["along_desk_extent_in"] / 2
    kb_from_right_gap = DESK_LEN_IN - kb["from_right_end_in"] - kb["along_desk_extent_in"] / 2
    centres_in = {k: centre_y_in(v) for k, v in RAW.items()}
    centres_m = {k: round(v * IN, 4) for k, v in centres_in.items()}
    y_unc_in = {k: y_uncertainty_in(k, v) for k, v in RAW.items()}
    y_unc_m = {k: round(v * IN, 4) for k, v in y_unc_in.items()}

    scene["pose_uncertainty_summary"] = POSE_UNCERTAINTY_SUMMARY
    scene["capture"] = (
        "top-down still with tape in frame, then slow orbit video "
        "30-60s, low angles; bottle state differs between still "
        "(lying on side) and video (upright, full) - see "
        "bottle_pose_for_scoring; tape gaps measured against the "
        "video state, nothing moved after video capture"
    )
    scene["bottle_pose_for_scoring"] = BOTTLE_POSE_FOR_SCORING
    limits = [n for n in scene.get("known_limits", [])
              if "object positions on desk to be read" not in n
              and "sideways (x) positions provisional" not in n
              and "bottle state mismatch" not in n]
    limits += [
        "sideways (x) positions provisional (estimated-from-photo): "
        "unavailable for 3D pose-accuracy scoring unless explicitly "
        "labelled provisional; long-axis (y) positions measured "
        "with stated tape uncertainty",
        "bottle state mismatch: lying on side in top-down still, "
        "upright and full in orbit video; converter scoring uses "
        "the video pose, not the still (state change, not "
        "measurement noise)",
    ]
    scene["known_limits"] = limits

    record = {
        "date": "2026-12-23",
        "source": "Dallas chat measurements, inches, along desk length",
        "provenance": "measured (gaps) / computed (centres)",
        "axis": "along desk length (manifest y); x across width not measured, provisional",
        "frame": (
            "left end = tape-zero/robot/bottle end (y=0), right end = box end "
            "(y=39.5 in); verified against top-down photo tape readings"
        ),
        "convention": (
            "RESOLVED 2026-12-23: Dallas confirmed nothing moved after the "
            "orbit-video capture and each distance is from the desk edge to "
            "the item side closest to that edge (nearest-edge gap, not centre)"
        ),
        "tape_vs_photo": TAPE_PRIMARY,
        "raw_in": RAW,
        "consistency_checks": {
            "keyboard_edge_sum_in": total,
            "keyboard_desk_length_in": DESK_LEN_IN,
            "keyboard_discrepancy_in": round(DESK_LEN_IN - total, 3),
            "keyboard_centre_from_left_gap_in": kb_from_left_gap,
            "keyboard_centre_from_left_derived_from_right_gap_in": kb_from_right_gap,
            "keyboard_centre_averaged_from_left_in": centres_in["desk_002_akai_mpk_mini"],
            "keyboard_centre_uncertainty_in": KEYBOARD_Y_UNCERTAINTY_IN,
            "note": (
                "18.25 in is the right-gap-derived centre expressed from "
                "the left end, not a distance from the right end; 17.75 in "
                "is the left-gap-derived centre; reported centre is their "
                "average, 18.0 in from the left, +-0.5 in. The 0.5 in edge-"
                "sum discrepancy (39.0 vs 39.5 in desk) is rounding and/or "
                "desk-length rounding."
            ),
            "photo_qc_only": (
                "keyboard/hat tape centres match photo estimates; box tape "
                "0.854 m vs photo 0.90 m (~46 mm) - photo-estimate "
                "discrepancy, tape stands; bottle tape 0.225 m vs photo "
                "0.19 m (~35 mm) - state mismatch (lying in still vs "
                "upright full in video), not measurement noise. Photo is "
                "QC only: not averaged into tape centres, discrepancies "
                "do not widen tape uncertainties."
            ),
        },
        "uncertainty_basis": (
            "tape-only worst-case linear sums of reporting rounding: gap "
            "+-0.25 in (nearest 0.5 in), desk length +-0.25 in for "
            "right-gap-derived centres, plus a quarter of the extent "
            "reporting increment; keyboard +-0.5 in covers the two-ended "
            "17.75/18.25 in spread. Photo discrepancies excluded by design."
        ),
        "derived_centre_y_in": centres_in,
        "derived_centre_y_m": centres_m,
        "derived_centre_y_mm": {k: round(v * IN * 1000, 1) for k, v in centres_in.items()},
        "derived_centre_y_uncertainty_in": y_unc_in,
        "derived_centre_y_uncertainty_m": y_unc_m,
        "applied": (
            "all four centre y values and tape-only y uncertainties updated "
            "in positions_on_desk_m; x remains provisional estimated-from-photo"
        ),
    }
    scene["position_measurements_along_desk"] = record

    pos = scene["positions_on_desk_m"]
    for k, y in centres_m.items():
        pos["value"][k][1] = y
        pos["uncertainty"][k][1] = y_unc_m[k]
    pos["provenance"] = (
        "y measured/computed from Dallas tape nearest-edge gaps; "
        "x provisional estimated-from-photo"
    )
    pos["x_status"] = X_STATUS
    pos["y_status"] = "measured (nearest-edge tape gaps) / computed centres, tape-only uncertainty"
    pos["tape_vs_photo"] = TAPE_PRIMARY
    pos["bottle_pose_for_scoring"] = BOTTLE_POSE_FOR_SCORING
    pos["source"] = (
        "y: Dallas tape gaps from desk edge to closest item side, centres "
        "computed with measured along-desk extents (tape primary); x: "
        "provisional centre fraction across desk width from top-down "
        "still, QC/cross-check only, not averaged into y"
    )
    pos["per_object_provenance"] = {
        k: ("x provisional estimated-from-photo (unavailable for 3D "
            "pose-accuracy scoring unless labelled provisional); "
            "y measured/computed from tape nearest-edge gap")
        for k in RAW
    }
    pos["per_object_provenance"]["desk_003_water_bottle"] += (
        "; bottle pose for converter scoring is the upright full "
        "video pose, not the lying-still pose (state mismatch, "
        "not measurement noise)"
    )

    # canonical key order so the full ingest chain is byte-reproducible
    order = ("value", "uncertainty", "provenance", "frame", "source",
             "x_status", "y_status", "tape_vs_photo",
             "bottle_pose_for_scoring", "per_object_provenance")
    scene["positions_on_desk_m"] = {
        **{k: pos[k] for k in order if k in pos},
        **{k: v for k, v in pos.items() if k not in order},
    }

    notes = scene.setdefault("measurement_notes", [])
    # replace superseded notes (idempotent on re-run)
    drop = ("edge-vs-centre ambiguous", "positions_on_desk_m estimated",
            "positions_on_desk_m provisional",
            "along-desk positions resolved", "pose uncertainty:",
            "bottle state mismatch", "tape primary, photo QC only",
            "keyboard centre 18.0", "sideways (x) positions provisional")
    notes[:] = [n for n in notes if not any(d in n for d in drop)]
    notes += [
        f"pose uncertainty: {POSE_UNCERTAINTY_SUMMARY}",
        ("along-desk positions resolved 2026-12-23: nearest-edge tape gaps, "
         "nothing moved after video capture; centres y keyboard 457.2 mm, "
         "bottle 225.4 mm, hat 609.6 mm, box 854.1 mm from left/tape-zero "
         "end; see scene.position_measurements_along_desk"),
        ("keyboard centre 18.0 in from left = average of 17.75 in "
         "(left-gap-derived) and 18.25 in (right-gap-derived centre "
         "expressed from the left, not from the right), uncertainty "
         "+-0.5 in"),
        ("tape primary, photo QC only: photo estimates not averaged into "
         "tape centres; photo/tape discrepancies (box ~46 mm) do not "
         "widen tape y uncertainties"),
        ("bottle state mismatch: lying on side in top-down still, upright "
         "and full in orbit video; use the video pose for converter "
         "scoring - this is a state change, not measurement noise, and "
         "the tape uncertainty is not widened to cover the still"),
        ("sideways (x) positions provisional estimated-from-photo: "
         "unavailable for 3D pose-accuracy scoring unless explicitly "
         "labelled provisional"),
    ]

    MANIFEST.write_text(json.dumps(m, indent=2) + "\n")
    for k in RAW:
        print(k, f"centre y = {centres_in[k]} in +- {y_unc_in[k]} in "
                 f"= {centres_m[k]} m +- {y_unc_m[k]} m")


if __name__ == "__main__":
    main()
