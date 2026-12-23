#!/usr/bin/env python3
"""Stage 3 R2S2R pilot runner.

Uses the raw R2S2R MuJoCo object packages produced in the earlier
Dallas-approved run (~/workspace/r2s2r-test/mujoco-objects). This
script does NOT execute R2S2R code and does NOT modify or copy the
raw outputs: it hash-freezes them in a manifest, adapts each
model.xml to the canonical schema, and runs the independent
evaluator. Each object package is its own scene (both sit at the
origin; combining them would manufacture overlap failures).

  python3 scripts/run_stage3_r2s2r.py [--raw-dir PATH]

Writes results/stage3_r2s2r/{raw_manifest,canonical_*,evaluation_*,
run_log}.json. No combined score. Stdlib only.
"""
import argparse, hashlib, json, pathlib, platform, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from yardstick_eval import evaluate
from adapters import MJCFAdapter

ROOT = pathlib.Path(__file__).resolve().parent.parent
DEFAULT_RAW = pathlib.Path.home() / "workspace/r2s2r-test/mujoco-objects"
OBJECTS = ["obj_000010", "obj_000022"]
# Provenance from R2S2R docs/catalog as recorded in the prior run
# report (~/workspace/r2s2r-test/REPORT.md), not from the MJCF file:
# paper-product base mass documented as measured; both objects are
# paper train_id. Friction values are discrete material-class priors.
PROVENANCE = {
    "mass_kg": ("measured",
                "R2S2R docs: paper-product base mass is measured mass; "
                "object is paper train_id (prior catalog check). "
                "Not independently verified."),
    "friction_dynamic": ("templated",
                         "catalog contact_source=asset but value from a "
                         "discrete set (24 unique static values / 1218 "
                         "objects); material-class prior, not a "
                         "per-object measurement"),
}


def sha256(path):
    return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw-dir", default=str(DEFAULT_RAW))
    a = ap.parse_args()
    raw = pathlib.Path(a.raw_dir)
    out = ROOT / "results/stage3_r2s2r"
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()

    # 1. Hash-freeze raw output before any adaptation (manifest only;
    #    raw files are neither copied nor modified).
    manifest = {"raw_dir": str(raw), "frozen_unix": time.time(), "files": []}
    for p in sorted(raw.rglob("*")):
        if p.is_file():
            manifest["files"].append({
                "path": str(p.relative_to(raw)), "bytes": p.stat().st_size,
                "sha256": sha256(p)})
    (out / "raw_manifest.json").write_text(json.dumps(manifest, indent=2))

    conversion = json.loads((raw / "conversion.json").read_text())
    conv_by_id = {o["object_id"]: o for o in conversion["objects"]}

    summary = {}
    for oid in OBJECTS:
        scene = MJCFAdapter().load(
            raw / oid / "model.xml", provenance=PROVENANCE,
            source_system="InSpatio-R2S2R (MuJoCo object package)",
            system_version="repo HEAD 4a076bbc238db27791240d719d78ae33aec5048a",
            input_hash=conv_by_id[oid]["source_sha256"])
        (out / f"canonical_{oid}.json").write_text(json.dumps(scene, indent=2))
        result = evaluate(scene)
        (out / f"evaluation_{oid}.json").write_text(json.dumps(result, indent=2))
        summary[oid] = result["status_counts"]
        print(oid, result["status_counts"])
        for r in result["results"]:
            if r["status"] in ("fail", "warn"):
                print(" ", r["check"], r["status"], r["measured"], r["detail"])

    run_log = {
        "command": "python3 scripts/run_stage3_r2s2r.py",
        "raw_dir": str(raw),
        "runtime_s": round(time.time() - t0, 3),
        "python": sys.version, "platform": platform.platform(),
        "evaluator": "yardstick_eval (stdlib only)",
        "r2s2r_code_executed_in_this_stage": False,
        "note": "Raw packages were produced in the earlier Dallas-approved "
                "run recorded in ~/workspace/r2s2r-test/REPORT.md "
                "(quickstart eval 2/2, convert warnings {}). Stage 3 "
                "hash-froze and evaluated those raw outputs; it did not "
                "re-run the converter.",
        "status_counts": summary,
    }
    (out / "run_log.json").write_text(json.dumps(run_log, indent=2))
    print("wrote", out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
