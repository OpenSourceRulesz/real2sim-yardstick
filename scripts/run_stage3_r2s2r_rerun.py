#!/usr/bin/env python3
"""Stage 3 R2S2R reproducibility re-run (Dallas-confirmed 2026-12-22).

Re-executes the cloned R2S2R converter (and desktop quickstart
validate/eval) in the sandbox, freezes the new raw output separately
under results/stage3_r2s2r_rerun/, and compares sha256 hashes
byte-for-byte against the Stage 3 frozen manifest
(results/stage3_r2s2r/raw_manifest.json). Inputs are the already
downloaded objects in ~/workspace/r2s2r-test/data (offline; no fetch,
no credentials, no spend). Refuses to overwrite an existing rerun dir.

  python3 scripts/run_stage3_r2s2r_rerun.py
"""
import hashlib, json, os, pathlib, platform, shutil, subprocess, sys, time

ROOT = pathlib.Path(__file__).resolve().parent.parent
REPO = pathlib.Path.home() / "workspace/r2s2r-test/repo"
DATA = pathlib.Path.home() / "workspace/r2s2r-test/data"
BIN = REPO / ".venv/bin/r2s2r"
VPY = REPO / ".venv/bin/python"
OUT = ROOT / "results/stage3_r2s2r_rerun"
RAW = OUT / "raw"
TASK = OUT / "quickstart_task"
IDS = ["obj_000022", "obj_000010"]  # original conversion order


def sha256(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def repo_head():
    head = (REPO / ".git/HEAD").read_text().strip()
    if head.startswith("ref:"):
        ref = head[4:].strip()
        f = REPO / ".git" / ref
        if f.exists():
            return f.read_text().strip()
        packed = (REPO / ".git/packed-refs").read_text()
        for line in packed.splitlines():
            if line.endswith(" " + ref):
                return line.split()[0]
    return head


def run(cmd, env):
    t0 = time.time()
    p = subprocess.run(cmd, cwd=REPO, env=env, capture_output=True, text=True)
    return {"command": cmd, "exit_code": p.returncode,
            "runtime_s": round(time.time() - t0, 3),
            "stdout": p.stdout, "stderr": p.stderr}


def main():
    if OUT.exists():
        print(f"refusing to overwrite existing {OUT}", file=sys.stderr)
        return 2
    OUT.mkdir(parents=True)
    env = dict(os.environ, HF_HUB_OFFLINE="1", MUJOCO_GL="egl",
               PYTHONDONTWRITEBYTECODE="1")
    log = {"date_unix": time.time(), "repo": str(REPO),
           "repo_head": repo_head(), "data_root": str(DATA),
           "platform": platform.platform(), "commands": []}

    ver = run([str(VPY), "-c",
               "import importlib.metadata as m,sys;"
               "print(sys.version);"
               "[print(n, m.version(n)) for n in "
               "['mujoco','trimesh','usd-core','pyarrow','huggingface-hub','numpy']]"],
              env)
    log["versions"] = ver
    log["commands"].append(ver)

    conv = run([str(BIN), "assets", "convert", "--target", "mujoco",
                "--root", str(DATA), "--ids", *IDS, "--out", str(RAW)], env)
    log["commands"].append(conv)
    print("convert exit", conv["exit_code"], conv["runtime_s"], "s")
    print(conv["stdout"][-2000:], conv["stderr"][-2000:])

    # Desktop quickstart on a fresh copy of the bundled example task.
    shutil.copytree(REPO / "examples/01_desktop_quickstart/code_policy_6dof", TASK)
    for cmd in ([str(BIN), "code-policy", "validate", str(TASK)],
                [str(BIN), "code-policy", "eval", str(TASK),
                 "--policy", "policies/articulated_classical.py",
                 "--split", "dev", "--stage", "stage1"]):
        r = run(cmd, env)
        log["commands"].append(r)
        print(cmd[1], cmd[2], "exit", r["exit_code"], r["runtime_s"], "s")
        print((r["stdout"] + r["stderr"])[-2000:])

    # Hash-freeze new raw output and compare vs Stage 3 manifest.
    new_files = {}
    if RAW.exists():
        for p in sorted(RAW.rglob("*")):
            if p.is_file():
                new_files[str(p.relative_to(RAW))] = {
                    "bytes": p.stat().st_size, "sha256": sha256(p)}
    old = {f["path"]: f for f in json.loads(
        (ROOT / "results/stage3_r2s2r/raw_manifest.json").read_text())["files"]}
    rows, identical = [], 0
    for path in sorted(set(old) | set(new_files)):
        o, n = old.get(path), new_files.get(path)
        same = bool(o and n and o["sha256"] == n["sha256"] and o["bytes"] == n["bytes"])
        identical += same
        rows.append({"path": path, "identical": same,
                     "stage3": o, "rerun": n})
    comparison = {"stage3_files": len(old), "rerun_files": len(new_files),
                  "identical": identical,
                  "differing": [r["path"] for r in rows if not r["identical"]],
                  "byte_identical": identical == len(old) == len(new_files),
                  "rows": rows}
    (OUT / "raw_manifest.json").write_text(json.dumps(
        {"raw_dir": str(RAW), "frozen_unix": time.time(),
         "files": [{"path": k, **v} for k, v in new_files.items()]}, indent=2))
    (OUT / "comparison.json").write_text(json.dumps(comparison, indent=2))
    log["comparison_summary"] = {k: comparison[k] for k in
                                 ("stage3_files", "rerun_files", "identical",
                                  "differing", "byte_identical")}
    (OUT / "run_log.json").write_text(json.dumps(log, indent=2))
    print(json.dumps(log["comparison_summary"], indent=2))
    return 0 if conv["exit_code"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
