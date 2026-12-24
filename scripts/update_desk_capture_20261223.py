"""Apply Dallas's 2026-12-23 orbit video + top-down positions to desk GT.

Run AFTER scripts/ingest_desk_20261223.py (which rewrites notes).
Video inspected 2026-12-23: ffprobe + sandboxed ffmpeg contact sheet
(results/desk_capture_20261223/frames/contact_sheet.jpg, 12 frames,
1 per 8.5 s) + blurdetect at 1 fps. Bottle full + upright per Dallas
message and visible in frames; tape removed; box fully on desk.

Positions: provisional estimates from top-down still (photo QC only).
Tape is primary for long-axis (y) positions and supersedes these via
scripts/ingest_desk_positions_20261223.py (run it after this script);
photo estimates are never averaged into tape centres. Sideways (x)
positions remain provisional: unavailable for 3D pose-accuracy
scoring unless explicitly labelled provisional. Bottle state
mismatch: lying on side in the still, upright and full in the video
- a state change, not measurement noise; converter scoring uses the
video pose. Dimensions and masses are measured. Long-axis positions
are measured with uncertainty. Sideways positions and some object
poses remain provisional.

Usage: python3 scripts/update_desk_capture_20261223.py
"""
import hashlib, json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
VIDEO_REL = ("workspace/user/media_library/video/2b/"
             "2bd97eeae69c213b0f2d824aa67fd4ace680f0fb1f2e7e748e440141685def3f.mp4")
VIDEO_SHA256 = "2bd97eeae69c213b0f2d824aa67fd4ace680f0fb1f2e7e748e440141685def3f"

POSITIONS = {  # object_id: ([x_m, y_m], [ux_m, uy_m])
    "desk_002_akai_mpk_mini": ([0.41, 0.46], [0.04, 0.03]),
    "desk_003_water_bottle": ([0.11, 0.19], [0.03, 0.05]),
    "desk_004_hat": ([0.11, 0.61], [0.04, 0.05]),
    "desk_005_translucent_box": ([0.16, 0.90], [0.03, 0.03]),
}

ASSESSMENT = {
    "video": {
        "path": VIDEO_REL, "sha256": VIDEO_SHA256, "bytes": 26436167,
        "duration_s": 101.905, "width": 1280, "height": 720, "fps": 30,
        "codec": "hevc Main 10 (hvc1), yuv420p10le, bt2020/HLG",
        "audio": "aac 44.1kHz stereo (unused)",
        "creation_time_utc": "2026-12-23T18:31:16Z",
        "blurdetect_mean_1fps": 7.148,
    },
    "contact_sheet": "results/desk_capture_20261223/frames/contact_sheet.jpg",
    "coverage": ("Full walk-around: both long sides, both ends, high and "
                 "low angles across 12 sampled frames; all four items "
                 "visible from multiple sides; desk legs/floor visible."),
    "occlusion": ("Robot arms (declared excluded) occlude the bottle-end "
                  "corner in some frames; no scored item is occluded in "
                  "all views. Translucent bottle/box and soft hat remain "
                  "hard cases as labelled."),
    "blur": ("Contact-sheet frames sharp, item edges/labels readable; "
             "ffmpeg blurdetect mean 7.15 at 1 fps (reported, not "
             "thresholded). No sampled frame unusable."),
    "protocol_compliance": [
        "bottle upright and full in video, lying on side in top-down still: state mismatch, not measurement noise; converter scoring uses the video pose",
        "tape removed for orbit",
        "box fully on desk, contents inside",
        "other items unmoved vs top-down still (bottle state change excepted, above)",
        "duration 101.9 s, longer than 30-60 s ask (more coverage, no harm)",
    ],
    "verdict": "PASS - usable capture, no reshoot needed",
    "next_options": [
        "run a converter on the video and score vs manifest (needs Dallas go; commercial = terms/credits decision)",
        "push updated manifest/sheet to private repo (needs Dallas go)",
        "optional friction/CoM tests later; unknown fields do not block dims/mass/position scoring",
    ],
}


def main():
    gt = ROOT / "ground_truth"
    manifest = json.loads((gt / "desk_20261223_manifest.json").read_text())
    scene = manifest["scene"]
    scene["capture_video"] = {
        "path": VIDEO_REL, "sha256": VIDEO_SHA256,
        "duration_s": 101.905, "resolution": "1280x720", "fps": 30,
        "codec": "hevc", "verdict": ASSESSMENT["verdict"],
        "contact_sheet": ASSESSMENT["contact_sheet"],
        "assessment": "results/desk_capture_20261223/capture_assessment.json",
    }
    scene["positions_on_desk_m"] = {
        "value": {k: v[0] for k, v in POSITIONS.items()},
        "uncertainty": {k: v[1] for k, v in POSITIONS.items()},
        "provenance": "provisional estimated-from-photo (photo QC only; tape y supersedes)",
        "frame": ("origin at desk corner, tape-zero end, left edge in "
                  "top-down photo; x across width toward keyboard side, "
                  "y along length toward box end, item centres, metres"),
        "source": ("top-down still: y from tape readings, x from centre "
                   "fraction across desk width; perspective uncertainty "
                   "included; bottle y covers lying-centre to upright spot"),
    }
    notes = [n for n in scene["measurement_notes"]
             if "fullness" not in n and "positions_on_desk" not in n
             and "orbit video pending" not in n]
    notes += [
        "bottle full and upright in orbit video (Dallas 2026-12-23); cap on in frames; mass as-weighed full",
        "orbit video received 2026-12-23, 101.9 s 1280x720 30fps HEVC, sha256 recorded in scene.capture_video; capture PASS, no reshoot",
        "positions_on_desk_m provisional from top-down still (photo QC only); tape y supersedes via ingest_desk_positions_20261223.py, x provisional/unavailable for 3D pose-accuracy scoring unless labelled provisional",
    ]
    scene["measurement_notes"] = notes
    for obj in manifest["objects"]:
        if obj["object_id"] == "desk_003_water_bottle":
            obj["identity"]["identity_rule"] = (
                "clear plastic; FULL, cap on, upright in orbit video "
                "(on side in top-down still)")
            for field in ("dimensions_m", "mass_kg"):
                obj[field]["method"] = obj[field]["method"].replace(
                    "fullness and cap state not recorded - mass is as-weighed",
                    "bottle full, cap on (Dallas 2026-12-23); mass as-weighed full")
    (gt / "desk_20261223_manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n")
    out = ROOT / "results" / "desk_capture_20261223"
    out.mkdir(parents=True, exist_ok=True)
    (out / "capture_assessment.json").write_text(
        json.dumps(ASSESSMENT, indent=2) + "\n")
    print("manifest updated; assessment written")


if __name__ == "__main__":
    main()
